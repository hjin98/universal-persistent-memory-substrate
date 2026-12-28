"""Increment 13a branches of DEC-1/DEC-0, COORD-1, T55, T63, T64-sum, X1, X30 and W-6."""
from __future__ import annotations

import io
import json
import unittest
from contextlib import ExitStack
from unittest import mock

from upms import authz, checkpoint, cli, coordination, daemon, delivery, mcp, reads, refsize, release
from upms.errors import UpmsError
from upms.ids import new_id

from .test_session_capture import CaptureCase, NONE, fields


class CoordinationCase(CaptureCase):
    def send(self, conn, operation, **args):
        out = self.ok(conn, operation, **args)
        if out["right_id"] is not None:
            self.ok(conn, "begin_send", right_id=out["right_id"])
            self.ok(conn, "end_send", right_id=out["right_id"])
        return out

    def offer(self, conn=None, **fields):
        conn = conn or self.mcp
        args = {"kind": "commitment", "key": "test " + new_id(), "value": "implementation due",
                "declarations": NONE, **fields}
        out = self.send(conn, "record_coordination", request_id=new_id(), **args)
        offer = json.loads(out["result"])["key_offer"]
        self.assertIsNone(self.envelope(out)["error"])
        return args, offer

    def write(self, args, offer, choice, conn=None, **options):
        wire = {**args, "key_offer_ref": offer["offer_id"], "key_choice": choice, **options}
        wire.setdefault("request_id", new_id())
        out = self.send(conn or self.mcp, "record_coordination", **wire)
        return self.envelope(out)

    def create(self, conn=None, choice=None, **fields):
        args, offer = self.offer(conn, **fields)
        label = args["key"] if isinstance(args["key"], str) else args["key"].get("identifier", "label")
        while token := offer["continuation_token"]:         # §12.1 item 1: every page before the choice
            out = self.send(conn or self.mcp, "record_coordination", continuation_token=token)
            page = json.loads(out["result"])["key_offer"]
            offer = {**page, "offer_id": offer["offer_id"]}
        env = self.write(args, offer, choice or {"new": {"label": label, "language": "en"}}, conn)
        self.assertIsNone(env["error"])
        return env["result"]

    def close_record(self, revision, to_status="fulfilled", conn=None, **fields):
        out = self.send(conn or self.mcp, "close_coordination",
                        **{"revision": revision, "to_status": to_status,
                           "request_id": new_id(), "declarations": NONE, **fields})
        return self.envelope(out)

    def line(self, revision, conn=None, detail="excerpt"):
        out = self.send(conn or self.mcp, "expand", revision=revision, detail=detail)
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"], self.envelope(out))
        return json.loads(out["result"])["lines"][0]


class RemovalRead(CoordinationCase):
    def test_p72_coordination_snapshot_cannot_open_a_withdrawn_key(self):
        target = self.create(value="old coordination value")["revision_id"]
        cache, scope = self.inst.committer.key_cache, self.ids["scope"]
        original = coordination._open
        opened = []

        def cross(conn, committer, revision, purpose, sealed):
            if revision == target and not opened:
                def fence(txn):
                    cache.drop_subject(target)
                    release.fence(txn, [scope])
                committer.internal(fence)
                try:
                    return original(conn, committer, revision, purpose, sealed)
                finally:
                    opened.append(cache.holds(identity, 1))
            return original(conn, committer, revision, purpose, sealed)

        identity, = self.sql("SELECT key_id FROM canonical.key_inventory WHERE subject_ref=%s", (target,))[0]
        with mock.patch.object(coordination, "_open", side_effect=cross):
            self.line(target)
        self.assertEqual(opened, [False], "an old coordination snapshot refilled the invalidated key")


