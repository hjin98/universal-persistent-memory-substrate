"""The direct owner's CLI across interrupted replies and startup diagnostics."""
from contextlib import redirect_stderr, redirect_stdout
import argparse
import io
import json
import re
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from upms import cli, daemon, protocol, refsize, release, restore_command
from upms.errors import UpmsError
from upms.ids import new_id

from .test_daemon import DaemonCase, UNIX, use_synchronous_disk_sample


@unittest.skipUnless(UNIX, "needs Unix-domain sockets")
class CliFixture(DaemonCase):
    def run_cli(self, *args, transmitter="cli", entered="", terminal=False, lose=None, truncated=False):
        """Keep a real connection through preview, send controls and confirmation."""
        front, back = socket.socketpair()
        front.settimeout(15)
        server = threading.Thread(target=self.d._serve_socket, args=(back,), daemon=True)
        server.start()

        class FixtureClient(cli.Client):
            def connect(self):
                self._sock = front
                self._r, self._w = front.makefile("rb"), front.makefile("wb")
                self.hello = self._exchange(self.greeting())["result"]
                return self

            def _exchange(self, request, **options):
                answer = super()._exchange(request, **options)
                if request["op"] == lose:
                    self.close()
                    if truncated:
                        return protocol.read_frame(io.BytesIO(b'{"id":'))
                    return None
                return answer

        client = FixtureClient(self.cfg.socket, self.secret["owner"], self.secret[transmitter])
        out, err, stdin = io.StringIO(), io.StringIO(), io.StringIO(entered)
        try:
            with (patch.object(cli, "_client", return_value=client),
                  patch.object(cli.config, "load", return_value=self.cfg),
                  patch("sys.stdin", stdin), patch.object(stdin, "isatty", return_value=terminal),
                  patch.object(out, "isatty", return_value=terminal),
                  patch.object(err, "isatty", return_value=terminal),
                  # The reader needs a real terminal, which tests/test_terminal.py gives it.
                  patch.object(cli.terminal, "read", side_effect=lambda *_, **__: (stdin.read(), None)),
                  redirect_stdout(out), redirect_stderr(err)):
                code = cli.main(["--config", "fixture", *args])
        finally:
            client.close()
            front.close()
            server.join(5)
            self.assertFalse(server.is_alive())
        return code, out.getvalue(), err.getvalue()

    def event_count(self):
        return self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,))[0][0]

    def reported_request(self, error):
        match = re.search(r"--request-id ([a-z2-7]{26})", error)
        self.assertIsNotNone(match, error)
        return match[1]


