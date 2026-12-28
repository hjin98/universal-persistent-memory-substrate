"""What recall and refusals tell their reader: D4 0.86 §§10.3, 10.5, 10.10, 13.1 and 18 (findings F-CB-01 to F-CB-06)."""
from __future__ import annotations

import ast
import json
from base64 import b64encode
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase, mock
from unittest.mock import patch

import upms
from upms import capture, cli, delivery, errors, graph, reads, search
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_increment11c_db, test_increment11e_db, test_increment16b_db, test_search_waiting_db
from .test_increment11a_db import word
from .test_session_capture import NONE, fields

SCOPE_NOTE = "results cover only records you may read"                           # D4 §10.5, word for word
PROFILE_GAP = "turns not saved through UPMS tools are not captured"              # the same, for MCP-only capture
MISSING = "captured session records are missing declarations"
UNKNOWN = "captured session turns have unknown preceding-turn references"
NOT_HELD = "captured session turns name a preceding turn that UPMS does not hold or you may not read"


class RecallTexts(test_increment11c_db.RecoveryFixture):
    def limitations(self, out):
        """The line of a recall text with the four statements of §10.5: status, skipped parts, gaps, scope note."""
        lines = [row for row in out["content"].splitlines() if row.startswith("[execution: ")]
        self.assertEqual(len(lines), 1, "one line of limitations")
        line = lines[0]
        self.assertIn(f"capture gaps: {PROFILE_GAP}; {SCOPE_NOTE}]", line)
        return line

    def offer_args(self, label):
        return {"kind": "commitment", "key": label, "value": "offer fixture", "declarations": NONE,
                "request_id": new_id()}

    def test_direct_entry_reads_whole_and_an_agent_keeps_the_class_limit(self):
        owner, agent = self.connection("cli"), self.mcp
        text = "plain words here " * 1700
        note = self.own(text)
        value = "distinct word " * 6000                             # longer than one coordination page of an agent
        coord = self.create(owner, value=value)["revision_id"]
        for operation, args, said in (
                ("get_history", {"logical_id": self.logical(note), "detail": "full"}, text),
                ("get_history", {"logical_id": self.logical(coord), "detail": "full"}, value),
                ("expand", {"revision": coord, "detail": "full"}, value)):
            with self.subTest(operation=operation, size=len(said)):
                out = self.send(owner, operation, **args)
                self.assertEqual(self.envelope(out)["status"], "complete")
                self.assertIn(json.dumps(said), out["result"])
                self.assertIn(json.dumps(said), out["content"])
                limited = self.send(agent, operation, **args)
                env = self.envelope(limited)
                self.assertEqual((env["bounds"]["class_limit"], env["status"]), (4000, "budget_limited"))
                self.assertNotIn(said[:40], limited["result"] or "")
        label = "offer " + new_id()
        first = self.create(key=label)
        for _ in range(7):
            self.create(key=label, choice={"reuse": first["key_id"]})
        spans = self.own("\n\n".join(f"Paragraph {n} of the evidence fixture." for n in range(8)))
        self.applied_rendering(spans)
        with patch.dict(delivery.CLASS_LIMITS, {"recall": 330}):
            evidence = self.send(owner, "get_evidence", item=spans)
            self.assertEqual((self.envelope(evidence)["status"], self.envelope(evidence)["counts"]["remaining"]),
                             ("complete", 0))
            self.assertNotEqual(self.envelope(self.send(agent, "get_evidence", item=spans))["status"], "complete")
        with patch.dict(delivery.CLASS_LIMITS, {"recall": 1300}):
            offer = self.page(self.send(owner, "record_coordination", **self.offer_args(label)))["key_offer"]
            self.assertEqual((len(offer["similar_open_records"]), offer["continuation_token"]), (8, None))
            offer = self.page(self.send(agent, "record_coordination", **self.offer_args(label)))["key_offer"]
            self.assertIsNotNone(offer["continuation_token"])

    def test_a_reply_frame_is_the_only_bound_of_a_direct_page(self):
        owner = self.connection("cli")
        note = self.own("a" * 9000)
        logical = self.logical(note)
        expected = [note]
        for letter in "bcd":
            expected.append(self.applied("correct", expected[-1], replacement=letter * 9000)["revision_id"])
        args = {"logical_id": logical, "detail": "full"}
        whole = self.send(owner, "get_history", **args)
        self.assertEqual([row["revision_id"] for row in self.page(whole)["revisions"]], expected)
        with patch.object(reads, "MAX_FRAME", (64 << 10) + 45_000):
            shown, out = [], self.send(owner, "get_history", **args)
            for _ in expected:
                shown.append([row["revision_id"] for row in self.page(out)["revisions"]])
                self.assertLessEqual(len(json.dumps([out["result"], out["content"]]).encode()), 45_000)
                token = self.page(out).get("continuation_token")
                if token is None:
                    break
                self.assertIn("cut: continue with next_calls", self.limitations(out))
                out = self.send(owner, "get_history", **args, continuation_token=token)
            self.assertEqual([len(page) for page in shown], [2, 2], "a page is the longest that one frame carries")
            self.assertEqual([ref for page in shown for ref in page], expected)
        with patch.object(reads, "MAX_FRAME", (64 << 10) + 9_000), \
                patch.object(reads, "DIRECT_PAGE_CHARS", 1600):
            out = self.send(owner, "get_history", **args)
            envelope = self.envelope(out)
            self.assertEqual(envelope["status"], "budget_limited")
            self.assertIsNone(out["result"])
            self.assertEqual(len(envelope["next_calls"]), 2, envelope)
            expand, call = envelope["next_calls"]
            self.assertEqual((expand["tool"], expand["args"]["revision"], expand["args"]["detail"]),
                             ("upms_expand", note, "full"))
            self.assertIn("continuation", expand["args"])
            for reader, target in ((owner, expected[1]), (self.mcp, note)):
                denied = self.send(reader, "expand", **{**expand["args"], "revision": target})
                self.assertEqual(self.envelope(denied)["error"],
                                 {"error": "position_unsatisfied", "reason": "token"})
            self.assertEqual(call["args"]["detail"], "index")
            index = self.page(self.send(owner, "get_history", **call["args"]))
            self.assertEqual([row["revision_id"] for row in index["revisions"]], expected)
            for expand_args, letter in ((expand["args"], "a"),
                                         ({"revision": expected[-1], "detail": "full"}, "d")):
                text = ""
                for _ in range(8):
                    page = self.send(owner, "expand", **expand_args)
                    self.assertIsNotNone(page["content"], self.envelope(page))
                    (quoted,) = [line for line in page["content"].splitlines() if line.startswith('"')]
                    text += json.loads(quoted)
                    self.assertEqual("Historical revision." in page["content"], letter == "a")
                    if not (token := self.page(page)["continuation_token"]):
                        break
                    expand_args = {"continuation": token}
                self.assertEqual(text, letter * 9000)
            current = self.own("x" * 9000)
            current_args = {"logical_id": self.logical(current), "detail": "full"}
            out = self.send(owner, "get_history", **current_args)
            self.assertEqual(self.envelope(out)["next_calls"][0]["args"], {"revision": current, "detail": "full"})

    def test_p100_history_recovery_rechecks_eligibility_before_naming_the_revision(self):
        owner = self.connection("cli")
        revision = self.own("x" * 9000)
        logical = self.logical(revision)
        changed = False
        original = self.inst.delivery.failpoints.hit

        def barrier(name):
            nonlocal changed
            if name == "account.before_commit" and not changed:
                changed = True
                self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                         (revision,))
            return original(name)

        with patch.object(reads, "MAX_FRAME", (64 << 10) + 9_000), \
                patch.object(self.inst.delivery.failpoints, "hit", side_effect=barrier):
            out = self.send(owner, "get_history", logical_id=logical, detail="full")
        self.assertTrue(changed)
        self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
        self.assertNotIn(revision, out["envelope"])

    def test_p113_full_history_of_an_import_offers_index_under_a_finite_bound(self):
        owner = self.connection("cli")
        text = b"synthetic imported text\n" * 400
        saved = self.call(owner, "capture_direct", request_id=new_id(), file_type="text",
                          file_bytes=b64encode(text).decode())["result"]
        self.assertEqual(saved["outcome"], "committed")
        revision = saved["result"]["revision_id"]
        args = {"logical_id": self.logical(revision), "detail": "full", "max_content": 200_000}
        with patch.object(reads, "MAX_FRAME", (64 << 10) + len(text)):
            out = self.send(owner, "get_history", **args)
            self.assertIsNone(out["result"])
            expand, restart = self.envelope(out)["next_calls"]
            self.assertEqual((expand["tool"], expand["args"]["revision"], expand["args"]["detail"]),
                             ("upms_expand", revision, "full"))
            self.assertEqual((restart["tool"], restart["args"]["detail"]), ("upms_get_history", "index"))
            recovered = self.page(self.send(owner, "get_history", **restart["args"]))
            self.assertEqual([row["revision_id"] for row in recovered["revisions"]], [revision])

    def test_every_recall_text_states_its_limitations(self):
        note = self.own("alpha beta gamma")
        label = "text " + new_id()
        coord = self.create(key=label)["revision_id"]
        guard = self.own("keeps the scope")
        preview = self.tool("delete_preview", targets=[guard], request_id=new_id())
        identity = self.drop([self.own("status fixture")], self.mcp)["deletion_id"]
        for operation, args in (("expand", {"revision": note}), ("expand", {"revision": coord}),
                                ("get_history", {"logical_id": self.logical(note), "detail": "full"}),
                                ("get_history", {"logical_id": self.logical(note), "detail": "index"}),
                                ("get_evidence", {"item": note}),
                                ("deletion_status", {"deletion_id": identity}),
                                ("record_coordination", self.offer_args(label))):
            with self.subTest(operation=operation, args=sorted(args)):
                line = self.limitations(self.tool(operation, **args))
                self.assertEqual(line, f"[execution: exact; skipped: none; capture gaps: {PROFILE_GAP}; {SCOPE_NOTE}]")
        self.assertIn("skipped: none", self.limitations(preview))

    def test_a_text_with_an_unread_part_does_not_say_that_none_is_skipped(self):
        note = self.own("a source of three renderings")
        for _ in range(3):
            self.applied_rendering(note)
        with patch.object(graph, "NODES", 2):
            out = self.tool("get_evidence", item=note)
        rows = self.page(out)["evidence"]
        self.assertEqual(rows[-1], {"kind": "ancestry_coverage", "state": "truncated"})
        line = self.limitations(out)
        self.assertNotIn("skipped: none", line)
        self.assertNotIn("exact", line)
        self.assertIn("ancestry", line)
        targets = [self.own("bounded preview") for _ in range(2)]
        with patch.object(graph, "NODES", 2):
            out = self.tool("delete_preview", targets=targets, request_id=new_id())
        self.assertIn("truncated", self.page(out)["ancestry_coverage"])
        self.assertNotIn("skipped: none", self.limitations(out))

    def test_history_and_evidence_name_source_class_and_attribution(self):
        note = self.own("first wording")
        later = self.applied("correct", note, replacement="second wording")["revision_id"]
        coord = self.create()["revision_id"]
        owner = self.ids["owner"]
        classes = {ref: found for ref, found in self.sql(
            "SELECT revision_id, source_classes FROM canonical.record WHERE revision_id = ANY(%s)",
            ([note, later, coord],))}
        for detail in ("index", "excerpt", "full"):
            for known in ((note, later), (coord,)):
                with self.subTest(detail=detail, records=len(known)):
                    out = self.tool("get_history", logical_id=self.logical(known[0]), detail=detail)
                    rows = {row["revision_id"]: row for row in self.page(out)["revisions"]}
                    for ref in known:
                        self.assertEqual(rows[ref].get("source_classes"), sorted(classes[ref]))
                        self.assertEqual(rows[ref].get("attribution"),
                                         {"channel": "coordination" if ref == coord else "agent_note", "witness": owner})
                        self.assertIn(delivery.render(rows[ref]), out["content"])
        out = self.tool("get_evidence", item=later)
        page = self.page(out)
        self.assertEqual(tuple(page.get(name) for name in ("revision_id", "source_classes", "attribution")),
                         (later, sorted(classes[later]), {"channel": "agent_note", "witness": owner}))
        self.assertIn(f"Evidence of record {later}; source classes {','.join(sorted(classes[later]))};"
                      f" agent_note by {owner}", out["content"].splitlines())


