"""The admission and upgrade matrix at the merged 16c tip (Sol's re-review, run list item 1; F-S16CM3-02).

Every class ends in the same public steps: a real adapter turn through the daemon operation, an index
build, and a search that finds the turn. The turn has no context frame, so its observed time is
unknown. What comes before differs:

- ``FreshInstallDb``: the control, a new database with no parent;
- four parents, whose registry an earlier branch tip or a stopped upgrade left behind: every step up to
  40; stopped after 41; 16c-8a's tip (41 and 43, without 44); 16c-8b's tip (44, without 41 and 43;
  F-S16CM-01). The admission check refuses each parent; its rows are fabricated by ``_seed``;
- ``UpgradeInterruptedInsideEachBatchDb``: from 40, a process is killed inside each open batch;
- ``ObservedTimeRepairDb``: 0043's typed refusal, the repair of the row, and the same upgrade again;
- ``UpgradeOfPredecessorRecordsDb``: the same interruptions, on records that schema-40 code wrote with
  its own keys. ``UPMS_PREDECESSOR_TREE`` names an export of that code (``tests/README.md``).

The rules are D4 0.86 §5.4 and T16 (a). How an operator runs an upgrade is not ratified: these tests
call the migrator directly, with no instance running.
"""
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

import psycopg

from upms import config, credentials, crypto
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_daemon, upgrade_child
from .base import DbCase, cluster
from .test_increment11e_db import RetrievalFixture

STAMP = "2026-12-01T00:00:00Z"
FORTY = tuple(range(1, 41))
PREDECESSOR = os.environ.get("UPMS_PREDECESSOR_TREE")

# Applies the pending steps, but holds inside the batch numbered argv[2] until it is killed.
_HELD_UPGRADE = """
import signal, sys
from upms.db import migrate
batches = iter(range(1, 100))
def hook(point):
    if next(batches) == int(sys.argv[2]):
        print(point, flush=True)
        signal.pause()
migrate.migrate(sys.argv[1], hook=hook)
"""

# Runs in the predecessor's own tree, with its fixture, code, key store and index. The last line
# names what it wrote; no secret is in it.
_PREDECESSOR_WRITER = """
import json, sys
from types import SimpleNamespace
from tests import base
from tests.test_increment11e_db import RetrievalFixture
from upms.db import migrate
dsns, words = json.load(sys.stdin)
base.cluster = lambda: SimpleNamespace(create_database=lambda name: None,
                                       conninfo=lambda name, user="": dsns[user])
class Writer(RetrievalFixture):
    def runTest(self):
        assert migrate.CODE_VERSION == 40
        out = {name: self.capture_text(f"The predecessor noted {word}.") for name, word in words.items()
               if name != "corrected"}
        self.build()
        self.embargo(out["restricted"])
        self.applied("correct", out["replaced"], conn=self.owner,
                     replacement=f"The predecessor noted {words['corrected']}.")
        self.finish_purge(self.drop([out["erased"]], self.owner)["deletion_id"])
        self.build()
        for name, word in words.items():
            found = self.visible_search(word)[0]["groups"]["exact"]
            assert bool(found) == (name in ("kept", "corrected")), name
            if name == "corrected":
                out[name], = found
        print(json.dumps({"root": self.root, "tenant": self.tenant, "ids": self.ids, "revisions": out}))
Writer.setUpClass()
writer = Writer()
result = writer.run()
Writer.doClassCleanups()                                     # closes the instance and keeps its files
for _, trace in result.errors + result.failures:
    print(trace.splitlines()[-1][:200], file=sys.stderr)
sys.exit(not result.wasSuccessful())
"""


