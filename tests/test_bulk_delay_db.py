"""BULK-1 (evidence 1.90 §4.5; D4 0.86 §12.6): the delay, cancellation and re-evaluation of bulk
deletions. Time moves only by the injected database clock (``dbclock``), and only the daemon's own
purge loop executes a deletion. No stored time is rewritten."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import threading
from types import SimpleNamespace
from unittest.mock import patch

from psycopg.types.json import Jsonb

from upms import authz, deletion, reads
from upms.ids import new_id

from .dbclock import InjectedClock
from .test_deletion import DeletionFixture
from .test_lifecycle import NONE

HOUR = timedelta(hours=1)               # D4 §12.6: execute_at = confirmation time + 1 h
MINUTE, SECOND = timedelta(minutes=1), timedelta(seconds=1)
TAGS = ("bulk_first", "bulk_second", "bulk_three")


class BulkFixture(InjectedClock, DeletionFixture):
    start = datetime(2031, 3, 1, 12, tzinfo=timezone.utc)

    def setUp(self):
        type(self).start += timedelta(days=1)           # time never goes back within a database
        self.hold(self.start)
        self.restart()                                  # a daemon of its own for each test
        super().setUp()
        patcher = patch.dict(authz.TAG_SEMANTICS, dict.fromkeys(TAGS, lambda caller: True))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.owner = self.connection("cli")
        self.texts = {}
        self.schedule()
        self.addCleanup(self.halt)

    # The daemon's scheduler: the loop that ``start_workers`` starts, counted.

    def schedule(self):
        self.passes = 0
        tick = self.inst.purge.tick

        def counted(**kwargs):
            tick(**kwargs)
            self.passes += 1

        self.inst.purge.tick = counted
        self.loop = threading.Thread(target=self.d._purge_deletions, daemon=True)
        self.loop.start()

    def halt(self):
        self.d._stop.set()
        self.loop.join(60)
        self.assertFalse(self.loop.is_alive())

    def restart_daemon(self):
        self.halt()
        self.restart()
        self.owner = self.connection("cli")
        self.schedule()

    def scheduler_passes(self, count=3):
        """Complete ``count`` more scheduler passes that began at the present clock."""
        target = self.passes + 1 + count                # the running pass may have begun before
        self.wait(lambda: self.passes >= target)

    def wait(self, reached):
        pause = threading.Event()
        for _ in range(1200):
            if reached():
                return
            pause.wait(0.25)
        self.fail("the scheduler did not get there")

    # Population and observations.

    def events(self, count, tag=None):
        refs = []
        for _ in range(count):
            text = f"Synthetic bulk payload {new_id()}."
            ref = self.direct(text)
            self.texts[ref] = text
            refs.append(ref)
            if tag is not None:
                self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=ref, tag=tag)
        return refs

    def plan(self, tag):
        return {"plan": {"scope": self.ids["scope"], "tag": tag}}

    def confirmed(self, selection, targets, at, *, status):
        """Preview and confirm at ``at``; the receipt, its token and its request."""
        self.hold(at)
        token, items, _ = self.preview(selection, self.owner)
        self.assertEqual({item["revision_id"] for item in items if item["effect"] == "target"}, set(targets))
        request = new_id()
        receipt = self.receipt(token, request)
        self.assertEqual(receipt["status"], status)
        if status == "scheduled":
            self.assertEqual(datetime.fromisoformat(receipt["execute_at"]), at + HOUR)
        return receipt, token, request

    def receipt(self, token, request):
        out = self.envelope(self.confirm(token, self.owner, request))
        self.assertIsNone(out["error"], out)
        return out["result"]

    def cancel(self, identity):
        return self.envelope(self.send(self.owner, "cancel_deletion", deletion_id=identity, request_id=new_id()))

    def assert_cancelled(self, identity):
        out = self.cancel(identity)
        self.assertIsNone(out["error"], out)
        self.assertEqual(out["result"]["status"], "cancelled")

    def barriers(self, identity):
        """How many targets the deletion's barrier covers, and by how many commits."""
        return self.sql("SELECT count(*), count(DISTINCT commit_position) FROM canonical.tombstone"
                        " WHERE request_id = %s", (identity,))[0]

    def assert_served(self, refs):
        """The owner reads every text, and every payload object is still stored."""
        lost = []
        for ref in refs:
            out = self.expand(self.owner, revision=ref, detail="full")
            if self.texts[ref] not in (out.get("content") or "") or not self.inst.store.exists(ref):
                lost.append(ref)
        self.assertEqual(len(lost), 0, f"{len(lost)} of {len(refs)} targets are not served")

    def assert_untouched(self, identity, refs, *, state):
        """After scheduler passes at the present clock: ``state``, no barrier, nothing purged."""
        self.scheduler_passes()
        self.assertEqual(self.state_of(identity), state)
        self.assertEqual(self.barriers(identity), (0, 0))
        self.assertEqual(self.sql("SELECT barrier_position, barrier_at FROM canonical.deletion"
                                  " WHERE deletion_id = %s", (identity,)), [(None, None)])
        self.assert_served(refs)

    def assert_executed(self, identity, refs):
        """One barrier over the whole set, then every payload leaves."""
        self.wait(lambda: self.state_of(identity) != "scheduled")
        self.assertEqual(self.barriers(identity), (len(refs), 1))
        refused = self.envelope(self.ok(self.owner, "expand", revision=refs[0]))
        self.assertEqual(refused["error"], {"error": "not_found_or_unauthorized"})
        self.wait(lambda: self.state_of(identity) in ("purged_live", "managed_complete", "complete"))
        self.assertEqual(sum(self.inst.store.exists(ref) for ref in refs), 0)

    def assert_waits_and_can_be_cancelled(self, selection, targets):
        identity = self.confirmed(selection, targets, self.start, status="scheduled")[0]["deletion_id"]
        self.hold(self.start + HOUR - SECOND)
        self.restart_daemon()                   # a start takes nothing as due before its time
        self.assert_untouched(identity, targets, state="scheduled")
        self.assert_cancelled(identity)
        self.hold(self.start + HOUR + SECOND)
        self.assert_untouched(identity, targets, state="cancelled")

    def assert_proceeds_at_confirmation(self, targets):
        receipt = self.confirmed(targets, targets, self.start, status="serving_blocked")[0]
        self.assertNotIn("execute_at", receipt)
        self.assert_executed(receipt["deletion_id"], targets)


