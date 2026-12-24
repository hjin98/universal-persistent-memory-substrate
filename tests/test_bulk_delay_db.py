"""BULK-1 (evidence 1.89 §4.5; D4 0.85 §12.6): the delay, cancellation and re-evaluation of bulk
deletions. Time moves only by the injected database clock (``dbclock``), and only the daemon's own
purge loop executes a deletion. No stored time is rewritten."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import threading
from unittest.mock import patch

from upms import authz
from upms.ids import new_id

from .dbclock import InjectedClock
from .test_deletion import DeletionFixture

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
