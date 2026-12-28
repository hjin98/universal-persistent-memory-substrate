"""W-18 (evidence 1.90 section 4.4; D4 section 16, disk admission) on an ordinary data directory.

The directory holds what an instance keeps there: the PostgreSQL cluster with its write-ahead log, the
objects, the keys and the local log. An empty file stands only for what is already in use at the start.
Everything after that is written by captures, indexing, embedding and purge rewrites through the product.

``UPMS_W18_FULL=1`` runs the case as written (``FullGrowth``): 12 GiB allocated, 8 GiB used, about 1.6 GiB
of real growth. ``ShortGrowth`` runs the same steps from 256 MiB below the boundary. It guards the code
from day to day and is no evidence for W-18."""
import base64
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from threading import Event, Thread
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import bootstrap, config, daemon, resources, worker
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, test_restore_assembly
from .pgcluster import Cluster
from .test_increment10b import MODEL_DIR
from .test_increment11a_db import SearchCase
from .test_restore_assembly import PG_BIN, UNIX, released

MIB, GIB = 1 << 20, 1 << 30
FULL = os.environ.get("UPMS_W18_FULL") == "1"
FILE = 10 * MIB                                                    # the largest declared file (D4 8.2)


def measured(root):
    """The directory's size, measured here and not by the product."""
    total = 0
    for folder, _, names in os.walk(root):
        for name in names:
            try:
                total += os.lstat(os.path.join(folder, name)).st_size
            except FileNotFoundError:
                pass
    return total


class Allocated(SearchCase):
    """An instance whose PostgreSQL cluster lies in its data directory, as `upms init` puts it."""

    allocation = None

    @classmethod
    def setUpClass(cls):
        own = Cluster()
        cls.addClassCleanup(own.stop)
        cls.data_dir = os.path.join(own.root, "data")
        os.mkdir(cls.data_dir, 0o700)
        own.data = config.pg_data_path(cls.data_dir)
        own.start()
        render = config.render
        with patch.object(base, "cluster", lambda: own), patch.object(
                config, "render", lambda **given: render(**{**given, "data_dir": cls.data_dir,
                                                            "allocation_bytes": cls.allocation})):
            super().setUpClass()
        # The product's own monitor samples the directory, in place of the fixture's frozen sample.
        cls.disk = cls.inst.committer.disk
        cls.disk.clock = time.monotonic
        cls.disk.refresh()
        monitor = Thread(target=cls.d._monitor_disk, daemon=True)
        monitor.start()
        cls.addClassCleanup(monitor.join, 30)
        cls.addClassCleanup(cls.d._stop.set)

    def refusal(self, reply):
        """The error and its reason in a capture's reply, or None once it is committed."""
        result = reply if "error" in reply else reply["result"]
        if result.get("outcome") == "committed":
            return None
        result = result.get("result", result)
        return result["error"], result.get("reason")


