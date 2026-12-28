"""Increment 8b, the walking skeleton's session path (D4 0.51 §8.1, §8.4, §10.5, §10.8, §10.9, §10.10,
§13.1 to §13.3, §19; readings I-74 to I-81). It realizes branches of T64, T64-sum (the note), FRAME-1,
T63, CM-1, CM-2 (`expand`), CM-3 (`upms_save_note`), CM-5, CM-6 (`expand`), CM-7, CM-8, TOKEN-1,
RETRY-1 (e), S-4 and I-2 (a) in process; none closes here (workplan candidate 4 §4.1).

Sizes are counted with ``refsize.StandInTokens``: the pinned ``o200k_base`` file is not on this
machine (reading I-74), so ``Tokenizer`` runs only where it is. Every release record names the
unit it was sized in."""
from __future__ import annotations

import io
import json
import os
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

from upms import authz, capture, crypto, daemon, delivery, mcp, refsize, release, tokens
from upms.errors import UpmsError
from upms.ids import new_id

from .test_daemon import UNIX, DaemonCase

SIZER = refsize.StandInTokens()


class SessionCase(DaemonCase):
    """A provisioned tenant, an ``mcp`` connection with its session, and the stand-in sizer."""

    sizer = SIZER

    def setUp(self) -> None:
        self.inst.delivery.failpoints = delivery.Failpoints()
        self.inst.delivery.initial_allowance = delivery.TASK_CONTENT_ALLOWANCE
        self.mcp = self.session()

    def session(self) -> daemon.Connection:
        c = self.connection("mcp")
        r = self.call(c, "session_open", request_id=new_id(), integration={"name": "codex", "build": "t"})
        self.assertEqual(r["result"]["outcome"], "committed")
        return c

    def ok(self, conn: daemon.Connection, op: str, **args) -> dict:
        r = self.call(conn, op, **args)
        self.assertIn("result", r, r)
        return r["result"]

    def envelope(self, out: dict) -> dict:
        return json.loads(out["envelope"])

    def note(self, conn=None, **args) -> dict:
        args.setdefault("request_id", new_id())
        args.setdefault("declarations", [{"kind": "none"}])
        args.setdefault("marks", [])
        return self.envelope(self.ok(conn or self.mcp, "save_note", **args))

    def direct(self, text: str) -> str:
        r = self.call(self.connection("cli"), "capture_direct", request_id=new_id(), text=text)["result"]
        return r["result"]["revision_id"]

    def expand(self, conn=None, **args) -> dict:
        out = self.ok(conn or self.mcp, "expand", **args)
        conn = conn or self.mcp
        if out.get("right_id"):
            self.ok(conn, "begin_send", right_id=out["right_id"])
            self.ok(conn, "end_send", right_id=out["right_id"])
        return out

    @staticmethod
    def c_ref(out: dict) -> int:
        """A content-bearing result's size: its JSON and its rendering (§10.10; reading I-82)."""
        return SIZER.count(out["result"]) + SIZER.count(out["content"])

    def release_row(self, release_id: str):
        return self.sql("SELECT entry_kind, c_ref, e_ref, size_unit, task_key, released_revisions, session_id"
                        " FROM canonical.release WHERE release_id = %s", (release_id,))[0]


