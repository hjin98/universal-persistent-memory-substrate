"""Amendment 28: admission, refusal and bare reply accounting."""
from contextlib import ExitStack, redirect_stdout
from dataclasses import replace
from io import BytesIO, StringIO
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from unittest import mock

from upms import archive, authz, backup, cli, credentials, daemon, mirror, release, replica, restore, restore_command
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_deletion, test_replica


UNAVAILABLE = {"id": 7, "error": "release_unavailable"}
CONFLICT = {"id": 7, "error": "recovery_log_unavailable", "reason": "log_conflict"}


class ReplyRules(test_deletion.DeletionFixture):
    adapter = True

    def authorization(self):
        return {"credential": self.secret["owner"].hex(), "reason": "Synthetic owner authorization"}

    def entries(self, op):
        return self.sql("SELECT entry_kind, c_ref, e_ref, released_revisions, session_id FROM canonical.release"
                        " WHERE operation = %s ORDER BY commit_position", (op,))

    def test_new_forms_are_withheld_until_their_size_entry_commits(self):
        owner = self.connection("cli")
        entry = SimpleNamespace(body={"kind": "restriction_tag", "needed_refs": [new_id()]})
        archives = self.inst.archives
        log = self.inst.logged.log
        for op, args, field in (
                ("backup_inventory", {"rescan": True}, "copies"),
                ("backup_kit", self.authorization(), "kit"),
                ("deletion_outside_question", {"waiting": True}, "confirmation_token"),
                ("restore_resolve", {"position": 1, **self.authorization()}, "targets"),
                ("restore_review", {"scope": self.scope, **self.authorization()}, "permission_entries")):
            with (self.subTest(op=op),
                  mock.patch.object(archives, "inventory", return_value={"copies": []}) as inventory,
                  mock.patch.object(log, "entry", return_value=entry),
                  mock.patch.object(log, "resolved", return_value={1: SimpleNamespace(body={"kind": "disposition"})}),
                  mock.patch.object(backup, "offer_kit", wraps=backup.offer_kit) as kit):
                before = self.entries(op)
                real_hit = self.inst.delivery.failpoints.hit

                def hit(point):
                    if point == "account.before_commit":
                        raise UpmsError("release_unavailable")
                    real_hit(point)

                with mock.patch.object(self.inst.delivery.failpoints, "hit", side_effect=hit) as cut:
                    refused = self.call(owner, op, **args)
                    self.assertEqual(set(refused), {"id", "error"})
                    self.assertEqual(refused, UNAVAILABLE)
                cut.assert_any_call("account.before_commit")
                self.assertEqual(self.entries(op), before)
                if op == "backup_inventory":
                    inventory.assert_called_once_with(rescan=True)
                if op == "backup_kit":
                    kit.assert_called_once()
                    self.assertIsNotNone(owner._kit_public)
                    signing = self.kms.get_secret(archive.SIGNING_SECRET)
                    self.assertIsNotNone(signing)
                    first_offer = owner._kit_public
                reply = self.call(owner, op, **args)["result"]
                self.assertIn(field, reply)
                row, = self.entries(op)[len(before):]
                self.assertEqual((row[0], row[1], row[3], row[4]), ("size_only", 0, [], None))
                self.assertGreater(row[2], 0)
                if op == "backup_kit":
                    self.assertTrue(self.kms.get_secret(archive.SIGNING_SECRET) == signing)
                    self.assertNotEqual(owner._kit_public[0], first_offer[0])
                    self.assertEqual(owner._kit_public[1], first_offer[1])
                    document, = self.sql("SELECT to_jsonb(r)::text FROM canonical.release r WHERE operation = %s"
                                         " ORDER BY commit_position DESC LIMIT 1", (op,))[0]
                    self.assertFalse(any(piece in document for piece in owner._kit_public))
                    self.assertNotIn("AGE-SECRET-KEY-", document)
                    shown = owner._kit_public
                    saved = self.entries(op)
                    with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                        self.assertEqual(self.call(owner, op, **args), UNAVAILABLE)
                    self.assertEqual(self.entries(op), saved)
                    self.assertNotEqual(owner._kit_public[0], shown[0])
                    withheld = owner._kit_public
                    self.assertIn("kit", self.call(owner, op, **args)["result"])
                    self.assertNotEqual(owner._kit_public[0], withheld[0])
                    self.assertEqual(owner._kit_public[1], shown[1])
                    self.assertEqual(len(self.entries(op)), len(saved) + 1)

    def test_missing_encoding_refuses_before_entering_mutating_handlers(self):
        owner = self.connection("cli")
        for op in ("backup_inventory", "backup_kit", "deletion_outside_question", "restore_resolve", "restore_review",
                   "set_session_grant", "set_permissions", "set_scope_config", "add_restriction_tag"):
            with self.subTest(op=op):
                who, _ = daemon.OPERATIONS[op]
                handler = mock.Mock(return_value={})
                with (mock.patch.object(self.inst, "delivery", None),
                      mock.patch.dict(daemon.OPERATIONS, {op: (who, handler)})):
                    self.assertEqual(self.call(owner, op, rescan=True), UNAVAILABLE)
                handler.assert_not_called()

    def test_captured_input_refusal_accounts_to_the_verified_session(self):
        adapter = self.connection("capture")
        args = dict(request_id=new_id(), session_id=self.mcp.session_id, role="user", text="Synthetic fixture",
                    source_message_id=[])
        before = self.entries("capture_turn")
        self.assertEqual(self.call(adapter, "capture_turn", **args),
                         {"id": 7, "error": "capture_rejected", "reason": "source_message_id"})
        added = self.entries("capture_turn")[len(before):]
        self.assertEqual(len(added), 1)
        row, = added
        self.assertEqual((row[0], row[1], row[4]), ("size_only", 0, self.mcp.session_id))
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(adapter, "capture_turn", **args), UNAVAILABLE)
        self.assertEqual(self.call(adapter, "capture_turn", **{**args, "session_id": new_id()}),
                         {"id": 7, "error": "not_found_or_unauthorized"})
        self.assertEqual(len(self.entries("capture_turn")), len(before) + 1)

    def test_early_conflict_discloses_exactly_the_authorized_fields(self):
        owner = self.connection("cli")
        core = replica.Core(None, None, None)
        core.startup_replay = core.log_conflicted = True
        before = self.sql("SELECT count(*) FROM canonical.release")
        with mock.patch.object(self.inst, "replica", core):
            self.assertEqual(self.call(owner, "restore_resolve", position=1, **self.authorization()), CONFLICT)
            self.assertEqual(self.call(owner, "restore_resolve", credential="00", reason="Synthetic fixture"),
                             {"id": 7, "error": "forbidden", "reason": "reauthentication_required"})
            self.assertEqual(self.call(self.mcp, "expand", revision=new_id()), UNAVAILABLE)
            self.assertEqual(self.call(self.connection("capture"), "capture_turn", session_id=self.mcp.session_id),
                             UNAVAILABLE)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release"), before)

    def test_rescan_waits_at_the_gate(self):
        owner = self.connection("cli")
        core = replica.Core(None, None, None)
        core.active, core.gate = True, new_id()
        with (mock.patch.object(self.inst, "replica", core),
              mock.patch.object(self.inst.archives, "inventory", return_value={}) as inventory):
            self.assertEqual(self.call(owner, "backup_inventory", rescan=True), {"id": 7, "error": "replica_unavailable"})
            inventory.assert_not_called()
            self.assertIn("result", self.call(owner, "backup_inventory"))
            inventory.assert_called_once_with(rescan=False)

    def test_configuration_requires_current_replica_proof(self):
        owner = self.connection("cli")
        core = replica.Core(None, None, None)
        core.active, core.gate = True, new_id()
        allowed, _ = daemon.OPERATIONS["backup_config_set"]
        reply = {"revision_no": 19}
        config = mock.Mock(return_value=reply)
        with (mock.patch.object(self.inst, "replica", core),
              mock.patch.dict(daemon.OPERATIONS, {"backup_config_set": (allowed, config)})):
            before = self.entries("backup_config_set")
            for seen in (None, SimpleNamespace(standby=False, keys=True), SimpleNamespace(standby=True, keys=False)):
                with self.subTest(seen=seen), mock.patch.object(core, "current", return_value=seen):
                    with mock.patch.object(self.inst.delivery, "acknowledge",
                                           wraps=self.inst.delivery.acknowledge) as accounting:
                        self.assertEqual(self.call(owner, "backup_config_set", **self.authorization()), UNAVAILABLE)
                    accounting.assert_not_called()
            self.assertEqual(config.call_count, 3)
            self.assertEqual(self.entries("backup_config_set"), before)
            with mock.patch.object(core, "current", return_value=SimpleNamespace(standby=True, keys=True)):
                self.assertEqual(self.call(owner, "backup_config_set", **self.authorization()), {"id": 7, "result": reply})
            self.assertEqual(len(self.entries("backup_config_set")), len(before) + 1)

    def test_admitted_owner_log_conflicts_reach_bare_accounting(self):
        owner = self.connection("cli")
        auth = {**self.authorization(), "request_id": new_id()}
        for op, args, target, method in (
                ("backup_config_set", {**auth, "replica_enabled": False}, self.inst.logged, "run"),
                ("restore_review", {**auth, "scope": self.scope, "restore_id": new_id(), "entries": [],
                                    "eligible_processors": [], "default_session_grant": {}}, restore, "review")):
            delivery = self.inst.delivery
            entries = self.entries(op)
            fault = daemon.PositionConflict("Synthetic log conflict")
            with (self.subTest(op=op), mock.patch.object(target, method, side_effect=fault) as blocked,
                  mock.patch.object(delivery, "acknowledge", wraps=delivery.acknowledge) as ack,
                  mock.patch.object(delivery, "_size_only", wraps=delivery._size_only) as size,
                  mock.patch.object(release, "account", side_effect=UpmsError("release_unavailable")) as account):
                self.assertEqual(self.call(owner, op, **args), UNAVAILABLE)
                blocked.assert_called_once()
                ack.assert_called_once()
                self.assertIs(ack.call_args.kwargs["bare"], True)
                size.assert_called_once()
                self.assertIs(size.call_args.kwargs["bare"], True)
                account.assert_called_once()
                self.assertEqual(self.entries(op), entries)

    def test_missing_encoding_keeps_the_seven_diagnostics(self):
        owner = self.connection("cli")
        request = new_id()
        self.assertIn("result", self.call(owner, "rebuild", request_id=request, tier="E1"))
        with (mock.patch.object(self.inst, "delivery", None),
              mock.patch.object(self.d.host_checks, "check", return_value={})):
            for op, args in (("ping", {}), ("status", {}), ("hostcheck", {}), ("explain_capture", {}),
                             ("backup_status", {}), ("backup_inventory", {}),
                             ("rebuild", {"status": True, "request_id": request, "tier": "E1"})):
                with self.subTest(op=op):
                    self.assertIn("result", self.call(owner, op, **args))

    def test_owner_archive_refusal_is_bare_under_failed_accounting(self):
        owner = self.connection("cli")
        before = self.entries("backup_run")
        failure = UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
        with (mock.patch.object(self.inst.archives, "run", side_effect=failure) as blocked,
              mock.patch.object(self.inst.delivery, "acknowledge", side_effect=AssertionError) as accounting):
            self.assertEqual(self.call(owner, "backup_run"), {"id": 7, **failure.to_dict()})
        blocked.assert_called_once()
        accounting.assert_not_called()
        self.assertEqual(self.entries("backup_run"), before)

    def test_restore_controls_report_durable_facts_while_closed_and_gated(self):
        core = replica.Core(None, None, None)
        identity = new_id()
        owner = self.connection("cli")
        auth = {**self.authorization(), "restore_id": identity}
        for op, fn, args in (("restore_acknowledge", "acknowledge_unproven", {**auth, "confirmed": True}),
                             ("restore_attest_continuity", "attest_continuity",
                              {**auth, "answer": "unknown", "candidate_digest": "fixture"})):
            with (self.subTest(op=op), mock.patch.object(self.inst, "replica", core),
                  mock.patch.object(self.inst, "restore_pending", identity),
                  mock.patch.object(restore, fn) as operation,
                  mock.patch.object(self.d, "restore_opened")):
                before = self.entries(op)
                operation.return_value = {"state": "restore_unproven", "restore_id": identity}
                with mock.patch.object(self.inst, "delivery", None):
                    self.assertEqual(self.call(owner, op, **args), {"id": 7, "result": operation.return_value})
                self.inst.restore_pending = None
                core.active, core.gate = True, identity
                operation.return_value = {"state": "open", "restore_id": identity}
                with mock.patch.object(self.inst, "delivery", None):
                    self.assertEqual(self.call(owner, op, **args), {"id": 7, "result": operation.return_value})
                self.assertEqual(self.entries(op), before)
                core.gate = None
                with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                    self.assertEqual(self.call(owner, op, **args), UNAVAILABLE)
                self.assertEqual(self.entries(op), before)
                self.assertEqual(self.call(owner, op, **args), {"id": 7, "result": operation.return_value})
                self.assertEqual(operation.call_count, 4)
                self.assertEqual(len(self.entries(op)), len(before) + 1)

    def test_quiescing_has_no_unrecorded_agent_or_capture_reason(self):
        adapter, owner = self.connection("capture"), self.connection("cli")
        with mock.patch.object(self.d, "_quiescing", True):
            for conn, op, args in ((adapter, "capture_turn", {"session_id": self.mcp.session_id}),
                                   (self.mcp, "expand", {"revision": new_id()})):
                self.assertEqual(self.d.dispatch(conn, {"id": 7, "op": op, "args": args}), UNAVAILABLE)
            self.assertEqual(self.d.dispatch(owner, {"id": 7, "op": "status", "args": {}}),
                             {"id": 7, "error": "restore_incomplete", "reason": "replacing_instance"})

    def test_reply_accounting_cannot_bypass_a_refused_storage_admission(self):
        adapter, owner = self.connection("capture"), self.connection("cli")
        fault = UpmsError("schema_unsupported", reason="gate_b_enablement_closed")
        entries = self.sql("SELECT count(*) FROM canonical.release")
        with (mock.patch.object(daemon.gateb_entry, "admit", side_effect=fault) as gate,
              mock.patch.object(self.inst.delivery, "acknowledge") as accounting):
            for conn, op, args in ((adapter, "capture_turn", {"session_id": self.mcp.session_id}),
                                   (self.mcp, "expand", {"revision": new_id()})):
                with self.subTest(op=op):
                    self.assertEqual(self.d.dispatch(conn, {"id": 7, "op": op, "args": args}), UNAVAILABLE)
            self.assertEqual(self.d.dispatch(owner, {"id": 7, "op": "status", "args": {}}),
                             {"id": 7, **fault.to_dict()})
        self.assertEqual(gate.call_count, 3)
        accounting.assert_not_called()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release"), entries)

    def test_handoff_preserves_the_accounting_failure_when_serving_is_lost(self):
        connections = [self.connection(who) for who in ("cli", "capture", "mcp")]
        with mock.patch.object(self.inst, "while_serving", side_effect=UpmsError("fenced")):
            for conn in connections:
                wire = BytesIO()
                self.d.hand_over(conn, wire, UNAVAILABLE)
                self.assertEqual(json.loads(wire.getvalue()), UNAVAILABLE)

    def test_W11_bound_mutations_reject_omitted_client_identity_without_effect(self):
        owner, agent, adapter = self.connection("cli"), self.mcp, self.connection("capture")
        auth = self.authorization()
        writes = {
            "session_open": (self.connection("mcp"), {"integration": {"name": "fixture", "build": "1"}}),
            "capture_direct": (owner, {"text": "Synthetic fixture"}),
            "capture_turn": (adapter, {"session_id": agent.session_id, "role": "user", "text": "Synthetic fixture"}),
            "config_apply": (owner, {"digest": self.cfg.digest}),
            "restore_resolve": (owner, {**auth, "position": 1, "choice": "set_aside"}),
            "restore_review": (owner, {**auth, "scope": self.scope, "restore_id": new_id(), "entries": [],
                                       "eligible_processors": [], "default_session_grant": {}}),
            "backup_config_set": (owner, {**auth, "replica_enabled": False}),
            "index_key_rotate": (owner, {}),
            "rebuild": (owner, {"tier": "E1"}),
            "save_note": (agent, {"text": "Synthetic fixture", "declarations": [{"kind": "none"}]}),
            "add_rendering": (agent, {"of_revision": new_id(), "of_span": 0, "declarations": [{"kind": "none"}],
                                      "edits": [{"insert_at": 0, "text": "Synthetic fixture",
                                                 "link_ref": new_id(), "basis": "Synthetic fixture"}]}),
            "save_checkpoint": (owner, {"objective": "Synthetic fixture"}),
            **{op: (owner, {}) for op in ("set_permissions", "set_scope_config", "add_restriction_tag",
                                          "set_session_grant", "correct", "redact", "suppress", "lift_suppression",
                                          "delete_preview", "delete_confirm", "cancel_deletion", "deletion_attest",
                                          "record_coordination", "close_coordination")},
        }
        durable = ("SELECT (SELECT count(*) FROM canonical.idempotency),"
                   " (SELECT count(*) FROM canonical.event), (SELECT count(*) FROM canonical.control),"
                   " (SELECT count(*) FROM serving.e1_rebuild),"
                   " (SELECT last_position - (SELECT count(*) FROM canonical.release r WHERE r.tenant_id = t.tenant_id)"
                   " FROM upms_meta.tenant t WHERE t.tenant_id = %s)")
        before, head = self.sql(durable, (self.tenant,)), self.inst.logged.log.head
        for op, (conn, args) in writes.items():
            with self.subTest(op=op):
                reply = self.call(conn, op, **args)
                if "error" in reply:
                    error = reply
                else:
                    self.assertIn("envelope", reply.get("result", {}))
                    error = self.envelope(reply["result"])["error"]
                    self.assertIsNotNone(error)
                reason = {"index_key_rotate": "index_rotation", "rebuild": "rebuild"}.get(op, "request_id")
                self.assertEqual((error["error"], error.get("reason")), ("plan_invalid", reason))
                self.assertEqual((self.sql(durable, (self.tenant,)), self.inst.logged.log.head), (before, head))

    def test_W11_approval_effect_survives_an_unrecorded_reply(self):
        owner = self.connection("cli")
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        budget = {"engine_ms": 100, "content_ref": 100}
        ref = daemon.escalation.offer(self.inst.delivery, caller, self.scope, "expand", None, budget,
                                      {"revision": new_id()})
        phase = "SELECT phase FROM canonical.retrieval_escalation WHERE approval_ref = %s"
        before = self.entries("approve")
        stopped = UpmsError("plan_invalid", reason="fixture_effect")
        with mock.patch.object(daemon.escalation, "_advance", side_effect=stopped) as cut:
            self.assertEqual(self.call(owner, "approve", approval_ref=ref), {"id": 7, **stopped.to_dict()})
        cut.assert_called_once()
        self.assertEqual(self.sql(phase, (ref,)), [(daemon.escalation.REQUEST,)])
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(owner, "approve", approval_ref=ref), UNAVAILABLE)
        self.assertEqual(self.sql(phase, (ref,)), [(daemon.escalation.APPROVED,)])
        self.assertEqual(self.call(owner, "approve", approval_ref=ref),
                         {"id": 7, "error": "not_found_or_unauthorized"})
        self.assertEqual(self.entries("approve"), before)

    def test_W11_exempt_controls_reach_their_effect_without_a_client_identity(self):
        owner, auth = self.connection("cli"), self.authorization()
        identity = new_id()
        routed = (
            ("approve", {"approval_ref": identity}, daemon.escalation, "approve"),
            ("scope_key_rotate", {}, self.inst.archives, "rotate"),
            ("backup_run", {}, self.inst.archives, "run"),
            ("backup_reconcile", {**auth, "restore_id": identity, "none": True}, self.inst.archives, "reconcile"),
            ("restore_acknowledge", {**auth, "restore_id": identity, "confirmed": True}, restore, "acknowledge_unproven"),
            ("restore_attest_continuity", {**auth, "restore_id": identity, "candidate_digest": "fixture",
                                           "answer": "unknown"}, restore, "attest_continuity"),
            ("restore_repair_payloads", {"archive": "fixture", "kit": "fixture", "recovery_key": "fixture"},
             restore_command, "repair_payloads"),
            ("restore_prepare_live", {**auth, "confirmed": True, "archive_id": identity, "cut": 1,
                                      "signing_public": "fixture"}, restore_command, "guard_archive"),
            ("backup_inventory", {"rescan": True}, self.inst.archives, "inventory"),
            ("backup_kit", auth, backup, "offer_kit"),
        )
        position = "SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s"
        before = self.sql(position, (self.tenant,)), self.inst.logged.log.head
        for op, args, obj, attr in routed:
            with (self.subTest(op=op),
                  mock.patch.object(obj, attr, side_effect=UpmsError("plan_invalid", reason="fixture_effect")) as cut):
                reply = self.d.dispatch(owner, {"id": 7, "op": op, "args": args})
                self.assertEqual(reply, {"id": 7, "error": "plan_invalid", "reason": "fixture_effect"})
                cut.assert_called_once()
                self.assertEqual((self.sql(position, (self.tenant,)), self.inst.logged.log.head), before)
        out = StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit) as help_exit:
            cli.main(["--help"])
        self.assertEqual(help_exit.exception.code, 0)
        for phrase in ("keys rotate-scope", "backup inventory --rescan", "confirmation token", "Inspect state"):
            self.assertIn(phrase, " ".join(out.getvalue().split()))


