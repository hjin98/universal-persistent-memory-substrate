"""W-75 to W-77 (Amendment 16): what a record that the reader may not see changes in an answer, the status that
a reader sees, and the one notice."""
from __future__ import annotations

import contextlib
import json
import re
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextvars import Context
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

import psycopg

from upms import authz, coordination, deletion, delivery, embedding, label_index, overview, reads, refsize, release, search, tokens
from upms.ids import new_id

from . import test_overview
from .test_increment11a_db import word
from .test_session_capture import NONE

STATUS = "A status change or conflict that you cannot read may also exist."
CHECKPOINT = "a newer checkpoint that you cannot read may exist."
BOTH = CHECKPOINT + " " + STATUS
INCOMPLETE = {"error": "position_unsatisfied", "reason": "incomplete"}
OPAQUE = ("watermark", "consistency_token", "continuation_token", "checkpoint_watermark", "release_record_ref",
          "source_continuation_token", "snapshot_token", "as_of", "eligible_at", "sizes")


def plain(value):
    """The value without its opaque and random parts. Whether each is there stays."""
    if isinstance(value, dict):
        return {k: v is not None if k in OPAQUE else plain(v) for k, v in value.items()}
    return [plain(v) for v in value] if isinstance(value, list) else value


class Hidden(test_overview.Amendment10):
    VIEWS = (("get_overview", {"level": "L0"}), ("get_overview", {"level": "L1"}), ("get_context", {}))

    def setUp(self):
        super().setUp()
        self.inst.delivery.initial_allowance = 10_000_000
        self.owner = self.connection("cli")

    def embargo(self, revision):
        self.assertEqual(self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=revision,
                                 tag="embargo")["outcome"], "committed")

    def create(self, conn=None, choice=None, *, restriction_tags=(), **fields):
        """A tag needs the owner's yes, so it is set after the record (D4 §7.1, W-111)."""
        made = super().create(conn, choice, **fields)
        if restriction_tags:
            self.embargo(made["revision_id"])
        return made

    def close_record(self, revision, to_status="fulfilled", conn=None, *, restriction_tags=(), **fields):
        env = super().close_record(revision, to_status, conn, **fields)
        if restriction_tags:
            self.embargo(env["result"]["revision_id"])
        return env

    def bulk(self, commits, each=1, tags=(), visible=0):
        """Commits of ``each`` controls with these tags, the first ``visible`` of them without."""
        made = []

        def write(txn):
            refs = [new_id() for _ in range(each)]
            for n, ref in enumerate(refs):
                txn.insert("record", {"revision_id": ref, "logical_id": ref, "kind": "control", "schema_version": 1,
                                      "source_classes": ["A"], "home_scope": self.ids["scope"],
                                      "owner": self.ids["owner"], "restriction_tags": [] if n < visible else list(tags)})
                txn.insert("control", {"revision_id": ref, "control_kind": "scope_config",
                                       "target_refs": [self.ids["scope"]], "state": "applied"})
            txn.advance_epoch(self.ids["scope"])
            txn.outbox("scope_reconfigured", refs)
            made.extend(refs)
        for _ in range(commits):
            self.inst.committer.internal(write)
        return made

    def caught_up(self):
        while self.inst.projection.run():
            pass

    def views(self, views=None):
        """All pages of each view, without what is opaque."""
        seen = []
        for operation, args in views or self.VIEWS:
            lines, first, _ = self.walk(operation=operation, **args)
            keep = ("stale", "partial", "earlier_changes", "total", "coverage", "notice", "as_of", "consistency_token")
            seen.append((plain(lines), plain({k: first[k] for k in keep if k in first})))
        return seen

    def ask(self, operation="get_overview", conn=None, **args):
        out = self.send(conn or self.mcp, operation, **args)
        return self.envelope(out), out["result"] and json.loads(out["result"]), out["content"]


class Commits(Hidden):
    def test_W75_only_commits_with_an_eligible_change_count(self):
        self.save("a task")
        self.bulk(1)
        self.caught_up()
        with mock.patch.object(overview, "SCAN_COMMITS", 3):
            self.bulk(1)
            self.bulk(1, each=3)                                    # several changes, one commit
            self.bulk(1, each=2, tags=["embargo"], visible=1)       # a mixed one
            before = self.views()
            self.assertTrue(all(not marks["stale"] for _, marks in before))
            hidden = self.bulk(5, tags=["embargo"])
            hidden += [self.create(restriction_tags=["embargo"])["revision_id"], self.direct("hidden")]
            self.embargo(hidden[-1])
            closed = self.create()["revision_id"]                   # an eligible commit: over the limit
            after = self.views()
            self.assertTrue(all(marks["stale"] and marks["partial"] and not marks["as_of"]
                                and not marks["consistency_token"] for _, marks in after))
            self.embargo(closed)
            self.assertEqual(self.views(), before)
            self.assertFalse(any(ref in json.dumps(before) for ref in hidden))
            self.assertEqual(self.revise(session=self.session().session_id, read=True)["result"]["outcome"], "committed")
            self.assertEqual(self.views(), before)                  # the grant of another session
            self.assertEqual(self.revise(session=self.mcp.session_id, read=True)["result"]["outcome"], "committed")
            self.assertTrue(all(marks["stale"] for _, marks in self.views()))
        self.caught_up()
        self.assertTrue(all(not marks["stale"] for _, marks in self.views()))


class Checks(Hidden):
    def test_W75_the_checks_of_a_build_end_at_10000(self):
        """The product's own cap, with time held. The changes are counted here from the store, not by the product."""
        self.caught_up()
        self.assertEqual(overview.SCAN_CHECKS, 10_000)

        def changes():
            (records, grants), = self.sql(
                "SELECT (SELECT count(*) FROM canonical.outbox o JOIN canonical.record r ON r.commit_position ="
                " o.commit_position AND r.kind <> 'release' AND r.home_scope = %s AND (o.refs ? r.revision_id"
                " OR r.kind = 'control')), (SELECT count(*) FROM canonical.outbox WHERE event_kind = 'session_grant_revised')",
                (self.ids["scope"],))
            return records + grants
        self.bulk(1001, each=2, tags=["embargo"])           # more physical commits than the cap on commits
        self.bulk(2, each=3000, tags=["embargo"])
        self.bulk(1, each=9_999 - changes())
        for count, whole in ((9_999, True), (10_000, True), (10_001, False)):
            with self.subTest(checks=count):
                self.assertEqual(changes(), count)
                batches, judge = [], authz.readable_revisions
                fetched, real = [], (psycopg.ServerCursor.fetchmany, psycopg.ServerCursor.fetchall)

                def fetchmany(cursor, *args):
                    rows = real[0](cursor, *args)
                    fetched.append(len(rows))
                    return rows

                def fetchall(cursor):
                    rows = real[1](cursor)
                    fetched.append(len(rows))
                    return rows

                def judged(conn, caller, refs, *unknown):
                    if unknown:                             # the release asks about its own records without it
                        batches.append(len(refs))
                    return judge(conn, caller, refs)
                with mock.patch.object(authz, "readable_revisions", side_effect=judged), \
                        mock.patch.object(psycopg.ServerCursor, "fetchmany", fetchmany), \
                        mock.patch.object(psycopg.ServerCursor, "fetchall", fetchall), \
                        mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: 0.0)):
                    envelope, page, text = self.ask(level="L1", detail="index")
                self.assertIsNone(envelope["error"])
                self.assertEqual((page["stale"], page["partial"], page["as_of"] is None), (not whole,) * 3)
                self.assertEqual("As of: null" in text, not whole)
                self.assertLessEqual(sum(batches), 10_000)
                self.assertLessEqual(max(batches), overview.CHANGE_BATCH)
                self.assertLessEqual(max(fetched), overview.CHANGE_BATCH)       # at the store, before any judging
                if not whole:
                    self.assertLessEqual(sum(fetched), 10_000 + overview.CHANGE_BATCH)
                if not whole:
                    self.assertIsNone(page["earlier_changes"])
                    self.assertIn("Earlier changes: not counted.", text)
            self.bulk(1, tags=["embargo"])


class EarlierCount(Hidden):
    def test_W50_only_the_earlier_count_is_cut(self):
        old = self.direct("an old change")
        self.sql("UPDATE canonical.outbox SET committed_at = now() - interval '10 days' WHERE refs ? %s", (old,))
        self.direct("a recent change")
        whole = self.ask(detail="index")[1]
        self.assertEqual(whole["earlier_changes"], 1)
        self.save("a task", self.session())                         # by the same person: the reader's start
        self.assertEqual(self.ask(detail="index")[1]["earlier_changes"], None)
        self.assertFalse(self.ask(detail="index")[1]["stale"])
        (start,), = self.sql("SELECT revision_id FROM canonical.event WHERE channel = 'task_checkpoint'")
        self.embargo(start)
        self.caught_up()                # so that the catch-up is not what the cap ends
        changes = overview.Projection.changes
        for cap in (overview.ScanExpired, overview.ChecksSpent):
            def cut(state, upto, *args, **kwargs):
                for group in changes(state, upto, *args, **kwargs):
                    if (datetime.now(timezone.utc) - group[1]).days > 7:
                        raise cap()
                    yield group
            with self.subTest(cap=cap.__name__), mock.patch.object(overview.Projection, "changes", cut):
                _, page, text = self.ask(detail="index")
                self.assertEqual((page["earlier_changes"], page["stale"], page["partial"], page["as_of"],
                                  page["consistency_token"]), (None, True, True, None, None))
                for said in ("Earlier changes: not counted.", "As of: null", "Overview stale and partial."):
                    self.assertIn(said, text)


class Tokens(unittest.TestCase):
    def test_W75_a_changed_position_moves_no_token_size(self):
        """The bytes of an opaque token do not tell how far it stands. Its sealed text still varies (R-36)."""
        for kind, extra in (("watermark", None), ("snapshot", None), ("continuation", {"n": 8, "f": "0" * 64})):
            sizes = {len(tokens.issue(b"k" * 32, kind=kind, tenant="tenant", principal="principal", scopes=[new_id()],
                                      position=position, extra=extra, compact=True,
                                      bind="session" if kind == "continuation" else None,
                                      plan="plan" if kind == "continuation" else None))
                     for position in (1, 999, 1_000_000, 10 ** 12)}
            with self.subTest(kind=kind):
                self.assertEqual(len(sizes), 1)