class Notes(SessionCase):
    """§8.1, §8.4, §13.3: an agent session's note."""

    def test_marks_give_r_and_x_and_the_rest_is_m(self):
        """T64: own words M, relayed R, external X; no mark yields A or C."""
        text = "I think so. The user said: ship it. The page says: v2."
        a, b = text.index("ship it"), text.index("v2")
        env = self.note(text=text, marks=[[a, a + 7, "R"], [b, b + 2, "X"]])
        self.assertEqual(env["status"], "complete")
        rev = env["result"]["revision_id"]
        spans = self.sql("SELECT byte_start, byte_end, source_class FROM canonical.span WHERE revision_id = %s"
                         " ORDER BY span_no", (rev,))
        classes = {(text.encode()[s:e].decode(), c) for s, e, c in spans}
        self.assertIn(("ship it", "R"), classes)
        self.assertIn(("v2", "X"), classes)
        self.assertEqual({c for _, _, c in spans}, {"M", "R", "X"})
        row = self.sql("SELECT e.channel, e.transmitter_identity, e.session_id, e.declarations_state,"
                       " r.source_classes FROM canonical.event e JOIN canonical.record r USING (revision_id)"
                       " WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(row, ("agent_note", "mcp", self.mcp.session_id, "present", ["M", "R", "X"]))
        for cls in ("A", "C", "M"):
            with self.subTest(mark=cls):
                env = self.note(text="abc", marks=[[0, 3, cls]])
                self.assertEqual(env["error"], {"error": "capture_rejected", "reason": "input_mode_marks"})

    def test_the_frame_holds_only_authenticated_metadata(self):
        """FRAME-1: the session, the time and the scope; nothing inferred from content."""
        rev = self.note(text="Speaker: Alice. Timezone: UTC+8. Task: T-7.")["result"]["revision_id"]
        frame = self.sql("SELECT session_id, session_unknown, time_zone, preceding_turn_refs, frame_scope IS NOT NULL"
                         " FROM canonical.context_frame WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(frame, (self.mcp.session_id, False, None, "unknown", True))

    def test_declarations_are_required_and_referents_must_be_readable(self):
        """§8.4: declarations_required; exactly one none; an unreadable referent is refused."""
        for decl, code in ((None, "declarations_required"), ([], "declarations_required"),
                           ([{"kind": "none"}, {"kind": "index_term", "term": "x"}], "capture_rejected"),
                           ([{"kind": "referent", "referent_ref": new_id(), "mention": "it"}],
                            "declaration_referent_unreadable")):
            with self.subTest(decl=decl):
                args = {"request_id": new_id(), "text": "a note", "marks": []}
                if decl is not None:
                    args["declarations"] = decl
                env = self.envelope(self.ok(self.mcp, "save_note", **args))
                self.assertEqual(env["error"]["error"], code)
        ref = self.direct("a record to refer to")
        env = self.note(text="refers", declarations=[{"kind": "referent", "referent_ref": ref, "mention": "it"}])
        self.assertEqual(env["result"]["declarations"], 1)

    def test_a_note_carries_the_classes_released_to_its_group(self):
        """§8.1 (T64-sum, the note): M plus the union of everything released to the group so far."""
        before = self.note(text="before any release")["result"]
        r = self.direct("pasted by the owner")                 # direct entry with unknown mode: R
        self.expand(revision=r)
        other = self.session()                                 # conservative: one group (D-177)
        after = self.note(other, text="in my own words")["result"]
        self.assertEqual(before["source_classes"], ["M"])
        self.assertEqual(after["source_classes"], ["M", "R"])

    def test_the_exposure_edge_covers_exactly_the_releases_before_the_write(self):
        """§13.3, T63: the edge names the group and the write's position."""
        r = self.direct("released before")
        first = self.expand(revision=r)
        rev = self.note(text="after the release")["result"]["revision_id"]
        later = self.expand(revision=r)
        edge = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
                        " AND edge_kind = 'exposed_to_session_releases'", (rev,))
        self.assertEqual(len(edge), 1)
        group, pos = edge[0][0][len("releases:"):].rsplit("@", 1)
        import psycopg
        with psycopg.connect(self.core_dsn) as c:
            covered = release.releases_covered(c, group, int(pos), self.tenant)
        rid = lambda out: self.envelope(out)["release_record_ref"]
        self.assertIn(rid(first), covered)
        self.assertNotIn(rid(later), covered)

    def test_the_acknowledgement_echoes_nothing_and_is_accounted(self):
        """CM-3: identities, status and counts; C_ref 0; a size-only entry with its E_ref."""
        text = "the secret plan is to refactor the parser"
        out = self.ok(self.mcp, "save_note", request_id=new_id(), text=text, marks=[],
                      declarations=[{"kind": "none"}], task_ref="t1")
        self.assertIsNone(out["content"])
        self.assertIsNone(out["right_id"])
        self.assertNotIn("parser", out["envelope"])
        env = self.envelope(out)
        self.assertEqual(set(env["result"]), {"revision_id", "spans", "source_classes", "declarations", "replayed"})
        row = self.release_row(env["release_record_ref"])
        key = self.inst.delivery.allowance(authz.Caller(self.ids["owner"], self.mcp.session_id), "t1").task_key
        self.assertNotEqual(key, "task:t1")
        self.assertEqual(row[:5], ("size_only", 0, SIZER.count(out["envelope"]), SIZER.identity, key))
        self.assertEqual(env["sizes"], {"content_ref": 0, "envelope_ref": row[2]})

    def test_a_retry_returns_the_same_note_with_a_new_entry(self):
        rid = new_id()
        a = self.note(request_id=rid, text="once")
        b = self.note(request_id=rid, text="once")
        self.assertEqual(a["result"]["revision_id"], b["result"]["revision_id"])
        self.assertEqual((a["result"]["replayed"], b["result"]["replayed"]), (False, True))
        self.assertNotEqual(a["release_record_ref"], b["release_record_ref"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE session_id = %s AND channel ="
                                  " 'agent_note' AND revision_id = %s", (self.mcp.session_id,
                                                                         a["result"]["revision_id"])), [(1,)])

    def test_only_an_mcp_session_writes_notes(self):
        self.assertEqual(self.call(self.connection("cli"), "save_note", request_id=new_id(), text="x")["error"],
                         "forbidden")
        r = self.call(self.connection("mcp"), "save_note", request_id=new_id(), text="x")
        self.assertEqual((r["error"], r.get("reason")), ("forbidden", "session_required"))


class Expand(SessionCase):
    """§10.8 to §10.10, §13.1: ``expand`` and its accounting."""

    TEXT = "Decision: we keep PostgreSQL 16. " * 3

    def test_layers_and_the_record_of_what_was_released(self):
        """CM-6 (expand): excerpt by default, index answered at excerpt, full; CM-5's sizes."""
        rev = self.direct(self.TEXT)
        for detail, served in ((None, "excerpt"), ("index", "excerpt"), ("excerpt", "excerpt"), ("full", "full")):
            with self.subTest(detail=detail):
                out = self.expand(**({"revision": rev} | ({"detail": detail} if detail else {})))
                env = self.envelope(out)
                self.assertEqual((env["detail"], env["status"]), (served, "complete"))
                self.assertTrue(out["content"].startswith(delivery.DATA_NOTICE))
                self.assertIn(self.TEXT, out["content"])
                self.assertNotIn("PostgreSQL", out["envelope"])     # the envelope holds no memory text
                self.assertNotIn("PostgreSQL", out["result"])       # nor does the operation's JSON
                self.assertEqual(json.loads(out["result"])["detail"], served)
                row = self.release_row(env["release_record_ref"])
                self.assertEqual(row[0:4], ("content", self.c_ref(out), SIZER.count(out["envelope"]),
                                            SIZER.identity))
                self.assertEqual(row[5], [rev])
                self.assertEqual(env["sizes"], {"content_ref": row[1], "envelope_ref": row[2]})
                self.assertLessEqual(row[2], delivery.ENVELOPE_LIMIT)
                self.assertEqual(env["bounds"]["class_limit"], delivery.CLASS_LIMITS["recall"])

    def test_the_operation_json_is_a_memory_result_with_every_field(self):
        """F-I8B-03, D4 §10.5, reading I-82: every field of core §10.3 and of R4, written out here
        from those texts rather than from the serializer; counts name unit and status; no memory text."""
        rev = self.direct(self.TEXT)
        out = self.expand(revision=rev, max_content=20000)
        env, result = self.envelope(out), json.loads(out["result"])
        missing = [k for k in MEMORY_RESULT_TOP if k not in result]
        self.assertEqual(missing, [])
        self.assertEqual(sorted(result["groups"]), ["exact", "similarity_only"])
        self.assertEqual(sorted(k for k in BUDGET_FIELDS if k not in result["budget"]), [])
        item = result["items"][0]
        self.assertEqual([k for k in ITEM_FIELDS if k not in item], [])
        self.assertEqual([k for k in EXACT_FACTS if k not in item["exact_facts"]], [])
        cov = result["coverage"]
        for dim, members in COVERAGE_R4.items():
            with self.subTest(dimension=dim):
                self.assertIn(dim, cov)
                self.assertEqual([m for m in members if m not in cov[dim]], [])
        for dim in ("execution", "availability", "interpretation"):
            for k, v in cov[dim].items():
                if isinstance(v, dict) and "value" in v:
                    self.assertEqual(set(v), {"value", "unit", "status"}, (dim, k))
        self.assertEqual(result["consequence_class"], "recall")
        self.assertEqual(result["release_record_ref"], env["release_record_ref"])
        self.assertEqual(env["content_parts"], ["memory_result", "rendering"])
        self.assertEqual(item["revision_ref"], rev)
        self.assertEqual((item["assessments"], item["via"], item["modality"]), ([], "original", None))
        self.assertEqual(item["exact_facts"]["source_integrity"], "verified")
        self.assertEqual(cov["answer_support"], {"assessed": 0, "unassessed": 1})
        self.assertEqual(cov["execution"]["total"]["status"], "exact")
        self.assertEqual(cov["scope_note"], "results cover only records you may read")
        self.assertIsNone(cov["objection_coverage"])
        self.assertEqual(cov["impact_pending"], {"status": "not_evaluated"})
        self.assertEqual(result["budget"]["requested_tokens"]["value"], 20000)
        self.assertEqual(result["budget"]["selected_tokens"]["value"], SIZER.count(out["content"]))
        self.assertEqual(result["budget"]["tokenizer"], SIZER.identity)
        for count in ("requested_tokens", "selected_tokens"):
            self.assertEqual(result["budget"][count]["unit"], SIZER.identity)
        self.assertEqual(result["budget"]["omissions"], [])
        for p in cov["processing"]["by_version"]:
            self.assertEqual(set(p), {"kind", "version", "outcome"})
        snap = tokens.verify(self.inst.server_key, result["snapshot_position"], kind="snapshot",
                             tenant=self.tenant, principal=self.ids["owner"])
        self.assertEqual(list(snap.scopes), result["effective_scope"])
        self.assertNotIn("PostgreSQL", out["result"])

    def test_absent_and_unreadable_targets_are_refused_alike(self):
        """S-4: equal apart from the response's identity (its release record) and size."""
        other_tenant_style = new_id()
        a = self.envelope(self.ok(self.mcp, "expand", revision=other_tenant_style))
        unreadable = self.direct("Private text.")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (unreadable,))
        b = self.envelope(self.ok(self.mcp, "expand", revision=unreadable))
        for e in (a, b):
            e.pop("release_record_ref")         # the response's identity, and its size with it
            e.pop("sizes")
        self.assertEqual(a, b)
        self.assertEqual(a["error"], {"error": "not_found_or_unauthorized"})

    def test_a_cut_result_continues_to_the_end(self):
        """§10.10: cut with a continuation, never silent truncation; CM-2: sent each time."""
        text = " ".join(f"word{i}" for i in range(1500))
        rev = self.direct(text)
        got, args, rounds = [], {"revision": rev, "detail": "full", "max_content": 2000}, 0
        while True:
            out = self.expand(**args)
            env = self.envelope(out)
            got.append(json.loads(out["content"].split("\n")[2]))
            self.assertLessEqual(self.c_ref(out), 2000)
            result = json.loads(out["result"])
            if env["status"] == "complete":
                self.assertIsNone(result["continuation_token"])
                break
            self.assertEqual(env["status"], "cut")
            cont = result["continuation_token"]          # also in next_calls, unless the envelope dropped it
            self.assertTrue(cont)
            if env["next_calls"]:
                self.assertEqual(env["next_calls"][0]["args"]["continuation"], cont)
            else:
                self.assertEqual(env["next_calls_omitted"], 1)
            args = {"continuation": cont, "max_content": 2000}
            rounds += 1
            self.assertLess(rounds, 50)
        self.assertGreater(rounds, 1)
        self.assertEqual("".join(got), text)

    def test_a_continuation_is_bound_to_its_session_and_expires(self):
        """TOKEN-1's continuation branches."""
        rev = self.direct(" ".join(f"w{i}" for i in range(1500)))
        first = self.expand(revision=rev, detail="full", max_content=2000)
        self.assertEqual(self.envelope(first)["status"], "cut")
        cont = json.loads(first["result"])["continuation_token"]
        other = self.session()
        refused = self.envelope(self.ok(other, "expand", continuation=cont))
        self.assertEqual(refused["error"], {"error": "position_unsatisfied", "reason": "token"})
        t = tokens.verify(self.inst.server_key, cont, kind="continuation", tenant=self.tenant,
                          principal=self.ids["owner"], bind=self.mcp.session_id)
        self.assertEqual(t.extra["r"], rev)
        for kw in ({"now": t.issued_at + 3601}, {"bind": other.session_id}, {"bind": None}):
            with self.subTest(**{k: str(v) for k, v in kw.items()}), self.assertRaises(UpmsError):
                tokens.verify(self.inst.server_key, cont, kind="continuation", tenant=self.tenant,
                              principal=self.ids["owner"], **{"bind": self.mcp.session_id, **kw})
        ok = self.envelope(self.ok(self.mcp, "expand", continuation=cont, max_content=2000))
        self.assertIn(ok["status"], ("cut", "complete"))
        self.assertNotIn(rev, cont)

    def test_a_bound_smaller_than_any_item_is_the_envelope_alone(self):
        """CM-1: budget_limited, counts and next_calls, with a size-only entry."""
        rev = self.direct(self.TEXT)
        out = self.ok(self.mcp, "expand", revision=rev, max_content=5)
        env = self.envelope(out)
        self.assertIsNone(out["content"])
        self.assertEqual(env["status"], "budget_limited")
        self.assertEqual(env["next_calls"][0]["tool"], "upms_expand")
        self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))
        self.assertEqual(env["bounds"]["requested_limit"], 5)

    def test_the_task_allowance_bounds_what_one_task_releases(self):
        """CM-1: never more than the allowance, concurrent calls included; other tasks apart."""
        self.inst.delivery.initial_allowance = 3000            # room for three of these results
        rev = self.direct(self.TEXT)
        outs, lock = [], threading.Lock()

        def one():
            c = self.session_conn
            r = self.call(c, "expand", revision=rev, task_ref="t-a")
            with lock:
                outs.append(r)
        self.session_conn = self.mcp
        threads = [threading.Thread(target=one) for _ in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(60)
        spent = self.sql("SELECT coalesce(sum(c_ref), 0) FROM canonical.release WHERE session_id = %s"
                         " AND task_key = %s", (self.mcp.session_id, self.inst.delivery.allowance(
                             authz.Caller(self.ids["owner"], self.mcp.session_id), "t-a").task_key))[0][0]
        self.assertLessEqual(spent, 3000)
        limited = [json.loads(o["result"]["envelope"]) for o in outs if "result" in o]
        self.assertTrue(any(e["status"] == "budget_limited" for e in limited))
        zero = [e for e in limited if e["status"] == "budget_limited"]
        self.assertTrue(all(e["bounds"]["task_remaining"] is not None for e in zero))
        fresh = self.envelope(self.expand(revision=rev, task_ref="t-b"))
        self.assertEqual(fresh["status"], "complete")

    def test_a_failed_release_record_sends_nothing(self):
        """§13.1, T63, I-2 (a) in process: release_unavailable and nothing else; no record."""
        rev = self.direct(self.TEXT)
        before = self.sql("SELECT count(*) FROM canonical.release")[0][0]
        self.inst.delivery.failpoints = delivery.Failpoints({"release.before_commit": "fail"})
        r = self.call(self.mcp, "expand", revision=rev)
        self.assertEqual(r, {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release")[0][0], before)
        self.assertEqual(self.inst.delivery.failpoints.fired, ["release.before_commit"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release_right WHERE state IN ('held','committed')"
                                  " AND send_owner_connection = %s", (self.mcp.connection_id,)), [(0,)])

    def test_p55c_U7_U8_an_answer_that_is_built_late_is_refused_and_names_the_time(self):
        """D4 §15 (Amendment 15). A read then sends nothing and leaves no right. A saved note stands: its repeat returns
        it, and the late reply names the request and its outcome (§14.2). A stored refusal is an answer too, and it stays
        the same one. "Disclose an `outcome` only if … currently authorized": without a right in the scope the late reply
        is what it is for every request there."""
        unit, late = self.note(text="synthetic note")["result"]["revision_id"], {"error": "payload_unavailable",
                                                                                  "reason": "key_deadline"}
        rights = "SELECT count(*) FROM canonical.release_right WHERE state IN ('held', 'committed')"
        open_rights = self.sql(rights)
        clock, slow = self.late(release, "commit")
        with clock, slow:
            out = self.ok(self.mcp, "expand", revision=unit)
        self.assertEqual((self.envelope(out)["error"], out.get("result"), out.get("right_id")), (late, None, None))
        self.assertEqual(self.sql(rights), open_rights)
        gone = {"error": "not_found_or_unauthorized"}
        for args, error, outcome in (({"text": "another synthetic note"}, None, "committed"),
                                     ({"text": "key: AKIAABCDEFGHIJKLMNOP"}, True, "void"),
                                     ({"text": "another synthetic note", "scope": new_id()}, gone, None)):
            with self.subTest(outcome=outcome):
                args["request_id"] = new_id()
                notes = "SELECT count(*) FROM canonical.event"
                before = self.sql(notes)[0][0]
                clock, slow = self.late(self.inst.delivery, "acknowledge")
                with clock, slow:
                    out = self.note(**args)
                self.assertEqual((out["error"], out["result"]), (gone if outcome is None else {
                    **late, "result_available": False, "request_id": args["request_id"], "outcome": outcome}, None))
                again = self.note(**args)
                if error is True:
                    self.assertEqual(again["error"]["error"], "never_store_match")
                else:
                    self.assertEqual(again["error"], error)
                self.assertTrue(error or again["result"]["replayed"])
                self.assertEqual(self.sql(notes)[0][0] - before, int(error is None))

    def test_p55e_U8_a_late_reply_needs_the_right_of_its_moment(self):
        """D4 §14.2: the outcome is for one who is "currently authorized". Here the right ends after the commit."""
        authorize, acknowledge, request, gone = capture._authorize, self.inst.delivery.acknowledge, new_id(), []

        def ends(*args, **options):
            gone.append(True)
            return acknowledge(*args, **options)

        def current(*args):
            if gone:
                raise UpmsError("not_found_or_unauthorized")
            return authorize(*args)

        with mock.patch.object(self.inst.delivery, "acknowledge", ends), mock.patch.object(capture, "_authorize", current):
            clock, slow = self.late(self.inst.delivery, "acknowledge")
            with clock, slow:
                out = self.note(text="a synthetic note", request_id=request)
        self.assertEqual((out["error"], out["result"]), ({"error": "not_found_or_unauthorized"}, None))
        self.assertTrue(self.note(text="a synthetic note", request_id=request)["result"]["replayed"])

    def test_p55c_U7_a_finished_answer_goes_out_after_its_time(self):
        """D4 §13.2, §15: with the key store away and its time over, exactly the checked bytes leave, for the connection
        that has their right and for no other."""
        unit = self.note(text="synthetic note")["result"]["revision_id"]
        frames, frame = [], delivery.Outbound.frame
        with mock.patch.object(delivery.Outbound, "frame", autospec=True,
                               side_effect=lambda out: (frames.append(frame(out)), frames[-1])[1]):
            out = self.ok(self.mcp, "expand", revision=unit)
        self.assertIn("synthetic note", out["content"])
        self.assertEqual([json.dumps(checked) for checked in frames], [json.dumps(out)])
        other = self.session()
        clock, slow = self.late(release, "begin_send")
        with clock, slow, mock.patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
            self.assertEqual(self.call(other, "begin_send", right_id=out["right_id"])["error"], "not_found_or_unauthorized")
            for op in ("begin_send", "end_send"):
                self.ok(self.mcp, op, right_id=out["right_id"])
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (out["right_id"],)),
                         [("sent",)])

    def test_a_failed_accounting_entry_leaves_the_write_and_its_retry_returns_it(self):
        """CM-8 (b), RETRY-1 (e): the note commits; the caller gets release_unavailable only."""
        rid = new_id()
        self.inst.delivery.failpoints = delivery.Failpoints({"account.before_commit": "fail"})
        r = self.call(self.mcp, "save_note", request_id=rid, text="kept", marks=[], declarations=[{"kind": "none"}])
        self.assertEqual(r, {"id": 7, "error": "release_unavailable"})
        self.inst.delivery.failpoints = delivery.Failpoints()
        env = self.note(request_id=rid, text="kept")
        self.assertTrue(env["result"]["replayed"])
        self.assertEqual(self.release_row(env["release_record_ref"])[0], "size_only")

    def test_nothing_is_handed_over_until_the_entry_commits(self):
        """CM-8 (a): held before the size-only entry commits, the answer waits."""
        fp = delivery.Failpoints({"account.hold_commit": "hold"})
        self.inst.delivery.failpoints = fp
        answer = []
        t = threading.Thread(target=lambda: answer.append(self.call(
            self.mcp, "save_note", request_id=new_id(), text="held", marks=[], declarations=[{"kind": "none"}])))
        t.start()
        time.sleep(0.5)
        self.assertEqual(answer, [])
        fp.release("account.hold_commit")
        t.join(30)
        self.assertEqual(json.loads(answer[0]["result"]["envelope"])["status"], "complete")


class SendOwner(SessionCase):
    """§13.2: begin_send, end_send, fencing and the send owner's connection and process."""

    def content(self, conn=None) -> dict:
        rev = self.direct("for the send owner")
        return self.ok(conn or self.mcp, "expand", revision=rev)

    def state(self, right: str) -> str:
        return self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]

    def test_a_right_is_begun_and_ended_by_its_own_connection_only(self):
        out = self.content()
        other = self.session()
        self.assertEqual(self.call(other, "begin_send", right_id=out["right_id"])["error"],
                         "not_found_or_unauthorized")
        self.assertEqual(self.state(out["right_id"]), "committed")
        self.ok(self.mcp, "begin_send", right_id=out["right_id"])
        self.assertEqual(self.state(out["right_id"]), "sending")
        self.ok(self.mcp, "end_send", right_id=out["right_id"])
        self.assertEqual(self.state(out["right_id"]), "sent")

    def test_a_fenced_right_is_revoked_and_its_record_gets_a_control(self):
        out = self.content()
        scope = self.sql("SELECT release_scope_set ->> 0 FROM canonical.release_right WHERE right_id = %s",
                         (out["right_id"],))[0][0]
        self.inst.committer.internal(lambda txn: release.fence(txn, [scope], by=self.ids["owner"]))
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=out["right_id"])["error"], "release_revoked")
        rid = json.loads(out["envelope"])["release_record_ref"]
        rows = self.sql("SELECT c.control_kind, c.state, r.owner FROM canonical.control c JOIN canonical.record r"
                        " USING (revision_id) WHERE c.target_refs ? %s", (rid,))
        self.assertEqual(rows, [("release_revocation", "revoked", self.ids["owner"])])

    def test_a_closed_connection_leaves_sending_uncertain_until_the_process_exits(self):
        class Handle:
            bound = True                    # as SO_PEERPIDFD's

            def __init__(self):
                self.exited = threading.Event()

            def wait(self, timeout=None):
                return self.exited.wait(timeout)

            def close(self):
                pass
        conn = self.session()
        conn.process = Handle()
        sending, unsent = self.content(conn), self.content(conn)
        self.ok(conn, "begin_send", right_id=sending["right_id"])
        conn.closed()
        self.assertEqual(self.state(sending["right_id"]), "uncertain")
        self.assertEqual(self.state(unsent["right_id"]), "cancelled")
        conn.process.exited.set()
        for _ in range(100):
            if self.state(sending["right_id"]) == "aborted":
                break
            time.sleep(0.05)
        self.assertEqual(self.state(sending["right_id"]), "aborted")

    def test_an_exit_seen_through_an_unbound_handle_does_not_abort(self):
        """Reading I-81: a pidfd_open handle may name another process, so its exit settles nothing."""
        class Handle:
            bound = False

            def wait(self, timeout=None):
                return True                 # "exited" at once

            def close(self):
                pass
        conn = self.session()
        conn.process = Handle()
        sending = self.content(conn)
        self.ok(conn, "begin_send", right_id=sending["right_id"])
        conn.closed()
        time.sleep(0.5)
        self.assertEqual(self.state(sending["right_id"]), "uncertain")


