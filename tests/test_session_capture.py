"""Increment 12 branch tests under D4 0.51 and evidence 1.53 (workplan §4.1)."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

import psycopg

from upms import authz, bootstrap, capture, checkpoint, cli, config, crypto, daemon, delivery, mcp, reads
from upms import recovery_log, release, restore, tokens
from upms.client import Client
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore, STAGING_EXPIRY_SECONDS
from upms.protocol import write_frame

from . import test_skeleton as skeleton
from .test_daemon import use_synchronous_disk_sample

NONE = [{"kind": "none"}]


def fields(task=None):
    return {"task_ref": task or new_id(), "objective": "ckpt objective example",
            "confirmed_work": [{"text": "reported progress"}, {"text": "referenced progress", "evidence_refs": ["r1"]}],
            "decision_refs": ["d1"], "open_questions": ["which interface"], "obligation_refs": ["o1"],
            "blockers": ["waiting for review"], "artifact_refs": ["a1"], "next_steps": ["repeat"],
            "task_state": "open"}


class CaptureCase(skeleton.SessionCase):
    adapter = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if cls.adapter:
            cfg = cls.cfg
            raw = config.render(tenant=cfg.tenant, data_dir=cfg.data_dir, socket=cfg.socket,
                                pg_socket_dir=cfg.pg_socket_dir, database=cfg.database, pg_bin=cfg.pg_bin,
                                owner_dir=cfg.owner_dir, service_dir=cfg.service_dir,
                                capture_adapter_principal=cls.ids["services"]["capture"])
            cls.cfg = config.parse(raw)
            config.apply(cls.inst.committer, cls.cfg, owner=cls.ids["owner"],
                         transmitter=cls.ids["services"]["cli"], request_id=new_id())
        cls.restart()

    @classmethod
    def restart(cls, clock=None):
        if getattr(cls, "inst", None):
            cls.inst.close()
            cls.inst.store.close()
        cls.inst = daemon.Instance(cls.cfg, core_conninfo=cls.core_dsn, kms=cls.kms, sizer=cls.sizer)
        use_synchronous_disk_sample(cls.inst)
        if clock is not None:
            cls.inst.store.clock = clock
        cls.inst.start()
        cls.d = daemon.Daemon(cls.inst)
        cls.d.recheck_configuration()

    @classmethod
    def tearDownClass(cls):
        cls.inst.store.close()
        super().tearDownClass()

    def checkpoint(self, values=None, conn=None, **args):
        values = fields() if values is None else values
        args.setdefault("request_id", new_id())
        return self.envelope(self.ok(conn or self.mcp, "save_checkpoint", **values, **args))

    def latest(self, task):
        with reads.read_snapshot(self.core_dsn) as conn:
            return checkpoint.latest(conn, self.inst.committer, self.inst.store,
                                     caller=authz.Caller(self.ids["owner"]), scope=self.ids["scope"], task_ref=task)

    def turn(self, role="agent", **args):
        args.setdefault("session_id", self.mcp.session_id)
        args.setdefault("text", "an observed turn")
        args.setdefault("request_id", new_id())
        return self.ok(self.connection("capture"), "capture_turn", role=role, **args)["result"]

    def open_field(self, revision, purpose, sealed):
        with reads.read_snapshot(self.core_dsn) as conn:
            key_id, version, wrapped, ref = conn.execute(
                "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,)).fetchone()
        key = self.inst.committer.unwrap(key_id, version, revision, bytes(wrapped), ref)
        return json.loads(crypto.open_sealed(key, self.tenant, revision, purpose, bytes(sealed)))

    def crash(self, point, transmitter="cli", op="capture_direct", **args):
        self.inst.failpoints = delivery.Failpoints({point: "fail"})
        r, w = io.BytesIO(), io.BytesIO()
        write_frame(r, {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                        "transmitter_credential": self.secret[transmitter].hex()})
        write_frame(r, {"id": 1, "op": op, "args": args})
        r.seek(0)
        c = daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), os.getegid()))
        self.d.serve(c, r, w)
        self.assertEqual([list(json.loads(line)) for line in w.getvalue().splitlines()], [["result"]])
        self.assertEqual(self.inst.failpoints.fired, [point])

    def explain(self, target=None, conn=None, detail="full"):
        conn = conn or self.mcp
        out = self.ok(conn, "explain_access", target=target, detail=detail)
        self.assertIsNone(out["right_id"])
        return self.envelope(out)["result"]

    def revise(self, session=None, current=0, conn=None, **changes):
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, **changes}
        return self.call(conn or self.connection("cli"), "set_session_grant", session_id=session or self.mcp.session_id,
                         expected_revision=current, grant=grant, request_id=new_id())


class Checkpoints(CaptureCase):
    def test_X1_DECL_M_checkpoint_required_explicit_empty_and_equal_refusals(self):
        v = fields()
        self.assertEqual(self.checkpoint(v)["error"], {"error": "declarations_required"})
        self.assertEqual(self.checkpoint(v, declarations=[])["error"], {"error": "declarations_required"})
        tagged = self.direct("the tagged source")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (tagged,))
        for target in (tagged, new_id()):
            declared = [{"kind": "referent", "mention": "source", "referent_ref": target}]
            self.assertEqual(self.checkpoint(v, declarations=declared)["error"],
                             {"error": "declaration_referent_unreadable"})
        self.assertIsNone(self.latest(v["task_ref"]))
        self.assertIsNone(self.checkpoint(v, declarations=NONE)["error"])

    def test_checkpoint_position_latest_claims_and_encryption(self):
        v = fields()
        evidence = self.direct("a readable source for confirmed work")
        v["confirmed_work"][1]["evidence_refs"] = [evidence]
        first = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        v.update(objective="new objective to protect", task_state="closed")
        self.checkpoint(fields(), declarations=NONE)              # a different task
        second = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        result = self.latest(v["task_ref"])
        self.assertNotEqual(first, second)
        self.assertEqual(result["revision_id"], second)
        pos, ref, payload_bytes, state = self.sql(
            "SELECT commit_position, payload_ref, payload_bytes, declarations_state FROM canonical.event"
            " WHERE revision_id = %s", (second,))[0]
        payload = result["payload"]
        self.assertEqual(payload["watermark_position"], pos)
        self.assertEqual(payload["confirmed_work"], [
            {"text": "reported progress", "evidence_refs": [], "claimed_by": "session:" + self.mcp.session_id},
            {"text": "referenced progress", "evidence_refs": [evidence]}])
        for key in checkpoint.FIELDS - {"confirmed_work"}:
            self.assertEqual(payload[key], v[key])
        self.assertEqual(state, "present")
        unit, digest, _ = capture.parse_payload_ref(ref)
        self.assertNotIn(v["objective"].encode(), self.inst.store.get(unit, digest))
        self.assertNotIn(v["task_ref"], self.sql("SELECT e::text FROM canonical.event e WHERE revision_id = %s",
                                                 (second,))[0][0])
        spans = self.sql("SELECT byte_start, byte_end FROM canonical.span WHERE revision_id = %s ORDER BY span_no",
                         (second,))
        self.assertEqual([a for a, _ in spans], [0] + [b for _, b in spans[:-1]])
        self.assertEqual(spans[-1][1], payload_bytes)

    def test_checkpoint_direct_R_and_no_exposure(self):
        v = fields()
        conn = self.connection("cli")
        self.assertEqual(self.checkpoint(v, conn=conn, input_mode="typed")["error"]["error"], "plan_invalid")
        env = self.checkpoint(v, conn=conn)
        rev = env["result"]["revision_id"]
        self.assertEqual(env["result"]["source_classes"], ["R"])
        self.assertEqual(self.sql("SELECT DISTINCT source_class FROM canonical.span WHERE revision_id = %s", (rev,)),
                         [("R",)])
        self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s", (rev,)), [])
        self.assertEqual(self.latest(v["task_ref"])["payload"]["confirmed_work"][0]["claimed_by"], self.ids["owner"])
        self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))

    def test_checkpoint_refused_first_request_keeps_its_identity(self):
        original = fields()
        good = {**original, "objective": "legal replacement"}
        for changed, first_error in (({"objective": "-----BEGIN PRIVATE KEY-----"}, "never_store_match"),
                                     ({"confirmed_work": 1.5}, "capture_rejected")):
            rid = new_id()
            bad = {**original, **changed}
            args = {"request_id": rid, "declarations": NONE}
            first = self.checkpoint(bad, **args)
            self.assertEqual(first["error"]["error"], first_error)
            n = self.sql("SELECT count(*) FROM canonical.idempotency WHERE operation = 'save_checkpoint'"
                         " AND outcome = 'void'")[0][0]
            self.assertEqual(self.checkpoint(bad, **args)["error"], first["error"])
            self.assertEqual(self.checkpoint(good, **args)["error"], {"error": "idempotency_conflict"})
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE operation = 'save_checkpoint'"
                                      " AND outcome = 'void'"), [(n,)])
            self.assertIsNone(self.latest(original["task_ref"]))

    def test_checkpoint_success_conflicts_with_differently_refused_retry(self):
        v = fields()
        args = {"request_id": new_id(), "declarations": NONE}
        rev = self.checkpoint(v, **args)["result"]["revision_id"]
        retry = self.checkpoint({**v, "objective": "-----BEGIN PRIVATE KEY-----"}, **args)
        self.assertEqual(retry["error"], {"error": "idempotency_conflict"})
        self.assertEqual(self.checkpoint(v, **args)["result"]["revision_id"], rev)
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], rev)

    def test_checkpoint_expand_all_layers_attribution_and_opaque_watermark(self):
        readable = self.direct("readable evidence")
        hidden = self.direct("hidden evidence")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (hidden,))
        v = fields()
        v["confirmed_work"] = [
            {"text": "first", "evidence_refs": []},
            {"text": "second", "evidence_refs": [readable]},
            {"text": "third", "evidence_refs": [readable, hidden]},
            {"text": "fourth", "evidence_refs": [new_id()]},
            {"text": "fifth", "evidence_refs": ["not a revision"]}]
        rev = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        author = "session:" + self.mcp.session_id
        pos = self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (rev,))[0][0]
        for detail in ("index", "excerpt", "full"):
            got = self.expand(revision=rev, detail=detail)
            env = self.envelope(got)
            self.assertEqual((env["status"], env["detail"]), ("complete", detail))
            result = json.loads(got["result"])["items"][0]
            doc = result["checkpoint"]
            self.assertEqual({k: doc[k] for k in checkpoint.FIELDS - {"confirmed_work"}},
                             {k: v[k] for k in checkpoint.FIELDS - {"confirmed_work"}})
            self.assertEqual(result["attribution"]["author"], author)
            self.assertIn(f"claimed by {author}", got["content"])
            self.assertEqual([w.get("claimed_by") for w in doc["confirmed_work"]],
                             [author, None, author, author, author])
            self.assertNotIn("watermark_position", got["result"] + got["content"])
            token = tokens.verify(self.inst.server_key, result["watermark"], kind="watermark",
                                  tenant=self.tenant, principal=self.ids["owner"])
            self.assertEqual((token.position, token.scopes), (pos, (self.ids["scope"],)))
            self.assertEqual(self.release_row(env["release_record_ref"])[5], [rev])

    def test_checkpoint_expand_continues_the_projected_document(self):
        v = {**fields(), "objective": "résumé " * 1800}
        rev = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        args = {"revision": rev, "detail": "index"}
        pieces = []
        for _ in range(40):   # about 20 pages; header sizes vary, so leave headroom
            out = self.expand(**args, max_content=1900)
            env = self.envelope(out)
            self.assertIn(env["status"], ("cut", "complete"))
            self.assertLessEqual(env["sizes"]["content_ref"], 1900)
            body = out["content"].split("\n", 2)[2].rsplit("\n", 1)[0]
            self.assertNotIn("watermark_position", body)
            pieces.append(body)
            if env["status"] == "complete":
                break
            args = {"continuation": json.loads(out["result"])["continuation_token"]}
            self.assertTrue(args["continuation"])
        self.assertEqual(env["status"], "complete")
        self.assertGreater(len(pieces), 1)
        self.assertEqual(json.loads("".join(pieces))["objective"], v["objective"])

    def test_checkpoint_MCP_ack_accounted_no_echo_and_retry(self):
        v = fields()
        out = io.BytesIO()
        client = skeleton.FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, out, exit=self.fail)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "codex", "version": "test"}}})
        rid = new_id()
        answers = []
        for maximum in (0, 12):
            out.seek(0)
            out.truncate()
            server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "upms_save_checkpoint", "arguments": {**v, "declarations": NONE,
                                                               "request_id": rid, "max_content": maximum}}})
            reply = json.loads(out.getvalue())["result"]
            self.assertFalse(reply["isError"])
            self.assertEqual(len(reply["content"]), 1)
            self.assertNotIn(v["objective"], out.getvalue().decode())
            self.assertNotIn(v["task_ref"], out.getvalue().decode())
            env = json.loads(reply["content"][0]["text"])
            answers.append(env["result"])
            self.assertTrue(os.path.isfile(self.inst.store._committed_path(env["result"]["revision_id"])))
            row = self.release_row(env["release_record_ref"])
            self.assertEqual(row[:3], ("size_only", 0, env["sizes"]["envelope_ref"]))
            self.assertNotIn(v["task_ref"], row[4])
            self.assertEqual(row[4], "default", "the authored task must not select a release accounting bucket")
        self.assertEqual(answers[0]["revision_id"], answers[1]["revision_id"])
        self.assertTrue(answers[1]["replayed"])

    def test_C1_checkpoint_rejection_precedes_staging(self):
        before = set(os.listdir(self.inst.store.staging))
        for objective, code in (("x" * (1 << 20), "capture_rejected"),
                                ("-----BEGIN PRIVATE KEY-----", "never_store_match")):
            v = {**fields(), "objective": objective}
            self.assertEqual(self.checkpoint(v, declarations=NONE)["error"]["error"], code)
            self.assertIsNone(self.latest(v["task_ref"]))
        self.assertEqual(set(os.listdir(self.inst.store.staging)), before)
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, 2, tenant_id, commit_position, committed_at, eligible_processors,"
                 " narrative_language, 1, default_session_grant FROM canonical.scope_config"
                 " WHERE scope_id = %s AND revision_no = 1", (scope,))
        try:
            self.assertEqual(self.checkpoint(declarations=NONE)["error"], {"error": "quota_exceeded"})
            self.assertEqual(set(os.listdir(self.inst.store.staging)), before)
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no = 2", (scope,))


class Turns(CaptureCase):
    adapter = True

    def test_T64_sum_note_checkpoint_rendering_and_turn_keep_release_union(self):
        relayed = self.direct("a readable original")
        external = self.turn("tool")["revision_id"]
        self.expand(revision=relayed, detail="full")
        self.expand(revision=external, detail="full")
        note = self.note(text="own words")["result"]
        checkpoint_ack = self.checkpoint(declarations=NONE)["result"]
        rendering = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=relayed, of_span=0,
            declarations=NONE, edits=[{"insert_at": 0, "text": "source: ", "basis": "speaker", "link_ref": relayed}]))
        turn = self.turn("agent", declarations=NONE)
        for result in (note, checkpoint_ack, rendering["result"], turn):
            self.assertEqual(result["source_classes"], ["M", "R", "X"])
            rev = result["revision_id"]
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.ancestry_edge WHERE child_revision = %s"
                                      " AND edge_kind = 'exposed_to_session_releases'", (rev,)), [(1,)])
            self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                      (rev,)), [([],)])

    def test_T150_captured_turn_frames_declarations_and_defects(self):
        cli_conn = self.connection("cli")
        before = self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"]
        user = self.turn("user")
        tool = self.turn("tool")
        msg = new_id()
        missing = self.turn("agent", source_message_id=msg)
        self.assertEqual(self.turn("agent", source_message_id=msg)["revision_id"], missing["revision_id"])
        self.assertEqual(user["source_classes"], ["R"])
        self.assertEqual(tool["source_classes"], ["X"])
        self.assertEqual(missing["source_classes"], ["M"])
        self.assertEqual(self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"], before + 1)
        for observed in (user, tool):
            self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                      (observed["revision_id"],)), [("not_required",)])
        prior = user["revision_id"]
        declared = self.turn(
            "agent", declarations=[{"kind": "referent", "mention": "my stated reference", "referent_ref": prior}],
            frame={"speaker": "test speaker", "addressees": ["test recipient"], "task_ref": "private task",
                   "time": "2026-11-23T09:00:00-06:00", "time_zone": "America/Chicago",
                   "preceding_turn_refs": [prior], "project_ref": "private project", "files_in_use": ["private file"]})
        rev = declared["revision_id"]
        event = self.sql("SELECT declarations_state, transmitter_identity FROM canonical.event WHERE revision_id = %s",
                         (rev,))
        self.assertEqual(event, [("present", self.ids["services"]["capture"])])
        self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                  (missing["revision_id"],)), [("missing",)])
        frame = self.sql("SELECT session_id, time_zone, preceding_turn_refs, frame_time IS NOT NULL, sealed"
                         " FROM canonical.context_frame WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(frame[:4], (self.mcp.session_id, "America/Chicago", [prior], True))
        self.assertEqual(self.open_field(rev, "context_frame", frame[4]),
                         {"speaker": "test speaker", "addressees": ["test recipient"], "task_ref": "private task",
                          "project_ref": "private project", "files_in_use": ["private file"]})
        decl = self.sql("SELECT referent_ref, sealed FROM canonical.declaration WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(decl[0], prior)
        self.assertEqual(self.open_field(rev, "declaration:0", decl[1])["mention"], "my stated reference")
        self.assertEqual(self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"], before + 1)

    def test_T150_user_and_tool_declarations_are_malformed(self):
        before = self.sql("SELECT count(*) FROM canonical.event")
        conn = self.connection("capture")
        for role in ("user", "tool"):
            for declarations in (NONE, [], None):
                response = self.call(conn, "capture_turn", role=role, text="turn",
                                     request_id=new_id(), session_id=self.mcp.session_id, declarations=declarations)
                self.assertEqual({k: v for k, v in response.items() if k != "id"},
                                 {"error": "capture_rejected", "reason": "declaration_speaker"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)

    def test_capture_turn_refuses_missing_or_unreadable_referent_and_wrong_transmitter(self):
        private = self.direct("private object")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (private,))
        for ref in (private, new_id()):
            r = self.turn(declarations=[{"kind": "referent", "referent_ref": ref}])
            self.assertEqual(r, {"error": "declaration_referent_unreadable"})
        for c in (self.connection("cli"), self.mcp):
            self.assertEqual(self.call(c, "capture_turn", role="agent", text="not accepted",
                                       request_id=new_id(), session_id=self.mcp.session_id)["error"], "forbidden")
        self.assertNotIn("capture_turn", mcp.TOOL_OPERATIONS.values())


class Recovery(CaptureCase):
    def test_profile_D141_capture_off_by_default(self):
        with self.assertRaises(UpmsError) as error:
            self.connection("capture")
        self.assertEqual(error.exception.to_dict(), {"error": "unauthenticated"})

    def test_C2_after_stage_no_ack_then_expiry_cleans_only_orphan(self):
        self.inst.store.clock = lambda: 1000
        existing = set(os.listdir(self.inst.store.staging))
        before = self.sql("SELECT count(*) FROM canonical.event")
        self.crash("capture.after_stage", request_id=new_id(), text="uncommitted stage")
        names = set(os.listdir(self.inst.store.staging)) - existing
        self.assertEqual(len(names), 1)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)
        type(self).restart(lambda: 1001)
        self.assertTrue(names <= set(os.listdir(self.inst.store.staging)))
        type(self).restart(lambda: 1000 + STAGING_EXPIRY_SECONDS)
        self.assertTrue(names.isdisjoint(os.listdir(self.inst.store.staging)))

    def test_C2_V29_after_commit_no_ack_until_startup_publish(self):
        v = fields()
        rid = new_id()
        self.inst.store.clock = lambda: 1000
        self.crash("capture.after_commit_before_rename", op="save_checkpoint", request_id=rid, **v)
        row = self.sql("SELECT revision_id, payload_ref FROM canonical.event WHERE channel = 'task_checkpoint'"
                       " ORDER BY commit_position DESC LIMIT 1")[0]
        unit, digest, run = capture.parse_payload_ref(row[1])
        self.assertFalse(os.path.exists(self.inst.store._committed_path(unit)))
        self.assertIsNotNone(self.inst.store.find_staged(run, unit, digest))
        self.inst.store.clock = lambda: 1000 + STAGING_EXPIRY_SECONDS + 1
        capture.expire_uncommitted(self.inst.committer, self.inst.store)
        self.assertIsNotNone(self.inst.store.find_staged(run, unit, digest))
        self.crash("capture.after_commit_before_rename", request_id=new_id(), text="recover this direct payload")
        direct = self.sql("SELECT revision_id FROM canonical.event WHERE channel = 'direct_entry'"
                          " ORDER BY commit_position DESC LIMIT 1")[0][0]
        self.assertFalse(os.path.exists(self.inst.store._committed_path(direct)))
        type(self).restart(lambda: 1000 + STAGING_EXPIRY_SECONDS + 1)
        self.assertTrue(os.path.isfile(self.inst.store._committed_path(unit)))
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], row[0])
        self.assertNotIn(row[0], self.inst.payload_repairs)
        self.assertTrue(self.checkpoint(v, conn=self.connection("cli"), request_id=rid)["result"]["replayed"])
        self.assertIn("recover this direct payload", self.expand(self.session(), revision=direct, detail="full")["content"])

    def test_C2_lost_committed_payload_is_unavailable_and_listed_for_repair(self):
        revision = self.direct("must never create this text from metadata")
        self.assertTrue(self.inst.store.remove(revision))
        type(self).restart()
        self.mcp = self.session()
        conn = self.connection("cli")
        status = self.ok(conn, "status")
        self.assertIn({"revision_id": revision, "state": "payload_unavailable"}, status["payload_repairs"])
        response = self.expand(revision=revision)
        self.assertEqual(self.envelope(response)["error"]["error"], "payload_unavailable")
        self.assertIsNone(response["content"])

    def test_C2_loss_after_on_demand_publication_returns_object_unavailable(self):
        revision = self.direct("original committed payload")
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0]
        unit, digest, run = capture.parse_payload_ref(ref)
        store = self.inst.store
        store.stage(run, unit, store.get(unit, digest))
        self.assertTrue(store.remove(unit))
        publish = reads._publish_ref

        def lose_after_publication(object_store, payload_ref):
            publish(object_store, payload_ref)
            self.assertTrue(object_store.exists(unit))
            self.assertTrue(object_store.remove(unit))

        # The staged copy can be published, then lost before the reader retries.
        with mock.patch.object(reads, "_publish_ref", side_effect=lose_after_publication) as recover:
            response = self.expand(revision=revision, detail="full")
        recover.assert_called_once_with(store, ref)
        self.assertEqual(self.envelope(response)["error"], {"error": "payload_unavailable", "reason": "object"})
        self.assertIsNone(response["content"])
        self.assertIsNone(response["result"])

    def test_C2_startup_preserves_good_expired_stage_beside_conflicting_object(self):
        revision = self.direct("the only valid ciphertext must survive")
        ref = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0][0]
        unit, digest, run = capture.parse_payload_ref(ref)
        self.inst.store.clock = lambda: 1000
        staged = self.inst.store.stage(run, unit, self.inst.store.get(unit, digest))
        target = Path(self.inst.store._committed_path(unit))
        target.write_bytes(b"conflicting object")
        type(self).restart(lambda: staged.expiry + 1)
        self.assertEqual(self.inst.store.find_staged(run, unit, digest), staged)
        self.assertEqual(target.read_bytes(), b"conflicting object")
        status = self.ok(self.connection("cli"), "status")
        self.assertIn({"revision_id": revision, "state": "payload_unavailable"}, status["payload_repairs"])


class Grants(CaptureCase):
    def test_GRANT1_V21_default_own_only_and_explain_names_grant(self):
        direct = self.direct("readable direct entry")
        own = self.note(text="own record")["result"]["revision_id"]
        other = self.note(conn=self.session(), text="another session record")["result"]["revision_id"]
        for ref, expected in ((own, "rw"), (other, "r"), (direct, "r")):
            info = self.explain(ref)
            self.assertEqual(info["rights"], expected)
            self.assertEqual(info["reason"], "default_session_grant")
        denied = self.explain(direct, detail="index")
        self.assertEqual(denied["right_reasons"]["w"], "default_session_grant")
        owner_view = self.envelope(self.ok(self.connection("cli"), "explain_access", target=direct,
                                            session_id=self.mcp.session_id, detail="full"))["result"]
        self.assertEqual(owner_view["session_grant"]["grant"], bootstrap.DEFAULT_SESSION_GRANT)

    def test_explain_access_size_only_and_recipient_distinct_from_inspected_session(self):
        target = self.direct("target whose payload stays private to this operation")
        for recipient in (self.mcp, self.connection("cli")):
            kwargs = {} if recipient is self.mcp else {"session_id": self.mcp.session_id}
            frame = self.ok(recipient, "explain_access", target=target, detail="full", **kwargs)
            env = self.envelope(frame)
            row = self.release_row(env["release_record_ref"])
            self.assertEqual((row[0], row[1], row[2], row[5], row[6]),
                             ("size_only", 0, self.sizer.count(frame["envelope"]), [], recipient.session_id))
            self.assertEqual(env["result"]["session_grant"]["grant"], bootstrap.DEFAULT_SESSION_GRANT)
            self.assertIsNone(frame["right_id"])
            self.assertIsNone(frame["content"])

    def test_direct_explain_release_failure_emits_no_evaluation(self):
        client = skeleton.FakeClient(self, self.connection("cli"))
        stdout, stderr = io.StringIO(), io.StringIO()
        before = self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'explain_access'")
        with (mock.patch.object(cli.config, "load", return_value=self.cfg),
              mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
              mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(stdout),
              contextlib.redirect_stderr(stderr),
              mock.patch.object(release, "_release_row", side_effect=psycopg.OperationalError("synthetic failure"))):
            code = cli.main(["--config", "test-config", "explain-access", "--session", self.mcp.session_id])
        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue().strip(), "upms: release_unavailable")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'explain_access'"), before)

    def test_GRANT1_append_replay_and_session_isolation(self):
        direct = self.direct("explain this record")
        other = self.session()
        rid, sid = new_id(), self.mcp.session_id
        state = {"grant": {**bootstrap.DEFAULT_SESSION_GRANT, "write_others": True}, "expected_revision": 0,
                 "request_id": rid, "session_id": sid}
        conn = self.connection("cli")
        first = self.ok(conn, "set_session_grant", **state)
        self.assertEqual(first["outcome"], "committed")
        self.assertEqual(self.explain(direct)["rights"], "rw")
        self.assertEqual(self.explain(direct, conn=other)["rights"], "r")
        self.assertEqual(self.explain(direct)["reason"], "session_grant")
        self.assertTrue(self.ok(conn, "set_session_grant", **state)["replayed"])
        second = self.revise(current=1)
        self.assertEqual(second["result"]["result"]["revision_no"], 2)
        self.assertEqual(self.explain(direct)["rights"], "r")
        self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s"
                                  " ORDER BY revision_no", (sid,)), [(1,), (2,)])
        entries = self.inst.logged.log.entries()
        grants = [e for e in entries if e.body["kind"] == "session_grant" and
                  e.body["replayable_state"]["session_id"] == sid]
        self.assertEqual([e.body["replayable_state"]["revision_no"] for e in grants], [1, 2])
        decisions = self.inst.logged.log.resolved()
        self.assertTrue(all(decisions[e.position].body["kind"] == "commit" for e in grants))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as error:
            self.sql("UPDATE canonical.session_grant SET grant_rights = grant_rights WHERE session_id = %s",
                     (sid,), dsn=self.core_dsn)
        self.assertEqual(error.exception.sqlstate, "42501")

    def test_GRANT1_narrowed_read_fences_held_response(self):
        direct = self.direct("revoked data")
        out = self.ok(self.mcp, "expand", revision=direct)
        self.assertTrue(out["right_id"])
        self.assertEqual(self.revise(read=False)["result"]["outcome"], "committed")
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=out["right_id"])["error"], "release_revoked")
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "not_found_or_unauthorized")

    def test_GRANT1_replay_recreates_a_decided_grant(self):
        ref = self.direct("a record covered by the revised grant")
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        sid = self.mcp.session_id
        entry = next(e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "session_grant" and
                     e.body["replayable_state"]["session_id"] == sid)
        self.sql("DELETE FROM canonical.session_grant WHERE session_id = %s", (sid,))
        self.inst.close()
        committer, _, log, ops = restore.instance(self.core_dsn, self.cfg.data_dir, self.tenant, cfg=self.cfg)
        try:
            self.assertEqual(restore.Places(self.cfg.data_dir).log, self.cfg.local_log)
            self.assertEqual(log.local.path, self.cfg.local_log)
            self.assertIn(entry, [e.body for e in log.entries()])
            for _ in range(2):
                restore.replay(ops, new_id(), log.head)
            self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s",
                                      (sid,)), [(1,)])
        finally:
            committer.close()
            type(self).restart()
        resumed = self.connection("cli")
        frame = self.ok(resumed, "explain_access", target=ref, session_id=sid)
        self.assertEqual(self.envelope(frame)["result"]["rights"], "rw")

    def test_GRANT1_scope_add_requires_write_own(self):
        target = self.direct("existing other record")
        self.assertEqual(self.revise(write_own=False, write_others=True)["result"]["outcome"], "committed")
        self.assertEqual(self.explain(target)["rights"], "rw")
        self.assertEqual(self.explain()["rights"], "r")
        self.assertEqual(self.checkpoint(declarations=NONE)["error"], {"error": "forbidden"})

    def test_GRANT1_post_review_grant_renews_session_access(self):
        direct = self.direct("text withheld during restore review")
        scope = self.ids["scope"]
        rid = skeleton.Containment.contain(self, scope)
        # This session opened while contained, after any pre-restore sessions were ended.
        self.mcp = self.session()
        self.assertEqual(self.revise()["result"]["outcome"], "committed")
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "scope_contained")
        skeleton.Containment.review(self, scope, rid)
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "scope_contained")
        self.assertEqual(self.revise(current=1)["result"]["outcome"], "committed")
        self.assertIn("text withheld during restore review", self.expand(revision=direct)["content"])

    def test_GRANT1_W5_manage_and_MCP_change_refused(self):
        for expected in (0, 500):
            self.assertEqual(self.revise(current=expected, manage=True)["result"]["result"],
                             {"error": "forbidden", "reason": "session_manage"})
        with mock.patch.object(self.inst.logged, "run", wraps=self.inst.logged.run) as run:
            self.assertEqual(self.revise(conn=self.mcp)["error"], "forbidden")
            run.assert_not_called()
        self.assertNotIn("set_session_grant", mcp.TOOL_OPERATIONS.values())
        self.assertEqual(self.explain()["reason"], "default_session_grant")
        self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s",
                                  (self.mcp.session_id,)), [])

    def test_GRANT1_handler_rejects_mcp_despite_daemon_route(self):
        allowed, fn = daemon.OPERATIONS["set_session_grant"]
        with mock.patch.dict(daemon.OPERATIONS, {"set_session_grant": ((*allowed, "mcp"), fn)}):
            refusal = self.revise(conn=self.mcp)
        self.assertEqual((refusal["error"], refusal["reason"]), ("forbidden", "transmitter"))

    def test_GRANT1_V18_authorization_precedes_stale_grant_revision(self):
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.permission_revision"
                 " (scope_id, tenant_id, revision_no, commit_position, committed_at, entries)"
                 " VALUES (%s, %s, 2, 1, now(), '[{\"who\":\"owner\",\"rights\":\"rwc-\"}]')", (scope, self.tenant))
        try:
            self.assertEqual(self.revise(current=500)["result"]["result"], {"error": "forbidden"})
        finally:
            self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = 2", (scope,))
        self.assertEqual(self.revise(current=500)["result"]["result"],
                         {"error": "revision_conflict", "current_revision": "0"})

    def test_CLI_set_and_explain_grant_and_save_checkpoint(self):
        conn = self.connection("cli")
        client = skeleton.FakeClient(self, conn)
        stdout = io.StringIO()
        v = fields()
        common = ["--config", "test-config"]
        with (mock.patch.object(cli.config, "load", return_value=self.cfg),
              mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
              mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(stdout),
              mock.patch("sys.stdin", io.StringIO(json.dumps(v)))):
            self.assertEqual(cli.main(common + ["set-session-grant", self.mcp.session_id,
                                               "--expected-revision", "0", "--allow", "read", "write_others"]), 0)
            self.assertEqual(cli.main(common + ["explain-access", "--session", self.mcp.session_id]), 0)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                cli.main(common + ["save-checkpoint", "--typed"])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(cli.main(common + ["save-checkpoint"]), 0)
        number, explained, revision = stdout.getvalue().splitlines()
        self.assertEqual(number, "1")
        self.assertEqual(json.loads(explained)["session_grant"]["source"], "session_grant")
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], revision)
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                  (revision,)), [(["R"],)])


class Offline(unittest.TestCase):
    def test_local_log_fsyncs_parent_before_open_and_preserves_legacy_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = config.local_log_path(tmp)
            legacy = recovery_log.FileLogCopy(os.path.join(tmp, "recovery.log"))
            log = recovery_log.RecoveryLog(b"k" * 32, legacy, None)
            log.append({"kind": "commit", "decides": 1, "time": "synthetic"})
            raw = legacy.raw()
            with mock.patch.object(recovery_log, "_fsync_path", wraps=recovery_log._fsync_path) as sync:
                local = recovery_log.FileLogCopy.open_local(path)
            self.assertEqual(sync.call_args_list[0].args, (tmp,))
            self.assertEqual(local.raw(), raw)
            self.assertEqual(local.path, restore.Places(tmp).log)

    def test_adapter_principal_is_optional_and_validated(self):
        args = dict(tenant="pilot", data_dir="/data", socket="/run/upms.sock", pg_socket_dir="/run/pg",
                    pg_bin="/bin", owner_dir="/owner", service_dir="/services")
        disabled = config.parse(config.render(**args))
        self.assertIsNone(disabled.capture_adapter_principal)
        bound = new_id()
        enabled = config.parse(config.render(**args, capture_adapter_principal=bound))
        self.assertEqual(enabled.capture_adapter_principal, bound)
        self.assertEqual(enabled.settings()["sessions"]["capture_adapter_principal"], bound)
        with self.assertRaises(config.ConfigError):
            config.render(**args, capture_adapter_principal="capture")

    def test_session_manage_never_reaches_effective_grant(self):
        self.assertEqual(authz._grant_letters({"read": True, "manage": True}), {"r"})

    def test_C1_invalid_UTF8_and_ZIP_are_rejected_as_capture_errors(self):
        for text, reason in ((b"\xff", "invalid_utf8"), (b"PK\x03\x04", "file_type")):
            with self.assertRaises(UpmsError) as error:
                capture._limits(text)
            self.assertEqual(error.exception.to_dict(), {"error": "capture_rejected", "reason": reason})

    def test_W14_run_owned_names_and_independent_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = [1000]
            store = ObjectStore(str(Path(tmp) / "objects"), clock=lambda: now[0])
            self.addCleanup(store.close)
            unit, first, second = new_id(), new_id(), new_id()
            a = store.stage(first, unit, b"first")
            now[0] += 1
            b = store.stage(second, unit, b"second")
            self.assertNotEqual(a.name, b.name)
            self.assertEqual(a.name.split(".")[:2], [first, unit])
            self.assertEqual(b.name.split(".")[:2], [second, unit])
            self.assertIsNone(store.find_staged(second, unit, a.digest))
            now[0] = a.expiry
            self.assertEqual(store.expire_staged(), [a.name])
            self.assertEqual(store.find_staged(second, unit, b.digest), b)

    def test_checkpoint_authored_prefix_and_numeric_suffix(self):
        v = fields()
        encoded = checkpoint.prefix(v) + checkpoint.suffix(123)
        self.assertEqual(json.loads(encoded)["watermark_position"], 123)
        self.assertEqual(json.loads(encoded)["confirmed_work"][0]["evidence_refs"], [])
        with self.assertRaises(UpmsError):
            checkpoint.prefix({**v, "watermark_position": 7})

    def test_frame_rejects_invalid_time_and_reference(self):
        for value in ({"time": "2026-11-23"}, {"preceding_turn_refs": ["outside-shape"]}, {"files_in_use": 7}):
            with self.assertRaises(UpmsError):
                capture.parse_frame(value)
        self.assertEqual(capture.parse_frame({"time": "unknown"}), {"time": "unknown"})


@unittest.skipUnless(skeleton.UNIX, "needs Unix-domain sockets")
class UnixSessionCapture(CaptureCase):
    adapter = True

    def test_session_capture_and_checkpoint_use_the_authenticated_socket(self):
        self.d.bind()
        worker = threading.Thread(target=self.d.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 2)
        self.addCleanup(self.d.shutdown)
        with (Client(self.cfg.socket, self.secret["owner"], self.secret["cli"]) as direct,
              Client(self.cfg.socket, self.secret["owner"], self.secret["mcp"]) as mcp_conn,
              Client(self.cfg.socket, self.secret["owner"], self.secret["capture"]) as adapter):
            opened = mcp_conn.call("session_open", request_id=new_id(), integration={"name": "codex", "build": "test"})
            sid = opened["result"]["session_id"]
            state = direct.call("set_session_grant", session_id=sid, request_id=new_id(), expected_revision=0,
                                grant=bootstrap.DEFAULT_SESSION_GRANT)
            self.assertEqual(state["outcome"], "committed")
            turn = adapter.call("capture_turn", session_id=sid, request_id=new_id(), role="user",
                                text="socket turn")
            self.assertEqual(turn["result"]["source_classes"], ["R"])
            result = mcp_conn.call("save_checkpoint", request_id=new_id(), declarations=NONE, **fields())
            self.assertIsNotNone(json.loads(result["envelope"])["result"]["revision_id"])
