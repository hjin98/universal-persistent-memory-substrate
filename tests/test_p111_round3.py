"""Transaction-bound staging and secondary publication under slow I/O."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager, nullcontext
from dataclasses import replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Lock, RLock
from time import monotonic
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import psycopg
from psycopg.types.range import Range

from upms import authz, backup_work, capture, deletion, mirror, mount_io, opening, purge, reads, replica, replica_backup
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore
from . import test_replica as fixture
from .test_p111 import slow_mount
from .test_session_capture import NONE, fields


def drain(test, lane):
    with lane._changed:
        test.assertTrue(lane._changed.wait_for(lambda: lane._work is None, timeout=5))


class SecondaryFences(unittest.TestCase):
    def test_staging_allowance_is_capped_and_belongs_to_the_measured_store(self):
        lane, first, other = mount_io.Mount(), object(), object()
        elapsed = [0.0]

        def sync(seconds):
            elapsed[0] += seconds

        def transfer(delay):
            sync(delay)
            mount_io.checkpoint()
            sync(delay)

        with patch.object(mount_io, "monotonic", lambda: monotonic() + elapsed[0]):
            with self.assertRaises(mount_io.Busy):
                lane.call(transfer, 3, short=True, staging=first)
            drain(self, lane)
            self.assertEqual(lane._stage_wait, (first, 8), "a stage that ended late gives only a capped allowance")
            with self.assertRaises(mount_io.Busy):
                lane.call(transfer, 0.3, short=True, staging=other)
            drain(self, lane)
            lane.call(transfer, 0.3, short=True, staging=other)
            drain(self, lane)
            with self.assertRaises(mount_io.Busy):
                lane.call(transfer, 9, short=True, staging=other)
            drain(self, lane)
            self.assertIsNone(lane._stage_wait, "a stage that could not end within the cap earns no longer wait")

    def test_a_transaction_stage_passes_a_publication_that_waits_for_the_commit_lock(self):
        with TemporaryDirectory() as primary, TemporaryDirectory() as secondary, \
                closing(ObjectStore(primary)) as first, closing(ObjectStore(secondary)) as second:
            replica.Core(None, None, None, mirror=second)
            commit, asked = RLock(), Event()

            @contextmanager
            def admit():
                asked.set()
                with commit:
                    yield

            waiting = first.stage(new_id(), new_id(), b"committed text")
            mirror.stage(first, second, waiting)
            with ThreadPoolExecutor(1) as pool:
                with commit:
                    publication = pool.submit(mirror.publish, second, waiting.unit, waiting.digest, waiting.run_id,
                                              admit=admit)
                    self.assertTrue(asked.wait(3))
                    mirror.stage(first, second, first.stage(new_id(), new_id(), b"checkpoint"), short=True)
                publication.result(5)
            self.assertTrue(second.exists(waiting.unit))

    def test_stalled_naming_releases_admission_near_half_a_second(self):
        lane, fence = mount_io.Mount(), Lock()
        entered, release = Event(), Event()

        def name():
            with mount_io.admission():
                entered.set()
                release.wait(7)

        with ThreadPoolExecutor(1) as pool:
            job = pool.submit(lane.call, name, guard=lambda: fence)
            try:
                self.assertTrue(entered.wait(2))
                self.assertTrue(fence.acquire(timeout=1.25), "a naming syscall held the fence past its budget")
                fence.release()
                with self.assertRaises(mount_io.Busy):
                    job.result(1)
            finally:
                release.set()
        drain(self, lane)

    def test_refused_admission_never_runs_the_naming_step(self):
        lane = mount_io.Mount()
        named = []

        @contextmanager
        def refuse():
            raise UpmsError("forbidden")
            yield

        def name():
            with mount_io.admission():
                named.append(True)

        with self.assertRaisesRegex(UpmsError, "forbidden"):
            lane.call(name, guard=refuse)
        self.assertEqual(named, [])

    def test_late_uncommitted_stage_is_discarded(self):
        with TemporaryDirectory() as root, closing(ObjectStore(root)) as store:
            core = replica.Core(None, None, None, mirror=store)
            entered, release = Event(), Event()
            unit, run = new_id(), new_id()
            real = os.fsync

            def slow(fd):
                entered.set()
                release.wait(5)
                real(fd)

            with patch.object(os, "fsync", slow), ThreadPoolExecutor(1) as pool:
                job = pool.submit(mirror.disk, store, store.stage, run, unit, b"staged bytes",
                                  short=True, staging=store)
                try:
                    self.assertTrue(entered.wait(2))
                    with self.assertRaises(mount_io.Busy):
                        job.result(1.25)
                finally:
                    release.set()
                drain(self, core._mirror_stage_io)
            self.assertFalse(store.has_staged({unit}), "a refused stage did not clean its temporary name")

    def test_timely_object_name_survives_late_stage_consumption(self):
        with TemporaryDirectory() as root, closing(ObjectStore(root)) as store:
            core = replica.Core(None, None, None, mirror=store)
            staged = store.stage(new_id(), new_id(), b"only durable stage")
            entered, release = Event(), Event()
            unlink = os.unlink

            def consume(name, **kwargs):
                unlink(name, **kwargs)
                if name == staged.name:
                    entered.set()
                    release.wait(5)

            with patch.object(os, "unlink", consume), ThreadPoolExecutor(1) as pool:
                job = pool.submit(mirror.publish, store, staged.unit, staged.digest, staged.run_id,
                                  admit=nullcontext)
                try:
                    self.assertTrue(entered.wait(2))
                    with self.assertRaisesRegex(UpmsError, "replica_unavailable"):
                        job.result(1.25)
                finally:
                    release.set()
                drain(self, core.mirror_io)
            self.assertTrue(store.exists(staged.unit), "late stage consumption erased the timely object name")
            self.assertEqual(store.get(staged.unit, staged.digest), b"only durable stage")
            self.assertFalse(store.has_staged({staged.unit}))

    def test_timely_repository_name_survives_late_verification(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            source, final = root / "sealed", root / "final.age"
            source.write_bytes(b"ciphertext")
            lane = mount_io.Mount()
            entered, release = Event(), Event()
            digest = replica_backup._digest

            def verify(path):
                if path == final:
                    entered.set()
                    release.wait(5)
                return digest(path)

            with (patch.object(mount_io, "STEP_WAIT", 0.15), patch.object(replica_backup, "_digest", verify),
                  ThreadPoolExecutor(1) as pool):
                job = pool.submit(lane.call, replica_backup._publish, source, final, admit=mount_io.admission,
                                  guard=nullcontext)
                try:
                    self.assertTrue(entered.wait(2))
                    with self.assertRaises(mount_io.Unavailable):
                        job.result(1.25)
                finally:
                    release.set()
                drain(self, lane)
            self.assertTrue(final.is_file(), "the successful link was not part of the later timeout")
            self.assertEqual(final.read_bytes(), source.read_bytes())

    def test_publication_waits_for_sweep_before_taking_commit(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            data, target, spool = (root / name for name in ("data", "repo", "spool"))
            for path in (data, target, spool):
                path.mkdir()
            repo = replica_backup.Repository(root=target, spool_dir=spool, replication_dsn=None)
            instance = SimpleNamespace(cfg=SimpleNamespace(data_dir=data),
                                       replica=SimpleNamespace(active=True, backups=repo),
                                       committer=SimpleNamespace(_commit_lock=RLock()))
            source, dest = root / "sealed", target / "final.age"
            source.write_bytes(b"ciphertext")
            waiting = Event()

            @contextmanager
            def admit():
                waiting.set()
                with repo._publication(instance):
                    yield

            with ThreadPoolExecutor(1) as pool:
                with backup_work.exclusive(data):
                    result = pool.submit(repo.io.call, replica_backup._publish, source, dest,
                                         admit=mount_io.admission, guard=admit)
                    self.assertTrue(waiting.wait(2))
                    self.assertTrue(instance.committer._commit_lock.acquire(timeout=1.25))
                    instance.committer._commit_lock.release()
                    self.assertFalse(dest.exists())
                    Event().wait(0.15)
                    self.assertFalse(result.done(), "the sweep threw away the transfer")
                result.result(2)
            self.assertEqual(dest.read_bytes(), source.read_bytes())

    def test_busy_repository_only_vetoes_its_own_target(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            target, spool = root / "repo", root / "spool"
            target.mkdir()
            spool.mkdir()
            repo = replica_backup.Repository(root=target, spool_dir=spool, replication_dsn=None)
            current = repo.target_id
            committer = SimpleNamespace(replica=SimpleNamespace(active=True, backups=repo))
            entered, release = Event(), Event()

            def busy():
                entered.set()
                release.wait(5)

            with ThreadPoolExecutor(1) as pool:
                pending = pool.submit(repo.io.call, busy)
                try:
                    self.assertTrue(entered.wait(2))
                    self.assertTrue(deletion._physical_residual_attestable(committer, "secondary", "former"))
                    self.assertFalse(deletion._physical_residual_attestable(committer, "secondary", current))
                finally:
                    release.set()
                pending.result(2)
            self.assertFalse(deletion._physical_residual_attestable(committer, "secondary", current))

    def test_repository_pins_the_resolved_locator_before_it_can_attest_a_former_target(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            live, other, link, spool = (root / name for name in ("live", "old", "configured", "spool"))
            for directory in (live, other, spool):
                directory.mkdir()
            link.symlink_to(live, target_is_directory=True)
            repo = replica_backup.Repository(root=link, spool_dir=spool, replication_dsn=None)
            repo.io.call(repo._pin_root)
            bound = repo.pinned_target
            link.unlink()
            link.symlink_to(other, target_is_directory=True)
            self.assertEqual(repo.root, live, "a changed alias must not send payload to a former target")
            self.assertIsNotNone(bound)
            self.assertEqual(repo.target_id, bound)

    def test_a_repository_path_that_now_leads_elsewhere_is_unproved(self):
        with TemporaryDirectory() as root:
            root = Path(root).resolve()
            live, other, spool = (root / name for name in ("live", "other", "spool"))
            for directory in (live, other, spool):
                directory.mkdir()
            repo = replica_backup.Repository(root=live, spool_dir=spool, replication_dsn=None)
            self.assertIsNotNone(repo.target_id)
            live.rename(root / "moved")
            live.symlink_to(other, target_is_directory=True)
            with self.assertRaisesRegex(backup_work.Unproved, "repository_binding_changed"):
                repo.bound_target(short=True)


@unittest.skipUnless(fixture.UNIX, "replica fixtures need Unix sockets")
class TransactionStages(fixture.ReplicaDeletionFixture):
    shapes = ("checkpoint", "correction", "checkpoint correction", "rendering correction",
              "redaction", "prepared redaction")

    def arguments(self, kind):
        request = new_id()
        args = {"request_id": request}
        if kind == "checkpoint":
            return "save_checkpoint", {**fields(), **args}
        if kind == "checkpoint correction":
            body = self.reply("save_checkpoint", {**fields(), "request_id": new_id()})["result"]
            return "correct", {**args, "target_revision": body["revision_id"], "replacement": fields()}
        revision = self.capture()["result"]["result"]["revision_id"]
        if kind == "rendering correction":
            edits = [{"insert_at": 0, "text": "Fixture ", "link_ref": revision, "basis": "author context"}]
            peer = self.mcp_session()
            raw = self.call("add_rendering", conn=peer, request_id=new_id(), of_revision=revision, of_span=0,
                            declarations=NONE, edits=edits)
            self.assertIn("result", raw)
            receipt = json.loads(raw["result"]["envelope"])
            self.assertIsNone(receipt["error"], receipt["error"])
            rendering = receipt["result"]["revision_id"]
            return "correct", {**args, "target_revision": rendering, "replacement": {"edits": edits}}
        if kind == "correction":
            return "correct", {**args, "target_revision": revision, "replacement": "revised fixture"}
        return "redact", {**args, "event_revision": revision, "remove_spans": [{"byte_start": 0, "byte_end": 9}]}

    def reply(self, operation, args):
        response = self.call(operation, **args)
        if "result" in response:
            return json.loads(response["result"]["envelope"])
        return {"error": response}

    def prepared(self, kind):
        return patch.object(opening, "LIMIT", 0) if kind == "prepared redaction" else nullcontext()

    def check_redaction_path(self, op, kind, args):
        if op == "redact":
            ref = self.inst.committer.binding(self.ids["owner"], args["request_id"], "redaction", {})["request_ref"]
            entry, = [item.body for item in self.inst.logged.log.entries()
                      if item.body.get("request_binding", {}).get("request_ref") == ref]
            self.assertEqual(entry["replayable_state"].get("prepared_payload", False), kind == "prepared redaction")

    def test_position_bound_and_lifecycle_stages_commit_on_a_slow_mirror(self):
        self.enable()
        lane = self.inst.replica._mirror_stage_io
        for seconds in (0.3, 1.0, 3.0):
            for kind in self.shapes:
                with self.subTest(sync=seconds, write=kind):
                    op, args = self.arguments(kind)
                    lane._stage_wait = None
                    intervening = None
                    wall = os.environ.get("UPMS_R3_WALL") == "1"
                    with self.prepared(kind), slow_mount(self.mirror.root, wall=wall, sync_seconds=seconds) as (counts, _):
                        for attempt in range(1, 6):
                            receipt = self.reply(op, args)
                            if receipt["error"] is None:
                                break
                            self.assertIn(receipt["error"]["error"], ("replica_unavailable", "release_unavailable"),
                                          receipt["error"])
                            drain(self, lane)
                            if attempt == 1 and "checkpoint" in kind:
                                intervening = self.inst.committer.internal(lambda txn: txn.position)
                        else:
                            self.fail("the same write never completed on a healthy mirror")
                    self.assertGreaterEqual(counts["sync"], 2)
                    self.check_redaction_path(op, kind, args)
                    revision = receipt["result"]["revision_id"]
                    self.assertTrue(self.mirror.exists(revision))
                    if "checkpoint" in kind:
                        ref, position = self.sql("SELECT payload_ref, commit_position FROM canonical.event"
                                                 " WHERE tenant_id=%s AND revision_id=%s",
                                                 (self.tenant, revision))[0]
                        unit, digest, _ = capture.parse_payload_ref(ref)
                        self.assertEqual(self.mirror.get(unit, digest), self.inst.store.get(unit, digest))
                        committer = self.inst.committer
                        with psycopg.connect(committer.conninfo, autocommit=True) as conn, committer.reading():
                            selected = reads.target(conn, authz.Caller(self.ids["owner"]), self.tenant, revision)
                            document = reads._text(committer, self.mirror, selected, json.loads)
                        self.assertEqual(document["watermark_position"], position)
                        if intervening is not None:
                            self.assertGreater(position, intervening)
                    print(f"{kind}: {seconds}s sync, committed at attempt {attempt}", flush=True)
            self.assertEqual(self.inst.logged.log.unresolved_positions(), [])

    def test_hung_transaction_stages_do_not_occupy_the_commit_lock_again(self):
        self.enable()
        lane, lock = self.inst.replica._mirror_stage_io, self.inst.committer._commit_lock
        for kind in self.shapes:
            with self.subTest(write=kind):
                op, args = self.arguments(kind)
                # Simulate the allowance from an already measured healthy, slow stage.
                lane._stage_wait = self.mirror, 0.8
                entered, release, calls = Event(), Event(), []
                actual = os.fsync

                def sync(fd):
                    work = mount_io._working.get()
                    if work is not None and work.staging is self.mirror:
                        calls.append(fd)
                        entered.set()
                        release.wait(5)
                    actual(fd)

                with self.prepared(kind), patch.object(os, "fsync", sync), ThreadPoolExecutor(1) as pool:
                    first = pool.submit(self.reply, op, args)
                    try:
                        self.assertTrue(entered.wait(3), "the test must reach transaction staging")
                        self.assertTrue(lock.acquire(timeout=1.4), "the hung stage held the commit lock")
                        lock.release()
                        self.assertEqual(first.result(2)["error"]["error"], "replica_unavailable")
                        began = monotonic()
                        again = self.reply(op, args)
                        self.assertEqual(again["error"]["error"], "replica_unavailable")
                        self.assertLess(monotonic() - began, 1.25)
                        self.assertEqual(len(calls), 1)
                        self.assertIsNone(lane._stage_wait, "a hung step never renews its allowance")
                    finally:
                        release.set()
                    drain(self, lane)
                self.assertIsNone(self.reply(op, args)["error"], "the same request can finish after the stall")
                self.check_redaction_path(op, kind, args)
                print(f"{kind}: hang refused, repeated request completed", flush=True)

    def test_purge_requires_the_proved_binding_epoch_and_units(self):
        self.enable()
        ref = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(ref)
        self.purge_to(identity, "purging")
        committer = self.inst.committer
        with psycopg.connect(committer.conninfo, autocommit=True) as conn:
            row = deletion.work_row(conn, self.tenant, identity)
        proof = purge._prepare_mirror(committer, row, lambda _: None)
        self.assertIsNotNone(proof)
        binding, entry, verified, refs = proof
        self.assertFalse(verified)
        self.assertEqual(refs, {ref})
        for label, wrong in (("binding", (binding._replace(epoch=binding.epoch + 1), entry, verified, refs)),
                             ("epoch", (binding, entry._replace(epoch=entry.epoch + 1), verified, refs)),
                             ("units", (binding, entry, verified, {new_id()}))):
            with self.subTest(label=label):
                def step(txn):
                    live = deletion.work_row(txn.conn, self.tenant, identity)
                    return purge._step(txn, self.inst.index_jobs, self.inst.store, live, lambda _: None, wrong)

                self.assertIs(committer.internal(step), purge._DEFERRED)
                self.assertTrue(self.inst.store.exists(ref))
        self.purge_to(identity, "managed_complete")

    def test_catalogue_does_not_recreate_a_row_rotated_after_the_scan(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        name = "000000010000000000000001.age"
        (repo.root / name).write_bytes(b"fixture WAL")
        at, target = repo.clock(), repo.target_id
        self.inst.committer.internal(lambda txn: repo._inventory(
            txn, "wal_segment", name, Range(None, None), at, at, secondary_target=target))
        actual = repo.io.call

        def rotate_after_scan(operation, /, *args, **kwargs):
            observed = actual(operation, *args, **kwargs)
            if operation.__name__ == "scan":
                repo._rotate(self.inst, at)
            return observed

        with patch.object(repo.io, "call", rotate_after_scan):
            repo._catalog_secondary(self.inst.committer)
        self.assertFalse((repo.root / name).exists())
        self.assertEqual(self.sql("SELECT state, exit_basis FROM canonical.backup_inventory"
                                  " WHERE tenant_id=%s AND location=%s", (self.tenant, name)),
                         [("removed", "verified_removal")])

    def test_a_listing_that_stops_midway_withdraws_no_copy(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        (repo.root / "unknown copy").write_bytes(b"left by an earlier program")

        def stops(entries, observed):
            observed["000000010000000000000009.age"] = "wal_segment"
            raise OSError("listing failed")

        rows = lambda: self.sql("SELECT state, exit_basis FROM canonical.backup_inventory WHERE tenant_id = %s"
                                " AND target = 'secondary' AND kind = 'physical_residual'", (self.tenant,))
        repo._catalog_secondary(self.inst.committer)
        self.assertEqual(rows(), [("staged", None)])
        for scan in (Mock(side_effect=OSError("listing failed")), stops):       # before the first name, and after one
            with patch.object(replica_backup, "_secondary_artifacts", scan):
                repo._catalog_secondary(self.inst.committer)
            self.assertEqual(rows(), [("staged", None)], "names that were not read counted as absent")
        (repo.root / "unknown copy").unlink()
        repo._catalog_secondary(self.inst.committer)
        self.assertEqual(rows(), [("removed", "verified_removal")])
