# UPMS Gate B ratified package, round A repair: Claude delta check

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `f0361df` (parent `dbc07df`; round A product commit `0faf18c`), a test-only repair written by GPT-6.2 Sol (Codex)

**Independence.** Cross-family. I did not write the ratified drafts, the round A code or the repair. The integrating session (also Claude) wrote the round A review that this repair answers. This check is therefore independent of the author, not of the reviewer of record.

**Inputs verified.**
- Ratification record `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`: SHA-256 `5f2190d4…ca867c51` (matches).
- Round A review `UPMS_Gate_B_Ratified_Package_Round_A_Claude_Review_2026-12-20.md`: `37a8be4c…6fc914` (matches the r2 report).
- Report r2 `UPMS_Gate_B_Ratified_Package_Implementation_Report_A_r2_2026-12-20.md`: `61d55974…5561308`.
- `tests/test_gateb_upgrade.py`: old `4cc8e45f…` at `dbc07df` (equal to `96e6b26`; round A did not touch it), new `773e7d5d…` at `f0361df`. Both match the report.

**S verification.** Export S (`R/.dev/wip/i16c/snap-impA2`) holds every one of the 2038 files tracked at `f0361df`, byte-identical (the one symlink, `src/upms/_hostcheck_tool.py`, has the same target). The only extra files in S are 20 `__pycache__` entries.

## Verdict

**PASS for round A as repaired at `f0361df`.** F-RA-01 is closed. The repair is a fixture-only change. Each edited test keeps its oracle, and each originally failing test now reaches the guard it targets. The Low items F-RA-02 and F-RA-06 and the Info item F-RA-07 stay open and are carried. One new Info finding (F-RA2-01) is pre-existing, and one Low report note (F-RA2-02) is for the binding record.

## Serious Challenges

None.

## 1. Product source unchanged

`git diff 0faf18c..f0361df -- src ops-draft` is empty. The commit changes only `tests/test_gateb_upgrade.py`, `workplans/README.md` and the new report r2. (The round A review file came in with `dbc07df`.)

## 2. Edited tests

All 52 test names are unchanged. No test or subtest case was removed. The only deleted assertion line is replaced by the same assertion on the new `Availability` argument.

| Test or fixture | Change | Oracle kept? | Clause basis |
|---|---|---|---|
| `UpgradeEntry.setUp`, new `fixture_project_flags` | Inject bound geometry through `_observe_chain`. Return fixed physical counters for the four mount roots and the ledger parent. Answer `FS_IOC_FSGETXATTR` with a clear flag, and assert that only those descriptors ask. | Not an oracle. It supplies what the product now requires. The product checks (geometry equality, root identity, flag) still run. | B-0d r8 §§3, 5 (line 69, line 107); erratum 228 |
| `test_E23_capacity_held_before_any_effect_at_plan_and_apply` | Key demands by the path of the last physical sample. Instance expected at the mount root, not `custody`. | Yes. The demand set, inode counts `[6, 1, 1, 1, 1]`, ledger-size bound, every refusal subtest (plan and apply, blocks, inodes, unreadable, bad unit) and the no-effect check are unchanged. | B-0d r8 line 107 ("instance mount-root pin in place of `pins["custody"]`") |
| `test_E23_late_capacity_loss_after_ledger_confirmation_precedes_publish` | Inject zero `f_bavail` on the ledger parent's real counter read after confirmation, instead of raising from `require_capacity`. | Yes, and stronger: the real `require_capacity` now does the refusing. Confirmation, refusal, empty cuts and unchanged stores are asserted as before. | none needed |
| `test_E23_capacity_path_loss_refuses_as_target_allocation_unproved` | Displace the path after the ledger parent's physical sample, not after `require_capacity`. | Yes. Both paths, `target_allocation_unproved`, `lost == [path]`, empty cuts and stores are unchanged. | none needed |
| `test_E23_ledger_reserve_covers_every_encoded_append_peak` | Pass `Availability(100, 100, unit)` in place of a descriptor with patched counters. | Yes. Per-allocation sums and the encoded peak at 4096 and 512 are unchanged. | interface change only |
| `test_E23_ledger_capacity_refuses_one_fragment_below_encoded_peak` | Build four mount roots, bound chains with matching geometry, a fixed mount ID and flag replies. | Yes. Refusal at `payload_peak − 1` and `peak_with_namespace − 1`, exact fit, and the unchanged ledger bytes are kept. | B-0d r8 §5 |
| `test_W14c_ledger_reserve_includes_encoded_persistent_intent_renewal` | Pass `Availability`. | Yes. | interface change only |

No expectation changed without a clause. The one changed expectation (instance at the mount root) is required by B-0d r8 line 107.

## 3. Do the repaired tests reach their checks?

Yes. The five unedited tests that failed (identifier recheck, kill at `ledger-after-rename`, attestation, capture retry, E25 abandon) now pass in full, including the ledger-row and projection assertions after PREPARE. That shows PREPARE completes in the fixture.

I made 11 fresh single edits on copies of S and ran the named witnesses. 10 were killed. One survived, and it also survives on the pre-round-A parent (F-RA2-01).