class Refusals(Hidden):
    def caps(self):
        def expire(*_args, **_kwargs):
            raise overview.ScanExpired()

        @contextlib.contextmanager
        def at_release():
            commit, changes = release.commit, overview.Projection.changes

            def during(*args, **kwargs):
                self.bulk(1, tags=["embargo"])
                return commit(*args, **kwargs)

            def expires(state, upto, projected=0, after=0):
                if after:
                    raise overview.ScanExpired()
                yield from changes(state, upto, projected, after)

            with mock.patch.object(release, "commit", during), \
                    mock.patch.object(overview.Projection, "changes", expires), \
                    mock.patch.object(delivery, "MAX_REASSEMBLY", 1):
                yield

        return {"commits": lambda: mock.patch.object(overview, "SCAN_COMMITS", 0),
                "checks": lambda: mock.patch.object(overview, "SCAN_CHECKS", 1),
                "time": lambda: mock.patch.object(overview, "pack", side_effect=expire), "release": at_release}

    def test_W75_one_refusal_for_every_cap_and_the_same_call_goes_on(self):
        self.caught_up()
        for n in range(14):
            self.note(text=f"Synthetic event {n}")
        sources = [self.create(value=f"entry {n}", key="shared label", choice=choice)["key_id"]
                   for n, choice in ((0, None),)]
        for n in range(17):
            self.create(value=f"entry {n + 1}", key="shared label", choice={"reuse": sources[0]})
        for operation, args in self.VIEWS:
            args = {**args, "detail": "index"}
            page, walk, token = None, None, None
            while walk is None:
                _, page, _ = self.ask(operation, **args, **({"continuation_token": token} if token else {}))
                walk = next((line["source_continuation_token"] for line in page["lines"]
                             if "source_continuation_token" in line), None)
                first, token = token or page["continuation_token"], page["continuation_token"]
                self.assertTrue(walk or token)
            for place, pending in (("ordinary", first), ("source", walk)):
                said = []
                for name, cap in self.caps().items():
                    with self.subTest(operation=operation, place=place, cap=name), cap():
                        out = self.send(self.mcp, operation, **args, continuation_token=pending)
                        envelope = self.envelope(out)
                        self.assertEqual(envelope["error"], INCOMPLETE)
                        self.assertEqual((out["result"], out["content"], envelope["next_calls"]), (None, None, []))
                        self.assertNotIn(pending, out["envelope"])
                        said.append({k: v for k, v in envelope.items()
                                     if k not in ("release_record_ref", "sizes", "bounds")})
                self.assertEqual(said[1:], said[:-1])
                envelope, later, _ = self.ask(operation, **args, continuation_token=pending)
                self.assertIsNone(envelope["error"])
                self.assertTrue(later.get("lines") or later.get("sources"))


class Clock(Hidden):
    def test_W75_a_wait_for_the_release_right_is_no_part_of_the_build(self):
        record = self.create()["revision_id"]
        for operation, args in (*self.VIEWS, ("expand", {"revision": record})):
            tick, hold = [0.0], release.hold

            def waited(*args, **kwargs):
                held = hold(*args, **kwargs)
                tick[0] += 1.0
                return held
            with self.subTest(operation=operation, args=args), \
                    mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                    mock.patch.object(release, "hold", side_effect=waited):
                envelope, page, _ = self.ask(operation, **args)
                self.assertIsNone(envelope["error"])
                self.assertTrue(page["lines"] and not page["stale"])


class AtRelease(Hidden):
    def during(self, act, operation, **args):
        """An answer and the number of its builds, with ``act`` once before each of its releases."""
        real, assemble = release.commit, overview.assemble
        acts = [act] if callable(act) else list(act)

        def commit(*positional, **named):
            if acts:
                acts.pop(0)()
            return real(*positional, **named)
        with mock.patch.object(release, "commit", side_effect=commit), \
                mock.patch.object(overview, "assemble", side_effect=assemble) as built:
            out = self.ask(operation, **args)
        self.assertFalse(acts)
        return out, built.call_count

    def test_p61b_cut_retry_counts_only_its_own_hidden_judgments(self):
        self.caught_up()
        before = self.ok(self.owner, "status")["overview_cutoffs"]
        clock, changes = [0.0], overview.Projection.changes

        def finish_late(state, upto, projected=0, after=0):
            yield from changes(state, upto, projected, after)
            if after:
                self.assertTrue(state.conn.judged_hidden)
                clock[0] = 1.0

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(overview.Projection, "changes", finish_late):
            (envelope, page, _), builds = self.during(lambda: self.bulk(1, tags=["embargo"]), "get_overview")
        self.assertIsNone(envelope["error"])
        self.assertTrue(page["stale"])
        self.assertEqual(builds, 1)               # the retry never reaches assembly
        after = self.ok(self.owner, "status")["overview_cutoffs"]
        self.assertEqual((after["work"] - before["work"], after["time"] - before["time"]), (0, 1))

    def test_p61b_last_release_cut_returns_a_fresh_partial_page(self):
        """The page keeps the rows that it had, except one that is withdrawn before the cut reply goes out."""
        from .test_deletion import DeletionFixture

        for tags, detail, last, withdrawn in (([], "index", True, False), (["embargo"], "index", True, False),
                                              (["embargo"], "excerpt", False, False), ([], "index", False, "tag"),
                                              ([], "index", False, "suppression"), ([], "index", False, "deletion"),
                                              ([], "index", False, "first-right")):
            with self.subTest(hidden=bool(tags), detail=detail, last=last, withdrawn=withdrawn):
                if tags and detail == "index":
                    self.save("A task with a known start")
                target = self.create(kind="commitment")["revision_id"]
                kept = {target, self.create(kind="blocker")["revision_id"]}
                self.caught_up()
                _, original, _ = self.ask("get_overview", level="L1", detail=detail)
                if tags and detail == "index":
                    self.assertIsNotNone(original["checkpoint_watermark"])
                clock, changes = [0.0], overview.Projection.changes
                cuts, cut = [], overview.Projection.cut
                pending = []

                def projected_cut(state, snapshot):
                    position, stale = cut(state, snapshot)
                    cuts.append(position)
                    return position, stale

                def finish_late(state, upto, projected=0, after=0):
                    for row in changes(state, upto, projected, after):
                        if upto == 2**63 - 1:           # the check at release
                            clock[0] = 1.0
                        yield row
                    if upto == 2**63 - 1:
                        clock[0] = 1.0

                def restrict():
                    if withdrawn in ("tag", "first-right"):
                        self.embargo(target)
                    elif withdrawn == "suppression":
                        self.ok(self.owner, "suppress", request_id=new_id(), target_revision=target)
                    else:
                        token, _, _ = DeletionFixture.preview(self, [target], self.owner)
                        request = new_id()
                        reply = self.call(self.owner, "delete_confirm", confirmation_token=token, request_id=request)
                        # The restriction stands at commit. Confirmation waits for this registered reader.
                        self.assertEqual(reply.get("error"), "barrier_deadline_failed")
                        pending.append((token, request))

                def late_restriction():
                    clock[0] = 1.0
                    restrict()

                actions = [late_restriction] if withdrawn == "first-right" else [lambda: self.bulk(1, tags=tags)]
                if withdrawn and withdrawn != "first-right":
                    actions.append(restrict)
                with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                        mock.patch.object(overview.Projection, "changes", finish_late), \
                        mock.patch.object(overview.Projection, "cut", projected_cut), \
                        mock.patch.object(delivery, "MAX_REASSEMBLY", 1 if last else 4):
                    (env, page, _), builds = self.during(actions, "get_overview", level="L1", detail=detail)
                self.assertIsNone(env["error"])
                self.assertEqual((page["stale"], page["partial"], page["as_of"], page["consistency_token"]),
                                 (True, True, None, None))
                self.assertEqual(kept & {line.get("revision_id") for line in page["lines"]},
                                 kept - {target} if withdrawn else kept)
                self.assertIsNotNone(page["watermark"])
                def position(kind, value):
                    return tokens.verify(self.inst.server_key, value, kind=kind, tenant=self.tenant,
                                         principal=self.ids["owner"]).position

                self.assertEqual([position("watermark", page["watermark"])], cuts)
                if original["checkpoint_watermark"] is not None:
                    self.assertIsNotNone(page["checkpoint_watermark"])
                    self.assertEqual(position("watermark", page["checkpoint_watermark"]),
                                     position("watermark", original["checkpoint_watermark"]))
                if not withdrawn:
                    self.assertEqual((page["total"], page["earlier_changes"]),
                                     (original["total"], original["earlier_changes"]))
                self.assertTrue(all(line["stale"] and line["partial"] for line in page["lines"]))
                self.assertIsNone(page["continuation_token"])
                self.assertEqual((env["next_calls"], builds), ([], 1))
                self.assertEqual(self.release_row(env["release_record_ref"])[0], "content")
                for token, request in pending:
                    reply = DeletionFixture.confirm(self, token, self.owner, request=request)
                    self.assertIsNone(self.envelope(reply)["error"])

    def test_p69r_compact_release_does_not_repack_for_a_hidden_commit(self):
        self.create()
        self.caught_up()
        clock = [0.0]

        def late():
            self.bulk(1)
            clock[0] = 1.0

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(overview, "partial_page", wraps=overview.partial_page) as packed:
            (env, page, _), builds = self.during([late, lambda: self.bulk(1, tags=["embargo"])],
                                                  "get_overview", level="L1", detail="excerpt")
        self.assertIsNone(env["error"])
        self.assertTrue(page["partial"])
        self.assertEqual((packed.call_count, builds), (1, 1))

    def test_p69r_unfitting_release_cut_offers_the_index_call(self):
        self.create()
        self.caught_up()
        clock = [0.0]
        real = overview.partial_page

        def late():
            self.bulk(1)
            clock[0] = 1.0

        def no_room(lines, total, view, level, operation, release_id, bound, sizer, **kwargs):
            return real(lines, total, view, level, operation, release_id, 0, sizer, **kwargs)

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(overview, "partial_page", side_effect=no_room):
            (env, page, _), builds = self.during(late, "get_overview", level="L1", detail="excerpt")
        self.assertEqual((env["error"], env["status"], page, builds), (None, "budget_limited", None, 1))
        self.assertEqual(len(env["next_calls"]), 1)
        call, = env["next_calls"]
        self.assertEqual((call["tool"], call["args"]), ("upms_get_overview", {"level": "L1", "detail": "index"}))
        follow, result, _ = self.ask(call["tool"].removeprefix("upms_"), **call["args"])
        self.assertIsNone(follow["error"])
        self.assertTrue(result["lines"])

    def cut_without_rows(self, env, page):
        """D4 §11.3: "Use the same public outcome for all caps", "The bounded incomplete reply … may finish after the
        projection cutoff." The keys' time ended after that cutoff, so nothing that was opened is there (§15)."""
        self.assertIsNone(env["error"])
        self.assertEqual((page["lines"], page["continuation_token"], page["stale"], page["partial"]),
                         ([], None, True, True))

    def test_p69r_release_checks_the_key_clock_after_compacting(self):
        self.create()
        self.caught_up()
        clock = [0.0]
        keys = self.inst.committer.key_cache
        elapsed = keys.clock()

        def late():
            self.bulk(1)
            clock[0] = 1.0

        def expired():
            clock[0] = 61.0

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(keys, "clock", lambda: elapsed + clock[0]):
            (env, page, _), builds = self.during([late, expired], "get_overview", level="L1")
        self.cut_without_rows(env, page)
        self.assertEqual(builds, 1)

    def test_p69_W75_an_expired_projection_cannot_be_repacked(self):
        self.create()
        self.caught_up()
        clock = [0.0]
        keys = self.inst.committer.key_cache
        elapsed = keys.clock()
        real = release.hold
        calls = []

        def hold(*args, **kwargs):
            calls.append(None)
            if len(calls) == 2:
                clock[0] = 61.0
            return real(*args, **kwargs)

        def change():
            self.bulk(1)
            clock[0] = 1.0

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(keys, "clock", lambda: elapsed + clock[0]), \
                mock.patch.object(release, "hold", side_effect=hold), \
                mock.patch.object(overview, "partial_page", wraps=overview.partial_page) as packed:
            (env, page, _), builds = self.during(change, "get_overview", level="L1", detail="excerpt")
        self.assertEqual(builds, 1)
        self.assertEqual(len(calls), 3)                 # the third holds the right of the reply without rows
        self.assertFalse([call for call in packed.call_args_list if call.args[0]])
        self.cut_without_rows(env, page)

    @mock.patch.dict(overview.LEVEL_LIMITS, {"L0": 90_000, "L1": 90_000})        # every page holds all its rows
    def test_W75_only_a_change_that_matters_builds_the_page_again(self):
        self.save("a task")
        shown = self.create()["revision_id"]
        aside = self.direct("hidden")
        self.embargo(aside)
        peer, grants = self.session().session_id, [2, 1, 0]

        def note():
            self.bulk(1, tags=["embargo"])

        def grant():
            self.assertEqual(self.revise(session=peer, current=grants.pop(), read=True)["result"]["outcome"],
                             "committed")

        def control():
            self.assertEqual(self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=aside,
                                     tag="other" + new_id()[:8])["outcome"], "committed")
        for operation, args in self.VIEWS:
            args = {**args, "detail": "index"}
            envelope, before, _ = self.ask(operation, **args)
            # A page far from its bound: the size of a random token may move a page boundary (R-36).
            self.assertLess(envelope["sizes"]["content_ref"], envelope["bounds"]["class_limit"] - 100)
            self.assertEqual(before["remaining"], 0)
            before = plain(before)
            for name, act in {"ordinary": note, "barrier": control, "again": [control, control, note]}.items():
                with self.subTest(operation=operation, args=args, act=name):
                    (envelope, page, _), builds = self.during(act, operation, **args)
                    self.assertIsNone(envelope["error"])
                    self.assertEqual((builds, plain(page)), (1, before))
            with self.subTest(operation=operation, args=args, act="grant"):
                self.assertEqual(self.during(grant, operation, **args)[1], 1)
            with self.subTest(operation=operation, args=args, act="visible"):
                (envelope, page, _), builds = self.during(lambda: self.direct("a visible change"), operation, **args)
                self.assertEqual((envelope["error"], builds), (None, 2))
        (envelope, page, text), builds = self.during(lambda: self.embargo(shown), "get_overview", level="L0")
        self.assertEqual(builds, 2)
        self.assertNotIn(shown, json.dumps(page) + text)

    @mock.patch.dict(overview.LEVEL_LIMITS, {"L0": 90_000, "L1": 90_000})        # every page holds all its rows
    def test_p72s_only_a_removal_of_what_a_page_used_builds_it_again(self):
        """D4 §15 (Amendment 21): after a removal a new use of a key that it withdrew needs a fresh unwrap and a fresh
        opening, also where the page does not name the removed record. A removal of nothing that the page used leaves
        it (§11.3, Amendment 16). Only the excerpts have event lines, which the scope's shared hub key opens."""
        self.save("a task")
        self.create()
        text = "An event with a line."
        self.ok(self.owner, "capture_direct", request_id=new_id(), text=text, input_modes=[[0, len(text), "A"]])
        self.caught_up()
        scope, unwrap, unwrapped = self.ids["scope"], self.inst.kms.unwrap, []
        hub, = self.sql("SELECT key_id FROM canonical.key_inventory WHERE key_kind = 'scope_hub' AND subject_ref = %s"
                        " AND state = 'live'", (scope,))[0]

        def observed(wrapper, wrapped, context):
            unwrapped.append(hub.encode() in context)
            return unwrap(wrapper, wrapped, context)

        def removal():
            with ThreadPoolExecutor(1) as pool:                      # a request of its own
                pool.submit(self.inst.committer.internal, lambda txn: deletion.fence_removal(
                    txn, {scope}, self.ids["owner"], [aside])).result(20)
            unwrapped.clear()

        for operation, args in self.VIEWS:
            for detail, expected in (("index", 1), ("excerpt", 2)):
                args = {**args, "detail": detail}
                with self.subTest(operation=operation, args=args), mock.patch.object(self.inst.kms, "unwrap", observed):
                    aside = self.direct("hidden")
                    self.embargo(aside)
                    self.caught_up()
                    before = plain(self.ask(operation, **args)[1])
                    self.assertEqual(before["remaining"], 0)    # near its bound, a page's tokens decide its last row
                    (envelope, page, _), builds = self.during(removal, operation, **args)
                    self.assertEqual((envelope["error"], builds, plain(page)), (None, expected, before))
                    self.assertEqual(any(unwrapped), expected == 2, "a surviving line needs its key anew")

    @mock.patch.dict(overview.LEVEL_LIMITS, {"L1": 90_000})                    # every page holds all its rows
    def test_p78_a_cut_page_has_nothing_that_a_withdrawn_key_opened(self):
        """D4 §15 (Amendment 21): after a removal a new use needs a fresh opening, and a cut page has no time for one
        (§11.3). It is one of the index layer, whatever was asked: its rows say what an index page says, which opens
        nothing with the key that the scope shares, and no word of a text. So the removal takes no row from it."""
        self.create()
        text = "An event with a line."
        self.ok(self.owner, "capture_direct", request_id=new_id(), text=text, input_modes=[[0, len(text), "A"]])
        aside = self.direct("hidden")
        self.embargo(aside)
        self.caught_up()
        scope, unwrap, unwrapped, clock = self.ids["scope"], self.inst.kms.unwrap, [], [0.0]

        def observed(wrapper, wrapped, context):
            unwrapped.append(context)
            return unwrap(wrapper, wrapped, context)

        def late():
            with ThreadPoolExecutor(1) as pool:
                pool.submit(self.inst.committer.internal, lambda txn: deletion.fence_removal(
                    txn, {scope}, self.ids["owner"], [aside])).result(20)
            clock[0] = 1.0

        def rows(page):
            return [{k: v for k, v in line.items() if k not in ("stale", "partial", "source_continuation_token")}
                    for line in page["lines"]]

        self.assertIn(text, json.dumps(self.ask("get_overview", level="L1", detail="excerpt")[1]))
        self.inst.committer.key_cache.drop_subject(scope)
        with mock.patch.object(self.inst.kms, "unwrap", observed):
            index = self.ask("get_overview", level="L1", detail="index")[1]
            self.assertFalse([context for context in unwrapped if scope.encode() in context.split(b"|")])
            with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])):
                (envelope, page, reply), builds = self.during(late, "get_overview", level="L1", detail="excerpt")
        self.assertEqual((envelope["error"], builds, page["stale"], page["partial"]), (None, 1, True, True))
        self.assertIn("Recent event", {line["title"] for line in page["lines"]})
        self.assertEqual(rows(page), rows(index))
        self.assertNotIn(text, json.dumps([page, reply], default=str))

    def test_W75_a_second_build_has_what_the_first_left(self):
        """One change more than the checks of the first build: enough for one build, not for two."""
        self.bulk(20)
        for cap, stale in ((500, False), (70, True)):
            with self.subTest(cap=cap), mock.patch.object(overview, "SCAN_CHECKS", cap):
                (envelope, page, _), _ = self.during(lambda: self.bulk(20), "get_overview", level="L0", detail="index")
                self.assertIsNone(envelope["error"])
                self.assertEqual(page["stale"], stale)
                self.assertFalse(self.ask(level="L0", detail="index")[1]["stale"])      # one build is within it

    def test_W75_a_cut_second_build_excludes_the_hidden_work_of_the_first(self):
        self.caught_up()
        self.bulk(2, tags=["embargo"])
        real, builds = overview.Projection.cut, []

        def cut(state, *args):
            builds.append(1)
            if len(builds) > 1:
                raise overview.ScanExpired()
            return real(state, *args)
        with mock.patch.object(overview.Projection, "cut", cut):
            (envelope, page, _), _ = self.during(lambda: self.direct("a visible change"), "get_overview", level="L0")
        self.assertEqual((envelope["error"], page["stale"], len(builds)), (None, True, 2))
        self.assertEqual(self.ok(self.owner, "status")["overview_cutoffs"], {"work": 0, "time": 0})

    def test_W75_a_tag_on_an_act_that_the_view_used_builds_it_again(self):
        record = self.create()["revision_id"]
        act = self.close_record(record)["result"]["revision_id"]
        (_, page, _), builds = self.during(lambda: self.embargo(act), "get_overview", level="L0")
        self.assertEqual(builds, 2)
        self.assertIn(record, [line.get("revision_id") for line in page["lines"]])

    def test_p61_W75_commit_cut_keeps_a_fitting_row_and_still_rechecks(self):
        keep = self.create()["revision_id"]
        withdraw = self.create()["revision_id"]
        self.caught_up()
        self.bulk(1)
        with mock.patch.object(overview, "SCAN_COMMITS", 0):
            (env, page, _), builds = self.during(lambda: self.embargo(withdraw), "get_overview",
                                                  level="L1", detail="index")
        self.assertIsNone(env["error"])
        self.assertEqual(builds, 2)
        self.assertIsNotNone(page)
        self.assertEqual((page["stale"], page["partial"], page["as_of"], page["consistency_token"]),
                         (True, True, None, None))
        self.assertTrue(all(line["stale"] and line["partial"] for line in page["lines"]))
        shown = {line.get("revision_id") for line in page["lines"] if line["title"] == "Coordination"}
        self.assertEqual(shown & {keep, withdraw}, {keep})