class Containment(SessionCase):
    """F-I8B-01, §14.6: expand serves a contained scope to no session, and a session opened before
    the scope's review stays excluded after it. The containment is written directly: the restore
    that would set it is ``test_restore``'s."""

    def contain(self, scope: str) -> str:
        rid = new_id()
        self.sql("INSERT INTO canonical.restore_record (restore_id, tenant_id, commit_position, committed_at,"
                 " fault_class, log_position_applied, proof, unproven_interval, acknowledged_at)"
                 " VALUES (%s, %s, 0, now(), 'process_failure', 0, 'unproven_acknowledged',"
                 " tstzrange(now() - interval '1 hour', now()), now())", (rid, self.tenant))
        self.sql("UPDATE canonical.scope SET containment = %s WHERE scope_id = %s", (rid, scope))
        return rid

    def review(self, scope: str, rid: str) -> None:
        """The review's effect: containment cleared, a scope revision naming the restore."""
        self.sql("UPDATE canonical.scope SET containment = NULL WHERE scope_id = %s", (scope,))
        self.sql("WITH p AS (UPDATE upms_meta.tenant SET last_position = last_position + 1 WHERE tenant_id = %s"
                 " RETURNING last_position)"
                 " INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant,"
                 " restore_ref)"
                 " SELECT scope_id, revision_no + 1, tenant_id, (SELECT last_position FROM p), now(),"
                 " eligible_processors, narrative_language, quota_bytes, default_session_grant, %s"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                 (self.tenant, rid, scope))

    def refused(self, conn, rev) -> str:
        env = self.envelope(self.ok(conn, "expand", revision=rev))
        self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))
        return env["error"]["error"]

    def test_expand_is_refused_while_contained_and_to_sessions_opened_before_the_review(self):
        rev = self.direct("contained text")
        scope = self.sql("SELECT home_scope FROM canonical.record WHERE revision_id = %s", (rev,))[0][0]
        rid = self.contain(scope)
        self.assertEqual(self.refused(self.mcp, rev), "scope_contained")
        self.assertEqual(self.refused(self.session(), rev), "scope_contained")   # opened during it
        self.assertEqual(self.refused(self.mcp, new_id()), "not_found_or_unauthorized")
        self.review(scope, rid)
        self.assertEqual(self.refused(self.mcp, rev), "scope_contained")         # opened before the review
        after = self.session()
        out = self.expand(after, revision=rev)
        self.assertIn("contained text", out["content"])
        released = self.sql("SELECT count(*) FROM canonical.release WHERE entry_kind = 'content'"
                            " AND released_revisions @> jsonb_build_array(%s::text)", (rev,))[0][0]
        self.assertEqual(released, 1)                                            # only the later session's

    def test_containment_that_begins_after_the_check_is_caught_at_the_release_commit(self):
        """The release commit's final eligibility check is the complete one (§13.2)."""
        rev = self.direct("contained between check and commit")
        scope = self.sql("SELECT home_scope FROM canonical.record WHERE revision_id = %s", (rev,))[0][0]
        fp = delivery.Failpoints({"release.before_commit": "hold"})
        self.inst.delivery.failpoints = fp
        box = []
        t = threading.Thread(target=lambda: box.append(self.call(self.mcp, "expand", revision=rev)))
        t.start()
        for _ in range(200):
            if fp.fired:
                break
            time.sleep(0.02)
        self.assertEqual(fp.fired, ["release.before_commit"])
        self.contain(scope)
        fp.release("release.before_commit")
        t.join(30)
        env = json.loads(box[0]["result"]["envelope"])
        self.assertEqual(env["error"], {"error": "scope_contained", "restore_id": env["error"]["restore_id"]})
        self.assertIsNone(box[0]["result"]["content"])
        released = self.sql("SELECT count(*) FROM canonical.release WHERE entry_kind = 'content'"
                            " AND released_revisions @> jsonb_build_array(%s::text)", (rev,))[0][0]
        self.assertEqual(released, 0)


