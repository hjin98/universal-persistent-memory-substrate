"""``upms upgrade`` in one transaction (D4 0.86 §5.4): T16(a) parts U1, U1a, U2, U3, U5.

One instance is made by this code while it knows only the steps up to 40: history, a restriction, a deleted
record whose purge waits, a changed permission, three archives (the two newest with one cut) and work after
the cut, with one log entry undecided. Every branch gets its own copy of the stopped instance and drives
the command itself as a child process (``tests/upgrade_child.py``). Stores are compared by this file's own
reading, ``pg_dump`` and ``pg_sequences``.

Without Unix sockets (``UPMS_PG_TCP=1``) the private server listens on 127.0.0.1; everything else is the
command. ``upmsd`` and the worker are started for real where they must refuse; where one must serve, the
instance is started in this process, since ``upmsd`` serves a Unix socket only.
"""
import contextlib
import dataclasses
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import timezone
from pathlib import Path
from unittest import mock

import psycopg

from upms import archive, backup, capture, config, credentials, daemon, upgrade_fallback, upgrade_in_place, upgrade_mark
from upms.committer import Txn
from upms.db import migrate, schema_record
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, test_deletion, test_p103, upgrade_child
from .pgcluster import Cluster, _free_port

PG_BIN = os.environ.get("UPMS_PG_BIN")
FORTY = tuple(m for m in migrate.MIGRATIONS if m.version <= 40)
PENDING = [m.version for m in migrate.MIGRATIONS if m.version > 40]



@contextlib.contextmanager
def fixture_registry(migrations):
    """Use the predecessor's publication semantics when impersonating that binary."""
    with contextlib.ExitStack() as stack:
        stack.enter_context(mock.patch.object(migrate, "MIGRATIONS", migrations))
        stack.enter_context(mock.patch.object(migrate, "CODE_VERSION", migrations[-1].version))
        if all(m.name != "archive_looks" for m in migrations):
            stack.enter_context(upgrade_child.predecessor_looks())
        yield


@contextlib.contextmanager
def predecessor_span_reads(dsn, migrations):
    """Run today's readers with schema-40 span semantics and no waiting replacements.

    Amendment 8, T16(a), requires schema 40 at the cut. Drop both adapters
    before taking or migrating an archive of that schema.
    """
    if migrations is None or any(m.name == "opening" for m in migrations):
        yield
        return
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute(
            "CREATE VIEW canonical.opening AS SELECT revision_id, tenant_id,"
            " NULL::bigint AS commit_position, NULL::timestamptz AS committed_at,"
            " NULL::bytea AS span_plan, NULL::bigint AS opened_position, NULL::text AS reason"
            " FROM canonical.record WHERE false;"
            " CREATE VIEW canonical.open_span AS SELECT *, NULL::text AS checkpoint_part,"
            " true AS retrieval_eligible FROM canonical.span;"
            " GRANT SELECT ON canonical.opening, canonical.open_span TO upms_core, upms_worker;"
            " GRANT DELETE ON canonical.opening TO upms_core")
        try:
            yield
        finally:
            conn.execute("DROP VIEW canonical.open_span, canonical.opening")


class _Stop(Exception):
    pass


class _Writer(test_deletion.DeletionFixture):
    """Makes the instance; ``box`` receives what the branches need."""
    box = None

    def make(self):
        box, inst, owner = self.box, self.inst, self.ids["owner"]
        stays, kept, tagged, dropped = (self.put(f"A {name} record.") for name in ("plain", "kept", "restricted", "dropped"))
        self.assertEqual(inst.logged.run(principal=owner, request_id=new_id(), operation="restriction_tag",
                                         args={"target": tagged, "tag": "embargo"}).outcome, "committed")
        targets = []
        for name in ("first", "second"):
            os.mkdir(os.path.join(self.root, name), 0o700)
            targets.append({"target_id": new_id(), "class": "local", "policy": "dated",
                            "locator": {"path": os.path.join(self.root, name)}})
        offered = backup.offer_kit(self.kms, self.tenant)
        offered.activate(inst.logged, owner=owner, typed_code=offered.code, targets=targets)
        box.kit = offered.kit
        self.assertEqual([o.state for o in inst.archives.writer().run()], ["current", "current"])
        self.drop([dropped])
        self.newest_archives(targets[0])
        self.put("Work after the cut.")
        box.tenant, box.ids, box.rows = self.tenant, self.ids, {
            "stays": stays, "kept": kept, "tagged": tagged, "dropped": dropped}
        self.last_operation()
        box.undecided, = inst.logged.log.unresolved_positions()

    def last_operation(self):
        """Its log entry stays undecided."""
        with mock.patch.object(self.inst.logged, "_resolve", side_effect=_Stop), contextlib.suppress(_Stop):
            self.drop([self.box.rows["kept"]])

    def newest_archives(self, target):
        """Two archives of one cut; the lesser identity is recorded first."""
        writer, inst = self.inst.archives.writer(), self.inst
        current = backup.current_config(inst.committer._connection(), self.tenant)
        target = next(t for t in current["targets"] if t["target_id"] == target["target_id"])
        local = backup.open_target(target)
        with writer.locked(), tempfile.TemporaryDirectory(dir=os.path.realpath(self.root)) as staging:
            made = [archive.build(
                conninfo=self.core_dsn, tenant_id=self.tenant, instance=self.tenant, store=inst.store, kms=self.kms,
                log=inst.logged.log, log_key=inst._log_key, recovery_public_key=current["recovery_public_key"],
                staging_root=staging, pg_bin=PG_BIN, admission=writer.admission, archive_id=identity)
                for identity in ("0a" * 16, "f0" * 16)]
            self.assertEqual(made[0].cut, made[1].cut)
            for built in made:
                self.assertEqual(writer.publish(built, target, local).state, "current")
        self.box.newest = {"archive_id": built.archive_id, "cut": built.cut,
                           "path": os.path.join(target["locator"]["path"], built.name)}


def rendered(cfg, database):
    """The configuration file of the box."""
    return config.render(
        tenant=cfg.tenant, data_dir=cfg.data_dir, socket=cfg.socket, pg_socket_dir=cfg.pg_socket_dir,
        pg_bin=cfg.pg_bin, owner_dir=cfg.owner_dir, service_dir=cfg.service_dir, database=database,
        allocation_bytes=4 << 30)              # the default wants some 80 GB free at a start