class ChangedAfterACut(Hidden):
    def test_W75_changed_rows_after_a_cut_first_page_are_told_as_changed(self):
        """§11.3: the same call would never succeed, so "incomplete" would send the caller round for ever."""
        records = [self.create()["revision_id"] for _ in range(24)]
        self.caught_up()
        self.bulk(1)
        for operation, args in (("get_overview", {"level": "L1", "detail": "index"}), ("get_context", {"detail": "index"})):
            with self.subTest(operation=operation), mock.patch.object(overview, "SCAN_COMMITS", 0):
                _, page, _ = self.ask(operation, **args)
                token = page["continuation_token"]
                self.assertTrue(page["stale"] and token)
                envelope, _, _ = self.ask(operation, **args, continuation_token=token)
                self.assertIsNone(envelope["error"])
                self.embargo(records.pop())
                envelope, later, _ = self.ask(operation, **args, continuation_token=token)
                self.assertIsNone(later)
                self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "hub_projection_changed"})

    def test_W75_cut_context_compares_hub_and_hits_separately(self):
        hub_only = self.create()["revision_id"]
        hits = []
        for n in range(24):
            revision = self.direct(f"synthetic hit {n}")
            row = {"revision_ref": revision, "source_classes": ["R"],
                   "attribution": {"channel": "cli", "witness": "owner"}}
            hits.append((row, row, [revision]))
        self.caught_up()
        self.bulk(1)
        args = {"task_ref": "P113 context", "detail": "index"}
        with mock.patch.object(overview, "SCAN_COMMITS", 0), mock.patch.object(search, "context_hits") as retrieve:
            retrieve.return_value = hits, {"status": "complete"}, None
            envelope, first, _ = self.ask("get_context", **args)
            self.assertIsNone(envelope["error"])
            self.assertTrue(first["stale"])
            token = first["continuation_token"]
            shown = first["retrieval"]["returned"]
            self.assertTrue(token and 0 < shown < len(hits))
            for hub_changed in (False, True):
                if hub_changed:
                    self.embargo(hub_only)
                for name, rows in (("same", hits), ("shorter", hits[:shown]), ("empty", []),
                                   ("changed", [hits[1], hits[0], *hits[2:]])):
                    for capped in (False, True):
                        with self.subTest(hub_changed=hub_changed, hits=name, capped=capped):
                            coverage = ({"status": "partial", "events": ["work_budget"]} if capped
                                        else {"status": "complete"})
                            retrieve.return_value = rows, coverage, None
                            envelope, page, _ = self.ask("get_context", continuation_token=token, **args)
                            if hub_changed:
                                reason = "hub_projection_changed"
                            elif name == "same":
                                self.assertIsNone(envelope["error"])
                                self.assertTrue(page["retrieval"]["items"])
                                continue
                            else:
                                reason = "incomplete" if capped else "context_projection_changed"
                            self.assertIsNone(page)
                            self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": reason})