# The response contract as its texts state it, written out independently of reads.py:
# core 6.29 §10.3 (MemoryResult) and annex 6.28 R4 (MemoryResult +=, coverage :=).
MEMORY_RESULT_TOP = ["query_id", "intent", "effective_scope", "time_constraints", "snapshot_position",
                     "index_watermarks", "projection_versions", "barrier_epoch", "vocabulary_version",
                     "lineage_exclusions_applied", "release_record_ref", "items", "coverage",
                     "authorized_conflict_or_pending_correction_refs", "budget", "continuation_token",
                     "plan_ref", "consequence_class", "groups"]
BUDGET_FIELDS = ["requested_tokens", "selected_tokens", "tokenizer", "omissions"]
ITEM_FIELDS = ["revision_ref", "selected_span", "source_refs", "judgment_refs", "statement_refs", "flag_refs",
               "source_classes", "attribution", "modality", "act_state", "conditions", "synthesis",
               "standing_ref", "applicable_objection_refs", "review_obligation_refs", "freshness",
               "qualifications", "restriction_tags", "correction_or_deletion_status", "archive_state",
               "exact_facts", "via", "interpretation", "assessments"]
EXACT_FACTS = ["source_integrity", "eligible_at", "population_member", "route_matches"]
COVERAGE_R4 = {"capture": ["capture_extent", "known_gaps"],
               "execution": ["evaluated", "skipped", "reason", "total", "returned", "continuation"],
               "processing": ["by_version", "unprocessed"],
               "availability": ["unavailable_bytes", "deletion_markers", "private_source_endpoints"],
               "interpretation": ["interpretation_only_matches", "ambiguous_sources"],
               "answer_support": ["assessed", "unassessed"],
               "archive_included": [], "impact_pending": [], "objection_coverage": [], "scope_note": []}


