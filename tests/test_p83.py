"""D4 0.86 §§5.2, 6.2, 6.4, 8.2, 8.4, 12.3, 18 and evidence 1.90 POS-1."""
import io
import json
import os
import socket
import threading
import unittest
from contextlib import contextmanager, nullcontext, redirect_stderr
from unittest.mock import Mock, patch

from upms import authz, capture, cli, daemon, mcp, protocol, reads, rendering, scope_controls, tokens, worker
from upms.client import Client, IndexClient
from upms.errors import UpmsError
from upms.ids import new_id

from .test_daemon import UNIX
from . import test_coordination, test_index_e2, test_restore, test_session_capture

NONE = [{"kind": "none"}]
SHAPE = "AKIA" + "A" * 16
LANGUAGE_SHAPE = "x-xoxb-abcdefgh-abcdefgh"
NEVER_STORE = {"error": "never_store_match", "category": "aws_access_key_id"}
BAD_DECLARATION = {"error": "capture_rejected", "reason": "declaration_kind"}


class Capture(test_session_capture.CaptureCase):
    adapter = True

    def test_p83_declarations_checked_before_each_write(self):
        source = self.direct("source text")
        cli, adapter = self.connection("cli"), self.connection("capture")
        common = {"text": "harmless"}
        calls = [
            (self.mcp, "save_note", common),
            (cli, "capture_direct", common),
            (adapter, "capture_turn", {**common, "session_id": self.mcp.session_id, "role": "agent"}),
            (self.mcp, "add_rendering", {"of_revision": source, "of_span": 0, "edits": [
                {"insert_at": 0, "text": "A ", "basis": "authored", "link_ref": source}]}),
            (self.mcp, "save_checkpoint", test_session_capture.fields()),
            (cli, "save_checkpoint", test_session_capture.fields()),
        ]
        cases = [
            ([{"kind": "index_term", "term": SHAPE}], NEVER_STORE),
            ([{"kind": "index_term", "term": "memory", "mention": SHAPE}], NEVER_STORE),
            ([{"kind": "index_term", "term": "\0" + SHAPE}], NEVER_STORE),
            ([{"kind": "index_term"}], BAD_DECLARATION),
            ([{"kind": "index_term", "term": "memory", "unknown": "field"}], BAD_DECLARATION),
            ([{"kind": "index_term", "term": "memory", "mention": 5}], BAD_DECLARATION),
            ([*NONE, {"kind": "index_term", "term": "memory"}], BAD_DECLARATION),
        ]
        before = self.sql("SELECT count(*) FROM canonical.event")
        for conn, op, fields in calls:
            for declarations, error in cases:
                with self.subTest(op=op, transmitter=conn.transmitter_name, case=cases.index((declarations, error))):
                    try:
                        reply = self.ok(conn, op, request_id=new_id(), declarations=declarations, **fields)
                    except (TypeError, AttributeError) as error:
                        self.fail(f"declaration escaped as {type(error).__name__}")
                    observed = self.envelope(reply)["error"] if "envelope" in reply else reply["result"]
                    self.assertEqual(observed, error)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)
        for conn, op, fields in calls:
            with self.subTest(op=op, transmitter=conn.transmitter_name):
                reply = self.ok(conn, op, request_id=new_id(), declarations=NONE, **fields)
                result = self.envelope(reply) if "envelope" in reply else reply
                self.assertIn("revision_id", result["result"])

    def test_p83_unreadable_declaration_stays_out_of_staging(self):
        with patch.object(self.inst.store, "stage", wraps=self.inst.store.stage) as stage:
            error = self.note(text="safe", declarations=[{"kind": "referent", "referent_ref": new_id()}])["error"]
        self.assertEqual(error, {"error": "declaration_referent_unreadable"})
        stage.assert_not_called()

    def test_p83_checkpoint_preserves_binding_for_invalid_wire_values(self):
        args = {"request_id": new_id(), "declarations": NONE}
        fields = test_session_capture.fields()
        with patch("upms.daemon.delivery.task_ref_fits", side_effect=AssertionError("invalid task was sized")):
            error = self.checkpoint({**fields, "task_ref": "\ud800"}, **args)["error"]
        self.assertEqual(error, {"error": "plan_invalid", "reason": "task_ref"})
        self.assertEqual(self.checkpoint(fields, **args)["error"], {"error": "idempotency_conflict"})
        args["request_id"] = new_id()
        self.assertEqual(self.checkpoint({**fields, "confirmed_work": 1.5}, **args)["error"],
                         {"error": "capture_rejected", "reason": "confirmed_work"})
        self.assertEqual(self.checkpoint(fields, **args)["error"], {"error": "idempotency_conflict"})

    def test_p83_r2_referent_withdrawn_after_staging(self):
        referent = self.direct("readable before the write")
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        cli = self.connection("cli")
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertTrue(authz.readable(conn, caller, referent))
        before = self.sql("SELECT count(*) FROM canonical.declaration")
        calls = []

        def withdraw(point):
            if point == "capture.after_stage":
                control = self.ok(cli, "add_restriction_tag", request_id=new_id(), target=referent, tag="opaque")
                self.assertEqual(control["outcome"], "committed")
                with reads.read_snapshot(self.core_dsn) as conn:
                    self.assertFalse(authz.readable(conn, caller, referent))
                calls.append(point)

        with patch.object(self.inst.failpoints, "hit", side_effect=withdraw):
            out = self.note(text="safe", declarations=[{"kind": "referent", "referent_ref": referent}])
        self.assertEqual(calls, ["capture.after_stage"])
        self.assertEqual(out["error"], {"error": "declaration_referent_unreadable"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.declaration"), before)

    def test_p83_r2_rendering_screens_insertions_and_join(self):
        source = self.direct("He moved")
        joined_source = self.direct("AKIA rest")

        def render(revision, offset, text, basis="authored"):
            return self.envelope(self.ok(
                self.mcp, "add_rendering", request_id=new_id(), of_revision=revision, of_span=0,
                edits=[{"insert_at": offset, "text": text, "basis": basis, "link_ref": revision}],
                declarations=NONE))

        self.assertIsNone(render(source, 2, " now")["error"])
        with patch.object(rendering, "apply", wraps=rendering.apply) as apply:
            self.assertEqual(render(source, 2, SHAPE)["error"], NEVER_STORE)
            self.assertEqual(render(source, 2, " now", basis=SHAPE)["error"], NEVER_STORE)
            apply.assert_not_called()
        self.assertEqual(render(joined_source, 4, SHAPE[4:])["error"], NEVER_STORE)

    def test_p83_r2_correction_screens_insertions_and_join(self):
        cli = self.connection("cli")

        def correct(original, offset, text, basis="authored", *, isolated=False):
            source = self.direct(original)
            edit = {"insert_at": offset, "text": " more", "basis": "authored", "link_ref": source}
            out = self.envelope(self.ok(self.mcp, "add_rendering", request_id=new_id(), of_revision=source,
                                        of_span=0, edits=[edit], declarations=NONE))
            self.assertIsNone(out["error"])
            with patch.object(rendering, "apply", wraps=rendering.apply) as apply:
                reply = self.ok(cli, "correct", request_id=new_id(), target_revision=out["result"]["revision_id"],
                                replacement={"edits": [{**edit, "text": text, "basis": basis}]})
                if isolated:
                    apply.assert_not_called()
            return self.envelope(reply)

        self.assertIsNone(correct("He moved", 2, " then")["error"])
        self.assertEqual(correct("He moved", 2, SHAPE, isolated=True)["error"], NEVER_STORE)
        self.assertEqual(correct("He moved", 2, " then", SHAPE, isolated=True)["error"], NEVER_STORE)
        self.assertEqual(correct("AKIA rest", 4, SHAPE[4:])["error"], NEVER_STORE)

    def test_p83_r2_redaction_keeps_the_exact_retained_bytes(self):
        source = self.direct(SHAPE[:8] + " " + SHAPE[8:])
        cli = self.connection("cli")
        out = self.envelope(self.ok(cli, "redact", request_id=new_id(), event_revision=source, remove_spans=[{"byte_start": 8, "byte_end": 9}]))
        self.assertIsNone(out["error"])
        kept = self.expand(conn=cli, revision=out["result"]["revision_id"], detail="full")
        self.assertIn(SHAPE, kept["content"])

    def test_p83_other_authored_capture_fields(self):
        for field, value in (("source_message_id", SHAPE), ("time_zone", SHAPE)):
            reply = self.ok(self.connection(), "capture_direct", text="safe", request_id=new_id(), **{field: value})
            self.assertEqual(reply["result"], NEVER_STORE)
        reply = self.call(self.connection("mcp"), "session_open", request_id=new_id(),
                          integration={"name": SHAPE, "build": "test"})
        self.assertEqual({k: v for k, v in reply.items() if k != "id"}, NEVER_STORE)
        self.assertEqual(self.turn(frame={"files_in_use": ["\0" + SHAPE]}), NEVER_STORE)
        self.assertEqual(self.checkpoint({**test_session_capture.fields(), "artifact_refs": ["\0" + SHAPE]},
                                         declarations=NONE)["error"], NEVER_STORE)

    def test_p83_correction_rejects_declarations_and_screens_language(self):
        target = self.note(text="a harmless source")["result"]["revision_id"]
        reply = self.ok(self.mcp, "correct", request_id=new_id(), target_revision=target, replacement="new text",
                        declarations=[{"kind": "index_term", "term": SHAPE}])
        self.assertEqual(self.envelope(reply)["error"], {"error": "capture_rejected", "reason": "argument"})
        reply = self.ok(self.mcp, "correct", request_id=new_id(), target_revision=target,
                        language_tag={"span": 0, "tag": LANGUAGE_SHAPE})
        self.assertEqual(self.envelope(reply)["error"], {"error": "never_store_match", "category": "slack_token"})

    def test_p83_invalid_correction_preserves_capture_refusal(self):
        target = self.note(text="a harmless source")["result"]["revision_id"]
        reply = self.ok(self.mcp, "correct", request_id=new_id(), target_revision=target, replacement="\ud800")
        self.assertEqual(self.envelope(reply)["error"], {"error": "capture_rejected", "reason": "argument"})

    def wire(self, transmitter, requests):
        hello = {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                 "transmitter_credential": self.secret[transmitter].hex()}
        requests = [{"id": rid, "op": op, "args": args} for rid, (op, args) in enumerate(requests, 1)]
        inp = io.BytesIO("".join(json.dumps(body) + "\n" for body in [hello, *requests, {
            "id": 100, "op": "ping"}]).encode())
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.getuid(), os.getgid()))
        out, log = io.BytesIO(), io.StringIO()
        with redirect_stderr(log):
            self.d.serve(conn, inp, out)
        replies = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([r.get("id") for r in replies], [None, *range(1, len(requests) + 1), 100])
        self.assertIn("result", replies[-1])
        return replies[1:-1], log.getvalue()

    def test_p83_wire_refuses_bad_values_and_stays_connected(self):
        command_fields = [
            ("set_session_grant", "grant"),
            ("set_permissions", "entries"),
            ("set_scope_config", "eligible_processors"),
            ("add_restriction_tag", "tag"),
        ]
        bad_controls = [(op, {"request_id": new_id(), field: value}) for op, field in command_fields
                        for value in (1.5, "\ud800")]
        bad_controls.append(("capture_direct", {"request_id": new_id(), "text": "safe",
                                                "source_message_id": "\0"}))
        replies, log = self.wire("cli", bad_controls)
        self.assertNotIn("internal_error", log)
        for n, reply in enumerate(replies[:-1]):
            self.assertEqual(reply["error"], "plan_invalid")
            self.assertEqual(reply["reason"], "argument" if n % 2 == 0 else "invalid_utf8")
        self.assertEqual({k: v for k, v in replies[-1].items() if k != "id"},
                         {"error": "capture_rejected", "reason": "source_message_id"})
        requests = [
            ("session_open", {"request_id": new_id(), "integration": {"name": "tester", "build": "test"}}),
            ("save_note", {"request_id": new_id(), "text": "safe",
                           "declarations": [{"kind": "index_term", "term": "safe", "mention": 5}]}),
            ("save_note", {"request_id": new_id(), "text": "safe",
                           "declarations": [{"kind": "index_term", "term": "safe", "mention": 1.5}]}),
            ("save_note", {"request_id": new_id(), "text": "\ud800", "declarations": NONE}),
            ("search", {"query_text": "\ud800", "intent": "historical_recall"}),
            ("save_note", {"request_id": new_id(), "text": "safe", "task_ref": "\ud800", "declarations": NONE}),
            ("save_note", {"request_id": new_id(), "parts": [{"text": "safe", "origin": []}], "declarations": NONE}),
        ]
        replies, log = self.wire("mcp", requests)
        self.assertNotIn("internal_error", log)
        self.assertEqual([self.envelope(r["result"])["error"] for r in replies[1:]], [
            BAD_DECLARATION, BAD_DECLARATION, {"error": "capture_rejected", "reason": "invalid_utf8"},
            {"error": "plan_invalid", "reason": "invalid_utf8"}, {"error": "plan_invalid", "reason": "task_ref"},
            {"error": "plan_invalid", "reason": "parts"},
        ])

    def test_p83_r2_wire_bounds_depth_before_lifecycle_handlers(self):
        nested = "safe"
        for _ in range(128):
            nested = [nested]
        target = self.direct("safe")
        requests = [(op, {"request_id": new_id(), "target_revision": target, "extra": nested})
                    for op in ("correct", "redact", "suppress", "lift_suppression")]
        replies, log = self.wire("cli", requests)
        self.assertNotIn("internal_error", log)
        for reply in replies:
            self.assertEqual({k: v for k, v in reply.items() if k != "id"},
                             {"error": "plan_invalid", "reason": "argument"})
        self.assertIsNone(self.note(text="safe\0text")["error"])

    def test_p83_scheduler_accepts_fractional_worker_times(self):
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.getuid(), os.getgid()))
        conn.hello(IndexClient(self.inst.cfg.socket, self.inst.places).greeting())
        self.addCleanup(conn.closed)
        reply = self.call(conn, "index_schedule", lane="ordinary", since=0, until=0.5, ends=[])
        self.assertIn("work", reply.get("result", {}), reply)
        reply = self.call(conn, "index_schedule", lane="ordinary", since=0, until=float("inf"), ends=[])
        self.assertEqual({k: v for k, v in reply.items() if k != "id"},
                         {"error": "plan_invalid", "reason": "index_trigger"})

    def test_p83_internal_error_is_logged_and_answered(self):
        dispatch = self.d.dispatch

        def broken(conn, frame):
            if frame["op"] == "capture_direct":
                raise AttributeError("private detail")
            return dispatch(conn, frame)

        with patch.object(self.d, "dispatch", broken):
            replies, log = self.wire("cli", [("capture_direct", {"text": "safe", "request_id": new_id()})])
        self.assertEqual(replies[0]["error"], "release_unavailable")
        self.assertIn("internal_error kind=AttributeError", log)
        self.assertNotIn("private detail", log)