class CutAtRelease(Hidden):
    def test_W75_a_cut_at_release_belongs_to_the_build_that_it_ends(self):
        """F-B54-07: each build counts once, by the cap that ended it, wherever that was."""
        self.caught_up()
        self.bulk(1)
        self.bulk(1, tags=["embargo"])
        clock = [0.0]

        def visible():
            self.direct("a visible change")
            clock[0] += 1

        def hidden():
            self.bulk(1, tags=["embargo"])

        def barrier():                              # the right is lost, the page is kept and checked again
            self.embargo(self.bulk(1)[0])
            clock[0] += 1

        def spent(scan, real=overview.Scan.charge):
            if clock[0]:
                scan.checks = 0
            return real(scan)

        def nothing(state, upto, projected=0, after=0, real=overview.Projection.changes):
            yield from real(state, upto, projected, after)
            clock[0] += upto == 2**63 - 1           # the check at release found no eligible change, and is late
        found_nothing = mock.patch.object(overview.Projection, "changes", nothing)
        time = mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0]))
        still = mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: 0.0))
        late_safety = mock.patch.object(overview.Projection, "untouched", side_effect=overview.ScanExpired)
        last = mock.patch.object(delivery, "MAX_REASSEMBLY", 1)
        work = mock.patch.object(overview.Projection, "prefetch", lambda state, revisions: None)
        views = {"level": "L1", "detail": "index"}
        for _ in range(4):
            self.create()
        self.caught_up()
        self.bulk(1, tags=["embargo"])
        room = Notices.smallest(self, "get_overview", **views)[0] + 40       # IDs differ in size from page to page
        for name, act, patches, error, counts, *args in (
                ("time, nothing found, the notice alone", hidden, (time, last, found_nothing), None, (0, 1),
                 {**views, "max_content": room}),
                ("time, nothing found, a later page", hidden, (time, last, found_nothing), INCOMPLETE, (0, 1),
                 views),
                ("time, the last build", visible, (time, last), None, (0, 1)),
                ("time, and the next build has none left", visible, (time,), None, (0, 1)),
                ("time, nothing found, the last build", hidden, (time, last, found_nothing), None, (0, 1)),
                ("time, nothing found", hidden, (time, found_nothing), None, (0, 1)),
                ("time, in a kept page", barrier, (time,), None, (0, 1)),
                ("time, in a kept page, the last build", barrier,
                 (time, mock.patch.object(delivery, "MAX_REASSEMBLY", 2)), None, (0, 1)),
                ("time, in a kept later page, the last build", barrier,
                 (time, mock.patch.object(delivery, "MAX_REASSEMBLY", 2)), INCOMPLETE, (0, 1),
                 views),
                ("time, then a cleared fence", (visible, barrier), (time,), None, (0, 1)),
                ("time, then a fence on the last compact right", (visible, barrier),
                 (time, last), "release_unavailable", (0, 1)),
                ("work, the last build", visible, (still, last, work, mock.patch.object(overview.Scan, "charge", spent)),
                 None, (1, 0)),
                # A cut page runs no further projection step (D4 §11.3), so nothing can be late.
                ("the work cap had cut it before", visible, (time, last, mock.patch.object(overview, "SCAN_COMMITS", 0)),
                 None, (1, 0)),
                ("the safety check alone is late", visible, (still, late_safety), None, (0, 0)),
                ("the safety check alone is late, the last build", visible, (still, last, late_safety),
                 "release_unavailable", (0, 0))):
            with self.subTest(name), contextlib.ExitStack() as stack:
                clock[0] = 0.0
                args = args[0] if args else {"level": "L0", "detail": "index"}
                if "later page" in name:
                    token = self.ask(max_content=1000, **args)[1]["continuation_token"]
                    self.assertIsNotNone(token)
                    args = {**args, "continuation_token": token}
                before = self.ok(self.owner, "status")["overview_cutoffs"]
                for patch in patches:
                    stack.enter_context(patch)
                real, acts = release.commit, [act] if callable(act) else list(act)

                def commit(*positional, **named):
                    if acts:
                        acts.pop(0)()
                    return real(*positional, **named)
                stack.enter_context(mock.patch.object(release, "commit", side_effect=commit))
                out = self.call(self.mcp, "get_overview", **args)
                self.assertEqual(out.get("error") or self.envelope(out["result"])["error"], error)
                self.assertFalse(acts)
                if error is None and "safety check alone" not in name:
                    page = json.loads(out["result"]["result"])
                    self.assertEqual((page["stale"], page["partial"], page["as_of"], page["consistency_token"]),
                                     (True, True, None, None))
                after = self.ok(self.owner, "status")["overview_cutoffs"]
                self.assertEqual((after["work"] - before["work"], after["time"] - before["time"]), counts)
                if "nothing found, a later page" in name:       # the caller goes on with the same token
                    stack.close()
                    self.assertTrue(self.ask(**args)[1]["lines"])

    def test_p61_W75_a_late_page_is_compacted_without_a_continuation(self):
        records = {self.create(key=new_id())["revision_id"] for _ in range(8)}
        clock, fitted, real = [0.0], [], overview.pack

        def late(*args, **kwargs):
            result = real(*args, **kwargs)
            if kwargs.get("enumerated") is None:
                fitted.append(result)
                clock[0] = 1.0
            return result

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(overview, "pack", late):
            env, page, _ = self.ask(level="L1", detail="index", max_content=1300)
        self.assertTrue(fitted)
        self.assertIsNone(env["error"])
        self.assertEqual((page["stale"], page["partial"], page["as_of"], page["consistency_token"]),
                         (True, True, None, None))
        self.assertTrue(records & {row.get("revision_id") for row in page["lines"]})
        self.assertLess(page["returned"], 8)
        self.assertGreater(page["remaining"], 0)
        self.assertIsNone(page["continuation_token"])
        self.assertEqual(env["next_calls"], [])


def _judge_one_hidden(state, _revisions):
    """A hidden change was judged; the next check is charged one by one."""
    state.conn.judged_hidden.add("one")


class LateSecondBuild(Hidden):
    """A store of its own: the checkpoint that the test saves would take room in the short pages of other tests."""

    def test_W75_a_late_build_does_not_answer_for_what_an_earlier_one_judged(self):
        """The owner's numbers count a build that a cap ended after it judged a change that is hidden from the reader
        (Q3-9 (s)). The first build is given up at its release and judged one; the second is late and judged none."""
        self.caught_up()
        before = self.ok(self.owner, "status")["overview_cutoffs"]
        clock, held, hold, pack = [0.0], [], release.hold, overview.pack

        def change():
            self.bulk(1, tags=["embargo"])
            self.bulk(1)

        def projected(*args, **kwargs):
            if held:
                Context().run(self.save, "a task")      # the second build begins behind the hidden change
                self.caught_up()
            held.append(1)
            return hold(*args, **kwargs)

        def late(*args, **kwargs):
            clock[0] = len(held) - 1.0
            return pack(*args, **kwargs)

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                mock.patch.object(release, "hold", projected), mock.patch.object(overview, "pack", late):
            (envelope, page, _), builds = AtRelease.during(self, change, "get_overview")
        self.assertIsNone(envelope["error"])
        self.assertEqual((builds, page["stale"]), (2, True))
        self.assertEqual(self.ok(self.owner, "status")["overview_cutoffs"], before)


class OwnersNumbers(Hidden):
    def numbers(self, conn=None):
        return self.ok(conn or self.owner, "status").get("overview_cutoffs")

    def test_W75_the_owner_alone_sees_how_many_builds_a_cap_ended_after_hidden_work(self):
        self.caught_up()
        self.bulk(2)

        def late(*_args, **_kwargs):
            raise overview.ScanExpired()
        cuts = (("work", lambda: mock.patch.object(overview, "SCAN_COMMITS", 1)),
                ("work", lambda: mock.patch.object(overview, "SCAN_CHECKS", 1)),
                ("time", lambda: mock.patch.object(overview, "pack", side_effect=[late, late])))
        self.assertEqual(self.numbers(), {"work": 0, "time": 0})

        def cut(conn=None):
            for name, cap in cuts[:2]:
                with cap():
                    self.assertTrue(self.ask(conn=conn)[1]["stale"])
            pack, left = overview.pack, [1]

            def once(*args, **kwargs):
                if left:
                    left.pop()
                    late()
                return pack(*args, **kwargs)
            with mock.patch.object(overview, "pack", side_effect=once):
                self.assertTrue(self.ask(conn=conn)[1]["stale"])
        cut()
        self.assertEqual(self.numbers(), {"work": 0, "time": 0})      # nothing hidden was judged
        self.bulk(1, tags=["embargo"])
        cut()
        self.assertEqual(self.numbers(), {"work": 2, "time": 1})
        cut(self.owner)
        self.assertEqual(self.numbers(), {"work": 2, "time": 1})      # builds for an agent session only
        self.assertEqual(json.loads(self.call(self.mcp, "status")["result"]["envelope"])["error"]["error"], "forbidden")

    def test_W75_the_owner_misses_no_cut_build_whichever_way_it_leaves(self):
        for _ in range(4):
            self.create()
        self.caught_up()
        self.bulk(2)
        self.bulk(1, tags=["embargo"])
        views = {"level": "L1", "detail": "index"}
        _, page, _ = self.ask(max_content=1000, **views)
        token = page["continuation_token"]
        self.assertFalse(page["stale"])
        self.assertIsNotNone(token)
        with mock.patch.object(overview, "SCAN_COMMITS", 1):
            before = self.numbers()
            with mock.patch.object(self, "send", wraps=self.send) as tried:
                _, out = Notices.smallest(self, "get_overview", **views)
            envelope, page = self.envelope(out), json.loads(out["result"])
            self.assertEqual((envelope["status"], page["lines"], page["notice"]), ("budget_limited", [], BOTH))
            self.assertEqual(out["content"].count(BOTH), 1)
            after = self.numbers()
            self.assertEqual(after, {**before, "work": before["work"] + tried.call_count})
            before = after
            for name, args, error, shown in (("a page", {}, None, True), ("no content", {"max_content": 0}, None, False),
                                             ("a refusal", {"continuation_token": token}, INCOMPLETE, False)):
                with self.subTest(name):
                    envelope, page, _ = self.ask(**views, **args)
                    self.assertEqual((envelope["error"], page is not None), (error, shown))
                    after = self.numbers()
                    self.assertEqual(after, {**before, "work": before["work"] + 1})
                    before = after
            with self.subTest("the time cap ends a build that the work cap had cut"), \
                    mock.patch.object(overview, "assemble", side_effect=overview.ScanExpired):
                self.assertTrue(self.ask(**views)[1]["stale"])
                self.assertEqual(self.numbers(), {**before, "time": before["time"] + 1})
        with self.subTest("the last check is spent when the time is over"):
            clock, before = [0.0], self.numbers()

            def spent(scan):
                clock[0] = overview.SCAN_SECONDS + 1
                raise overview.ChecksSpent()
            with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                    mock.patch.object(overview.Scan, "charge", spent), \
                    mock.patch.object(overview.Projection, "prefetch", _judge_one_hidden):
                self.assertTrue(self.ask(**views)[1]["stale"])
            self.assertEqual(self.numbers(), {**before, "time": before["time"] + 1})


