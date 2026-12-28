"""BK-6 for the provisional dated looks, with database transactions and a controlled clock."""
import datetime as dt
import tempfile
from contextlib import nullcontext
from pathlib import Path
import threading

import psycopg
from types import SimpleNamespace
from unittest import TestCase, mock

from upms import archive, archive_looks as looks, archive_ops, backup, backup_worker
from upms.errors import UpmsError
from upms.ids import new_id
from .test_backup import BackupCase
from .test_backup_p51_policy import AT, DIGEST, copy
from . import test_backup_p51r

WITNESS = {"size": 20, "sha256": DIGEST}
PLACE = ["remote", "drive", "provider", "saved"]


class Journal(BackupCase):
    def setUp(self):
        self.target = {"target_id": new_id(), "class": "remote", "policy": "dated",
                       "locator": {"remote": "provider", "backend": "drive", "path": "saved"}}
        self.enable([self.target])
        self.tid = self.target["target_id"]
        self.ops_work = archive_ops.ArchiveOperations(
            SimpleNamespace(cfg=SimpleNamespace(tenant=self.tenant, owner_dir=self.tmp, data_dir=self.tmp), core_conninfo=self.committer.conninfo),
            self.recovery, log=mock.Mock())
        self.ops_work.writer = lambda **_: self.writer()
        self.clock = self.enterContext(mock.patch.object(backup, "_now", return_value=AT))
        self.elapsed = self.enterContext(mock.patch.object(looks, "elapsed", return_value=100))
        self.bid = self.file("first")
        self.listed = {"place": PLACE, "listing": {"first": [20, DIGEST]}}

    def txn(self):
        return looks.transaction(self.committer.conninfo, self.tenant)

    def file(self, name, *, landed=True, witness=WITNESS, bid=None):
        bid = bid or new_id()
        with self.txn() as conn:
            looks.register(conn, self.tenant, bid, name, PLACE, witness,
                           looks.epoch(conn, self.tenant, self.target), landed=landed)
        return bid

    def advance(self, seconds, *, wall=None):
        self.elapsed.return_value += seconds
        self.clock.return_value += dt.timedelta(seconds=seconds if wall is None else wall)

    def restart(self, *, wall=None):
        looks.start(self.committer.conninfo, self.tenant, self.clock if wall is None else wall)
        instance = self.ops_work.instance
        self.ops_work = archive_ops.ArchiveOperations(instance, self.recovery, log=mock.Mock())
        self.ops_work.writer = lambda **_: self.writer()
        self.ops_work.settle_looks()

    def enter(self, kind, scope=None):
        with self.txn() as conn:
            epoch = looks.epoch(conn, self.tenant, self.target)
            return looks.enter(conn, self.tenant, kind, self.tid, epoch, {self.bid: True} if scope is None else scope, self.clock())

    def close(self, look, result):
        self.assertIsNotNone(look)
        with self.txn() as conn:
            looks.close(conn, self.tenant, look, result, self.clock())

    def good_read(self, kind="stream"):
        self.close(self.enter("read"), {"place": PLACE, "status": kind})

    def good_pair(self):
        self.good_read()
        self.close(self.enter("list"), self.listed)
        self.assertEqual(self.view()["check_state"], "verified")

    def facts(self, bid=None):
        bid = bid or self.bid
        with self.txn() as conn:
            epoch = looks.epoch(conn, self.tenant, self.target)
            data = looks.files(conn, self.tenant, [bid])[bid]
        return data, looks.state(data, epoch)

    def view(self, bid=None):
        data, facts = self.facts(bid)
        with self.txn() as conn:
            basis = looks.files(conn, self.tenant, [""]).get("", {}).get("basis")
        return looks.view(facts, data["witness"], self.clock(), basis)

    def test_p51t_dated_at_entry_and_listing_does_not_renew_read(self):
        self.good_read("digest")
        begin = self.clock().isoformat()
        self.advance(looks.READ_AGE - 120)
        listing = self.enter("list")
        listed = self.clock().isoformat()
        self.advance(120)
        self.close(listing, self.listed)
        result = self.view()
        self.assertEqual((result["read_at"], result["read_kind"], result["listed_at"], result["check_state"]),
                         (begin, "digest", listed, "verified"))
        self.advance(1)
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.assertTrue(looks.due(self.facts()[1], self.clock()))

    def test_p51t_failed_looks_keep_good_dates_through_the_boundary(self):
        self.good_pair()
        initial = self.view()
        self.advance(60)
        for result in ({"error": "target_unavailable"}, {"place": PLACE, "listing": {"first": None}},
                       {"place": ["remote", "drive", "elsewhere", "saved"], "listing": {}},
                       {"place": ["dir", "elsewhere"], "listing": self.listed["listing"]}):
            with self.subTest(result=result):
                began = self.clock().isoformat()
                look = self.enter("list")
                self.advance(1)
                self.close(look, result)
                state = self.view()
                self.assertEqual(state["last_failed_look"][0], began)
                self.assertEqual(state["read_at"], initial["read_at"])
                self.assertEqual(state["listed_at"], initial["listed_at"])
                self.assertIsNone(state["doubt"])
                self.assertEqual(state["check_state"], "verified")
        self.advance(looks.LIST_AGE - 64)
        self.assertEqual(self.view()["check_state"], "verified")
        self.advance(1)
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.advance(1, wall=-90)
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.advance(1, wall=-looks.LIST_AGE)
        self.close(self.enter("list"), self.listed)
        self.assertTrue(looks.due(self.facts()[1], self.clock()))
        self.good_read()
        self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_bad_and_given_up_require_two_later_entries(self):
        for listing in ({}, {"first": [19, DIGEST]}, {"first": [20, "wrong"]}):
            with self.subTest(listing=listing):
                self.good_pair()
                old_read = self.enter("read")
                bad_listing = self.enter("list")
                self.assertIsNone(self.enter("read"))
                self.close(bad_listing, {"place": PLACE, "listing": listing})
                self.assertEqual(self.view()["check_state"], "found_bad")
                self.close(old_read, {"place": PLACE, "status": "stream"})
                self.close(self.enter("list"), self.listed)
                self.assertEqual(self.view()["check_state"], "found_bad")
                abandoned = self.enter("read")
                self.restart()
                self.assertEqual(self.view()["check_state"], "found_bad")
                self.close(abandoned, {"place": PLACE, "status": "stream"})
                self.good_read()
                self.assertEqual(self.view()["check_state"], "found_bad")
                self.close(self.enter("list"), self.listed)
                self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_late_bad_raises_doubt_and_retry_yields_until_facts_change(self):
        self.good_pair()
        bad = self.enter("read")
        self.advance(60)
        self.close(self.enter("list"), self.listed)
        self.close(bad, {"place": PLACE, "status": "mismatch"})
        self.assertEqual(self.view()["check_state"], "found_bad")
        self.advance(60)
        self.close(self.enter("list"), self.listed)
        self.assertFalse(looks.due(self.facts()[1], self.clock()))
        self.advance(60)
        self.assertTrue(looks.due(self.facts()[1], self.clock()))
        self.close(self.enter("read"), {"place": PLACE, "status": "mismatch"})
        self.advance(120)
        self.assertFalse(looks.due(self.facts()[1], self.clock()))
        self.close(self.enter("list"), {"place": PLACE, "listing": {}})
        self.close(self.enter("list"), self.listed)
        self.assertTrue(looks.due(self.facts()[1], self.clock()))

    def test_p51u_restart_settles_read_and_drops_listing_after_interruption(self):
        self.good_pair()
        earlier = self.file("second")
        self.close(self.enter("list", {earlier: True}),
                   {"place": PLACE, "listing": {"second": [20, DIGEST]}})
        self.close(self.enter("read", {earlier: True}), {"place": PLACE, "status": "stream"})
        held = self.enter("list", {self.bid: True, earlier: True})
        checked = self.view(earlier)
        read = self.enter("read")
        real_close = looks.close

        def interrupt(conn, tenant, look, outcome, when):
            real_close(conn, tenant, look, outcome, when)
            if look == read:
                raise RuntimeError("interrupted startup")

        with mock.patch.object(looks, "close", side_effect=interrupt), self.assertRaises(RuntimeError):
            self.restart()
        self.assertEqual(self.view()["check_state"], "verified")
        self.restart()
        self.assertEqual(self.view()["doubt"][1], "interrupted")
        self.close(held, {"place": PLACE, "listing": {}})
        self.assertEqual(self.view(earlier), checked)
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.good_read()
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.close(self.enter("list"), self.listed)
        self.restart()
        self.assertEqual(self.view()["check_state"], "verified")

    def test_p51u_cut_off_listing_raises_no_doubt_and_leaves_no_row(self):
        self.good_pair()
        saved = self.view()
        held = self.enter("list")
        with self.txn() as conn:
            self.assertIsNone(looks.files(conn, self.tenant, [self.bid])[self.bid].get("open"))
        self.restart()
        self.close(held, {"place": PLACE, "listing": {}})
        self.assertEqual(self.view(), saved)

    def test_p51u_observation_history_stays_bounded_and_unused_files_leave(self):
        self.good_pair()
        with self.txn() as conn:
            count, = conn.execute("SELECT count(*) FROM upms_meta.archive_look WHERE tenant=%s",
                                  (self.tenant,)).fetchone()
        for _ in range(12):
            self.good_read()
            self.close(self.enter("list"), self.listed)
        with self.txn() as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM upms_meta.archive_look WHERE tenant=%s",
                                          (self.tenant,)).fetchone(), (count,))
            looks.prune(conn, self.tenant)
            self.assertEqual(looks.files(conn, self.tenant, [self.bid]), {})

    def publish_for_clock(self):
        archive_id = archive.new_archive_id()
        name = archive.archive_name(self.instance, self.clock(), archive_id)
        built = SimpleNamespace(name=name, archive_id=archive_id, cut=0, cut_at=self.clock(),
                                closure={"closure": "closed"}, cut_history=None, path="fixture-bytes", **WITNESS)
        storage = SimpleNamespace(names=lambda: [], put=mock.Mock(), can_move=False, remote=True, off_machine=True,
                                  publication_place=tuple(PLACE), verification=lambda *_: "stream")
        writer = self.writer()
        with writer._conn() as conn:
            settings, = backup.current_config(conn, self.tenant)["targets"]
        written = writer.publish(built, settings, storage)
        self.assertEqual(written.state, "current")
        self.bid = written.backup_id
        self.listed = {"place": PLACE, "listing": {name: [20, DIGEST]}}
        self.close(self.enter("list"), self.listed)
        return self.assert_clock("verified")

    def assert_clock(self, expected, dates=None):
        writer = self.writer()
        observations = []
        for brief in (False, True):
            with writer._conn() as conn:
                status = backup.protection(conn, self.tenant, now=self.clock(), writer=writer, brief=brief)
            self.assertIsNotNone(status["targets"][0]["last_verified_success"])
            observed = status["archive_observation"]
            self.assertEqual(observed["check_state"], expected)
            pair = (observed["read_at"], observed["listed_at"])
            if dates is not None:
                self.assertEqual(pair, dates)
            self.assertEqual(bool(status["newest_verified_off_machine"]), expected == "verified")
            if expected == "could_not_check":
                self.assertEqual(status["warnings"], ["could_not_check"])
                self.assertIn("protection could not be checked", status["l0_line"])
            elif expected == "found_bad":
                self.assertEqual(status["warnings"], ["no_verified_off_machine_copy"])
                self.assertIn("no verified off-machine archive", status["l0_line"])
            elif self.clock() - dt.datetime.fromisoformat(observed["cut_at"]) > dt.timedelta(days=2):
                self.assertEqual(status["warnings"], ["newest_off_machine_copy_too_old"])
            else:
                self.assertIsNone(status["l0_line"])
            observations.append((pair, status["l0_line"]))
        self.assertEqual(*observations)
        return pair

    def boot_again(self, *, wall=None):
        self.enterContext(mock.patch.object(looks, "BOOT", new_id()))
        self.elapsed.return_value = 10
        self.restart(wall=wall)

    def test_p51v_clock_wall_back_cannot_unexpire_listing(self):
        dates = self.publish_for_clock()
        self.advance(looks.LIST_AGE + 1)
        self.assert_clock("could_not_check", dates)
        self.advance(0, wall=-looks.LIST_AGE)
        self.assert_clock("could_not_check", dates)

    def test_p51v_clock_future_read_gets_a_turn_before_its_date(self):
        read, _ = self.publish_for_clock()
        self.advance(1, wall=-10)
        self.close(self.enter("list"), self.listed)
        self.assert_clock("could_not_check", (read, self.clock().isoformat()))
        writer = self.writer()
        proved = self.ops_work._look_proofs(writer, self.tid)
        with self.txn() as conn:
            look, _, _, _ = self.ops_work._enter_look(conn, self.target, "read", proved)
        self.close(look, {"place": PLACE, "status": "stream"})
        self.assertLess(self.clock(), dt.datetime.fromisoformat(read))
        self.assert_clock("verified", (self.clock().isoformat(), self.clock().isoformat()))

    def test_p51v_clock_previous_boot_read_exact_limit(self):
        read, _ = self.publish_for_clock()
        self.advance(looks.READ_AGE - 10)
        self.close(self.enter("list"), self.listed)
        dates = read, self.clock().isoformat()
        self.boot_again()
        self.advance(10)
        self.assert_clock("verified", dates)
        self.advance(1)
        self.assert_clock("could_not_check", dates)

    def test_p51v_clock_previous_boot_listing_exact_limit(self):
        dates = self.publish_for_clock()
        self.advance(10)
        self.boot_again()
        self.advance(looks.LIST_AGE - 10)
        self.assert_clock("verified", dates)
        self.advance(1)
        self.assert_clock("could_not_check", dates)

    def previous_boot_future(self, tested):
        self.publish_for_clock()
        self.advance(1, wall=-10)
        if tested == "read":
            self.close(self.enter("list"), self.listed)
        else:
            self.good_read()
        self.boot_again()
        dates = self.assert_clock("could_not_check")
        self.advance(15)
        self.assert_clock("could_not_check", dates)
        self.restart()
        self.assert_clock("could_not_check", dates)

    def test_p51v_clock_read_future_on_first_start_stays_unusable(self):
        self.previous_boot_future("read")

    def test_p51v_clock_listing_future_on_first_start_stays_unusable(self):
        self.previous_boot_future("list")

    def test_p51v_clock_previous_boot_listing_stays_expired_after_restart(self):
        dates = self.publish_for_clock()
        self.advance(10)
        self.boot_again()
        self.advance(looks.LIST_AGE)
        self.assert_clock("could_not_check", dates)
        self.advance(0, wall=-(looks.LIST_AGE - 10))
        self.assert_clock("could_not_check", dates)
        self.restart()
        self.assert_clock("could_not_check", dates)

    def test_p51v_clock_previous_boot_listing_keeps_credit_after_restart(self):
        dates = self.publish_for_clock()
        self.advance(10)
        self.boot_again()
        self.advance(1, wall=looks.LIST_AGE)
        self.assert_clock("verified", dates)
        self.restart()
        self.assert_clock("verified", dates)
        self.advance(looks.LIST_AGE - 11)
        self.assert_clock("verified", dates)
        self.advance(1)
        self.assert_clock("could_not_check", dates)

    def previous_boot_without_wall(self, tested):
        read, listed = self.publish_for_clock()
        self.advance(10)
        self.boot_again(wall=lambda: None)
        # Make precisely the other fact usable this boot, then stop all refresh.
        self.advance(1)
        if tested == "read":
            self.close(self.enter("list"), self.listed)
            dates = read, self.clock().isoformat()
        else:
            self.good_read()
            dates = self.clock().isoformat(), listed
        self.assert_clock("could_not_check", dates)
        self.restart()
        self.assert_clock("could_not_check", dates)

    def test_p51v_clock_read_with_no_first_wall_stays_unusable(self):
        self.previous_boot_without_wall("read")

    def test_p51v_clock_listing_with_no_first_wall_stays_unusable(self):
        self.previous_boot_without_wall("list")

    def test_p51v_seen_omission_survives_failed_recording(self):
        dates = self.publish_for_clock()
        transport = mock.Mock()
        transport.target.return_value.look.return_value = {"place": PLACE, "listing": {}}
        real_close = looks.close

        def fail_once(*args):
            if deliver.call_count == 1:
                raise psycopg.OperationalError("fixture rejected the first record")
            self.assert_clock("verified", dates)
            real_close(*args)

        with (mock.patch.object(backup_worker, "start", return_value=nullcontext(transport)),
              mock.patch.object(looks, "close", side_effect=fail_once) as deliver,
              mock.patch.object(self.ops_work.closing, "wait", return_value=False)):
            self.ops_work._observe(self.target, "list")
        transport.target.return_value.look.assert_called_once()
        self.assertEqual(deliver.call_count, 2)
        self.assertEqual(self.view()["doubt"][1], "missing")
        self.assert_clock("found_bad")
        self.close(self.enter("list"), self.listed)
        self.assert_clock("found_bad")
        self.good_read()
        self.assert_clock("verified")

    def test_p51w_existing_journal_keeps_its_dates_and_open_read(self):
        self.good_pair()
        earlier = self.view()
        with self.txn() as conn:
            data = looks.files(conn, self.tenant, [self.bid])[self.bid]
            revision, restored = data["epoch"]
            older_epoch = [revision, AT.isoformat(), restored, None]
            looks.update(conn, self.tenant, self.bid, {"epoch": older_epoch})
        self.assertEqual(self.view(), earlier)
        opened = self.enter("read")
        with self.txn() as conn:
            opened[2] = older_epoch
            looks.update(conn, self.tenant, self.bid, {"open": opened})
        self.restart()
        self.assertEqual(self.view()["doubt"][1], "interrupted")

    def test_p51w_read_turn_uses_first_clock(self):
        self.publish_for_clock()
        self.boot_again()
        self.advance(1, wall=looks.READ_AGE)
        self.assertIsNone(self.dispatch("read", self.publications(self.bid)))

    def test_p51w_tick_prunes_a_copy_that_left(self):
        self.publish_for_clock()
        with self.txn() as conn:
            conn.execute("UPDATE canonical.backup_inventory SET exit_basis='verified_removal' WHERE backup_id=%s",
                         (self.bid,))
        from .test_archive_ops import run_looks

        with mock.patch.object(self.ops_work, "_observe"):
            run_looks(self.ops_work)
        with self.txn() as conn:
            self.assertEqual(looks.files(conn, self.tenant, [self.bid]), {})

    def test_p51w_orphaned_read_is_settled_before_next_turn(self):
        self.publish_for_clock()
        abandoned = self.enter("read")
        proved = self.publications(self.bid)
        self.assertIsNone(self.dispatch("read", proved))
        self.assertEqual(self.view()["doubt"], [self.clock().isoformat(), "interrupted"])
        self.close(abandoned, {"place": PLACE, "status": "stream"})
        self.assertIsNotNone(self.dispatch("read", proved))

    def test_p51w_retry_is_bounded_and_a_good_read_resets_it(self):
        self.publish_for_clock()
        self.advance(looks.READ_AGE - 86400)
        for _ in range(14):
            self.close(self.enter("read"), {"error": "target_unavailable"})
        _, checks = self.facts()
        self.assertEqual(checks["retry"][-1], 86400)
        checks["retry"][-1] = 2 * 86400
        with self.txn() as conn:
            looks.update(conn, self.tenant, self.bid, {"checks": checks})
        self.advance(86400)
        self.assertTrue(looks.due(self.facts()[1], self.clock()))
        self.good_read()
        self.assertNotIn("retry", self.facts()[1])
        self.close(self.enter("read"), {"error": "target_unavailable"})
        self.assertEqual(self.facts()[1]["retry"][-1], 2 * looks.INTERVAL)

    def test_p51w_uncertain_append_reports_c_for_a_sound_copy(self):
        from upms.recovery_log import CopyUnavailable

        dates = self.publish_for_clock()
        with mock.patch.object(self.log, "_uncertain", True):
            self.assert_clock("could_not_check", dates)
            writer = self.writer()
            with (mock.patch.object(self.log, "entry", side_effect=CopyUnavailable(copy="local")),
                  writer._conn() as conn):
                status = backup.protection(conn, self.tenant, now=self.clock(), writer=writer, brief=True)
            self.assertEqual(status["warnings"], ["could_not_check"])
            self.assertIsNone(status["targets"][0]["last_verified_success"])
        self.assert_clock("verified", dates)

    def test_rp51w_a_read_turn_settles_an_uncertain_append(self):
        """F-RP51W-02: an idle service asks its log again, and does not wait for the next entry."""
        dates = self.publish_for_clock()
        self.ops_work.instance.logged = SimpleNamespace(log=self.log)
        self.log._uncertain = self.log.entries()[-1]
        self.assert_clock("could_not_check", dates)
        with mock.patch.object(self.ops_work, "_enter_look", return_value=None):
            self.ops_work._observe(self.target, "read")
        self.assertIsNotNone(self.log.frontier)
        self.assert_clock("verified", dates)

    def test_p51w_missing_local_folder_is_a_bad_listing(self):
        target = self.local_target(klass="declared_off_machine")
        self.enable([target])
        self.target, self.tid = target, target["target_id"]
        loc = Path(target["locator"]["path"])
        location = backup.physical_place(target, None)
        with self.txn() as conn:
            looks.register(conn, self.tenant, "missing-folder", "first", location, WITNESS,
                           looks.epoch(conn, self.tenant, target), landed=True)
        self.bid = "missing-folder"
        loc.rmdir()
        result = backup.LocalTarget(self.tid, str(loc), observe=True).look(None, None)
        self.close(self.enter("list"), result)
        self.assertEqual(self.view()["last_bad_look"], [self.clock().isoformat(), "missing"])

    def publications(self, *ids):
        return [backup.Publication({**copy(n), "backup_id": bid, "target_id": self.tid, "attempt": "succeeded",
                                    "name": self.facts(bid)[0]["name"]}, AT, WITNESS)
                for n, bid in enumerate(ids, 1)]

    def dispatch(self, kind, proved, extra=()):
        rows = [pub.copy for pub in proved] + list(extra)
        with self.txn() as conn, mock.patch.object(backup, "archive_copies", return_value=rows):
            return self.ops_work._enter_look(conn, self.target, kind, proved)

    def test_p51u_older_sound_copy_gets_a_read_during_newest_backoff(self):
        older = self.file("older")
        self.close(self.enter("read"), {"place": PLACE, "status": "mismatch"})
        proved = self.publications(older, self.bid)
        entered = self.dispatch("read", proved)
        self.assertIsNotNone(entered)
        look, name, _, _ = entered
        self.assertEqual(name, "older")
        self.close(look, {"place": PLACE, "status": "stream"})
        self.close(self.enter("list", {older: True, self.bid: True}),
                   {"place": PLACE, "listing": {"older": [20, DIGEST], "first": [20, DIGEST]}})
        self.assertEqual(self.view(older)["check_state"], "verified")

    def test_p51u_newer_protecting_copy_prevents_older_read(self):
        older = self.file("older")
        self.good_pair()
        self.assertIsNone(self.dispatch("read", self.publications(older, self.bid)))

    def test_p51u_listing_started_before_final_name_cannot_count(self):
        existing = self.publications(self.bid)
        for offered in (False, True):
            bid = new_id()
            started, _, _, _ = self.dispatch("list", existing, [{**existing[0].copy, "backup_id": bid}])
            self.file("future", bid=bid)
            listing = {"future": [20, DIGEST]} if offered else {}
            self.close(started, {"place": PLACE, "listing": listing})
            self.assertIsNone(self.view(bid)["listed_at"])
            self.assertIsNone(self.view(bid)["doubt"])

    def test_p51u_read_gets_a_turn_before_its_date_expires(self):
        self.good_pair()
        self.advance(looks.READ_AGE - 86401)
        self.assertIsNone(self.dispatch("read", self.publications(self.bid)))
        self.advance(1)
        self.close(self.enter("list"), self.listed)
        self.assertEqual(self.view()["check_state"], "verified")
        entered = self.dispatch("read", self.publications(self.bid))
        self.assertIsNotNone(entered)
        look, name, _, _ = entered
        self.assertEqual(name, "first")
        self.close(look, {"place": PLACE, "status": "stream"})

    def test_p70_what_retention_reads_counts_beside_an_open_background_read(self):
        """F-B62-08, BK-6: one read, dated when it began. Bad bytes take the credit of the earlier looks, a provider
        that does not answer takes nothing, and the background read keeps its place."""
        writer, kept = self.writer(), SimpleNamespace(copy={"backup_id": self.bid, "target_id": self.tid, "name": "first"},
                                                      witness=WITNESS)
        for answer, good, state in (("stream", True, "verified"), ("digest", True, "verified"),
                                    (UpmsError("archive_failed", reason="target_unavailable"), False, "verified"),
                                    ("read_time_limit", False, "verified"), ("missing", False, "found_bad"),
                                    ("mismatch", False, "found_bad")):
            with self.subTest(answer=str(answer)):
                self.good_pair()
                background = self.enter("read")
                target = mock.Mock(remote=True, publication_place=tuple(PLACE))
                target.verification.side_effect = [answer]
                self.assertEqual(writer._reads_well(self.target, target, kept, None), good)
                target.verification.assert_called_once_with("first", WITNESS["size"], WITNESS["sha256"])
                self.assertEqual(self.facts()[0]["open"], background)
                self.assertEqual(self.view()["check_state"], state)
                retry = self.facts()[1].get("retry")
                self.close(background, {"place": PLACE, "status": "stream"})     # it began before the bad bytes were seen
                self.assertEqual(self.view()["check_state"], state)
                if state == "found_bad":
                    self.assertEqual(self.facts()[1]["retry"], retry)
        elsewhere = mock.Mock(remote=True, publication_place=("remote", "drive", "provider", "elsewhere"))
        self.good_pair()
        elsewhere.verification.return_value = "mismatch"
        self.assertFalse(writer._reads_well(self.target, elsewhere, kept, None))
        self.assertEqual(self.view()["check_state"], "verified")                # not the place of this copy

    def test_p70r_retention_close_retries_the_same_answer_or_settles_it_after_stop(self):
        for restart in (False, True):
            with self.subTest(restart=restart):
                self.good_pair()
                background = self.enter("read")
                writer = self.writer()
                target = mock.Mock(remote=True, publication_place=tuple(PLACE))
                target.verification.return_value = "mismatch"
                kept = SimpleNamespace(copy={"backup_id": self.bid, "target_id": self.tid, "name": "first"},
                                       witness=WITNESS)
                fault = KeyboardInterrupt if restart else psycopg.OperationalError
                with mock.patch.object(looks, "close", side_effect=fault), self.assertRaises(
                        KeyboardInterrupt if restart else UpmsError):
                    writer._reads_well(self.target, target, kept, None)
                self.assertEqual(self.facts()[0]["open"], background)
                self.assertIsNotNone(self.facts()[0]["kept"])
                if restart:
                    self.restart()
                    expected = "could_not_check"
                else:
                    writer._close_kept()
                    expected = "found_bad"
                self.assertIsNone(self.facts()[0]["kept"])
                self.assertEqual(self.view()["check_state"], expected)
                writer._close_kept()  # old delivery after settlement does not overwrite doubt
                self.assertEqual(self.view()["check_state"], expected)
                target.verification.assert_called_once()
                self.close(background, {"place": PLACE, "status": "stream"})

    def test_p70_no_settlement_before_the_host_and_the_serving_session_admit_it(self):
        """F-B62-11: a listing goes on without it."""
        self.good_pair()
        settled = mock.Mock()
        self.ops_work.instance.logged = SimpleNamespace(log=SimpleNamespace(settle=settled))
        with mock.patch.object(archive_ops.gateb_entry, "admit", side_effect=UpmsError("fenced")), \
                mock.patch.object(self.ops_work, "_enter_look", return_value=None) as entered:
            self.ops_work._observe(self.target, "read")
            settled.assert_not_called()
            entered.assert_not_called()
            self.ops_work._observe(self.target, "list")
            entered.assert_called_once()

    def test_p51u_failed_database_close_retries_the_same_delivery(self):
        self.good_pair()
        self.ops_work.instance.logged = SimpleNamespace(log=self.log)
        for kind, outcome in (("list", self.listed), ("read", {"place": PLACE, "status": "stream"})):
            held = self.enter(kind)
            transport = mock.Mock()
            transport.target.return_value.look.return_value = outcome
            real_close = looks.close

            def fail_once(*args):
                if deliver.call_count == 1:
                    raise psycopg.OperationalError("temporary fixture DB outage")
                real_close(*args)

            with mock.patch.object(backup_worker, "start", return_value=nullcontext(transport)), \
                    mock.patch.object(self.ops_work, "_enter_look", return_value=(held, None, None, None)), \
                    mock.patch.object(looks, "close", side_effect=fail_once) as deliver, \
                    mock.patch.object(self.ops_work.closing, "wait", return_value=False):
                self.ops_work._observe(self.target, kind)
            self.assertEqual(deliver.call_count, 2)
            transport.target.return_value.look.assert_called_once()
            self.assertIsNone(self.facts()[0].get("open"))
            self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_restart_ends_open_read_and_rejects_late_result(self):
        self.good_pair()
        open_read = self.enter("read")
        self.restart()
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.assertEqual(self.view()["doubt"][1], "interrupted")
        self.close(open_read, {"place": PLACE, "status": "mismatch"})
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.good_read()
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.close(self.enter("list"), self.listed)
        self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_removal_drops_old_deliveries_and_schedule_preserves_credit(self):
        self.good_pair()
        with self.txn() as conn:
            cfg = backup.current_config(conn, self.tenant)
        def configure(targets):
            backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=targets,
                              recovery_public_key=cfg["recovery_public_key"], signing_public_key=cfg["signing_public_key"])
        saved = self.view()
        configure([{**self.target, "schedule": {"daily_at": "06:00"}}])
        self.assertEqual(self.view(), saved)
        late_read, late_listing = self.enter("read"), self.enter("list")
        configure([])
        configure([self.target])
        self.close(late_read, {"place": PLACE, "status": "stream"})
        self.close(late_listing, {"place": PLACE, "listing": {}})
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.assertEqual(self.view()["doubt"][1], "target_reconfigured")
        self.good_read()
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.close(self.enter("list"), self.listed)
        self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_restore_invalidates_earlier_doubt_and_inflight_results(self):
        self.good_pair()
        delayed = self.enter("read")
        self.close(self.enter("list"), {"place": PLACE, "listing": {}})
        self.assertEqual(self.view()["check_state"], "found_bad")
        with self.txn() as conn:
            conn.execute("INSERT INTO canonical.restore_record"
                         " (restore_id,tenant_id,commit_position,committed_at,fault_class,log_position_applied,proof)"
                         " VALUES (%s,%s,10000,%s,'node_loss',0,'proven')", (new_id(), self.tenant, self.clock()))
        self.close(delayed, {"place": PLACE, "status": "mismatch"})
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.assertEqual(self.view()["doubt"][1], "instance_restored")
        self.good_read()
        self.assertEqual(self.view()["check_state"], "could_not_check")
        self.close(self.enter("list"), self.listed)
        self.assertEqual(self.view()["check_state"], "verified")

    def test_p51t_per_archive_comparisons_and_missing_expected_digest(self):
        self.good_pair()
        second = self.file("second")
        unproved_size = self.file("legacy", witness=None)
        self.close(self.enter("list", {self.bid: True, second: True, unproved_size: True}),
                   {"place": PLACE, "listing": {**self.listed["listing"], "second": [21, None], "legacy": [20, None]}})
        self.assertEqual(self.view()["check_state"], "verified")
        self.assertEqual(self.view(second)["check_state"], "found_bad")
        missing = self.view(unproved_size)
        self.assertEqual(missing["check_reason"], "publication_digest_unavailable")
        self.assertIsNone(missing["read_at"])
        self.assertIsNone(missing["listed_at"])
        [pub] = self.publications(unproved_size)
        self.assertIsNone(self.dispatch("read", [backup.Publication(pub.copy, pub.time, None)]))


