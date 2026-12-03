# UPMS Owner Questions, Set 24: D4 0.69, Evidence 1.71 and Increment 11d (3 December 2026)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ruled on set 23 (D-200 to D-202; `UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`, sha `1331466860d58ac3ed9ca990984574872314f467ed6c4839c0e4cb77dfb81fc7`). Since then:
- **Claude drafted D4 0.69 and evidence 1.71,** which state D-202 and nothing else. Each has a change map of 8 edits that replays byte for byte.
- **Claude wrote increment 11d** (`b75ce99`): the code change D-202 asks for, F-11C-R4-02's mutant, and the test-memory fix from set 23 §4.
- **Astra reviewed the texts and the code together** (`UPMS_D4_0_69_Evidence_1_71_Increment_11d_Independent_Astra_Review.md`, sha `037c40ecc2f33e2308e61faa5753589cc0d6cc3382aa8a6b70271156d330e5be`). She is the independent reviewer for both, since Claude wrote both.
  - She passed the texts.
  - She gave 11d at `b75ce99` NO-PASS on two Medium findings. F-11D-01: event expansion did not pass its later page to the recovery, so D-202's order did not reach expansion. F-11D-02: direct index history had no test for Q3-9 (p2) and (p3).
- **Claude repaired both** (`6a333a8`).
- **Astra reviewed the repair** (`UPMS_Increment_11d_Independent_2_Astra_Review.md`, sha `79827515956c1477a533f75d4aa9d4f5db0458f62af2bf371ccf03df9d9247ba`). She gave it **PASS**: both findings are closed, she found nothing new, and she raised no SERIOUS CHALLENGE. She also ran her own checks: the old and new expansion code against eight test fixtures, one for each way into the expansion recovery.

## 1. Ratify D4 0.69 and evidence 1.71?

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |

**What they change from the accepted D4 0.68 and evidence 1.70.** They state D-202 (§10.10, R-41), for every operation other than `search` and `discover`, which keep their own recoveries:
- **A later row no class can hold.** If no permitted page or smaller layer starting at the row where the page stopped fits within the class's limits, the answer offers no call and states `page_over_limits`. This now comes before the task allowance is judged. A restart could only re-send rows the agent already holds, so your approval would buy nothing.
- **A later row the class can hold.** The allowance judgment covers the page that starts at that row (the round-three note you asked for with 3(a)). The escalation estimates that page where the allowance cannot hold it, and the first page otherwise.

Evidence 1.71 adds Q3-9 (p1) to (p3) for these cases and restates C-10.10-21.

**Question:** ratify both, replacing D4 0.68 and evidence 1.70 as accepted-current? The pilot profile 0.60 and the bench plan 1.2 are unchanged.

**Recommendation:** ratify.

## 2. Accept increment 11d at `6a333a8`?

**Code:** commit `6a333a8`, branch `upms-increment-11d` (worktree `.dev/wt11d`), two commits on 11c at `3d58c86` (D-201): `b75ce99` and the round-two repair. Written and committed by Claude; nothing pushed.

**Scope:**
- `NothingFits.recovery` (`src/upms/delivery.py`) answers in D4 0.69's order;
- the 11c tests and mutants for Q3-9 (p1) to (p3);
- F-11C-R4-02's mutant `c11c_r6_overview_index_repack_from_zero`;
- the test-only memory fix (set 23 §4): the embedding test classes now release the e5 model after closing;
- round two: event and checkpoint expansion pass their later page to the recovery (F-11D-01), and the direct index-history tests with two new mutants (F-11D-02).

**Runs (mine; all on the source digest of `6a333a8`, `f7b3e4d3…`):**
- all 79 `c11c_` and `c11d_` mutants killed by their intended tests (`.dev/logs/wt11d_r2_mutants.md`, sha `28a73950430d7218bd058731aca336a98cb3629c62a3e33bbc89923c9e11742f`);
- the whole suite, every module whole (`.dev/logs/wt11d_r2_split.log`, sha `f12bc2e14a0cb7184fb3e7868b7e935ff29bac4a88676df82b0bf9c4f9a66446`). 1,089 tests ran with peak memory 3.0 GB and no leaked test clusters. One new test failed: its fixture put the first page's stop right at the edge of the text it needs, so the result depended on chance. I repaired the test only. Its module then passed three times in a row, and its mutant was killed again. Before the memory fix, the same modules needed 70 processes and one passed 14 GB.

**Stated limits.**
- Astra's (round two):
  - The new expansion test uses a test-only weighted sizer, and it serves the continuation at the measured size plus a 40-token margin, not at the exact boundary.
  - She accepted my runs as bounded author-run evidence. She did not rerun the database suite.
- Those accepted with 11c (D-201) are unchanged: F-11C-R3-03's bounded restart, escalation entries as notices (I-212), and the other I-214 Open items.

**Question:** accept 11d at `6a333a8` within this scope, under D4 0.69 and evidence 1.71 as ratified in §1?

**Recommendation:** accept, if §1 is ratified. Acceptance would not merge to `main`, push or tag anything.

## 3. Still open

- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** core §7.4 for tagged records in the E2 index.