class Judged(Hidden):
    def test_W75_the_judgment_itself_says_that_the_work_was_hidden(self):
        """F-B58-06: no step lies between the two, and an untagged rendering of a hidden source is hidden too."""
        source = self.direct("a source")
        rendering = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0, declarations=NONE,
            edits=[{"insert_at": 0, "text": "Added words ", "link_ref": source, "basis": "context"}]))["result"]["revision_id"]
        self.caught_up()
        self.embargo(source)
        self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s", (rendering,)),
                         [([],)])
        tagged, = self.bulk(1, tags=["embargo"])
        load, usable = overview.Projection.load_sources, overview.Projection.usable
        for name, ref, single in (("a batch", tagged, False), ("one record", tagged, True),
                                  ("one rendering", rendering, True)):
            clock, seen, before = [0.0], [], OwnersNumbers.numbers(self)

            def late(state):
                if not seen and state.checked.get(ref) is False:
                    seen.append(ref)
                    clock[0] = overview.SCAN_SECONDS + 1

            def loaded(state, revisions):
                late(state)
                return load(state, revisions)

            def one(state, scopes, position, *rest):
                state.checked.clear()
                state.conn.judged_hidden = type(state.conn.judged_hidden)()
                usable(state, ref)
                late(state)
                state.conn.check()
            patch = (mock.patch.object(overview, "assemble", side_effect=one) if single else
                     mock.patch.object(overview.Projection, "load_sources", loaded))
            with self.subTest(name), patch, \
                    mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])):
                self.assertTrue(self.ask(level="L1", detail="index")[1]["stale"])
                self.assertEqual(seen, [ref])
                self.assertEqual(OwnersNumbers.numbers(self), {**before, "time": before["time"] + 1})


class HiddenClose(Hidden):
    """W-76. The second store of the evidence row is the same store after the hidden act."""

    def seen(self, record, args, offer):
        """What the agent gets of the record at every place that shows its status."""
        out = []
        for operation, view in self.VIEWS:
            lines, _, _ = self.walk(operation=operation, **view)
            out.append([plain(line) for line in lines if line["title"] == "Coordination"])
        hits, token = [], None                      # of all pages: where one ends moves with a token's own size
        while token is not None or not hits:
            _, page, _ = self.ask("get_context", task_ref=self.word, detail="index",
                                  **({"continuation_token": token} if token else {}))
            hits += [plain(item) for item in page["retrieval"]["items"]]
            token = page["continuation_token"]
        out.append(hits)
        out.append(plain(self.line(record)))
        _, page, text = self.ask("search", query_text=self.word)
        out.append([(item["revision_ref"], item["act_state"], item["conflicts"]) for item in page["items"]])
        for more in ({"request_id": new_id(), **args}, {"offer_ref": offer}):
            _, page, _ = self.ask("record_coordination", **more)
            out.append(page["key_offer"]["similar_open_records"])
        return out

    def store(self):
        label = "send the report " + new_id()
        self.word = word()              # the hits of this store alone, so that no page is cut
        record = self.create(key=label, value="due " + self.word)
        rival = self.create(key=label, value="another due " + self.word, choice={"reuse": record["key_id"]})
        args, offer = self.offer(key=label)
        return label, record["revision_id"], rival["revision_id"], args, offer

    def end(self, how, record, label, **fields):
        """The owner's act that ends the record."""
        if how == "superseded":
            args, offer = self.offer(self.owner, key=label)
            env = self.write(args, offer, {"supersede": record}, self.owner)
            if fields.get("restriction_tags"):
                self.embargo(env["result"]["revision_id"])
        else:
            env = self.close_record(record, how, self.owner, **fields)
        self.assertIsNone(env["error"])
        return env["result"]["revision_id"]

    def test_W76_a_hidden_act_changes_no_answer_and_a_visible_one_ends_the_record(self):
        for how in coordination.CLOSED:
            with self.subTest(how=how):
                label, record, rival, args, offer = self.store()
                before = self.seen(record, args, offer["offer_id"])
                self.assertTrue(all(record in json.dumps(place) for place in before))
                act = self.end(how, record, label, restriction_tags=["embargo"])
                self.assertEqual(self.seen(record, args, offer["offer_id"]), before)
                self.caught_up()
                self.assertEqual(self.seen(record, args, offer["offer_id"]), before)
                # An owner whom the tag admits sees the end.
                with mock.patch.dict(authz.TAG_SEMANTICS, embargo=lambda caller: caller.session_id is None):
                    self.assertEqual(self.line(record, self.owner)["status"], how)
                    self.assertEqual(self.line(record)["status"], "open")
                # The change follows the stored state, and the refusal says nothing of the act.
                requests = [new_id(), new_id()]
                acts, = self.sql("SELECT count(*) FROM canonical.coordination_action")
                for _ in range(2):
                    refused = [self.close_record(record, "released", request_id=requests[0]),
                               self.write(args, offer, {"supersede": record}, request_id=requests[1])]
                    self.assertEqual([env["error"] for env in refused], [{"error": "revision_conflict"}] * 2)
                    self.assertNotIn(act, json.dumps(refused))
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination_action"), [acts])
                self.close_record(rival, "withdrawn")

    def test_W76_a_readable_act_a_later_tag_and_an_act_under_a_control(self):
        label, record, _, args, offer = self.store()
        before = self.seen(record, args, offer["offer_id"])
        act = self.end("fulfilled", record, label)

        def shown():
            lines, _, _ = self.walk()
            _, page, _ = self.ask("record_coordination", offer_ref=offer["offer_id"])
            return (record in [line.get("revision_id") for line in lines if line["title"] == "Coordination"],
                    record in [row["revision_id"] for row in page["key_offer"]["similar_open_records"]])
        self.assertEqual(shown(), (False, False))
        self.assertEqual(self.line(record)["status"], "fulfilled")
        named = {"error": "revision_conflict", "current_revision": act}
        requests, successor = [new_id(), new_id()], self.offer(key=label)

        def refused():
            return [self.close_record(record, "released", request_id=requests[0])["error"],
                    self.write(*successor, {"supersede": record}, request_id=requests[1])["error"]]
        self.assertEqual(refused(), [named] * 2)
        # A readable act that is suppressed withholds the record; it does not open it again.
        self.assertIsNone(self.envelope(self.send(self.owner, "suppress", target_revision=act,
                                                  request_id=new_id()))["error"])
        self.assertEqual(shown(), (False, False))
        self.assertIsNone(self.envelope(self.send(self.owner, "lift_suppression", target_revision=act,
                                                  request_id=new_id()))["error"])
        self.embargo(act)
        self.assertEqual(refused(), [{"error": "revision_conflict"}] * 2)      # the stored detail stays back
        after = self.seen(record, args, offer["offer_id"])
        self.assertEqual(after[3:], before[3:])
        self.assertEqual(shown(), (True, True))

    def test_W76_a_deleted_act_withholds_and_a_deleted_hidden_one_does_not(self):
        for tags, stands in (([], False), (["embargo"], True)):
            label, record, _, args, offer = self.store()
            act = self.end("fulfilled", record, label, restriction_tags=tags)
            self.sql("INSERT INTO canonical.tombstone SELECT %s, %s, 1, now(), 'coordination', now(), %s",
                     (self.tenant, act, new_id()))
            lines, _, _ = self.walk()
            _, page, _ = self.ask("search", query_text=self.word)
            with self.subTest(tags=tags):
                self.assertEqual(record in [line.get("revision_id") for line in lines
                                            if line["title"] == "Coordination"], stands)
                self.assertEqual(record in [item["revision_ref"] for item in page["items"]], stands)

    def test_W76_an_offer_is_incomplete_with_and_without_the_hidden_close(self):
        label = "offer rows " + new_id()
        rows = [self.create(key=f"{label} {n}")["revision_id"] for n in range(9)]
        args = {"kind": "commitment", "key": label, "value": "offer only", "declarations": NONE}
        out = self.send(self.mcp, "record_coordination", request_id=new_id(), max_content=900, **args)
        offer = json.loads(out["result"])["key_offer"]
        released = {row["revision_id"] for row in offer["similar_open_records"]}
        target = next(row for row in rows if row not in released)
        choice = {"new": {"label": label, "language": "en"}}
        refused = {"error": "plan_invalid", "reason": "key_offer_incomplete"}
        for other in rows:
            if other not in released | {target}:
                self.assertIsNone(self.close_record(other)["error"])
        self.assertEqual(self.write(args, offer, choice)["error"], refused)
        self.assertIsNone(self.close_record(target, conn=self.owner, restriction_tags=["embargo"])["error"])
        self.assertEqual(self.write(args, offer, choice)["error"], refused)

    def test_W76_the_label_of_a_record_that_stands_open_for_a_reader_stays(self):
        kept, gone = (self.create(key=f"label {n} " + new_id()) for n in range(2))
        self.assertIsNone(self.close_record(kept["revision_id"], conn=self.owner,
                                            restriction_tags=["embargo"])["error"])
        self.assertIsNone(self.close_record(gone["revision_id"], conn=self.owner)["error"])
        self.sql("UPDATE canonical.scope_config SET eligible_processors = eligible_processors || %s::jsonb",
                 (json.dumps([embedding.PROCESSOR]),))
        with reads.read_snapshot(self.core_dsn) as conn:
            listed = {row[0] for row in conn.execute(label_index._KEYS, label_index._params(self.tenant))}
        keys = dict(self.sql("SELECT key_id, revision_id FROM canonical.key_registry_entry"))
        self.assertEqual((keys[kept["key_id"]] in listed, keys[gone["key_id"]] in listed), (True, False))

    def test_W76_a_session_without_the_right_records_the_same_conflict(self):
        said = []
        for hidden in (False, True):
            record = self.create(self.owner)["revision_id"]
            if hidden:
                self.assertIsNone(self.close_record(record, conn=self.owner, restriction_tags=["embargo"])["error"])
            env = self.close_record(record, "released")
            said.append((env["error"], env["result"]["status"], self.line(record)["status"],
                         [peer["reason"] for peer in self.line(record)["conflicts"]]))
        self.assertEqual(said, [(None, "conflict", "open", ["unauthorized_released"])] * 2)