class PositionAndCoordination(test_coordination.CoordinationCase):
    def test_p83_coordination_declarations_and_languages(self):
        args, offer = self.offer()
        choice = {"new": {"label": args["key"], "language": "en"}}
        declared = [{"kind": "index_term", "term": SHAPE}]
        self.assertEqual(self.write(args, offer, choice, declarations=declared)["error"], NEVER_STORE)
        language_error = {"error": "never_store_match", "category": "slack_token"}
        wrong = self.envelope(self.send(self.mcp, "record_coordination", **{
            **args, "request_id": new_id(), "key": {"label": "key", "language": LANGUAGE_SHAPE.upper()}}))
        self.assertEqual(wrong["error"], language_error)
        self.assertEqual(self.write(args, offer, {"new": {"label": args["key"], "language": LANGUAGE_SHAPE.upper()}})["error"],
                         language_error)
        revision = self.write(args, offer, choice)["result"]["revision_id"]
        self.assertEqual(self.close_record(revision, declarations=declared)["error"], NEVER_STORE)
        self.assertIsNone(self.close_record(revision)["error"])

    def assert_minimum(self, calls):
        observed, = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))[0]
        principal, key = self.ids["owner"], self.inst.server_key
        for op, args in calls:
            with self.subTest(op=op):
                token = tokens.issue(key, kind="snapshot", tenant=self.tenant, principal=principal,
                                     scopes=[], position=observed)
                self.assertIsNone(self.envelope(self.send(self.mcp, op, min_position=token, **args))["error"])
                before, = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))[0]
                ahead = tokens.issue(key, kind="snapshot", tenant=self.tenant, principal=principal,
                                     scopes=[], position=before + 1000)
                error = self.envelope(self.send(self.mcp, op, min_position=ahead, **args))["error"]
                self.assertIsInstance(error, dict)
                self.assertEqual(set(error), {"error", "reached"})
                self.assertEqual(error["error"], "position_unsatisfied")
                reached = tokens.verify(key, error["reached"], kind="snapshot", tenant=self.tenant, principal=principal)
                self.assertGreaterEqual(reached.position, before)
                self.assertLess(reached.position, before + 1000)

    def test_p83_minimum_position_on_event_and_history_reads(self):
        rev = self.direct("targeted reading")
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (rev,))[0]
        self.assert_minimum([("expand", {"revision": rev}), ("get_history", {"logical_id": logical}),
                             ("get_evidence", {"item": rev})])

    def test_p83_r2_hub_views_reject_minimum_position(self):
        token = tokens.issue(self.inst.server_key, kind="snapshot", tenant=self.tenant,
                             principal=self.ids["owner"], scopes=[], position=1)
        for op in ("get_overview", "get_context"):
            with self.subTest(op=op):
                error = self.envelope(self.send(self.mcp, op, min_position=token, task_ref="task"))["error"]
                self.assertEqual(error, {"error": "plan_invalid", "reason": "argument"})

    def test_p83_minimum_position_on_coordination_expand(self):
        rev = self.create()["revision_id"]
        self.assert_minimum([("expand", {"revision": rev})])