class SearchAnswers(test_increment11e_db.RetrievalFixture):
    def session(self):
        """Another agent session of the same owner."""
        return self.mcp_server()[2]

    def turn(self, text, conn, *, scope=None, declarations=None, before="unknown"):
        """A turn as an adapter captures it: declarations and the turns before it as given."""
        out = capture.capture_turn(
            self.inst.committer, self.inst.store, principal=self.ids["owner"], session_id=conn.session_id,
            transmitter=self.ids["services"]["capture"], role="agent", request_id=new_id(), scope=scope or self.scope,
            text=text.encode(), marks=[], declarations=declarations, frame={"preceding_turn_refs": before})
        self.assertEqual(out.outcome, "committed", out)
        return out.result["revision_id"]

    def gaps(self, needle, conn=None):
        envelope, result, text = self.search(conn, query_text=needle)
        self.assertIsNone(envelope["error"])
        known = result["coverage"]["capture"]["known_gaps"]
        self.assertEqual(known[0], PROFILE_GAP)
        for gap in known:
            self.assertIn(gap, text)
        return {gap for gap in known if gap in (MISSING, UNKNOWN, NOT_HELD)}, known

    def test_X31c_gaps_of_each_session_whose_records_the_answer_may_show(self):
        """Three sessions, each captured after a search that could not yet show its records."""
        needle, owner = word(), self.connection("cli")
        self.sql("UPDATE canonical.event SET declarations_state = 'not_required' WHERE declarations_state = 'missing'")
        complete, second, first = self.session(), self.session(), self.session()
        opened = self.turn(f"{needle} opens", complete, declarations=NONE, before=[])
        self.turn(f"{needle} goes on", complete, declarations=NONE, before=[opened])
        for reader in (complete, self.mcp, owner):
            found, known = self.gaps(needle, reader)
            self.assertEqual(found, set())
            self.assertEqual(known[1:], ["no additional session capture gaps recorded"])
        predecessor = new_id()
        referenced = self.turn(f"{needle} refers", second, declarations=NONE, before=[predecessor])
        for reader in (second, complete, owner):
            self.assertEqual(self.gaps(needle, reader)[0], {NOT_HELD})
            expanded = self.send(reader, "expand", revision=referenced)
            self.assertIn(NOT_HELD, json.loads(expanded["result"])["coverage"]["capture"]["known_gaps"])
            self.assertEqual(expanded["content"].splitlines().count(NOT_HELD), 1)
            self.assertNotIn(predecessor, expanded["result"] + expanded["content"])
        self.turn(f"{needle} undeclared", first, declarations=None, before=[opened])
        self.turn(f"{needle} unknown", first, declarations=NONE)
        for reader in (first, complete, owner):
            found, known = self.gaps(needle, reader)
            self.assertEqual(found, {MISSING, UNKNOWN, NOT_HELD})
            self.assertFalse([gap for gap in known if "turn is missing" in gap])

    def test_a_hidden_session_or_turn_shows_neither_itself_nor_its_gaps(self):
        needle, other = word(), self.session()
        self.sql("UPDATE canonical.event SET declarations_state = 'not_required' WHERE declarations_state = 'missing'")
        self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = '[]'")
        shown = self.turn(f"{needle} shown", other, declarations=NONE, before=[])
        baseline = self.gaps(needle)
        hidden = [self.turn(f"{needle} tagged material", other, before=[new_id()]),
                  self.turn(f"{needle} tagged material", other)]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = ANY(%s)", (hidden,))
        self.assertEqual(self.gaps(needle), baseline, "a turn of a hidden record shows itself")
        _, result, text = self.search(query_text=needle)
        self.assertIn(shown, result["groups"]["exact"])
        for ref in hidden:
            self.assertNotIn(ref, json.dumps(result) + text)
        with self.subTest("a turn that names a hidden turn reads as one that names an absent turn"):
            self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = %s::jsonb WHERE revision_id = %s",
                     (json.dumps([new_id()]), shown))
            absent = self.gaps(needle)
            self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = %s::jsonb WHERE revision_id = %s",
                     (json.dumps([hidden[0]]), shown))
            self.assertEqual(self.gaps(needle), absent)
            self.assertEqual(absent[0], {NOT_HELD})
        with self.subTest("a corrected turn is still held"):
            held = self.turn("a turn to correct", other, declarations=NONE, before=[])
            self.applied("correct", held, conn=self.connection("cli"), replacement="a corrected turn")
            self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = %s::jsonb WHERE revision_id = %s",
                     (json.dumps([held]), shown))
            self.assertEqual(self.gaps(needle)[0], set())

    def test_a_large_store_says_that_not_every_named_turn_was_looked_up(self):
        needle, other = word(), self.session()
        self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = '[]'")
        opened = self.turn(f"{needle} opens", other, declarations=NONE, before=[])
        for _ in range(3):
            self.turn("a later turn", other, declarations=NONE, before=[opened])
        hidden = self.turn("a hidden turn", other, declarations=NONE, before=[opened])     # it is not counted (D1 F-46.2)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))
        for limit, partial in ((3, False), (2, True)):
            with patch.object(search, "NAMED_TURNS", limit):
                known = self.gaps(needle)[1]
            self.assertEqual(f"named preceding turns are checked for {limit} captured turns only" in known, partial)

    def test_every_refusal_of_the_command_line_prints_its_fields(self):
        secret = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        said = []

        def run(*argv, typed=None):
            out, err = StringIO(), StringIO()
            with patch.object(cli.config, "load", return_value=self.inst.cfg), \
                    patch.object(cli, "_client", return_value=nullcontext(test_increment16b_db.OwnerTransport(self))), \
                    patch.object(cli, "disable_dumps"), patch.object(cli.terminal, "read", return_value=(typed, None)), \
                    redirect_stdout(out), redirect_stderr(err):
                code = cli.main(["--config", "fixture", *argv])
            said.append(out.getvalue() + err.getvalue())
            self.assertEqual(code, 1)
            return err.getvalue().strip().splitlines()

        refused = "upms: refused: never_store_match category=github_token"
        self.assertEqual(run("add", secret), [refused])
        self.assertEqual(run("save-checkpoint", typed=json.dumps(
            {**fields(), "objective": secret, "declarations": NONE})), [refused])
        for argv in (("search", "x"), ("discover",)):
            self.assertEqual(run(*argv, "--filters", '{"bogus": 1}'), ["upms: refused: plan_invalid reason=filters"])
        self.assertEqual(run("search", "x", "--consequence-class", "nope"),
                         ["upms: refused: plan_invalid reason=consequence_class"])
        (current,), = self.sql("SELECT coalesce(max(revision_no), 0) FROM canonical.session_grant "
                              "WHERE session_id = %s AND scope_id = %s",
                              (self.mcp.session_id, self.scope))
        self.assertEqual(run("set-session-grant", self.mcp.session_id, "--expected-revision", "7", "--allow", "read"),
                         [f"upms: refused: revision_conflict current_revision={current}"])
        self.assertNotIn(secret, "".join(said))


