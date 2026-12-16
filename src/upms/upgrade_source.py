"""Read-only starting-cut checks for the first recovery-image profile.

The caller owns the pinned source, writer exclusion, verified ordinary archive
and private source-version archive load. A matching cut establishes the
canonical projection and archive-publication suffix. It does not qualify
storage, log erasure, process custody or an upgrade.

The admitted suffix consists of six inline operation/decision frames for
one local copy; demotion of a previous current copy is outside this profile.
The file inventory supports canonical event payloads only.
"""

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path
import re

import psycopg
from psycopg import sql
from psycopg.pq import TransactionStatus
from psycopg.rows import dict_row
from psycopg.types.range import Range
from cryptography.exceptions import InvalidTag

from . import archive, crypto, recovery_log as rl, restore
from .backup import ArchiveCopy, _personal_scope
from .capture import parse_payload_ref
from .committer import Committer
from .db import migrate
from .errors import UpmsError
from .ids import is_id
from .objectstore import ObjectStore, ObjectUnavailable
from .purge import LIVE_STATES


@dataclass(frozen=True)
class Payload:
    unit: str
    digest: str
    revision_id: str
    key_id: str
    key_version: int


@dataclass(frozen=True)
class StartingCut:
    position: int
    committed_at: datetime
    log_position: int
    log_head: str
    log_digest: str
    archive_id: str
    payloads: tuple[Payload, ...]


def _refuse(reason: str) -> UpmsError:
    return UpmsError("schema_unsupported", reason="recovery_profile_unavailable", check=reason)


def _snapshot(conn: psycopg.Connection) -> None:
    if (conn.info.transaction_status != TransactionStatus.INTRANS
            or conn.execute("SHOW transaction_read_only").fetchone() != ("on",)
            or conn.execute("SHOW transaction_isolation").fetchone() != ("repeatable read",)
            or conn.execute("SHOW TimeZone").fetchone() != ("UTC",)):
        raise _refuse("snapshot")
    conn.execute("SET LOCAL row_security = off")
    conn.execute("SET LOCAL search_path = pg_catalog")
    conn.execute("SET LOCAL extra_float_digits = 3")
    conn.execute("SET LOCAL IntervalStyle = 'postgres'")
    conn.execute("SET LOCAL bytea_output = 'hex'")
    migrate.require_current(conn, restore._source_stage_registry())


def _chain(raw: bytes, log_key: bytes) -> list[rl.Entry]:
    try:
        entries = restore._chain(log_key, raw, torn_tail_allowed=False)
        parts = set()
        used = set()
        for entry in entries:
            # Validate the physical body: the chain reader materializes multipart state.
            body = rl.parse(log_key, entry.framed).body
            rl._validate(body)
            if body["kind"] == rl.PART_KIND:
                parts.add(entry.position)
            elif "state_parts" in body:
                positions = set(body["state_parts"]["positions"])
                if used & positions:
                    raise ValueError("reused log part")
                used.update(positions)
        if parts != used:
            raise ValueError("unresolved log parts")
        return entries
    except (ValueError, TypeError, KeyError, rl.LogError):
        raise _refuse("log_chain") from None


def _log_rows(conn: psycopg.Connection, tenant: str, entries: list[rl.Entry], last: int) -> dict[int, tuple]:
    observed = conn.execute(
        "SELECT i.log_position, i.operation, i.principal, i.request_ref, i.request_digest, i.outcome,"
        " i.result_ref, i.commit_position, i.committed_at, r.operation, r.outcome, r.commit_position,"
        " r.committed_at, r.error_code, to_jsonb(i) - ARRAY['tenant_id','log_position','operation','principal',"
        " 'request_ref','request_digest','outcome','result_ref','commit_position','committed_at']"
        " FROM canonical.idempotency i LEFT JOIN canonical.result_record r"
        " ON (i.tenant_id, i.result_ref) = (r.tenant_id, r.result_id)"
        " WHERE i.tenant_id = %s AND i.log_position IS NOT NULL", (tenant,)
    )
    rows = {}
    for position, *row in observed:
        if position in rows or row.pop() != {}:
            raise _refuse("log_rows")
        rows[position] = tuple(row)
    operations = {e.position: e.body for e in entries if e.body["kind"] in rl.OPERATION_KINDS}
    if rows.keys() != operations.keys():
        raise _refuse("log_rows")
    seen = set()
    outcomes = {"commit": "committed", "void": "void", "disposition": "dispositioned"}
    try:
        for entry in entries:
            decision = entry.body
            kind = decision["kind"]
            if kind not in outcomes:
                continue
            position = decision["decides"]
            if position in seen or position >= entry.position:
                raise _refuse("log_decisions")
            seen.add(position)
            op, row = operations[position], rows[position]
            binding = op["request_binding"]
            result = decision["result_ref"] if kind == "commit" else decision["receipt"]["result_ref"]
            if (row[:6] != (op["kind"], binding["principal"], bytes.fromhex(binding["request_ref"]),
                            bytes.fromhex(binding["request_digest"]), outcomes[kind], result)
                    or not 0 < row[6] <= last
                    or row[8:12] != (op["kind"], outcomes[kind], row[6], row[7])
                    or (kind == "commit" and decision["canonical_position"] != row[6])
                    or (kind == "void" and decision["receipt"]["error"] != row[12])):
                raise _refuse("log_rows")
    except (KeyError, ValueError, TypeError):
        raise _refuse("log_decisions") from None
    if seen != operations.keys():
        raise _refuse("log_decisions")
    return rows