class ThousandEvents(BulkFixture):
    def test_BULK1_thousand_events_wait_for_their_hour_through_retry_restart_cancel_and_change(self):
        first, second = self.events(1000, TAGS[0]), self.events(1000, TAGS[1])
        extra = self.events(2)
        start = self.start

        # First deletion: retried, then upmsd restarted, then retried again.
        receipt, token, request = self.confirmed(self.plan(TAGS[0]), first, start, status="scheduled")
        one = receipt["deletion_id"]
        self.hold(start + 5 * MINUTE)
        self.assertEqual(self.receipt(token, request)["execute_at"], receipt["execute_at"])
        self.restart_daemon()
        self.hold(start + 10 * MINUTE)
        again = self.receipt(token, request)
        self.assertEqual((again["deletion_id"], again["execute_at"]), (one, receipt["execute_at"]))
        self.assert_untouched(one, first[:20], state="scheduled")

        # Second: cancelled 30 minutes after its confirmation.
        two = self.confirmed(self.plan(TAGS[1]), second, start + 10 * MINUTE, status="scheduled")[0]["deletion_id"]
        self.hold(start + 40 * MINUTE)
        self.assert_cancelled(two)

        # Third: a record that its plan matches is committed before it is due.
        three = self.confirmed(self.plan(TAGS[1]), second, start + 41 * MINUTE, status="scheduled")[0]["deletion_id"]
        self.hold(start + 50 * MINUTE)
        added, = self.events(1, TAGS[1])

        # The first is untouched up to its hour, and executes when the hour has passed.
        self.hold(start + HOUR - SECOND)
        self.assert_untouched(one, first, state="scheduled")
        self.hold(start + HOUR + SECOND)
        self.assert_executed(one, first)

        # The second never executes; the third is cancelled at its own hour with a fresh preview.
        due = start + 41 * MINUTE + HOUR
        self.hold(due - SECOND)
        self.assert_untouched(two, second[:20], state="cancelled")
        self.assert_untouched(three, second[:20], state="scheduled")
        self.hold(due + SECOND)
        self.wait(lambda: self.state_of(three) != "scheduled")
        self.assert_untouched(three, [*second, added], state="cancelled")
        self.assertEqual(self.status(three, self.owner)["reason"], "preview_changed")
        fresh = json.loads(self.send(self.owner, "deletion_status", deletion_id=three, fresh_preview=True)["result"])
        self.assertEqual({item["revision_id"] for item in fresh["items"]}, {*second, added})

        # An explicit deletion of three revisions proceeds at confirmation. The clock stands still.
        three_refs = [added, *extra]
        now = due + 5 * MINUTE
        small = self.confirmed(three_refs, three_refs, now, status="serving_blocked")[0]
        self.assertNotIn("execute_at", small)
        self.assert_executed(small["deletion_id"], three_refs)

        # Fourth: unchanged at its hour. From execute_at on it is too late to cancel it.
        now += 5 * MINUTE
        four = self.confirmed(self.plan(TAGS[1]), second, now, status="scheduled")[0]["deletion_id"]
        self.hold(now + HOUR - SECOND)
        self.assert_untouched(four, second, state="scheduled")
        self.hold(now + HOUR)
        self.assertEqual(self.cancel(four)["error"], {"error": "deletion_too_late"})
        self.hold(now + HOUR + SECOND)
        self.assert_executed(four, second)