class OneItemPages(test_search_waiting_db.WaitingFixture):
    # A store of its own: with the records of other tests the random word decides how many items fit.
    def test_the_recovery_for_one_item_returns_the_item_that_it_measured(self):
        needle = word()
        exact = {self.put(f"{needle} item {n} " + "long remark about the network bridge " * 12) for n in range(2)}
        for n in range(3):
            self.put(f"unrelated filler sentence number {n}")
        self.build()
        self.build(tier="A", embedding_version=2)                   # the version that this store serves
        env, result, _ = self.search(query_text=needle, max_content=1)
        self.assertIsNone(result)
        call, = env["next_calls"]
        self.assertEqual(call["args"]["page_size"], 1)
        found, proposals = [], 0
        env, result, _ = self.search(**call["args"])
        self.assertEqual((len(result["groups"]["exact"]), result["groups"]["similarity_only"]), (1, []))
        self.assertEqual(env["sizes"]["content_ref"], call["estimated_content_ref"])
        for _ in range(40):                         # every exact item, then every proposal, once
            found += result["groups"]["exact"]
            proposals += len(result["groups"]["similarity_only"])
            self.assertLessEqual(len(result["items"]), 1)
            if result["continuation_token"] is None:
                break
            env, result, _ = self.search(continuation_token=result["continuation_token"])
            self.assertIsNotNone(result, env["status"])
        self.assertCountEqual(found, exact)
        self.assertGreater(proposals, 0)
        for size in (2, 5):                         # a larger page meets the structure limit first
            _, result, _ = self.search(self.mcp_server()[2], query_text=needle, page_size=size)   # its own allowance
            offered = min(size - 1, 5, proposals)
            self.assertEqual((len(result["groups"]["exact"]), len(result["groups"]["similarity_only"])),
                             (min(len(exact), size - offered), offered))


