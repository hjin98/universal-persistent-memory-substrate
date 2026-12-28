"""P111 round 2. Slow secondary steps, custody and client-side deadlines."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Event, Lock
from time import monotonic
import unittest
from unittest.mock import patch

from psycopg.types.range import Range

from upms import mirror, mount_io, replica, replica_backup
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore
from . import test_replica as fixture


@contextmanager
def slow_mount(root, *, wall=False, bandwidth=False, sync_seconds=2.0, list_seconds=1.0):
    """Delay target syscalls only. Virtual time runs the same deadlines without a 20-minute scan."""
    root = str(root)
    fsync, fdatasync, listdir = os.fsync, os.fdatasync, os.listdir
    elapsed = [0.0]
    counts = dict(sync=0, listing=0)
    synced = {}
    clock_lock = Lock()

    def target(place):
        if isinstance(place, int):
            place = os.readlink(f"/proc/self/fd/{place}")
        path = str(place)
        return path == root or path.startswith(root + os.sep)

    def pause(kind, seconds):
        with clock_lock:
            elapsed[0] += seconds
            counts[kind] += 1
        if wall:
            Event().wait(seconds)

    def sync(fn, fd):
        if target(fd):
            info = os.fstat(fd)
            dirty = max(0, info.st_size - synced.get(info.st_ino, 0))
            synced[info.st_ino] = info.st_size
            pause("sync", max(sync_seconds, dirty / 12e6) if bandwidth else sync_seconds)
        return fn(fd)

    def listing(place):
        if target(place):
            pause("listing", list_seconds)
        return listdir(place)

    with (patch.object(os, "fsync", lambda fd: sync(fsync, fd)),
          patch.object(os, "fdatasync", lambda fd: sync(fdatasync, fd)),
          patch.object(os, "listdir", listing),
          patch.object(mount_io, "monotonic", monotonic if wall else lambda: monotonic() + elapsed[0])):
        yield counts, elapsed


class MountTests(unittest.TestCase):
    def test_patient_queue_and_short_refusal_have_different_outcomes(self):
        lane = mount_io.Mount()
        entered, release, queued = Event(), Event(), Event()

        def slow():
            entered.set()
            self.assertTrue(release.wait(5))
            mount_io.checkpoint()
            return "first"

        def patient():
            queued.set()
            return lane.call(lambda: "second")

        with ThreadPoolExecutor(2) as pool:
            first = pool.submit(lane.call, slow)
            try:
                self.assertTrue(entered.wait(2))
                second = pool.submit(patient)
                self.assertTrue(queued.wait(2))
                with self.assertRaises(mount_io.Busy):
                    lane.call(lambda: self.fail("the short caller entered a busy lane"), short=True)
                Event().wait(0.1)
                self.assertFalse(second.done(), "a patient caller still waits for a productive target")
            finally:
                release.set()
            self.assertEqual((first.result(3), second.result(3)), ("first", "second"))

    def test_progress_does_not_extend_the_critical_section(self):
        finished = Event()

        def slow():
            try:
                for _ in range(6):
                    Event().wait(0.15)
                    mount_io.checkpoint()
            finally:
                finished.set()

        lane = mount_io.Mount()
        with self.assertRaises(mount_io.Busy):
            lane.call(slow, short=True)
        self.assertTrue(finished.wait(2))
        self.assertTrue(lane.call(lambda: True))

    def test_a_known_stalled_data_worker_does_not_start_a_binding_probe(self):
        core = replica.Core(None, None, None)
        entered, release, probed = Event(), Event(), Event()

        def stall():
            entered.set()
            release.wait(3)

        with patch.object(mount_io, "STEP_WAIT", 0.15), ThreadPoolExecutor(1) as pool:
            try:
                data = pool.submit(core.mirror_io.call, stall)
                self.assertTrue(entered.wait(2))
                with self.assertRaises(mount_io.Unavailable):
                    data.result(2)
                with self.assertRaises(mount_io.Unavailable):
                    core.check_mirror(probed.set)
                self.assertFalse(probed.is_set(), "the data lane has already proved that the mount is stalled")
            finally:
                release.set()

    def test_failed_thread_start_returns_the_lane(self):
        lane = mount_io.Mount()
        with patch.object(mount_io.Thread, "start", side_effect=RuntimeError("fixture thread limit")):
            with self.assertRaisesRegex(RuntimeError, "fixture thread limit"):
                lane.call(lambda: self.fail("failed worker executed"))
        try:
            result = lane.call(lambda: 7, short=True)
        except mount_io.Unavailable:
            self.fail("the failed worker still holds a reservation")
        self.assertEqual(result, 7)

    def test_parked_publication_cannot_lend_its_tentative_install_as_proof(self):
        lane = mount_io.Mount()
        lock, pending, parked = Lock(), Event(), Event()

        @contextmanager
        def admitted():
            parked.set()
            with lock:
                yield

        def publisher():
            pending.set()
            try:
                with mount_io.admission():
                    raise mount_io.Unavailable("fixture directory stopped responding after the install")
            finally:
                pending.clear()

        with ThreadPoolExecutor(1) as pool:
            with lock:
                job = pool.submit(lane.call, publisher, guard=admitted)
                self.assertTrue(parked.wait(2))
                self.assertTrue(pending.is_set())
                with self.assertRaises(mount_io.Busy):
                    lane.call(pending.is_set, short=True)
            with self.assertRaises(mount_io.Unavailable):
                job.result(2)
        self.assertFalse(lane.call(pending.is_set), "an unproved install was rolled back")

    def test_expiry_crosses_many_slow_empty_shards(self):
        with TemporaryDirectory() as root:
            store = ObjectStore(root, clock=lambda: 1)
            self.addCleanup(store.close)
            st = store.stage(new_id(), new_id(), b"fixture expired stage")
            alphabet = "abcdefghijklmnopqrstuvwxyz234567"
            for char in alphabet:
                (Path(store.objects) / (char * 2)).mkdir()
            with slow_mount(root) as (counts, elapsed):
                try:
                    removed = mount_io.Mount().call(store.expire_staged, cutoff=st.expiry)
                except mount_io.Unavailable:
                    self.fail("a scan making progress through empty shards timed out")
            self.assertEqual(removed, [st.name])
            self.assertGreaterEqual(counts["listing"], 34)
            self.assertGreater(elapsed[0], mount_io.STEP_WAIT, "the whole scan exceeds a step budget")

    def test_expiry_snapshot_is_safe_if_the_clock_goes_back(self):
        from upms.objectstore import ObjectUnavailable

        now = [1]
        with TemporaryDirectory() as root, closing(ObjectStore(root, clock=lambda: now[0])) as store:
            st = store.stage(new_id(), new_id(), b"fixture old stage")
            now[0] = st.expiry
            self.assertEqual(store.staging_cutoff(), st.expiry)
            now[0] = 1
            with self.assertRaises(ObjectUnavailable):
                store.require_staged(st)
            replacement = store.stage(st.run_id, st.unit, b"fixture fresh stage")
            store.require_staged(replacement)

    def test_a_hung_stage_stops_the_short_checks_too(self):
        with TemporaryDirectory() as root, closing(ObjectStore(root)) as store, ThreadPoolExecutor(1) as pool:
            core, entered, release = replica.Core(None, None, None, mirror=store), Event(), Event()

            def hang():
                entered.set()
                release.wait(5)

            with patch.object(mount_io, "STEP_WAIT", 0.1):
                job = pool.submit(mirror.disk, store, hang, short=True, staging=store)
                try:
                    self.assertTrue(entered.wait(2))
                    with self.assertRaises(mount_io.Unavailable):
                        job.result(2)
                    with self.assertRaisesRegex(mount_io.Unavailable, "stopped responding"):
                        core.check_mirror(store.check_available)
                finally:
                    release.set()

    def test_shutdown_keeps_descriptors_until_every_lane_drains(self):
        for lane in ("probe", "stage"):
            with self.subTest(lane=lane):
                self.closes_after(lane)

    def closes_after(self, lane):
        with TemporaryDirectory() as root, ThreadPoolExecutor(1) as pool:
            core = replica.Core(None, None, None, mirror_path=root)
            core.probe_mirror()
            store = core.mirror
            self.assertIsNotNone(store)
            entered, release, closed = Event(), Event(), Event()
            close = store.close

            def probe():
                entered.set()
                release.wait(5)
                store.check_available()

            def finish():
                close()
                closed.set()

            with patch.object(store, "close", finish):
                job = (pool.submit(core.check_mirror, probe) if lane == "probe" else
                       pool.submit(mirror.disk, store, probe, short=True, staging=store))
                try:
                    self.assertTrue(entered.wait(2))
                    core.close_owned_mirror()
                    self.assertFalse(closed.wait(0.1), "a worker still owns the descriptors")
                finally:
                    release.set()
                with self.assertRaises(mount_io.Unavailable):
                    job.result(2)
                self.assertTrue(closed.wait(2))


@unittest.skipUnless(fixture.UNIX, "P111 uses the independent log-copy Unix socket")
class SlowSecondary(fixture.ReplicaDeletionFixture):
    def test_retry_records_a_slow_new_mirror_before_using_it(self):
        self.enable()
        original = self.capture()["result"]["result"]["revision_id"]
        with TemporaryDirectory() as root, closing(ObjectStore(root)) as replacement:
            self.inst.replica.mirror = replacement
            with slow_mount(root) as (counts, _):
                try:
                    self.inst.retry_replica()
                except UpmsError as error:
                    self.fail(f"retry refused a healthy mirror's custody mark: {error.code}")
            self.assertTrue(replacement.exists(original))
            self.assertTrue(self.inst.replica.custody_ready())
            self.assertGreaterEqual(counts["sync"], 2)

    def test_slow_captures_with_one_four_eight_clients(self):
        self.enable()
        wall = os.environ.get("UPMS_P111_WALL", "1") == "1"
        for clients in (1, 4, 8):
            with self.subTest(clients=clients):
                peers = [self.connection("cli") for _ in range(clients)]
                begin = Barrier(clients)

                def client(peer):
                    request = new_id()
                    refusals = Counter()
                    begin.wait(5)
                    for attempt in range(24):
                        reply = self.call("capture_direct", conn=peer, request_id=request,
                                          text="Synthetic slow mirror capture.")
                        if "result" in reply:
                            return refusals, reply["result"]["result"]["revision_id"]
                        error = reply.get("error")
                        if error == "payload_unavailable":
                            self.assertEqual(reply.get("reason"), "key_deadline", reply)
                            error = "key_deadline"
                        self.assertIn(error, ("replica_unavailable", "release_unavailable", "key_deadline"), reply)
                        refusals[error] += 1
                        self.assertNotEqual(clients, 1, "an uncontended capture waited only for healthy I/O")
                        Event().wait(0.03 * (attempt + 1))
                    self.fail("a repeated capture on a healthy target never finished")

                start = monotonic()
                with slow_mount(self.mirror.root, wall=wall) as (counts, elapsed), ThreadPoolExecutor(clients) as pool:
                    captures = list(pool.map(client, peers))
                errors = sum((errors for errors, _ in captures), Counter())
                refusals = errors.total()
                self.assertTrue(all(self.mirror.exists(unit) for _, unit in captures))
                self.assertGreaterEqual(counts["sync"], clients)
                if clients == 1:
                    self.assertEqual(refusals, 0, "a healthy 2 s sync cannot refuse an uncontended capture")
                print(f"slow capture clients={clients} refusals={refusals}/{clients + refusals} "
                      f"errors={dict(errors)} wall={monotonic() - start:.2f}s modeled_io={elapsed[0]:.0f}s",
                      flush=True)

    def test_slow_mirror_purge_finishes_and_proves_absence(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.purge_to(identity, "purging")
        with slow_mount(self.mirror.root) as (counts, elapsed):
            self.purge_to(identity, "managed_complete")
        self.assertFalse(self.mirror.has_copy({revision}), "the mirror's named and staged copies were removed")
        surfaces = {item["surface"]: item["state"] for item in self.status(identity)["surfaces"]}
        self.assertEqual((surfaces["mirror"], surfaces["mirror_staging"]), ("complete", "complete"))
        self.assertGreaterEqual(counts["sync"], 2)
        print(f"slow purge refusals=0/1 modeled_io={elapsed[0]:.0f}s", flush=True)

    def test_slow_mirror_resynchronizes_200_payloads(self):
        self.enable()
        self.assertIn("result", self.set_replica(False))
        for _ in range(200):
            self.assertIn("result", self.capture())
        units = [unit for unit, in self.sql("SELECT revision_id FROM canonical.event WHERE tenant_id=%s",
                                            (self.tenant,))]
        self.assertEqual(len(units), 200)
        self.assertIn("result", self.set_replica(True))
        with slow_mount(self.mirror.root) as (counts, elapsed):
            self.inst.retry_replica()
        self.assertTrue(all(self.mirror.exists(unit) for unit in units))
        self.assertTrue(self.inst._mirror_history[-1][1][-1], "all 200 objects were proved at the verified cut")
        self.assertGreaterEqual(counts["sync"], 200)
        print(f"slow resynchronization refusals=0/1 objects=200 modeled_io={elapsed[0]:.0f}s", flush=True)

    def test_slow_base_and_wal_publish_after_their_reservations(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        work = Path(self.cfg.data_dir) / "replica-backup"
        work.mkdir(mode=0o700)
        pending = work / "pending"
        pending.mkdir(mode=0o700)
        segment, identity, at = "000000010000000000000001", new_id(), repo.clock()
        (repo.spool / segment).write_bytes(b"fixture WAL")
        (pending / "index.json").write_text(json.dumps(
            {"id": identity, "wal": [segment], "cut": 1, "cut_at": at.isoformat()}))
        for name in (*replica_backup.NAMES, "cut.age"):
            (pending / name).write_bytes(b"fixture archive bytes")
        with (pending / replica_backup.NAMES[0]).open("r+b") as source:
            source.truncate(320 << 20)

        def reserve(txn):
            for kind, name in zip(replica_backup.KINDS, replica_backup.NAMES):
                repo._inventory(txn, kind, f"{identity}/{name}", Range(None, None), at,
                                at + replica_backup.RETENTION, state="staged", secondary_target=target_id)

        target_id = repo.target_id
        self.inst.committer.internal(reserve)
        original = replica_backup._publish

        def check_reservation(source, dest, **kwargs):
            location = str(dest.relative_to(repo.root))
            rows = self.sql("SELECT state FROM canonical.backup_inventory WHERE tenant_id=%s AND location=%s",
                            (self.tenant, location))
            if dest.name != "cut.age":
                self.assertEqual(rows, [("staged",)], "reservation precedes any bytes on the repository")
            return original(source, dest, **kwargs)

        recipient = replica_backup.x25519.Identity.generate().to_public()
        with slow_mount(repo.root, bandwidth=True) as (counts, elapsed), \
                patch.object(replica_backup, "_publish", side_effect=check_reservation):
            try:
                repo._send_wal(self.inst, work, recipient, at)
                repo._finish(self.inst, pending)
            except mount_io.Unavailable:
                self.fail("a healthy repository timed out while publishing reserved bytes")
        self.assertFalse(pending.exists())
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory"
                                  " WHERE tenant_id=%s AND secondary_target=%s AND state='current'",
                                  (self.tenant, target_id)), [(4,)])
        self.assertEqual((repo.root / identity / "base.age").stat().st_size, 320 << 20)
        self.assertGreaterEqual(counts["sync"], 15)
        print(f"slow base and WAL refusals=0/2 base_mib=320 modeled_io={elapsed[0]:.1f}s", flush=True)

    def test_disable_during_a_slow_wal_sync_prevents_the_late_link(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        work = Path(self.cfg.data_dir) / "replica-backup"
        work.mkdir(mode=0o700)
        segment = "000000010000000000000001"
        (repo.spool / segment).write_bytes(b"fixture WAL")
        recipient = replica_backup.x25519.Identity.generate().to_public()
        entered, release = Event(), Event()
        fsync = os.fsync

        def sync(fd):
            if os.readlink(f"/proc/self/fd/{fd}").startswith(str(repo.root / ".tmp.")):
                entered.set()
                self.assertTrue(release.wait(8))
            fsync(fd)

        with patch.object(os, "fsync", sync), ThreadPoolExecutor(1) as pool:
            shipping = pool.submit(repo._send_wal, self.inst, work, recipient, repo.clock())
            try:
                self.assertTrue(entered.wait(3))
                self.assertIn("result", self.set_replica(False))
                self.assertFalse(shipping.done(), "disable finishes while the repository is still syncing")
            finally:
                release.set()
            with self.assertRaisesRegex(UpmsError, "replica_unavailable"):
                shipping.result(3)
        self.assertFalse((repo.root / (segment + ".age")).exists())
        self.assertEqual(self.sql("SELECT state FROM canonical.backup_inventory"
                                  " WHERE tenant_id=%s AND target='secondary'", (self.tenant,)),
                         [("staged",)])

    def test_busy_or_slow_repository_cannot_admit_owner_attestation(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        (repo.root / "unknown").touch()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        item, = [item for item in self.status(identity)["backups"] if item["kind"] == "physical_residual"]

        def attest():
            out = self.send("deletion_attest", request_id=new_id(), kind="attest_copy", deletion_id=identity,
                            copy=item["copy"], credential=self.secrets["owner"], reason="fixture destruction")
            return json.loads(out["envelope"])["error"]

        entered, released = Event(), Event()

        def busy():
            entered.set()
            self.assertTrue(released.wait(7))
            mount_io.checkpoint()

        with ThreadPoolExecutor(1) as pool:
            pending = pool.submit(repo.io.call, busy)
            try:
                self.assertTrue(entered.wait(2))
                self.assertEqual(attest(), {"error": "forbidden", "reason": "managed_copy"})
            finally:
                released.set()
            pending.result(2)
        with slow_mount(repo.root) as (counts, _):
            self.assertEqual(attest(), {"error": "forbidden", "reason": "managed_copy"})
        self.assertGreaterEqual(counts["listing"], 1)
        self.assertIn("result", self.set_replica(False))
        self.assertIsNone(attest(), "the owner's attestation is accepted after an actual disable")

    def test_connected_standby_has_a_client_query_deadline(self):
        standby = self.inst.replica.standby
        with standby.connect() as conn:
            backend = conn.info.backend_pid
            conn.execute("SET statement_timeout = 0")
            with patch.object(standby, "head", side_effect=lambda db, _: db.execute("SELECT pg_sleep(4)").fetchone()):
                with self.assertRaisesRegex(UpmsError, "replica_unavailable"):
                    standby.secondary_head(conn, self.tenant)
            self.assertTrue(conn.closed, "a timed-out client cannot credit replay")
        # The client has returned, but its fixture query can still have a
        # standby snapshot. Drain it before the next test uses this cluster.
        until = monotonic() + 5
        while self.sql("SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE pid=%s)", (backend,),
                       dsn=self.secondary_dsn)[0][0]:
            self.assertLess(monotonic(), until, "the fixture's standby query did not drain")
            Event().wait(0.05)
        with standby.connect() as conn:
            self.assertIsNotNone(standby.secondary_head(conn, self.tenant))