class Notices(Hidden):
    """W-77."""

    def said(self, conn, operation, **args):
        out = self.send(conn, operation, **args)
        self.assertIsNone(self.envelope(out)["error"], out)
        parts = out["result"] or "", out["content"] or ""
        self.assertEqual([part.count(CHECKPOINT) for part in parts], [0, 0])
        return tuple(part.count(STATUS) for part in parts)

    def test_W77_the_status_sentence_stands_where_coordination_content_is(self):
        label = "the notice " + new_id()
        record = self.create(key=label, value="synthetic obligation")["revision_id"]
        event = self.direct("synthetic event text")
        checkpoint = self.save("a task")
        logical = dict(self.sql("SELECT revision_id, logical_id FROM canonical.record WHERE revision_id = ANY(%s)",
                                ([record, event],)))
        offer = {"kind": "commitment", "key": label, "value": "x", "declarations": NONE}
        empty = {**offer, "key": "zzqx " + new_id()}
        request = new_id()
        self.assertTrue(self.ask("search", query_text=event)[1]["items"])       # its page has an item
        cases = [("expand", {"revision": record}, 1), ("expand", {"revision": event}, 0),
                 ("expand", {"revision": checkpoint}, 0),
                 ("search", {"query_text": "synthetic obligation"}, 1), ("search", {"query_text": event}, 0),
                 ("search", {"query_text": "nothing-of-this-kind"}, 0),
                 ("record_coordination", {**offer, "request_id": request}, 1),
                 ("record_coordination", {**offer, "request_id": request}, 1),
                 ("record_coordination", {**empty, "request_id": new_id()}, 0),
                 ("get_history", {"logical_id": logical[record], "detail": "full"}, 1),
                 ("get_history", {"logical_id": logical[record], "detail": "index"}, 0),
                 ("get_history", {"logical_id": logical[event], "detail": "full"}, 0),
                 ("get_evidence", {"item": record}, 0)]
        for operation, args, count in cases:
            with self.subTest(operation=operation, args=args):
                self.assertEqual(self.said(self.mcp, operation, **args), (count, count))
                if operation != "record_coordination":
                    self.assertEqual(self.said(self.owner, operation, **args), (0, 0))

    def test_W77_both_sentences_stand_on_every_overview_page_and_once_with_a_hit(self):
        self.create(key="implementation " + new_id(), value="synthetic obligation")
        for operation, args in (*self.VIEWS, ("get_context", {"task_ref": "synthetic obligation"})):
            self.walk(operation=operation, **args)      # ``noticed`` counts them on each page
        with mock.patch.object(overview, "assemble", return_value=(0, None)):
            _, page, text = self.ask(level="L1")
        self.assertEqual((page["lines"], page["notice"], text.count(BOTH)), ([], BOTH, 1))

    def notice_only(self, out, page_keys):
        self.assertIsNotNone(out["result"], "no page")
        envelope, page = self.envelope(out), json.loads(out["result"])
        page = page.get("key_offer", page)
        self.assertEqual((envelope["status"], out["content"].count(STATUS)), ("budget_limited", 1))
        self.assertTrue(page["notice"].endswith(STATUS))
        self.assertTrue(envelope["next_calls"] or envelope["recovery_unavailable"])
        for key in page_keys:
            self.assertIn(key, page)
        row = self.release_row(envelope["release_record_ref"])
        return envelope, page, row

    def smallest(self, operation, **args):
        """The answers under each bound, from the first that is not a bare envelope."""
        for bound in range(100, 1500, 20):
            out = self.send(self.mcp, operation, max_content=bound, **args)
            if out["result"] is not None:
                return bound, out
            self.assertNotIn(STATUS, out["envelope"])
        self.fail("no page")

    def test_W77_a_notice_with_recovery_when_no_row_fits(self):
        big = "synthetic words " * 60
        label = "a long label " + "x" * 90 + new_id()
        record = self.create(key=label, value=big)["revision_id"]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (record,))[0]
        for operation, args, rows in (("get_overview", {"level": "L1"}, "lines"),
                                      ("expand", {"revision": record, "detail": "full"}, "lines"),
                                      ("get_history", {"logical_id": logical, "detail": "full"}, "revisions"),
                                      ("record_coordination", {"kind": "commitment", "key": label, "value": "x",
                                                               "declarations": NONE, "request_id": new_id()}, None)):
            with self.subTest(operation=operation):
                bound, out = self.smallest(operation, **args)
                envelope, page, row = self.notice_only(out, ())
                self.assertEqual(page.get(rows or "similar_open_records"), [])
                self.assertIsNone(page.get("continuation_token"))
                self.assertGreater(envelope["sizes"]["content_ref"], 0)
                self.assertLessEqual(envelope["sizes"]["content_ref"], bound)
                self.assertEqual((row[1], row[5]), (envelope["sizes"]["content_ref"], []))

    def test_W77_a_walk_of_sources_with_no_room_for_one_sends_the_notice(self):
        key = self.create(key="shared label")
        for n in range(17):
            last = self.create(value=f"entry {n}", key="shared label", choice={"reuse": key["key_id"]})
        for operation, args, name in (("get_overview", {"level": "L1", "detail": "index"}, "continuation_token"),
                                      ("expand", {"revision": last["revision_id"]}, "continuation")):
            with self.subTest(operation=operation):
                _, page, _ = self.ask(operation, max_content=10_000, **args)
                token = next(line["source_continuation_token"] for line in page["lines"]
                             if "source_continuation_token" in line)
                bound, out = self.smallest(operation, **args, **{name: token})
                envelope, page, row = self.notice_only(out, ("handle", "restore_coverage"))
                self.assertEqual((page["sources"], page["returned"], page["continuation_token"]), ([], 0, None))
                self.assertGreater(page["remaining"], 0)
                self.assertLessEqual(envelope["sizes"]["content_ref"], bound)
                self.assertEqual((row[1], row[5]), (envelope["sizes"]["content_ref"], []))
                _, later, _ = self.ask(operation, **args, **{name: token})      # the same token still serves them
                self.assertTrue(later["sources"])

    def test_W77_a_search_with_no_room_for_text_sends_the_notice(self):
        self.create(key="report " + new_id(), value="synthetic obligation")
        event = self.direct("an ordinary event")
        out = self.send(self.mcp, "search", query_text="synthetic obligation", max_content=0)
        envelope, page, row = self.notice_only(out, ("coverage",))
        self.assertEqual(page["items"], [])
        self.assertEqual((envelope["sizes"]["content_ref"], envelope["counts"]["returned"]), (0, 0))
        self.assertGreater(envelope["sizes"]["structure_ref"], 0)
        out = self.send(self.mcp, "search", query_text=event, max_content=0)
        self.assertEqual(self.envelope(out)["counts"]["total"], 1)
        self.assertIsNone(out["content"])                   # an ordinary first item: the bare envelope
        self.inst.delivery.initial_allowance = 0
        out = self.send(self.mcp, "search", query_text="synthetic obligation", max_content=0, task_ref="spent")
        self.assertIsNone(out["content"])

    def test_W77_the_recovery_meets_what_the_notice_page_leaves(self):
        record = self.create(key="report " + new_id(), value="synthetic words " * 60)["revision_id"]
        args = {"revision": record, "detail": "full"}
        bound, out = self.smallest("expand", **args)
        envelope = self.envelope(out)
        need = next(call["estimated_content_ref"] for call in envelope["next_calls"])
        charge = envelope["sizes"]["content_ref"]
        # Random identities move a size a little, so the balance stands in the middle of the notice's charge.
        self.inst.delivery.initial_allowance = need + charge // 2
        out = self.send(self.mcp, "expand", max_content=bound + 100, task_ref="a small task", **args)
        envelope = self.envelope(out)
        self.assertIsNotNone(out["content"])
        self.assertEqual(envelope["next_calls"][0].get("call"), "escalate")

    def test_W77_the_displaced_row_is_checked_at_release_and_at_the_send(self):
        record = self.create(key="report " + new_id(), value="synthetic words " * 60)["revision_id"]
        args = {"revision": record, "detail": "full"}
        bound, _ = self.smallest("expand", **args)
        out = self.ok(self.mcp, "expand", max_content=bound + 100, **args)
        self.assertIsNotNone(out["result"])
        other = self.create(key="report " + new_id(), value="synthetic words " * 60)["revision_id"]
        self.embargo(other)                 # a barrier in the scope after the release record, before the send
        with self.assertRaises(AssertionError):
            self.ok(self.mcp, "begin_send", right_id=out["right_id"])
        def by_the_store(revision):         # no barrier: only the check of the row itself can see it
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (revision,))
        real = release.commit
        for withdraw in (by_the_store, self.embargo):
            shown = self.create(key="report " + new_id(), value="synthetic words " * 60)["revision_id"]
            acts = [withdraw]

            def restricted(*positional, **named):
                if acts:
                    acts.pop()(shown)
                return real(*positional, **named)
            with self.subTest(withdraw=withdraw.__name__), mock.patch.object(release, "commit", side_effect=restricted):
                out = self.send(self.mcp, "expand", max_content=bound + 100, revision=shown, detail="full")
                self.assertFalse(acts)
                self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
                self.assertIsNone(out["result"])


