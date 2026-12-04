# Increment 16c-5 round one mutation results

GPT-6.2 Sol (OpenAI) ran the round-one High mutants on disposable source copies.
Control source SHA-256 `f108fda7972efbf2bde6a7c9c90dd8908798f6aecd9a4ac07547717539cbdcb1`.

| Mutant | Claim | Mutated file | File SHA-256 prefix | Intended test | Outcome |
| --- | --- | --- | --- | --- | --- |
| c16c5_r1_keep_staged_bytes | F-01: rewrite the lifecycle stage heap and TOAST | upms/db/migrations/0032_physical_custody.sql | 5ff766851dc6ed59 | test_F01_base_custody_stage_statistics_and_idle_writer | killed |
| c16c5_r1_keep_statistics | F-01: clear stored statistics in every mode | upms/db/migrations/0032_physical_custody.sql | 80527f1be9d9faee | test_F01_migration_discards_existing_statistics_in_all_modes | killed |
| c16c5_r1_ignore_idle_xid | F-01: an idle writer prevents the rewrite proof | upms/db/migrations/0032_physical_custody.sql | 4ce3510cba748574 | test_F01_base_custody_stage_statistics_and_idle_writer | killed |
| c16c5_r1_restore_old_exclusion_proof | F-01: an old archive cannot reinstate obsolete exclusion proof | upms/restore.py | 3c3d56689bffad3f | test_F01_old_archive_does_not_restore_an_incomplete_exclusion_proof | killed |
| c16c5_r1_fresh_catalogue_inherits_legacy_guard | F-01: fresh schemas need no legacy-catalogue cleanup | upms/db/migrate.py | 63ebf7733bb639c0 | test_F01_fresh_schema_has_no_legacy_catalogue_to_rewrite | killed |
| c16c5_r1_unbounded_retirement | F-02: inspect one bounded page of pending keys | upms/keys.py | 4a5914246d938b4d | test_F02_archived_keys_do_not_repeat_per_unit_custody_queries | killed |
| c16c5_r1_plan_retirement_under_commit_lock | F-02: retained keys do not require the commit lock | upms/purge.py | e9901abd2bf10006 | test_F02_archived_keys_do_not_repeat_per_unit_custody_queries | killed |
| c16c5_r1_sync_each_missing_payload | F-02: one cleanup batch synchronizes a shared directory once | upms/purge.py | aef6080a8b9bf9c0 | test_F02_archived_keys_do_not_repeat_per_unit_custody_queries | killed |
| c16c5_r1_duplicate_outage_parts | F-03: a retry reuses an operation's one set of parts | upms/recovery_log.py | 414faeb9cefc661f | test_F03_outage_does_not_duplicate_due_parts | killed |
| c16c5_r1_unstable_due_request | F-03: the scheduled operation keeps its identity during outage | upms/purge.py | dae0d1d5e14ff993 | test_F03_inline_due_operation_reuses_the_request | killed |

10/10 mutants failed their intended tests.
