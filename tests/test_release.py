"""Release records, release rights, barriers and exposure (D4 §13; evidence T02, T63 parts)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
from time import monotonic, sleep
from unittest.mock import patch

import psycopg

from upms import crypto, release, sessions
from upms.authz import Caller
from upms.errors import UpmsError
from upms.ids import new_id

from .base import TenantCase
from .test_committer import allow, write_note


class Releases(TenantCase):
    def p29_sending(self, scope):
        right = new_id()
        self.committer.internal(lambda t: release.register_worker(
            t, attempt=right, segment=new_id(), process_id="p1", scope=scope, epoch=0))
        self.addCleanup(release.process_exited, self.committer, right)
        return right

    def p29_barriers(self, *scopes):
        def mark(txn):
            for scope in scopes:
                self.committer.note_barrier(txn.conn, scope, 1)
        self.committer.internal(mark)
        return {scope: 1 for scope in scopes}

    def test_p29_one_barrier_time_per_commit_and_no_end_after_rollback(self):
        a, b = new_id(), new_id()
        first, second = self.p29_sending(a), self.p29_sending(b)
        conn = self.committer._connection()
        transaction = conn.transaction
        before = monotonic()
        self.p29_barriers(a, b)
        starts = self.sql("SELECT barrier_epochs_at_check -> 'barrier_at' ->> key"
                          " FROM canonical.release_right, jsonb_object_keys("
                          " barrier_epochs_at_check -> 'barrier_at') key"
                          " WHERE right_id = ANY(%s)", ([first, second],))
        self.assertEqual(len(starts), 2)
        self.assertEqual(starts[0], starts[1])
        self.assertLessEqual(before, float(starts[0][0].split()[1]))
        self.assertLessEqual(float(starts[0][0].split()[1]), monotonic())

        @contextmanager
        def refused():
            with transaction():
                yield
                raise RuntimeError("commit refused")

        with patch.object(conn, "transaction", refused), self.assertRaisesRegex(RuntimeError, "commit refused"):
            release.process_exited(self.committer, first)
        self.assertEqual(self.state(first), "sending")
        self.assertNotIn(first, self.committer.right_ends)
        release.process_exited(self.committer, first)
        self.assertIn(first, self.committer.right_ends)

    def test_p29_two_waiters_keep_the_first_answer_in_either_order(self):
        for first, second in (("failed", "clear"), ("clear", "failed")):
            with self.subTest(first=first):
                scope = new_id()
                right = self.p29_sending(scope)
                self.p29_barriers(scope)
                queued = Event()

                def answer_later():
                    with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                        queued.set()
                        return release._answer(conn, self.committer, scope, 1, [right], second)

                with ThreadPoolExecutor(max_workers=1) as pool, psycopg.connect(self.core_dsn) as conn:
                    self.assertEqual(release._answer(conn, self.committer, scope, 1, [right], first), first)
                    later = pool.submit(answer_later)
                    self.assertTrue(queued.wait(5))
                    conn.commit()
                    self.assertEqual(later.result(5), first)
                answer, = self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                   " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right))
                self.assertEqual(answer, (first,))

    def test_p29_each_scope_uses_its_own_barrier_deadline(self):
        older, newer = new_id(), new_id()
        first, second = self.p29_sending(older), self.p29_sending(newer)
        self.p29_barriers(older)
        # Place the older commit more than two seconds back without a timed sleep.
        self.sql("UPDATE canonical.release_right SET barrier_epochs_at_check = jsonb_set("
                 " barrier_epochs_at_check, ARRAY['barrier_at', %s], to_jsonb(%s::text)) WHERE right_id = %s",
                 (f"{older}:1", f"{release.process.boot()} {monotonic() - 3}", first))
        self.p29_barriers(newer)
        for right in (first, second):
            release.process_exited(self.committer, right)
        with self.assertRaises(UpmsError) as error:
            release.wait_for_senders(self.committer, {older: 1, newer: 1})
        self.assertEqual(error.exception.code, "barrier_deadline_failed")
        for scope, right, outcome in ((older, first, "failed"), (newer, second, "clear")):
            self.assertEqual(self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                      " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right)),
                             [(outcome,)])
        release.wait_for_senders(self.committer, {older: 1, newer: 1})

    def test_p29_a_short_poll_does_not_answer_an_open_barrier(self):
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        answer = ("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                  " FROM canonical.release_right WHERE right_id = %s")
        with self.assertRaises(UpmsError) as error:
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=0)
        self.assertEqual(error.exception.code, "barrier_deadline_failed")
        self.assertEqual(self.sql(answer, (f"{scope}:1", right)), [(None,)])
        release.process_exited(self.committer, right)
        release.wait_for_senders(self.committer, cutoff)
        self.assertEqual(self.sql(answer, (f"{scope}:1", right)), [("clear",)])

    def test_p29r_a_stalled_poll_does_not_answer_an_open_barrier(self):
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        with patch.object(release, "connect", side_effect=psycopg.OperationalError("stalled")):
            with self.assertRaises(UpmsError) as error:
                release.wait_for_senders(self.committer, cutoff, deadline_seconds=0)
        self.assertEqual(error.exception.code, "barrier_deadline_failed")
        self.assertFalse(self.committer.barriers[scope, 1].timed_out, "the poll spoke for a barrier with time left")
        release.process_exited(self.committer, right)
        release.wait_for_senders(self.committer, cutoff)
        self.assertEqual(self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                  " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right)),
                         [("clear",)])

    def test_p29r2_a_look_from_before_the_deadline_does_not_store_a_failure(self):
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        began = self.committer.barriers[scope, 1].began
        blocking, looks = release._blocking, []

        def look(*args):
            found = blocking(*args)
            looks.append(found)
            if len(looks) == 1:                 # the right ends in time, and this look arrives too late
                release.process_exited(self.committer, right)
                self.assertLess(self.committer.right_ends[right], began + release.BARRIER_DEADLINE_SECONDS)
                sleep(max(0, began + release.BARRIER_DEADLINE_SECONDS + 0.05 - monotonic()))
            return found

        with patch.object(release, "_blocking", look):
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=release.BARRIER_DEADLINE_SECONDS + 1)
        self.assertTrue(looks[0])
        self.assertEqual(self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                  " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right)),
                         [("clear",)])

    def test_p29r3_an_end_during_the_settling_is_seen_by_the_last_word(self):
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        deadline = self.committer.barriers[scope, 1].began + release.BARRIER_DEADLINE_SECONDS

        def settling(*_):                       # the right ends in time, and the slow look finds nothing to do
            if right not in self.committer.right_ends:
                release.process_exited(self.committer, right)
                self.assertLess(self.committer.right_ends[right], deadline)
                sleep(max(0, deadline + 0.05 - monotonic()))
            return False

        # The caller's own patience is not the subject here.
        with patch.object(release, "settle_exited", settling), patch.object(release, "ANSWER_WRITE_SECONDS", 5):
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=release.BARRIER_DEADLINE_SECONDS)
        self.assertEqual(self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                  " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right)),
                         [("clear",)])

    def test_p39r_a_fence_that_was_seen_clear_in_time_stays_so_after_a_pause(self):
        """D4 §13.2 (F-GP39-06): the end's time is not known here, as after a restart; the look itself came in time."""
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        deadline = self.committer.barriers[scope, 1].began + release.BARRIER_DEADLINE_SECONDS
        release.process_exited(self.committer, right)
        self.committer.right_ends.clear()
        looks, paused, blocking = [], [], release._blocking

        class Barriers(dict):
            def get(barriers, *key):
                if looks and not paused:        # after the look and before the verdict
                    paused.append(sleep(max(0, deadline + 0.05 - monotonic())))
                return super().get(*key)

        def look(*args):
            looks.append(blocking(*args))
            self.assertLess(monotonic(), deadline)
            return looks[-1]

        with (patch.object(release, "_blocking", look), patch.object(release, "ANSWER_WRITE_SECONDS", 5),
              patch.object(self.committer, "barriers", Barriers(self.committer.barriers))):
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=release.BARRIER_DEADLINE_SECONDS)
        self.assertEqual((looks, len(paused)), ([False], 1))
        self.assertEqual(self.sql("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                                  " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right)),
                         [("clear",)])

    def test_p29r_a_late_failure_is_stored_before_an_exit_is_settled(self):
        scope = new_id()
        right = self.p29_sending(scope)
        cutoff = self.p29_barriers(scope)
        self.sql("UPDATE canonical.release_right SET barrier_epochs_at_check = jsonb_set("
                 " barrier_epochs_at_check, ARRAY['barrier_at', %s], to_jsonb(%s::text)) WHERE right_id = %s",
                 (f"{scope}:1", f"{release.process.boot()} {monotonic() - 3}", right))
        stored, answer = [], ("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                              " FROM canonical.release_right WHERE right_id = %s", (f"{scope}:1", right))

        def settle(*args):
            stored.append(self.sql(*answer))
            release.process_exited(self.committer, right)
            return True

        with patch.object(release, "settle_exited", settle):
            with self.assertRaises(UpmsError) as error:
                release.wait_for_senders(self.committer, cutoff)
            self.assertEqual((error.exception.code, stored, self.sql(*answer)),
                             ("barrier_deadline_failed", [[("failed",)]], [("failed",)]))
        release.wait_for_senders(self.committer, cutoff)

    def note(self, marker="n", tags=None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                                     logical_args={"m": new_id()}, result_scope=scope, authorize=allow,
                                     apply=lambda t: write_note(t, owner=owner, scope=scope, marker=marker)
                                     ).result["revision_id"]

    def state(self, right):
        return self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]

    def held(self):
        return release.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c1", process_id="p1")

    def test_release_flow(self):
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall",
                           items=[item])
        self.assertEqual((r["released"], self.state(h.right_id)), ([item], "committed"))
        self.assertEqual(self.sql("SELECT kind FROM canonical.record WHERE revision_id = %s",
                                  (r["release_id"],)), [("release",)])
        release.begin_send(self.committer, h.right_id)
        release.end_send(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "sent")

    def test_p55c_U7_an_answer_is_finished_in_its_time_and_then_only_sent(self):
        """D4 §15 (Amendment 15): the commit of the release fixes the bytes, so it needs the time of what they hold. What
        only begins, ends or cancels a right opens nothing: no old attempt can refuse it."""
        item, now, caller = self.note(), [100.0], Caller(self.ids["owner"])
        cache = crypto.KeyCache(clock=lambda: now[0])
        late = {"error": "payload_unavailable", "reason": "key_deadline"}

        def refused(call, *args, **options):
            with self.assertRaises(UpmsError) as error:
                call(self.committer, *args, caller=caller, operation="recall", **options)
            self.assertEqual(error.exception.to_dict(), late)

        def done(call, *args, **options):
            try:
                call(self.committer, *args, **options)
            except UpmsError as error:
                self.fail(f"an old attempt refused {call.__name__}: {error.to_dict()}")

        with patch.object(self.committer, "key_cache", cache), cache.attempt() as work:
            work.check()
            sent = self.held()
            release.commit(self.committer, sent, caller=caller, operation="recall", items=[item])
            now[0] += 60                                            # after the check: the finished bytes may go
            done(release.begin_send, sent.right_id)
            done(release.end_send, sent.right_id)
            self.assertEqual(self.state(sent.right_id), "sent")
            other = self.held()                                     # and here the build ends late
            count = "SELECT count(*) FROM canonical.release"
            before = self.sql(count)
            refused(release.commit, other, items=[item])
            entry = {"home_scope": self.ids["scope"], "e_ref": 1, "unit": "u"}
            refused(release.account, release_id=new_id(), **entry)
            self.assertEqual((self.sql(count), self.state(other.right_id)), (before, "held"))
            done(release.cancel, other.right_id)
            self.assertNotEqual(self.state(other.right_id), "held")
            done(release.account, caller=caller, operation="recall", release_id=new_id(), answer=False, **entry)
            self.assertEqual(self.sql(count), [(before[0][0] + 1,)])

    def test_unreadable_items_are_withheld(self):
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["services"]["cli"]), operation="recall",
                           items=[item, "absent"])
        self.assertEqual((r["released"], r["withheld"]), ([], [item, "absent"]))

    def test_barrier_fences_unsent_rights(self):                       # T02 part
        item = self.note()
        held, committed = self.held(), self.held()
        release.commit(self.committer, committed, caller=Caller(self.ids["owner"]), operation="recall",
                       items=[item])
        fenced = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).fenced
        self.assertEqual(set(fenced), {held.right_id, committed.right_id})
        with self.assertRaises(UpmsError) as e:
            release.begin_send(self.committer, committed.right_id)
        self.assertEqual(e.exception.code, "release_revoked")
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, held, caller=Caller(self.ids["owner"]), operation="recall",
                           items=[item])
        self.assertEqual(e.exception.code, "release_revoked")
        # A right taken after the barrier is not fenced by it.
        later = self.held()
        release.commit(self.committer, later, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, later.right_id)
        release.end_send(self.committer, later.right_id)

    def test_barrier_waits_for_senders_and_fails_at_deadline(self):
        item = self.note()
        h = self.held()
        release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, h.right_id)
        cutoff = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).cutoff
        t = [0.0]
        with self.assertRaises(UpmsError) as e:
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=1.0,
                                     clock=lambda: t[0], sleep=lambda s: t.__setitem__(0, t[0] + 0.5))
        self.assertEqual(e.exception.code, "barrier_deadline_failed")
        release.connection_lost(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "uncertain")            # still blocking
        with self.assertRaises(UpmsError):
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)
        release.process_exited(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "aborted")
        release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)

    def test_barrier_does_not_wait_for_newer_rights(self):              # F-I7-03
        item = self.note()
        older = self.held()
        release.commit(self.committer, older, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, older.right_id)
        cutoff = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).cutoff
        with self.assertRaises(UpmsError):                   # the older sender still blocks
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)
        with self.assertRaises(UpmsError) as blocked:        # and with it every new release (Amendment 4)
            self.held()
        self.assertEqual(blocked.exception.code, "release_unavailable")
        with self.assertRaises(UpmsError) as failed:         # the barrier itself has now run out of time
            release.wait_for_senders(self.committer, cutoff)
        self.assertEqual(failed.exception.code, "barrier_deadline_failed")
        release.end_send(self.committer, older.right_id)
        newer = self.held()                                  # taken after the barrier
        release.commit(self.committer, newer, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, newer.right_id)
        release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)   # the newer one does not
        release.end_send(self.committer, newer.right_id)

    def test_epochs_moved_since_check_are_revalidated(self):
        item = self.note()
        h = self.held()
        self.note()                                                        # advances only the evidence epoch
        self.sql("UPDATE canonical.epoch SET barrier_epoch = barrier_epoch + 1 WHERE scope_id = %s",
                 (self.ids["scope"],))
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        self.assertEqual(r["released"], [item])
        recorded = self.sql("SELECT barrier_epochs_at_check FROM canonical.release_right WHERE right_id = %s",
                            (h.right_id,))[0][0]
        self.assertEqual(recorded, {self.ids["scope"]: self.sql(
            "SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.ids["scope"],))[0][0]})

    def test_exposure_edge_covers_the_groups_releases(self):           # §13.3
        s = sessions.session_open(self.committer, owner=self.ids["owner"], transmitter=self.ids["services"]["mcp"],
                                  request_id=new_id(), integration_name="codex", integration_build="t",
                                  binding="conservative").result
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"], s["session_id"]),
                           operation="recall", items=[item])
        owner, scope = self.ids["owner"], self.ids["scope"]
        note = {}

        def write(t):
            note.update(write_note(t, owner=owner, scope=scope, marker="from session"))
            release.exposure_edge(t, note["revision_id"], s["session_id"])
            return note

        w = self.committer.commit(principal=owner, request_id=new_id(), operation="save_note",
                                  logical_args={}, result_scope=scope, authorize=allow, apply=write)
        parent = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
                          " AND edge_kind = 'exposed_to_session_releases'", (note["revision_id"],))[0][0]
        group, pos = parent.removeprefix("releases:").rsplit("@", 1)
        self.assertEqual((group, int(pos)), (s["group_id"], w.position))
        with psycopg.connect(self.core_dsn) as c:
            self.assertIn(r["release_id"], release.releases_covered(c, group, int(pos), self.tenant))
            self.assertNotIn(r["release_id"], release.releases_covered(c, group, r["position"] - 1, self.tenant))



class TenantBinding(TenantCase):

    """F-I4-05 and F-I4-06: sessions and release rights stay inside their tenant."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from .base import second_tenant
        cls.b = second_tenant(cls.core_dsn)
        cls.b_session = sessions.session_open(
            cls.b["committer"], owner=cls.b["owner"], transmitter=cls.b["services"]["mcp"],
            request_id=new_id(), integration_name="codex", integration_build="t",
            binding="conservative").result["session_id"]

    @classmethod
    def tearDownClass(cls):
        cls.b["committer"].close()
        super().tearDownClass()

    def test_another_principals_session_grants_nothing(self):          # F-I4-05
        from upms import authz
        owner, scope = self.ids["owner"], self.ids["scope"]
        item = self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                                     logical_args={}, result_scope=scope, authorize=allow,
                                     apply=lambda t: write_note(t, owner=owner, scope=scope, marker="a")
                                     ).result["revision_id"]
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(authz.rights_on(c, Caller(owner, self.b_session), item), set())
            self.assertEqual(authz.rights_on(c, Caller(owner), item), set("rwcm"))
        h = release.hold(self.committer, scopes=[scope], connection_id="c", process_id="p")
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, h, caller=Caller(owner, self.b_session), operation="recall",
                           items=[item])
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")

    def test_foreign_principal_without_session_is_refused(self):         # F-I8-02
        from upms import authz
        h = release.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c", process_id="p")
        before = self.sql("SELECT count(*) FROM canonical.record WHERE kind = 'release' AND tenant_id = %s",
                          (self.tenant,))[0][0]
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, h, caller=Caller(self.b["owner"]), operation="recall", items=[])
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                  (h.right_id,)), [("held",)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE kind = 'release' AND tenant_id = %s",
                                  (self.tenant,))[0][0], before)

    def test_mixed_tenant_rows_are_refused_by_the_database(self):         # F-I8-02, defence in depth
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self.sql("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                     " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                     " VALUES ('mixed', %s, 1, now(), 'mixed', 'release', %s, %s, 1, '{A}')",
                     (self.tenant, self.ids["scope"], self.b["owner"]))

    def test_foreign_owner_field_grants_no_entitlement(self):            # F-I8-02, authorization
        from upms import authz
        rev = "mixed-" + new_id()[:8]
        with psycopg.connect(self.super_dsn, autocommit=True) as c:
            c.execute("SET session_replication_role = replica")         # bypass the foreign keys
            c.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                      " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                      " VALUES (%s, %s, 1, now(), %s, 'release', %s, %s, 1, '{A}')",
                      (rev, self.tenant, rev, self.ids["scope"], self.b["owner"]))
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(authz.rights_on(c, Caller(self.b["owner"]), rev), set())

    def test_rights_cannot_name_another_tenants_scope(self):            # F-I4-06
        with self.assertRaises(UpmsError) as e:
            release.hold(self.committer, scopes=[self.b["scope"]], connection_id="c", process_id="p")
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")
        b_right = release.hold(self.b["committer"], scopes=[self.b["scope"]], connection_id="c", process_id="p")
        with self.assertRaises(UpmsError):                               # A cannot move B's right
            release.cancel(self.committer, b_right.right_id)


    def test_exposure_cannot_name_another_tenants_session(self):        # F-I5-05
        owner, scope = self.ids["owner"], self.ids["scope"]

        def write(t):
            note = write_note(t, owner=owner, scope=scope, marker="exposure")
            release.exposure_edge(t, note["revision_id"], self.b_session)
            return note

        r = self.committer.commit(principal=owner, request_id=new_id(), operation="save_note",
                                  logical_args={}, result_scope=scope, authorize=allow, apply=write)
        self.assertEqual(r.result, {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.ancestry_edge WHERE parent_ref LIKE %s",
                                  ("%" + self.b_session + "%",)), [(0,)])
