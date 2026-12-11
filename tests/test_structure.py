"""Structural checks on database roles (evidence S-1; D4 §3.1, §3.2, §4.3)."""
from __future__ import annotations

import psycopg

from .base import DbCase


class Roles(DbCase):
    def canonical_tables(self):
        return [r[0] for r in self.sql(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'canonical' ORDER BY 1")]

    def test_worker_has_no_write_on_any_canonical_table(self):
        for t in self.canonical_tables():
            for priv in ("INSERT", "UPDATE", "DELETE", "TRUNCATE"):
                with self.subTest(table=t, priv=priv):
                    self.assertFalse(self.sql(
                        "SELECT has_table_privilege('upms_worker', %s, %s)",
                        (f"canonical.{t}", priv))[0][0])

    def test_worker_insert_refused(self):
        with psycopg.connect(self.worker_dsn, autocommit=True) as c, \
                self.assertRaises(psycopg.errors.InsufficientPrivilege):
            c.execute("INSERT INTO canonical.record (revision_id) VALUES ('x')")

    def test_worker_reads_only_indexing_columns(self):
        with psycopg.connect(self.worker_dsn, autocommit=True) as c:
            c.execute("SELECT revision_id, span_no, language, byte_start FROM canonical.span")
        for query in ("SELECT sealed FROM canonical.context_frame",
                      "SELECT sealed FROM canonical.coordination",
                      "SELECT wrapped_key FROM canonical.key_inventory",
                      "SELECT * FROM canonical.idempotency",
                      "SELECT witness_principal FROM canonical.event"):
            with self.subTest(query=query), psycopg.connect(self.worker_dsn, autocommit=True) as c, \
                    self.assertRaises(psycopg.errors.InsufficientPrivilege):
                c.execute(query)

    def test_core_cannot_rewrite_session_group_history(self):
        for priv in ("UPDATE", "DELETE", "TRUNCATE"):
            self.assertFalse(self.sql("SELECT has_table_privilege('upms_core', %s, %s)",
                                      ("canonical.session_group_history", priv))[0][0])
        self.assertTrue(self.sql("SELECT has_table_privilege('upms_core', %s, 'INSERT')",
                                 ("canonical.session_group_history",))[0][0])

    def test_migration_record_read_only_for_core_and_worker(self):
        # upmsd and every worker check the schema version under their migration guard (§5.4; F-I1-03;
        # the migration and serving contract, proposal 0.1, M3); no service role changes it.
        for role in ("upms_core", "upms_worker"):
            self.assertTrue(self.sql("SELECT has_table_privilege(%s, 'upms_migration.record', 'SELECT')",
                                     (role,))[0][0])
            for priv in ("INSERT", "UPDATE", "DELETE", "TRUNCATE"):
                self.assertFalse(self.sql("SELECT has_table_privilege(%s, 'upms_migration.record', %s)",
                                          (role, priv))[0][0])
            self.assertFalse(self.sql("SELECT has_schema_privilege(%s, 'upms_migration', 'CREATE')",
                                      (role,))[0][0])
        self.assertFalse(self.sql("SELECT has_schema_privilege('upms_backup', 'upms_migration', 'USAGE')")[0][0])

    def test_backup_role_reads_no_table(self):
        for t in self.canonical_tables():
            self.assertFalse(self.sql("SELECT has_table_privilege('upms_backup', %s, 'SELECT')",
                                      (f"canonical.{t}",))[0][0])

    def test_no_plaintext_protected_columns(self):
        # Protected fields of §5.2 must not exist as plaintext columns (evidence S-5, schema part).
        protected = {("context_frame", c) for c in ("speaker", "addressees", "task_ref",
                                                    "project_ref", "files_in_use")}
        protected |= {("declaration", "mention"), ("declaration", "term"),
                      ("rendering", "edits"), ("rendering", "context_drawn_on"),
                      ("coordination", "value"), ("coordination", "purpose"),
                      ("key_registry_entry", "identifier"), ("key_registry_entry", "labels"),
                      ("control", "reason"), ("plan", "query_text")}
        cols = {(t, c) for t, c in self.sql(
            "SELECT table_name, column_name FROM information_schema.columns"
            " WHERE table_schema = 'canonical'")}
        self.assertEqual(protected & cols, set())


class SpanDisjoint(DbCase):
    def test_overlapping_spans_rejected(self):
        # The exclusion constraint alone, independent of the committer.
        with psycopg.connect(self.super_dsn, autocommit=True) as c:
            c.execute("SET session_replication_role = replica")   # skip FK triggers for this check
            c.execute("INSERT INTO upms_meta.tenant (tenant_id) VALUES ('t')")
            row = ("r1", "t", 1, "2026-11-08T00:00:00Z", "A", "en")
            c.execute("INSERT INTO canonical.span (revision_id, span_no, tenant_id, commit_position,"
                      " committed_at, byte_start, byte_end, source_class, language)"
                      " VALUES (%s, 0, %s, %s, %s, 0, 10, %s, %s)", row)
            with self.assertRaises(psycopg.errors.ExclusionViolation):
                c.execute("INSERT INTO canonical.span (revision_id, span_no, tenant_id, commit_position,"
                          " committed_at, byte_start, byte_end, source_class, language)"
                          " VALUES (%s, 1, %s, %s, %s, 5, 12, %s, %s)", row)
            c.execute("INSERT INTO canonical.span (revision_id, span_no, tenant_id, commit_position,"
                      " committed_at, byte_start, byte_end, source_class, language)"
                      " VALUES (%s, 1, %s, %s, %s, 10, 12, %s, %s)", row)


class TenantKeys(DbCase):
    """Every foreign key between canonical tables has a tenant-bound twin (F-I8-02, F-I9-03)."""

    def test_every_canonical_reference_is_tenant_bound(self):
        missing = self.sql("""
            WITH fk AS (
              SELECT c.conrelid::regclass::text AS tbl, c.confrelid::regclass::text AS ref,
                     ARRAY(SELECT a.attname::text FROM unnest(c.conkey) k
                           JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k) AS cols
              FROM pg_constraint c JOIN pg_namespace n ON n.oid = c.connamespace
              WHERE c.contype = 'f' AND n.nspname = 'canonical')
            SELECT s.tbl, s.cols, s.ref FROM fk s
            WHERE s.ref LIKE 'canonical.%%' AND cardinality(s.cols) = 1
              AND NOT EXISTS (SELECT 1 FROM fk t WHERE t.tbl = s.tbl AND t.ref = s.ref
                              AND t.cols @> s.cols AND 'tenant_id' = ANY(t.cols))""")
        self.assertEqual(missing, [])