class Dispatch(TestCase):
    def test_p51t_long_read_does_not_block_either_listing(self):
        blocked = threading.Event()
        released = threading.Event()
        ready = {key: threading.Event() for key in ("a", "b")}
        remote = [{"target_id": tid} for tid in ready]
        ops = archive_ops.ArchiveOperations(SimpleNamespace(cfg=SimpleNamespace(tenant="fixture")),
                                           "fixture", log=mock.Mock())
        ops.writer = mock.Mock()
        ops.writer.return_value._conn.side_effect = nullcontext
        def observe(target, kind):
            if kind == "read" and target["target_id"] == "a":
                blocked.set()
                released.wait(4)
            elif kind == "list":
                ready[target["target_id"]].set()
        ops._observe = observe
        ops.instance.core_conninfo = "fixture"
        with mock.patch.object(backup, "current_config", return_value={"targets": remote}), \
                mock.patch.object(looks, "transaction", side_effect=lambda *_: nullcontext()), \
                mock.patch.object(looks, "prune"):
            try:
                ops.check_protection()
                self.assertTrue(blocked.wait(1))
                self.assertTrue(ready["a"].wait(1))
                self.assertTrue(ready["b"].wait(1))
                self.assertFalse(released.is_set())
                self.assertTrue(ops.look_threads["a", "read"].is_alive())
            finally:
                released.set()
                for thread in ops.look_threads.values():
                    thread.join(4)

    def test_p51u_listing_stays_serial_until_its_worker_records(self):
        release, started = threading.Event(), threading.Event()
        inst = SimpleNamespace(cfg=SimpleNamespace(tenant="fixture"), core_conninfo="fixture")
        ops = archive_ops.ArchiveOperations(inst, "fixture", log=mock.Mock())
        listing_calls = []

        def observe(target, kind):
            if kind == "list":
                listing_calls.append(target)
                started.set()
                release.wait(4)

        ops._observe = observe
        target = {"target_id": "fixture"}
        with mock.patch.object(backup, "current_config", return_value={"targets": [target]}), \
                mock.patch.object(looks, "transaction", side_effect=lambda *_: nullcontext()), \
                mock.patch.object(looks, "prune"):
            try:
                ops.check_protection()
                self.assertTrue(started.wait(1))
                holding = ops.look_threads["fixture", "list"]
                ops.next_observation = 0
                ops.check_protection()
                self.assertIs(ops.look_threads["fixture", "list"], holding)
            finally:
                release.set()
                for thread in ops.look_threads.values():
                    thread.join(4)
        self.assertEqual(listing_calls, [target])

    def test_p51t_listing_is_bound_to_the_directory_it_read(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        folder = root / "target"
        folder.mkdir()
        (folder / "first").write_bytes(b"original")
        target = backup.LocalTarget("fixture", str(folder))
        original = target._look_listing

        def replace():
            folder.rename(root / "former")
            folder.mkdir()
            (folder / "second").write_bytes(b"replacement at the same path")
            return original()

        with mock.patch.object(target, "_look_listing", side_effect=replace):
            result = target.look(None, None)
        self.assertEqual(result, {"error": "publication_place_unproved"})

    def test_p51w_local_read_checks_place_before_opening(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        target = backup.LocalTarget("fixture", str(root))
        with mock.patch.object(target, "_open_file", return_value=nullcontext((None, SimpleNamespace(st_size=0)))) as open_file:
            result = target.look("first", WITNESS, ("inode", 0, 0))
        self.assertEqual(result, {"error": "publication_place_unproved"})
        open_file.assert_not_called()

    def test_p51w_remote_read_checks_place_before_streaming(self):
        session, server = backup_worker.socket.socketpair()
        self.addCleanup(session.close)
        self.addCleanup(server.close)
        target = {"target_id": new_id(), "class": "remote", "policy": "dated",
                  "locator": {"remote": "provider", "backend": "drive", "path": "elsewhere"}}
        mock_target = mock.Mock()
        mock_target.look_read.return_value = "stream"
        with session.makefile("rwb") as channel:
            backup_worker.write_frame(channel, {"operation": "look", "target": target,
                "name": archive.archive_name("fixture", AT, archive.new_archive_id()), "witness": WITNESS,
                "place": PLACE})
            session.shutdown(backup_worker.socket.SHUT_WR)
            with (mock.patch.object(backup, "require_off_scratch"),
                  mock.patch.object(backup, "scratch_refusal"),
                  mock.patch.object(backup, "physical_place", return_value=("remote", "drive", "provider", "elsewhere")),
                  mock.patch.object(backup, "open_target", return_value=mock_target)):
                backup_worker.serve(server, None, None, threading.Event(), observer=True)
            self.assertEqual(backup_worker.read_frame(channel)["value"], {"error": "publication_place_unproved"})
        mock_target.look_read.assert_not_called()

    def test_p51t_listing_requires_structured_absence_and_complete_json(self):
        target = object.__new__(backup.RcloneTarget)
        target.base = "provider:saved"
        target._rc = mock.Mock()
        message = "access denied: directory not found"
        for code, content in ((1, ""), (0, '[{"Name": "first"'), (0, "{}")):
            target._rc.return_value = SimpleNamespace(returncode=code, stdout=content, stderr=message)
            with self.assertRaises((UpmsError, ValueError)):
                target.look_listing()
        target._rc.return_value = SimpleNamespace(returncode=3, stdout="", stderr="directory not found")
        self.assertEqual(target.look_listing(), {})

    def test_p51t_scheduled_backup_wakes_listing(self):
        case = test_backup_p51r.Scheduling()
        self.addCleanup(case.doCleanups)
        case.setUp()
        case.trigger.return_value = [{"target_id": "fixture", "due": True, "retention_pending": False}]
        case.ops.next_observation = 500
        case.ops.tick()
        self.assertEqual(case.ops.next_observation, 0)
        self.assertTrue(case.ops.observe_wake.is_set())
