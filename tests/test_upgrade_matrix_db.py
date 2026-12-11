"""The admission and upgrade matrix at the merged 16c tip (Sol's re-review, run list item 1).

Each class builds its database with the registry one branch tip or interrupted upgrade left behind,
seeds an event that parent schema accepts, and checks that ``upmsd``'s admission check refuses the
database. It then upgrades with the merged registry and serves a real adapter turn through MCP. The
turn has no context frame, so its observed time is unknown. The parents are:

- every step up to 40, before 16c-8a and 16c-8b;
- stopped after 41 (an upgrade interrupted between 16c-8a's two steps);
- 16c-8a's tip (41 and 43, without 44);
- 16c-8b's tip (44, without 41 and 43; F-S16CM-01).
"""
import psycopg

from upms import config
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from .base import DbCase
from .test_increment11e_db import RetrievalFixture

STAMP = "2026-12-01T00:00:00Z"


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
    return revisions


class _UpgradeMatrix:
    """Mixed into a RetrievalFixture per parent registry (not a test class itself)."""
    parent = ()            # registry versions the parent applied
    refused_at = None      # the version admission reports for the parent

    @classmethod
    def setUpClass(cls):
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

    @classmethod
    def prepare_schema(cls):
        steps = tuple(m for m in migrate.MIGRATIONS if m.version in cls.parent)
        migrate.migrate(cls.super_dsn, steps)
        with psycopg.connect(cls.super_dsn) as c:
            try:
                migrate.require_current(c)
                cls.refusal = None
            except UpmsError as error:
                cls.refusal = error.to_dict()
        cls.seeded = _seed(cls.super_dsn, unknown_time=41 in cls.parent)
        cls.report = migrate.migrate(cls.super_dsn)

    def test_parent_refused_then_upgraded_serves_a_frame_less_turn(self):
        self.assertEqual(self.refusal, {"error": "schema_unsupported", "schema_version": self.refused_at,
                                        "code_version": migrate.CODE_VERSION, "reason": "migration_pending"})
        missing = sorted(m.version for m in migrate.MIGRATIONS if m.version not in self.parent)
        self.assertEqual((self.report.applied, self.report.version), (missing, migrate.CODE_VERSION))
        with psycopg.connect(self.super_dsn) as c:
            migrate.require_current(c)
        self.assertEqual(self.sql("SELECT version, state FROM upms_migration.record ORDER BY version"),
                         [(m.version, "applied") for m in migrate.MIGRATIONS])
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
        # The first public turn after the upgrade has no context frame: its time is unknown.
        marker = f"upgradeprobe{new_id()[:10]}"
        turn = self.turn(text=f"The upgraded store keeps {marker}.", frame={})
        self.assertEqual(self.sql("SELECT observed_at, observed_precision FROM canonical.event"
                                  " WHERE revision_id = %s", (turn["revision_id"],)), [(None, "unknown")])
        self.build()
        result, _ = self.visible_search(marker)
        self.assertIn(turn["revision_id"], result["groups"]["exact"])


class UpgradeFromFortyDb(_UpgradeMatrix, RetrievalFixture):
    parent = tuple(range(1, 41))
    refused_at = 40


class UpgradeInterruptedAfterFortyOneDb(_UpgradeMatrix, RetrievalFixture):
    parent = (*range(1, 41), 41)
    refused_at = 41


class UpgradeFromEightATipDb(_UpgradeMatrix, RetrievalFixture):
    parent = (*range(1, 41), 41, 43)
    refused_at = 43


class UpgradeFromEightBTipDb(_UpgradeMatrix, RetrievalFixture):
    parent = (*range(1, 41), 44)
    refused_at = 40


class ObservedTimeRepairDb(DbCase):
    """After 0043's typed refusal, repairing the inconsistent row lets the same upgrade finish."""

    @classmethod
    def prepare_schema(cls):
        migrate.migrate(cls.super_dsn, tuple(m for m in migrate.MIGRATIONS if m.version <= 41))
        revision = _seed(cls.super_dsn, unknown_time=False)[0][0]
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            c.execute("UPDATE canonical.event SET observed_precision = 'unknown' WHERE revision_id = %s", (revision,))
        try:
            migrate.migrate(cls.super_dsn)
            cls.refusal = None
        except UpmsError as error:
            cls.refusal = error.to_dict()
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            c.execute("UPDATE canonical.event SET observed_precision = 'exact' WHERE revision_id = %s", (revision,))
        cls.report = migrate.migrate(cls.super_dsn)

    def test_refusal_then_repaired_upgrade_admits(self):
        self.assertEqual(self.refusal, {"error": "schema_unsupported", "reason": "observed_precision",
                                        "migration_version": 43, "constraint": "event_observed_time_precision"})
        self.assertEqual(self.report.applied, [43, 44, 45])
        with psycopg.connect(self.super_dsn) as c:
            migrate.require_current(c)
