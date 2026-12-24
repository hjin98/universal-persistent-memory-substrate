"""Deterministic structural and inventory probes for increment 16c-8a."""
import argparse
from contextlib import nullcontext, redirect_stderr
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from threading import Event
from time import monotonic
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools import dependency_gate
from upms import archive_ops, cli, config, crypto, daemon, e2, embedding, eq, index, lexical, mcp, objectstore
from upms import worker
from upms.lexical import Lease

from .test_daemon import make_config


def _worker_lease_probe(mode):
    """Real worker, builders and watchdog. Scale only the lease provider and work stimulus."""
    count, lifetime, margin = (1, 0.8, 0.4) if mode == "seal" else (18, 0.6, 0.25)
    spans = [lexical.Span("revision", i, 1, "fixture", i, i + 1, "en", "Latn")
             for i in range(count)]
    index_deadlines = []
    staged = []
    previous = index.Segment("prior", "scope", 1, 1, 1, embedding.SERVED.identity, tier="A")

    class Client:
        def call(self, operation, **args):
            if operation == "index_fields":
                fields = ({"tags": [], "insertions": [], "declarations": []} if "unit" in args else
                          {"excluded": [], "body_cap": 1 << 16, "carry": [vars(previous)]})
                return {"chunk": json.dumps(fields).encode().hex(), "next_offset": None}
            assert operation == "index_key"
            if (mode == "carry" and "prior" not in args
                    or mode == "renew" and "unit" not in args and index_deadlines):
                print(f"r2_reason={mode}_replacement_blocked", flush=True)
                Event().wait()
            deadline = monotonic() + (20 if "unit" in args else lifetime)
            if "unit" not in args:
                index_deadlines.append(deadline)
            return {"key": bytes(32).hex(), "deadline": deadline}

    class Connection:
        def transaction(self, *, force_rollback):
            return nullcontext()

        def execute(self, statement, args=()):
            if statement.startswith("INSERT INTO"):
                staged.append(args[-1])

    def read_payload(*args):
        if mode == "stall":
            print("r2_reason=payload_read_blocked", flush=True)
            Event().wait()
        return b"a" * count

    def work(fn, duration):
        def analyze(*args):
            # Bounded CPU work on the real clock, standing in for span analysis.
            end = monotonic() + duration
            while monotonic() < end:
                pass
            return fn(*args)
        return analyze

    tier = "A" if mode == "carry" else "E2" if mode == "E2" else "E1"
    version = {"A": embedding.SERVED.identity, "E2": eq.VERSION, "E1": "1"}[tier]
    segment = index.Segment("segment", "scope", 1, 1, 1, version, tier=tier)
    with (patch.object(worker, "LEASE_RENEWAL_MARGIN", margin, create=True),
          patch.object(lexical, "spans", return_value=spans),
          patch.object(lexical, "payload", side_effect=read_payload),
          patch.object(lexical, "analyze_span", side_effect=work(lexical.analyze_span, 0.55 if mode == "seal" else 0.075)),
          patch.object(e2, "sources", side_effect=work(e2.sources, 0.075)),
          patch.object(index.Builder, "seal", work(index.Builder.seal, 0.35) if mode == "seal" else index.Builder.seal)):
        builder = worker.Worker("tenant", None, None, Client(), model=SimpleNamespace(get=lambda: None))
        result = builder._stage(Connection(), segment)
    assert staged and not result, "r2_reason=span_failed_or_unstaged"
    stats = index.decode("tenant", segment, index.STATISTICS, bytes(32), staged[0])
    assert stats["spans"] == count, "r2_reason=span_missing_from_staged_body"
    assert len(index_deadlines) > 1 and monotonic() > index_deadlines[0], "r2_reason=original_lease_not_crossed"


def _command_tree():
    """The commands of ``upms`` as its own parser holds them: name to subparser."""
    class Built(Exception):
        pass

    def built(parser, *_):
        raise Built(parser)

    with patch.object(argparse.ArgumentParser, "parse_args", built), patch.object(cli, "disable_dumps"):
        try:
            cli.main([])
        except Built as stopped:
            return _subcommands(stopped.args[0])
    raise AssertionError("upms built no parser")