def _seed(dsn, unknown_time):
    """Rows a parent schema accepts: one event with a known observed time, and optionally one without."""
    tenant, owner, scope = (new_id() for _ in range(3))
    revisions = []
    with psycopg.connect(dsn, autocommit=True) as c:
        c.execute("INSERT INTO upms_meta.tenant (tenant_id, last_position) VALUES (%s, 1)", (tenant,))
        c.execute("INSERT INTO canonical.principal (principal_id, tenant_id, commit_position, committed_at,"
                  " principal_kind, credential_hmac) VALUES (%s, %s, 1, %s, 'human', '\\x00')", (owner, tenant, STAMP))
        c.execute("INSERT INTO canonical.scope (scope_id, tenant_id, commit_position, committed_at, scope_type,"
                  " owner, config_revision, scope_key_ref) VALUES (%s, %s, 1, %s, 'personal', %s, 1, 'fixture')",
                  (scope, tenant, STAMP, owner))
        for observed, precision in ((STAMP, "exact"), *(((None, "unknown"),) if unknown_time else ())):
            revision = new_id()
            c.execute("INSERT INTO canonical.record (revision_id, logical_id, tenant_id, commit_position,"
                      " committed_at, kind, home_scope, owner, schema_version, source_classes)"
                      " VALUES (%s, %s, %s, 1, %s, 'event', %s, %s, 1, ARRAY['A'])",
                      (revision, revision, tenant, STAMP, scope, owner))
            c.execute("INSERT INTO canonical.event (revision_id, tenant_id, commit_position, committed_at, channel,"
                      " witness_principal, source_namespace, observed_at, observed_precision, payload_ref,"
                      " payload_bytes, declarations_state) VALUES (%s, %s, 1, %s, 'direct_entry', %s, 'fixture',"
                      " %s, %s, 'fixture', 0, 'not_required')", (revision, tenant, STAMP, owner, observed, precision))
            revisions.append((revision, observed is not None, precision))
        # A restriction, a tombstone and a barrier, which no interrupted or finished upgrade may drop.
        c.execute("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE tenant_id = %s", (tenant,))
        c.execute("INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position, committed_at,"
                  " unit_kind, deleted_at, request_id) VALUES (%s, %s, 1, %s, 'event', %s, %s)",
                  (tenant, new_id(), STAMP, STAMP, new_id()))
        c.execute("INSERT INTO canonical.epoch (scope_id, tenant_id, commit_position, committed_at, barrier_epoch)"
                  " VALUES (%s, %s, 1, %s, 3)", (scope, tenant, STAMP))
    return revisions


def _dump(dsn, *options):
    """The lines of pg_dump's output, without its own random marker."""
    out = subprocess.run([os.path.join(os.environ["UPMS_PG_BIN"], "pg_dump"), "-d", dsn, *options],
                         check=True, capture_output=True).stdout
    return [line for line in out.split(b"\n") if not line.startswith((b"\\restrict", b"\\unrestrict"))]


def _digest(lines):
    return hashlib.sha256(b"\n".join(lines)).hexdigest()


def _schema(dsn):
    return _digest(_dump(dsn, "--schema-only"))


def _rows(dsn):
    """Compare the predecessor's rows across the offline migration."""
    with psycopg.connect(dsn) as conn:
        empty = upgrade_child.earlier_relations(conn)
    return _digest(sorted(upgrade_child.earlier_columns(
        _dump(dsn, "--data-only", "--exclude-table=upms_migration.record", *empty))))


