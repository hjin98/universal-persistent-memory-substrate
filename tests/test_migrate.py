"""Schema versions and migrations (D4 §5.4)."""
from __future__ import annotations

import psycopg

from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from .base import DbCase

# Every table of D4 §5.2, plus the implementation's supporting tables.
SPEC_TABLES = {
    "record", "event", "span", "context_frame", "declaration", "rendering", "coordination",
    "key_registry_entry", "processing", "input_manifest", "release", "ancestry_edge", "control",
    "scope", "permission_revision", "scope_config", "epoch", "outbox", "idempotency",
    "release_right", "deletion", "tombstone", "key_inventory", "segment", "plan",
    "restore_record", "backup_inventory", "session_group_history", "backup_config",
    "unresolved_copy",
}
SUPPORT_TABLES = {"principal", "session", "result_record",
                  "scope_key_version",   # scope-key versions (I-61), a physical detail §5.2 does not list
                  "instance_config",     # instance configuration revisions (§17; reading I-70)
                  "task_allowance",      # session task allowances (§10.10; reading I-73)
                  "session_grant",       # revision history (§4.4, §14.1)
                  "coordination_action", # attributed close and supersession attempts (§12.1)
                  "e1_pruning_incident", # a detected false-negative prune (§9.3; reading I-90)
                  "checkpoint_reference",  # authored citation identities (§12.6)
                  "restore_continuity",     # step 2's attestation can precede the restore record
                  "retrieval_escalation",   # logged request, approval and consumption (§10.6)
                  "deletion_unit",         # bounded work and custody for a deletion barrier
                  "index_rotation",        # durable, resumable E1/E2 rebuild intent (§9.6)
                  "opening", "secondary_binding"}               # a long replacement that waits to open (§8.2, Amendment 18)
A_SERVING_TABLES = {"a_body", "a_ready", "a_rebuild", "a_rewrite", "a_unprocessed", "a_label", "a_cleanup"}
NEXT = migrate.CODE_VERSION + 1     # a version no real migration uses