def _subcommands(parser):
    return {name: child for action in parser._actions if isinstance(action.choices, dict)
            for name, child in action.choices.items()}


def _command_names(parser):
    for action in parser._actions:
        yield from action.option_strings or [action.dest]
        yield from map(str, action.choices or ())
    for child in _subcommands(parser).values():
        yield from _command_names(child)


def _schema_names(schema):
    if isinstance(schema, dict):
        yield from schema.get("properties", ())
        yield from schema.get("enum", ())
    for value in schema.values() if isinstance(schema, dict) else schema if isinstance(schema, list) else ():
        yield from _schema_names(value)


def _migrations():
    root = Path(worker.__file__).parent / "db" / "migrations"
    return "\n".join(re.sub(r"--[^\n]*", "", path.read_text()) for path in sorted(root.glob("*.sql")))


def _allowed_values(column):
    return {value for values in re.findall(rf"\b{column}\s+IN\s*\(([^)]*)\)", _migrations())
            for value in re.findall(r"'([^']*)'", values)}


def _offered_names():
    """Every name through which the product offers something, by place (D1 §11's "product surfaces")."""
    commands = _command_tree()
    return {
        "tools": {tool["name"] for tool in mcp.TOOLS}
                 | {name for tool in mcp.TOOLS for name in _schema_names(tool["inputSchema"])},
        "commands": set(commands) | {name for child in commands.values() for name in _command_names(child)},
        "daemon operations": set(daemon.OPERATIONS),
        # Tables, columns and the values that their checks allow.
        "stored names": set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", _migrations())),
        "configuration keys": set(config._TOP),
    }