def _killed_inside_batch(dsn, number):
    """Run the pending steps in a process and kill it inside the open transaction of one batch."""
    child = subprocess.Popen([sys.executable, "-c", _HELD_UPGRADE, dsn, str(number)], stdout=subprocess.PIPE,
                             env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
    try:
        point = child.stdout.readline().strip()
        with psycopg.connect(dsn, autocommit=True) as c:
            others = ("SELECT state, backend_xid IS NOT NULL FROM pg_stat_activity"
                      " WHERE datname = current_database() AND pid <> pg_backend_pid()"
                      " AND backend_type = 'client backend'")
            held = c.execute(others).fetchall()
            child.kill()
            child.wait(30)
            deadline = time.monotonic() + 30
            while c.execute(others).fetchall():              # the server ends the dead client's session
                if time.monotonic() > deadline:
                    raise AssertionError("the killed upgrade's session did not end")
                time.sleep(0.01)
        return point, child.returncode, held
    finally:
        child.kill()
        child.wait(30)
        child.stdout.close()


class _PublicTurn:
    """The common last steps, mixed into a RetrievalFixture (not a test class itself)."""

    @classmethod
    def setUpClass(cls):
        DbCase.setUpClass.__func__(cls)                      # the database and its upgrade only

    def setUp(self):
        self.check_schema()                                  # before anything is served from it
        self.serve()
        super().setUp()

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "d"):
            super().tearDownClass()

    @classmethod
    def serve(cls):
        with patch.object(DbCase, "setUpClass", classmethod(lambda c: None)):
            super().setUpClass()
        # The capture adapter, configured with the embedding model kept (CaptureCase.adapter
        # re-renders the configuration without it).
        cfg = cls.cfg
        raw = config.render(tenant=cfg.tenant, data_dir=cfg.data_dir, socket=cfg.socket,
                            pg_socket_dir=cfg.pg_socket_dir, database=cfg.database, pg_bin=cfg.pg_bin,
                            owner_dir=cfg.owner_dir, service_dir=cfg.service_dir,
                            capture_adapter_principal=cls.ids["services"]["capture"],
                            embedding_model_dir=cfg.embedding_model_dir)
        cls.cfg = config.parse(raw)
        config.apply(cls.inst.committer, cls.cfg, owner=cls.ids["owner"],
                     transmitter=cls.ids["services"]["cli"], request_id=new_id())
        cls.inst.committer.label_model = None
        cls.restart()
        cls.addClassCleanup(cls.inst.close)
        cls.model_binding = cls.inst.committer.label_model

    def admitted(self):
        with psycopg.connect(self.super_dsn) as c:
            migrate.require_current(c)
        self.assertEqual(self.sql("SELECT version, state FROM upms_migration.record ORDER BY version"),
                         [(m.version, "applied") for m in migrate.MIGRATIONS])

    def serves_a_frame_less_turn(self):
        marker = f"upgradeprobe{new_id()[:10]}"
        try:
            turn = self.turn(text=f"The upgraded store keeps {marker}.", frame={})
        except psycopg.errors.NotNullViolation:
            self.fail("the upgraded store refuses a turn without an observed time")
        self.assertEqual(self.sql("SELECT observed_at, observed_precision FROM canonical.event"
                                  " WHERE revision_id = %s", (turn["revision_id"],)), [(None, "unknown")])
        self.build()
        result, _ = self.visible_search(marker)
        self.assertIn(turn["revision_id"], result["groups"]["exact"])


class FreshInstallDb(_PublicTurn, RetrievalFixture):
    """The control: the same public steps on a database that had no parent."""

    @classmethod
    def prepare_schema(cls):
        cls.report = migrate.migrate(cls.super_dsn)

    def check_schema(self):
        self.assertEqual((self.report.applied, self.report.resumed, self.report.version),
                         ([m.version for m in migrate.MIGRATIONS], [], migrate.CODE_VERSION))
        self.admitted()

    def test_a_fresh_install_serves_a_frame_less_turn(self):
        self.serves_a_frame_less_turn()


class _UpgradeMatrix(_PublicTurn):
    """One parent registry (not a test class itself)."""
    parent = ()            # registry versions the parent applied
    refused_at = None      # the version admission reports for the parent

    @classmethod
    def missing(cls):
        return sorted(m.version for m in migrate.MIGRATIONS if m.version not in cls.parent)

    @classmethod
    def write_parent(cls):
        migrate.migrate(cls.super_dsn, tuple(m for m in migrate.MIGRATIONS if m.version in cls.parent))
        cls.seeded = _seed(cls.super_dsn, unknown_time=41 in cls.parent)

    @classmethod
    def upgrade(cls):
        cls.report = migrate.migrate(cls.super_dsn)

    @classmethod
    def prepare_schema(cls):
        cls.write_parent()
        with psycopg.connect(cls.super_dsn) as c:
            try:
                migrate.require_current(c)
                cls.refusal = None
            except UpmsError as error:
                cls.refusal = error.to_dict()
        cls.before = _rows(cls.super_dsn)
        cls.upgrade()
        cls.after = _rows(cls.super_dsn)

    def upgraded(self, applied):
        self.assertEqual(self.refusal, {"error": "schema_unsupported", "schema_version": self.refused_at,
                                        "code_version": migrate.CODE_VERSION, "reason": "migration_pending"})
        self.assertEqual((self.report.applied, self.report.version), (applied, migrate.CODE_VERSION))
        self.admitted()
        self.assertEqual(self.after, self.before, "the upgrade changed a row")

    def check_schema(self):
        self.upgraded(self.missing())
        # The parent's rows survive the upgrade unchanged.
        for revision, known, precision in self.seeded:
            (observed, stored), = self.sql("SELECT observed_at, observed_precision FROM canonical.event"
                                           " WHERE revision_id = %s", (revision,))
            self.assertEqual((observed is not None, stored), (known, precision))
        # 0043's invariant holds on the upgraded schema, and 0044's index exists.
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.sql("UPDATE canonical.event SET observed_precision = 'unknown' WHERE revision_id = %s",
                     (self.seeded[0][0],))
        self.assertEqual(self.sql("SELECT indexname FROM pg_indexes WHERE indexname = 'input_manifest_excluded_gin'"),
                         [("input_manifest_excluded_gin",)])