def _publication_result(source, reader, tenant, result_id, position, committed_at, expected_result):
    with source.cursor(row_factory=dict_row) as cur:
        result = cur.execute("SELECT * FROM canonical.result_record WHERE tenant_id = %s AND result_id = %s",
                             (tenant, result_id)).fetchone()
        keys = cur.execute("SELECT * FROM canonical.key_inventory WHERE tenant_id = %s AND subject_ref = %s"
                           " AND key_kind = 'unit_data'", (tenant, result_id)).fetchall()
    common = {"tenant_id": tenant, "commit_position": position, "committed_at": committed_at}
    if result is None or not result.get("sealed") or result != {
        **common, "result_id": result_id, "operation": "archive_copy", "outcome": "committed",
        "error_code": None, "sealed": result["sealed"], "missing_since_restore": None, "receipt": None,
        "deletion_binding": None, "deletion_receipt": None, "related_revisions": [],
    } or len(keys) != 1:
        raise _refuse("archive_result")
    key = keys[0]
    scope = reader.scope_key_ref(source, _personal_scope(source, tenant))
    if not is_id(key.get("key_id")) or not key.get("wrapped_key") or key != {
        **common, "key_id": key["key_id"], "key_version": 1, "key_kind": "unit_data", "subject_ref": result_id,
        "wrapped_key": key["wrapped_key"], "scope_key_ref": scope,
        "copies": [{"wrapper": "kms", "identity": scope}], "state": "live", "destroyed_position": None,
        "unused_position": None, "wrapped_removed_position": None, "rotation_target": False,
    }:
        raise _refuse("archive_result")
    if reader.open_result(source, result_id, cache_keys=False) != expected_result:
        raise _refuse("archive_result")


def _suffix(source, selected, entries, rows, result_reader, *, tenant, name, position, committed_at, archive_target):
    manifest = selected.manifest
    suffix = entries[manifest["log"]["last"]:]
    if position != manifest["cut"] + 3 or len(suffix) != 6:
        raise _refuse("archive_suffix")
    if [e.body["kind"] for e in suffix] != ["archive_copy", "commit"] * 3:
        raise _refuse("archive_suffix")

    states = ("staged", "verified", "current")
    cut_at = datetime.fromisoformat(manifest["cut_at"])
    writer = None
    copy_fields = ("backup_id", "target_id")
    copy_identity = tuple(suffix[0].body["replayable_state"].get(k) for k in copy_fields)
    copy_id, target_id = copy_identity
    if (not all(is_id(v) for v in copy_identity) or target_id not in manifest["targets"]
            or (archive_target is not None and target_id != archive_target)):
        raise _refuse("archive_copy")
    result_ids = []
    targets = source.execute(
        "SELECT replica_enabled, targets FROM canonical.backup_config WHERE tenant_id = %s"
        " ORDER BY revision_no DESC LIMIT 1", (tenant,)
    ).fetchone()
    if (not targets or targets[0] is not False
            or sum(t.get("target_id") == target_id and t.get("class") == "local" for t in targets[1]) != 1):
        raise _refuse("archive_copy")
    validator = ArchiveCopy(tenant)
    try:
        for offset, (op, decided) in enumerate(zip(suffix[::2], suffix[1::2]), start=1):
            state = op.body["replayable_state"]
            prior = states[offset - 2] if offset > 1 else None
            principal = op.body["request_binding"]["principal"]
            validator.authorize(source, principal, state)
            arguments = {k: v for k, v in state.items() if k not in ("time", "backup_id")}
            if prior is not None:
                arguments["backup_id"] = copy_id
            validator.validate({**arguments, "prior_state": prior})
            if (decided.body["decides"] != op.position or decided.body["canonical_position"] != manifest["cut"] + offset
                    or op.body["preconditions"] != {"prior_state": prior}
                    or op.body["needed_refs"] != [] or op.body["allocated_ids"] != ([copy_id] if prior is None else [])
                    or decided.body.get("created") != op.body["allocated_ids"]
                    or tuple(state[k] for k in copy_fields) != copy_identity
                    or state["archive_id"] != selected.archive_id or state["name"] != name
                    or state["cut"] != manifest["cut"] or datetime.fromisoformat(state["cut_at"]) != cut_at
                    or state["closure"] != manifest["closure"] or state["may_exist"] is not True
                    or state["off_machine"] is not False or state["state"] != states[offset - 1]
                    or state.get("attempt") != ("succeeded" if offset == 3 else None)
                    or any(state.get(k) is not None for k in ("failure", "exit_basis", "rotation_due"))
                    or (writer is not None and principal != writer)):
                raise _refuse("archive_suffix")
            writer = principal
            result_id = decided.body["result_ref"]
            result_ids.append(result_id)
            _publication_result(source, result_reader, tenant, result_id, *rows[op.position][6:8],
                                {"backup_id": copy_id, "state": state["state"]})
    except (KeyError, TypeError, ValueError, InvalidTag, crypto.ScopeKeyAbsent, crypto.KmsUnavailable):
        raise _refuse("archive_result") from None
    if len(set(result_ids)) != 3 or rows[suffix[-2].position][7] != committed_at:
        raise _refuse("archive_suffix")
    with source.cursor(row_factory=dict_row) as cur:
        copy = cur.execute("SELECT * FROM canonical.backup_inventory WHERE tenant_id = %s AND backup_id = %s",
                           (tenant, copy_id)).fetchone()
    state_at = datetime.fromisoformat(suffix[-2].body["replayable_state"]["time"])
    if copy != {
        "backup_id": copy_id, "tenant_id": tenant, "commit_position": position, "committed_at": committed_at,
        "kind": "archive", "covered_positions": Range(manifest["cut"], manifest["cut"] + 1),
        "location": target_id, "rotation_due": None, "archive_id": selected.archive_id, "target": target_id,
        "name": name, "state": "current", "closure": manifest["closure"], "exit_basis": None,
        "state_at": state_at, "current_at": state_at, "cut_at": cut_at, "may_exist": True,
        "claimed_names": [name], "attempt": "succeeded", "attempt_at": state_at, "failure": None,
        "off_machine": False, "key_rewrite_position": None,
    }:
        raise _refuse("archive_copy")
    return copy_id, result_ids