class FakeClient:
    """``upms-mcp``'s client, calling a ``Connection`` in process."""

    def __init__(self, case: SessionCase, conn: daemon.Connection) -> None:
        self.case, self.conn, self.calls = case, conn, []

    def call(self, op: str, /, **args) -> dict:
        self.calls.append(op)
        r = self.conn.handle({"id": 1, "op": op, "args": args})
        if "error" in r:
            raise UpmsError(r["error"], **{k: v for k, v in r.items() if k not in ("id", "error")})
        return r["result"]


class McpServer(SessionCase):
    """§19 and the send owner, with ``upms-mcp``'s server over in-memory stdio."""

    def server(self):
        out = io.BytesIO()
        client = FakeClient(self, self.connection("mcp"))
        s = mcp.Server(client, out, exit=self.fail_exit)
        return s, out, client

    def fail_exit(self, code):
        raise AssertionError(f"exit {code}")

    def rpc(self, s, out, method, params=None, rid=1):
        out.seek(0)
        out.truncate()
        s.handle({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}})
        return json.loads(out.getvalue())

    def test_initialize_opens_one_session_and_lists_only_this_increments_tools(self):
        s, out, client = self.server()
        init = self.rpc(s, out, "initialize", {"protocolVersion": "2025-06-18",
                                                "clientInfo": {"name": "codex", "version": "0.166.0"}})
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertNotIn("instructions", init["result"])                    # nothing pushed (§19)
        self.assertEqual(client.calls, ["session_open"])
        row = self.sql("SELECT integration_name, integration_build FROM canonical.session WHERE session_id = %s",
                       (s.session_id,))
        self.assertEqual(row, [("codex", "0.166.0")])
        tools = self.rpc(s, out, "tools/list")["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["upms_save_note", "upms_save_checkpoint",
                         "upms_add_rendering", "upms_expand", "upms_explain_access", "upms_record_coordination",
                         "upms_close_coordination", "upms_get_overview", "upms_get_context", "upms_search",
                         "upms_discover", "upms_correct", "upms_redact", "upms_suppress", "upms_lift_suppression",
                         "upms_get_history", "upms_get_evidence", "upms_delete_preview", "upms_delete_confirm",
                         "upms_cancel_deletion", "upms_deletion_status"])

    def test_tool_definitions_and_the_procedure_fit_their_budgets(self):
        """CM-7 (stand-in sizes; the pinned tokenizer's run is ``Tokenizer``)."""
        # The stand-in overcounts o200k_base on this JSON by about a fifth (2,113 against 1,772 when
        # increment 11a added upms_search), so its proxy bound carries that margin. The binding
        # 2,000-token bound is checked with the pinned tokenizer in ``Tokenizer``, for both
        # retrieval configurations.
        for configuration in (1, 2):
            defs = json.dumps(mcp.tools(configuration), ensure_ascii=False, separators=(",", ":"))
            self.assertLessEqual(SIZER.count(defs), 2400)
        self.assertLessEqual(SIZER.count(mcp.PROCEDURE), 1000)
        for step in ("upms_get_context", "coordination records, decisions and checkpoints", "upms_expand",
                     "next layer", "Record your decisions and checkpoints"):
            self.assertIn(step, mcp.PROCEDURE)
        s, out, _ = self.server()
        got = self.rpc(s, out, "prompts/get", {"name": "upms_procedure"})["result"]
        self.assertEqual(got["messages"][0]["content"]["text"], mcp.PROCEDURE)
        self.assertNotIn("upms_reserve_context", json.dumps(mcp.TOOLS))

    def test_a_note_and_its_expansion_through_the_tools(self):
        """T64 through MCP: parts become classes; the result's text items are upmsd's parts."""
        s, out, client = self.server()
        self.rpc(s, out, "initialize", {"clientInfo": {"name": "codex", "version": "t"}})
        saved = self.rpc(s, out, "tools/call", {"name": "upms_save_note", "arguments": {
            "parts": [{"text": "We agreed. ", "origin": "own"}, {"text": "Quote: go.", "origin": "relayed"},
                      {"text": " Tool: ok.", "origin": "external"}],
            "declarations": [{"kind": "none"}]}})["result"]
        self.assertFalse(saved["isError"])
        self.assertEqual(len(saved["content"]), 1)                     # the envelope alone
        env = json.loads(saved["content"][0]["text"])
        self.assertEqual(env["result"]["source_classes"], ["M", "R", "X"])
        rev = env["result"]["revision_id"]
        got = self.rpc(s, out, "tools/call", {"name": "upms_expand",
                                              "arguments": {"revision": rev, "detail": "full"}})["result"]
        texts = [c["text"] for c in got["content"]]
        self.assertEqual(len(texts), 3)                  # the envelope, the JSON, the rendering
        self.assertIn("We agreed. Quote: go. Tool: ok.", texts[2])
        self.assertNotIn("We agreed", texts[1])
        rid = json.loads(texts[0])["release_record_ref"]
        self.assertEqual(json.loads(texts[1])["release_record_ref"], rid)
        self.assertEqual(self.release_row(rid)[1:3], (SIZER.count(texts[1]) + SIZER.count(texts[2]),
                                                      SIZER.count(texts[0])))
        self.assertEqual(client.calls[-3:], ["expand", "begin_send", "end_send"])
        right = self.sql("SELECT state FROM canonical.release_right WHERE release_id = %s", (rid,))
        self.assertEqual(right, [("sent",)])

    def test_an_expansion_carries_the_record_classes_as_well_as_its_spans(self):
        """F-I8B-02, core §7.1, §7.2: save_note -> expand -> MCP keeps a class the note inherited
        from an earlier release to its group, apart from the classes observed on its spans."""
        s, out, _ = self.server()
        self.rpc(s, out, "initialize", {"clientInfo": {"name": "codex", "version": "t"}})

        def call(name, args):
            got = self.rpc(s, out, "tools/call", {"name": name, "arguments": args})["result"]
            return [c["text"] for c in got["content"]]
        first = json.loads(call("upms_save_note", {"parts": [{"text": "From a page.", "origin": "external"}],
                                                  "declarations": [{"kind": "none"}]})[0])["result"]
        call("upms_expand", {"revision": first["revision_id"], "detail": "full"})   # X released to the group
        second = json.loads(call("upms_save_note", {"text": "My own words.",
                                                   "declarations": [{"kind": "none"}]})[0])["result"]
        classes = second["source_classes"]              # the group's earlier releases, this class's tests'
        self.assertIn("X", classes)
        texts = call("upms_expand", {"revision": second["revision_id"], "detail": "full"})
        item = json.loads(texts[1])["items"][0]
        self.assertEqual((item["source_classes"], item["span_classes"]), (classes, ["M"]))
        self.assertIn(f"source classes {','.join(classes)}; span classes M;", texts[2])

    def test_a_failed_record_or_a_fenced_right_writes_its_code_and_nothing_else(self):
        """I-2 (a) and the in-process half of (b): only release_unavailable, only release_revoked."""
        s, out, client = self.server()
        self.rpc(s, out, "initialize", {})
        rev = self.direct("never shown")
        self.inst.delivery.failpoints = delivery.Failpoints({"release.before_commit": "fail"})
        got = self.rpc(s, out, "tools/call", {"name": "upms_expand", "arguments": {"revision": rev}})["result"]
        self.assertEqual(got, {"content": [{"type": "text", "text": '{"error":"release_unavailable"}'}],
                               "isError": True})
        self.inst.delivery.failpoints = delivery.Failpoints()
        scope = self.sql("SELECT home_scope FROM canonical.record WHERE revision_id = %s", (rev,))[0][0]
        real = client.call

        def fenced(op, **args):
            if op == "begin_send":
                self.inst.committer.internal(lambda txn: release.fence(txn, [scope], by=self.ids["owner"]))
            return real(op, **args)
        client.call = fenced
        got = self.rpc(s, out, "tools/call", {"name": "upms_expand", "arguments": {"revision": rev}})["result"]
        self.assertEqual(got["content"], [{"type": "text", "text": '{"error":"release_revoked"}'}])
        self.assertNotIn("never shown", out.getvalue().decode())

    def lines(self, out) -> list[dict]:
        return [json.loads(l) for l in out.getvalue().decode().splitlines() if l.strip()]

    def test_a_send_control_failure_is_release_unavailable_before_the_write_and_silent_after(self):
        """F-I8BR-01: a fenced begin_send writes release_unavailable and nothing else; a failed
        end_send after the result is written adds no second response, and the right stays sending."""
        s, out, client = self.server()
        self.rpc(s, out, "initialize", {})
        rev = self.direct("never shown either")
        real = client.call
        log = io.StringIO()

        def fails_at(step):
            def call(op, /, **args):
                if op == step:
                    raise UpmsError("fenced")
                return real(op, **args)
            return call
        for step in ("begin_send", "end_send"):
            with self.subTest(step=step):
                client.call = fails_at(step)
                out.seek(0)
                out.truncate()
                with mock.patch("sys.stderr", log):
                    s.handle({"jsonrpc": "2.0", "id": 9, "method": "tools/call",
                              "params": {"name": "upms_expand", "arguments": {"revision": rev}}})
                answers = self.lines(out)
                self.assertEqual(len(answers), 1)                      # one terminal response
                self.assertEqual(answers[0]["id"], 9)
                if step == "begin_send":
                    self.assertEqual(answers[0]["result"]["content"],
                                     [{"type": "text", "text": '{"error":"release_unavailable"}'}])
                    self.assertNotIn("never shown", out.getvalue().decode())
                    self.assertIn("begin_send_failed code=fenced", log.getvalue())
                else:
                    self.assertFalse(answers[0]["result"]["isError"])
                    self.assertEqual(len(answers[0]["result"]["content"]), 3)
                    rid = json.loads(answers[0]["result"]["content"][0]["text"])["release_record_ref"]
                    state = self.sql("SELECT state FROM canonical.release_right WHERE release_id = %s", (rid,))
                    self.assertEqual(state, [("sending",)])            # possibly sent, never undone
                    self.assertIn("end_send_failed", log.getvalue())
        client.call = real

    def test_an_operation_failure_outside_the_stated_codes_is_release_unavailable(self):
        """F-I8BR-01, reading I-78: only the stated codes reach the agent bare."""
        s, out, client = self.server()
        self.rpc(s, out, "initialize", {})
        real = client.call

        def call(op, /, **args):
            if op == "expand":
                raise UpmsError("fenced")
            return real(op, **args)
        client.call = call
        with mock.patch("sys.stderr", io.StringIO()):
            got = self.rpc(s, out, "tools/call", {"name": "upms_expand", "arguments": {"revision": new_id()}})
        self.assertEqual(got["result"]["content"], [{"type": "text", "text": '{"error":"release_unavailable"}'}])
        self.assertEqual(mcp._bare("forbidden", mcp.OPERATION_CODES, "t"), "forbidden")

    def test_a_stalled_write_exits_and_a_lost_connection_exits(self):
        """§13.2: a send owner's write is bounded (1 s); it exits on losing upmsd."""
        exits = []

        class Slow(io.BytesIO):
            def write(self, b):
                time.sleep(0.5)
                return super().write(b)
        s = mcp.Server(FakeClient(self, self.connection("mcp")), Slow(), write_timeout=0.1, exit=exits.append)
        s._write({"jsonrpc": "2.0", "id": 1, "result": {}})
        self.assertEqual(exits, [3])

        class Lost:
            def call(self, op, **args):
                raise ConnectionError("gone")
        s = mcp.Server(Lost(), io.BytesIO(), exit=exits.append)
        with self.assertRaises(SystemExit):
            s.initialize({})
        self.assertEqual(exits, [3, 2])

    def test_a_tool_s_refusals_are_accounted_envelopes(self):
        """F-I8B-04, reading I-78: every refusal of a recognized tool after initialize is upmsd's
        envelope with its own size-only entry; only messages outside any UPMS operation are
        JSON-RPC errors."""
        s, out, client = self.server()
        self.assertEqual(self.rpc(s, out, "tools/call", {"name": "upms_save_note", "arguments": {
            "text": "a", "declarations": [{"kind": "none"}]}})["error"]["code"], -32602)   # before initialize
        self.rpc(s, out, "initialize", {})
        cases = [("upms_save_note", {"declarations": [{"kind": "none"}]}, "plan_invalid"),
                 ("upms_save_note", {"text": "a", "parts": [], "declarations": [{"kind": "none"}]}, "plan_invalid"),
                 ("upms_save_note", {"parts": [{"text": "a", "origin": "typed"}],
                                     "declarations": [{"kind": "none"}]}, "plan_invalid"),
                 ("upms_save_note", {"text": 7, "declarations": [{"kind": "none"}]}, "capture_rejected"),
                 ("upms_save_note", {"text": "a"}, "declarations_required"),
                 ("upms_save_note", ["not", "an", "object"], "plan_invalid"),
                 ("upms_expand", {}, "plan_invalid"),
                 ("upms_expand", {"revision": new_id(), "detail": "all"}, "plan_invalid"),
                 ("upms_expand", "not an object", "plan_invalid"),
                 ("upms_expand", {"op": "anything"}, "plan_invalid"),               # F-I8BR-02
                 ("upms_save_note", {"self": 1, "text": "a", "declarations": [{"kind": "none"}]}, "plan_invalid")]
        before = self.sql("SELECT count(*) FROM canonical.release WHERE entry_kind = 'size_only'")[0][0]
        for name, args, code in cases:
            with self.subTest(name=name, args=args):
                r = self.rpc(s, out, "tools/call", {"name": name, "arguments": args})
                self.assertNotIn("error", r)
                self.assertTrue(r["result"]["isError"])
                self.assertEqual(len(r["result"]["content"]), 1)
                env = json.loads(r["result"]["content"][0]["text"])
                self.assertEqual((env["status"], env["error"]["error"]), ("refused", code))
                self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))
        after = self.sql("SELECT count(*) FROM canonical.release WHERE entry_kind = 'size_only'")[0][0]
        self.assertEqual(after - before, len(cases))
        self.assertEqual(self.rpc(s, out, "tools/call", {"name": "upms_reserve_context"})["error"]["code"], -32602)
        self.assertEqual(self.rpc(s, out, "resources/list")["error"]["code"], -32601)

    def test_CM8_size_only_outputs_wait_for_commit_and_fail_closed(self):
        from upms.committer import request_ref

        server, stream, _ = self.server()
        self.rpc(server, stream, "initialize", {})
        revision = self.direct("CM-8 withheld at a spent allowance")
        self.inst.delivery.initial_allowance = 0
        request = new_id()
        binding = request_ref(self.inst.committer.request_key, self.tenant, self.ids["owner"], request)
        cases = [
            ("save_note", {"request_id": request, "text": "CM-8 write", "marks": [],
                           "declarations": [{"kind": "none"}]}),
            ("expand", {"revision": revision}),
            ("search", {}),
        ]
        for operation, args in cases:
            with self.subTest(operation=operation):
                params = {"name": f"upms_{operation}", "arguments": args}
                failed = delivery.Failpoints({"account.before_commit": "fail"})
                self.inst.delivery.failpoints = failed
                reply = self.rpc(server, stream, "tools/call", params)
                self.assertEqual(failed.fired, ["account.before_commit"])
                self.assertEqual([json.loads(part["text"]) for part in reply["result"]["content"]],
                                 [{"error": "release_unavailable"}])
                committed = self.sql("SELECT outcome, result_ref FROM canonical.idempotency WHERE request_ref=%s",
                                     (binding,))
                self.assertEqual(len(committed), 1)
                self.assertEqual(committed[0][0], "committed")

                parked = threading.Event()
                point = "account.hold_commit"
                held = delivery.Failpoints({point: "hold"}, log=lambda _: parked.set())
                self.inst.delivery.failpoints = held
                stream.seek(0)
                stream.truncate()
                worker = threading.Thread(target=server.handle, args=(
                    {"jsonrpc": "2.0", "id": 217, "method": "tools/call", "params": params},))
                worker.start()
                try:
                    self.assertTrue(parked.wait(10))
                    self.assertEqual(held.fired, [point])
                    self.assertEqual(stream.getvalue(), b"")
                finally:
                    held.release(point)
                    worker.join(10)
                self.assertFalse(worker.is_alive())
                envelope, = json.loads(stream.getvalue())["result"]["content"]
                env = json.loads(envelope["text"])
                self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))
                self.assertEqual(self.sql("SELECT outcome, result_ref FROM canonical.idempotency WHERE request_ref=%s",
                                          (binding,)), committed)
                if operation == "save_note":
                    self.assertTrue(env["result"]["replayed"])
                if operation == "search":
                    self.assertEqual(env["error"]["error"], "plan_invalid")