class OwnerCLI(CliFixture):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.inst.close()
        cls.inst.store.close()
        cls.inst = daemon.Instance(cls.cfg, core_conninfo=cls.core_dsn, kms=cls.kms, sizer=cls.sizer)
        use_synchronous_disk_sample(cls.inst)
        cls.inst.start()
        cls.d = daemon.Daemon(cls.inst)
        cls.d.recheck_configuration()

    def test_p75_backup_retry_uses_original_settings(self):
        with patch.object(cli.getpass, "getpass", return_value=self.secret["owner"].hex()):
            code, _, error = self.run_cli("backup", "disable", "--reason", "fixture operation",
                                          terminal=True, lose="backup_config_set")
            self.assertEqual(code, 1)
            request = self.reported_request(error)
            self.assertIn("backup retry", error)
            self.assertNotIn(self.secret["owner"].hex(), error)
            settings = next(line for line in error.splitlines() if line.startswith("{"))
            self.assertEqual(json.loads(settings), {"expected_revision": 0, "targets": []})
            code, before, error = self.run_cli("backup", "status")
            self.assertEqual(code, 0, error)
            revision = json.loads(before)["configuration"]["revision_no"]
            self.assertGreater(revision, 0)
            code, output, error = self.run_cli("backup", "retry", "--reason", "fixture operation",
                                              "--request-id", request, entered=settings + "\n", terminal=True)
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["revision_no"], revision)

    def test_p75_lost_add_reuses_the_committed_request(self):
        before = self.event_count()
        args = ("add", "A disposable record whose reply is lost.")
        with patch.object(release, "account", side_effect=UpmsError("release_unavailable")):
            code, output, error = self.run_cli(*args)
        self.assertEqual((code, output, self.event_count()), (1, "", before + 1))
        saved, = self.sql(
            "SELECT revision_id FROM canonical.event WHERE tenant_id = %s ORDER BY commit_position DESC LIMIT 1",
            (self.tenant,))[0]
        request = self.reported_request(error)
        code, result, error = self.run_cli("add", "--request-id", request, args[1])
        self.assertEqual(code, 0, error)
        self.assertEqual(result, saved + "\n")
        self.assertEqual((error, self.event_count()), ("", before + 1))

    def test_p75_connection_loss_repeats_the_same_file(self):
        before = self.event_count()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.txt"
            for number, error_type in enumerate(("ConnectionError", "ProtocolError")):
                with self.subTest(error_type=error_type):
                    path.write_text(f"Disposable file for connection cut {number}.")
                    args = ("add", "--file", str(path))
                    code, _, error = self.run_cli(*args, lose="capture_direct", truncated=bool(number))
                    self.assertEqual((code, self.event_count()), (1, before + number + 1))
                    self.assertIn(error_type, error)
                    request = self.reported_request(error)
                    self.assertNotIn(str(path), error)
                    self.assertEqual(self.run_cli(*args, "--request-id", request)[0], 0)
                    path.write_text("Changed file")
                    altered = self.run_cli(*args, "--request-id", request)
                    self.assertEqual(altered[0], 1)
                    self.assertIn("idempotency_conflict", altered[2])
                    self.assertEqual(self.event_count(), before + number + 1)

    def test_p75_lifecycle_retry_keeps_its_json_binding(self):
        for command in ("correct", "redact"):
            with self.subTest(command=command):
                _, original, _ = self.run_cli("add", "Keep this fragment and remove these words.")
                before = self.event_count()
                revision = original.strip()
                fields = ({"target_revision": revision, "replacement": "Updated fragment."} if command == "correct"
                          else {"event_revision": revision, "remove_spans": [{"byte_start": 19, "byte_end": 35}]})
                entered = json.dumps(fields)
                if command == "correct":
                    # A provisional reply from the decision layer, through the real refusal envelope.
                    def pending(**kwargs):
                        raise UpmsError("pending", request_id=kwargs["request_id"])

                    with patch.object(self.inst.logged, "run", side_effect=pending):
                        code, _, error = self.run_cli(command, entered=entered)
                    self.assertEqual((code, self.event_count()), (1, before))
                    self.assertIn("pending", error)
                else:
                    code, _, error = self.run_cli(command, entered=entered, lose="redact")
                    self.assertEqual((code, self.event_count()), (1, before + 1))
                request = self.reported_request(error)
                retry_fields = {**fields, "request_id": request}
                code, output, error = self.run_cli(command, entered=json.dumps(retry_fields))
                self.assertEqual(code, 0, error)
                result = json.loads(output)["result"]
                self.assertEqual(result["status"], "applied")
                code, output, error = self.run_cli(command, "--request-id", request, entered=entered)
                self.assertEqual(code, 0, error)
                self.assertEqual(json.loads(output)["result"]["revision_id"], result["revision_id"])
                told = [line for line in error.splitlines() if not line.startswith("upmsd: barrier ")]     # the daemon's
                self.assertEqual((told, self.event_count()), ([], before + 1))

    def test_p75_json_fields_reach_the_operation_validator(self):
        _, revision, _ = self.run_cli("add", "An invalid correction must leave this record alone.")
        before = self.event_count()
        fields = {"target_revision": revision.strip(), "replacement": "Unapproved replacement.",
                  "retry": "not a correction field", "render": "also not a correction field"}
        code, _, error = self.run_cli("correct", entered=json.dumps(fields))
        self.assertEqual(code, 1)
        self.assertIn("refused", error)
        self.assertEqual(self.event_count(), before)

    def test_p75_delete_retries_preview_and_confirmation_separately(self):
        self.assertEqual(self.run_cli("add", "A second record that stays in this scope.")[0], 0)
        _, target, _ = self.run_cli("add", "Disposable deletion target for a lost reply.")
        args = ("delete", target.strip())
        code, output, error = self.run_cli(*args, lose="delete_preview")
        self.assertEqual((code, output), (1, ""))
        preview_id = self.reported_request(error)
        code, output, error = self.run_cli(*args, "--request-id", preview_id, terminal=True,
                                          entered="yes\n", lose="delete_confirm")
        self.assertEqual(code, 1)
        confirmation_id = self.reported_request(error)
        self.assertNotEqual(confirmation_id, preview_id)
        self.assertIn("delete --retry-confirmation", error)
        token = next(json.loads(line)["confirmation_token"] for line in output.splitlines()
                     if line.startswith("{") and "confirmation_token" in line
                     and "confirmation_token" in json.loads(line))
        deletions = "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
        before = self.sql(deletions, (self.tenant,))
        self.assertEqual(len(before), 1)
        with patch.object(cli.getpass, "getpass", return_value=token):
            code, output, error = self.run_cli("delete", "--retry-confirmation", "--request-id", confirmation_id,
                                              terminal=True, entered="yes\n")
        self.assertEqual(code, 0, error)
        self.assertIn(before[0][0], output)
        self.assertEqual(self.sql(deletions, (self.tenant,)), before)
        self.assertEqual(self.sql(
            "SELECT operation, count(*) FROM canonical.idempotency WHERE tenant_id = %s"
            " AND operation IN ('delete_preview', 'deletion_barrier', 'deletion_schedule')"
            " GROUP BY operation ORDER BY operation", (self.tenant,)),
            [("delete_preview", 1), ("deletion_barrier", 1)])


