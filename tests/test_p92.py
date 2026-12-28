"""D4 0.86 with Amendment 1 (D-244): the gap sentences of §14.4 step 4 (point 6(a)) and W-11's refusals (point 1)."""
from __future__ import annotations

import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg
from psycopg.types.range import Range

from upms import archive, authz, capture, daemon, history, reads, restore, tokens
from upms.ids import new_id

from . import test_contained_restore_db, test_deletion, test_increment16c8e_db, test_restore
from .test_session_capture import NONE, fields


def loss(start, identity):
    return (f"records committed after {start} may be missing, including deletions, restrictive controls and objections"
            f" (restore {identity})")


def ordinary(start, end, identity):
    return f"records committed between {start} and {end} may be missing (restore {identity})"


def unknown_end(start, identity):
    return f"records committed after {start} may be missing; gap end unknown (restore {identity})"


def grouped(line, count, identity):
    return line.replace(f"(restore {identity})", f"({count} gaps, latest restore {identity})")


def utc(value):
    return (datetime.fromisoformat(value) if isinstance(value, str) else value).astimezone(timezone.utc).isoformat()


@unittest.skipUnless(test_restore.PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class AfterARestore(test_restore.RestoreCase):
    """BK-3 UNPROVEN and T13 (slice part): real restores, read by the owner's direct entry."""

    record = test_increment16c8e_db.UnprovenCoverage.record
    restored_reader = test_increment16c8e_db.UnprovenCoverage.restored_reader

    def read(self, out, opened, revision):
        """The restore lines of a coverage-producing read and of a separate "as held then" read of one record."""
        deliver, store, key = opened
        common = dict(caller=authz.Caller(self.owner), connection_id=new_id(), process_id="1",
                      home_scope=self.ids["scope"])
        (logical,), = self.q(out["core"], "SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        shown = {}
        for name, answer in (
                ("expand", reads.expand(deliver, store, key, args={"revision": revision}, **common)),
                ("get_history", history.get(deliver, store, key, args={"logical_id": logical}, operation="get_history",
                                            **common))):
            self.assertIsNone(json.loads(answer.envelope)["error"])
            body = json.loads(answer.result)
            shown[name] = body["coverage"].get("restore", []) if name == "expand" else body.get("restore_coverage", [])
            self.assertEqual([line for line in answer.content.split("\n") if "may be missing" in line], shown[name])
        return shown

    def test_p92_BK3_both_surfaces_give_the_loss_sentence_first_and_again(self):
        held = self.record(self.committer, self.store, "Synthetic record from before the archive.")
        path = self.archive_cls()
        start = utc(self.validated(path).manifest["cut_at"])
        lost = self.record(self.committer, self.store, "Synthetic record that the archive lacks.")
        out = self.restore(path)
        self.assertEqual(out["proof"], "unproven_acknowledged")
        self.assertEqual(self.q(out["core"], "SELECT 1 FROM canonical.record WHERE revision_id = %s", (lost,)), [])
        opened = self.restored_reader(out)
        expected = [loss(start, out["restore_id"])]
        self.assertEqual(self.read(out, opened, held), {"expand": expected, "get_history": expected})
        later = self.record(opened[0].committer, opened[1], "Synthetic record from after the restore.")
        self.assertEqual(self.read(out, opened, held), {"expand": expected, "get_history": expected})
        # The control: a record that began after the restore is outside the interval.
        self.assertEqual(self.read(out, opened, later), {"expand": [], "get_history": []})

    def test_p92_T13_a_proved_recovery_gives_the_ordinary_sentence_with_both_ends(self):
        held = self.record(self.committer, self.store, "Synthetic record from before the cut.")
        path = self.archive_cls()
        start = utc(self.validated(path).manifest["cut_at"])
        lost = self.record(self.committer, self.store, "Synthetic acknowledged capture after the cut.")
        (lost_at,), = self.q(self.core_dsn, "SELECT committed_at FROM canonical.record WHERE revision_id = %s", (lost,))
        end = datetime.now(timezone.utc)                    # the writer is stopped: nothing was committed later
        self.assertTrue(datetime.fromisoformat(start) < lost_at < end)
        admin, core, data = self.fresh()
        log = os.path.join(self.dir("surviving"), "local.log")
        with open(log, "wb") as out:
            out.write(self.local_log.raw())
        with mock.patch("builtins.input", return_value="yes"):
            out = restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                pg_bin=test_restore.PG_BIN, confirm=lambda info: True, credentials=self.places(),
                                surviving=log, owner=self.live_owner(), gap_end=end)
        self.assertEqual((out["state"], out["proof"]), ("open", "proven"))
        out.update(core=core, data=data)
        self.assertEqual(self.q(core, "SELECT 1 FROM canonical.record WHERE revision_id = %s", (lost,)), [])
        opened = self.restored_reader(out)
        expected = [ordinary(start, end.isoformat(), out["restore_id"])]
        self.assertEqual(self.read(out, opened, held), {"expand": expected, "get_history": expected})
        later = self.record(opened[0].committer, opened[1], "Synthetic record from after the recovery.")
        self.assertEqual(self.read(out, opened, held), {"expand": expected, "get_history": expected})
        self.assertEqual(self.read(out, opened, later), {"expand": [], "get_history": []})

    def test_p92_status_and_the_restore_line_say_the_same_in_utc(self):
        path = self.archive_cls()
        start = utc(self.validated(path).manifest["cut_at"])
        out = self.restore(path)
        with psycopg.connect(out["core"], autocommit=True, options="-c TimeZone=Asia/Tokyo") as conn:
            status = restore.status(conn, self.tenant)
        sentence = loss(start, out["restore_id"])
        self.assertEqual(status["restore_coverage"], [sentence])
        line, = status["restore_lines"]
        self.assertTrue(line.startswith(sentence + "; credentials replaced at "), line)
        self.assertTrue(line.endswith("; earlier owner and service credentials no longer authenticate"), line)


@unittest.skipUnless(test_restore.PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ServedAfterTheRestore(test_contained_restore_db.ContainedRestore):
    """BK-3 UNPROVEN on every surface of the restored ``upmsd``: contained, and after the scope's review."""

    def shown(self, conn, op, **args):
        out = self.send(conn, op, **args)
        self.assertIsNone(self.envelope(out)["error"], out)
        body = json.loads(out["result"])
        found = (body.get("restore_coverage") or body.get("coverage", {}).get("restore")) if op in (
            "expand", "search", "discover") else body.get("restore_coverage")
        self.assertEqual([line for line in out["content"].split("\n") if "may be missing" in line], found or [])
        return found or []

    def test_p92_BK3_every_affected_reply_gives_the_loss_sentence(self):
        held = self.direct("Synthetic record from before the archive.")
        path = self.archived(self.enable_archives())
        self.direct("Synthetic record that the archive lacks.")
        self.lose_and_restore(path)
        self.start_restored()
        self.acknowledge()
        start = utc(archive.validate(path, self.kit, os.path.join(self.root, "again"), pg_bin=test_restore.PG_BIN)
                    .manifest["cut_at"])
        expected = [loss(start, self.restore_id)]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (held,))[0]
        surfaces = (("expand", {"revision": held}), ("get_history", {"logical_id": logical}), ("get_evidence", {"item": held}),
                    ("get_overview", {"level": "L1"}), ("get_context", {}), ("discover", {}), ("search", {"query_text": held}))

        def check(conn, when):
            for op, args in surfaces:
                with self.subTest(op=op, when=when):
                    self.assertEqual(self.shown(conn, op, **args), expected)

        check(self.owner, "contained, first")
        later = self.direct("Synthetic record from after the restore.")
        check(self.owner, "contained, after another request")
        self.review(self.scope)
        # The waiting language detection now runs, and its barrier revokes a reply that is under way (§13.2).
        self.eventually(lambda: not self.sql("SELECT 1 FROM canonical.span WHERE revision_id = %s"
                                             " AND language_deferred IS NOT NULL", (later,)),
                        "the waiting language detection did not finish")
        agent = self.connection("mcp")
        self.ok(agent, "session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
        check(agent, "an agent after the review")
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (later,))[0]
        for conn in (self.owner, agent):
            self.assertEqual(self.shown(conn, "expand", revision=later), [])
            self.assertEqual(self.shown(conn, "get_history", logical_id=logical), [])


class Surfaces(test_deletion.DeletionFixture):
    """Every surface that states a gap, over restore records of each form that a build has left."""

    START = datetime(2026, 11, 20, 8, tzinfo=timezone(timedelta(hours=-6)))
    END = START + timedelta(hours=3)

    def restored(self, *, proof="proven", gap=None, unproven=None, archive=None, custody=None):
        identity = new_id()

        def write(txn):
            txn.insert("restore_record", {
                "restore_id": identity, "fault_class": "machine_loss" if archive else "corruption",
                "log_position_applied": 0, "proof": proof, "gap_interval": gap, "unproven_interval": unproven,
                "acknowledged_at": self.END if unproven else None, "archive_id": new_id() if archive else None})
            if archive:
                txn.insert("unresolved_copy", {"restore_id": identity, "archive_time": archive, "custody_at": custody,
                                               "state": "attested_none"})
        self.inst.committer.internal(write)
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = %s", (identity,))
        self.addCleanup(self.sql, "DELETE FROM canonical.unresolved_copy WHERE restore_id = %s", (identity,))
        return identity

    def interval(self, end=END):
        return Range(self.START, end, "[)")

    def logical(self, revision):
        return self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]

    def lines(self, op, conn=None, **args):
        """The restore lines of one answer. Its data and its text carry the same ones, each once."""
        out = self.send(conn or self.mcp, op, **args)
        self.assertIsNone(self.envelope(out)["error"], out)
        self.assertIsNotNone(out["result"], out)
        body = json.loads(out["result"])
        found = body.get("restore_coverage", body["coverage"].get("restore") if isinstance(body.get("coverage"), dict)
                         else None) or []
        self.assertEqual([line for line in out["content"].split("\n") if "may be missing" in line], found)
        return found

    def test_p92_every_surface_gives_each_applicable_wording_once(self):
        held = self.direct("a record from before the restores")
        fact = self.create()["revision_id"]
        start, end = utc(self.START), utc(self.END)
        both = self.restored(proof="unproven_acknowledged", gap=self.interval(), unproven=self.interval(), archive=self.START)
        proved = self.restored(gap=self.interval())
        no_gap_named = self.restored(proof="unproven_acknowledged", unproven=self.interval())
        expected = [grouped(loss(start, no_gap_named), 2, no_gap_named), ordinary(start, end, proved)]
        for conn in (self.mcp, self.connection("cli")):
            for op, args in (("expand", {"revision": held}), ("get_history", {"logical_id": self.logical(held)}),
                             ("get_evidence", {"item": held}), ("get_overview", {"level": "L1"}), ("get_context", {}),
                             ("get_overview", {"level": "L0"}), ("search", {"query_text": held}), ("discover", {}),
                             ("expand", {"revision": fact})):
                with self.subTest(op=op, args=args, agent=conn is self.mcp):
                    self.assertEqual(self.lines(op, conn, **args), expected)
        self.assertEqual(self.call(self.connection("cli"), "status")["result"]["restore_coverage"],
                         [loss(start, both), ordinary(start, end, proved), loss(start, no_gap_named)])

    def test_p100_a_named_predecessor_carries_the_restore_and_capture_gaps(self):
        identity = self.restored(gap=self.interval())
        expected = ordinary(utc(self.START), utc(self.END), identity)
        hidden = self.direct("private predecessor")
        owner = self.connection("cli")
        self.ok(owner, "add_restriction_tag", request_id=new_id(), target=hidden, tag="embargo")
        missing = new_id()
        named_gap = "captured session turns name a preceding turn that UPMS does not hold or you may not read"

        def turn(preceding):
            saved = capture.capture_turn(
                self.inst.committer, self.inst.store, principal=self.ids["owner"], session_id=self.mcp.session_id,
                transmitter=self.ids["services"]["capture"], role="agent", request_id=new_id(), scope=self.scope,
                text=b"A captured turn after the restore", marks=[], declarations=NONE,
                frame={"preceding_turn_refs": preceding})
            self.assertEqual(saved.outcome, "committed", saved.result)
            return saved.result["revision_id"]

        independent = turn([])
        self.assertEqual(self.lines("expand", revision=independent), [expected])
        self.assertEqual(self.lines("get_history", logical_id=self.logical(independent)), [expected])
        ref = turn([missing])
        for predecessor in (missing, hidden):
            self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = %s::jsonb WHERE revision_id = %s",
                     (json.dumps([predecessor]), ref))
            calls = (("expand", {"revision": ref}), ("get_evidence", {"item": ref}),
                     *(("get_history", {"logical_id": self.logical(ref), "detail": detail})
                       for detail in ("index", "excerpt", "full")))
            for reader in (self.mcp, owner):
                for op, args in calls:
                    with self.subTest(op=op, detail=args.get("detail"), reader=reader.transmitter_name):
                        out = self.send(reader, op, **args)
                        body = json.loads(out["result"])
                        notices = body.get("capture_gaps") if op != "expand" else body["coverage"]["capture"]["known_gaps"]
                        restore_lines = body.get("restore_coverage") if op != "expand" else body["coverage"].get("restore")
                        self.assertEqual(restore_lines, [expected])
                        self.assertEqual((notices or []).count(named_gap), 1)
                        self.assertEqual(out["content"].splitlines().count(named_gap), 1)
                        self.assertEqual(out["content"].splitlines().count(expected), 1)
                        for endpoint in (missing, hidden):
                            self.assertNotIn(endpoint, out["result"] + out["content"] + out["envelope"])

    def test_p92_records_of_older_builds_claim_what_they_show(self):
        """Builds before schema 19 wrote the unproven interval as the gap too, and no gap after a proved restore."""
        held = self.direct("a record from before the restores")
        start, end = utc(self.START), utc(self.END)
        unproven = self.restored(proof="unproven_acknowledged", gap=self.interval(), unproven=self.interval(), archive=self.START)
        custody = self.restored(archive=self.START, custody=self.END)
        committed = self.restored(archive=self.START)
        disordered = self.restored(archive=self.START, custody=self.START - timedelta(minutes=1))
        self.restored()                                      # a promoted copy: no archive and no gap
        # The kind of this one was never recorded. The bounds are, and the sentence claims no more than them.
        unknown = self.restored(gap=self.interval())
        equal = self.restored(gap=Range(self.START, self.START, "[]"))
        self.assertEqual(self.lines("get_history", logical_id=self.logical(held)), [
            loss(start, unproven), grouped(unknown_end(start, equal), 4, equal), ordinary(start, end, unknown)])
        self.assertEqual(self.ok(self.connection("cli"), "status")["restore_coverage"], [
            loss(start, unproven), *(unknown_end(start, rid) for rid in (custody, committed, disordered)),
            ordinary(start, end, unknown), unknown_end(start, equal)])

    def test_W122_restore_warnings_in_empty_and_repeated_offers_and_deletion_status(self):
        owner = self.connection("cli")
        deletions = [(owner, self.drop([self.direct("direct deletion")], owner)["deletion_id"]),
                     (self.mcp, self.drop([self.own("session deletion")], self.mcp)["deletion_id"])]
        self.direct("synthetic scheduled deletion")
        token, _, _ = self.preview({"scope": self.scope}, owner)
        scheduled = self.envelope(self.confirm(token, owner))["result"]["deletion_id"]
        self.assertEqual(self.state_of(scheduled), "scheduled")
        deletions.append((owner, scheduled))
        start, end = utc(self.START), utc(self.END)
        ordered = self.restored(gap=self.interval())
        self.restored(gap=restore._canonical_gap(self.START, self.START - timedelta(seconds=1)))
        legacy = self.restored(archive=self.START)
        unproven = self.restored(proof="unproven_acknowledged", unproven=self.interval())
        expected = [ordinary(start, end, ordered), grouped(unknown_end(start, legacy), 2, legacy), loss(start, unproven)]
        for reader in (owner, self.mcp):
            args = {"request_id": new_id(), "kind": "commitment", "key": new_id(), "value": "fixture",
                    "declarations": NONE}
            for _ in range(2):
                out = self.send(reader, "record_coordination", **args)
                self.assertIsNone(self.envelope(out)["error"], out)
                offer = json.loads(out["result"])["key_offer"]
                self.assertEqual(offer["similar_open_records"], [])
                self.assertEqual(offer.get("restore_coverage"), expected)
                self.assertEqual([line for line in out["content"].splitlines() if "may be missing" in line], expected)
            if reader is self.mcp:
                # An agent gets the existing budget-limited envelope if the warnings themselves cannot fit.
                limited = self.send(reader, "record_coordination", max_content=1, **args)
                self.assertEqual(self.envelope(limited)["status"], "budget_limited")
                self.assertIsNone(limited["result"])
                self.assertIsNone(limited["content"])
        for reader, identity in deletions:
            task = new_id()
            for _ in range(2):
                with self.subTest(channel=reader.transmitter_name):
                    self.assertEqual(self.lines("deletion_status", reader, deletion_id=identity, task_ref=task),
                                     expected)
        independent = self.direct("independent control")
        self.assertEqual(self.lines("expand", owner, revision=independent), [])
        self.assertEqual(self.lines("get_history", owner, logical_id=self.logical(independent)), [])
        self.assertEqual(self.lines("get_evidence", owner, item=independent), expected)

    def test_W122_offer_rechecks_the_gap_at_release(self):
        owner = self.connection("cli")
        rid = []
        original = self.inst.delivery.failpoints.hit

        def publish_gap(point):
            if point == "release.after_assemble_before_commit" and not rid:
                rid.append(self.restored(gap=self.interval(None)))
            original(point)

        with mock.patch.object(self.inst.delivery.failpoints, "hit", side_effect=publish_gap):
            out = self.send(owner, "record_coordination", request_id=new_id(), kind="commitment", key=new_id(),
                            value="fixture", declarations=NONE)
        self.assertIsNone(self.envelope(out)["error"], out)
        expected = unknown_end(utc(self.START), rid[0])
        self.assertEqual(json.loads(out["result"])["key_offer"].get("restore_coverage"), [expected])
        self.assertIn(expected, out["content"].splitlines())

    def test_W122_released_fresh_deletion_preview_carries_the_gap(self):
        owner = self.connection("cli")
        self.direct("changed scheduled deletion")
        identity = self.drop({"scope": self.scope}, owner)["deletion_id"]
        self.direct("added to the scope")
        test_deletion.DeletionCase.due(self, identity)
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "cancelled")
        rid = self.restored(gap=self.interval(None))
        expected = unknown_end(utc(self.START), rid)
        for _ in range(2):
            out = self.send(owner, "deletion_status", deletion_id=identity, fresh_preview=True)
            body = json.loads(out["result"])
            self.assertEqual(body["status"], "preview_changed")
            self.assertEqual(body.get("restore_coverage"), [expected])
            self.assertIn(expected, out["content"].splitlines())

    def test_p92_only_a_plain_record_that_began_later_is_outside(self):
        held = self.direct("a record that is corrected after the restore")
        first = self.restored(proof="unproven_acknowledged", gap=self.interval(), unproven=self.interval())
        between = self.direct("a record between two restores")
        second = self.restored(gap=self.interval())
        later = self.direct("a record after both restores")
        lost, gap = loss(utc(self.START), first), ordinary(utc(self.START), utc(self.END), second)
        for revision, expected in ((held, [lost, gap]), (between, [gap]), (later, [])):
            for op, args in (("expand", {"revision": revision}), ("get_history", {"logical_id": self.logical(revision)})):
                with self.subTest(op=op, expected=len(expected)):
                    self.assertEqual(self.lines(op, **args), expected)
        # Answers that can rest on older records: their status, basis, sources or new revision.
        corrected = self.envelope(self.send(self.connection("cli"), "correct", target_revision=held,
                                            replacement="a corrected text", request_id=new_id()))
        self.assertIsNone(corrected["error"], corrected)
        replacement = corrected["result"]["revision_id"]
        self.assertEqual(self.logical(replacement), self.logical(held))
        fact = self.create()["revision_id"]
        own = self.create(self.connection("cli"))["revision_id"]        # it names no source and follows no release
        self.assertEqual(self.sql("SELECT 1 FROM canonical.ancestry_edge WHERE child_revision = %s", (own,)), [])
        note = self.send(self.mcp, "save_checkpoint", request_id=new_id(), **fields(), declarations=NONE)
        note = self.envelope(note)["result"]["revision_id"]
        for op, args in (("expand", {"revision": replacement}), ("expand", {"revision": fact}),
                         ("expand", {"revision": own}), ("expand", {"revision": note}), ("get_history", {"logical_id": self.logical(note)}),
                         ("get_history", {"logical_id": self.logical(fact)}),
                         ("get_history", {"logical_id": self.logical(own)}), ("get_evidence", {"item": later})):
            with self.subTest(op=op, args=args):
                self.assertEqual(self.lines(op, **args), [lost, gap])

    def test_W122_sixty_gaps_of_each_wording_fit_and_only_applicable_gaps_are_counted(self):
        held = self.direct("a record from before all the restores")
        owner = self.connection("cli")
        identity = self.drop([self.direct("a separate deletion")], owner)["deletion_id"]
        agent_identity = self.drop([self.own("a session deletion")], self.mcp)["deletion_id"]
        singles = []
        # The latest commit has neither the earliest start nor the latest end.
        for n, day in enumerate((62, *range(60, 3, -1), 2, 3)):
            start = self.START + timedelta(days=day)
            end = start + timedelta(hours=1)
            known = self.restored(gap=Range(start, end, "[)"))
            unknown = self.restored(gap=Range(start, None, "[)"))
            unproven = self.restored(proof="unproven_acknowledged", unproven=Range(start, None, "[)"))
            singles.extend((ordinary(utc(start), utc(end), known), unknown_end(utc(start), unknown),
                            loss(utc(start), unproven)))
            if n == 0:
                latest_end = utc(end)
                between = self.direct("a record from after the first three restores")
        start = utc(self.START + timedelta(days=2))
        expected = [f"records committed in 60 gaps between {start} and {latest_end} may be missing (latest restore {known})",
                    grouped(unknown_end(start, unknown), 60, unknown), grouped(loss(start, unproven), 60, unproven)]
        offer = {"request_id": new_id(), "kind": "commitment", "key": new_id(), "value": "fixture", "declarations": NONE}
        surfaces = (("expand", {"revision": held}), ("get_history", {"logical_id": self.logical(held)}),
                    ("get_evidence", {"item": held}), ("get_overview", {"level": "L0"}), ("get_overview", {"level": "L1"}),
                    ("get_context", {}), ("search", {"query_text": held}), ("discover", {}),
                    ("record_coordination", offer))
        task = new_id()
        for op, args in surfaces + (("deletion_status", {"deletion_id": agent_identity}),):
            with self.subTest(op=op, args=args):
                out = self.send(self.mcp, op, task_ref=task, **args)
                envelope = self.envelope(out)
                self.assertIsNone(envelope["error"], envelope)
                self.assertIsNotNone(out["result"], envelope)
                sizes, bounds = envelope["sizes"], envelope["bounds"]
                self.assertLessEqual(sizes["content_ref"], bounds["class_limit"])
                self.assertLessEqual(sizes.get("structure_ref", 0), bounds.get("structure_limit", 0))
                body = json.loads(out["result"])
                if op == "record_coordination":
                    body = body["key_offer"]
                self.assertEqual(body.get("restore_coverage", body.get("coverage", {}).get("restore")
                                          if isinstance(body.get("coverage"), dict) else None), expected)
                self.assertEqual([line for line in out["content"].splitlines() if "may be missing" in line], expected)
                if op in ("get_overview", "record_coordination", "deletion_status"):
                    print(f"\nW-122 {op} {args.get('level', '')}: {sizes}; {bounds}", flush=True)
        self.assertEqual(self.lines("deletion_status", owner, deletion_id=identity), expected)
        self.assertEqual(self.ok(owner, "status")["restore_coverage"], singles)
        partial = [line.replace("60 gaps", "59 gaps").replace(latest_end, utc(self.START + timedelta(days=60, hours=1)))
                   for line in expected]
        self.assertEqual(self.lines("expand", owner, revision=between), partial)
        self.assertEqual(self.lines("get_history", owner, logical_id=self.logical(between)), partial)