class Envelopes(unittest.TestCase):
    """§10.10: the envelope states its own size and stays within 256 reference tokens."""

    def test_the_envelope_size_is_its_own_count_and_long_next_calls_are_trimmed(self):
        d = delivery.Delivery(None, SIZER)
        fields = d._fields(operation="expand", status="cut", detail="full", c_ref=10, class_limit=4000,
                           max_content=None, remaining=100, counts={}, release_id=new_id(),
                           next_calls=[{"tool": "upms_expand", "args": {"x": new_id()}, "estimated_content_ref": 9}
                                       for _ in range(40)])
        text, e = d.envelope(fields)
        self.assertEqual(SIZER.count(text), e)
        self.assertEqual(json.loads(text)["sizes"]["envelope_ref"], e)
        self.assertLessEqual(e, delivery.ENVELOPE_LIMIT)
        env = json.loads(text)
        self.assertEqual(len(env["next_calls"]) + env["next_calls_omitted"], 40)

    def test_layer_fallback_follows_the_order(self):
        from upms import reads
        self.assertEqual(reads.served_layer("index"), "excerpt")
        self.assertEqual(reads.served_layer(None), "excerpt")
        self.assertEqual(reads.served_layer("full"), "full")
        self.assertEqual(reads.served_layer("excerpt", ("index",), "index"), "index")
        self.assertEqual(reads.served_layer("full", ("index", "excerpt"), "index"), "excerpt")