@unittest.skipUnless(UNIX, "needs Unix-domain sockets")
class WireFaults(test_index_e2.Integration):
    @contextmanager
    def wire_client(self, transmitter):
        local, remote = socket.socketpair()
        local.settimeout(20)
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.getuid(), os.getgid()))

        def serve():
            with remote, remote.makefile("rb") as src, remote.makefile("wb") as dest:
                self.d.serve(conn, src, dest)

        thread = threading.Thread(target=serve, daemon=True)
        client = (IndexClient("", self.inst.places) if transmitter == "indexer"
                  else Client("", self.secret["owner"], self.secret[transmitter]))
        client._sock, client._r, client._w = local, local.makefile("rb"), local.makefile("wb")
        thread.start()
        try:
            self.assertIn("result", client._exchange(client.greeting()))
            yield client
        finally:
            client.close()
            thread.join(20)
            self.assertFalse(thread.is_alive())

    @contextmanager
    def fault_after(self, operation):
        dispatch = self.d.dispatch

        def broken(conn, frame):
            answer = dispatch(conn, frame)
            if frame["op"] == operation and "result" in answer:
                raise AttributeError("private detail")
            return answer

        with patch.object(self.d, "dispatch", broken):
            yield

    def test_p83_r2_worker_loses_reply_without_discarding_published_body(self):
        self.put("one indexed document")
        log = io.StringIO()
        with redirect_stderr(log), self.wire_client("indexer") as client, self.fault_after("index_publish"):
            indexer = worker.Worker(self.tenant, self.worker_dsn, self.inst.store, client)
            try:
                with self.assertRaises(ConnectionError):
                    indexer.build(self.scope, "rebuild")
            except UpmsError as error:
                self.fail(f"worker received ordinary refusal {error.code}")
        self.assertIn("internal_error kind=AttributeError", log.getvalue())
        self.assertEqual(self.sql(
            "SELECT s.state, b.segment_id IS NOT NULL FROM canonical.segment s"
            " LEFT JOIN serving.e1_body b USING (tenant_id, segment_id)"
            " WHERE s.tenant_id = %s", (self.tenant,)), [("published", True)])

    def test_p83_r2_send_faults_close_the_connection_at_both_boundaries(self):
        source = self.direct("one readable document")
        for op, state in (("end_send", "sent"), ("begin_send", "uncertain")):
            with self.subTest(op=op):
                log = io.StringIO()
                with redirect_stderr(log), self.wire_client("mcp") as client:
                    client.call("session_open", request_id=new_id(), integration={"name": "test", "build": "test"})
                    right = client.call("expand", revision=source)["right_id"]
                    if op == "end_send":
                        self.assertEqual(client.call("begin_send", right_id=right), {"state": "sending"})
                    with self.fault_after(op):
                        try:
                            with self.assertRaises(ConnectionError):
                                client.call(op, right_id=right)
                        except UpmsError as error:
                            self.fail(f"{op} received ordinary refusal {error.code}")
                self.assertIn("internal_error kind=AttributeError", log.getvalue())
                self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,)),
                                 [(state,)])