class ProposalPages(test_search_waiting_db.WaitingFixture):
    def test_V7_a_proposal_is_released_with_the_bytes_that_its_excerpt_shows(self):
        needle = word()
        self.put(f"{needle} network bridge")
        text = "Überlong remark about the network bridge. " * 40
        proposed = self.put(text)
        self.build()
        self.build(tier="A", embedding_version=2)
        env, result, _ = self.search(query_text=needle)
        items = [item for item in result["items"] if item["revision_ref"] == proposed]
        self.assertTrue(items)
        self.assertNotIn(proposed, result["groups"]["exact"])
        _, _, spans, *_ = self.released(env)
        shown = [text.encode()[slice(*span["bytes"])].decode() for span in spans if span["revision_id"] == proposed]
        self.assertCountEqual(shown, [item["excerpt"] for item in items])
        self.assertLess(max(map(len, shown)), len(text) // len(items))     # each excerpt was cut


class SearchPages(test_search_waiting_db.WaitingFixture):
    def test_a_page_without_items_holds_the_waiting_spans_that_it_names(self):
        self.base(match=False)
        needle = word()
        self.create(value=needle + " obligation")
        held = {}
        with patch.object(search, "_query_vector", return_value=test_search_waiting_db.NO_VECTOR):
            for name, args in (("notice", {"max_content": 1}), ("ordinary", {})):
                env, result, _ = self.answer(query_text=needle, filters={}, **args)
                self.assertEqual(len(result["items"]), int(name == "ordinary"))
                named = {tuple(ref) for kind in ("indexing", "embedding") for ref in self.summary(result)[kind]["spans"]}
                self.assertTrue(named)
                _, revisions, spans, *_ = self.released(env)
                self.assertLessEqual({ref for ref, _ in named}, set(revisions))
                ranges = {(ref, start, end) for ref, number in named for start, end in self.sql(
                    "SELECT byte_start, byte_end FROM canonical.open_span WHERE revision_id = %s AND span_no = %s",
                    (ref, number))}
                self.assertEqual(len(ranges), len(named))
                held[name] = {(span["revision_id"], *span["bytes"]) for span in spans}
                self.assertLessEqual(ranges, held[name])


class Refusals(TestCase):
    def test_every_place_of_the_command_line_that_prints_a_refusal_uses_the_one_helper(self):
        """§13.1: "Give its code and the applicable §18 fields". Each reply form of ``upmsd``, through its command."""
        fields = {"error": "capture_rejected", "reason": "too_large", "text": "a sentence of someone's memory"}
        stored = {"outcome": "refused", "result": fields}
        enveloped = {"envelope": json.dumps({"error": fields, "result": None}), "right_id": None, "result": None}
        session = new_id()
        for argv, reply in (
                (("add", "text"), stored), (("config", "apply"), stored),
                (("set-session-grant", session, "--expected-revision", "1", "--allow", "read"), stored),
                (("save-checkpoint",), enveloped), (("explain-access",), enveloped), (("search", "x"), enveloped),
                (("history", new_id()), enveloped), (("evidence", new_id()), enveloped),
                (("expand", new_id()), enveloped), (("context",), enveloped), (("overview",), enveloped),
                (("deletion-status", new_id()), enveloped),
                (("history", new_id()), UpmsError("capture_rejected", reason="too_large", text=fields["text"]))):
            client = mock.Mock(hello=None)
            client.call.side_effect = [reply]
            said, err = StringIO(), StringIO()
            with self.subTest(argv=argv[0], form=type(reply).__name__), \
                    patch.object(cli.config, "load", return_value=mock.Mock(digest="0" * 64)), \
                    patch.object(cli, "_client", return_value=nullcontext(client)), \
                    patch.object(cli, "disable_dumps"), patch.object(cli.terminal, "read", return_value=("{}", None)), \
                    redirect_stdout(said), redirect_stderr(err):
                self.assertEqual(cli.main(["--config", "fixture", *argv]), 1)
                self.assertRegex(err.getvalue(), r"\Aupms: (refused: )?capture_rejected reason=too_large\n\Z")
                self.assertEqual(said.getvalue(), "")

    # What a code may carry and the command line does not print, with the reason.
    WITHHELD = {"position_unsatisfied": {"position", "reached"},                 # opaque tokens (§4.3)
                "preview_changed": {"fresh_preview"},                            # items and a confirmation token
                "restore_incomplete": {"restore_id", "step", "reason", "recovery", "cause", "sqlstate"},
                "recovery_log_unavailable": {"reason", "copy", "detail"}}        # both: ``restore_diagnostic``

    def test_every_field_of_every_refusal_is_printed_or_withheld_on_purpose(self):
        seen = {}
        for path in Path(upms.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if (isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) == "UpmsError"
                        and node.args and isinstance(node.args[0], ast.Constant)):
                    seen.setdefault(node.args[0].value, set()).update(k.arg for k in node.keywords if k.arg is not None)
        self.assertGreater(len(seen), 25)
        for code, names in sorted(seen.items()):
            known = {*errors._REFUSAL_FIELDS.get(code, ()), *errors._DELIVERY_FIELDS, *self.WITHHELD.get(code, ())}
            self.assertLessEqual(names, known, code)

    def test_a_refusal_prints_codes_numbers_and_identities_only(self):
        identity, text = new_id(), "a sentence of someone's memory"
        for error, line in (
                (UpmsError("never_store_match", category="api_key", text=text), "never_store_match category=api_key"),
                (UpmsError("escalation_required", estimate={"engine_ms": 4000, "content_ref": 80}, approval_ref=identity),
                 f"escalation_required estimate=engine_ms:4000,content_ref:80 approval_ref={identity}"),
                (UpmsError("archive_failed", reason="ownership_unproven", names=["a-1", "a-2"], outcomes=[{"x": 1}]),
                 "archive_failed reason=ownership_unproven names=a-1,a-2"),
                (UpmsError("payload_unavailable", reason="kms", pending=True, request_id=identity),
                 f"payload_unavailable reason=kms pending=True request_id={identity}"),
                (UpmsError("plan_invalid", reason=text), "plan_invalid"),
                (UpmsError("plan_invalid", reason="argument", detail="two\nlines"), "plan_invalid reason=argument"),
                (UpmsError("position_unsatisfied", position="opaque", reached="opaque"), "position_unsatisfied"),
                (UpmsError("preview_changed", fresh_preview={"confirmation_token": "opaque"}), "preview_changed"),
                (UpmsError("recovery_log_unavailable", reason="log_conflict", copy="local", pending=True,
                           request_id=identity),
                 f"recovery_log_unavailable copy=local reason=log_conflict pending=True request_id={identity}"),
                (UpmsError("restore_incomplete", restore_id=identity, cause="log"),
                 f"restore_incomplete restore_id={identity} cause=log"),
                ({"error": "abandoned"}, "abandoned"),
                ({"error": text}, "no reason given"), ({}, "no reason given")):
            with self.subTest(line=line):
                self.assertEqual(errors.refusal(error), line)