class _Parent(_UpgradeMatrix):
    def test_parent_refused_then_upgraded_serves_a_frame_less_turn(self):
        self.serves_a_frame_less_turn()


class UpgradeFromFortyDb(_Parent, RetrievalFixture):
    parent = FORTY
    refused_at = 40


class UpgradeInterruptedAfterFortyOneDb(_Parent, RetrievalFixture):
    parent = (*FORTY, 41)
    refused_at = 41


class UpgradeFromEightATipDb(_Parent, RetrievalFixture):
    parent = (*FORTY, 41, 43)
    refused_at = 43


class UpgradeFromEightBTipDb(_Parent, RetrievalFixture):
    parent = (*FORTY, 44)
    refused_at = 40


class UpgradeFromFortyEightDb(_Parent, RetrievalFixture):
    parent = tuple(step.version for step in migrate.MIGRATIONS if step.version <= 48)
    refused_at = 48

    def check_schema(self):
        super().check_schema()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.opening"), [(0,)])


class _KilledInEachBatch(_UpgradeMatrix):
    """The upgrade from 40, killed inside the open batch of every pending step and started again."""
    parent = FORTY
    refused_at = 40

    @classmethod
    def upgrade(cls):
        cls.interruptions = []
        for step in range(len(cls.missing())):
            # The first run dies in its first batch. Each later run commits one step and dies in the next.
            clean = cls.committed(step)
            observed = _killed_inside_batch(cls.super_dsn, min(step, 1) + 1)
            with psycopg.connect(cls.super_dsn) as c:
                record = [v for v, in c.execute("SELECT version FROM upms_migration.record ORDER BY version")]
            left = _rows(cls.super_dsn) == cls.before, _schema(cls.super_dsn) == clean
            cls.interruptions.append((observed, record, *left))
            if left != (True, True):
                return                                       # check_schema reports it
        super().upgrade()

    @classmethod
    def committed(cls, step):
        """The schema after ``step`` uninterrupted steps, in a database of its own."""
        name = cluster().create_database("t_" + new_id()[:12])
        dsn = cluster().conninfo(name)
        migrate.migrate(dsn, tuple(m for m in migrate.MIGRATIONS if m.version in (*cls.parent, *cls.missing()[:step])))
        return _schema(dsn)

    def check_schema(self):
        missing = self.missing()
        parent = [m.version for m in migrate.MIGRATIONS if m.version in self.parent]
        self.assertEqual(self.interruptions, [
            ((b"migration.mid_batch", -signal.SIGKILL, [("idle in transaction", True)]),
             parent + missing[:step], True, True) for step in range(len(missing))])
        self.upgraded(missing[-1:])


class UpgradeInterruptedInsideEachBatchDb(_KilledInEachBatch, RetrievalFixture):
    def test_an_upgrade_killed_inside_each_batch_resumes_and_serves(self):
        self.serves_a_frame_less_turn()


