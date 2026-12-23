"""Isolated recovery-copy producer and namespace tests."""

from contextlib import ExitStack
from dataclasses import replace
import errno
import os
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import psycopg

from tests import gateb_sparse, test_gateb_protocol as cases
from upms import gateb_lock as locks, gateb_protocol as p
from upms import gateb_recovery as r, gateb_scratch, instance_layout
from upms.gateb_adapter import HostObservation, SupervisorAdapter
from upms.gateb_owner_records import ScratchObservation


class SparseMoment(unittest.TestCase):
    """The conditions of layout rule SP-3 hold together, not one after another."""

    def setUp(self):
        self.live = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="upms-sparse-")))
        self.pg = self.live / "pg"
        for name in ("pg_subtrans", "pg_twophase"):
            (self.pg / name).mkdir(parents=True, mode=0o700)
        self.segment = self.live / gateb_sparse.SEGMENT
        self.prepared = self.pg / "pg_twophase/00000001"
        gateb_sparse.holed(self.segment, gateb_sparse.PAGE)

    def observe(self, change=lambda: None, *, before="check_descendants"):
        """Run the service's check. Make the change at its quota walk, or before its first reading."""
        with ExitStack() as held, patch.object(r, "ProjectQuota") as quota:
            live, pg = (os.open(path, os.O_RDONLY | os.O_DIRECTORY) for path in (self.live, self.pg))
            held.callback(os.close, live)
            held.callback(os.close, pg)
            getattr(quota.return_value, before).side_effect = lambda *_: change()
            r.check_live_project(live, pg)

    def test_sparse_segment_changed_during_the_check_holds(self):
        # These changes last, so the second reading refuses their state itself.
        def replaced():
            copy = self.live / "copy"
            gateb_sparse.holed(copy, gateb_sparse.PAGE)
            copy.replace(self.segment)

        def moved():
            directory = self.segment.parent
            aside = directory.rename(self.live / "aside")
            directory.symlink_to(aside)

        def turned_sparse():
            self.prepared.write_bytes(b"1")
            gateb_sparse.holed(self.segment, gateb_sparse.PAGE)

        for change in (lambda: self.prepared.write_bytes(b"1"),
                       lambda: os.link(self.segment, self.segment.with_name("0001")),
                       lambda: os.truncate(self.segment, 2 * gateb_sparse.PAGE),
                       lambda: gateb_sparse.holed(self.segment.with_name("0001"), gateb_sparse.PAGE),
                       self.segment.unlink, replaced, moved):
            with self.subTest(change=change):
                self.observe()
                with self.assertRaises((OSError, ValueError)):
                    self.observe(change)
                self.doCleanups()
                self.setUp()
        gateb_sparse.holed(self.segment, gateb_sparse.PAGE, ((0, gateb_sparse.PAGE),))
        self.observe()
        with self.assertRaises(ValueError):
            self.observe(turned_sparse)

    def test_sparse_segment_changed_and_restored_during_the_check_holds(self):
        def resized():
            os.truncate(self.segment, 33 * gateb_sparse.PAGE)
            os.truncate(self.segment, gateb_sparse.PAGE)

        def prepared():
            self.prepared.write_bytes(b"1")
            self.prepared.unlink()

        def swapped():
            aside = self.pg.rename(self.live / "aside")
            aside.rename(self.pg)

        def rehoused():
            directory = self.segment.parent
            aside = directory.rename(self.live / "aside")
            directory.mkdir(mode=0o700)
            (aside / self.segment.name).rename(self.segment)

        for change in (resized, prepared, swapped, rehoused):
            with self.subTest(change=change.__name__):
                # The file system's clock is coarse. Wait until it has moved on since the segment was made.
                clock = self.live / "clock"
                while not clock.exists() or clock.stat().st_ctime_ns == self.segment.stat().st_ctime_ns:
                    clock.write_bytes(b"")
                    clock.chmod(0o600)
                self.observe()
                with self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$"):
                    self.observe(change)
                self.doCleanups()
                self.setUp()

    def test_sparse_segment_changed_within_one_step_of_the_clock_holds(self):
        real = os.stat

        def still(*args, **kwargs):
            info = real(*args, **kwargs)
            return SimpleNamespace(**{name: getattr(info, name) for name in dir(info) if name.startswith("st_")}
                                   | {"st_ctime_ns": 0})

        def written():
            with self.segment.open("r+b") as file:
                file.write(b"1")
                os.fsync(file.fileno())

        os.truncate(self.segment, 2 * gateb_sparse.PAGE)
        for change in (lambda: self.segment.chmod(0o640), written,
                       lambda: os.truncate(self.segment, 3 * gateb_sparse.PAGE)):
            with self.subTest(change=change), patch.object(instance_layout.os, "stat", still):
                self.observe()
                with self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$"):
                    self.observe(change)

    def test_sparse_segment_needs_its_owner_and_no_prepared_transaction(self):
        with ExitStack() as held:
            pg = os.open(self.pg, os.O_RDONLY | os.O_DIRECTORY)
            held.callback(os.close, pg)
            self.assertTrue(instance_layout.sparse_segments(pg, os.geteuid()))
            with self.assertRaises(ValueError):
                instance_layout.sparse_segments(pg, os.geteuid() + 1)
            self.prepared.write_bytes(b"1")
            with self.assertRaises(ValueError):
                instance_layout.sparse_segments(pg, os.geteuid())

    def test_sparse_walk_visits_the_held_cluster(self):
        def swapped():
            self.pg.rename(self.live / "aside")
            for name in ("pg_subtrans", "pg_twophase"):
                (self.pg / name).mkdir(parents=True, mode=0o700)

        # A dense segment, because the state of the held directories covers a sparse one.
        gateb_sparse.holed(self.segment, gateb_sparse.PAGE, ((0, gateb_sparse.PAGE),))
        self.observe()
        with self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$"):
            self.observe(swapped, before="check_tag")

    def test_sparse_walk_refuses_a_directory_it_cannot_read(self):
        closed = self.live / "closed"
        closed.mkdir()
        self.observe()
        closed.chmod(0)
        self.addCleanup(closed.chmod, 0o700)
        with self.assertRaises(PermissionError):
            self.observe()