class OmittedRequestNumber(test_deletion.DeletionFixture):
    """W-11 with Amendment 1, point 1: §6.2's refusal, and §13.1's entry for it."""

    adapter = True

    def state(self):
        """Every row of the store, the log and the files, without release entries, the position they take and the lease."""
        rows = {}
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            for schema, table in conn.execute(
                    "SELECT table_schema, table_name FROM information_schema.tables WHERE table_type = 'BASE TABLE'"
                    " AND table_schema IN ('canonical', 'serving', 'upms_meta') AND table_name <> 'release'").fetchall():
                rows[schema, table] = conn.execute(
                    f"SELECT count(*), md5(coalesce(string_agg(t, '' ORDER BY t), '')) FROM (SELECT"
                    f" (to_jsonb(x) - 'last_position' - 'last_committed_at' - 'lease_expiry')::text t FROM {schema}.\"{table}\" x"
                    " WHERE to_jsonb(x) ->> 'kind' IS DISTINCT FROM 'release') y").fetchone()
        files = sorted(os.path.join(root, name) for root, _, names in os.walk(self.cfg.objects) for name in names)
        return rows, self.inst.logged.log.head, files

    def entries(self, op):
        return self.sql("SELECT entry_kind, c_ref, e_ref, released_revisions, session_id FROM canonical.release"
                        " WHERE operation = %s ORDER BY commit_position", (op,))

    def test_p92_a_change_without_its_number_leaves_only_the_entry_of_its_refusal(self):
        owner, adapter = self.connection("cli"), self.connection("capture")
        held, other = self.direct("a record to change"), self.direct("a record to delete")
        fact = self.create()
        token, _, _ = self.preview([other], owner)
        auth = {"credential": self.secret["owner"].hex(), "reason": "Synthetic owner authorization"}
        none = {"declarations": NONE}
        calls = {
            "session_open": {"integration": {"name": "fixture", "build": "1"}},
            "capture_direct": {"text": "Synthetic fixture"},
            "capture_turn": {"session_id": self.mcp.session_id, "role": "user", "text": "Synthetic fixture"},
            "save_note": {"text": "Synthetic fixture", **none}, "save_checkpoint": {**fields(), **none},
            "add_rendering": {"of_revision": held, "of_span": 0, **none, "edits": [
                {"insert_at": 0, "text": "Synthetic", "link_ref": held, "basis": "Synthetic fixture"}]},
            "config_apply": {"digest": self.cfg.digest},
            "restore_resolve": {**auth, "position": 1, "choice": "set_aside"},
            "restore_review": {**auth, "scope": self.scope, "restore_id": new_id(), "entries": [],
                               "eligible_processors": [], "default_session_grant": {}},
            "backup_config_set": {**auth, "replica_enabled": False},
            "index_key_rotate": {}, "rebuild": {"tier": "E1"},
            "set_permissions": {"scope": self.scope, "entries": [], "expected_revision": 1},
            "set_scope_config": {"scope": self.scope, "eligible_processors": [], "expected_revision": 1},
            "set_session_grant": {"session_id": self.mcp.session_id, "rights": "r---"},
            "add_restriction_tag": {"target": held, "tag": "fixture"},
            "correct": {"target_revision": held, "replacement": "another text"},
            "redact": {"target_revision": held, "ranges": [[0, 1]]},
            "suppress": {"target": held}, "lift_suppression": {"target": held},
            "delete_preview": {"targets": [held]}, "delete_confirm": {"confirmation_token": token},
            "cancel_deletion": {"deletion_id": new_id()}, "deletion_attest": {"deletion_id": new_id()},
            "record_coordination": {"kind": "commitment", "key": "Synthetic fixture", "value": "v", **none},
            "close_coordination": {"revision": fact["revision_id"], "expected_revision": fact["revision_id"],
                                   "to_status": "fulfilled", **none},
        }
        before = self.state()
        seen = set()
        for op, args in calls.items():
            for name in daemon.OPERATIONS[op][0]:
                conn = {"cli": owner, "capture": adapter, "mcp": self.mcp}[name]
                session = self.mcp.session_id if name != "cli" else None
                if op == "session_open":
                    conn, session = self.connection("mcp"), None
                seen.add(op)
                with self.subTest(op=op, by=name):
                    earlier = self.entries(op)
                    reply = self.call(conn, op, **args)
                    enveloped = "error" not in reply
                    error = (self.envelope(reply["result"])["error"] or {}) if "envelope" in reply.get("result", {}) else reply
                    reason = {"index_key_rotate": "index_rotation", "rebuild": "rebuild"}.get(op, "request_id")
                    self.assertEqual((error.get("error"), error.get("reason")), ("plan_invalid", reason))
                    now = self.state()
                    self.assertEqual({k: v for k, v in now[0].items() if v != before[0][k]}, {})
                    self.assertEqual(now, before)
                    # §13.1: agents and attributable turns always, a direct owner only for an envelope.
                    accounted = enveloped or session is not None
                    added = self.entries(op)[len(earlier):]
                    self.assertEqual([(kind, content, released, by) for kind, content, _, released, by in added],
                                     [("size_only", 0, [], session)] if accounted else [])
                    self.assertTrue(all(size > 0 for _, _, size, _, _ in added))
                    earlier = self.entries(op)
                    with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                        failed = self.call(conn, op, **args)
                    self.assertEqual(failed, {"id": 7, "error": "release_unavailable"} if accounted else reply)
                    self.assertEqual((self.state(), self.entries(op)), (before, earlier))
        # No change is left out: every other operation reads, serves the protocol, or is exempt by §6.2.
        exempt = {"approve", "scope_key_rotate", "backup_run", "backup_reconcile", "restore_acknowledge",
                  "restore_attest_continuity", "restore_repair_payloads", "restore_prepare_live", "backup_inventory",
                  "backup_kit", "deletion_outside_answer"}
        reads_ = {"status", "hostcheck", "explain_capture", "backup_status", "explain_access", "expand", "deletion_status",
                  "deletion_outside_question", "restriction_tag_question", "get_history", "get_evidence", "get_overview", "get_context", "search",
                  "discover", "ping", "begin_send", "end_send"}
        workers = {op for op in daemon.OPERATIONS if op.startswith("index_")} - {"index_key_rotate"}
        self.assertEqual(set(daemon.OPERATIONS) - exempt - reads_ - workers, seen)

    def test_p100_the_restriction_question_is_a_read_and_binds_the_target(self):
        owner = self.connection("cli")
        held = self.direct("record for the restriction question")
        state = self.state()
        before = self.entries("restriction_tag_question")
        answer = self.ok(owner, "restriction_tag_question", target=held, tag="fixture")
        self.assertEqual((answer["target"], answer["tag"]), (held, "fixture"))
        self.assertEqual((self.state(), self.entries("restriction_tag_question")), (state, before))
        consent = tokens.verify(self.inst.server_key, answer["confirmation_token"],
                                kind="restriction_tag_confirmation", tenant=self.tenant,
                                principal=self.ids["owner"]).extra
        self.assertEqual((consent["target"], consent["tag"]), (held, "fixture"))