@unittest.skipUnless(os.path.exists(refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))),
                     "needs the pinned o200k_base file (reading I-74); set UPMS_TOKENIZER_DIR")
class Tokenizer(unittest.TestCase):
    """The pinned tokenizer: its pattern is tiktoken's, and the MCP surface fits its budgets (CM-7)."""

    def test_the_pinned_encoding_counts_like_tiktoken(self):
        import tiktoken
        t = refsize.ReferenceTokens(refsize.default_path(os.environ["UPMS_TOKENIZER_DIR"]))
        self.assertEqual(tiktoken.__version__, refsize.TIKTOKEN_VERSION)
        for text in ("hello world", "我们保留 PostgreSQL 16。", "def f(x):\n    return x  # <|endoftext|>"):
            self.assertGreater(t.count(text), 0)
        for configuration in (1, 2):
            self.assertLessEqual(t.count(json.dumps(mcp.tools(configuration), separators=(",", ":"))), 2000)
        self.assertLessEqual(t.count(mcp.PROCEDURE), 1000)


@unittest.skipUnless(UNIX, "needs Unix-domain sockets; run in the owner's terminal")
class ProcessExit(SessionCase):
    """§13.2 over the real socket: a send owner that exits while sending leaves its right aborted,
    observed through the process handle taken at accept."""

    CHILD = r"""
import json, socket, sys
sys.path.insert(0, sys.argv[1])
from upms.client import Client
c = Client(sys.argv[2], bytes.fromhex(sys.argv[3]), bytes.fromhex(sys.argv[4])).connect()
c.call("session_open", request_id=sys.argv[6], integration={"name": "probe", "build": "t"})
out = c.call("expand", revision=sys.argv[5])
c.call("begin_send", right_id=out["right_id"])
print(out["right_id"], flush=True)
import os; os._exit(0)
"""

    def test_a_send_owner_that_exits_while_sending_is_aborted(self):
        import shutil
        run = os.path.dirname(self.cfg.socket)
        shutil.rmtree(run, ignore_errors=True)
        self.d._stop.clear()
        self.d.bind()
        t = threading.Thread(target=self.d.serve_forever, daemon=True)
        t.start()
        try:
            rev = self.direct("seen by a process that exits")
            src = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
            r = subprocess.run([sys.executable, "-I", "-c", self.CHILD, src, self.cfg.socket,
                                self.secret["owner"].hex(), self.secret["mcp"].hex(), rev, new_id()],
                               capture_output=True, text=True, timeout=60)
            right = r.stdout.strip()
            self.assertTrue(right, r.stderr)
            state = None
            for _ in range(200):
                state = self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]
                if state == "aborted":
                    break
                time.sleep(0.05)
            self.assertEqual(state, "aborted")
        finally:
            self.d.shutdown()
            t.join(5)