class AppliedSchema(DbCase):
    def test_version_and_tables(self):
        with psycopg.connect(self.super_dsn) as c:
            self.assertEqual(migrate.current_version(c), migrate.CODE_VERSION)
            migrate.require_current(c)
        tables = {r[0] for r in self.sql(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'canonical'")}
        self.assertEqual(tables, SPEC_TABLES | SUPPORT_TABLES)
        self.assertEqual(self.sql("SELECT to_regclass('upms_meta.replica_resync') IS NOT NULL"), [(True,)])
        self.assertEqual(self.sql("SELECT to_regclass('serving.index_retry') IS NOT NULL,"
                                  " has_table_privilege('upms_worker', 'serving.index_retry', 'SELECT')"),
                         [(True, False)])

    def test_A_private_staging_and_core_owned_publication(self):
        names = self.sql("SELECT tablename FROM pg_tables WHERE schemaname = 'serving' AND tablename LIKE %s",
                         ("a_%",))
        self.assertEqual({name for name, in names}, A_SERVING_TABLES)
        for table in A_SERVING_TABLES - {"a_body"}:
            self.assertEqual(self.sql("SELECT has_table_privilege('upms_worker', %s, 'INSERT')",
                                      (f"serving.{table}",)), [(False,)])
        self.assertEqual(self.sql("SELECT has_table_privilege('upms_worker', 'serving.a_body', 'INSERT')"), [(True,)])
        self.assertEqual(self.sql("SELECT has_table_privilege('upms_worker', 'serving.a_body', 'UPDATE')"), [(False,)])

    def test_deletion_metadata_is_core_private_and_ingestion_has_no_content_hash(self):
        for column in ("deletion_binding", "deletion_receipt", "related_revisions"):
            self.assertEqual(self.sql(
                "SELECT has_column_privilege('upms_worker', 'canonical.result_record', %s, 'SELECT')", (column,)),
                [(False,)])
        self.assertEqual(self.sql(
            "SELECT data_type FROM information_schema.columns WHERE table_schema = 'canonical'"
            " AND table_name = 'tombstone' AND column_name = 'ingestion_identity'"), [("bytea",)])
        self.assertEqual(self.sql(
            "SELECT has_column_privilege('upms_worker', 'canonical.tombstone', 'ingestion_identity', 'SELECT')"),
            [(False,)])
        self.assertEqual(self.sql(
            "SELECT has_table_privilege('upms_worker', 'canonical.checkpoint_reference', 'SELECT')"), [(False,)])

    def test_lifecycle_stage_is_local_and_core_private(self):
        self.assertEqual(self.sql("SELECT to_regclass('upms_meta.lifecycle_stage')::text"),
                         [("upms_meta.lifecycle_stage",)])
        self.assertEqual(self.sql("SELECT has_table_privilege('upms_worker', 'upms_meta.lifecycle_stage', 'SELECT')"),
                         [(False,)])

    def test_lifecycle_controls_are_append_only(self):
        for privilege in ("UPDATE", "DELETE"):
            self.assertEqual(self.sql("SELECT has_table_privilege('upms_core', 'canonical.control', %s)",
                                      (privilege,)), [(False,)])

    def test_overview_support_table_is_core_private(self):
        self.assertEqual(self.sql("SELECT to_regclass('serving.hub_change')::text"), [("serving.hub_change",)])
        self.assertEqual(self.sql("SELECT has_table_privilege('upms_worker', 'serving.hub_change', 'SELECT')"),
                         [(False,)])

    def test_rerun_is_noop(self):
        report = migrate.migrate(self.super_dsn)
        self.assertEqual(report.applied, [])
        self.assertEqual(report.version, migrate.CODE_VERSION)

    def test_every_canonical_table_has_commit_columns(self):
        rows = self.sql(
            "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
            " WHERE n.nspname = 'canonical' AND c.relkind = 'r' AND NOT EXISTS ("
            "  SELECT 1 FROM information_schema.columns k WHERE k.table_schema = 'canonical'"
            "   AND k.table_name = c.relname AND k.column_name = 'commit_position')")
        self.assertEqual(rows, [])

    def test_no_migration_narrows_the_control_kinds_an_earlier_one_allowed(self):
        # A migration that rewrites the CHECK restates the whole list; a kind dropped there
        # would make an earlier feature's controls uncommittable.
        import glob, os, re
        listed = set()
        for f in glob.glob(os.path.join(os.path.dirname(migrate.__file__), "migrations", "*.sql")):
            for block in re.findall(r"control_kind IN\s*\(([^)]*)\)", open(f).read()):
                listed |= set(re.findall(r"'([a-z_]+)'", block))
        self.assertIn("backup_config", listed)
        definition = self.sql("SELECT pg_get_constraintdef(oid) FROM pg_constraint"
                              " WHERE conname = 'control_control_kind_check'")[0][0]
        self.assertEqual({k for k in listed if f"'{k}'" not in definition}, set())


class UnknownVersion(DbCase):
    def test_newer_version_rejected(self):
        self.sql("INSERT INTO upms_migration.record (version, name, digest, state)"
                 " VALUES (99, 'future', 'x', 'applied')")
        try:
            with psycopg.connect(self.super_dsn) as c, self.assertRaises(UpmsError) as e:
                migrate.current_version(c)
            self.assertEqual(e.exception.code, "schema_unsupported")
            with self.assertRaises(UpmsError):
                migrate.migrate(self.super_dsn)
        finally:
            self.sql("DELETE FROM upms_migration.record WHERE version = 99")

    def test_changed_definition_rejected(self):
        self.sql("UPDATE upms_migration.record SET digest = 'tampered' WHERE version = 1")
        with psycopg.connect(self.super_dsn) as c, self.assertRaises(UpmsError) as e:
            migrate.current_version(c)
        self.assertEqual(e.exception.fields.get("reason"), "migration_definition_changed")


class Pending(DbCase):
    migrate_on_setup = False

    def test_unmigrated_database_refused(self):
        with psycopg.connect(self.super_dsn) as c, self.assertRaises(UpmsError) as e:
            migrate.require_current(c)
        self.assertEqual(e.exception.fields.get("reason"), "migration_pending")


class RegistryGap(DbCase):
    migrate_on_setup = False

    def test_F_S16CM_01_a_later_step_without_earlier_ones_is_refused_until_migrated(self):
        # 16c-8b's registry ended ... 40, 44; 16c-8a's 41 and 43 joined it only at the merge.
        parent = tuple(m for m in migrate.MIGRATIONS if m.version not in (41, 43))
        self.assertEqual(migrate.migrate(self.super_dsn, parent).version, migrate.CODE_VERSION)
        with psycopg.connect(self.super_dsn) as c, self.assertRaises(UpmsError) as e:
            migrate.require_current(c)
        self.assertEqual(e.exception.to_dict(), {
            "error": "schema_unsupported", "schema_version": 40,
            "code_version": migrate.CODE_VERSION, "reason": "migration_pending"})
        self.assertEqual(self.sql("SELECT is_nullable FROM information_schema.columns WHERE table_schema"
                                  " = 'canonical' AND table_name = 'event' AND column_name = 'observed_at'"),
                         [("NO",)])
        report = migrate.migrate(self.super_dsn)
        self.assertEqual((report.applied, report.version), ([41, 43], migrate.CODE_VERSION))
        with psycopg.connect(self.super_dsn) as c:
            migrate.require_current(c)
        # The upgraded schema takes an event whose observed time is unknown, and only consistently.
        tenant, owner, scope = (new_id() for _ in range(3))
        stamp = "2026-12-01T00:00:00Z"
        self.sql("INSERT INTO upms_meta.tenant (tenant_id, last_position) VALUES (%s, 1)", (tenant,))
        self.sql("INSERT INTO canonical.principal (principal_id, tenant_id, commit_position, committed_at,"
                 " principal_kind, credential_hmac) VALUES (%s, %s, 1, %s, 'human', '\\x00')", (owner, tenant, stamp))
        self.sql("INSERT INTO canonical.scope (scope_id, tenant_id, commit_position, committed_at, scope_type,"
                 " owner, config_revision, scope_key_ref) VALUES (%s, %s, 1, %s, 'personal', %s, 1, 'fixture')",
                 (scope, tenant, stamp, owner))
        for observed, precision in ((None, "unknown"), (stamp, "unknown")):
            revision = new_id()
            self.sql("INSERT INTO canonical.record (revision_id, logical_id, tenant_id, commit_position,"
                     " committed_at, kind, home_scope, owner, schema_version, source_classes)"
                     " VALUES (%s, %s, %s, 1, %s, 'event', %s, %s, 1, ARRAY['A'])",
                     (revision, revision, tenant, stamp, scope, owner))
            insert = ("INSERT INTO canonical.event (revision_id, tenant_id, commit_position, committed_at, channel,"
                      " witness_principal, source_namespace, observed_at, observed_precision, payload_ref,"
                      " payload_bytes, declarations_state) VALUES (%s, %s, 1, %s, 'direct_entry', %s, 'fixture',"
                      " %s, %s, 'fixture', 0, 'not_required')")
            values = (revision, tenant, stamp, owner, observed, precision)
            if observed is None:
                self.sql(insert, values)
            else:
                with self.assertRaises(psycopg.errors.CheckViolation):
                    self.sql(insert, values)


class _Interrupt(Exception):
    pass


class BatchedResume(DbCase):
    """A batched migration interrupted between batches resumes from its cursor."""

    def test_resume(self):
        self.sql("CREATE TABLE public.src (n int)")
        self.sql("CREATE TABLE public.dst (n int PRIMARY KEY)")
        self.sql("INSERT INTO public.src SELECT generate_series(1, 10)")
        calls = {"n": 0, "fail_at": 3}

        def batch(conn, cursor):
            start = cursor or 0
            calls["n"] += 1
            if calls["n"] == calls["fail_at"]:
                raise _Interrupt()
            conn.execute("INSERT INTO public.dst SELECT n FROM public.src WHERE n > %s AND n <= %s",
                         (start, start + 3))
            return None if start + 3 >= 10 else start + 3

        steps = migrate.MIGRATIONS + (
            migrate.Migration(NEXT, "copy", "batched", batch=batch, batch_identity="copy-v1"),)
        with self.assertRaises(_Interrupt):
            migrate.migrate(self.super_dsn, steps)
        state = self.sql("SELECT state, cursor FROM upms_migration.record WHERE version = %s", (NEXT,))
        self.assertEqual(state, [("running", 6)])
        calls["fail_at"] = -1
        report = migrate.migrate(self.super_dsn, steps)
        self.assertEqual(report.resumed, [NEXT])
        self.assertEqual(self.sql("SELECT count(*), min(n), max(n) FROM public.dst"), [(10, 1, 10)])
        self.assertEqual(self.sql("SELECT state FROM upms_migration.record WHERE version = %s", (NEXT,)),
                         [("applied",)])
        self.sql("DELETE FROM upms_migration.record WHERE version = %s", (NEXT,))


class DdlAtomic(DbCase):
    """A DDL step that fails part-way applies nothing and records nothing."""

    def test_rolls_back(self):
        class Bad(migrate.Migration):
            def definition(self):
                return b"CREATE TABLE public.half (n int); SELECT 1/0;"

        steps = migrate.MIGRATIONS + (Bad(NEXT, "bad", "ddl"),)
        with self.assertRaises(psycopg.errors.DivisionByZero):
            migrate.migrate(self.super_dsn, steps)
        self.assertEqual(self.sql("SELECT to_regclass('public.half')"), [(None,)])
        self.assertEqual(self.sql("SELECT count(*) FROM upms_migration.record WHERE version = %s", (NEXT,)), [(0,)])


class HubCustodyUpgrade(DbCase):
    migrate_on_setup = False

    def test_F16C7_01_upgrade_rewrites_catalogue_with_legacy_hub_samples(self):
        migrate.migrate(self.super_dsn, tuple(m for m in migrate.MIGRATIONS if m.version < 40))
        self.sql("INSERT INTO serving.hub_line VALUES "
                 "('test','scope','line',1,decode('00','hex'),decode('01','hex'))")
        self.sql("ANALYZE serving.hub_line")
        query = ("SELECT a.attstattarget, EXISTS (SELECT 1 FROM pg_statistic s"
                 " WHERE (s.starelid,s.staattnum)=(a.attrelid,a.attnum)) FROM pg_attribute a"
                 " WHERE a.attrelid='serving.hub_line'::regclass AND a.attname='sealed'")
        self.assertEqual(self.sql(query), [(-1, True)])
        old = self.sql("SELECT pg_relation_filenode('pg_statistic')")
        migrate.migrate(self.super_dsn)
        self.assertEqual(self.sql(query), [(0, False)])
        self.assertNotEqual(self.sql("SELECT pg_relation_filenode('pg_statistic')"), old)
        self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_line"), [(0,)])


class ObservedTimeUpgrade(DbCase):
    migrate_on_setup = False

    def test_R2_03_0043_refuses_inconsistent_observation_and_keeps_version_41(self):
        migrate.migrate(self.super_dsn, tuple(m for m in migrate.MIGRATIONS if m.version <= 41))
        tenant, owner, scope, revision = (new_id() for _ in range(4))
        stamp = "2026-12-01T00:00:00Z"
        self.sql("INSERT INTO upms_meta.tenant (tenant_id, last_position) VALUES (%s, 1)", (tenant,))
        self.sql("INSERT INTO canonical.principal (principal_id, tenant_id, commit_position, committed_at,"
                 " principal_kind, credential_hmac) VALUES (%s, %s, 1, %s, 'human', '\\x00')", (owner, tenant, stamp))
        self.sql("INSERT INTO canonical.scope (scope_id, tenant_id, commit_position, committed_at, scope_type,"
                 " owner, config_revision, scope_key_ref) VALUES (%s, %s, 1, %s, 'personal', %s, 1, 'fixture')",
                 (scope, tenant, stamp, owner))
        self.sql("INSERT INTO canonical.record (revision_id, logical_id, tenant_id, commit_position, committed_at,"
                 " kind, home_scope, owner, schema_version, source_classes)"
                 " VALUES (%s, %s, %s, 1, %s, 'event', %s, %s, 1, ARRAY['A'])",
                 (revision, revision, tenant, stamp, scope, owner))
        self.sql("INSERT INTO canonical.event (revision_id, tenant_id, commit_position, committed_at, channel,"
                 " witness_principal, source_namespace, observed_at, observed_precision, payload_ref,"
                 " payload_bytes, declarations_state) VALUES (%s, %s, 1, %s, 'direct_entry', %s, 'fixture',"
                 " %s, 'unknown', 'fixture', 0, 'not_required')", (revision, tenant, stamp, owner, stamp))
        query = "SELECT to_jsonb(e) FROM canonical.event e WHERE revision_id = %s"
        original = self.sql(query, (revision,))
        self.assertEqual(len(original), 1)
        with self.assertRaises(UpmsError) as refused:
            migrate.migrate(self.super_dsn)
        self.assertEqual(refused.exception.to_dict(), {
            "error": "schema_unsupported", "reason": "observed_precision", "migration_version": 43,
            "constraint": "event_observed_time_precision",
        })
        with psycopg.connect(self.super_dsn) as conn:
            self.assertEqual(migrate.current_version(conn), 41)
        self.assertEqual(self.sql(query, (revision,)), original)
        self.assertEqual(self.sql("SELECT version FROM upms_migration.record WHERE version = 43"), [])
        self.assertEqual(self.sql("SELECT conname FROM pg_constraint WHERE conrelid = 'canonical.event'::regclass"
                                  " AND conname = 'event_observed_time_precision'"), [])