class SourceRecovery(Hidden, test_overview.SourceWalkFixture):
    """D4 §§10.10, 11.1, 11.3: a walk of one line's sources, and other pages, where nothing fits. Each opaque
    token and each identity counts the same here, so that no size varies from call to call (R-36)."""

    def setUp(self):
        super().setUp()
        sizer = self.inst.delivery.sizer
        steady = SimpleNamespace(identity=sizer.identity, count=lambda text: sizer.count(
            re.sub(r"\b[a-z2-7]{26}\b", "a" * 26, re.sub(r"\bv[0-9]+\.[\w-]{40,}", "0123abcd" * 20, text))))
        patch = mock.patch.object(self.inst.delivery, "sizer", steady)
        patch.start()
        self.addCleanup(patch.stop)

    def walks(self):
        """Each operation with a task of its own, the name of its token, and the token of a walk."""
        for operation, args, name in (("get_overview", {"level": "L1"}, "continuation_token"),
                                      ("get_context", {}, "continuation_token"),
                                      ("expand", {"revision": self.claims[-1]}, "continuation")):
            args, page = {**args, "detail": "index", "task_ref": "walk " + new_id()[:6]}, {"continuation_token": None}
            while not (found := [line["source_continuation_token"] for line in page.get("lines", ())
                                 if "source_continuation_token" in line]):
                after = page["continuation_token"]
                _, page, _ = self.ask(operation, **args, **({name: after} if after else {}))
            yield operation, args, {name: found[0]}

    def least(self, operation, **args):
        """The smallest bound under which the answer has a row, or up to 4 more."""
        low, high = 0, 3000
        while high - low > 4:
            middle = (low + high) // 2
            _, page, _ = self.ask(operation, max_content=middle, **args)
            low, high = (low, middle) if self.rows(page) else (middle, high)
        return high

    @staticmethod
    def rows(page):
        return page and (page.get("lines") or page.get("sources") or page.get("retrieval", {}).get("items"))

    def left(self, task, amount):
        """Leave the task this much of its allowance."""
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        self.sql("UPDATE canonical.task_allowance SET content_ref_tokens = content_ref_tokens + %s"
                 " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
                 (amount - self.inst.delivery.remaining(caller, allowance), self.tenant, caller.session_id,
                  allowance.task_key))

    def test_W77_a_walk_recovers_by_what_the_restart_and_the_pending_source_cost(self):
        """A source repeat pays only for the pending page. Expand still has a separate restart price."""
        self.save("a task")
        for operation, args, token in self.walks():
            bound, out = Notices.smallest(self, operation, **args, **token)
            charge, bound = self.envelope(out)["sizes"]["content_ref"], bound + 30
            restart, = self.envelope(out)["next_calls"]
            if operation != "expand":
                self.assertEqual(restart["call"], "repeat_without_max_content")
                pending = self.least(operation, **args, **token)
                self.assertAlmostEqual(restart["estimated_content_ref"], pending, delta=12)
                self.left(args["task_ref"], charge + pending - 40)
                envelope, page, _ = self.ask(operation, max_content=bound, **args, **token)
                self.assertEqual(page["sources"], [])
                call, = envelope["next_calls"]
                self.assertEqual(call["call"], "escalate")
                self.assertAlmostEqual(call["estimated_content_ref"], pending, delta=12)
                with mock.patch.dict(overview.LEVEL_LIMITS, {"L0": pending - 60, "L1": pending - 60}):
                    envelope, _, _ = self.ask(operation, max_content=bound, **args, **token)
                self.assertEqual((envelope["next_calls"], envelope["recovery_unavailable"]),
                                 ([], {"reason": "page_over_limits"}))
                continue
            self.assertEqual(restart["tool"], "upms_" + operation)
            self.assertFalse(set(token) & set(restart["args"]))                     # R-40: from the first page
            again = {k: v for k, v in restart["args"].items() if k != "max_content"}
            first, pending = self.least(operation, **again), self.least(operation, **args, **token)
            self.assertGreater(first, pending + 200)
            balances = [("holds neither", pending - 100, pending), ("the source only", (pending + first) // 2, first),
                        ("both", first + 100, None)]
            for name, balance, need in balances:
                with self.subTest(operation=operation, balance=name), \
                        mock.patch.object(search, "context_hits", side_effect=search.context_hits) as searched:
                    self.left(args["task_ref"], balance + charge)
                    envelope, page, _ = self.ask(operation, max_content=bound, **args, **token)
                    self.assertEqual((envelope["status"], page["sources"]), ("budget_limited", []))
                    self.assertFalse(searched.called)
                    call, = envelope["next_calls"]
                    if need is not None:
                        self.assertEqual((call.get("call"), call.get("by")), ("escalate", "owner_direct_entry"))
                        self.assertAlmostEqual(call["estimated_content_ref"], need, delta=60)
                        continue
                    envelope, page, _ = self.ask(call["tool"].removeprefix("upms_"), **call["args"])
                    if name == "both":
                        self.assertTrue(self.rows(page), envelope)                  # it can be afforded
            with self.subTest(operation=operation, balance="no class holds the source"), \
                    mock.patch.dict(overview.CLASS_LIMITS, {"recall": pending - 60}):
                self.left(args["task_ref"], charge + 40)
                envelope, page, _ = self.ask(operation, max_content=bound, **args, **token)
                self.assertEqual((envelope["next_calls"], envelope["recovery_unavailable"]),
                                 ([], {"reason": "page_over_limits"}))

    def test_W77_a_source_walk_of_a_context_without_a_query_repeats_its_page(self):
        args, page = {"detail": "index"}, {"continuation_token": None}
        while not (found := [line["source_continuation_token"] for line in page.get("lines", ())
                             if "source_continuation_token" in line]):
            _, page, _ = self.ask("get_context", **args, **({"continuation_token": page["continuation_token"]}
                                                            if page["continuation_token"] else {}))
        self.assertEqual(page["retrieval"]["coverage"]["reason"], "no_task_query")
        call, = self.envelope(Notices.smallest(self, "get_context", **args, continuation_token=found[0])[1])["next_calls"]
        self.assertEqual(call["call"], "repeat_without_max_content")
        self.assertAlmostEqual(call["estimated_content_ref"],
                               self.least("get_context", **args, continuation_token=found[0]),
                               delta=60)

        # Observe the real excerpt walk's measured restart and pending index at the packer boundary.
        real = overview.pack
        quoted = []

        def measure(*pos, **named):
            try:
                return real(*pos, **named)
            except delivery.NothingFits as error:
                if pos[3].source_offset is not None and pos[4] == "excerpt":
                    quoted.append((error.minimum, error.later_minimum))
                raise

        with mock.patch.object(overview, "pack", side_effect=measure):
            token = None
            page = {}
            for _ in range(32):
                _, page, _ = self.ask("get_context", detail="excerpt",
                                      **({"continuation_token": after} if (after := page.get("continuation_token")) else {}))
                token = next((line["source_continuation_token"] for line in page["lines"]
                              if "source_continuation_token" in line), None)
                if token is not None or page["continuation_token"] is None:
                    break
            self.assertIsNotNone(token)
            self.ask("get_context", detail="excerpt", continuation_token=token, max_content=0)
        first, pending = quoted[-1]
        self.assertIsNotNone(first)
        self.assertAlmostEqual(first, self.least("get_context", detail="index"), delta=12)
        self.assertGreater(first, pending)

    def test_W75_the_clock_goes_before_a_refusal_that_rests_on_the_projection(self):
        """F-B54-06. A refusal of a right stands whenever it comes."""
        for _ in range(3):
            self.create()
        cases = list(self.walks())
        for operation, args, _ in cases[:2]:
            args = {**args, "task_ref": "pages " + new_id()[:6]}
            cases.append((operation, args, {"continuation_token":
                                            self.ask(operation, max_content=1300, **args)[1]["continuation_token"]}))
        self.embargo(self.claims[0])
        clock, marks, pack = [0.0], overview.Page.marks, overview.pack

        def late(page, *positional, **named):
            result = marks(page, *positional, **named)
            clock[0] = overview.SCAN_SECONDS + 1
            return result

        def refusal(error, seconds):
            def refuse(*positional, **named):
                clock[0] = seconds
                raise error
            return mock.patch.object(overview, "pack", side_effect=refuse)
        time = mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0]))
        for operation, args, token in cases:
            with self.subTest(operation=operation, token=list(token), pages=args["task_ref"][:5]), time:
                for on_time in (True, False):
                    clock[0] = 0.0
                    with mock.patch.object(overview.Page, "marks", marks if on_time else late):
                        envelope, page, _ = self.ask(operation, **args, **token)
                    self.assertIsNone(page)
                    self.assertEqual(envelope["error"] == INCOMPLETE, not on_time)
                    self.assertEqual(envelope["error"]["error"], "position_unsatisfied")
                for reason in ("context_projection_changed", "token"):
                    error = {"error": "position_unsatisfied", "reason": reason}
                    for seconds, expected in ((0.0, error), (overview.SCAN_SECONDS + 1, INCOMPLETE)):
                        clock[0] = 0.0
                        with refusal(overview.UpmsError("position_unsatisfied", reason=reason), seconds):
                            self.assertEqual(self.ask(operation, **args, **token)[0]["error"], expected)
                clock[0] = 0.0
                with refusal(overview.UpmsError("not_found_or_unauthorized"), overview.SCAN_SECONDS + 1):
                    self.assertEqual(self.ask(operation, **args, **token)[0]["error"],
                                     {"error": "not_found_or_unauthorized"})
        self.assertIs(overview.pack, pack)

    def test_W75_a_late_final_fit_is_discarded_where_nothing_fits(self):
        self.create(value="synthetic words " * 60)
        cases = [(operation, args, token, True) for operation, args, token in self.walks()]
        for operation, args, *_ in cases[:2]:
            args = {**args, "task_ref": "pages " + new_id()[:6]}
            page = self.ask(operation, max_content=1300, **args)[1]
            cases.append((operation, args, {"continuation_token": page["continuation_token"]}, True))
            cases.append((operation, args, {}, False))
        for operation, args, token, later in cases:
            if later:
                self.assertIsNotNone(next(iter(token.values())))
            bound, _ = Notices.smallest(self, operation, **args, **token)
            for room, maximum in (("notice", bound + 30), ("none", 20)):
                with self.subTest(operation=operation, token=list(token), later=later, room=room):
                    clock, fitted, real = [0.0], [], overview.notice_page

                    def late(sizer, bound, *positional, **named):
                        page = real(sizer, bound, *positional, **named)
                        if bound:           # the final fit; the pages that a recovery measures have no room
                            fitted.append(page)
                            clock[0] = overview.SCAN_SECONDS + 1
                        return page
                    with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                            mock.patch.object(overview, "notice_page", side_effect=late):
                        out = self.send(self.mcp, operation, max_content=maximum, **args, **token)
                    self.assertEqual(fitted[0] is not None, room == "notice")
                    envelope = self.envelope(out)
                    if later:
                        self.assertEqual((envelope["error"], out["result"], out["content"]), (INCOMPLETE, None, None))
                        self.assertIsNone(self.envelope(self.send(self.mcp, operation, max_content=maximum, **args,
                                                                  **token))["error"])
                    else:                       # the bounded cut reply, or its bare recovery
                        self.assertIsNone(envelope["error"])
                        self.assertEqual(out["result"] is not None and json.loads(out["result"])["stale"], room == "notice")