ENROLLMENT = "fixture-enrollment"
GENERATIONS = dict.fromkeys(p.PROFILE_SCRATCH, 1)


class RecoveryFixture(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.held = self.enterContext(ExitStack())
        self.root = Path(self.held.enter_context(tempfile.TemporaryDirectory(prefix="upms-b2-recovery-")))
        (self.root / "run").mkdir()
        with locks.acquire(self.root, actor="O", mode="exclusive", fixture=True):
            pass
        self.acquisition = self.held.enter_context(locks.acquire(self.root, actor="S", fixture=True))
        self.endpoint = self.root / "run" / "workspace" / "postgres"
        self.endpoints = self.held.enter_context(ExitStack())
        self.cutover, self.lease = (self.endpoints.enter_context(
            locks.acquire(self.endpoint.parent, self.endpoint, actor="S", mode="exclusive", scope=kind))
            for kind in (".cutover", ".lease"))
        self.pins = {}
        for role in p.ROLES:
            path = self.root / role
            path.mkdir()
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            self.held.callback(os.close, fd)
            self.pins[role] = (path, fd)
        self.session = self.session_for(self.pins)
        self.scratches = tuple(ScratchObservation(role, 1, replace(cases.directory(role, 1),
                                                                  inode=os.fstat(self.pins[role][1]).st_ino))
                               for role in p.PROFILE_SCRATCH)
        self.directories = tuple(replace(cases.directory(role), inode=os.fstat(self.pins[role][1]).st_ino)
                                 for role in p.PERSISTENT_ROLES)
        self.observed = HostObservation(self.session, self.directories, self.scratches, (), (), None, ())
        self.copies = r.prospective_copies(ENROLLMENT, 2, generations=GENERATIONS)
        self.final = self.copies[0]
        self.partial = self.copies[1]

    def session_for(self, pins):
        return self.held.enter_context(locks.descriptor_session(self.acquisition, pins, lambda *args: True))

    def path(self, copy):
        return self.pins[copy.role][0] / copy.name

    def inspect(self, obligations=None, **options):
        observed = self.observed
        if {"session", "directories", "scratches"} & options.keys():
            observed = replace(observed, descriptor_session=options.get("session", self.session),
                               scratches=options.get("scratches", self.scratches),
                               directories=options.get("directories", self.directories))
        return r.observe_inventory(self.acquisition, observed,
                                   options.get("endpoint", self.endpoint),
                                   options.get("cutover", self.cutover), options.get("lease", self.lease),
                                   options.get("enrollment", ENROLLMENT),
                                   self.copies if obligations is None else obligations,
                                   open_scopes=options.get("open_scopes"))

    def alias(self, final_fd, *, final_name=None, selected=False):
        return r.verify_partial_alias(self.acquisition, self.session, self.endpoint, self.cutover, self.lease,
                                      ENROLLMENT, final_name or self.final.name, final_fd,
                                      settled_selection=selected)

    def open_final(self):
        fd = os.open(self.path(self.final), os.O_RDONLY)
        self.held.callback(os.close, fd)
        return fd

    def test_W44a_proves_absence_on_all_exact_held_allocations(self):
        inspected = self.inspect()
        self.assertEqual(inspected.present, ())
        self.assertEqual(inspected.custody_view().obligations, self.copies)
        self.assertFalse(inspected.custody_view().unknown)
        with self.assertRaisesRegex(p.Refused, "allocation_unavailable"):
            self.inspect(session=self.session_for({key: value for key, value in self.pins.items()
                                                  if key != "scratch:verify"}))
        with self.assertRaisesRegex(p.Refused, "namespace_exclusion"):
            self.inspect(cutover=self.lease)
        with self.assertRaisesRegex(p.Refused, "namespace_exclusion"):
            self.inspect(endpoint=self.endpoint.with_name("elsewhere"))
        with self.assertRaisesRegex(p.Refused, "allocation_unavailable"):
            self.inspect(scratches=(replace(self.scratches[0], mapping=2), *self.scratches[1:]))

    def test_scope_inventory_holds_unplaced_copies_and_checks_option_a_entries(self):
        role = "scratch:verify"
        root = self.pins[role][0]
        scopes = gateb_scratch.SCOPES["verify"]
        levels = []
        for allocation, rows in gateb_scratch.SCOPES.items():
            mount = self.pins["scratch:" + allocation][0]
            levels.append(mount)
            for scope in rows:
                directory = mount / scope.name
                directory.mkdir(mode=0o700)
                levels.append(directory)

        def open_scopes(allocation, fd, held):
            pins = {}
            for scope in gateb_scratch.SCOPES.get(allocation.removeprefix("scratch:"), ()):
                pin = os.open(scope.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
                held.callback(os.close, pin)
                pins[scope] = pin
            return pins

        def inspect(obligations=()):
            return self.inspect(obligations, open_scopes=open_scopes)

        self.assertEqual(inspect().present, ())
        copy = next(copy for copy in self.copies if copy.role == role)
        for destination in (item for item in self.copies if item.scope is not None):
            with self.subTest(scope=destination.scope):
                allocation_root = self.pins[destination.role][0]
                correctly_placed = allocation_root / destination.path
                self.assertEqual(inspect((destination,)).obligations, (destination,))
                if destination.directory:
                    correctly_placed.mkdir(mode=0o700)
                else:
                    correctly_placed.touch(mode=0o600)
                try:
                    for directory in levels:
                        if directory == correctly_placed.parent:
                            continue
                        with self.subTest(copy=destination.name, level=directory):
                            self.assertEqual(inspect((destination,)).present, (destination,))
                            wrong = directory / destination.name
                            correctly_placed.rename(wrong)
                            try:
                                with self.assertRaisesRegex(p.Refused, "^recovery_copy_at_wrong_root$"):
                                    inspect((destination,))
                                self.assertTrue(wrong.exists())
                            finally:
                                wrong.rename(correctly_placed)
                    if destination.directory:
                        middle = correctly_placed / "nested"
                        middle.mkdir(mode=0o700)
                        try:
                            for folder in (correctly_placed, middle):
                                for name in (destination.name, ".s.PGSQL.5432.lock"):
                                    self.assertEqual(inspect((destination,)).present, (destination,))
                                    deeper = folder / name
                                    deeper.touch(mode=0o600)
                                    try:
                                        with self.assertRaisesRegex(p.Refused, "^recovery_copy_at_wrong_root$"):
                                            inspect((destination,))
                                        self.assertTrue(deeper.is_file())
                                    finally:
                                        deeper.unlink()
                            ordinary = middle / "ordinary"
                            ordinary.touch(mode=0o600)
                            self.assertEqual(inspect((destination,)).present, (destination,))
                            listing = os.listdir

                            def disappear(fd):
                                names = listing(fd)
                                if isinstance(fd, int) and os.path.samestat(os.fstat(fd), middle.stat()):
                                    ordinary.unlink(missing_ok=True)
                                return names

                            with (patch.object(r.os, "listdir", disappear),
                                  self.assertRaisesRegex(p.Refused, "^recovery_copy_inventory_unproved$")):
                                inspect((destination,))
                            self.assertFalse(ordinary.exists())
                            self.acquisition.check()
                        finally:
                            middle.rmdir()
                finally:
                    (correctly_placed.rmdir if destination.directory else correctly_placed.unlink)()
        wrong_scope = root / "scope-tmp"
        for directory, name, reason in (
            (root, copy.name, "recovery_copy_at_wrong_root"),
            (wrong_scope, copy.name, "recovery_copy_at_wrong_root"),
            (wrong_scope, "anchor-data", "recovery_copy_at_wrong_root"),
            (wrong_scope, "anchor-socket", "recovery_copy_at_wrong_root"),
            (wrong_scope, "source-socket", "recovery_copy_at_wrong_root"),
        ):
            with self.subTest(directory=directory, name=name):
                entry = directory / name
                entry.mkdir(mode=0o700)
                with self.assertRaisesRegex(p.Refused, "^" + reason + "$"):
                    inspect()
                entry.rmdir()
        for scope in scopes:
            for name in scope.option_a_directories:
                with self.subTest(name=name):
                    entry = root / scope.name / name
                    entry.mkdir(mode=0o700)
                    self.assertEqual(inspect().present, ())
                    if name == "anchor-socket":
                        leaf = entry / "unexpected"
                        leaf.touch()
                        with self.assertRaisesRegex(p.Refused, "^recovery_copy_name_unclassifiable$"):
                            inspect()
                        leaf.unlink()
                    else:
                        entry.chmod(0o755)
                        with self.assertRaisesRegex(p.Refused, "^recovery_copy_unreadable$"):
                            inspect()
                    entry.rmdir()

        final = self.path(self.final)
        final.write_bytes(b"sealed fixture")

        def refuse_and_keep(reason, obligations=(self.final,)):
            with self.assertRaisesRegex(p.Refused, "^" + reason + "$"):
                inspect(obligations)
            self.assertEqual(final.read_bytes(), b"sealed fixture")
            for lock in (self.acquisition, self.cutover, self.lease):
                lock.check()

        for allocation, rows in gateb_scratch.SCOPES.items():
            mount = self.pins["scratch:" + allocation][0]
            for directory in (mount, *(mount / scope.name for scope in rows)):
                for name in ("pg_hba.conf", ".s.PGSQL.5432.lock"):
                    with self.subTest(directory=directory, sidecar=name):
                        self.assertEqual(inspect((self.final,)).present, (self.final,))
                        sidecar = directory / name
                        sidecar.touch(mode=0o600)
                        try:
                            refuse_and_keep("recovery_copy_at_wrong_root")
                            self.assertTrue(sidecar.exists())
                        finally:
                            sidecar.unlink()
            for scope in rows:
                with self.subTest(allocation=allocation, missing=scope.name):
                    self.assertEqual(inspect((self.final,)).present, (self.final,))
                    path = mount / scope.name
                    path.rmdir()
                    try:
                        refuse_and_keep("recovery_copy_inventory_unproved")
                        self.assertFalse(path.exists())
                    finally:
                        path.mkdir(mode=0o700)

        for directory in (root, wrong_scope):
            with self.subTest(directory=directory, name="unassigned"):
                self.assertEqual(inspect((self.final,)).present, (self.final,))
                extra = directory / "unassigned"
                extra.touch(mode=0o600)
                try:
                    refuse_and_keep("recovery_copy_name_unclassifiable")
                    self.assertTrue(extra.exists())
                finally:
                    extra.unlink()

    def test_T14_deep_inventory_retries_only_within_mutable_trees(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tree = root / "tree"
            tree.mkdir()
            leaf = tree / "leaf"
            leaf.mkdir()
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            self.addCleanup(os.close, fd)
            expected = tree.stat()
            real_open = os.open

            def observe(changing):
                r._check_nested_names("scratch:verify", fd, "tree", expected, changing=changing)

            for changing in (False, True):
                observe(changing)
                for fault in ("replaced", "now-file"):
                    with self.subTest(changing=changing, fault=fault):
                        opens = 0
                        replacement = tree / "replacement"

                        def open_leaf(name, *args, **kwargs):
                            nonlocal opens
                            if name == "leaf":
                                opens += 1
                                if opens == 1:
                                    if fault == "replaced":
                                        return real_open(replacement, *args)
                                    raise NotADirectoryError(errno.ENOTDIR, os.strerror(errno.ENOTDIR))
                            return real_open(name, *args, **kwargs)

                        replacement.mkdir()
                        try:
                            with patch.object(os, "open", side_effect=open_leaf):
                                if changing:
                                    observe(True)
                                    self.assertEqual(opens, 2)
                                elif fault == "replaced":
                                    with self.assertRaisesRegex(p.Refused, "^recovery_copy_inventory_changed$"):
                                        observe(False)
                                    self.assertEqual(opens, 1)
                                else:
                                    with self.assertRaises(NotADirectoryError):
                                        observe(False)
                                    self.assertEqual(opens, 1)
                        finally:
                            replacement.rmdir()
                observe(changing)

    def test_live_postgres_inventory_tolerates_ddl_and_still_sees_deep_copy_names(self):
        from .pgcluster import Cluster

        for allocation, scopes in gateb_scratch.SCOPES.items():
            for scope in scopes:
                (self.pins["scratch:" + allocation][0] / scope.name).mkdir(mode=0o700)

        def open_scopes(role, fd, held):
            pins = {}
            for scope in gateb_scratch.SCOPES.get(role.removeprefix("scratch:"), ()):
                pin = os.open(scope.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
                held.callback(os.close, pin)
                pins[scope] = pin
            return pins

        cluster = Cluster()
        self.addCleanup(cluster.stop)
        anchor = self.pins["scratch:verify"][0] / "scope-anchor" / "anchor-data"
        cluster.data = str(anchor)
        cluster.start()
        inspect = lambda: self.inspect((), open_scopes=open_scopes)
        self.assertEqual(inspect().present, ())

        with psycopg.connect(cluster.conninfo(), autocommit=True) as conn:
            conn.execute("CREATE TABLE inventory_departing (x integer)")
            path, = conn.execute("SELECT pg_relation_filepath('inventory_departing')").fetchone()
            relation = anchor / path
            real_list = os.listdir
            drops = []

            def list_then_drop(fd):
                names = real_list(fd)
                if (isinstance(fd, int) and relation.name in names and not drops
                        and os.path.samestat(os.fstat(fd), relation.parent.stat())):
                    conn.execute("DROP TABLE inventory_departing")
                    conn.execute("CHECKPOINT")
                    drops.append(relation.name)
                return names

            with patch.object(r.os, "listdir", side_effect=list_then_drop):
                self.assertEqual(inspect().present, ())
            self.assertEqual(drops, [relation.name])
            self.assertFalse(relation.exists())

        created = threading.Event()
        stop = threading.Event()
        cycles, failures = [], []

        def churn():
            try:
                with psycopg.connect(cluster.conninfo(), autocommit=True) as conn:
                    while not stop.is_set():
                        conn.execute("CREATE TABLE inventory_churn (x integer)")
                        created.set()
                        conn.execute("INSERT INTO inventory_churn VALUES (1)")
                        conn.execute("DROP TABLE inventory_churn")
                        cycles.append(1)
            except Exception as error:
                failures.append(error)
                created.set()

        worker = threading.Thread(target=churn)
        worker.start()
        try:
            self.assertTrue(created.wait(10))
            for _ in range(50):
                self.assertEqual(inspect().present, ())
        finally:
            stop.set()
            worker.join()
        self.assertEqual(failures, [])
        self.assertGreater(len(cycles), 0)

        nested = relation.parent / "inner"
        nested.mkdir(mode=0o700)
        for place in (nested, anchor.parent.parent / "scope-selection" / "archive-selection"):
            place.mkdir(mode=0o700, exist_ok=True)
            self.assertEqual(inspect().present, ())
            wrong = place / next(item.name for item in self.copies if item.role == "scratch:verify")
            wrong.touch(mode=0o600)
            try:
                with self.assertRaisesRegex(p.Refused, "^recovery_copy_at_wrong_root$"):
                    inspect()
                self.assertTrue(wrong.exists())
                for lock in (self.acquisition, self.cutover, self.lease):
                    lock.check()
            finally:
                wrong.unlink()

    def test_scoped_inventory_requires_the_exact_table_for_every_role(self):
        for allocation, scopes in gateb_scratch.SCOPES.items():
            root = self.pins["scratch:" + allocation][0]
            for scope in scopes:
                (root / scope.name).mkdir(mode=0o700)

        for replaced_role, scopes in gateb_scratch.SCOPES.items():
            def open_scopes(role, fd, held, *, changed=False):
                allocation = role.removeprefix("scratch:")
                rows = gateb_scratch.SCOPES.get(allocation, ())
                result = {}
                for scope in rows:
                    pin = os.open(scope.name, os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)
                    held.callback(os.close, pin)
                    if changed and allocation == replaced_role and scope is scopes[0]:
                        scope = scope._replace(hard_inodes=scope.hard_inodes + 1)
                    result[scope] = pin
                return result

            with self.subTest(role=replaced_role):
                self.assertEqual(self.inspect((), open_scopes=open_scopes).present, ())
                with self.assertRaisesRegex(p.Refused, "^recovery_copy_scope_unbound$"):
                    self.inspect((), open_scopes=lambda *args: open_scopes(*args, changed=True))
                for lock in (self.acquisition, self.cutover, self.lease):
                    lock.check()
                self.assertEqual(set(os.listdir(self.pins["scratch:" + replaced_role][1])),
                                 {scope.name for scope in scopes})

    def test_W44a_unreadable_scan_and_recreated_root_are_unknown(self):
        real_list = os.listdir

        def unreadable(fd):
            if os.path.samestat(os.fstat(fd), os.fstat(self.pins["scratch:diag"][1])):
                raise PermissionError("fixture source unavailable")
            return real_list(fd)

        with patch.object(r.os, "listdir", side_effect=unreadable):
            with self.assertRaisesRegex(p.Refused, "inventory_unproved"):
                self.inspect()
        stage = self.pins["stage"][0]
        stage.rename(stage.with_suffix(".lost"))
        stage.mkdir()
        with self.assertRaisesRegex(p.Refused, "inventory_unproved"):
            self.inspect()

    def test_W44a_checks_expected_names_independent_of_enumeration(self):
        file = self.path(self.final)
        file.write_bytes(b"sealed fixture")
        real_list = os.listdir

        def omit(fd):
            return [name for name in real_list(fd) if name != self.final.name]

        with patch.object(r.os, "listdir", side_effect=omit):
            with self.assertRaisesRegex(p.Refused, "inventory_changed"):
                self.inspect()
        self.assertEqual(file.read_bytes(), b"sealed fixture")

    def test_W44a_found_attempt_and_legacy_names_project_only_actual_residue(self):
        for copy in self.copies:
            if copy.directory:
                self.path(copy).mkdir()
            else:
                self.path(copy).write_bytes(b"copy")
        legacy = self.pins["custody"][0] / ("upgrade-" + "a" * 26 + ".upmsimg.partial")
        legacy.write_bytes(b"legacy")
        unknown = r.prospective_copies(ENROLLMENT, 99, generations=GENERATIONS)[0]
        self.path(unknown).write_bytes(b"unlisted attempt")
        foreign = r.prospective_copies("foreign", 2, generations=GENERATIONS)[0]
        self.path(foreign).write_bytes(b"foreign attempt")
        inventory = self.inspect()
        by_name = {copy.name: copy for copy in inventory.present}
        self.assertEqual(by_name[legacy.name].attempt, 0)
        self.assertEqual(by_name[foreign.name].attempt, 0)
        self.assertEqual(by_name[unknown.name].attempt, 99)
        self.assertEqual(by_name[self.final.name].attempt, 2)
        self.assertEqual({copy.role for copy in inventory.present if copy.kind == "destination"},
                         {"stage", "scratch:verify", "scratch:diag"})
        projected = inventory.project(self.observed)
        with self.assertRaisesRegex(p.Refused, "observation_changed"):
            inventory.project(replace(self.observed, scratches=()))
        self.assertEqual(set(projected.capture_residue),
                         {(2, copy.name) for copy in self.copies if copy.role == "custody"} |
                         {(0, legacy.name), (0, foreign.name), (99, unknown.name)})
        self.assertEqual([slot.capture_staging for slot in projected.scratches], [(), (2,), ()])
        state = cases.initial()
        state = replace(state, container=replace(state.container, capture_residue=projected.capture_residue))
        self.assertEqual(cases.classify(state).reason, "capture_residue_without_authorization")
        self.assertEqual(self.inspect((), enrollment=None).present[0].attempt, 0)

    def test_W44a_r13_exclusion_is_exact_and_role_scoped(self):
        hidden = ".upms-b1-authority-" + "e" * 24 + ".tmp"
        marker = ".upms-b1-marker-" + "e" * 24 + ".tmp"
        (self.pins["custody"][0] / hidden).touch()
        (self.pins["stage"][0] / marker).touch()
        self.assertEqual(self.inspect().present, ())
        for role, name in (("stage", hidden), ("custody", hidden + ".extra"), ("custody", marker)):
            with self.subTest(role=role, name=name):
                path = self.pins[role][0] / name
                path.touch()
                with self.assertRaisesRegex(p.Refused, "name_unclassifiable"):
                    self.inspect()
                path.unlink()

    def test_W44a_wrong_namespace_and_unsafe_or_unreadable_candidate_hold(self):
        wrong = self.pins["stage"][0] / self.final.name
        wrong.write_bytes(b"wrong root")
        with self.assertRaisesRegex(p.Refused, "at_wrong_root"):
            self.inspect()
        wrong.unlink()
        candidate = self.path(self.final)
        candidate.symlink_to(self.path(self.partial))
        with self.assertRaisesRegex(p.Refused, "inventory_unproved"):
            self.inspect()
        self.assertTrue(candidate.is_symlink())
        candidate.unlink()
        candidate.mkdir()
        with self.assertRaisesRegex(p.Refused, "copy_unreadable"):
            self.inspect()
        candidate.rmdir()
        candidate.write_bytes(b"unreadable")
        candidate.chmod(0)
        with self.assertRaisesRegex(p.Refused, "copy_unreadable"):
            self.inspect()

    def test_W44b_owner_obligations_exist_before_bytes_and_survive_interruption(self):
        prepared = cases.prepare(cases.enroll(cases.owner_selected()))
        step = cases.plan(prepared, p.Action.INVENTORY)
        self.assertEqual(step.after.ledger.records[-1].data, (cases.phase(prepared).digest,
                         tuple((slot.role, slot.current) for slot in prepared.scratches)))
        with self.assertRaisesRegex(p.Refused, "prepared_inventory_required"):
            cases.plan(prepared, p.Action.READER)
        self.assertEqual(self.inspect().obligations, self.copies)
        self.path(self.partial).write_bytes(b"interrupted")
        after = self.inspect()
        self.assertEqual(after.present, (self.partial,))
        self.assertEqual(after.obligations, self.copies)

    def test_W44b_destinations_are_deterministic_and_reject_other_paths(self):
        stem = self.final.name.removesuffix(".upmsimg")
        destinations = [copy for copy in self.copies if copy.kind == "destination"]
        self.assertEqual([(copy.role, copy.name) for copy in destinations],
                         [("scratch:verify", stem + ".verify"), ("stage", stem + ".stage"),
                          ("scratch:diag", stem + ".diag")])
        diag = destinations[-1]
        self.assertEqual(self.inspect().obligations, r.prospective_copies(ENROLLMENT, 2, generations=GENERATIONS))
        for name in ("../elsewhere", "private-copy", self.final.name,
                     ".upms-b1-journal-" + "0" * 24 + ".tmp", ".upms-nonce"):
            with self.subTest(name=name), self.assertRaisesRegex(p.Refused, "destination_unproved|at_wrong_root"):
                self.inspect((replace(diag, name=name),))
        with self.assertRaisesRegex(p.Refused, "attempt_unproved"):
            r.prospective_copies(ENROLLMENT, True, generations=GENERATIONS)
        with self.assertRaisesRegex(p.Refused, "generation_unproved"):
            r.prospective_copies(ENROLLMENT, 2, generations={})

    def test_W44a_requires_exclusive_live_endpoint_locks(self):
        self.cutover.mode = "shared"
        try:
            with self.assertRaisesRegex(p.Refused, "namespace_exclusion"):
                self.inspect()
        finally:
            self.cutover.mode = "exclusive"
        self.assertEqual(self.inspect().present, ())
    def test_W44a_released_endpoint_lock_holds_under_live_lifecycle(self):
        cutover, lease = self.cutover, self.lease
        self.endpoints.close()
        self.acquisition.check()
        with self.assertRaisesRegex(p.Refused, "inventory_unproved"):
            self.inspect(cutover=cutover, lease=lease)
        self.cutover, self.lease = (self.endpoints.enter_context(
            locks.acquire(self.endpoint.parent, self.endpoint, actor="S", mode="exclusive", scope=kind))
            for kind in (".cutover", ".lease"))
        self.assertEqual(self.inspect().present, ())

    def test_W44a_checks_persistent_and_scratch_observation_inodes(self):
        for index in (1, 2):
            dirs = list(self.directories)
            dirs[index] = replace(dirs[index], inode=dirs[index].inode + 1)
            with self.subTest(role=dirs[index].role), self.assertRaisesRegex(p.Refused, "allocation_unavailable"):
                self.inspect(directories=tuple(dirs))
        with self.assertRaisesRegex(p.Refused, "allocation_unavailable"):
            self.inspect(directories=())
        scratch = self.scratches[0]
        with self.assertRaisesRegex(p.Refused, "allocation_unavailable"):
            self.inspect(scratches=(replace(scratch, directory=replace(scratch.directory,
                         inode=scratch.directory.inode + 1)), *self.scratches[1:]))

    def test_W44a_leading_zero_ordinal_holds(self):
        path = self.path(self.final)
        wrong = path.with_name(path.name.replace("-2.", "-02."))
        wrong.touch()
        with self.assertRaisesRegex(p.Refused, "name_unclassifiable"):
            self.inspect()
        wrong.rename(path)
        self.assertEqual(self.inspect().present, (self.final,))

    def test_W44a_populated_root_exact_non_copy_entries_and_unknown_hold(self):
        stage_dirs = ("base", "global", "pg_commit_ts", "pg_dynshmem", "pg_logical", "pg_multixact",
                      "pg_notify", "pg_replslot", "pg_serial", "pg_snapshots", "pg_stat", "pg_stat_tmp",
                      "pg_subtrans", "pg_tblspc", "pg_twophase", "pg_wal", "pg_xact")
        pg_files = ("PG_VERSION", "pg_hba.conf", "pg_ident.conf", "postgresql.auto.conf",
                    "postgresql.conf", "postmaster.opts")
        self.assertEqual(r.NONCE_NAMES, (".upms-nonce", ".upms-nonce.tmp"))
        self.assertEqual(r._NON_COPY, {
            "custody": {"authority": False, "journal": False},
            "stage": {"marker": False},
            "scratch:verify": {"lost+found": True},
            "scratch:decompress": {"lost+found": True},
            "scratch:diag": {"lost+found": True},
        })
        for role, (directory, _) in self.pins.items():
            if role != "live":
                (directory / ".upms-nonce").write_bytes(b"x" * 32)
                (directory / ".upms-nonce.tmp").touch()
            if role in p.PROFILE_SCRATCH:
                (directory / "lost+found").mkdir()
        stage = self.pins["stage"][0]
        (stage / "marker").touch()
        for name in ("authority", "journal"):
            (self.pins["custody"][0] / name).touch()
        self.assertEqual(self.inspect().present, ())
        for name in (*stage_dirs, *pg_files, "pg", "keys"):
            with self.subTest(stage_name=name):
                path = stage / name
                if name in (*stage_dirs, "pg", "keys"):
                    path.mkdir()
                else:
                    path.touch()
                with self.assertRaisesRegex(p.Refused, "^recovery_copy_name_unclassifiable$"):
                    self.inspect()
                self.assertTrue(path.exists())
                if path.is_dir():
                    path.rmdir()
                else:
                    path.unlink()
        for role, name in (("custody", "unknown"), ("custody", "base"), ("stage", "authority"),
                           ("scratch:diag", "marker"), ("scratch:verify", ".upms-nonce.tmp.extra")):
            wrong = self.pins[role][0] / name
            wrong.touch()
            with self.subTest(role=role, name=name), self.assertRaisesRegex(p.Refused, "name_unclassifiable"):
                self.inspect()
            wrong.unlink()

    def test_W44a_excluded_directories_really_are_empty(self):
        for role, name in (("scratch:verify", "lost+found"),
                           ("scratch:decompress", "lost+found"), ("scratch:diag", "lost+found")):
            with self.subTest(role=role, name=name):
                directory = self.pins[role][0] / name
                directory.mkdir()
                self.assertEqual(self.inspect().present, ())
                payload = directory / "fixture-entry"
                payload.touch()
                with self.assertRaisesRegex(p.Refused, "name_unclassifiable"):
                    self.inspect()
                payload.unlink()
                directory.rmdir()

    def test_W44a_wrong_type_and_near_miss_non_copy_names_hold(self):
        stage = self.pins["stage"][0]
        wrong_type = stage / "marker"
        wrong_type.mkdir()
        with self.assertRaisesRegex(p.Refused, "recovery_copy_unreadable"):
            self.inspect()
        wrong_type.rmdir()
        for role, name, directory in (
                ("stage", "postmaster.pid", False), ("stage", "lost+found", True),
                ("custody", "lost+found", True), ("scratch:diag", "lost+found2", True),
                ("custody", "Authority", False)):
            with self.subTest(role=role, name=name):
                wrong = self.pins[role][0] / name
                if directory:
                    wrong.mkdir()
                else:
                    wrong.touch()
                with self.assertRaisesRegex(p.Refused, "name_unclassifiable"):
                    self.inspect()
                if directory:
                    wrong.rmdir()
                else:
                    wrong.unlink()
        self.assertEqual(self.inspect().present, ())

    def test_W46a_W46b_sole_uncertain_and_different_links_keep_both_names(self):
        foreign = r.prospective_copies("foreign", 2, generations=GENERATIONS)[0]
        self.path(foreign).write_bytes(b"foreign")
        os.link(self.path(foreign), self.path(foreign).with_name(foreign.name + ".partial"))
        with self.path(foreign).open("rb") as held:
            with self.assertRaisesRegex(p.Refused, "final_scope_unproved"):
                self.alias(held.fileno(), final_name=foreign.name)
        original_final = self.path(self.final)
        original_partial = self.path(self.partial)
        original_final.write_bytes(b"existing final")
        held = self.open_final()
        original_final.rename(original_final.with_suffix(".removed"))
        original_partial.write_bytes(b"possibly sole copy")
        with self.assertRaisesRegex(p.Refused, "final_missing"):
            self.alias(held)
        self.assertEqual(original_partial.read_bytes(), b"possibly sole copy")
        with self.assertRaisesRegex(p.Refused, "durability_unproved"):
            self.alias(None)
        original_final.write_bytes(b"new final")
        with self.assertRaisesRegex(p.Refused, "final_identity_changed"):
            self.alias(held)
        with self.assertRaisesRegex(p.Refused, "not_redundant"):
            self.alias(self.open_final())
        self.assertEqual(original_partial.read_bytes(), b"possibly sole copy")

    def test_W46c_W47a_exact_held_alias_then_selected_hold(self):
        final = self.path(self.final)
        partial = self.path(self.partial)
        final.write_bytes(b"same bytes")
        with final.open("rb") as content:
            os.fsync(content.fileno())
        os.link(final, partial)
        os.fsync(self.pins["custody"][1])
        held = self.open_final()
        self.alias(held)
        self.assertEqual(set(self.inspect().present), {self.final, self.partial})
        with self.assertRaisesRegex(p.Refused, "durability_unproved"):
            self.alias(None)
        for selected in (True, None):
            with self.assertRaisesRegex(p.Refused, "held_by_od5"):
                self.alias(held, selected=selected)
        self.assertTrue(os.path.samefile(final, partial))
        self.assertEqual(partial.read_bytes(), b"same bytes")
        with self.assertRaisesRegex(p.Refused, "final_scope_unproved"):
            self.alias(held, final_name=self.partial.name)

    def test_W44a_unknown_hardlink_is_not_complete_inventory(self):
        final = self.path(self.final)
        final.write_bytes(b"copy")
        os.link(final, self.root / "undeclared-alias")
        with self.assertRaisesRegex(p.Refused, "alias_ambiguous"):
            self.inspect()

    def test_W44c_custody_view_preserves_inventory_and_unknown(self):
        adapter = SupervisorAdapter(None, lambda target, lock: self.inspect().custody_view())
        self.path(self.final).write_bytes(b"recovery copy")
        known = adapter.custody_view(None, self.acquisition)
        self.assertEqual(known.present, (self.final,))
        self.assertEqual(known.obligations, self.copies)
        self.assertFalse(known.unknown)
        with patch.object(r.os, "listdir", side_effect=PermissionError("unavailable")):
            unknown = adapter.custody_view(None, self.acquisition)
        self.assertEqual((unknown.present, unknown.obligations, unknown.unknown), (None, None, True))

    def test_W47d_present_and_prospective_copy_overlap(self):
        self.path(self.final).write_bytes(b"fixture recovery bytes")
        inventory = self.inspect(())
        self.assertEqual(inventory.conflicts("custody", "."), (self.final,))
        self.assertEqual(inventory.conflicts("custody", "elsewhere"), ())
        before_bytes = self.inspect()
        verify = next(item for item in self.copies if item.role == "scratch:verify")
        for copy in (item for item in self.copies if item.scope is not None):
            with self.subTest(scope=copy.scope):
                for path in (".", copy.scope, copy.path, copy.path / "payload", copy.path / "."):
                    self.assertEqual(before_bytes.conflicts(copy.role, path, generation=copy.generation), (copy,))
                self.assertEqual(before_bytes.conflicts(copy.role, copy.name, generation=copy.generation), ())
                with self.assertRaisesRegex(p.Refused, "^recovery_copy_destination_unproved$"):
                    self.inspect((replace(copy, scope="wrong-scope"),))
                with self.assertRaisesRegex(p.Refused, "^recovery_copy_destination_unproved$"):
                    self.inspect((replace(copy, attempt=copy.attempt + 1),))
        self.assertEqual(before_bytes.conflicts("scratch:diag", verify.path, generation=1), ())
        with self.assertRaisesRegex(p.Refused, "removal_generation_unproved"):
            before_bytes.conflicts(verify.role, verify.name, generation=2)
        with self.assertRaisesRegex(p.Refused, "removal_scope_unproved"):
            inventory.conflicts("custody", "../away")
        self.assertEqual(self.path(self.final).read_bytes(), b"fixture recovery bytes")