class Growth(Allocated):
    allocation = 12 * GIB
    boundary = allocation - max(2 * GIB, allocation // 5)          # D4 section 16
    start = None                                                   # bytes in use when the growth begins
    # This case's own tolerances. D4 sets only the allocation as the upper bound.
    near = 3 * FILE                                                # one file's charge: staged twice, then published
    overshoot = 256 * MIB
    beside = 1                                                     # jobs of each other kind completed beside captures

    def second_human(self):
        """F-MULTI: a second person with a scope that no language or embedding processor serves."""
        self.sql("DROP INDEX canonical.principal_one_human")
        # The product takes the first personal scope of a human for the tenant's own.
        scope, person, secret = "z" * 26, new_id(), os.urandom(32)
        self.assertLess(self.scope, scope)
        key = self.inst.committer.kms.create_scope_key()

        def provision(txn):
            txn.insert("principal", {"principal_id": person, "principal_kind": "human",
                                     "credential_hmac": bootstrap.credential_hmac(self.inst.server_key, secret)})
            txn.insert("scope", {"scope_id": scope, "scope_type": "personal", "owner": person,
                                 "config_revision": 1, "scope_key_ref": key})
            txn.insert("scope_key_version", {"scope_key_ref": key, "scope_id": scope, "version": 1, "state": "live"})
            txn.insert("permission_revision", {"scope_id": scope, "revision_no": 1, "entries": [
                {"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}]})
            txn.insert("scope_config", {"scope_id": scope, "revision_no": 1, "eligible_processors": [],
                                        "narrative_language": "en", "quota_bytes": 16 * GIB,
                                        "default_session_grant": bootstrap.DEFAULT_SESSION_GRANT})
            txn.insert("epoch", {"scope_id": scope})

        self.inst.committer.internal(provision)

        def connect():
            conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
            conn.hello({"op": "hello", "owner_credential": secret.hex(),
                        "transmitter_credential": self.secret["cli"].hex()})
            return conn

        return scope, connect

    @staticmethod
    def file(size=FILE):
        """A drawing in characters: many bytes and hardly a term, so that its indexing stays short."""
        line = ("\u2500" * 100 + "\n").encode()
        return base64.b64encode((line * (size // len(line) + 1))[:size // len(line) * len(line)]).decode()

    def work(self, lane, record=None):
        """One pass of the product's worker over a lane. True when it published something.

        The second person's files are left waiting: a batch takes up to 256 waiting spans whatever
        their size, and an index of that much text needs more memory and time than this case has."""
        builder, published = self.builder(), False
        for job in builder.client.call("index_schedule", lane=lane)["work"]:
            if job["scope"] != self.scope:
                continue
            kind, began, error = "embedding" if job.get("tier") == "A" else "index", time.monotonic(), None
            try:
                segment = builder.run_scheduled(**job, lane=lane)
                published |= segment is not None
                error = None if segment is not None else ("nothing published", None)
            except UpmsError as refused:                          # upms-worker logs any typed refusal and goes on
                error = refused.code, refused.fields.get("reason")
            if record is not None:
                record(kind, began, error)
        return published

    def grow(self):
        other_scope, as_other = self.second_human()
        ballast = Path(self.data_dir) / "already-in-use"
        # Text that is indexed and embedded before the growth, for the purges to rewrite.
        sentence = "The harbour crew repaired lantern {} before the morning tide. "
        seeds = [self.capture_text("".join(sentence.format(100 * n + k) for k in range(8))) for n in range(40)]
        kept = [seeds.pop() for _ in range(3)]
        while any([self.work(lane) for lane in ("ordinary", "sweep")]):
            pass
        self.assertTrue(self.descriptors())
        with ballast.open("wb") as empty:                          # the starting fill, and only that
            empty.truncate(self.start - measured(self.data_dir))
        fill = ballast.stat().st_size
        self.disk.refresh()

        done, sizes, stop, stored = [], [], Event(), []

        def meter():
            while not stop.wait(0.1):
                sizes.append((time.monotonic(), measured(self.data_dir)))

        def record(kind, began, error=None):
            done.append((kind, began, time.monotonic(), error))
            if error == ("disk_reserve", None):
                stop.wait(0.1)

        def capture_files():
            conn, size = as_other(), FILE
            while not stop.wait(0.5):                              # the ordinary lane starts only between captures
                began = time.monotonic()
                reply = self.store_file(conn, other_scope, files[size])
                record("capture", began, self.refusal(reply))
                if self.refusal(reply) is None:
                    stored.append(reply["result"]["result"]["revision_id"])
                else:
                    size = max(size // 2, min(files))              # what is refused may fit in halves

        def capture_notes():
            conn, n = self.connection("cli"), 0
            while not stop.wait(0.5):
                n, began = n + 1, time.monotonic()
                record("capture", began, self.refusal(self.call(
                    conn, "capture_direct", request_id=new_id(), text=sentence.format(f"{n} again") * 16)))

        def process(lane):
            while not stop.wait(0.05):
                self.work(lane, record)

        def purge():
            while seeds and not stop.wait(8):
                began = time.monotonic()
                self.finish_purge(self.drop([seeds.pop()])["deletion_id"])
                record("purge", began)

        # The worker is a process of its own and ends itself when a key outlives its lease. Here it
        # shares this process, so its end is recorded; the expired key fails that job in any case.
        ended = patch.object(worker, "os", SimpleNamespace(_exit=lambda code: done.append(
            ("worker exit", time.monotonic(), time.monotonic(), code))))
        files = {FILE >> halved: self.file(FILE >> halved) for halved in range(8)}
        jobs = [(capture_files,), (capture_files,), (capture_notes,), (process, "ordinary"), (process, "sweep"), (purge,)]
        with ended, ThreadPoolExecutor(len(jobs) + 1) as pool:
            running = [pool.submit(meter), *(pool.submit(*job) for job in jobs)]
            try:
                began = time.monotonic()
                while not self.settled(sizes):
                    time.sleep(0.2)
                    for job in running:
                        if job.done():
                            job.result()                           # its own error, if it had one
                            self.fail("a writer ended before the boundary")
                    self.assertLessEqual(sizes[-1][1] if sizes else 0, self.boundary + self.overshoot, "ingestion goes on")
                    self.assertLess(time.monotonic() - began, 1200, "the boundary was not reached")
                # At the boundary, with the writers still trying: every nonessential kind is refused.
                self.assertEqual(self.refusal(self.store_file(as_other(), other_scope, files[FILE])), ("disk_reserve", None))
                for tier in ("E1", "E2", "A"):
                    self.assertEqual(self.build_refusal(tier), ("disk_reserve", None))
                # Restrictions, a barrier and a purge that rewrites its segments go on.
                self.applied("suppress", kept[0], conn=self.owner)
                self.embargo(kept[1])
                rewritten = self.drop([kept[2]])["deletion_id"]
                self.assertTrue(self.sql("SELECT jsonb_array_length(rewrite_segments) > 0 FROM canonical.deletion"
                                         " WHERE deletion_id=%s", (rewritten,))[0][0])
                self.finish_purge(rewritten)
                self.assertGreaterEqual(sizes[-1][1], self.boundary - self.near)
            finally:
                stop.set()
            for job in running:
                job.result(300)
        self.assertEqual(ballast.stat().st_size, fill)             # the growth is the writers' own
        self.check(done, sizes)
        self.account_for_admitted_work(as_other(), other_scope, files[FILE], stored)

    def build_refusal(self, tier):
        """The first answer that is not about another worker or a purge holding the scope."""
        for _ in range(200):
            try:
                if self.build("append", tier=tier) is not None:
                    return None
            except UpmsError as error:
                if error.code not in ("processing_deferred", "revision_conflict"):
                    return error.code, error.fields.get("reason")
            time.sleep(0.05)
        self.fail(f"no answer about {tier}")

    def settled(self, sizes):
        """Whether the directory has been at the boundary for as long as one sample may serve."""
        recent = [size for at, size in sizes[-400:] if at >= sizes[-1][0] - resources.DISK_MAX_AGE] if sizes else []
        return bool(sizes) and sizes[-1][0] - sizes[0][0] > resources.DISK_MAX_AGE and min(recent) >= self.boundary

    def check(self, done, sizes):
        captures = [(began, ended) for kind, began, ended, error in done if kind == "capture" and error is None]
        for kind in ("index", "embedding", "purge"):
            beside = sum(error is None and any(began < end and start < ended for start, end in captures)
                         for name, began, ended, error in done if name == kind)
            self.assertGreaterEqual(beside, self.beside, f"{kind} work completed beside captures")
        peak = max(size for _, size in sizes)
        self.assertGreaterEqual(peak, self.boundary - self.near, "the growth ended early")
        self.assertLessEqual(peak, self.allocation)
        self.assertLessEqual(peak, self.boundary + self.overshoot)
        # Whatever began after the directory had been at the boundary for as long as one sample may
        # serve was refused: the product had seen the size by then.
        for kind, began, ended, error in done:
            seen = [sample for sample in sizes if sample[0] <= began]
            if kind in ("capture", "index", "embedding") and seen and self.settled(seen):
                self.assertIsNotNone(error, f"{kind} was admitted beyond the boundary")

    def account_for_admitted_work(self, conn, scope, text, stored):
        """Admitted files that are not written yet count: the next one is refused while the disk has room."""
        while measured(self.data_dir) > self.boundary - 100 * MIB:
            self.finish_purge(self.drop([stored.pop(0)], conn)["deletion_id"])
        self.disk.refresh()
        entered, resume, stage = [], Event(), self.inst.store.stage

        def hold(*args):
            entered.append(args)
            self.assertTrue(resume.wait(120))
            return stage(*args)

        with ThreadPoolExecutor(16) as pool, patch.object(self.inst.store, "stage", hold):
            waiting = []
            try:
                while not (waiting and waiting[-1].done()):
                    self.assertLess(len(waiting), 16, "admitted work is not counted")
                    held = len(entered)
                    waiting.append(pool.submit(self.store_file, conn, scope, text))
                    while len(entered) == held and not waiting[-1].done():
                        time.sleep(0.01)
                self.assertEqual(self.refusal(waiting.pop().result()), ("disk_reserve", None))
                self.assertGreaterEqual(len(waiting), 2)
                self.assertLess(measured(self.data_dir) + self.near, self.boundary)
            finally:
                resume.set()
            # Each asks again before it commits, against charges that stand until the next sample.
            answers = {self.refusal(admitted.result(120)) for admitted in waiting}
            self.assertLessEqual(answers, {None, ("disk_reserve", None)})
        self.disk.refresh()
        self.assertIsNone(self.refusal(self.store_file(conn, scope, text)))
        self.assertLessEqual(measured(self.data_dir), self.boundary)

    def store_file(self, conn, scope, text):
        return self.call(conn, "capture_direct", request_id=new_id(), scope=scope, file_bytes=text, file_type="text")


class ShortGrowth(Growth):
    start = Growth.boundary - 256 * MIB

    def test_a_short_growth_stops_at_the_reserve_and_barriers_and_purge_continue(self):
        self.grow()


@unittest.skipUnless(FULL, "set UPMS_W18_FULL=1: writes several GB")
class FullGrowth(Growth):
    start = 8 * GIB
    beside = 3

    def test_W18_real_growth_stops_at_the_reserve_and_barriers_and_purge_continue(self):
        self.grow()


class WholeAllocationIsReserve(Allocated):
    allocation = 2 * GIB

    def test_W18_two_gib_allocation_refuses_nonessential_ingestion_at_once(self):
        self.assertLess(measured(self.data_dir), GIB)              # nearly empty, and refused all the same
        self.assertEqual(self.refusal(self.call(self.owner, "capture_direct", request_id=new_id(), text="A note.")),
                         ("disk_reserve", None))
        for tier in ("E1", "E2", "A"):
            with self.assertRaises(UpmsError) as refused:
                self.build(tier=tier)
            self.assertEqual((refused.exception.code, refused.exception.fields), ("disk_reserve", {}))
        self.assertEqual(self.ok(self.owner, "set_permissions", request_id=new_id(), scope_id=self.scope,
                                 expected_revision=1, entries=[{"who": "owner", "rights": "r---"},
                                                               {"who": "other", "rights": "----"}])["outcome"],
                         "committed")


WAITING = ("SELECT processing_kind, outcome, count(*) FROM canonical.processing WHERE invoker = 'indexer' GROUP BY 1, 2")


@unittest.skipUnless(UNIX and PG_BIN and MODEL_DIR, "requires local daemon processes and the pinned embedding model")
class ServedGrowth(test_restore_assembly.ServedProcess, unittest.TestCase):
    """The short growth again, with upmsd, upms-worker and `upms add` each in a process of its own, on the directory that
    `upms init` made: 4 GiB allocated, so the reserve is 2 GiB. No evidence for the row's 12 GiB."""
    allocation = 4 * GIB
    boundary = allocation - 2 * GIB
    room = 64 * MIB
    file = staticmethod(Growth.file)

    def finished(self):
        """The finished jobs of the index worker, by kind."""
        return dict(self.sql_target("SELECT processing_kind, count(*) FROM canonical.processing WHERE invoker='indexer'"
                                    " AND outcome IN ('completed', 'partial') GROUP BY 1"))

    def test_W18_the_processes_together_stop_at_the_reserve_and_barriers_and_purge_continue(self):
        from upms import credentials
        from upms.client import IndexClient
        from upms.index_jobs import REBUILD

        self.assertEqual(self.product_cfg.allocation_bytes, self.allocation)
        root = self.product_cfg.data_dir
        sentence = "The harbour crew repaired lantern {} before the morning tide. "
        with self.client() as client:
            seeds = [self.capture(client, "".join(sentence.format(100 * n + k) for k in range(8))) for n in range(12)]
        for _ in range(8):
            with self.index_worker("--once") as process:
                process.stderr.read()
        with (Path(root) / "already-in-use").open("wb") as empty:  # the starting fill, and only that
            empty.truncate(self.boundary - self.room - measured(root))
        before, sizes, stop, stored, notes = self.finished(), [], Event(), [], []

        def meter():
            while not stop.wait(0.1):
                sizes.append((time.monotonic(), measured(root)))

        def beside():
            """Whether the worker has finished indexing and embedding since the growth began."""
            now = self.finished()
            return all(sum(now.get(kind, 0) for kind in kinds) > sum(before.get(kind, 0) for kind in kinds)
                       for kinds in (("e1_segment", "e2_rule_extraction"), ("embedding",)))

        def capture_files():
            text = self.file(MIB // 2)
            while not stop.wait(1):                                # the ordinary lane starts only between captures
                if len(stored) == 3 and not beside():              # the notes go on
                    continue
                with self.client() as client:
                    reply = client.call("capture_direct", request_id=new_id(), file_bytes=text, file_type="text")
                    stored.append(reply["outcome"])

        def refused(work):
            while not stop.is_set():
                try:
                    work()
                except UpmsError as error:
                    self.assertEqual(error.code, "disk_reserve")
                    stop.wait(0.5)

        def capture_notes():
            while not stop.wait(0.5):
                if len(notes) >= 5 and not beside():        # the index of each note comes before embedding's turn
                    continue
                done = self.front("add", sentence.format(len(notes)) * 16)
                notes.append(done.returncode)
                if done.returncode:
                    self.assertIn("disk_reserve", done.stderr)

        log = Path(self.root) / "worker-log"
        jobs = [(meter,), (refused, capture_files), (capture_notes,)]
        with log.open("wb") as lines, self.index_worker(stderr=lines) as process, ThreadPoolExecutor(len(jobs)) as pool:
            running = [pool.submit(*job) for job in jobs]
            try:
                began = time.monotonic()
                ongoing_purge = None
                while not Growth.settled(self, sizes):
                    if ongoing_purge is None and stored and notes.count(0):
                        with self.client() as client:
                            token = self.preview(client, seeds[2])
                            ongoing_purge = released(client, client.call(
                                "delete_confirm", request_id=new_id(), confirmation_token=token))["deletion_id"]
                        self.assertLess(measured(root), self.boundary, "growth already stopped")
                        self.assertTrue(self.sql_target(
                            "SELECT 1 FROM canonical.segment WHERE state = 'published'"
                            " AND first_position <= (SELECT commit_position FROM canonical.record WHERE revision_id=%s)"
                            " AND covered_watermark >= (SELECT commit_position FROM canonical.record WHERE revision_id=%s)",
                            (seeds[2], seeds[2])))
                    time.sleep(0.2)
                    for job in running:
                        if job.done():
                            job.result()
                            self.fail("a writer ended before the boundary")
                    self.assertLess(time.monotonic() - began, 600, "the boundary was not reached: "
                                    f"{sizes[:1]} {sizes[-1:]} stored={stored} notes={Counter(notes)}"
                                    f" before={before} now={self.finished()}"
                                    f" queue={self.sql_target(WAITING)}"
                                    f" worker={log.read_text()[-1500:]}")
                self.assertIsNotNone(ongoing_purge)
                late = self.front("add", "A synthetic note at the boundary.")
                self.assertEqual((late.returncode, "disk_reserve" in late.stderr), (1, True))
                cfg = self.product_cfg
                places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
                (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (seeds[0],))
                for tier in ("E1", "E2", "A"):
                    with self.subTest(tier=tier), IndexClient(cfg.socket, places) as indexer:
                        deadline = time.monotonic() + 30
                        while True:
                            with self.assertRaises(UpmsError) as refused_job:
                                indexer.call("index_begin", scope=scope, mode=REBUILD, tier=tier, lane="ordinary",
                                             attempt=new_id())
                            error = refused_job.exception
                            if error.code == "disk_reserve":
                                break
                            # The transport can lose the lane to ingestion before reaching disk admission.
                            self.assertEqual(error.code, "processing_deferred")
                            self.assertIn(error.fields.get("reason"), {"capture_priority", "worker_saturated",
                                                                        "worker_lock"})
                            self.assertLess(time.monotonic(), deadline, "no reserve verdict for this tier")
                            time.sleep(0.1)
                # A barrier, and a purge that rewrites its segments, go on.
                with self.client() as client:
                    self.assertNotIn("error", released(client, client.call(
                        "suppress", request_id=new_id(), target_revision=seeds[0])))
                    token = self.preview(client, seeds[1])
                    gone = released(client, client.call("delete_confirm", request_id=new_id(), confirmation_token=token))
                deadline = time.monotonic() + 120
                while self.sql_target("SELECT state FROM canonical.deletion WHERE deletion_id=%s",
                                      (gone["deletion_id"],))[0][0] not in ("purged_live", "managed_complete", "complete"):
                    self.assertLess(time.monotonic(), deadline, "the purge did not end")
                    time.sleep(0.2)
                self.assertIn(self.sql_target("SELECT state FROM canonical.deletion WHERE deletion_id=%s",
                                              (ongoing_purge,))[0][0], ("purged_live", "managed_complete", "complete"))
                self.assertIsNone(process.poll())
            finally:
                stop.set()
            for job in running:
                job.result(120)
        peak, after = max(size for _, size in sizes), self.finished()
        print("W-18 processes: " + json.dumps({"peak_over_boundary_mib": round((peak - self.boundary) / MIB, 1),
              "files": len(stored), "notes": notes.count(0), "refused_notes": notes.count(1), "before": before,
              "after": after, "seconds": round(sizes[-1][0] - sizes[0][0])}), flush=True)
        self.assertLessEqual(peak, self.boundary + Growth.overshoot)
        self.assertGreater(notes.count(0), 0)
        self.assertTrue(beside(), "no indexing or no embedding beside the captures")
        self.assertIn(b"index_job_refused disk_reserve", log.read_bytes())
