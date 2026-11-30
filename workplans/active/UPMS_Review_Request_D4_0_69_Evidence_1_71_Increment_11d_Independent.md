# UPMS Review Request: D4 0.69, Evidence 1.71 and Increment 11d, the Owner's D-202 (Independent, Texts and Code)

30 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review a small delta, texts and code together, and decide as stated in §3.**
- Your round seven (`workplans/active/UPMS_D4_0_68_Evidence_1_70_Independent_7_Astra_Review.md`, sha `48760402b2ff7a31503f75041c9cd9e7e7a5c4f8fb65ae7fba59049a64d78fec`) passed D4 0.68 and evidence 1.70.
- The owner ratified them, accepted increment 11c at `3d58c86`, and decided D-202. The record is `workplans/active/UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`, sha `1331466860d58ac3ed9ca990984574872314f467ed6c4839c0e4cb77dfb81fc7`; read its §3.
- Claude wrote all three: the two texts and the code. Your review is the independent one for each.

## 1. The texts

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69_Change_History.md` (8 edits from the ratified 0.68) | `f171285c9cca801779a4a42875a72f5b1d0dcb3c1c69ec39cf3fe717a01138be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71_Change_History.md` (8 edits from the ratified 1.70) | `c6eadf01a0aef8490a0d5adccb1524c0ee4aecede6dcc287df22434b2081b78e` |

**D-202 in D4 0.69 §10.10 and R-41.** These rules apply to every operation other than `search` and `discover`, whose recoveries keep their own bullets.
- **A later row that no class can hold.** On a later page, suppose no permitted page or smaller layer that starts at the row where the page stopped fits within the class's limits. Then the answer offers no call and states `page_over_limits`, before the task allowance is judged. A restart (R-40) could only re-send rows the agent already holds.
- **A later row the class can hold.** The allowance judgment covers the page that starts at that row. The escalation estimates that page's size where the allowance cannot hold it, and the first page's size otherwise.

**Evidence 1.71:**
- Q3-9 (p1): a later `get_evidence` row over the recall limit, under two allowances.
- Q3-9 (p2) and (p3): a class-servable later row above the allowance, with the allowance first between the first page and that row's page, then below both.
- C-10.10-21 is restated.

## 2. The code: increment 11d

- **Commit:** `b75ce99` on branch `upms-increment-11d` (worktree `.dev/wt11d`), one commit on 11c at `3d58c86`.
- **Diff:** `3d58c86..b75ce99`.

**Product change.** `NothingFits.recovery` in `src/upms/delivery.py` now runs in this order:
1. a later row over the class limit answers `page_over_limits`;
2. a short allowance gets the escalation, with the estimate being the later page if the allowance cannot hold it, else the first page;
3. a first page over the class limit answers `page_over_limits`.

Unreadable coverage is judged before `recovery` is reached, as in 11c.

**Tests and mutants.**
- `tests/test_increment11c_db.py`:
  - `test_C01_…` now expects `page_over_limits` at one token remaining (p1);
  - the `later_escalation` helper adds (p3).
- Two new mutants in `tests/review_mutants.py`: `c11d_allowance_before_over_class_later_row` (0.68's order) and `c11d_short_allowance_estimates_first_page`.
- Re-anchored mutants: `c11c_r3_short_allowance_retries`, `c11c_r5_evidence_ignores_later_allowance` and `c11c_r6_escalates_for_over_class_later_row`.
- **F-11C-R4-02's mutant** `c11c_r6_overview_index_repack_from_zero` is added.

**Hygiene.** `EmbeddingCase` in `tests/test_increment10b_db.py` now drops its e5 model references after its instance closes, and returns the freed heap. Before, each embedding test class kept about 1.3 GB for the rest of the process. That pushed `test_increment10b_db`, `11a_db` and `11b_db` past a 14 GB cap, so they had to run one class per process. This is test-only.

**Docs.** I-214's decision-order paragraph in `src/upms/README.md`, and the 11d section of `tests/README.md`.

**Runs** (the author's; please judge their applicability rather than rerun the database suite):

All on the 11d tree whose source digest (`src/**/*.py`, `*.sql`, by `tests/review_mutants.py`'s `tree_digest`) is `a6170d11ae47927a060388f06d305370dea13758e6178af39ba085d96fc371af`. That is the digest at `b75ce99`: after the runs, only `tests/README.md` changed (its hygiene note), so the runs bind the committed code and tests. Python 3.12.16, PostgreSQL 16.15, Unix socket.

| Run | Log (under `.dev/logs/`) | SHA-256 | Outcome |
| --- | --- | --- | --- |
| Every `c11c_` and `c11d_` mutant (77), each against its intended tests' classes | `wt11d_mutants.md` (with `wt11d_mutants.jsonl`, `001c2a61ea1fd0bd45f05b9acf2f04d69a6fa2a7dc23aa0b79b6411ff6ec4f8e`) | `f8a8945081466837fbd911c347f3553b6e33c3fc1d443188de9a13650a083082` | 77 killed by their intended test, 0 not; anchor check 1,135 definitions, 0 invalid |
| The whole suite, 37 modules in four groups, each module whole in its own process (no per-class splitting) | `wt11d_split.log` | `e64bf0191f71f885d32fb01e7f3225770cbef8f19a873f0e67f38770a742ba6e` | 12 of 12 units OK, 1,087 tests; peak RSS 3.0 GB; no leaked clusters, key stores or backups |
| `test_increment11c_db` alone | `wt11d_11c_v2.log` | `56c367d6763716a05009ca04b6a772eeca58753b436c2d6d72ec5f8aad507f1c` | 38 OK |
| `test_increment10b_db` alone, whole | `wt11d_10bdb_v.log` | `fa010606a78336f7dc9a69c9514b3204b3b40e01fbe1f6ee3d1bd174e94e6ec6` | 37 OK, peak RSS 2.0 GB (before the cleanup it passed 14 GB) |

The mutant run ran no control in its shard; the whole-suite run is its control. Only the `c11c_` and `c11d_` mutants ran, since 11d changes only `delivery.py` among product files; earlier mutant families were not rerun.

## 3. What to falsify, and the output

1. **Texts.**
   - Do the change maps replay?
   - Do the texts state D-202 and change nothing else?
   - Is the precedence total and unambiguous for every operation, `search` and `discover` included?
   - Are Q3-9 (p1) to (p3) derivable, with killable mutants?
2. **Code.**
   - Does `recovery` realize D4 0.69 in every combination of first page, later page, allowance and class limit?
   - Does every raise site pass a `later_minimum` measured at the restart's layer?
   - Do the tests and mutants discriminate?
   - Does the model-release cleanup free the model without breaking a later cleanup or test?
3. **Anything else in the delta.**

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.69, Evidence 1.71 and Increment 11d Review, Independent (Astra)`. It should have:
- your model and harness;
- the files and commits read, with SHA-256;
- any SERIOUS CHALLENGE;
- findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (a) whether D4 0.69 and evidence 1.71 are fit for the owner to ratify, PASS or NO-PASS;
  - (b) whether 11d at `b75ce99` is fit for acceptance within its scope, conditional on (a), PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
