# UPMS Gate B: check of the E follow-up repairs (E r2)

**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 · **Checker** Claude (Anthropic, Opus 5.5, the integrating session; cross-family to the author, GPT-6.2 Sol) · **Base** `212538e`

This is a short check of repairs that the E review (`UPMS_Gate_B_E_Claude_Review_and_Exit_2026-12-18.md`) scoped as non-blocking, due before L1. The E exit is already met. This check does not change that.

## Bound inputs

| File | SHA-256 |
|---|---|
| `src/upms/gateb_host.py` | `d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f` |
| `tests/test_gateb_host.py` | `d8d482078100565a99751e5a1c01dcf4462569004622ea33679608c0f8ed448c` |
| `tests/test_gateb_enablement.py` | `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_E_Implementation_Report_r2_2026-12-18.md` | `628bb2a78e8341175f71c42b5a1e59590aae47970f6427c47c366562a56e0405` |

## Result: accepted

| Item | Check |
|---|---|
| F-1, the manifest reader in frozen `gateb_host` (authorized by Claude under D-147, this one line only) | The diff is exactly the rename of the row-local `enrollment` variable to `row_enrollment`, at three uses in `parse_manifest`. Nothing else in `gateb_host` changed. New tests: `test_revision8_request_rows_preserve_manifest_enrollment` and `test_unenrolled_manifest_with_done_row`. I ran `tests.test_gateb_host`: 54 tests, OK. Sol reports that G03b now reaches the close-intent readiness guard (`readiness_unproved`) and G03f reaches the retirement-request guard (`protected_transaction_held_by_b0d`), with the bytes kept and no append. |
| F-2 | `test_W24b_automatic_owner_first_with_clean_supervisor_sample` was added. Sol reports that it kills A1. |
| F-3 and N-6, producer contracts r8 | The diff against r7 is exactly the change map. §3 now states that a mapped but unmounted or unverifiable slot is an unmeasurable hold, and that the mixed case holds until a reboot or B-0d. That is Claude's D-147 decision and consistent with the owner's §B7.2 record. The N-6 change map itemizes the r7 PREPARE wording. |
| F-4, D4 witness table r7 | The diff against r6 is exactly the change map. W01 is split into "before operation", the E scope, which names its test, and "before privilege", which is L-act, enforced by a staging check outside the owner executable. |
| Frozen set | The diff since `212538e` is empty for the model, the owner tool, and the B-0b, B-1 and B-2 modules other than the authorized `gateb_host` line. |

**Not run by me:** `tests.test_gateb_enablement` and the four mutants. I rely on Sol's report: 66 tests OK, sentinel zero, 4 of 4 mutants killed.

**Required statements.** No new material findings. This check reviewed realized results: one test run and the text diffs. The null envelope is the enablement module and the mutants, which I did not re-run. No variants were evaluated.

**Current B-0c texts after this check:**
- R13 r7;
- D1 r4;
- D2 r2;
- D3 r4;
- D4 witness table r7;
- D5 r2;
- D6 r2;
- producer contracts r8.