class McpEncoding(unittest.TestCase):
    def test_p83_r2_save_note_describes_the_action(self):
        note = next(tool for tool in mcp.tools() if tool["name"] == "upms_save_note")
        self.assertIn("Save a note.", note["description"])

    def test_p83_cli_expand_forwards_minimum(self):
        target, minimum = new_id(), "opaque snapshot"
        client = Mock()
        with (patch.object(cli.config, "load"), patch.object(cli, "_client", return_value=nullcontext(client)),
              patch.object(cli, "_print_released", return_value=0)):
            self.assertEqual(cli.main(["--config", "fixture", "expand", target, "--min-position", minimum]), 0)
        client.call.assert_called_once_with("expand", revision=target, min_position=minimum)

    def test_p83_restriction_tag_screening(self):
        handler = scope_controls.RestrictionTag()
        target = new_id()
        with self.assertRaises(UpmsError) as refusal:
            handler.validate({"target": target, "tag": SHAPE})
        self.assertEqual(refusal.exception.to_dict(), NEVER_STORE)
        self.assertEqual(handler.validate({"target": target, "tag": "ordinary"}), {"target": target, "tag": "ordinary"})

    def test_p83_frame_parsers_handle_excessive_nesting(self):
        nested = b'{"args":' + b'[' * 10000 + b'0' + b']' * 10000 + b'}\n'
        try:
            with self.assertRaises(protocol.ProtocolError):
                protocol.read_frame(io.BytesIO(nested))
        except RecursionError:
            self.fail("daemon parser did not refuse an overly nested frame")
        out = io.BytesIO()
        server = mcp.Server(None, out)
        try:
            server.serve(io.BytesIO(nested + b'{"jsonrpc":"2.0","id":1,"method":"ping"}\n'))
        except RecursionError:
            self.fail("MCP parser exited on excessive nesting")
        first, second = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(first["error"]["code"], -32700)
        self.assertEqual(second["id"], 1)

    def test_p83_mcp_refuses_unencodable_request_and_keeps_serving(self):
        client = Client("", b"", b"")
        client._r, client._w = io.BytesIO(), io.BytesIO()
        out = io.BytesIO()
        server = mcp.Server(client, out, exit=lambda code: self.fail(f"server exited {code}"))
        server.session_id = new_id()
        requests = [
            {"name": "upms_save_note", "arguments": {"text": "\ud800"}},
            {"name": "upms_search", "arguments": {"query_text": float("inf")}},
            {"name": "upms_record_coordination", "arguments": {"value": "x" * 1024}},
            {"name": [], "arguments": {}},
        ]
        frames = [{"jsonrpc": "2.0", "id": rid, "method": "tools/call", "params": params}
                  for rid, params in enumerate(requests, 1)]
        frames.extend([
            {"jsonrpc": "2.0", "id": 5, "method": "initialize", "params": [1]},
            {"jsonrpc": "2.0", "id": 6, "method": "initialize", "params": {"clientInfo": [1]}},
            {"jsonrpc": "2.0", "id": "\ud800", "method": "ping"},
            {"jsonrpc": "2.0", "id": [], "method": "ping"},
            {"jsonrpc": "2.0", "id": 9, "method": "initialize", "params": {"clientInfo": {"name": [1]}}},
            {"jsonrpc": "2.0", "id": 10, "method": "ping"},
        ])
        with patch.object(protocol, "MAX_FRAME", 512):
            try:
                server.serve(io.BytesIO("".join(json.dumps(frame) + "\n" for frame in frames).encode()))
            except (TypeError, AttributeError, UnicodeError) as error:
                self.fail(f"MCP did not answer: {type(error).__name__}")
        replies = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4, 5, 6, "\ud800", None, 9, 10])
        self.assertEqual([r["error"]["code"] for r in replies[:6]], [-32602] * 6)
        self.assertEqual(replies[7]["error"]["code"], -32600)
        self.assertEqual(replies[8].get("error", {}).get("code"), -32602)
        self.assertEqual(replies[-1]["result"], {})
        self.assertEqual(client._w.getvalue(), b"")


