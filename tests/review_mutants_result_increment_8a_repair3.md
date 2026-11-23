# Review-repair mutant run

- Time: 2026-11-23T02:53:41+00:00
- Runner: `tests/review_mutants.py` (definitions there)
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `2ad002fe81ca412c567e67d1f8f4b8dab3e14a75cc0b96bbb2806cd8f9faf1e4`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport TCP 127.0.0.1
- Control run: passed, 369 tests

| Mutant | Finding | File | Edits digest | Intended test | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| `c8a_peer_uid_ignored` | I-71 peer credentials; §3.2 | `upms/daemon.py` | `958c15eedb55` | `test_another_user_is_refused_before_anything_is_read` | test_another_user_is_refused_before_anything_is_read (tests.test_daemon.Peers) | **killed** |
| `c8a_owner_kind_unchecked` | I-71 hello: the owner is the human user | `upms/daemon.py` | `5d5827c3b962` | `test_every_wrong_pairing_is_unauthenticated_and_nothing_else` | test_every_wrong_pairing_is_unauthenticated_and_nothing_else (tests.test_daemon.Hello) | **killed** |
| `c8a_transmitter_kind_unchecked` | I-71 hello: the transmitter is cli or mcp | `upms/daemon.py` | `8f01bb1fe9c3` | `test_every_wrong_pairing_is_unauthenticated_and_nothing_else` | test_every_wrong_pairing_is_unauthenticated_and_nothing_else (tests.test_daemon.Hello) | **killed** |
| `c8a_transmitter_gate_open` | I-71 each operation through its transmitter | `upms/daemon.py` | `9761dd2b490b` | `test_each_operation_is_served_only_through_its_transmitter` | test_each_operation_is_served_only_through_its_transmitter (tests.test_daemon.Operations) | **killed** |
| `c8a_pending_served` | I-70 serve only under the newest revision | `upms/daemon.py` | `e1f57244a5e3` | `test_only_ping_and_config_apply_are_served_until_the_file_is_applied` | test_only_ping_and_config_apply_are_served_until_the_file_is_applied (tests.test_daemon.PendingConfiguration) | **killed** |
| `c8a_applied_ignores_digest` | I-70 the newest revision's digest | `upms/daemon.py` | `3595cfd1c46d` | `test_a_file_other_than_the_newest_revision_is_pending` | test_a_file_other_than_the_newest_revision_is_pending (tests.test_daemon.PendingConfiguration) | **killed** |
| `c8a_failed_hello_continues` | I-71 a failed hello closes the connection | `upms/daemon.py` | `3c3610fbd207` | `test_a_failed_hello_writes_only_unauthenticated_and_closes` | test_a_failed_hello_writes_only_unauthenticated_and_closes (tests.test_daemon.Hello) | **killed** |
| `c8a_session_reopened` | I-71 one session per connection | `upms/daemon.py` | `31b39da3c408` | `test_a_session_opens_once_per_connection_in_the_conservative_group` | test_a_session_opens_once_per_connection_in_the_conservative_group (tests.test_daemon.Operations) | **killed** |
| `c8a_token_principal_unchecked` | I-69 a token's principal | `upms/tokens.py` | `380e90eaf73c` | `test_every_refusal_is_the_same_content_free_code` | test_every_refusal_is_the_same_content_free_code (tests.test_daemon.Tokens) | **killed** |
| `c8a_token_age_unchecked` | I-69 24 h | `upms/tokens.py` | `745abbd7563f` | `test_every_refusal_is_the_same_content_free_code` | test_every_refusal_is_the_same_content_free_code (tests.test_daemon.Tokens) | **killed** |
| `c8a_token_kind_unbound` | I-69 the token's kind | `upms/tokens.py` | `ce9f9ee91614` | `test_every_refusal_is_the_same_content_free_code` | test_every_refusal_is_the_same_content_free_code (tests.test_daemon.Tokens) | **killed** |
| `c8a_config_unknown_accepted` | I-70 an invalid file stops the start | `upms/config.py` | `76e94a1c1730` | `test_every_invalid_file_is_refused_with_the_field_named` | test_every_invalid_file_is_refused_with_the_field_named (tests.test_daemon.Configuration) | **killed** |
| `c8a_path_alphabet_open` | F-I8A-01 no path carries PostgreSQL options | `upms/config.py` | `02fd0d52a694` | `test_every_invalid_file_is_refused_with_the_field_named` | test_every_invalid_file_is_refused_with_the_field_named (tests.test_daemon.Configuration) | **killed** |
| `c8a_apply_digest_unchecked` | F-I8A-02 apply only the file the owner supplied | `upms/daemon.py` | `19fc247efe89` | `test_applying_a_file_other_than_the_loaded_one_is_refused` | test_applying_a_file_other_than_the_loaded_one_is_refused (tests.test_daemon.PendingConfiguration) | **killed** |
| `c8a_bootstrap_without_revision` | F-I8A-03 the core process commits revision 1 | `upms/daemon.py` | `1c58babc2af7` | `test_bootstrap_provisions_the_tenant_and_commits_revision_1` | test_a_refused_bootstrap_changes_nothing_and_requests_still_replay (tests.test_daemon.BootstrapRefusal); test_bootstrap_provisions_the_tenant_and_commits_revision_1 (tests.test_daemon.Bootstrap) | **killed** |
| `c8a_receipt_position` | F-I8A-04 no commit position in a receipt | `upms/daemon.py` | `be7557ee2f19` | `test_no_receipt_carries_a_commit_position` | test_no_receipt_carries_a_commit_position (tests.test_daemon.Operations) | **killed** |
| `c8a_frame_too_small` | F-I8A-05 the worst escaped inline text fits | `upms/protocol.py` | `df36197a5b31` | `test_the_worst_escaped_inline_text_fits_a_frame` | test_the_worst_escaped_inline_text_fits_a_frame (tests.test_daemon.Frames) | **killed** |
| `c8a_schema_type_unchecked` | F-I8A-06 the schema version is an integer | `upms/config.py` | `7c27fd822d11` | `test_every_invalid_file_is_refused_with_the_field_named` | test_every_invalid_file_is_refused_with_the_field_named (tests.test_daemon.Configuration) | **killed** |
| `c8a_bootstrap_opens_existing_store` | F-I8AR-01 claim the key store exclusively | `upms/daemon.py` | `ff3018660ee8` | `test_a_refused_bootstrap_changes_nothing_and_requests_still_replay` | test_a_refused_bootstrap_changes_nothing_and_requests_still_replay (tests.test_daemon.BootstrapRefusal) | **killed** |
| `c8a_bootstrap_principal_unchecked` | F-I8AR-01 refuse a provisioned database | `upms/daemon.py` | `af5bcde4059b` | `test_a_refused_bootstrap_changes_nothing_and_requests_still_replay` | test_a_refused_bootstrap_changes_nothing_and_requests_still_replay (tests.test_daemon.BootstrapRefusal) | **killed** |
| `c8a_failed_start_not_stopped` | F-I8AR-02 a failed start is stopped too | `upms/daemon.py` | `0b0c50f075c4` | `test_a_failed_start_is_followed_by_a_stop` | test_a_failed_start_is_followed_by_a_stop (tests.test_daemon.FailedStart) | **killed** |
| `c8a_bootstrap_takes_over` | F-I8AS-01 admission never takes over a holder | `upms/daemon.py` | `b6aedccaf7a1` | `test_a_refused_bootstrap_changes_nothing_and_requests_still_replay` | test_a_refused_bootstrap_changes_nothing_and_requests_still_replay (tests.test_daemon.BootstrapRefusal) | **killed** |
| `c8a_bootstrap_lock_unchecked` | F-I8AS-01 bootstraps are serialized | `upms/daemon.py` | `94c1b7a30d69` | `test_a_refused_bootstrap_changes_nothing_and_requests_still_replay` | test_a_refused_bootstrap_changes_nothing_and_requests_still_replay (tests.test_daemon.BootstrapRefusal) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