class Box:
    """The stopped instance, kept once and copied for each branch to the one place its paths name."""

    def __init__(self, writer=_Writer):
        self.cluster = Cluster()
        self.cluster.start()
        try:
            writer.box = self
            with mock.patch.object(base, "cluster", lambda: self.cluster), \
                    fixture_registry(FORTY):
                writer.setUpClass()
                self.root = writer.root
                try:
                    result = writer("make").run()
                finally:
                    writer.inst.close()
                if result.errors or result.failures:
                    raise AssertionError((result.errors + result.failures)[0][1])
            self.cluster._run("pg_ctl", "-D", self.cluster.data, "-w", "-m", "fast", "stop")
            cfg = writer.cfg
            self.pg = os.path.join(cfg.data_dir, "pg")
            shutil.move(self.cluster.data, self.pg)
            self.cluster.data = self.pg
            os.makedirs(os.path.dirname(cfg.socket), 0o700, exist_ok=True)
            self.config = os.path.join(self.root, "config.toml")
            Path(self.config).write_bytes(rendered(cfg, writer.dbname))
            self.cfg = config.load(self.config)
            self.kit_path = os.path.join(self.root, "kit.txt")
            Path(self.kit_path).write_text(self.kit.dumps())
            self.kept = self.root + ".kept"
            os.rename(self.root, self.kept)
        except BaseException:
            self.close()
            raise

    def reset(self):
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.copytree(self.kept, self.root, symlinks=True)

    def close(self):
        self.cluster.stop()
        for path in (getattr(self, "root", None), getattr(self, "kept", None)):
            if path is not None:
                shutil.rmtree(path, ignore_errors=True)


_box = None


def box():
    global _box
    if _box is None:
        _box = Box()
    return _box


