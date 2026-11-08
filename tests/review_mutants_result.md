# Review-repair mutant run

- Time: 2026-11-08T10:37:52+00:00
- Runner: `tests/review_mutants.py` (definitions there)
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `5f7018ea29a008548307782675e7449e703707f3bed8aef7d9e93965a41d365b`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport TCP 127.0.0.1
- Control run: passed, 138 tests

| Mutant | Finding | File | Edits digest | Intended test | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| `i3_02_existing_not_synced` | F-I3-02 | `upms/objectstore.py` | `95b5117eb647` | `test_retry_after_fsync_failure_synchronizes_the_object` | test_i4_04_retry_establishes_durability_not_just_readability (tests.test_capture.CaptureRepairs); test_retry_after_fsync_failure_synchronizes_the_object (tests.test_objectstore.Store) | **killed** |
| `i3_02_write_in_place` | F-I3-02 | `upms/objectstore.py` | `590234fd164b` | `test_interrupted_write_does_not_poison_the_name` | test_interrupted_write_does_not_poison_the_name (tests.test_objectstore.Store); test_put_if_absent (tests.test_objectstore.Store); test_retry_after_fsync_failure_synchronizes_the_object (tests.test_objectstore.Store) | **killed** |
| `i3_03_no_runs_in_sentence` | F-I3-03 | `upms/lang.py` | `34f8aabae471` | `test_language_run_inside_one_sentence`, `test_evaluation_set` | test_evaluation_set (tests.test_lang.Tags); test_language_run_inside_one_sentence (tests.test_lang.Tags); test_tagged_pilot_languages_are_confident (tests.test_lang.Tags) | **killed** |
| `i3_04_no_publication_check` | F-I3-04 | `upms/capture.py` | `9b45efb83791` | `test_f04_replay_completes_an_unpublished_payload` | test_f04_replay_completes_an_unpublished_payload (tests.test_capture.CaptureRepairs); test_f04_unrecoverable_payload_is_not_acknowledged (tests.test_capture.CaptureRepairs); test_i4_03_full_quota_replay_still_publishes (tests.test_capture.CaptureRepairs); test_i4_04_retry_establishes_durability_not_just_readability (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_05_unkeyed_content_digest` | F-I3-05 | `upms/capture.py` | `8b78a1feeec8` | `test_f05_no_plaintext_digest_is_stored` | test_f05_no_plaintext_digest_is_stored (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_06_owner_only_capture` | F-I3-06 | `upms/capture.py` | `c1f8dba8e292` | `test_f06_revoked_write_refuses_direct_entry` | test_f06_revoked_write_refuses_direct_entry (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_06_owner_only_permissions` | F-I3-06 | `upms/logged.py` | `e97167a7502a` | `test_i3_06_revoked_manage_refuses_a_permission_revision` | test_i3_06_revoked_manage_refuses_a_permission_revision (tests.test_logged.Logged) | **killed** |
| `i3_07_existence_only` | F-I3-07 | `upms/capture.py` | `1e0decdd159a` | `test_f07_unreadable_referents_are_refused` | test_f07_unreadable_referents_are_refused (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_08_unknown_state_allows` | F-I3-08 | `upms/authz.py` | `9e388e6b70ff` | `test_unknown_permission_state_denies_before_entitlement` | test_unknown_permission_state_denies_before_entitlement (tests.test_authz.Authz) | **killed** |
| `i3_08_services_are_other` | F-I3-08 | `upms/authz.py` | `e1af9bcaf304` | `test_other_means_tenant_humans_not_services` | test_other_means_tenant_humans_not_services (tests.test_authz.Authz) | **killed** |
| `i3_09_target_scope_only` | F-I3-09 | `upms/committer.py` | `6ce4f0fbcb44` | `test_f09_refusal_for_an_absent_scope_is_stored` | test_f09_refusal_for_an_absent_scope_is_stored (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_10_quota_first` | F-I3-10 | `upms/capture.py` | `b0c92962a90a` | `test_f10_duplicate_delivery_at_full_quota` | test_f10_duplicate_delivery_at_full_quota (tests.test_capture.CaptureRepairs) | **killed** |
| `i3_11_old_fallback_group` | F-I3-11 | `upms/sessions.py` | `981ebfa59c59` | `test_per_session_resume_and_fork` | test_per_session_resume_and_fork (tests.test_sessions.Sessions) | **killed** |
| `i3_12_owner_any_tenant` | F-I3-12 | `upms/sessions.py` | `d6a21fd9c1fc` | `test_other_tenants_owner_is_refused` | test_other_tenants_owner_is_refused (tests.test_sessions.TenantBinding) | **killed** |
| `i3_13_tag_before_manifest` | F-I3-13 | `upms/capture.py` | `7dcf852b96ae` | `test_f13_manifest_commits_before_the_processor_runs` | test_f13_manifest_commits_before_the_processor_runs (tests.test_capture.CaptureRepairs) | **killed** |
| `i4_01_no_reservation` | F-I4-01 | `upms/committer.py` | `3fb9053fb4d5` | `test_i4_01_other_operation_cannot_take_a_pending_identity` | test_i4_01_other_operation_cannot_take_a_pending_identity (tests.test_logged.Logged); test_i4_02_uncertain_local_append_then_retry (tests.test_logged.Logged); test_log_first_then_canonical_then_decision (tests.test_logged.Logged); test_offsite_outage_is_pending_then_completes (tests.test_logged.Logged) | **killed** |
| `i4_02_no_reload` | F-I4-02 | `upms/recovery_log.py` | `7388027b5414` | `test_i4_02_uncertain_local_append_then_retry` | test_i4_02_uncertain_local_append_then_retry (tests.test_logged.Logged); test_log_first_then_canonical_then_decision (tests.test_logged.Logged); test_offsite_outage_is_pending_then_completes (tests.test_logged.Logged) | **killed** |
| `i4_03_refusal_skips_publication` | F-I4-03 | `upms/capture.py` | `e78a0f6078c0` | `test_i4_03_full_quota_replay_still_publishes` | test_i4_03_full_quota_replay_still_publishes (tests.test_capture.CaptureRepairs) | **killed** |
| `i4_04_readable_is_enough` | F-I4-04 | `upms/capture.py` | `f7c2d0d5248d` | `test_i4_04_retry_establishes_durability_not_just_readability` | test_i4_04_retry_establishes_durability_not_just_readability (tests.test_capture.CaptureRepairs) | **killed** |
| `i4_05_any_principals_session` | F-I4-05 | `upms/authz.py` | `61771d7fa2e4` | `test_another_principals_session_grants_nothing` | test_another_principals_session_grants_nothing (tests.test_release.TenantBinding) | **killed** |
| `i4_06_epochs_any_tenant` | F-I4-06 | `upms/release.py` | `8901639156fb` | `test_rights_cannot_name_another_tenants_scope` | test_rights_cannot_name_another_tenants_scope (tests.test_release.TenantBinding) | **killed** |
| `i4_07_no_clause_rule` | F-I4-07 | `upms/lang.py` | `6fae60627d18` | `test_evaluation_set` | test_evaluation_set (tests.test_lang.Tags); test_tagged_pilot_languages_are_confident (tests.test_lang.Tags) | **killed** |
| `i4_08_receipt_unhandled` | F-I4-08 | `upms/capture.py` | `554e0bec2754` | `test_i4_08_replay_with_deleted_result_content_returns_the_receipt` | test_i4_08_replay_with_deleted_result_content_returns_the_receipt (tests.test_capture.CaptureRepairs) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
