# UPMS 16c schema-44 role and ACL feasibility

15 December 2026 · Codex (OpenAI, AI) · Disposable PostgreSQL 16 clusters.

Both clusters used exact predecessor code `314044e5a5db183f9573f5e07badc3628a2ce63a`. The source created an ordinary verified archive, then exported a read-only logical snapshot with owners and access privileges. The destination had a fresh system identifier and used a credential-free role profile reconstructed from schema-44 migrations 0001 and 0030. PostgreSQL `pg_restore` executed the real database load in a single transaction.

- A fresh destination without the UPMS roles failed the load. The database remained without the canonical schema after rollback.
- Creating the four roles without the separately governed `pg_read_all_stats` grant to `upms_owner` allowed the database load and failed the cluster membership comparison. The grant is owned by migration 0030. The database dump did not preserve it.
- Provisioning the required membership restored all eight measured catalog fingerprints, including grantor and membership options, role attributes, relation/column/default ACLs, function and schema ownership and the policy catalog. No UPMS role gained a password. The actual `upms_core` and `upms_worker` sessions reproduced the source's three measured allow/deny results.
- Deliberately granting `upms_worker` access to `canonical.result_record` changed both the relation fingerprint and actual worker read. Revoking the test grant restored both comparisons. The additional allowance existed only in the discarded destination fixture.

This is a source-version reconstruction witness for part of gate A. The source had no deployed sealed store requiring RLS proof. The test used private sockets with the test harness's authentication, and leaves production peer identity, full database/role settings, collation and extension equivalence, access across all product entry points, and corrected-cluster storage and restart unqualified. No UPMS service, migration or production capture ran. The first run stopped at the membership mismatch. The second explicitly included that counterfactual before applying the measured grant.

Local artifacts in `.dev/wip/i16c/r14/` include `role-cut.sh` (`bf14adc280444f6978f7b058c686a78088c6724ea184e3a831d776e9ece19e7e`), final `role-cut.py` (`ca4f44fcd9cb47d18d537de4c47f76ebbb8f4534b00e3308433d8be8d1faad4e`), final `role-cut.log` (`97836bbaaeb24e51bb8a6c5727dc505156c5013807ac5f18b378c78dbea6a654`) and initial `role-cut-missing-membership.log` (`a48d4418202536a4f64bac5b10cc699659785b431b95eec2b90be10b228df385`).