class LivePreparation(test_deletion.DeletionFixture):
    def test_W11_live_preparation_keeps_the_guard_after_its_reply_fails(self):
        owner = self.connection("cli")
        auth = {"credential": self.secret["owner"].hex(), "reason": "Synthetic owner authorization"}
        before_offer = UpmsError("archive_failed", reason="target_unavailable")
        with mock.patch.object(backup, "offer_kit", side_effect=before_offer) as cut:
            self.assertEqual(self.call(owner, "backup_kit", **auth), {"id": 7, **before_offer.to_dict()})
        cut.assert_called_once()
        self.assertIsNone(self.kms.get_secret(archive.SIGNING_SECRET))
        self.assertIsNone(owner._kit_public)
        kit = archive.Kit.parse(self.call(owner, "backup_kit", **auth)["result"]["kit"])
        self.assertIn("result", self.call(owner, "backup_config_set", **auth, request_id=new_id(),
                                          expected_revision=0, confirmation=backup.confirmation_code(kit)))
        args = {**auth, "confirmed": True, "archive_id": new_id(), "cut": 1,
                "signing_public": kit.signing_public_key}
        frame = {"id": 7, "op": "restore_prepare_live", "args": args}
        self.addCleanup(self.d.cancel_quiesce)
        self.addCleanup(self.d.restore_replacement_ready.clear)
        root = Path(self.cfg.owner_dir) / "restore-archives"
        before_effect = UpmsError("archive_failed", reason="target_unavailable")
        with mock.patch.object(restore_command, "guard_archive", side_effect=before_effect) as cut:
            self.assertEqual(self.d.dispatch(owner, frame), {"id": 7, **before_effect.to_dict()})
        cut.assert_called_once()
        self.assertEqual(list(root.glob("*.upmsarc")), [])
        self.assertFalse(self.d._quiescing)
        before = self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'restore_prepare_live'")

        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.d.dispatch(owner, frame), UNAVAILABLE)
        saved, = root.glob("*.upmsarc")
        self.assertGreater(saved.stat().st_size, 0)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'restore_prepare_live'"),
                         before)
        self.assertFalse(self.d._quiescing)
        self.assertFalse(self.d.restore_replacement_ready.is_set())

        retried = root / self.d.dispatch(owner, frame)["result"]["name"]
        self.assertTrue(self.d.restore_replacement_ready.is_set())
        self.assertNotEqual(retried, saved)
        self.assertEqual(set(root.glob("*.upmsarc")), {saved, retried})