class Classification(BulkFixture):
    """The boundary fixtures in a scope that holds more, each confirmed separately."""

    def test_BULK1_plan_of_three_in_a_larger_scope_waits(self):
        self.events(10)
        self.assert_waits_and_can_be_cancelled(self.plan(TAGS[2]), self.events(3, TAGS[2]))

    def test_BULK1_explicit_101_wait_and_100_proceed(self):
        self.events(10)
        units = self.events(101)
        self.assert_waits_and_can_be_cancelled(units, units)
        self.assert_proceeds_at_confirmation(units[:100])

    def test_BULK1_explicit_five_of_a_larger_scope_proceed(self):
        self.events(10)
        self.assert_proceeds_at_confirmation(self.events(5))


class WholeScope(BulkFixture):
    def test_BULK1_explicit_whole_scope_of_five_waits(self):
        units = self.events(5)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE kind = 'event'"), [(5,)])
        self.assert_waits_and_can_be_cancelled(units, units)


class WholeScopeBoundary(BulkFixture):
    """W-40 (Amendment 10, question 1; D4 §12.6, R-12): an explicit deletion waits when, in at least one scope
    that it touches, it removes every event, checkpoint, rendering and coordination record that the requester
    can read there, and there is at least one."""

    WAITS, AT_ONCE = (True, 3600), (False, 0)           # what a preview states: bulk, and its delay in seconds

    def setUp(self):
        super().setUp()
        self.hide_earlier_records()

    def page(self, operation, conn=None, **args):
        """One reply that holds the whole preview: the envelope and the body."""
        reply = self.send(conn or self.owner, operation, **args)
        return self.envelope(reply), json.loads(reply["result"]) if reply["result"] else None

    def previewed(self, targets, conn=None):
        envelope, body = self.page("delete_preview", conn, targets=targets, request_id=new_id())
        self.assertIsNone(envelope["error"], envelope)
        return body

    def stated(self, body):
        return body["bulk"], body["delay_seconds"]

    def assert_classified(self, targets, expected, conn=None):
        """The preview states the class, and the confirmation does what it states."""
        body = self.previewed(targets, conn)
        self.assertEqual(self.stated(body), expected)
        receipt = self.envelope(self.confirm(body["confirmation_token"], conn or self.owner))["result"]
        self.assertEqual(receipt["status"], "scheduled" if expected == self.WAITS else "serving_blocked")
        if expected == self.WAITS:
            self.assertEqual(datetime.fromisoformat(receipt["execute_at"]), self.start + HOUR)
            self.assert_cancelled(receipt["deletion_id"])

    def test_p31_W40_ab_a_rendering_goes_with_its_event_and_a_note_stays(self):
        source = self.own("the only event")
        self.applied_rendering(source)
        self.assert_classified([source], self.WAITS)
        self.own("an independent note")
        self.assert_classified([source], self.AT_ONCE)

    def test_p31_W40_c_a_hidden_record_changes_no_answer(self):
        notes = [self.own("one of all it can read"), self.own("the other")]

        def answers():
            """Every field of every reply, except the identities, tokens and sizes that differ in any two calls."""
            seen = []

            def keep(value, names=("result_id", "deletion_id", "confirmation_token", "release_id")):
                if isinstance(value, dict):
                    return {k: keep(v) for k, v in value.items() if k not in names}
                return [keep(v) for v in value] if isinstance(value, list) else value

            envelope, body = self.page("delete_preview", self.mcp, targets=notes, request_id=new_id())
            seen.append((envelope["error"], envelope["counts"], envelope["next_calls"], keep(body)))
            confirmed = self.envelope(self.confirm(body["confirmation_token"], self.mcp))
            identity = confirmed["result"]["deletion_id"]
            seen.append((confirmed["error"], keep(confirmed["result"])))
            cancelled = self.envelope(self.send(self.mcp, "cancel_deletion", deletion_id=identity,
                                                request_id=new_id()))
            seen.append((cancelled["error"], keep(cancelled["result"])))
            return seen

        alone = answers()
        self.assertEqual(self.stated(alone[0][3]), self.WAITS)
        self.assertEqual((alone[1][1]["status"], alone[2][1]["status"]), ("scheduled", "cancelled"))
        hidden = self.own("a record that the session cannot read")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (hidden,))
        self.assertEqual(answers(), alone)

    def test_p31_W40_d_only_the_four_kinds_count(self):
        saved = self.create(value="the only coordination record")
        target, key = saved["revision_id"], saved["key_id"]
        self.assert_classified([target], self.WAITS)
        self.assert_classified([target, key], self.WAITS)
        # A key entry is nothing that a whole scope consists of, whether the record beside it can be read or not.
        self.assertEqual(self.stated(self.previewed([key])), self.AT_ONCE)
        with self.subTest("synthetic empty scope"), patch.object(deletion, "_remains", return_value=False):
            self.assertEqual(self.stated(self.previewed([key])), self.AT_ONCE)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (target,))
        with self.subTest("real hidden record"):
            caller = authz.Caller(self.ids["owner"])
            with reads.read_snapshot(self.core_dsn) as conn:
                self.assertFalse(authz.readable(conn, caller, target))
            self.assertEqual(self.stated(self.previewed([key])), self.AT_ONCE)

    def test_p31_W40_checkpoints_and_coordination_records_count_as_left(self):
        kinds = {"checkpoint": lambda: self.checkpoint(declarations=NONE)["result"]["revision_id"],
                 "coordination": lambda: self.create(value="a coordination record")["revision_id"]}
        for name, save in kinds.items():
            with self.subTest(name):
                self.hide_earlier_records()
                left, note = save(), self.own("a note beside it")
                self.assertEqual(self.stated(self.previewed([note])), self.AT_ONCE)
                self.assertEqual(self.stated(self.previewed([left])), self.AT_ONCE)
                self.assertEqual(self.stated(self.previewed([left, note])), self.WAITS)

    def test_p31_W40_every_scope_that_the_deletion_touches_is_judged(self):
        """A rendering may stand in another scope than its event, and goes with it."""
        source = self.own("an event beside another")
        self.own("the other event")
        copy = self.applied_rendering(source)
        self.assertEqual(self.stated(self.previewed([source])), self.AT_ONCE)
        self.move(copy, self.second_scope())
        self.assert_classified([source], self.WAITS)
        with patch.object(deletion, "graph", SimpleNamespace(NODES=1)):     # also where the preview has no room for it
            body = self.previewed([source])
        self.assertEqual([item["revision_id"] for item in body["items"]], [source])
        self.assertEqual(self.stated(body), self.WAITS)
        self.move(self.own("a note beside the rendering"), self.scope_of(copy))
        self.assertEqual(self.stated(self.previewed([source])), self.AT_ONCE)

    def second_scope(self):
        """Another principal's scope, which the owner may read: a personal scope is one to a principal."""
        scope = new_id()
        changes = {"scope": {"owner": self.ids["services"]["recovery"]}, "scope_config": {}, "epoch": {}, "permission_revision": {
            "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}}
        for table, change in changes.items():
            self.sql(f"INSERT INTO canonical.{table} SELECT (jsonb_populate_record(s, %s)).*"
                     f" FROM canonical.{table} s WHERE scope_id = %s ORDER BY commit_position DESC LIMIT 1",
                     (Jsonb({"scope_id": scope, **change}), self.ids["scope"]))
        return scope

    def move(self, revision, scope):
        self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (scope, revision))

    def scope_of(self, revision):
        return self.sql("SELECT home_scope FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]

    def assert_reclassified(self, target, before, change, after):
        """A preview's class changes before its confirmation; a second preview is re-delivered by reference."""
        first, second = self.previewed([target]), self.previewed([target])
        self.assertEqual([self.stated(body) for body in (first, second)], [before] * 2)
        change()
        envelope, body = self.page("delete_preview", preview_ref=second["result_id"])
        self.assertEqual((envelope["error"], body), ({"error": "preview_changed"}, None))
        envelope, fresh = self.page("delete_confirm", confirmation_token=first["confirmation_token"],
                                    request_id=new_id())
        self.assertEqual((envelope["error"], fresh["status"]), ({"error": "preview_changed"}, "preview_changed"))
        self.assertEqual(self.stated(fresh), after)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE target_revisions ? %s",
                                  (target,)), [(0,)])
        receipt = self.receipt(fresh["confirmation_token"], new_id())
        self.assertEqual(receipt["status"], "scheduled" if after == self.WAITS else "serving_blocked")

    def test_p31_W40_e_the_last_note_beside_it_goes_before_the_confirmation(self):
        target, other = self.own("stays for now"), self.own("removed in between")
        self.assert_reclassified(target, self.AT_ONCE, lambda: self.assertEqual(
            self.drop([other], self.owner)["status"], "serving_blocked"), self.WAITS)

    def test_p31_W40_f_a_note_is_added_before_the_confirmation(self):
        target = self.own("the only note")
        self.assert_reclassified(target, self.WAITS, lambda: self.own("another note"), self.AT_ONCE)

    def test_p31_W40_the_delay_that_was_shown_is_bound(self):
        """A program with another delay takes neither the token nor the reference of the old preview."""
        target = self.own("the only note")
        first, second = self.previewed([target]), self.previewed([target])
        with patch.object(deletion, "DELAY", 2 * HOUR):
            envelope, body = self.page("delete_preview", preview_ref=second["result_id"])
            self.assertEqual((envelope["error"], body), ({"error": "preview_changed"}, None))
            envelope, fresh = self.page("delete_confirm", confirmation_token=first["confirmation_token"],
                                        request_id=new_id())
            self.assertEqual(envelope["error"], {"error": "preview_changed"})
            self.assertEqual(self.stated(fresh), (True, 7200))

    def test_p31_W40_g_an_unrelated_note_does_not_stop_a_waiting_deletion(self):
        target = self.own("the only note")
        self.texts[target] = "the only note"
        identity = self.confirmed([target], [target], self.start, status="scheduled")[0]["deletion_id"]
        self.hold(self.start + 30 * MINUTE)
        added, = self.events(1)
        self.hold(self.start + HOUR - SECOND)
        self.assert_untouched(identity, [target, added], state="scheduled")
        self.hold(self.start + HOUR + SECOND)
        self.assert_executed(identity, [target])
        self.assert_served([added])

    def test_p31_W40_g_a_new_dependency_or_another_grant_still_stops_it(self):
        def cite(target):
            self.own("cites it", declarations=[{"kind": "referent", "mention": "it", "referent_ref": target}])

        def regrant(_):
            self.own("an unrelated note")
            self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")

        for number, change in enumerate((cite, regrant)):
            with self.subTest(change.__name__):
                now = self.start + number * 2 * HOUR
                self.hold(now)
                self.hide_earlier_records()
                target = self.own("the only note")
                receipt = self.drop([target], self.mcp)
                self.assertEqual(receipt["status"], "scheduled")
                identity = receipt["deletion_id"]
                change(target)
                self.hold(now + HOUR + SECOND)
                self.wait(lambda: self.state_of(identity) != "scheduled")
                self.assertEqual((self.state_of(identity), self.barriers(identity)), ("cancelled", (0, 0)))
                self.assertEqual(self.status(identity, self.mcp)["reason"], "preview_changed")
                # The preview that comes with the cancellation is judged anew, and its token holds.
                _, fresh = self.page("deletion_status", self.mcp, deletion_id=identity, fresh_preview=True)
                self.assertEqual(self.stated(fresh), self.AT_ONCE)
                done = self.envelope(self.confirm(fresh["confirmation_token"], self.mcp))
                self.assertEqual(done["result"]["status"], "serving_blocked")