def _projection(source, anchor, selected, copy_id, result_ids):
    """Stream exact canonical rows, removing just the independently matched four-table delta."""
    base = ("SELECT relname FROM pg_catalog.pg_class JOIN pg_catalog.pg_namespace ON pg_namespace.oid = relnamespace"
            " WHERE nspname = 'canonical' AND relkind IN ('r', 'p', 'f')")
    tables = set(selected.manifest["row_counts"])
    if any({r[0] for r in conn.execute(base)} != tables for conn in (source, anchor)):
        raise _refuse("archive_tables")
    last = selected.manifest["log"]["last"]
    exclusions = {
        "backup_inventory": (sql.SQL(" WHERE backup_id <> %s"), (copy_id,)),
        "idempotency": (sql.SQL(" WHERE ((result_ref, log_position) IN (VALUES (%s,%s), (%s,%s), (%s,%s))) IS NOT TRUE"),
                        tuple(field for pair in zip(result_ids, (last + 1, last + 3, last + 5)) for field in pair)),
        "key_inventory": (sql.SQL(" WHERE (subject_ref = ANY(%s) AND key_kind = 'unit_data') IS NOT TRUE"),
                          (result_ids,)),
        "result_record": (sql.SQL(" WHERE result_id <> ALL(%s)"), (result_ids,)),
    }
    for table in sorted(tables):
        query = sql.SQL("SELECT to_jsonb(t)::text COLLATE \"C\" FROM {} t").format(sql.Identifier("canonical", table))
        where, params = exclusions.get(table, (sql.SQL(""), ()))
        order = sql.SQL(" ORDER BY 1")
        count = 0
        with source.cursor(name="image_source_rows") as actual, anchor.cursor(name="image_anchor_rows") as expected:
            actual.execute(query + where + order, params)
            expected.execute(query + order)
            for left, right in zip_longest(actual, expected):
                if left != right:
                    raise _refuse("archive_projection")
                count += 1
        if count != selected.manifest["row_counts"][table]:
            raise _refuse("archive_projection")