class CaptureCuts(test_replica.ReplicaDeletionFixture):
    def test_BK6_known_configuration_replay_and_disable_at_the_gate(self):
        self.enable()
        request = self.backup_args(True)
        first = self.call("backup_config_set", **request)["result"]
        core = self.inst.replica
        revision = "SELECT max(revision_no) FROM canonical.backup_config"
        entries = "SELECT count(*) FROM canonical.release WHERE operation = 'backup_config_set'"
        accounted = self.sql(entries)
        core.gate = new_id()
        core.seen = replica.Seen(core.binding(), monotonic(), False, True, False, False)
        with mock.patch.object(self.inst.delivery, "acknowledge", wraps=self.inst.delivery.acknowledge) as ack:
            self.assertEqual(self.call("backup_config_set", **request), {"id": 1, "error": "release_unavailable"})
        ack.assert_not_called()
        self.assertEqual((self.sql(revision), self.sql(entries)), ([(first["revision_no"],)], accounted))

        core.seen = core.seen._replace(keys=True)
        self.assertEqual(self.call("backup_config_set", **request)["result"], first)
        self.assertEqual(self.sql(entries), [(accounted[0][0] + 1,)])
        core.seen = None
        refused = self.backup_args(False, confirmation="wrong confirmation")
        self.assertEqual(self.call("backup_config_set", **refused),
                         {"id": 1, "error": "plan_invalid", "reason": "kit_not_confirmed"})
        self.assertTrue(core.gated)
        disable = self.backup_args(False)
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call("backup_config_set", **disable), {"id": 1, "error": "release_unavailable"})
        self.assertFalse(core.gated)
        self.assertEqual(self.sql(revision), [(first["revision_no"] + 1,)])
        self.assertEqual(self.sql(entries), [(accounted[0][0] + 1,)])
        self.assertEqual(self.call("backup_config_set", **disable)["result"]["revision_no"], first["revision_no"] + 1)
        self.assertEqual(self.sql(entries), [(accounted[0][0] + 2,)])

    def test_W67_capture_refusal_separates_the_commit_and_reply(self):
        self.enable()
        session = self.mcp_session().session_id
        self.inst.cfg = replace(self.inst.cfg, capture_adapter_principal=self.ids["services"]["capture"])
        self.secrets["capture"] = credentials.read_credential(self.inst.places.path("capture")).hex()
        adapter = self.connection("capture")
        entries = "SELECT count(*) FROM canonical.release WHERE operation = %s"
        events = "SELECT count(*) FROM canonical.event WHERE channel IN ('captured_turn', 'direct_entry')"
        for op in ("capture_direct", "capture_turn"):
            conn = self.cli if op == "capture_direct" else adapter
            turn = {} if op == "capture_direct" else {"session_id": session, "role": "user"}
            for service in ("mirror", "standby"):
                for committed in (False, True):
                    with self.subTest(op=op, service=service, committed=committed), ExitStack() as stack:
                        before, accounted = self.sql(events)[0][0], self.sql(entries, (op,))[0][0]
                        head = self.inst.logged.log.head
                        core = self.inst.replica
                        if service == "mirror":
                            part = "publish" if committed else "stage"
                            armed = []
                            if committed:
                                real_hit = self.inst.failpoints.hit

                                def arm(point):
                                    if point == "capture.after_commit_before_rename":
                                        self.assertEqual(self.sql(events), [(before + 1,)])
                                        armed.append(point)
                                    real_hit(point)

                                stack.enter_context(mock.patch.object(self.inst.failpoints, "hit", side_effect=arm))

                            def fail_mirror(*args, **kwargs):
                                if committed:
                                    self.assertEqual(armed, ["capture.after_commit_before_rename"])
                                raise UpmsError("replica_unavailable")

                            fault = stack.enter_context(mock.patch.object(mirror, part, side_effect=fail_mirror))
                        else:
                            # Cut an actual standby read, either the admission check or the confirmation after COMMIT.
                            standby = core.standby
                            check = standby.secondary_head
                            reached = []

                            def read(*args):
                                landed = self.sql(events)[0][0] > before
                                if landed == committed:
                                    reached.append(landed)
                                    raise UpmsError("replica_unavailable")
                                return check(*args)

                            fault = stack.enter_context(mock.patch.object(standby, "secondary_head", side_effect=read))
                        args = {"request_id": new_id(), "text": "Synthetic capture durability fixture", **turn}
                        reply = self.call(op, conn=conn, **args)
                        self.assertGreater(fault.call_count, 0)
                        if service == "standby":
                            self.assertIn(committed, reached)
                        expects_entry = op == "capture_turn" and service == "mirror"
                        code = ("release_unavailable" if op == "capture_turn" and service == "standby" else
                                "replica_unavailable")
                        self.assertEqual(reply, {"id": 1, "error": code})
                        self.assertEqual(self.sql(events), [(before + committed,)])
                        self.assertEqual(self.sql(entries, (op,)), [(accounted + expects_entry,)])
                        self.assertEqual(self.inst.logged.log.head, head)