class Structural(unittest.TestCase):
    def lease_process(self, mode, expected, checkpoint=None):
        program = "import sys; from tests.test_increment16c8a import _worker_lease_probe; _worker_lease_probe(sys.argv[1])"
        with subprocess.Popen([sys.executable, "-B", "-c", program, mode], stdout=subprocess.PIPE) as process:
            try:
                output, _ = process.communicate(timeout=6)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                self.fail(f"r2_reason={mode.lower()}_watchdog_did_not_exit")
        self.assertEqual(process.returncode, expected, f"r2_reason={mode.lower()}_unexpected_worker_exit")
        if checkpoint is not None:
            self.assertIn(checkpoint, output, "r2_reason=worker_did_not_reach_stall")

    def test_S7_r2_healthy_builds_cross_lease_without_key_failures_and_stall_exits(self):
        for tier in ("E1", "E2"):
            with self.subTest(tier=tier):
                self.lease_process(tier, 0)
        self.lease_process("stall", 124, b"payload_read_blocked")

    def test_S7_r2_sealing_renews_and_blocked_renewal_keeps_old_deadline(self):
        self.lease_process("seal", 0)
        self.lease_process("renew", 124, b"renew_replacement_blocked")

    def test_S7_r2_prior_key_is_watched_while_a_carry_replacement_blocks(self):
        self.lease_process("carry", 124, b"carry_replacement_blocked")

    def test_S7_watchdog_uses_original_unwrap_deadline_without_grace(self):
        # Simulate a worker blocked with a unit key and a later-expiring index key.
        # The fake condition advances the clock exactly to the authorized deadline.
        stamps = iter((100.0, 160.0))
        watchdog = worker._LeaseWatchdog(lambda: next(stamps))
        unit = Lease(bytes(32), 160.0)
        index = Lease(bytes(32), 175.0)
        watchdog.hold(unit, index)
        with patch.object(watchdog._condition, "wait",
                          side_effect=lambda delay: self.assertEqual(delay, 60.0)) as wait, \
                patch.object(worker.os, "_exit") as terminate:
            watchdog._watch()
        wait.assert_called_once_with(60.0)
        terminate.assert_called_once_with(124)

    def test_S8_W26_the_product_offers_no_unaccepted_surface_of_d1_section_11(self):
        """D1 1.22 §11 names 16 surfaces beyond the deliverable. D-123 accepts the restore coverage line, the
        "cites a withdrawn record" label, and of the decision status only `reported` and `recorded`. This looks
        for the others in every name that the product offers. Open point F-W26-01, not decided here: whether the
        `deleted` status of a history is the surface "deletion and withdrawal markers"."""
        surfaces = {
            "question pages and the understanding section": "question|understanding",
            "standing report": "standing", "fact-check results": "(?<!arti)fact|assess|verdict|judg",
            "retraction impact view": "impact|obligation", "retention recommendation queue": "recommend|retention",
            "masked review packages, block and return": "mask|blind|package|block_and",
            "decision status beyond D-123": "validated|awaiting|signature|sign_?off|late_|dissent",
            "fields of anonymous-review records": "anonym|pseudonym|participant",
            "target withdrawn, not re-examined": "re_?examin", "objection coverage": "objection",
            "its shared-copy form": "shared|sharing", "resolved by assessment at": "resolved_by|disput",
            "appointment-refusal warning": "appoint|critic|critique",
        }
        # D4 §5.2 gives a checkpoint these two lists, in its writer's own words.
        checkpoint_lists = {"open_questions", "obligation_refs"}
        offered = _offered_names()
        for place, names in offered.items():
            for surface, words in surfaces.items():
                with self.subTest(place=place, surface=surface):
                    self.assertEqual({name for name in names - checkpoint_lists
                                      if re.search(words, name.lower().replace("-", "_"))}, set())
        # A surface under any other name would need a tool, a command or a kind of record that D4 does not name.
        self.assertEqual({name.removeprefix("upms_") for name in offered["tools"] if name.startswith("upms_")}, {
            "search", "discover", "get_context", "get_overview", "expand", "get_evidence", "get_history", "save_note",
            "save_checkpoint", "record_coordination", "close_coordination", "add_rendering", "correct", "suppress",
            "lift_suppression", "redact", "delete_preview", "delete_confirm", "cancel_deletion", "deletion_status",
            "explain_access"})                                                                      # D4 §19
        self.assertEqual(set(_command_tree()) - {
            "init", "add", "search", "discover", "overview", "context", "history", "correct", "suppress", "redact",
            "delete", "cancel-deletion", "deletion-status", "explain-access", "explain-capture", "approve",
            "set-permissions", "set-session-grant", "config", "backup", "restore", "deletion", "rebuild", "status",
            "hostcheck"}, {                                                                         # D4 §20
            # Commands that §20 does not list; each enters an operation that D4 names in another section.
            "save-checkpoint", "record-coordination", "close-coordination", "lift-suppression", "evidence", "expand",
            "set-scope-config", "add-restriction-tag", "keys", "ping", "upgrade"})
        self.assertEqual(_allowed_values("coord_kind"), {"decision", "commitment", "blocker", "ownership_claim",
                                                         "interface_agreement"})                    # D4 §5.2
        self.assertEqual(_allowed_values("decision_status"), {"reported", "recorded"})              # D-123

    def test_V68_wrong_owner_object_store_rejected_before_chmod(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "objects"
            root.mkdir(mode=0o755)
            stat_path = os.stat

            def wrong_owner(path, *args, **kwargs):
                info = stat_path(path, *args, **kwargs)
                if path == str(root):
                    return SimpleNamespace(st_mode=info.st_mode, st_uid=info.st_uid + 1)
                return info

            with patch.object(objectstore.os, "stat", side_effect=wrong_owner):
                with self.assertRaises(PermissionError):
                    objectstore.ObjectStore(str(root)).close()
            self.assertEqual(stat.S_IMODE(root.stat().st_mode), 0o755)

    def test_V68_r2_symlink_store_and_staging_refused_before_target_chmod(self):
        for link_child in (False, True):
            with self.subTest(link_child=link_child), tempfile.TemporaryDirectory() as directory:
                parent = Path(directory)
                target, root = parent / "target", parent / "store"
                target.mkdir()
                target.chmod(0o755)
                if link_child:
                    root.mkdir()
                link = root / "staging" if link_child else root
                link.symlink_to(target, target_is_directory=True)
                with self.assertRaisesRegex(PermissionError, "must be owned", msg="r2_reason=symlink_bypassed_owner_check"):
                    objectstore.ObjectStore(str(root)).close()
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o755)

    def test_V68_wrong_owner_daemon_socket_directory_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            cfg = make_config(directory, "synthetic")
            parent = Path(cfg.socket).parent
            parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            instance = SimpleNamespace(cfg=cfg)
            owner = os.geteuid()
            binder = SimpleNamespace(instance=instance, owner_uid=owner + 1)
            with patch.object(daemon.socket, "socket") as open_socket:
                with self.assertRaisesRegex(RuntimeError, "socket.s directory"):
                    daemon.Daemon.bind(binder)
            open_socket.assert_not_called()

    def test_S7_backup_process_never_opens_kms_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "probe-result"
            cfg = make_config(directory, "synthetic")
            keys = Path(cfg.key_store).parent
            keys.mkdir(mode=0o700, parents=True)
            crypto.LocalKeyStore.create_new(cfg.key_store)
            private = Path(cfg.owner_dir) / "backup"
            private.mkdir(mode=0o700, parents=True)
            rclone = private / "rclone.conf"
            rclone.write_text("[fixture]\ntype = local\n")
            rclone.chmod(0o600)
            # Record counts only. The credential variables are empty sentinels.
            (root / "sitecustomize.py").write_text(f"""
import atexit
import os
from pathlib import Path
import sys

counts = [0, 0, sum(name in os.environ for name in ('BAO_TOKEN', 'VAULT_TOKEN', 'UPMS_KMS_TOKEN'))]
def audit(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes)):
        path = os.path.abspath(os.fsdecode(args[0]))
        counts[0] += path == {str(rclone)!r}
        counts[1] += os.path.commonpath([path, {str(keys)!r}]) == {str(keys)!r}

sys.addaudithook(audit)
atexit.register(lambda: Path({str(marker)!r}).write_text(' '.join(map(str, counts))))
""")
            prior = os.environ.get("PYTHONPATH", "")
            import_root = str(Path(worker.__file__).resolve().parent.parent)
            path = os.pathsep.join((str(root), import_root, prior))
            archive = archive_ops.ArchiveOperations(SimpleNamespace(cfg=cfg), "fixture", log=lambda **_: None)
            with (patch.dict(os.environ, {"PYTHONPATH": path, "BAO_TOKEN": "", "VAULT_TOKEN": "",
                                         "UPMS_KMS_TOKEN": ""}),
                  (root / "lock").open("wb") as lock,
                  archive._transfer(lock.fileno()) as transfer):
                self.assertIsNotNone(transfer.process)
            self.assertEqual(transfer.process.returncode, 0)
            config_reads, key_opens, env_names = map(int, marker.read_text().split())
            self.assertEqual((key_opens, env_names), (0, 0), "r2_reason=backup_received_kms_access")
            self.assertGreater(config_reads, 0, "r2_reason=backup_did_not_open_configuration")

    def test_W1_real_lock_checks_local_inventory_and_refuses_missing_binary_pins(self):
        lock_path = Path(dependency_gate.__file__).with_name("dependencies.lock.json")
        lock = json.loads(lock_path.read_text())
        current = dependency_gate.inventory()
        for name in ("python:onnxruntime", "jieba:dictionary", "lingua:models", "e5:onnx",
                     "e5:tokenizer", "tiktoken:o200k_base", "builtin:postgres"):
            self.assertRegex(lock["pins"][name]["sha256"], r"^[0-9a-f]{64}$")
        # In a development environment the actual lock may be incomplete or
        # differ from a local inventory. Exercise the real verify-build entry
        # point against this same locally collected inventory.
        stderr = io.StringIO()
        with patch.object(dependency_gate, "inventory", return_value=current), redirect_stderr(stderr):
            outcome = dependency_gate.main(["verify-build", str(lock_path)])
        if lock["missing"]:
            with self.assertRaisesRegex(ValueError, "inventory incomplete"):
                dependency_gate._verified_pins(lock, lock)
        if lock["missing"] or current["missing"] or lock["pins"] != current["pins"]:
            self.assertEqual(outcome, 1)
            self.assertIn("dependency verification refused", stderr.getvalue())
        else:
            self.assertEqual(outcome, 0)