class LegacyIndex(test_index_e2.Integration):
    def test_p83_legacy_note_replays_and_indexes(self):
        args = {"request_id": new_id(), "text": "legacy searchable phrase",
                "declarations": [{"kind": "index_term"}, {"kind": "index_term", "term": "good descriptor"}]}
        with patch.object(capture, "check_declarations"):
            made = self.note(**args)["result"]
        replay = self.note(**args)["result"]
        self.assertEqual(replay["revision_id"], made["revision_id"])
        self.assertTrue(replay["replayed"])
        self.build(tier="E2")
        result = self.structural(test_index_e2.Structural("declared", "good descriptor"))
        self.assertIn((made["revision_id"], 0), result.matches)
        self.assertIn("legacy searchable phrase", self.expand(revision=made["revision_id"])["content"])


class LegacyRestore(test_restore.RestoreCase):
    def test_p83_legacy_note_restores_with_its_original_declarations(self):
        from upms import authz, coordination, reads, sessions
        from upms.objectstore import ObjectStore
        from upms.restore import Places

        transmitter = self.ids["services"]["mcp"]
        session = sessions.session_open(self.committer, owner=self.owner, transmitter=transmitter,
                                        request_id=new_id(), integration_name="tester", integration_build="test",
                                        binding="conservative").result["session_id"]
        with patch.object(capture, "check_declarations"):
            note = capture.save_note(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                     session_id=session, scope=self.ids["scope"], text=b"legacy archived note",
                                     marks=[], declarations=[{"kind": "index_term"}])
        revision = note.result["revision_id"]
        out = self.restore(self.archive_cls())
        self.assertEqual(out["state"], "open")
        committer, _, _, _ = self.opened(out)
        store = ObjectStore(Places(out["data"]).objects)
        self.addCleanup(store.close)
        with reads.read_snapshot(out["core"]) as conn:
            selected = reads.target(conn, authz.Caller(self.owner), self.tenant, revision)
            sealed, = conn.execute("SELECT sealed FROM canonical.declaration WHERE revision_id = %s",
                                   (revision,)).fetchone()
            self.assertEqual(coordination._open(conn, committer, revision, "declaration:0", sealed),
                             {"mention": None, "term": None})
        self.assertEqual(reads._text(committer, store, selected), b"legacy archived note")