def _payloads(source, selected, result_reader, store, tenant):
    if source.execute("SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = ANY(%s) LIMIT 1",
                      (tenant, list(LIVE_STATES))).fetchone():
        raise _refuse("pending_purge")
    live = {}
    removed = set()
    try:
        for revision, ref, tombstoned in source.execute(
            "SELECT e.revision_id, e.payload_ref, EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id)) FROM canonical.event e"
            " JOIN canonical.record r USING (tenant_id, revision_id) WHERE e.tenant_id = %s", (tenant,)
        ):
            unit, digest, run = parse_payload_ref(ref)
            if not is_id(unit) or not is_id(run) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
                raise _refuse("payload_binding")
            if tombstoned:
                removed.add(unit)
            elif unit in live:
                raise _refuse("payload_binding")
            else:
                live[unit] = digest, revision
        inventory = store.recovery_inventory()
        if inventory & removed or live.keys() & removed:
            raise _refuse("payload_deletion_residue")
        if removed and source.execute(
            "SELECT 1 FROM canonical.key_inventory WHERE tenant_id = %s AND key_kind = 'unit_data'"
            " AND subject_ref = ANY(%s) AND (state <> 'destroyed' OR octet_length(wrapped_key) <> 0) LIMIT 1",
            (tenant, sorted(removed)),
        ).fetchone():
            raise _refuse("payload_deletion_residue")
        if inventory != live.keys() or sorted(live) != sorted(selected.manifest["payload_units"]):
            # Schema 44 has no other admitted owner for a committed object.
            raise _refuse("payload_inventory")
        out = []
        for unit, (digest, revision) in sorted(live.items()):
            if selected.manifest["parts"].get(f"payloads/{unit}") != digest:
                raise _refuse("payload_binding")
            key = source.execute(
                "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                " WHERE tenant_id = %s AND subject_ref = %s AND key_kind = 'unit_data' AND state = 'live'",
                (tenant, unit),
            ).fetchone()
            if key is None:
                raise _refuse("payload_key")
            key_id, version, wrapped, scope = key
            ciphertext = store.get(unit, digest)
            unwrapped, _ = result_reader.unwrap_with_time(key_id, version, unit, wrapped, scope, cache=False)
            crypto.open_sealed(unwrapped, tenant, unit, "payload", ciphertext)
            out.append(Payload(unit, digest, revision, key_id, version))
        return tuple(out)
    except (OSError, ObjectUnavailable, ValueError, InvalidTag, crypto.ScopeKeyAbsent, crypto.KmsUnavailable):
        raise _refuse("payload_unverified") from None


def verify_starting_cut(source: psycopg.Connection, anchor: psycopg.Connection, *,
                        selected: archive.Validated, archive_name: str, original_log: bytes,
                        log_key: bytes, instance: str, result_reader: Committer, store: ObjectStore,
                        archive_target: str | None = None) -> StartingCut:
    """Compare the source with a private, verified archive load before any replay.

    Both connections already hold UTC read-only repeatable-read snapshots.
    The caller binds the anchor to an isolated load of this exact verified
    archive before replay and verifies target custody. With archive_target,
    the authenticated publication must name that configured target.
    The suffix proves record consistency. The pinned original writer and
    latest-position proof remain caller obligations.
    """
    _snapshot(source)
    _snapshot(anchor)
    manifest = selected.manifest
    tenant = manifest["tenant_id"]
    if (manifest["instance"] != instance or result_reader.tenant_id != tenant
            or manifest["effective_mode"] != "archive" or manifest["closure"] != {"closure": "closed"}
            or manifest["schema"] != [[m.version, m.digest()] for m in restore._source_stage_registry()]):
        raise _refuse("archive_identity")
    tenant_sql = ("SELECT tenant_id, last_position, last_committed_at,"
                  " to_jsonb(t) - 'last_position' - 'last_committed_at' FROM upms_meta.tenant t")
    frozen, saved = (conn.execute(tenant_sql).fetchall() for conn in (source, anchor))
    if (len(frozen) != 1 or len(saved) != 1 or frozen[0][0] != tenant or saved[0][0] != tenant
            or saved[0][1] != manifest["cut"] or frozen[0][3] != saved[0][3]
            or frozen[0][2] is None or saved[0][2] is None or saved[0][2] > frozen[0][2]):
        raise _refuse("archive_tenant")
    position, committed_at = frozen[0][1:3]
    prefix = Path(selected.part("log/log.bin")).read_bytes()
    entries = _chain(original_log, log_key)
    archived = _chain(prefix, log_key)
    if len(archived) != manifest["log"]["last"] or not original_log.startswith(prefix):
        raise _refuse("archive_log_prefix")
    rows = _log_rows(source, tenant, entries, position)
    _log_rows(anchor, tenant, archived, manifest["cut"])
    copy_id, result_ids = _suffix(source, selected, entries, rows, result_reader, tenant=tenant,
                                  name=archive_name, position=position, committed_at=committed_at,
                                  archive_target=archive_target)
    _projection(source, anchor, selected, copy_id, result_ids)
    payloads = _payloads(source, selected, result_reader, store, tenant)
    return StartingCut(position, committed_at, len(entries), entries[-1].digest, sha256(original_log).hexdigest(),
                       selected.archive_id, payloads)
