"""The look at the fallback before an upgrade (D4 §5.4 point 3), in the program that holds the keys.

``upms upgrade`` holds the locks and the store's private server, and no key. It starts ``upmsd`` with
``--upgrade-look`` for this one check (``spawn``) and sends it what the store says on standard input.
That process (``main``) serves nothing. It selects a proved publication from the private read-only store
and authenticated log. It reads the log key from the key store, the owner's recovery
key from the file that the owner named, and the archive from its target, a remote one through
``upms-backup``. It answers with one line. The opened archive lies in a private scratch directory
beside the data directory, as in a test restore, and is removed at the end; a later start removes what
a crash left.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from contextlib import closing
from types import SimpleNamespace

import psycopg

from . import archive, backup, crypto, egress, gateb_entry, recovery_log, restore, restore_command, upgrade_in_place
from .committer import Committer, derive_request_key
from .errors import UpmsError


def spawn(config_path: str, kit: str, recovery_key: str | None, request: dict) -> dict:
    """Run the check in its own process; its refusal is raised here."""
    command = [sys.executable, "-m", "upms.daemon", "--config", config_path, "--upgrade-look", os.path.abspath(kit)]
    if recovery_key is not None:
        command.append(os.path.abspath(recovery_key))
    source = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in (source, os.environ.get("PYTHONPATH")) if p)}
    done = subprocess.run(command, env=env, input=json.dumps(request), stdout=subprocess.PIPE, text=True, check=False,
                          pass_fds=egress.backup_role_fds())
    try:
        answer = json.loads(done.stdout)
        if done.returncode == 0 and set(answer) == {"checked"}:
            return answer["checked"]
        code, fields = answer["refused"], answer["fields"]
    except (KeyError, TypeError, ValueError):
        code, fields = "schema_unsupported", {"reason": "fallback_not_checked"}
    raise UpmsError(code, **fields)


# ------------------------------------------------------------------ in the program that holds the keys

def _archive_path(cfg, target: dict, name: str, work: str, transfer) -> str:
    """The archive as it is at its target now."""
    if target["class"] != "remote":
        backup.require_off_scratch(backup.scratch_refusal(target, None, read=True))
        path = os.path.join(target["locator"]["path"], name)
        if os.path.islink(path) or not os.path.isfile(path):
            raise UpmsError("archive_failed", reason="target_unavailable")
        return path
    backup.require_off_scratch(backup.scratch_refusal(target, transfer.config_dump(), read=True))
    path = os.path.join(work, "source.upmsarc")
    transfer.target(target).fetch(name, path)
    return path


def _check_copy(cfg, kit: archive.Kit, expected: dict, target: dict, name: str, work: str, again: bool,
                witness=None) -> None:
    target = backup._check_target(target)
    with restore_command._transfer(cfg, work, target["class"] == "remote") as transfer:
        path = _archive_path(cfg, target, name, work, transfer)
        if again:
            # This second look assumes one signed build per ID and a stable kit.
            # The signature binds the ID and ciphertext digest, not all framing bytes.
            if archive.verify_signature(path, kit) != expected["archive_id"]:
                raise UpmsError("archive_identity_mismatch")
        else:
            try:
                opened = archive.validate(path, kit, os.path.join(work, "opened"), pg_bin=cfg.pg_bin)
            except (OSError, subprocess.SubprocessError):
                raise UpmsError("archive_failed", reason="verification_failed") from None
            manifest = opened.manifest
            if (opened.archive_id, manifest["tenant_id"], manifest["cut"]) != (expected["archive_id"], cfg.tenant, expected["cut"]):
                raise UpmsError("archive_identity_mismatch")
        if witness and (os.path.getsize(path) != witness["size"] or backup._sha256(path) != witness["sha256"]):
            raise UpmsError("archive_failed", reason="verification_failed")
        if again:
            return
    try:
        restore._archive_registry(manifest)
    except UpmsError:
        raise UpmsError("schema_unsupported", reason="archive_schema_not_admitted") from None


def check_archive(cfg, kit: archive.Kit, expected: dict, copies: list, work: str, again: bool = False) -> None:
    """The archive opens with the owner's key, is whole, and holds a schema that a restore admits. One
    whole copy at one of its targets is enough; a local one is tried before a download. ``again``, once the
    owner has confirmed: check the signed ID and ciphertext digest at the target again."""
    failure = UpmsError("archive_failed", reason="target_unavailable")
    for number, (target, name, *witness) in enumerate(sorted(copies, key=lambda copy: copy[0]["class"] == "remote")):
        place = os.path.join(work, str(number))
        os.mkdir(place, 0o700)
        try:
            return _check_copy(cfg, kit, expected, target, name, place, again, *witness)
        except UpmsError as error:
            failure = error
        except OSError:
            failure = UpmsError("archive_failed", reason="target_unavailable")
        shutil.rmtree(place)
    raise failure


def check_log(key: bytes, raw: bytes, store: dict) -> None:
    """The local log is whole from its first entry to its last, holds every position that the store
    names, and no decision in it contradicts the store. A missing decision is no contradiction: the next
    start makes it (§14.2)."""
    entries = restore._chain(key, raw, torn_tail_allowed=False)
    named = [row[0] for row in store["outcomes"]] + store["operations"]
    if max([store["head"], *named], default=0) > len(entries):
        raise UpmsError("schema_unsupported", reason="log_too_short", log_head=len(entries))

    def contradicts(position):
        return UpmsError("schema_unsupported", reason="log_contradicts_store", position=position)

    for position in named:
        if entries[position - 1].body["kind"] not in recovery_log.OPERATION_KINDS:
            raise contradicts(position)
    rows = {}
    for position, outcome, result, principal, reference, digest, operation in store["outcomes"]:
        entry = entries[position - 1].body
        binding = {"principal": principal, "request_ref": reference, "request_digest": digest}
        if (entry["kind"], entry["request_binding"]) != (operation, binding):
            raise contradicts(position)
        rows[position] = outcome, result
    decided = set()
    for entry in entries:
        if entry.body["kind"] in recovery_log.DECISION_KINDS:
            position = entry.body["decides"]
            if position in decided or position not in rows or restore.outcome_conflicts(rows[position], entry.body):
                raise contradicts(position)
            decided.add(position)


def look(cfg, kit_path: str, recovery_key: str | None, request: dict) -> dict:
    store_log = restore_command._local_log(cfg.local_log)
    if store_log is None:
        raise UpmsError("recovery_log_unavailable", detail="missing")
    kms = crypto.LocalKeyStore(cfg.key_store, create=False)
    key = kms.get_secret(restore.LOG_KEY_SECRET)
    if key is None:
        raise UpmsError("recovery_log_unavailable", detail="log_key")
    entries = restore._chain(key, store_log, torn_tail_allowed=False)
    with psycopg.connect(request["dsn"], connect_timeout=10) as conn:
        conn.read_only = True
        conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        system, = conn.execute("SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
        if str(system % (1 << 64)) != request["system_identifier"]:
            raise upgrade_in_place.refuse("cluster_target_unverified")
        check_log(key, store_log, upgrade_in_place.fallback_log(conn, cfg))
        reader = Committer(request["dsn"], cfg.tenant, kms, derive_request_key(key))
        with closing(reader):
            selected = upgrade_in_place.fallback_request(conn, cfg, entries, reader)
    if request["again"] and selected["archive"] != request["selected"]:
        raise upgrade_in_place.refuse("archive_selection_changed")
    if request["again"]:
        recovery_key = None                             # nothing is decrypted, so the owner may have put it away
    restore_command.require_inputs_off_scratch(None, kit_path, recovery_key)
    kit = restore_command._read_kit(cfg, SimpleNamespace(kit=kit_path, recovery_key=recovery_key))
    with gateb_entry.admit(cfg, gateb_entry.Transaction.LAUNCH), restore_command._test_work(cfg) as work:
        check_archive(cfg, kit, selected["archive"], selected["copies"], work, request["again"])
    return selected["archive"]


def main(cfg, arguments: list[str]) -> int:
    """``upmsd --upgrade-look KIT [RECOVERY-KEY]``: one request on standard input, one answer."""
    try:
        request = json.load(sys.stdin)
        selected = look(cfg, arguments[0], arguments[1] if len(arguments) > 1 else None, request)
        answer = {"checked": selected}
    except (recovery_log.LogError, recovery_log.CopyUnavailable) as error:
        refused = recovery_log.refusal(error)
        answer = {"refused": refused.code, "fields": refused.fields}
    except psycopg.Error:
        answer = {"refused": "schema_unsupported", "fields": {"reason": "fallback_store_unavailable"}}
    except UpmsError as error:
        answer = {"refused": error.code, "fields": error.fields}
    print(json.dumps(answer, sort_keys=True))
    return 0 if "checked" in answer else 3