def tearDownModule():
    global _box
    if _box is not None:
        _box.close()
        _box = None


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN is not set")
class UpgradeCase(unittest.TestCase):
    maxDiff = None
    make_box = staticmethod(box)

    def setUp(self):
        self.box = self.make_box()
        self.box.reset()
        self.cfg, self.children = self.box.cfg, []
        self.addCleanup(self.end)

    def end(self):
        for child in self.children:
            if child.poll() is None:
                child.kill()
            child.wait(30)
            for stream in (child.stdin, child.stdout, child.stderr):
                if stream is not None:
                    stream.close()
        self.await_locks()
        self.box.cluster.halt()

    # ------------------------------------------------------------------ the store, read without the product
    @contextlib.contextmanager
    def store(self):
        """The instance's own cluster, running for the test only."""
        self.box.cluster.port = _free_port() if self.box.cluster.tcp else self.box.cluster.port
        self.box.cluster.resume()
        try:
            yield self.box.cluster.conninfo(self.cfg.database)
        finally:
            self.box.cluster._run("pg_ctl", "-D", self.box.pg, "-w", "-m", "fast", "stop")

    def sql(self, statement, params=()):
        with self.store() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
            found = conn.execute(statement, params)
            return found.fetchall() if found.description else None

    def state(self):
        """Schema, rows outside ``serving``, sequences and registry."""
        def dump(*options):
            out = subprocess.run([os.path.join(PG_BIN, "pg_dump"), "-d", dsn, *options], check=True,
                                 capture_output=True).stdout
            return [line for line in out.split(b"\n") if not line.startswith((b"\\restrict", b"\\unrestrict"))]
        with self.store() as dsn, psycopg.connect(dsn) as conn:
            registry = conn.execute("SELECT version, digest, state FROM upms_migration.record ORDER BY version").fetchall()
            sequences = conn.execute("SELECT schemaname, sequencename, last_value FROM pg_sequences"
                                     " WHERE (schemaname,sequencename) <> ('upms_meta','archive_look_order')"
                                     " OR last_value IS NOT NULL ORDER BY 1, 2").fetchall()
            schema = hashlib.sha256(b"\n".join(dump("--schema-only"))).hexdigest()
            rows = hashlib.sha256(b"\n".join(sorted(upgrade_child.earlier_columns(dump(
                "--data-only", "--exclude-table=upms_migration.record", "--exclude-schema=serving", *upgrade_child.earlier_relations(conn)))))).hexdigest()
        return {"schema": schema, "rows": rows, "sequences": sequences, "registry": registry}

    def log(self):
        return Path(self.cfg.local_log).read_bytes()

    @staticmethod
    def registry(migrations):
        return [(m.version, m.digest(), "applied") for m in migrations]

    # ------------------------------------------------------------------ the command
    def start(self, *options, kit=True, **case):
        child = subprocess.Popen(
            [sys.executable, "-m", "tests.upgrade_child", "--config", self.box.config, "upgrade",
             *(("--kit", self.box.kit_path) if kit else ()), *options],
            env={**os.environ, "UPGRADE_CASE": json.dumps(case), "PYTHONPATH": os.pathsep.join(filter(None, sys.path))},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.children.append(child)
        return child

    def command(self, *options, answer="yes\n", **case):
        child = self.start(*options, **case)
        out, err = child.communicate(answer, timeout=300)
        return child.returncode, out, err

    def upgraded(self, **case):
        status, out, err = self.command(**case)
        self.assertEqual(status, 0, err)
        return json.loads(out.splitlines()[-1].partition("continue: ")[2] or out.splitlines()[-1])

    def refused(self, reason, *options, unchanged=True, **case):
        """The refusal's fields; by default store, log and mark are as they were."""
        before = (self.state(), self.log(), self.mark()) if unchanged else None
        status, out, err = self.command(*options, **case)
        self.assertEqual(status, 3, out + err)
        fields = json.loads(next(line for line in err.splitlines() if line.startswith("upms: upgrade ")).split(": ", 2)[2])
        self.assertEqual((fields["error"], fields["reason"]), ("schema_unsupported", reason), err)
        if unchanged:
            after = (self.state(), self.log(), self.mark())
            self.assertEqual(after[:2], before[:2])
            if reason not in self.AFTER_THE_MARK:
                self.assertEqual(after[2], before[2])
        return fields

    # Refusals of point 4: the attempt's own mark stands until the owner gives it up.
    AFTER_THE_MARK = {"registry_not_current", "schema_difference", "rows_changed", "sequence_moved", "step_failed",
                      "observed_precision"}

    def held(self, name, number=1, **case):
        child = self.start(hold=[name, number], **case)
        child.stdin.write("yes\n")
        child.stdin.flush()
        seen = []
        for line in child.stderr:
            seen.append(line)
            if line == "held\n":
                return child
        self.fail(f"the command never reached {name}: {''.join(seen)}")

    def kill(self, child):
        child.kill()
        child.wait(30)
        self.await_locks()

    def await_locks(self):
        """Until the private server has ended by itself and its lock is free."""
        deadline = time.monotonic() + 60
        while True:
            try:
                with daemon.runtime_lock(self.box.cfg, suffix=".cutover"), daemon.runtime_lock(self.box.cfg):
                    return
            except UpmsError:
                self.assertLess(time.monotonic(), deadline, "the ended command's server still holds the locks")
                time.sleep(0.05)

    # ------------------------------------------------------------------ the mark, and every start
    def mark(self):
        try:
            return Path(self.cfg.data_dir, "upgrade-mark.json").read_bytes()
        except FileNotFoundError:
            return None

    def starts_refused(self, reason="upgrade_mark"):
        """``upmsd`` and a worker as processes."""
        for module, options in (("daemon", ()), ("worker", ("--once",))):
            with self.subTest(module=module):
                done = subprocess.run([sys.executable, "-m", f"upms.{module}", "--config", self.box.config, *options],
                                      env={**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, sys.path))},
                                      capture_output=True, text=True, timeout=120)
                self.assertEqual(done.returncode, 3, done.stderr)
                self.assertIn(f"startup_refused code=schema_unsupported reason={reason}", done.stderr)

    def serves(self, migrations=None):
        """The instance starts on its store, and §14.2 (d) decides the entry that was left: its record was
        not deleted yet, and nothing changed since, so it commits. Both deleted records are refused to a
        reader and to the owner's own expansion, and the one that stays is answered."""
        with self.opened(migrations) as inst, predecessor_span_reads(
                self.box.cluster.conninfo(self.cfg.database), migrations):
            self.assertEqual(inst.logged.log.resolved()[self.box.undecided].body["kind"], "commit")
            with psycopg.connect(inst.core_conninfo) as conn:
                dead = {r for r, in conn.execute("SELECT logical_or_revision_id FROM canonical.tombstone")}
                self.assertLessEqual({self.box.rows["dropped"], self.box.rows["kept"]}, dead)
                self.assertEqual(conn.execute("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                              (self.box.rows["tagged"],)).fetchone(), (["embargo"],))
            served = self.connected(inst)
            for name, error in (("stays", None), ("kept", "not_found_or_unauthorized"), ("dropped", "not_found_or_unauthorized")):
                answer = served.handle({"id": 1, "op": "expand", "args": {"revision": self.box.rows[name], "detail": "excerpt"}})
                self.assertIn("result", answer, answer)
                found = json.loads(answer["result"]["envelope"])["error"]
                self.assertEqual(found and found["error"], error, name)

    @contextlib.contextmanager
    def opened(self, migrations=None, restored=None):
        """The instance after a start of its own on its store, as ``upmsd`` makes it; or the instance of
        ``restored``, a configuration and a core session, whose cluster runs already."""
        with (fixture_registry(migrations or migrate.MIGRATIONS),
              self.store() if restored is None else contextlib.nullcontext()):
            cfg, core = restored or (self.cfg, self.box.cluster.conninfo(self.cfg.database, "upms_core"))
            daemon.require_no_launch_record(cfg)
            inst = daemon.Instance(cfg, core_conninfo=core, sizer=_Writer.sizer)
            inst.committer.disk.clock = lambda: 0
            inst.committer.disk.refresh()
            try:
                inst.start()
                yield inst
            finally:
                inst.close()

    def connected(self, inst):
        """The owner at the command line, on a daemon of ``inst`` that has no socket."""
        if inst.restore_pending is None:
            config.apply(inst.committer, inst.cfg, owner=self.box.ids["owner"],
                         transmitter=self.box.ids["services"]["cli"], request_id=new_id())
        serving = daemon.Daemon(inst)
        serving.recheck_configuration()
        served = daemon.Connection(serving, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
        served.hello({"op": "hello", **{f"{role}_credential": credentials.read_credential(
            inst.places.path(place)).hex() for role, place in (("owner", "owner"), ("transmitter", "cli"))}})
        return served


class U1Interruptions(UpgradeCase):
    def test_a_kill_at_every_point_leaves_the_old_store_or_the_new_one(self):
        old = self.state()
        self.assertEqual(old["registry"], self.registry(FORTY))
        points = [("upgrade.before_confirmation", 1, False, "old"), ("upgrade.mark_written", 1, False, "old"),
                  ("upgrade.mark_placed", 1, True, "old"), ("upgrade.after_mark", 1, True, "old"),
                  *(("migration.mid_batch", n, True, "old") for n in range(1, len(PENDING) + 1)),
                  ("upgrade.before_commit", 1, True, "old"), ("upgrade.after_commit", 1, True, "new"),
                  ("upgrade.mark_unlinked", 1, False, "new"), ("upgrade.after_validation", 1, False, "new")]
        new = None
        for name, number, marked, side in reversed(points):
            with self.subTest(point=name, number=number):
                self.box.reset()
                self.kill(self.held(name, number))
                self.assertEqual(self.mark() is not None, marked)
                if marked:
                    self.starts_refused()
                else:
                    daemon.require_no_launch_record(self.cfg)          # the table alone decides
                found = self.state()
                if side == "old":
                    self.assertEqual(found, old)
                else:
                    new = new or found
                    self.assertEqual(found, new)
                    self.assertEqual((found["rows"], found["sequences"]), (old["rows"], old["sequences"]))
                    self.assertEqual(found["registry"], self.registry(migrate.MIGRATIONS))
        self.serves(FORTY)                                              # before_confirmation: no mark, schema 40

    def test_a_server_that_crashes_leaves_the_old_store_or_the_new_one(self):
        old = self.state()
        for name, side in (("upgrade.before_commit", "old"), ("upgrade.after_commit", "new")):
            with self.subTest(point=name):
                self.box.reset()
                child = self.held(name)
                self.box.cluster._run("pg_ctl", "-D", self.box.pg, "-w", "-m", "immediate", "stop")
                self.kill(child)
                self.assertIsNotNone(self.mark())
                found = self.state()
                self.assertEqual((found["rows"], found["sequences"]), (old["rows"], old["sequences"]))
                self.assertEqual(found["registry"], self.registry(FORTY if side == "old" else migrate.MIGRATIONS))
                self.assertEqual(found["schema"] == old["schema"], side == "old")


class U1aLocks(UpgradeCase):
    def test_the_locks_are_held_until_the_server_of_a_killed_command_has_stopped(self):
        for name in ("upgrade.before_commit", "upgrade.after_commit"):
            with self.subTest(point=name):
                self.box.reset()
                child = self.held(name)
                server = int(Path(self.box.pg, "postmaster.pid").read_text().split()[0])
                os.kill(server, signal.SIGSTOP)
                try:
                    child.kill()
                    child.wait(30)
                    self.refused("instance_busy", unchanged=False)
                finally:
                    os.kill(server, signal.SIGCONT)
                self.await_locks()
                self.assertFalse(Path(self.box.pg, "postmaster.pid").exists())
                self.assertEqual(self.upgraded()["state"], "upgraded" if name == "upgrade.before_commit" else "completed")


class U2GoingOn(UpgradeCase):
    def interrupted(self, side):
        self.kill(self.held("upgrade.before_commit" if side == "old" else "upgrade.after_commit"))

    def test_a_second_run_finishes_and_the_instance_serves(self):
        for side, done in (("old", {"applied": PENDING, "state": "upgraded"}), ("new", {"applied": [], "state": "completed"})):
            with self.subTest(side=side):
                self.box.reset()
                self.interrupted(side)
                self.assertEqual(self.upgraded(), {**done, "resumed": [], "version": migrate.CODE_VERSION})
                self.assertIsNone(self.mark())
                self.serves()

    def test_giving_up_works_on_the_old_side_only(self):
        self.interrupted("old")
        old = self.state()
        self.assertEqual(self.command("--give-up", kit=False)[0], 0)
        self.assertIsNone(self.mark())
        self.assertEqual(self.state(), old)
        self.serves(FORTY)
        self.box.reset()
        self.refused("no_mark", "--give-up")
        self.interrupted("new")
        self.refused("upgrade_complete", "--give-up")
        self.starts_refused()
        self.assertEqual(self.upgraded(kit=False)["state"], "completed")
        self.serves()

    def test_a_later_code_finishes_the_attempt_and_makes_its_own(self):
        future = migrate.CODE_VERSION + 1
        with self.store() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
            later = os.path.join(self.box.kept, "later.json")
            steps = upgrade_child.with_step(migrate.MIGRATIONS, future, upgrade_child.LATER)
            name = "t_later_" + new_id()[:8]
            conn.execute(f'CREATE DATABASE "{name}"')
            fresh = self.box.cluster.conninfo(name)
            migrate.migrate(fresh, steps)
            with psycopg.connect(fresh) as described:
                Path(later).write_text(json.dumps(schema_record.describe(described)))
        for side, applied in (("old", [*PENDING, future]), ("new", [future])):
            with self.subTest(side=side):
                self.box.reset()
                self.interrupted(side)
                self.assertEqual(self.upgraded(later=later)["applied"], applied)
                self.assertIsNone(self.mark())
                self.assertEqual(self.state()["registry"], self.registry(steps))
                self.serves(steps)

    def test_another_instances_mark_and_a_changed_one_stay_and_are_refused(self):
        def another(mark):
            mark["instance"] = "t-another"

        def changed(side):
            def change(mark):
                mark[side][7][1] = "0" * 64
            return change
        for side, change, reason in (("old", another, "mark_of_another_instance"), ("new", another, "mark_of_another_instance"),
                                     ("old", changed("old"), "mark_mismatch"), ("new", changed("new"), "mark_mismatch")):
            with self.subTest(side=side, reason=reason):
                self.box.reset()
                self.interrupted(side)
                mark = json.loads(self.mark())
                change(mark)
                Path(self.cfg.data_dir, "upgrade-mark.json").write_text(json.dumps(mark))
                self.refused(reason)
                self.refused(reason, "--give-up")
                self.starts_refused()


    def test_a_mark_with_a_strange_list_and_a_registry_with_another_name_settle_nothing(self):
        def lists(change):
            def damage(mark):
                mark["new"] = change(mark["new"])
            return damage
        for change in (lambda steps: steps + steps[-1:], lambda steps: steps[::-1], lambda steps: [[str(v), d] for v, d in steps],
                       lambda steps: [[45.0, "0"], *steps][1:] + [[45.5, "0"]], lambda steps: [], lambda steps: dict(steps[:1])):
            with self.subTest(list=change([[1, "a"], [45, "b"]])):
                with self.assertRaises(ValueError):
                    migrate.step_list(change([[1, "a"], [45, "b"]]))
        self.assertEqual(migrate.step_list([[1, "a"], [45, "b"]]), {1: "a", 45: "b"})
        self.interrupted("new")
        whole = self.mark()
        mark = json.loads(whole)
        lists(lambda steps: steps + steps[-1:])(mark)
        Path(self.cfg.data_dir, "upgrade-mark.json").write_text(json.dumps(mark))
        self.refused("mark_unreadable")
        Path(self.cfg.data_dir, "upgrade-mark.json").write_bytes(whole)
        self.sql("UPDATE upms_migration.record SET name = 'another' WHERE version = 45")
        self.refused("migration_definition_changed")
        self.refused("migration_definition_changed", "--give-up")
        self.starts_refused()


class _CheckpointWriter(_Writer):
    def newest_archives(self, target):
        insert = Txn.insert_all
        marks = {"retained": "checkpoint_retrieval_v1", "reference_list": "checkpoint_reference_list_v1"}

        def write_old_marks(txn, table, rows, **options):
            if table == "span":
                rows = [dict(row) for row in rows]
                for row in rows:
                    row["notation"] = marks[row.pop("checkpoint_part")]
            return insert(txn, table, rows, **options)

        with mock.patch.object(Txn, "insert_all", write_old_marks):
            saved = capture.save_checkpoint(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                            session_id=None, request_id=new_id(), scope=self.scope,
                                            arguments=test_p103.legacy_checkpoint_values())
        self.assertEqual(saved.outcome, "committed")
        self.box.checkpoint_revision = saved.result["revision_id"]
        self.box.scope = self.scope
        super().newest_archives(target)


class U3Registries(UpgradeCase):
    @classmethod
    def setUpClass(cls):
        cls.legacy_box = Box(_CheckpointWriter)
        cls.addClassCleanup(cls.legacy_box.close)

    def make_box(self):
        return self.legacy_box

    def checkpoint_reads(self, inst, connection, revision):
        test_p103.checkpoint_call(self, connection, "correct", target_revision=revision, request_id=new_id(),
                                  language_tag={"span": 1, "tag": "fr"})
        worker = self.box.cluster.conninfo(self.cfg.database, "upms_worker")
        return test_p103.check_checkpoint_reads(self, connection, self.cfg.tenant, self.box.scope, revision,
                                                inst.core_conninfo, worker)

    def test_every_admitted_registry_is_upgraded_to_the_schema_of_a_new_instance(self):
        with self.store() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
            name = "t_new_" + new_id()[:8]
            conn.execute(f'CREATE DATABASE "{name}"')
            migrate.migrate(self.box.cluster.conninfo(name))
            with psycopg.connect(self.box.cluster.conninfo(name)) as described:
                new = schema_record.describe(described)
        earlier = ((), (41,), (43,), (44,), (41, 43), (41, 44), (43, 44), (41, 43, 44))
        predecessors = tuple(tuple(v for v in PENDING if v <= end) for end in range(45, migrate.CODE_VERSION))
        rev = self.box.checkpoint_revision
        raw = "SELECT DISTINCT notation FROM canonical.span WHERE revision_id=%s"
        old_marks = {("checkpoint_retrieval_v1",), ("checkpoint_reference_list_v1",)}
        expected = None
        for extra in (*earlier, *predecessors):
            with self.subTest(extra=extra):
                self.box.reset()
                with self.store() as dsn:
                    migrate.migrate(dsn, tuple(m for m in migrate.MIGRATIONS if m.version <= 40 or m.version in extra))
                rows = self.state()["rows"]
                self.assertEqual(self.upgraded()["applied"], [v for v in PENDING if v not in extra])
                self.assertEqual(self.state()["rows"], rows)
                with self.store() as dsn, psycopg.connect(dsn) as conn:
                    self.assertEqual(schema_record.describe(conn), new)
                    self.assertEqual(set(conn.execute(raw, (rev,))), old_marks)
                with self.opened() as inst:
                    observed = self.checkpoint_reads(inst, self.connected(inst), rev)
                    expected = observed if expected is None else expected
                    self.assertEqual(observed, expected)
        self.assertEqual(self.upgraded(kit=False), {"applied": [], "resumed": [], "state": "current", "version": migrate.CODE_VERSION})
        with self.opened() as inst:
            saved = capture.save_checkpoint(inst.committer, inst.store, principal=self.box.ids["owner"],
                                            session_id=None, request_id=new_id(), scope=self.box.scope,
                                            arguments=test_p103.legacy_checkpoint_values())
            self.assertEqual(saved.outcome, "committed")
            observed = self.checkpoint_reads(inst, self.connected(inst), saved.result["revision_id"])
            self.assertEqual(observed[:-1], expected[:-1])
            self.assertEqual(observed[-1][:2], expected[-1][:2])  # Only the watermark's digits can change its width.
        self.serves()


class U5Refusals(UpgradeCase):
    def test_what_the_owner_sees_and_an_unconfirmed_run_changes_nothing(self):
        (last, after), = self.sql("SELECT last_position, last_position - %s FROM upms_meta.tenant", (self.box.newest["cut"],))
        self.assertGreater(after, 0)
        (cut_at,), = self.sql("SELECT cut_at FROM canonical.backup_inventory WHERE archive_id = %s",
                              (self.box.newest["archive_id"],))
        before = self.state(), self.log()
        status, out, err = self.command(answer="no\n")
        self.assertEqual(status, 3)
        self.assertIn('"reason": "not_confirmed"', err)
        shown = out.splitlines()
        self.assertEqual(shown[:4], [f"The newest verified archive: {self.box.newest['archive_id']}",
                                     f"Its time: {cut_at.astimezone(timezone.utc).isoformat()}", f"Its cut: {self.box.newest['cut']}",
                                     f"Commit positions in the store after the cut: {after}"])
        self.assertIn("\n" + WARNING + "\n", out)
        self.assertEqual((self.state(), self.log(), self.mark()), (*before, None))
        self.assertEqual(self.command(answer="")[0], 3)
        child = self.held("upgrade.before_confirmation")
        child.send_signal(signal.SIGINT)
        self.assertEqual(child.wait(60), 130)
        self.await_locks()
        self.assertEqual((self.state(), self.log(), self.mark()), (*before, None))
        self.assertEqual(self.upgraded()["applied"], PENDING)

    def test_an_archive_that_is_not_whole_at_its_target_is_refused_and_no_older_one_taken(self):
        path, (other,) = self.box.newest["path"], [
            p for p in Path(self.box.newest["path"]).parent.iterdir() if "-0a0a0a0a." in p.name]

        def damage():
            with open(path, "r+b") as f:
                f.seek(os.path.getsize(path) // 2)
                byte = f.read(1)
                f.seek(-1, os.SEEK_CUR)
                f.write(bytes([byte[0] ^ 1]))
        for change, reason in ((lambda: os.unlink(path), "archive_failed"), (damage, "archive_signature_invalid"),
                               (lambda: shutil.copy(other, path), "archive_identity_mismatch")):
            with self.subTest(reason=reason):
                self.box.reset()
                change()
                self.refused(reason)

    def test_p51_newer_unproved_copy_is_skipped_and_empty_proof_refuses(self):
        newest = self.box.newest["archive_id"]
        older = "0a" * 16
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE result_id = (SELECT i.result_ref"
                 " FROM canonical.backup_inventory b JOIN canonical.idempotency i"
                 " ON b.commit_position = i.commit_position AND b.tenant_id = i.tenant_id"
                 " WHERE b.archive_id = %s AND b.state = 'current')", (newest,))
        status, output, error = self.command(answer="no\n")
        self.assertEqual(status, 3)
        self.assertIn('"reason": "not_confirmed"', error)
        self.assertIn(f"The newest verified archive: {older}", output)
        self.assertIsNone(self.mark())
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE operation = 'archive_copy'")
        self.refused("no_verified_archive")
        self.assertIsNone(self.mark())

    def test_p51_recorded_exit_changes_selection_after_missing_newest_refused(self):
        path = Path(self.box.newest["path"])
        path.unlink()
        self.refused("archive_failed")
        self.assertIsNone(self.mark())
        with self.opened(FORTY) as inst:
            writer = inst.archives.writer()
            with writer.locked():
                exited, = [c for c in writer.copies() if c["archive_id"] == self.box.newest["archive_id"]]
                self.assertNotIn(exited["name"], os.listdir(path.parent))
                writer._transition(exited, "removed", may_exist=False, claimed=[], exit_basis="verified_removal")
        status, output, error = self.command(answer="no\n")
        self.assertEqual(status, 3)
        self.assertIn('"reason": "not_confirmed"', error)
        self.assertIn("The newest verified archive: " + "0a" * 16, output)

    def test_the_recovery_key_must_open_the_archive(self):
        self.refused("recovery_key_required", kit=False)
        stranger, _ = archive.generate_kit(self.box.tenant)
        kit = os.path.join(self.box.root, "other.txt")
        Path(kit).write_text(dataclasses.replace(self.box.kit, recovery_identity=stranger.recovery_identity).dumps())
        self.refused("recovery_key_mismatch", "--kit", kit, kit=False)
        for found in Path(self.box.root).rglob("*"):
            if found.is_file() and found not in (Path(kit), Path(self.box.kit_path)):
                self.assertNotIn(b"AGE-SECRET-KEY", found.read_bytes(), found.name)

    def test_the_log_must_be_whole_and_agree_with_the_store(self):
        path = Path(self.cfg.local_log)
        whole = path.read_bytes()
        from upms.recovery_log import read_frames
        frames, _ = read_frames(whole)
        for name, data, reason in (("torn", whole[:-5], "recovery_log_unavailable"), ("missing", None, "recovery_log_unavailable"),
                                   ("short", b"".join(frames[:3]), "log_too_short")):
            with self.subTest(log=name):
                self.box.reset()
                path.unlink() if data is None else path.write_bytes(data)
                if data is None:
                    self.assertEqual(self.command()[0], 3)
                else:
                    self.refused(reason)
        with self.subTest(log="ends before the head that a restore placed"):
            self.box.reset()
            (cut,), = self.sql("SELECT max(lower(covered_positions)) FROM canonical.backup_inventory")
            self.sql("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, archive_id, cut, cut_at, state, proof,"
                     " log_head, log_source) VALUES (%s, %s, 'a', %s, now(), 'closed_unproven', 'unproven', %s, 'archive')",
                     (new_id(), self.box.tenant, cut, len(frames) + 1))
            self.refused("log_too_short")
        with self.subTest(log="contradicts"):
            self.box.reset()
            self.sql("ALTER TABLE canonical.idempotency DISABLE TRIGGER ALL")
            self.sql("UPDATE canonical.idempotency SET outcome = 'void' WHERE log_position ="
                     " (SELECT min(log_position) FROM canonical.idempotency)")
            self.sql("ALTER TABLE canonical.idempotency ENABLE TRIGGER ALL")
            self.refused("log_contradicts_store")

    def test_a_replica_a_standby_and_every_custody_of_gate_b_are_refused(self):
        self.sql("UPDATE canonical.backup_config SET replica_enabled = true")
        self.refused("online_replica")
        self.box.reset()
        with open(os.path.join(self.box.pg, "postgresql.auto.conf"), "a") as f:
            f.write("synchronous_standby_names = 'upms_standby'\n")
        self.assertEqual(self.command()[0], 3)
        self.assertIn('"reason": "synchronous_replica"', self.command()[2])
        for name in (self.cfg.data_dir + ".upgrade-custody", self.cfg.data_dir + ".upgrade-custody.tmp",
                     os.path.join(self.cfg.data_dir, ".restore-source-stage")):
            with self.subTest(custody=os.path.basename(name)):
                self.box.reset()
                Path(name).write_text("{}")
                try:
                    self.refused("maintenance")
                finally:
                    os.unlink(name)

    def test_another_process_that_holds_the_instance_or_the_cluster_is_refused(self):
        with daemon.runtime_lock(self.cfg):
            self.assertIn('"reason": "instance_busy"', self.command()[2])
        with self.store():
            self.assertIn('"reason": "instance_busy"', self.command()[2])

    def test_registries_that_the_table_rejects_are_refused(self):
        without = "DELETE FROM upms_migration.record WHERE version = "
        for name, statement, reason in (
                ("unknown", "INSERT INTO upms_migration.record (version, name, digest, state)"
                            f" VALUES ({migrate.CODE_VERSION + 1}, 'x', 'x', 'applied')", "unknown_step"),
                ("changed", "UPDATE upms_migration.record SET digest = repeat('0', 64) WHERE version = 7", "migration_definition_changed"),
                ("another name", "UPDATE upms_migration.record SET name = 'another' WHERE version = 7", "migration_definition_changed"),
                ("unfinished", "UPDATE upms_migration.record SET state = 'running' WHERE version = 40", "step_unfinished"),
                ("empty", "DELETE FROM upms_migration.record", "registry_missing"),
                ("none", "DROP SCHEMA upms_migration CASCADE", "registry_missing"),
                ("below 40", without + "40", "registry_not_admitted"), ("a hole", without + "36", "registry_not_admitted")):
            with self.subTest(registry=name):
                self.box.reset()
                self.sql(statement)
                if name == "none":
                    self.assertIn(f'"reason": "{reason}"', self.command()[2])
                else:
                    self.assertIn("Restore an archive", self.refused(reason)["way"])

    TWICE = ("ALTER TABLE upms_migration.record DROP CONSTRAINT record_pkey CASCADE; INSERT INTO upms_migration.record"
             " SELECT * FROM upms_migration.record WHERE version = 7")

    def test_a_step_recorded_twice_is_refused(self):
        self.sql(self.TWICE)
        self.refused("step_recorded_twice")
        self.sql("DELETE FROM upms_migration.record")
        with self.store() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
            conn.cursor().executemany("INSERT INTO upms_migration.record (version, name, digest, state) VALUES (%s, %s, %s,"
                                      " 'applied')", [(m.version, m.name, m.digest()) for m in migrate.MIGRATIONS])
            migrate.require_current(conn)
            for change, reason in (("UPDATE upms_migration.record SET name = 'another' WHERE version = 45",
                                    "migration_definition_changed"),
                                   ("INSERT INTO upms_migration.record SELECT * FROM upms_migration.record WHERE version = 7",
                                    "step_recorded_twice")):
                with self.subTest(start=reason), conn.transaction(force_rollback=True):
                    conn.execute(change)
                    with self.assertRaises(UpmsError) as refused:
                        migrate.require_current(conn)
                    self.assertEqual(refused.exception.fields["reason"], reason)

    def test_a_manifest_lists_each_step_once_and_in_order(self):
        """F-B11-04: one check, for the fallback and for a restore."""
        with tempfile.TemporaryDirectory() as work:
            manifest = archive.validate(self.box.newest["path"], self.box.kit, work + "/v", pg_bin=PG_BIN).manifest
        archive.check_manifest(manifest)
        steps = manifest["schema"]
        for name, listed in (("twice", [*steps, steps[-1]]), ("twice, the first one false", [[7, "0" * 64], *steps]),
                             ("out of order", steps[::-1]), ("no list", {}), ("a version that is no number", [["1", steps[0][1]]])):
            with self.subTest(steps=name), self.assertRaises(UpmsError) as refused:
                archive.check_manifest({**manifest, "schema": listed})
            self.assertEqual(refused.exception.code, "archive_failed")

    def test_an_archive_that_goes_before_the_mark_is_refused(self):
        """F-B11-04: whole at the look, and gone or another one when the owner has confirmed."""
        path = Path(self.box.newest["path"])
        other, = [p for p in path.parent.iterdir() if "-0a0a0a0a." in p.name]
        for change, reason in ((path.unlink, "archive_failed"), (lambda: shutil.copy(other, path), "archive_identity_mismatch"),
                             (lambda: path.write_bytes(path.read_bytes()[:-1]), None)):
            with self.subTest(reason=reason):
                self.box.reset()
                before = self.state(), self.log()
                child = self.start(pause="upgrade.before_confirmation")
                self.addCleanup(child.stdin.close)
                while child.stderr.readline() != "held\n":
                    self.assertIsNone(child.poll())
                change()
                child.stdin.write("yes\n")
                child.stdin.flush()
                child.send_signal(signal.SIGCONT)
                _, err = child.communicate(timeout=120)
                self.assertEqual(child.returncode, 3, err)
                if reason:
                    self.assertIn(f'"reason": "{reason}"', err)
                self.assertEqual((self.state(), self.log(), self.mark()), (*before, None))

    def test_plans_that_need_more_than_one_transaction_or_touch_a_sequence_never_run(self):
        ran = "CREATE TABLE public.ran ();"
        for case, reason in (({"undeclared": [44]}, "step_not_declared"), ({"maintenance": [44]}, "step_outside_transaction"),
                             ({"steps": {44: "SELECT setval('canonical.outbox_outbox_position_seq', 1);"}}, "step_moves_sequence"),
                             ({"steps": {44: "INSERT INTO canonical.outbox SELECT FROM canonical.outbox"}}, "step_moves_sequence"),
                             ({"steps": {44: "DO $$BEGIN EXECUTE 'SELECT set' || 'val(1)'; END$$"}}, "step_moves_sequence")):
            with self.subTest(case=case):
                self.box.reset()
                case.setdefault("steps", {})[41] = ran
                self.assertEqual(self.refused(reason, **case)["migration_version"], 44)
                self.assertIsNone(self.mark())

    def test_a_step_that_does_harm_is_found_before_the_commit(self):
        """Steps 41 or 44 with the harm added, and declared harmless all the same."""
        text = {m.version: m.definition().decode() for m in migrate.MIGRATIONS}
        tomb = "ALTER TABLE canonical.tombstone DISABLE TRIGGER ALL; {} ALTER TABLE canonical.tombstone ENABLE TRIGGER ALL;"
        for name, version, step, reason in (
                ("a row changed", 44, text[44] + "UPDATE canonical.principal SET principal_kind = principal_kind,"
                 " credential_hmac = '\\x01' WHERE principal_kind = 'human';", "rows_changed"),
                ("a tombstone deleted", 44, text[44] + tomb.format("DELETE FROM canonical.tombstone;"), "rows_changed"),
                ("a row added", 44, text[44] + "INSERT INTO upms_meta.tenant (tenant_id) VALUES ('t-added');", "rows_changed"),
                ("a row hidden", 44, text[44] + "ALTER TABLE canonical.record ENABLE ROW LEVEL SECURITY; CREATE POLICY hide"
                 " ON canonical.record USING (false);", "schema_difference"),
                ("a right left out", 45, text[45].replace("GRANT SELECT ON", "-- GRANT SELECT ON"), "schema_difference"),
                ("a barrier function changed", 44, text[44] + BARRIER, "schema_difference"),
                ("a step fails", 44, "SELECT 1 / 0;", "step_failed")):
            with self.subTest(harm=name):
                self.box.reset()
                fields = self.refused(reason, steps={version: step})
                if reason == "step_failed":
                    self.assertEqual(fields["migration_version"], 44)
                self.assertIsNotNone(self.mark())
                self.assertEqual(self.command("--give-up")[0], 0)
                self.assertIsNone(self.mark())
        self.serves(FORTY)

    def test_a_last_step_missing_from_the_registry_is_found(self):
        self.refused("registry_not_current", forget=True)

    def test_a_row_that_43_refuses(self):
        self.sql("UPDATE canonical.event SET observed_precision = 'unknown' WHERE revision_id = %s", (self.box.rows["kept"],))
        self.assertEqual(self.refused("observed_precision")["migration_version"], 43)

    def test_an_archive_whose_steps_no_restore_admits(self):
        """The newest archive is whole and of schema 40; this code then has a step 7 of another text."""
        with mock.patch.object(migrate, "MIGRATIONS", upgrade_child.with_step(migrate.MIGRATIONS, 7, "SELECT 1")), \
                tempfile.TemporaryDirectory() as work, self.assertRaises(UpmsError) as refused:
            upgrade_fallback.check_archive(
                self.cfg, self.box.kit, self.box.newest,
                [[{"target_id": new_id(), "class": "local", "policy": "single",
                   "locator": {"path": os.path.dirname(self.box.newest["path"])}}, os.path.basename(self.box.newest["path"])]], work)
        self.assertEqual(refused.exception.fields, {"reason": "archive_schema_not_admitted"})

    def test_the_newest_archive_has_steps_that_no_restore_admits(self):
        """The same through the command. Another code with its own step 7 wrote the newest archive; the registry then
        reads as before, and an older archive that a restore admits is there."""
        other = upgrade_child.with_step(FORTY, 7, "SELECT 1")
        change = "UPDATE upms_migration.record SET digest = %s WHERE version = 7"
        ours, theirs = (next(m.digest() for m in steps if m.version == 7) for steps in (FORTY, other))
        self.sql(change, (theirs,))
        with self.opened(other) as inst:
            self.assertEqual({outcome.state for outcome in inst.archives.writer().run()}, {"current"})
        self.sql(change, (ours,))
        self.refused("archive_schema_not_admitted")
        self.assertTrue(os.path.exists(self.box.newest["path"]))


# D4 §5.4 point 3, word for word.
WARNING = ("A restore can lose work done after this time: records that the recovery log does not hold, and results, contents "
           "or keys of work that it does hold. A scope with an undecided operation can stay closed, and credentials are "
           "replaced. The archive opens with your recovery key. This does not show that the log is complete, and it does not "
           "prove that a restore succeeds.")
BARRIER = ("CREATE OR REPLACE FUNCTION canonical.check_ancestry_cycle() RETURNS trigger LANGUAGE plpgsql"
           " AS 'BEGIN RETURN NEW; END';")


class Table(unittest.TestCase):
    """The table of D4 §5.4, column by column, on registries written out here."""

    def test_every_row_and_column(self):
        digest = {m.version: (m.digest(), "applied") for m in migrate.MIGRATIONS}
        upto = {n: [v for v in digest if v <= n] for n in digest}
        cases = [([], "RRR"), ([*digest], "OOO"), *((upto[40] + list(extra), "RMM") for extra in
                 ((), (41,), (43,), (44,), (41, 43), (41, 44), (43, 44), (41, 43, 44))),
                 *((upto[n], "RRM") for n in digest if n < 40),
                 *((upto[n], "RMM") for n in range(45, 51)),
                 (upto[40] + [45], "RRR"), (upto[40] + [41, 43, 45], "RRR"),
                 (upto[40] + [46], "RRR"), (upto[44] + [46], "RRR"),
                 (upto[44] + [47], "RRR"), (upto[46] + [48], "RRR"),
                 *(([v for v in upto[40] if v != n], "RRR") for n in upto[39]),
                 *(([v for v in upto[40] if v != n] + list(extra), "RRR") for n in upto[40] for extra in
                   ((41,), (43,), (44,), (41, 43), (41, 44), (43, 44), (41, 43, 44)))]
        names = {"R": "REJECT", "O": "READ", "M": "MIGRATE"}
        for steps, expected in cases:
            recorded = {v: digest[v] for v in steps}
            with self.subTest(steps=steps):
                self.assertEqual([migrate.admission(recorded, action) for action in ("start", "upgrade", "restore")],
                                 [names[c] for c in expected])
            for spoiled in ({migrate.CODE_VERSION + 1: ("x", "applied")}, {47: ("x", "applied")}, {7: ("x", "applied")}, {7: (digest[7][0], "running")}):
                self.assertEqual({migrate.admission({**recorded, **spoiled}, action)
                                  for action in ("start", "upgrade", "restore")}, {"REJECT"})


class RecordedSchema(base.DbCase):
    def test_the_recorded_schema_is_that_of_a_new_database(self):
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            self.assertEqual((Path(schema_record.__file__).parent / schema_record.FILE).read_text(), schema_record.record(conn))

    def test_every_kind_of_change_is_seen(self):
        with psycopg.connect(self.super_dsn) as conn:
            recorded = schema_record.describe(conn)         # so that a property left out of the list shows below
            trigger, table = conn.execute("SELECT tgname, tgrelid::regclass::text FROM pg_trigger WHERE NOT tgisinternal").fetchone()
            conn.rollback()
            for change, seen in (
                    ("GRANT EXECUTE ON FUNCTION pg_catalog.pg_switch_wal() TO upms_core WITH GRANT OPTION",
                     "foreign right upms_core on function pg_catalog.pg_switch_wal()"),
                    ("CREATE OPERATOR canonical.=== (FUNCTION = int4eq, LEFTARG = int, RIGHTARG = int)",
                     "unsupported operator canonical.===(integer,integer)"),
                    ("GRANT SELECT ON canonical.tombstone TO upms_worker", "relation canonical.tombstone"),
                    ("GRANT SELECT (kind) ON canonical.record TO PUBLIC", "column canonical.record.kind"),
                    ("ALTER TABLE canonical.tombstone OWNER TO upms_core", "relation canonical.tombstone"),
                    (f"ALTER TABLE {table} DISABLE TRIGGER {trigger}", f"trigger {table}.{trigger}"),
                    ("ALTER TABLE canonical.event ALTER COLUMN observed_at SET NOT NULL", "column canonical.event.observed_at"),
                    ("ALTER TABLE canonical.event DROP CONSTRAINT event_observed_time_precision",
                     "constraint canonical.event.event_observed_time_precision"),
                    ("DROP INDEX canonical.input_manifest_excluded_gin", "index canonical.input_manifest_excluded_gin"),
                    ("CREATE TABLE upms_meta.extra ()", "relation upms_meta.extra"),
                    ("CREATE FUNCTION canonical.f() RETURNS int LANGUAGE sql AS 'SELECT 1'", "function canonical.f()"),
                    ("GRANT upms_owner TO upms_worker", "role upms_worker"), ("ALTER ROLE upms_worker BYPASSRLS", "role upms_worker"),
                    # Rights that come from outside, and what acts without being an object of the schema.
                    ("CREATE ROLE stranger; GRANT upms_worker TO stranger", "role stranger"),
                    ("CREATE ROLE between; CREATE ROLE stranger LOGIN; GRANT upms_core TO between; GRANT between TO stranger",
                     "role stranger"),
                    ("CREATE ROLE stranger SUPERUSER; CREATE ROLE between; GRANT stranger TO between; GRANT between TO upms_worker",
                     "role stranger"),
                    ("GRANT pg_read_all_stats TO upms_core WITH ADMIN OPTION", "role upms_core"),
                    ("GRANT SELECT ON canonical.record TO upms_core WITH GRANT OPTION", "relation canonical.record"),
                    ("GRANT EXECUTE ON FUNCTION pg_catalog.pg_read_file(text) TO upms_worker",
                     "foreign right upms_worker on function pg_catalog.pg_read_file(pg_catalog.text)"),
                    ("GRANT SET ON PARAMETER session_replication_role TO upms_core",
                     "foreign right upms_core on parameter ACL session_replication_role"),
                    ("ALTER ROLE upms_core SET session_replication_role = 'replica'", "role upms_core"),
                    (f'ALTER ROLE upms_core IN DATABASE "{self.dbname}" SET row_security = off', "role upms_core"),
                    (f'ALTER DATABASE "{self.dbname}" SET row_security = off', "database"),
                    ("SET LOCAL allow_system_table_mods = on; UPDATE pg_extension SET extversion = '0' WHERE extname = 'btree_gist'",
                     "extension btree_gist"),
                    ("GRANT USAGE ON SCHEMA upms_meta TO PUBLIC", "schema upms_meta"),
                    ("CREATE TYPE canonical.mood AS ENUM ('a')", "type canonical.mood"),
                    ("ALTER TABLE canonical.outbox ALTER COLUMN outbox_position SET INCREMENT 2",
                     "sequence canonical.outbox_outbox_position_seq")):
                with self.subTest(change=change), conn.transaction(force_rollback=True):
                    conn.execute(change)
                    self.assertIn(seen, schema_record.differences(schema_record.describe(conn), recorded))

    def test_a_role_with_no_way_to_the_product_is_no_difference(self):
        with psycopg.connect(self.super_dsn) as conn:
            recorded = schema_record.recorded(conn)
            conn.execute("CREATE ROLE upms_unrelated LOGIN; GRANT pg_monitor TO upms_unrelated")
            self.assertEqual(schema_record.differences(schema_record.describe(conn), recorded), [])
            conn.rollback()

    def test_a_right_that_an_outside_role_got_ends_the_upgrade(self):
        """F-B11-02 as the review made it: the last check itself, with the rows as they were."""
        with psycopg.connect(self.super_dsn, autocommit=True) as conn, conn.transaction(force_rollback=True):
            schema, before = schema_record.recorded(conn), upgrade_in_place.read_store(conn)
            conn.execute("CREATE ROLE stranger; GRANT upms_worker TO stranger")
            self.assertEqual(conn.execute("SELECT pg_has_role('stranger', 'upms_worker', 'usage')").fetchone(), (True,))
            with self.assertRaises(UpmsError) as refused:
                upgrade_in_place.check(conn, before, schema)
        self.assertEqual(refused.exception.fields, {"reason": "schema_difference", "objects": ["role stranger"], "count": 1})

    def test_a_moved_sequence_is_found_by_the_comparison(self):
        """No plan reaches this through the command: a step that can move a sequence is refused before it runs."""
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            schema = schema_record.recorded(conn)
            for move, called in (("SELECT 1", False), ("SELECT setval('canonical.outbox_outbox_position_seq', 7)", True)):
                with self.subTest(move=move), conn.transaction(force_rollback=True):
                    before = upgrade_in_place.read_store(conn)
                    conn.execute(move)
                    if not called:
                        upgrade_in_place.check(conn, before, schema)
                        continue
                    with self.assertRaises(UpmsError) as refused:
                        upgrade_in_place.check(conn, before, schema)
                    self.assertEqual(refused.exception.fields["reason"], "sequence_moved")

    def test_the_declared_steps_have_the_digests_of_the_steps(self):
        self.assertEqual(migrate.ONE_TRANSACTION, {m.version: m.digest() for m in migrate.MIGRATIONS if m.version > 40})


class Mark(unittest.TestCase):
    def test_the_mark_is_synced_before_it_has_its_name_and_the_directory_after(self):
        with tempfile.TemporaryDirectory() as root:
            cfg, done, sync = mock.Mock(data_dir=root, tenant="t"), [], os.fsync
            path = Path(root, upgrade_mark.NAME)

            def synced(fd):
                done.append((os.path.basename(os.readlink(f"/proc/self/fd/{fd}")), path.exists()))
                sync(fd)
            with mock.patch.object(upgrade_mark.os, "fsync", synced):
                upgrade_mark.write(cfg, cluster="1", old={40: "a"}, new={45: "b"})
                self.assertEqual(upgrade_mark.read(cfg), {"instance": "t", "cluster": "1", "old": {40: "a"}, "new": {45: "b"}})
                with self.assertRaises(UpmsError):
                    upgrade_mark.require_none(cfg)
                upgrade_mark.remove(cfg)
            here = os.path.basename(root)
            self.assertEqual(done, [(upgrade_mark.NAME + ".tmp", False), (here, True), (here, False)])
            self.assertIsNone(upgrade_mark.read(cfg))
            upgrade_mark.require_none(cfg)
            for text in ("", "{", "[]", "{}", '{"instance": 1}'):
                path.write_text(text)
                with self.subTest(text=text), self.assertRaises(UpmsError) as refused:
                    upgrade_mark.read(cfg)
                self.assertEqual(refused.exception.fields, {"reason": "mark_unreadable"})


if __name__ == "__main__":
    unittest.main()