@unittest.skipUnless(PREDECESSOR, "UPMS_PREDECESSOR_TREE is unset; an export of the schema-40 code is required")
class UpgradeOfPredecessorRecordsDb(_KilledInEachBatch, RetrievalFixture):
    """The database, payloads, keys, credentials and index of schema-40 code, opened by this code."""

    @classmethod
    def serve(cls):
        with patch.object(test_daemon.DaemonCase, "setUpClass", classmethod(lambda c: c.open_predecessor())):
            super().serve()

    @classmethod
    def write_parent(cls):
        cls.words = {name: name + new_id()[:10] for name in ("kept", "restricted", "replaced", "corrected", "erased")}
        dsns = {"": cls.super_dsn, "upms_core": cls.core_dsn, "upms_worker": cls.worker_dsn}
        done = subprocess.run([sys.executable, "-c", _PREDECESSOR_WRITER], cwd=PREDECESSOR, text=True,
                              input=json.dumps([dsns, cls.words]), capture_output=True,
                              env={**os.environ, "PYTHONPATH": os.pathsep.join((os.path.join(PREDECESSOR, "src"),
                                                                              PREDECESSOR))})
        if done.returncode:
            raise AssertionError("the predecessor did not write its records: " + done.stderr[-600:])
        cls.written = json.loads(done.stdout.splitlines()[-1])
        cls.addClassCleanup(shutil.rmtree, cls.written["root"], ignore_errors=True)

    @classmethod
    def open_predecessor(cls):
        cls.root, cls.tenant, cls.ids = (cls.written[k] for k in ("root", "tenant", "ids"))
        cls.cfg = test_daemon.make_config(cls.root, cls.tenant)
        cls.kms = crypto.LocalKeyStore(cls.cfg.key_store, create=False)
        places = credentials.CredentialPlaces(cls.cfg.owner_dir, cls.cfg.service_dir)
        cls.secret = {p: credentials.read_credential(places.path(p)) for p in places.places()}
        cls.inst = None                                      # CaptureCase.restart opens it

    def test_predecessor_records_stay_readable_through_an_interrupted_upgrade(self):
        revisions = self.written["revisions"]

        def answers():
            for name, word in self.words.items():
                with self.subTest(record=name):
                    found = self.visible_search(word)[0]["groups"]["exact"]
                    self.assertEqual(found, [revisions[name]] if name in ("kept", "corrected") else [])

        answers()                                            # from the predecessor's own index
        self.build()
        answers()
        for name in ("kept", "corrected"):
            out = self.expand(revision=revisions[name], detail="full")
            self.assertIsNone(self.envelope(out)["error"])
            self.assertIn(f"The predecessor noted {self.words[name]}.", out["content"])
        for name in ("restricted", "erased"):
            self.assertEqual(self.envelope(self.expand(revision=revisions[name]))["error"],
                             {"error": "not_found_or_unauthorized"})
        self.serves_a_frame_less_turn()


class ObservedTimeRepairDb(_UpgradeMatrix, RetrievalFixture):
    """After 0043's typed refusal, repairing the inconsistent row lets the same upgrade finish."""
    parent = (*FORTY, 41)
    refused_at = 41

    @classmethod
    def upgrade(cls):
        (revision, _, _), = [row for row in cls.seeded if row[1]]
        precision = "UPDATE canonical.event SET observed_precision = %s WHERE revision_id = %s"
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            c.execute(precision, ("unknown", revision))
            damaged = _digest(_dump(cls.super_dsn))
            try:
                migrate.migrate(cls.super_dsn)
                cls.typed = None
            except UpmsError as error:
                cls.typed = error.to_dict()
            cls.kept = _digest(_dump(cls.super_dsn)) == damaged
            c.execute(precision, ("exact", revision))
        super().upgrade()

    def check_schema(self):
        self.assertEqual(self.typed, {"error": "schema_unsupported", "reason": "observed_precision",
                                      "migration_version": 43, "constraint": "event_observed_time_precision"})
        self.assertTrue(self.kept, "the refused step left something behind")
        super().check_schema()

    def test_a_refused_43_finishes_after_the_row_is_repaired(self):
        self.serves_a_frame_less_turn()