| ID | File | Edit | Witness | Result |
|---|---|---|---|---|
| D01 | gateb_entry.py | Move the post-sample `ledger.check()` and `session.revalidate()` into the `try`, `except Exception` → `prepare_capacity_unproved` | path loss | **killed**: both cases gave `prepare_capacity_unproved` |
| D02 | gateb_entry.py | Delete the post-sample `ledger.check()` and `session.revalidate()` | path loss | survived (F-RA2-01; same on `96e6b26`) |
| D03 | upgrade.py | Stopped-source identifier recheck → `if False` | identifier after plan | **killed**: `target_allocation_unproved` ≠ `stopped_source_unproved` |
| D04 | gateb_entry.py | Per-file rounding → floor | 3 PrepareCapacity tests | **killed** (12 failures) |
| D05 | gateb_entry.py | Drop the per-file namespace fragment | same | **killed** (12) |
| D06 | gateb_entry.py | Predecessor delta → floor | same | **killed** (8) |
| D07 | gateb_entry.py | `growing_predecessor=None` at the ledger-parent call (R07) | one-fragment threshold | **killed** (3) |
| D08 | gateb_host.py | Capacity bound admits one extra fragment | one-fragment threshold, capacity held | **killed** (15) |
| D09 | gateb_adapter.py | Skip the post-confirmation re-snapshot | late capacity loss | **killed** |
| D10 | gateb_entry.py | Ledger parent not sampled (fixed large `Availability`) | late loss, capacity held | **killed** (2 tests) |
| D11 | gateb_host.py | Ignore the inode bound | capacity held | **killed** (13) |

D07 confirms Codex's R07 replay. F-RA-04 is closed through the repaired one-fragment test.

## 4. Test runs

- `tests.test_gateb_upgrade` on a copy of S in my sandbox: **52 tests, OK**, 287.5 s, zero real-host probes. No setup errors came from sandbox paths.
- Codex's report: 313/313 across six modules, plus 2 legacy archive checks, outside its sandbox with the relocatable PostgreSQL fixture. I did not rerun these.
- The integrating session's 18-module run on S (`R/.dev/logs/impA2-snap-suite.log`) was **still running** when I finished (no `.DONE`; no `FAIL` or `ERROR` lines so far). I could not use its result.

Logs, the edit list and the runner are in `R/.dev/logs/impA2-claude-delta/` (`index.sha256`).

## 5. Report r2 and carried items

- **F-RA-03 reads correctly.** r2 says A covers the physical reading and PREPARE's own file demand. It names all four remaining line-228 obligations for round B: the geometry producer, the quota-feature and preallocation readback, the project-headroom proof, and the physical inequality with co-resident demand, exchange-tree hard limits and the untouched reserve.
- **F-RA-05 reads correctly.** r2 says the instance root is held during each sample and checked against the readiness device and mount ID, and that readiness proves that mount's root and target. That is the equivalence the review asked for. See F-RA2-02 for what it leaves out.
- **F-RA-02 and F-RA-06** are carried as open in r2 and in Codex's findings.
- **F-RA-07** (Info) is not mentioned in r2 or in Codex's findings. It stays open in the round A review. See F-RA2-02.
- **F-RA-04** is closed (D07 above and Codex's R07 replay).

## New findings

**F-RA2-01 · Info · `src/upms/gateb_entry.py:483-484`.**
*Evidence.* D02 deletes the `ledger.check()` and `session.revalidate()` that follow the capacity samples. The path-loss test still passes, because a later revalidation catches the loss with the same reason and no effect. The same edit also survives on `96e6b26` with the original test, so the repair did not cause this.
*Consequence.* No test witnesses that this particular recheck runs. The observable contract (path loss → `target_allocation_unproved`, no effect) is still witnessed (D01).
*Repair.* None needed for round A. If the owner wants that recheck guarded, add a witness that the refusal comes before any later step.

**F-RA2-02 · Low · report r2, F-RA-05 and F-RA-07 paragraphs.**
*Evidence.* B-0d r8 line 107 asks for "an instance mount-root pin" with its "pin producer and revalidation". Round A keeps a per-sample descriptor instead. That descriptor is not in the descriptor session, and the final `session.revalidate` does not cover it. r2 gives the equivalence argument but does not say it departs from the literal clause wording. r2 also does not carry F-RA-07.
*Repair.* No code change. The owner binding record should state both points: (a) the instance capacity descriptor is a per-sample, readiness-proved mount root, not a session pin, accepted by equivalence; (b) F-RA-07 is carried (the option (a) hash is a duplicated literal, and any rebind must change both places).

## Readiness for an owner binding record

**Ready once the integrating 18-module run on S completes with no failures or errors outside the known sandbox and environment artefacts.** That run was not finished when I wrote this check. If it is green, the binding record can bind:
- the eight changed ratified rows from the round A review;
- the new witness rows, adding `tests/test_gateb_upgrade.py` at `773e7d5d…`;
- the carried items F-RA-02, F-RA-06, F-RA-07, F-RA2-01 and F-RA2-02.

It should also restate the round A review's two owner notes: PREPARE is held everywhere until round B supplies the geometry producer, and `mounted_geometry` is a new field that D-OT-3 must populate.

## Evidence executed

All runs used `nice -n 19` and `python -m tests` on copies of S in scratch space, in my sandbox. The fixture sentinel reported zero real-host probes on every run. There were 13 runs: the base module run, 11 mutant runs and one D02 parity run on an archive of `96e6b26`. Mutant copies were deleted. I made no edits in W or S and no Git writes.