class KeysAndConflicts(CoordinationCase):
    def test_p46_stale_coordination_writes_report_only_a_readable_current_revision(self):
        label = "revision " + new_id()
        first = self.create(key=label)
        revision = first["revision_id"]
        args, offer = self.offer(key=label)
        stale = self.write(args, offer, {"supersede": revision}, expected_revision=new_id())
        with self.subTest("explicit precondition"):
            self.assertEqual(stale["error"], {"error": "revision_conflict", "current_revision": revision})
        active = self.write(args, offer, {"supersede": revision})["result"]["revision_id"]
        cases = (("record_coordination", {**args, "key_offer_ref": offer["offer_id"],
                                          "key_choice": {"supersede": revision}}),
                 ("close_coordination", {"revision": revision, "to_status": "fulfilled", "declarations": NONE}))

        def errors(requests):
            return [self.envelope(self.send(self.mcp, operation, request_id=request, **wire))["error"]
                    for (operation, wire), request in zip(cases, requests)]

        requests = [new_id(), new_id()]
        with self.subTest("readable current revision"):
            self.assertEqual(errors(requests), [{"error": "revision_conflict", "current_revision": active}] * 2)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                 (active,))
        with self.subTest("replay after narrowing"):
            self.assertEqual(errors(requests), [{"error": "revision_conflict"}] * 2)
        self.assertEqual(errors([new_id(), new_id()]), [{"error": "revision_conflict"}] * 2)

    def test_a_refused_expand_with_a_task_reference_that_is_no_text_is_an_ordinary_refusal(self):
        for task_ref in ("\ud800", "a\x00b", "", "t" * 129, 7):
            with self.subTest(task_ref=task_ref):
                out = self.send(self.mcp, "expand", revision=new_id(), task_ref=task_ref)
                self.assertIn(self.envelope(out)["error"]["error"], ("plan_invalid", "not_found_or_unauthorized"))

    def test_a_task_reference_that_is_no_text_stores_and_shows_nothing(self):
        """F-GP50R-02: it is refused before the write or the read, and not when the answer is accounted."""
        saved = self.envelope(self.send(self.mcp, "save_note", request_id=new_id(), text="Synthetic task note.",
                                        declarations=NONE))
        self.assertIsNone(saved["error"])
        source = saved["result"]["revision_id"]
        rendering = {"of_revision": source, "of_span": 0, "declarations": NONE, "edits": [
            {"insert_at": 0, "text": "Annotation. ", "link_ref": source, "basis": "fixture"}]}
        good = self.send(self.mcp, "add_rendering", request_id=new_id(), **rendering)
        self.assertIsNone(self.envelope(good)["error"])         # only its task is wrong below
        record = self.create()["revision_id"]
        tables = [self.sql(f"SELECT count(*) FROM canonical.{name}") for name in ("event", "rendering")]
        for task_ref in ("\ud800", "a\x00b", "", "t" * 129, 7):
            for op, args in (("save_note", {"request_id": new_id(), "text": "Synthetic refused note.",
                                            "declarations": NONE}),
                             ("save_checkpoint", {"request_id": new_id(), "declarations": NONE,
                                                  **{k: v for k, v in fields().items() if k != "task_ref"}}),
                             ("get_context", {}),       # what continues the checkpoint's task
                             ("add_rendering", {"request_id": new_id(), **rendering}),
                             ("expand", {"revision": source}), ("expand", {"revision": record})):
                results = "SELECT count(*) FROM canonical.idempotency"
                (stored,), = self.sql(results)
                with (self.subTest(op, task_ref=task_ref), ExitStack() as untouched):
                    # A checkpoint's name is an argument of the save: its own capture refuses it, for good (D4 6.2).
                    for owner, name in ((reads, "expand"), (reads, "_text"), (daemon.overview, "get"), (self.inst.store, "stage"),
                                        (daemon.capture, "_quota" if op == "save_checkpoint" else "_capture")):
                        untouched.enter_context(mock.patch.object(owner, name, side_effect=AssertionError(name + " began")))
                    refused = self.envelope(self.send(self.mcp, op, task_ref=task_ref, **args))["error"]
                    self.assertEqual(refused, {"error": "plan_invalid", "reason": "task_ref"})
                    self.assertEqual(self.sql(results), [(stored + (op == "save_checkpoint"),)])
        self.assertEqual([self.sql(f"SELECT count(*) FROM canonical.{name}")
                          for name in ("event", "rendering")], tables)
        # The owner's own entry, and a correction, reach the same store.
        saving = {**fields("a\x00b"), "request_id": new_id()}
        refused = self.envelope(self.ok(self.connection("cli"), "save_checkpoint", **saving))["error"]
        self.assertEqual(refused, {"error": "plan_invalid", "reason": "task_ref"})
        with self.assertRaises(UpmsError) as error:
            checkpoint.prefix(fields("a\x00b"))
        self.assertEqual(error.exception.to_dict(), {"error": "plan_invalid", "reason": "task_ref"})

    def test_T55_W6_key_choices_system_key_and_duplicate_registry(self):
        label = f"driver-{new_id()}"
        first = self.create(key=label, kind="ownership_claim")
        args, offer = self.offer(key=label, kind="ownership_claim")
        self.assertIn(first["revision_id"], {r["revision_id"] for r in offer["similar_open_records"]})
        duplicate = self.write(args, offer, {"new": {"label": label, "language": "en"}})
        self.assertEqual(duplicate["error"], {"error": "revision_conflict", "reason": "duplicate_key"})
        second = self.write(args, offer, {"reuse": first["key_id"]})["result"]
        self.assertEqual(second["key_id"], first["key_id"])
        line = self.line(first["revision_id"])
        self.assertIn(second["revision_id"], [entry["revision_id"] for entry in line["conflicts"]])
        third = self.write(args, offer, {"supersede": second["revision_id"]})["result"]
        self.assertEqual(third["key_id"], first["key_id"])
        self.assertEqual(self.line(second["revision_id"])["status"], "superseded")
        syskey = {"system": "issue tracker", "identifier": new_id()}
        system = self.create(key=syskey, choice={"new": {"label": "接口", "language": "zh-Hans"}})
        shown = self.line(system["revision_id"])["key"]
        self.assertEqual(shown, {"key_id": system["key_id"], **syskey, "labels": {"zh-hans": "接口"}})
        sealed = self.sql("SELECT sealed FROM canonical.key_registry_entry WHERE key_id = %s", (system["key_id"],))[0][0]
        self.assertNotIn("接口".encode(), bytes(sealed))

    def test_O2_system_of_record_keys_do_not_get_duplicate_cues(self):
        common = "tracker-" + new_id()
        args = {"system": common, "identifier": "#41"}
        first = self.create(key=args, choice={"new": {"label": "tracker item", "language": "en"}})
        second = self.create(key={**args, "identifier": "#42"},
                             choice={"new": {"label": "tracker item", "language": "en"}})
        for row in (first, second):
            self.assertEqual(self.line(row["revision_id"])["possible_duplicate_key"], [])

    def test_T55_V38_same_key_conflict_duplicate_cue_and_overdue(self):
        label = "runtime " + new_id()
        first = self.create(key=label, value="first view", due="2000-01-01T00:00:00Z")
        second = self.create(key=label, value="second view", choice={"reuse": first["key_id"]})
        other = self.create(key=label + " alternative", value="a different key")
        for this, peer in ((first, second), (second, first)):
            line = self.line(this["revision_id"])
            self.assertEqual(line["kind"], "commitment")
            self.assertEqual(line["author"], "session:" + self.mcp.session_id)
            self.assertIn("M", line["source_classes"])
            self.assertIn({"reason": "same_key", "revision_id": peer["revision_id"], "author": line["author"]},
                          line["conflicts"])
            self.assertIn(other["revision_id"], line["possible_duplicate_key"])
            self.assertNotIn(other["revision_id"], [c["revision_id"] for c in line["conflicts"]])
        overdue = self.line(first["revision_id"])
        self.assertEqual((overdue["due"], overdue["overdue"], overdue["status"], overdue["value"]),
                         ("2000-01-01T00:00:00+00:00", True, "open", "first view"))

    def test_X30_V21_V22_wrong_session_conflict_and_direct_curator(self):
        direct = self.connection("cli")
        first = self.create(direct)
        label = self.line(first["revision_id"])["key"]["labels"]["en"]
        args, offer = self.offer(key=label)
        conflicting = self.write(args, offer, {"supersede": first["revision_id"]})["result"]
        self.assertTrue(conflicting["conflict"])
        self.assertEqual(self.line(first["revision_id"])["status"], "open")
        self.assertIn("unauthorized_superseded", [c["reason"] for c in self.line(first["revision_id"])["conflicts"]])
        close = self.close_record(first["revision_id"], expected_revision=new_id())
        self.assertEqual(close["result"]["status"], "conflict")
        self.assertEqual(self.line(first["revision_id"])["status"], "open")
        args, offer = self.offer(direct, key=label)
        successor = self.write(args, offer, {"supersede": conflicting["revision_id"]}, direct)["result"]
        self.assertFalse(successor["conflict"])
        self.assertEqual(self.line(conflicting["revision_id"])["status"], "superseded")

    def test_X30_duplicate_cue_does_not_name_a_restricted_source(self):
        label = "connector " + new_id()
        first = self.create(key=label)
        second = self.create(key=label + " modified")
        self.assertIn(second["revision_id"], self.line(first["revision_id"])["possible_duplicate_key"])
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                 (second["revision_id"],))
        self.assertNotIn(second["revision_id"], json.dumps(self.line(first["revision_id"])))

    def test_key_offer_all_pages_required_and_retry_rechecks_eligibility(self):
        label = "offer command " + new_id()
        existing = [self.create(key=f"{label} {i}") for i in range(4)]
        args = {"kind": "commitment", "key": label, "value": "offer only", "declarations": NONE}
        rid = new_id()
        before = self.sql("SELECT (SELECT count(*) FROM canonical.coordination),"
                          " (SELECT count(*) FROM canonical.key_registry_entry),"
                          " (SELECT count(*) FROM canonical.coordination_action)")
        first = self.send(self.mcp, "record_coordination", request_id=rid, max_content=530, **args)
        offer = json.loads(first["result"])["key_offer"]
        self.assertGreater(offer["remaining"], 0)
        self.assertEqual(self.sql("SELECT (SELECT count(*) FROM canonical.coordination),"
                                  " (SELECT count(*) FROM canonical.key_registry_entry),"
                                  " (SELECT count(*) FROM canonical.coordination_action)"), before)
        env = self.write(args, offer, {"reuse": existing[0]["key_id"]})
        self.assertEqual(env["error"], {"error": "plan_invalid", "reason": "key_offer_incomplete"})
        counts = [offer["returned"]]
        while offer["continuation_token"]:
            out = self.send(self.mcp, "record_coordination", continuation_token=offer["continuation_token"],
                            max_content=530)
            offer = json.loads(out["result"])["key_offer"]
            counts.append(offer["returned"])
        self.assertEqual(sum(counts), len(existing))
        self.assertIsNone(self.write(args, offer, {"reuse": existing[0]["key_id"]})["error"])
        hidden = existing[1]["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))
        retry = self.send(self.mcp, "record_coordination", request_id=rid, **args)
        later = json.loads(retry["result"])["key_offer"]
        self.assertEqual(offer["offer_id"], later["offer_id"])
        self.assertNotIn(hidden, retry["result"])
        self.assertIn(later["offer_id"], [r[0] for r in self.sql(
            "SELECT key_offer_ref FROM canonical.release WHERE release_id = %s",
            (self.envelope(retry)["release_record_ref"],))])


class DecisionIntegrity(CoordinationCase):
    def decision(self, basis=(), **changes):
        return {"status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
                "authority_basis_ref": new_id(), "purpose": "schedule the change",
                "effective_interval": ["2025-01-01T00:00:00Z", None], "basis_records": list(basis), **changes}

    def record_decision(self, decision, conn=None):
        args, offer = self.offer(conn, kind="decision", decision=decision)
        return self.write(args, offer, {"new": {"label": args["key"], "language": "en"}}, conn)

    def test_X19_DEC0_records_only_exact_readable_basis_and_allowed_statuses(self):
        hidden = self.direct("hidden basis")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))
        read = self.direct("visible basis")
        logical = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (read,))[0][0]
        for decision, code, reason in (
            (self.decision([hidden]), "basis_invalid", "absent_or_unreadable"),
            (self.decision([new_id()]), "basis_invalid", "absent_or_unreadable"),
            (self.decision([logical]), "basis_invalid", "not_exact_revision"),
            (self.decision(decision_kind="finalization"), "decision_kind_unsupported", None),
            (self.decision(decision_kind="override"), "decision_kind_unsupported", None),
            (self.decision(decision_kind="resolution"), "decision_kind_unsupported", None),
            (self.decision(status="validated"), "validated_not_accepted", None),
            (self.decision(status="recorded", decision_kind="external"), "decision_kind_unsupported", None),
        ):
            env = self.record_decision(decision)
            self.assertEqual(env["error"], {"error": code, **({"reason": reason} if reason else {})})
            self.assertIsNone(env["result"])

    def test_DEC0_prohibited_requests_commit_no_coordination_row(self):
        self.expand(revision=self.direct("memory view for admission fixture"))
        before = self.sql("SELECT count(*) FROM canonical.coordination")
        for fields in ({"decision_kind": "finalization"}, {"decision_kind": "override"},
                       {"decision_kind": "resolution"}, {"status": "validated"},
                       {"status": "recorded", "decision_kind": "external"}):
            with self.subTest(fields=fields):
                self.record_decision(self.decision(**fields))
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination"), before)

    def test_DEC1_command_line_and_session_exposure_reported_outcome(self):
        conn = self.connection("cli")
        for ref in (None, new_id()):
            result = self.record_decision(self.decision(status="recorded", exposure_ref=ref), conn)
            self.assertEqual(result["error"], {"error": "exposure_required"})
        source = self.direct("a real view for recorded-decision exposure")
        self.expand(revision=source)
        direct_view = self.send(conn, "get_overview")
        good = self.envelope(direct_view)["release_record_ref"]
        original, = self.sql("SELECT commit_position FROM canonical.release WHERE release_id = %s", (good,))[0]
        self.sql("UPDATE canonical.release SET commit_position = %s WHERE release_id = %s", (10**12, good))
        try:
            result = self.record_decision(self.decision(status="recorded", exposure_ref=good), conn)
            self.assertEqual(result["error"], {"error": "exposure_required"})
        finally:
            self.sql("UPDATE canonical.release SET commit_position = %s WHERE release_id = %s", (original, good))
        original_snapshot = reads.read_snapshot

        def non_utc(conninfo):
            snapshot = original_snapshot(conninfo)
            snapshot.execute("SET LOCAL TIME ZONE 'America/Chicago'")
            return snapshot

        for end in (conn, self.mcp):
            result = self.record_decision(self.decision(status="recorded", exposure_ref=good), end)
            self.assertIsNone(result["error"])
            rev = result["result"]["revision_id"]
            with mock.patch.object(reads, "read_snapshot", side_effect=non_utc):
                out = self.send(self.mcp, "expand", revision=rev)
            self.assertIsNone(self.envelope(out)["error"])
            d = json.loads(out["result"])["lines"][0]["decision"]
            self.assertEqual(d["status"], "recorded")
            self.assertEqual(d["labels"], ["evidential routes: none recorded in Slice 1"])
            self.assertEqual(d["effective_interval"], ["2025-01-01T00:00:00+00:00", None])
            clause = "effective [2025-01-01T00:00:00+00:00, open)"
            self.assertIn(clause, d["display"])
            self.assertIn(clause, out["content"])
            self.assertNotIn("in force", d["display"])
            if end == self.mcp:
                exposure, edge = self.sql(
                    "SELECT c.exposure_ref, a.parent_ref FROM canonical.coordination c"
                    " JOIN canonical.ancestry_edge a ON a.child_revision = c.revision_id"
                    " WHERE c.revision_id = %s", (rev,))[0]
                self.assertEqual(exposure, edge)
                self.assertTrue(exposure.startswith("releases:"))
        reported = self.record_decision(self.decision(), conn)["result"]["revision_id"]
        self.assertEqual(self.line(reported)["decision"]["status"], "reported")
        # W-26: no surface that D1 §11 keeps out hides in a decision under a new name (F-SW26-02).
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (reported,))
        history = self.send(self.mcp, "get_history", logical_id=logical, detail="full")
        inspected, = [r["decision"] for r in json.loads(history["result"])["revisions"] if r["revision_id"] == reported]
        for shown in (self.line(reported)["decision"], inspected):
            self.assertEqual(set(shown), {"status", "kind", "decider", "authority_basis_ref", "effective_interval", "labels",
                                          "purpose", "display"})

    def test_DEC1_interpretation_and_later_withdrawal_labels(self):
        event = self.direct("source of an interpretation")
        rendering = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=event, of_span=0,
                              declarations=NONE, edits=[{"insert_at": 0, "text": "I infer ", "link_ref": event,
                                                         "basis": "authored inference"}])
        ref = self.envelope(rendering)["result"]["revision_id"]
        err = self.record_decision(self.decision([ref], status="recorded"))["error"]
        self.assertEqual(err, {"error": "basis_invalid", "reason": "interpretation"})
        rev = self.record_decision(self.decision([ref]))["result"]["revision_id"]
        self.assertIn("cites an interpretation", self.line(rev)["decision"]["labels"])
        basis = self.create()["revision_id"]
        dec = self.record_decision(self.decision([basis]))["result"]["revision_id"]
        self.assertNotIn("cites a withdrawn record", self.line(dec)["decision"]["labels"])
        self.assertIsNone(self.close_record(basis, "withdrawn")["error"])
        self.assertIn("cites a withdrawn record", self.line(dec)["decision"]["labels"])
        later = self.record_decision(self.decision([basis]))
        self.assertIsNone(later["error"])
        self.assertIn("cites a withdrawn record", self.line(later["result"]["revision_id"])["decision"]["labels"])

    def test_R3_interpretation_label_survives_a_retired_unit_key(self):
        event = self.direct("source of an interpretation")
        rendered = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=event, of_span=0,
                             declarations=NONE, edits=[{"insert_at": 0, "text": "I infer ", "link_ref": event,
                                                        "basis": "authored inference"}])
        basis = self.envelope(rendered)["result"]["revision_id"]
        revision = self.record_decision(self.decision([basis]))["result"]["revision_id"]
        self.sql("UPDATE canonical.key_inventory SET state = 'retired'"
                 " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,))
        out = self.send(self.mcp, "expand", revision=revision, detail="full")
        line = json.loads(out["result"])["lines"][0]
        self.assertEqual(line["availability"], "payload_unavailable")
        self.assertIn("cites an interpretation", line["decision"]["labels"])
        self.assertNotIn("cites a withdrawn record", line["decision"]["labels"])
        self.assertIn(basis, self.release_row(self.envelope(out)["release_record_ref"])[5])


class ExposureViews(CoordinationCase):
    def test_DEC1_empty_key_offer_does_not_count_as_a_view(self):
        # Fresh fixture. Session registration and the offers are its only prior releases.
        for conn in (self.connection("cli"), self.mcp):
            decision = {"status": "recorded", "decision_kind": "inquiry", "decider": self.ids["owner"],
                        "authority_basis_ref": new_id(), "purpose": "review the proposal",
                        "effective_interval": [None, None], "basis_records": []}
            args, offer = self.offer(conn, kind="decision", key=new_id(), decision=decision)
            self.assertEqual(offer["similar_open_records"], [])
            if conn is not self.mcp:
                release_id, = self.sql("SELECT release_id FROM canonical.release WHERE key_offer_ref = %s",
                                       (offer["offer_id"],))[0]
                decision["exposure_ref"] = release_id
            env = self.write(args, offer, {"new": {"label": args["key"], "language": "en"}}, conn)
            self.assertEqual(env["error"], {"error": "exposure_required"})


class AgentWrites(CoordinationCase):
    def test_T150_committing_record_coordination_requires_declarations(self):
        args, offer = self.offer()
        del args["declarations"]
        env = self.write(args, offer, {"new": {"label": args["key"], "language": "en"}})
        self.assertEqual(env["error"], {"error": "declarations_required"})

    def test_X1_DECL_M_both_coordination_writes_and_equal_refusals(self):
        ref = self.direct("tagged reference")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (ref,))
        target = self.create()["revision_id"]
        core = {"kind": "blocker", "key": new_id(), "value": "blocked"}
        for op, fields in (("record_coordination", core),
                           ("close_coordination", {"revision": target, "to_status": "released"})):
            env = self.envelope(self.send(self.mcp, op, request_id=new_id(), **fields))
            self.assertEqual(env["error"], {"error": "declarations_required"})
            for revision in (ref, new_id()):
                env = self.envelope(self.send(self.mcp, op, request_id=new_id(), **fields,
                                              declarations=[{"kind": "referent", "referent_ref": revision}]))
                self.assertEqual(env["error"], {"error": "declaration_referent_unreadable"})
            ok = self.send(self.mcp, op, request_id=new_id(), **fields, declarations=NONE)
            self.assertIsNone(self.envelope(ok)["error"])

    def test_T64_sum_X26_T63_provenance_and_accounted_acknowledgements(self):
        direct = self.direct("relayed exposure")
        external = self.note(text="external exposure", marks=[[0, 17, "X"]])["result"]["revision_id"]
        self.expand(revision=direct)
        self.expand(revision=external)
        writer = self.session()
        args, offer = self.offer(writer)
        rid = new_id()
        wire = {**args, "request_id": rid, "key_offer_ref": offer["offer_id"],
                "key_choice": {"new": {"label": args["key"], "language": "en"}}}
        one = self.send(writer, "record_coordination", **wire)
        env = self.envelope(one)
        result = env["result"]
        self.assertEqual(result["source_classes"], ["M", "R", "X"])
        self.assertNotIn(args["value"], one["envelope"])
        self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))
        self.assertEqual(env["sizes"]["content_ref"], 0)
        again = self.write(args, offer, wire["key_choice"], writer, request_id=rid, task_ref="another budget")
        self.assertEqual(again["result"]["revision_id"], result["revision_id"])
        self.assertTrue(again["result"]["replayed"])
        self.assertEqual(self.write({**args, "value": "changed"}, offer, wire["key_choice"], writer,
                                    request_id=rid)["error"], {"error": "idempotency_conflict"})
        closed = self.close_record(result["revision_id"], conn=writer)
        self.assertEqual(closed["result"]["source_classes"], ["M", "R", "X"])
        for rev in (result["revision_id"], closed["result"]["revision_id"]):
            self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s",
                                      (rev,)), [("exposed_to_session_releases",)])
        row = self.sql("SELECT c.transmitter_identity, c.session_id, c.sealed FROM canonical.coordination c"
                       " WHERE c.revision_id = %s", (result["revision_id"],))[0]
        self.assertEqual(row[:2], (writer.transmitter, writer.session_id))
        self.assertNotIn(args["value"].encode(), bytes(row[2]))

    def test_COORD1_fulfillment_with_and_without_receipt(self):
        receipt = self.direct("receipt for completion")
        for evidence in (None, receipt):
            revision = self.create()["revision_id"]
            self.assertIsNone(self.close_record(revision, receipt_ref=evidence)["error"])
            line = self.line(revision)
            expected = "fulfilled" if evidence else "claimed fulfilled by session:" + self.mcp.session_id
            self.assertEqual(line["completion"], expected)
            self.assertEqual(line.get("receipt_ref"), evidence)

    def test_T63_offer_release_failure_records_no_proof(self):
        fail = delivery.Failpoints({"release.before_commit": "fail"})
        self.inst.delivery.failpoints = fail
        rid = new_id()
        args = {"kind": "blocker", "key": new_id(), "value": "hold eligibility", "declarations": NONE}
        count = self.sql("SELECT count(*) FROM canonical.release WHERE key_offer_ref IS NOT NULL")[0][0]
        self.assertEqual(self.call(self.mcp, "record_coordination", request_id=rid, **args)["error"],
                         "release_unavailable")
        self.assertEqual(fail.fired, ["release.before_commit"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE key_offer_ref IS NOT NULL"), [(count,)])
        self.inst.delivery.failpoints = delivery.Failpoints()
        recovered = self.send(self.mcp, "record_coordination", request_id=rid, **args)
        self.assertIn("offer_id", recovered["result"])


class LexicalAndTransport(unittest.TestCase):
    def test_V23_three_lexical_criteria_and_distance_three_near_miss(self):
        self.assertEqual(coordination.similarity_criterion(" ＡＰＩ　Choice ", "api choice"), "normalized_equality")
        self.assertEqual(coordination.similarity_criterion("abcde", "abxdey"), "edit_distance")
        self.assertEqual(coordination.similarity_criterion("index handoff", "rebuild index"), "shared_tokens")
        self.assertIsNone(coordination.similarity_criterion("abcde", "abxyez"))
        self.assertEqual(coordination.edit_distance("abcde", "abxyez"), 3)
        self.assertFalse(coordination.similar("database", "接口"))

    def test_MCP_lists_all_13a_routes_within_stand_in_budget(self):
        sizes = refsize.StandInTokens()
        # The binding 2,000-token bound is the pinned tokenizer's (test_skeleton.Tokenizer, 11a SRCH-1);
        # the stand-in overcounts this text by about a fifth, so its proxy bound is 2,400 (as in 11a).
        self.assertLessEqual(sizes.count(json.dumps(mcp.TOOLS, separators=(",", ":"))), 2400)
        for key in ("record_coordination", "close_coordination", "get_context", "get_overview"):
            self.assertEqual(mcp.TOOL_OPERATIONS["upms_" + key], key)
        self.assertIn("request_id", mcp.tool_args("upms_record_coordination", {}))
        schemas = {item["name"]: item["inputSchema"] for item in mcp.TOOLS}
        schema = schemas["upms_record_coordination"]
        self.assertEqual(schema["properties"]["declarations"].get("minItems"), 1)
        self.assertEqual(schema["properties"]["declarations"]["items"]["required"], ["kind"])
        self.assertFalse({"anyOf", "oneOf", "allOf"} & schema.keys())
        self.assertIn("Writes require declarations", next(
            item["description"] for item in mcp.TOOLS if item["name"] == "upms_record_coordination"))

    def test_CLI_releases_overview_before_printing_and_finishes_send(self):
        client = mock.MagicMock()
        client.__enter__.return_value = client
        out = {"envelope": '{"error":null}', "result": '{"lines":[]}', "content": "overview lines",
               "right_id": "right"}
        client.call.side_effect = [out, {}, {}]
        stdout = io.StringIO()
        with mock.patch.object(cli, "_client", return_value=client), mock.patch.object(cli.config, "load"), \
                mock.patch.object(cli, "disable_dumps"), mock.patch("sys.stdout", stdout):
            self.assertEqual(cli.main(["overview", "--level", "L1"]), 0)
        self.assertEqual(client.call.call_args_list, [
            mock.call("get_overview", level="L1"), mock.call("begin_send", right_id="right"),
            mock.call("end_send", right_id="right")])
        self.assertIn("overview lines", stdout.getvalue())