class PackedSizes(unittest.TestCase):
    """The two sizes of a recovery against the pages themselves: tokens of one length, and the bounds in steps of 4 (R-41)."""
    LIMIT, SIZER = 1500, refsize.StandInTokens()

    def test_p69_W75_compaction_keeps_more_than_eight_fitting_rows(self):
        view = self.fixture(("ownership_claim",) * 10, sources=1)
        page = overview.partial_page(self.lines, 10, view, "L1", "get_overview", "release", 3000, self.SIZER)
        self.assertEqual((page.counts["returned"], page.counts["omitted"]), (10, 0))

    def test_p69r_compact_skips_unfitting_rows_without_rendering_each_page(self):
        view = self.fixture(("ownership_claim",), sources=1)
        small, = self.lines
        large = replace(small, title="Long locator " * 600)
        oversized = replace(small, title="Change", fields={
            "kind": "change", "changes": ["oversized" * overview.PAGE_CHARS]})
        lines = [small, *([large] * 64), oversized, replace(small, handle="last")]
        with mock.patch.object(overview.reads, "page_size", wraps=overview.reads.page_size) as sizes:
            page = overview.partial_page(lines, len(lines), view, "L1", "get_overview",
                                         "release", 900, self.SIZER)
        self.assertLessEqual(sizes.call_count, 3)
        self.assertEqual([row["handle"] for row in json.loads(page.result)["lines"]], [small.handle, "last"])
        self.assertEqual(page.counts["omitted"], 65)

    def test_p69r_compact_start_row_can_replace_its_locator_at_the_exact_bound(self):
        view = self.fixture(("overlay_start",), sources=1)
        view.begin = self.lines[0].fields["revision_id"]

        def pack(bound):
            return overview.partial_page(self.lines, 1, view, "L1", "get_context", "release", bound, self.SIZER)

        page = pack(pack(3000).measured_ref)
        parsed = json.loads(page.result)
        self.assertEqual([row["revision_id"] for row in parsed["lines"]], [view.begin])
        self.assertIn("changes since checkpoint " + view.begin, page.text)
        self.assertNotIn("starting_checkpoint", parsed)

    def test_p69r_compact_counts_omitted_sources_without_a_continuation(self):
        view = self.fixture(sources=9)
        page = overview.partial_page(self.lines, 1, view, "L1", "get_overview", "release", 3000, self.SIZER)
        body = json.loads(page.result)
        row, = body["lines"]
        self.assertEqual((len(row["sources"]), row["sources_omitted"]), (8, 1))
        self.assertIsNone(body["continuation_token"])
        self.assertNotIn("source_continuation_token", row)
        self.assertEqual(page.items, [source.revision for source in self.lines[0].sources])

    def fixture(self, rows=("ownership_claim",), sources=8, hits=0):
        refs = [f"{chr(97 + n)}" * 26 for n in range(sources)]          # identities of one length too
        cited = tuple(overview.Source(ref, ("A",), (), spans=(0, 1, 2)) for ref in refs)
        self.lines = [overview.Line(f"hub{n}", "Coordination", "scope", {"kind": kind, "revision_id": refs[0], "time": "now"}, cited)
                      for n, kind in enumerate(rows)]
        hit = {"revision_ref": refs[0], "source_classes": ["A"], "attribution": {"channel": "direct", "witness": "owner"}}
        self.hits = [(hit, hit, ())] * hits, {"status": "not_evaluated", "reason": "no_task_query"}, None
        return overview.Page([], None, datetime.now(timezone.utc), lambda *_: "v2." + "0123456789abcdef" * 16, "selection",
                             position=1, retrieval_position=1, notices={"notice": BOTH})

    def pack(self, bound, view, operation, retrieval=None, detail="index"):
        return overview.pack(self.lines, 0, None, view, detail, "L1", operation, "rel", bound, self.SIZER,
                             budget_next_calls=[{"tool": "upms_" + operation}], retrieval=retrieval, limit=self.LIMIT)

    def smallest(self, *args):
        """The first page with a row that any bound gives."""
        for bound in range(1, self.LIMIT + 1, 4):
            try:
                page = self.pack(bound, *args)
            except delivery.NothingFits:
                continue
            self.assertLessEqual(page.measured_ref, bound)
            return page.measured_ref, json.loads(page.result)
        self.fail("no page")

    def quoted(self, *args):
        with self.assertRaises(delivery.NothingFits) as nothing:
            self.pack(0, *args)
        return nothing.exception.minimum, nothing.exception.later_minimum

    def test_p61b_queried_first_window_does_not_price_the_restart(self):
        view = self.fixture((), hits=3)
        rows, _, cursor = self.hits
        later = overview.replace(view, hit_start=1, retrieval_position=0)
        retrieval = rows, {"status": "complete"}, cursor
        restart, pending = self.quoted(later, "get_context", retrieval, "excerpt")
        self.assertEqual(pending, self.smallest(later, "get_context", retrieval)[0])
        self.assertIsNone(restart)

    def test_W77_a_context_can_begin_with_a_hit_alone_unless_a_row_must_lead(self):
        for kind, alone in (("ownership_claim", True), ("task_checkpoint", False), ("overlay_start", False)):
            for hits in (0, 1, 3):
                with self.subTest(kind=kind, hits=hits):
                    view = self.fixture((kind, "commitment"), hits=hits)
                    size, page = self.smallest(view, "get_context", self.hits)
                    self.assertEqual(not page["lines"], alone and hits > 0)
                    self.assertEqual(self.quoted(view, "get_context", self.hits)[0], size)

    def test_W77_a_walk_measures_the_restart_and_its_own_smallest_page(self):
        for operation in ("get_overview", "expand", "get_context"):
            for sources in (2, 3, 4, 8, 12, 20):            # so 1, 2, 3 and more are left after the first
                with self.subTest(operation=operation, sources=sources):
                    view = self.fixture(("ownership_claim",) * (1 if operation == "expand" else 3), sources)
                    walk = overview.replace(view, source_offset=1)
                    # Without a query a context knows that its first page has no hits.
                    known = self.hits if operation == "get_context" else None
                    first, later = self.quoted(walk, operation, known, "excerpt" if operation != "expand" else "index")
                    size, page = self.smallest(walk, operation, known)
                    self.assertEqual(later, size)
                    # The last two together need no token, and so less room than one of them with a token.
                    self.assertEqual(page["returned"], 2 if sources == 3 else 1)
                    self.assertEqual(first, self.smallest(view, operation, known)[0])

    def test_W77_a_restart_is_measured_as_a_first_page_or_not_at_all(self):
        """F-B58-07: a page further on lends its restart no snapshot, cursor or hit."""
        for rows in ((), ("ownership_claim", "commitment"), ("task_checkpoint", "commitment")):
            for hits in (1, 3):
                view = self.fixture(rows, hits=hits)
                size, _ = self.smallest(view, "get_context", self.hits)
                at = overview.replace(view, start=min(1, len(rows)), hit_start=1, retrieval_position=0)
                if rows or hits > 1:
                    with self.subTest(rows=rows, hits=hits, page="the first window"):
                        self.assertEqual(self.quoted(at, "get_context", self.hits, "excerpt")[0], size)
                for name, later, known in (
                        ("a later window", overview.replace(at, start=len(rows), hit_start=0, cursor=[1, "a" * 26, "a" * 26]),
                         self.hits),
                        ("a walk", overview.replace(at, start=0, hit_start=0, source_offset=1), None)):
                    if name == "a walk" and not rows:
                        continue
                    with self.subTest(rows=rows, hits=hits, page=name):
                        first, pending = self.quoted(later, "get_context", known, "excerpt")
                        self.assertIsNone(first)
                        self.assertEqual(pending, self.smallest(later, "get_context", known)[0])

    def test_W77_a_recovery_without_a_price_still_judges_the_pending_page(self):
        call = {"tool": "upms_get_context"}
        nothing = delivery.NothingFits([call], later_minimum=500)
        self.assertEqual(nothing.recovery(499, 1500),
                         ([{"call": "escalate", "by": "owner_direct_entry", "estimated_content_ref": 500}], None))
        self.assertEqual(nothing.recovery(500, 1500), ([{**call, "estimated_content_ref": None}], None))
        self.assertEqual(nothing.recovery(0, 499), ([], "page_over_limits"))

    def test_p61_a_later_context_can_fit_its_terminal_pair_without_a_token(self):
        view = self.fixture((), hits=3)
        opaque = view.opaque
        at = overview.replace(view, hit_start=1, opaque=lambda kind, *args:
                              "continuation cost " * 550 if kind == "continuation" else opaque(kind, *args))
        price, page = self.smallest(at, "get_context", self.hits)
        self.assertEqual(page["retrieval"]["returned"], 2)
        self.assertIsNone(page["continuation_token"])
        self.assertEqual(self.quoted(at, "get_context", self.hits)[1], price)


class PageKinds(Hidden, test_overview.SourceWalkFixture):
    """W-64: one table over the kinds of page, each for an agent session and for the owner."""

    def test_W64_each_kind_of_page_says_both_sentences_once_in_data_and_text(self):
        views = (*self.VIEWS, ("get_context", {"task_ref": "a task"}))
        cut = mock.patch.object(overview, "assemble", side_effect=overview.ScanExpired)
        empty = mock.patch.object(overview, "assemble", return_value=(0, None))

        def judge(conn, kind, out, sentences=(CHECKPOINT, STATUS)):
            """Return the page after it is judged. The kind says what must be on it, so that none passes for another."""
            self.assertIsNone(self.envelope(out)["error"], out)
            page, agent = json.loads(out["result"]), conn is self.mcp
            for part in (out["result"], out["content"]):
                self.assertEqual({sentence: part.count(sentence) for sentence in (CHECKPOINT, STATUS)},
                                 {sentence: int(agent and sentence in sentences) for sentence in (CHECKPOINT, STATUS)}, kind)
            return page

        def pages(conn, operation, args):
            """The initial page, its continuations and one page of sources."""
            page = judge(conn, "initial", self.send(conn, operation, max_content=2500, **args))
            self.assertIsNotNone(page["continuation_token"])
            lines, more = list(page["lines"]), 0
            while page["continuation_token"] is not None:
                page = judge(conn, "continuation", self.send(
                    conn, operation, max_content=2500, continuation_token=page["continuation_token"], **args))
                lines += page["lines"]
                more += 1
            self.assertGreater(more, 0)
            token = next(line["source_continuation_token"] for line in lines if "source_continuation_token" in line)
            page = judge(conn, "source", self.send(conn, operation, continuation_token=token, **args))
            self.assertTrue(page["sources"])
            return lines

        for state in ("closed", "open"):
            self.save("a task", task_state=state)
            for conn in (self.mcp, self.owner):
                for operation, args in views:
                    with self.subTest(tasks=state, operation=operation, args=args, owner=conn is self.owner):
                        lines = pages(conn, operation, args)
                        tasks = {line["status"] for line in lines if line["kind"] == "task_checkpoint"}
                        self.assertEqual("open" in tasks, state == "open")
                        if state == "open":
                            continue
                        with cut:
                            page = judge(conn, "deadline-cut", self.send(conn, operation, **args))
                        self.assertTrue(page["partial"] and page["stale"])
                        with empty:
                            page = judge(conn, "empty", self.send(conn, operation, **args))
                        self.assertEqual((page["lines"], page["partial"]), ([], False))
        # A direct answer with readable coordination content has the status sentence alone, on its source page too.
        for conn in (self.mcp, self.owner):
            with self.subTest(operation="expand", owner=conn is self.owner):
                args = {"revision": self.claims[-1]}
                line, = judge(conn, "initial", self.send(conn, "expand", **args), (STATUS,))["lines"]
                page = judge(conn, "source", self.send(
                    conn, "expand", continuation=line["source_continuation_token"], **args), (STATUS,))
                self.assertTrue(page["sources"])

    def test_W64_the_context_of_a_named_task_without_room_is_the_notice_with_recovery_to_its_last_token(self):
        """Every page has new references, so its size changes by a few tokens. Each is judged by its own size."""
        self.save("a task", objective="synthetic words " * 40)
        args, sizer, sizes = {"task_ref": "a task"}, self.inst.delivery.sizer, []
        above, _ = Notices.smallest(self, "get_context", **args)
        notice_page = overview.notice_page

        def seen(sizer, bound, parts, *more, **fields):
            if bound:                       # with a bound of 0 the product only prices the next call
                self.assertEqual(bound, limit)
                sizes.append(sizer.count(parts[0]) + sizer.count(parts[1]))
            return notice_page(sizer, bound, parts, *more, **fields)

        room, size = set(), above
        for turn in range(200):
            limit = size - turn % 2                 # the size of the last page, or a token less
            sizes.clear()
            with mock.patch.object(overview, "notice_page", seen):
                out = self.send(self.mcp, "get_context", max_content=limit, **args)
            (size,), envelope = sizes, self.envelope(out)
            with self.subTest(limit=limit, size=size):
                self.assertEqual(envelope["status"], "budget_limited")
                self.assertTrue(envelope["next_calls"])
                for call in envelope["next_calls"]:                     # the way on stays with this task
                    self.assertEqual(call["args"]["task_ref"], "a task")
                if size > limit:
                    self.assertEqual((out["result"], out["content"]), (None, None))
                    self.assertFalse(any(sentence in out["envelope"] for sentence in (CHECKPOINT, STATUS)))
                else:
                    self.assertIsNotNone(out["result"], "a notice that fits was left out")
                    page = json.loads(out["result"])
                    self.assertEqual((page["lines"], page["notice"], out["content"].count(BOTH)), ([], BOTH, 1))
                    self.assertEqual(sizer.count(out["result"]) + sizer.count(out["content"]), size)
            room.add(limit - size)
            if {-1, 0} <= room:
                break
        self.assertLessEqual({-1, 0}, room, "a page that just fits, and one that needs a token more, were not both seen")
        out = self.send(self.owner, "get_context", max_content=above, **args)
        self.assertNotIn(STATUS, (out["result"] or "") + (out["content"] or "") + out["envelope"])
        page = json.loads(self.send(self.mcp, "get_context", max_content=2500, **args)["result"])
        self.assertIn("task_checkpoint", {line["kind"] for line in page["lines"]})      # it is there, and had no room

    def test_W64_where_no_row_fits_the_notice_comes_with_recovery_or_the_envelope_alone(self):
        self.save("a task", objective="synthetic words " * 60)
        for operation, args in self.VIEWS:
            with self.subTest(operation=operation, args=args):
                bound, out = Notices.smallest(self, operation, **args)      # below it only a bare envelope, without notice
                envelope, page = self.envelope(out), json.loads(out["result"])
                self.assertEqual((page["lines"], page["notice"], out["content"].count(BOTH)), ([], BOTH, 1))
                self.assertTrue(envelope["next_calls"])
                out = self.send(self.owner, operation, max_content=bound, **args)
                owner_reply = (out["result"] or "") + (out["content"] or "") + out["envelope"]
                self.assertNotIn(STATUS, owner_reply)
                self.assertNotIn(CHECKPOINT, owner_reply)
                out = self.send(self.mcp, operation, max_content=1, **args)
                self.assertEqual((out["result"], out["content"]), (None, None))
                self.assertTrue(self.envelope(out)["next_calls"])
                self.assertNotIn(CHECKPOINT, out["envelope"])
                self.assertNotIn(STATUS, out["envelope"])
