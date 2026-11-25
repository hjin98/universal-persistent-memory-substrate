# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 1 of 6

- Time: 2026-11-25T08:56:23+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_header_absent_from_version` | CH-1: the header rule is an embedding-version constituent | `upms/embedding.py` | `94ef553dfb2f` | `test_CH1_every_constituent_names_a_different_embedding_version` | `tests.test_increment10b.Contracts` | test_CH1_every_constituent_names_a_different_embedding_version (tests.test_increment10b.Contracts) | **killed** |
| `c10b_ignore_model_digest` | CH-2/V-30: verify the pinned model before loading | `upms/embedding.py` | `332928ca847a` | `test_CH2_model_hash_and_tokenizer_hash_are_verified_before_use` | `tests.test_increment10b.PinnedModel` | test_CH2_model_hash_and_tokenizer_hash_are_verified_before_use (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_flat_pretruncates` | V-30: group by original chunk before the cap | `upms/similarity.py` | `75eeea587dea` | `test_V30_X27_flat_groups_before_topk_and_uses_stable_ties` | `tests.test_increment10b.Contracts` | test_V30_X27_flat_groups_before_topk_and_uses_stable_ties (tests.test_increment10b.Contracts) | **killed** |
| `c10b_manifest_omits_header_inputs` | F1-man/CH-2: manifest lists the channel and heading inputs | `upms/index_jobs.py` | `1be875011345` | `test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage` | `tests.test_increment10b_db.Manifest` | test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage (tests.test_increment10b_db.Manifest) | **killed** |
| `c10b_a_publication_bypasses_reserve` | X25/W-18: reserve is checked after staging A | `upms/index_jobs.py` | `98a984d4a8f3` | `test_X25_W18_A_disk_reserve_at_begin_and_publish_preserves_old_set` | `tests.test_increment10b_db.Disk` | test_X25_W18_A_disk_reserve_at_begin_and_publish_preserves_old_set (tests.test_increment10b_db.Disk) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
