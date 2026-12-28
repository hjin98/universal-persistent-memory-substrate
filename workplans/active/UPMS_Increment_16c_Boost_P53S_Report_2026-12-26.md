# P53S · Archive custody mutation anchors

26 December 2026 · SSDP 7.2.1 · merged P53R export

| Planted fault | Assertion that caught it |
| --- | --- |
| `s5_03_direct_name_unclaimed` | `test_r03_an_interrupted_direct_upload_is_reconciled` found the interrupted upload still on the target. |
| `c7_interval_unbounded` | `test_destruction_waits_for_every_holder_then_removes_the_key` found a later archive still blocking scope key destruction. |
| `c14a_key_archive_ignored` | `test_BK2_archive_copy_delays_keys_until_recorded_exit` found a key destroyed with an archive still holding it. |
| `c14a_r1_archive_stops_at_retirement` | `test_two_unit_cuts_keep_a_legacy_wrap_after_live_cleanup` found premature destruction while the later cut still held the wrap. |
| `s1_enc1_retired_key_archive_unlisted` | `test_ENC_1_g_every_key_version_and_lasting_copy_is_in_the_inventory_and_the_reverse` found missing archive copies. |
| `s1_enc1_retired_key_destroyed_early` | The ENC‑1(g) test found archived versions absent from the retired-key set. |
| `c15b_r2_status_hides_secondary_custody` | `test_BK5_effective_status_holds_all_copy_kinds_without_reversing_recorded_state` found effective state ignoring secondary custody. |
| `c15b_r2_moves_recorded_state_backwards` | The BK‑5 effective-status test found the recorded lifecycle moved backwards. |
| `c16c8b_r2_bk5_skip_outside_attestation` | `test_BK5_managed_copy_exits_compose_for_one_deletion` found recorded completion before the outside-copy answer. |
| `p45_exact_cut_excluded` | The BK‑2 recorded-exit test found that a cut at creation failed to hold the deletion. |

**Material findings.** All ten faults still have meaning. The old BK‑2 later-cut witness survived because live cleanup had already removed the wrap. The two-unit fixture simulates a later legacy-wrap removal position, checks retirement while the later archive is the only hold, and checks destruction once the archive cut falls outside that window. The scope-key witness now fails by assertion if the result lacks `kms_removed`. The merged writer wraps injected send failures in `InventoryFault`. The send fixture asserts the wrapper and its cause before checking that no bytes were sent. No agents were used.

**Product lines.** −3 net from merged P53R, taking its reported +67 to +64 on the same basis. Status and retirement share the archive-history grouping expression, and the write-evidence helper uses the archive window its callers already computed. No intended behavior change.

**Realized results.** I ran and inspected synthetic database, filesystem and mutation tests in disposable fixtures. The first control ran 21 tests. Eight targeted cases in `test_backup`, `test_keys`, `test_deletion`, `test_replica`, `test_increment16c8b_db` and `test_increment16c8d_db` passed. The archive-custody module had three send-fixture errors on that run and passed all 13 tests after the fixture fix. No sandbox socket refusal. Real owner stores, live providers, production load and the whole repository suite were outside this run. No D1 or D2 authority was used or searched for tensions.

**Variants.** Fifteen source variants ran. The unmutated P53S source is the parent of the ten requested faults, three earlier versions of those anchors, and the existing `p53r_whole_deletion` fault, which the extended witness also caught. The requested list determined the ten faults. The final whole anchor check found zero invalid anchors in 3,717 definitions.

| Changed file | SHA-256 |
| --- | --- |
| `src/upms/deletion.py` | `09d912737be603ea52bbb5ce00feeaa383da600aa1e9ee2805b51632ff0f63bf` |
| `src/upms/keys.py` | `1dba7a3a303c30f23ceea2ea323fa6e82d0c73ee509d1feab0f1b612480db0f1` |
| `tests/review_mutants.py` | `165aafc547463ef78a60d1a6113a28d880b4ffc58598b6ab8d36b38b9d110921` |
| `tests/test_archive_custody.py` | `b1919c5f39b4c1c614c60e96d98e7b687cece4276015cd1cc61a93ff799ebeea` |
| `tests/test_keys.py` | `d1760ecb7d20a955eefcfd7a4f2549d4dd007fcee943bfb45390b8320fac728d` |
