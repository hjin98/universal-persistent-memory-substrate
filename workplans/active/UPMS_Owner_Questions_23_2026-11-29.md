# UPMS Owner Questions, Set 23: D4 0.68, Evidence 1.70 and Increment 11c's Acceptance (29 November 2026)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ruled on set 22 (D-197, D-198) and allowed the recovery-fit increment (D-199, `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`, sha `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e`). Since then:
- **Claude drafted D4 0.62 to 0.68 and evidence 1.64 to 1.70**, which state how every other operation recovers when its answer does not fit. Each draft has a change map.
- **Astra's independent rounds one to six** were NO-PASS. Each was repaired in the next draft.
- **Astra's round seven** (`UPMS_D4_0_68_Evidence_1_70_Independent_7_Astra_Review.md`, sha `48760402b2ff7a31503f75041c9cd9e7e7a5c4f8fb65ae7fba59049a64d78fec`) is a **PASS**: D4 0.68 and evidence 1.70 are fit for you to ratify within the delta scope. She found no new finding and no SERIOUS CHALLENGE.
- **Sol (Codex) wrote increment 11c** in six rounds. Four Claude code reviews followed. They count as independent because Claude and Sol are different model families. Rounds one to three were NO-PASS, and each was repaired.
- **Round four** (`UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_4.md`, sha `56ad7b645df482939308333fdee92f92cfe9d2ca6e2ff7085351eee689fb985c`) is a **PASS** for 11c at `3d58c86`, conditional on §1. It found two Low follow-ups and no SERIOUS CHALLENGE.

## 1. Ratify D4 0.68 and evidence 1.70?

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |

**What they change from the accepted D4 0.61 and evidence 1.63.** They state D-199's recovery fit and nothing else.

Every recovery, fallback and continuation call:
- keeps `task_ref`;
- fits the 256-token control envelope (§10.10);
- carries no continuation token, so a restart begins at the first page (R-40).

The order in which a stuck read is answered (R-41):
1. Unreadable restore coverage answers `recovery_unavailable{reason: coverage_unavailable}`.
2. A task allowance too small for the smallest page gets your escalation, with the estimate it needs.
3. A page no class limit can hold answers `recovery_unavailable{reason: page_over_limits}`.
4. A zero `max_content` gets the compact recovery directly.
5. Otherwise the read never offers a call that cannot progress.

Two new re-deliveries commit nothing:
- `upms_record_coordination{offer_ref}` re-delivers a key offer (§12.1);
- `upms_delete_preview{preview_ref}` re-delivers a recorded deletion preview, including after a restore (§12.6).

`release` names `key_offer_ref?` and `deletion_preview_ref?` (§5.2).

On the evidence side:
- case Q3-9 (RF-1), parts (a) to (o), and its mutants;
- C-10.3-22 is now covered (it was `partial`, set 19 §3);
- new rows C-10.10-21, C-12.1-25 and C-12.6-31.

**Review.** Seven independent rounds by Astra. Each change map replays.

**Question:** ratify both, replacing D4 0.61 and evidence 1.63 as accepted-current? The pilot profile 0.60 and the bench plan 1.2 are unchanged.

**Recommendation:** ratify.

## 2. Accept increment 11c at `3d58c86`?

**Code:**
- commit `3d58c86`, branch `upms-increment-11c-r4` (worktree `.dev/wt11c4`);
- six rounds on 11b at `dce85c8` (D-198);
- written by Sol and committed by Claude;
- nothing pushed.

**Scope:** D4 0.68's recovery fit for history, evidence, event expansion, overview and context, search, discover, preview re-delivery, deletion status and key offers.

**Runs (the author's and mine):**
- **Sol's round six,** each module in its own memory-capped process:
  - 11c: 38 tests;
  - overview: 48;
  - coordination: 20;
  - lifecycle: 24;
  - deletion: 38;
  - owner history: 24;
  - restore assembly: 38.
- **Sol's mutants:** all 74 `c11c_` mutants were caught by their intended assertions.
- **The whole suite at `3d58c86`** (mine; `.dev/logs/wt11c_split_3d58c86.log`, sha `d2300a8fa7c9331b85b01478a051398971de16073f9f3713f516451a1992e34a`):
  - every one of the 37 test modules, in 70 memory-capped processes;
  - 1,087 tests OK, none skipped;
  - no leaked directories or test clusters.

**Stated limits accepted with it**, as recorded in `src/upms/README.md` (I-214) and the reviews:
- **F-11C-R3-03.** A later-page restart is judged against the current row alone. One restart can therefore spend allowance re-sending earlier rows before the next continuation escalates. It is bounded to one wasted restart. R-40's reopen trigger covers it.
  - I chose to document it rather than change the code (D-147). The change would tangle the allowance check with multi-page reach and class limits, to save one bounded restart.
- **Owner escalation entries are notices** until the executable approval path exists (I-212).
- **Other I-214 Open items:**
  - the pre-11c overview and context continuation;
  - the search continuation's one-item estimate;
  - the snapshot a plan re-issue can observe.
- **F-11C-R4-02 (Low, evidence).** The overview's later-line repair is pinned by a unit test. One half of it, the index re-pack from the current row, has no reverting mutant. I propose adding that mutant in the next hygiene change.

**Question:** accept 11c at `3d58c86` within this scope, under D4 0.68 and evidence 1.70 as ratified in §1?

**Recommendation:** accept, if §1 is ratified. Acceptance would not merge to `main`, push or tag anything. Those stay separate requests.

## 3. An R-41 clarification for the next D4 revision?

**F-11C-R4-01 (Low; not a code defect).** Take a continuation that stops at a row that is both:
- over its class limit;
- with less allowance left than the first page.

R-41's order gives your escalation first. After you approve, the retry answers `page_over_limits`, so one approval buys nothing new. The code follows R-41 as written.

**Options:**
- **(a)** In the next D4 revision, R-41 says that at a later page whose row no permitted page or layer can hold within the class limits, `page_over_limits` comes before the allowance judgment. Then one small code change follows.
- **(b)** Keep allowance first, and accept the wasted approval as its cost.

The round-three review also proposed a note for the same revision: the allowance judgment at a later page covers the row the page stopped at, when the class limit holds it. That is what the code now does.

**Question:** which do you prefer, for the next D4 revision? Nothing changes now.

**Recommendation:** (a), together with the round-three note.

## 4. Notice: the test runs' memory buildup (Low, pre-existing, test-only)

The embedding test classes of 10b, 11a and 11b load the e5 model in `setUpClass` and never release it. That is about 1.3 GB per class.
- With swap off and a memory cap, `test_increment10b_db`, `test_increment11a_db` and `test_increment11b_db` cannot run as one process each. The last was killed at 14 GB on `e3c6b06`.
- I now run them one class per process.
- The fix, releasing the model in `tearDownClass`, is test-only. I will make it in the next hygiene change unless you object.
- No product code is affected.

## 5. Still open

- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** core §7.4 for tagged records in the E2 index.