class MissingEncoding(CliFixture):
    sizer = None
    problem = "is missing"

    def test_p75_status_names_the_encoding_file_and_repair(self):
        code, output, error = self.run_cli("status")
        self.assertEqual(code, 0)
        status = json.loads(output)
        self.assertNotIn("tokenizer", status)
        self.assertIn("tokenizer/o200k_base.tiktoken", error)
        self.assertIn(self.problem, error)
        self.assertIn("restart upmsd", error)
        self.assertEqual(len(error.strip().splitlines()), 1)
        self.assertNotIn(self.cfg.data_dir, error)
        code, _, agent_error = self.run_cli("status", transmitter="mcp")
        self.assertEqual(code, 1)
        self.assertNotIn("tiktoken", agent_error)
        before = self.event_count()
        code, _, error = self.run_cli("add", "No accounting means no saved record.")
        self.assertEqual((code, self.event_count()), (1, before))
        self.assertIn("release_unavailable", error)


class WrongEncoding(MissingEncoding):
    problem = "is the wrong file"

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wrong.tiktoken"
            path.write_text("This fixture is intentionally not the pinned encoding.")
            with patch.object(refsize, "default_path", return_value=path):
                super().setUpClass()


class ControlHelp(unittest.TestCase):
    def test_rp75_the_notice_names_the_file_by_its_digest_and_a_missing_library(self):
        with self.assertRaisesRegex(refsize.TokenizerUnavailable, refsize.ENCODING_SHA256):
            refsize.ReferenceTokens("no such file")
        with patch.dict("sys.modules", tiktoken=None), self.assertRaisesRegex(
                refsize.TokenizerUnavailable, f"Install tiktoken {refsize.TIKTOKEN_VERSION}"):
            refsize.ReferenceTokens("no such file")

    def test_p75_pending_index_rotation_explains_how_to_retry(self):
        client = MagicMock()
        client.__enter__.return_value = client
        client.call.side_effect = [{"state": "pending", "key_version": 2}, {"state": "published", "key_version": 2}]
        output, error = io.StringIO(), io.StringIO()
        args = ["keys", "rotate-index"]
        with (patch.object(cli, "_client", return_value=client), patch.object(cli.config, "load"),
              redirect_stdout(output), redirect_stderr(error)):
            self.assertEqual(cli.main(args), 0)
            receipt = json.loads(output.getvalue())
            request = receipt["request_id"]
            self.assertIn("--request-id " + request, error.getvalue())
            self.assertEqual(cli.main([*args, "--request-id", request]), 0)
        self.assertEqual(client.call.call_args_list[0], client.call.call_args_list[1])

    def test_p75_pending_rebuild_offers_its_original_request_id(self):
        client = MagicMock()
        client.__enter__.return_value = client
        client.call.side_effect = [{"state": "pending"}, {"state": "published"}]
        output, error = io.StringIO(), io.StringIO()
        args = ["rebuild", "--tier", "E1"]
        with (patch.object(cli, "_client", return_value=client),
              patch.object(cli.config, "load"), patch.object(cli.time, "monotonic", side_effect=[0, 61, 61]),
              redirect_stdout(output), redirect_stderr(error)):
            self.assertEqual(cli.main(args), 1)
            request = re.search(r"--request-id ([a-z2-7]{26})", error.getvalue())
            self.assertIsNotNone(request, error.getvalue())
            self.assertEqual(cli.main([*args, "--request-id", request[1]]), 0)
        self.assertEqual(client.call.call_args_list[0], client.call.call_args_list[1])

    def test_p80_every_command_says_what_it_does(self):
        def commands(parser, path=()):
            for action in parser._actions:
                if isinstance(action, argparse._SubParsersAction):
                    about = {choice.dest: choice.help for choice in action._choices_actions}
                    for name, child in action.choices.items():
                        yield " ".join((*path, name)), about.get(name)
                        yield from commands(child, (*path, name))

        with patch.object(argparse.ArgumentParser, "parse_args", autospec=True, side_effect=SystemExit) as parsed, \
                self.assertRaises(SystemExit):
            cli.main([])
        found = dict(commands(parsed.call_args.args[0]))
        self.assertLessEqual({"init", "ping", "deletion attest-copy", "keys rotate-scope", "backup target remove"}, set(found))
        self.assertEqual([name for name, about in found.items() if not about], [])

    def test_p75_unbound_controls_say_to_check_state_first(self):
        for command in ("approve", "keys rotate-scope", "backup run", "backup reconcile", "backup inventory",
                        "backup enable", "backup new-recovery-key", "restore"):
            with self.subTest(command=command):
                output = io.StringIO()
                with redirect_stdout(output), self.assertRaises(SystemExit) as parsed:
                    cli.main([*command.split(), "--help"])
                self.assertEqual(parsed.exception.code, 0)
                self.assertIn("check the state", " ".join(output.getvalue().split()))
                if command != "restore":
                    self.assertNotIn("--request-id", output.getvalue())

    def test_p75_restore_review_repeats_the_original_bindings(self):
        scope, restore_id = new_id(), new_id()
        client = Mock()
        offered = {"restore_id": restore_id, "eligible_processors": [], "permission_entries": [],
                   "default_session_grant": {}}
        client.call.side_effect = [offered, UpmsError("release_unavailable"),
                                   {**offered, "restore_id": None}, {"outcome": "committed"}]
        args = SimpleNamespace(action="review", subject=scope, reason="fixture", review_settings=None,
                               request_id=None, retry_settings=False)
        output, error = io.StringIO(), io.StringIO()
        with (patch.object(restore_command, "_approved", return_value=True),
              patch.object(cli, "_backup_authorization", return_value={"credential": "fixture", "reason": "fixture"}),
              redirect_stdout(output), redirect_stderr(error)):
            with self.assertRaises(UpmsError):
                cli._restore_owner(client, args)
            request = re.search(r"--request-id ([a-z2-7]{26})", error.getvalue())
            self.assertIsNotNone(request, error.getvalue())
            settings = json.loads(error.getvalue().splitlines()[-1])
            self.assertEqual(settings["restore_id"], restore_id)
            self.assertNotIn("credential", settings)
            args.request_id, args.retry_settings = request[1], True
            with patch("sys.stdin", io.StringIO(json.dumps(settings))):
                self.assertEqual(cli._restore_owner(client, args), 0)
        calls = client.call.call_args_list
        self.assertEqual(calls[3], calls[1])
