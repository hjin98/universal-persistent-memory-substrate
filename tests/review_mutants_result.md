# Review-repair mutant run

2026-11-08T09:50:08+00:00 · `tests/review_mutants.py` · control suite passed

| Mutant | Finding | File | Suite result | Outcome |
| --- | --- | --- | --- | --- |
| `i3_01_validate_first` | F-I3-01 | `upms/logged.py` | FAILED (failures=1, errors=3) | **killed** |
| `i3_02_existing_not_synced` | F-I3-02 | `upms/objectstore.py` | FAILED (failures=1) | **killed** |
| `i3_02_write_in_place` | F-I3-02 | `upms/objectstore.py` | FAILED (failures=2, errors=12) | **killed** |
| `i3_03_no_runs_in_sentence` | F-I3-03 | `upms/lang.py` | FAILED (failures=4, errors=1) | **killed** |
| `i3_04_no_publication_check` | F-I3-04 | `upms/capture.py` | FAILED (failures=1, errors=1) | **killed** |
| `i3_05_plaintext_ref` | F-I3-05 | `upms/capture.py` | FAILED (errors=11) | **killed** |
| `i3_06_owner_only_capture` | F-I3-06 | `upms/capture.py` | FAILED (failures=1) | **killed** |
| `i3_06_owner_only_permissions` | F-I3-06 | `upms/logged.py` | FAILED (failures=1) | **killed** |
| `i3_07_existence_only` | F-I3-07 | `upms/capture.py` | FAILED (failures=1) | **killed** |
| `i3_08_unknown_state_allows` | F-I3-08 | `upms/authz.py` | FAILED (failures=1) | **killed** |
| `i3_08_services_are_other` | F-I3-08 | `upms/authz.py` | FAILED (failures=1) | **killed** |
| `i3_09_target_scope_only` | F-I3-09 | `upms/committer.py` | FAILED (errors=1) | **killed** |
| `i3_10_quota_first` | F-I3-10 | `upms/capture.py` | FAILED (failures=1) | **killed** |
| `i3_11_fallback_group` | F-I3-11 | `upms/sessions.py` | FAILED (failures=1) | **killed** |
| `i3_12_any_tenant` | F-I3-12 | `upms/sessions.py` | FAILED (errors=5) | **killed** |
| `i3_13_tag_before_manifest` | F-I3-13 | `upms/capture.py` | FAILED (failures=1) | **killed** |

Equivalent mutants (cannot be killed):

- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
