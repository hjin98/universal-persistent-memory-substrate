# UPMS Review Request: D4 0.61, Evidence 1.63 and Slice 1a-core Increment 11b (Independent Round Five, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round four and decide as stated in §3.** Your round four (`workplans/active/UPMS_D4_0_60_Evidence_1_62_Increment_11b_Independent_4_Astra_Review.md`, sha `8784eeaa44a1188c40a2924cde34643428d32662065b2e6b6e2c0b8f5f76e933`) recommended PASS for D4 0.60 and evidence 1.62, and NO-PASS for 11b at `20ec19f`. That NO-PASS was pending three things: a completed whole suite, SC-11B-01 and ratification. Since then:
- **The owner ratified D4 0.60 and evidence 1.62 (D-195).** They are accepted-current, replacing D4 0.58 and evidence 1.60.
- **The owner ruled SC-11B-01, option (a) (D-196).** Both rulings are in `workplans/active/UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`, sha `83ffad10f6aa6747986df60f130e1e6e8b2b741d48734729089b29aaffca6513`. That record also states the owner's reading of annex R14 item 1 for this slice, and Claude's reading of "through `get_overview`", for you to review.

Claude wrote every change below; **your review is the independent one.** The scope and the other open owner questions are those of the round-four request (`workplans/active/UPMS_Review_Request_D4_0_60_Evidence_1_62_Increment_11b_Independent_4.md`). They are set 19 §3 (C-10.3-22 stays `partial`) and set 16 §8 and §11.

## 1. The delta

**The candidates**, which state D-196 and nothing else:

| File | SHA-256 | Change map |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` | `…_0_61_Change_History.md`, `fa622808611e38d8556bc164f9fafbea891a3c773a9064736b351ace5da9d639` (8 edits from 0.60) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` | `…_1_63_Change_History.md`, `8f8b65f2862e2e9b6ee7715bf23563f6f47095305a0bc9326518e69526642b86` (11 edits from 1.62) |

**What D4 0.61 changes:**
- **§10.7:** `discover` serves no similarity proposal, and states similarity as `not_evaluated` with reason `no_query_text`.
- **Hub orientation:** `discover` names `upms_get_overview`, labeled, in its result and its rendering, counted as content (§10.10 gives only `search` a structure part), not among its next calls. The ratification record's "structure part" was Claude's wording, corrected so (F2 below).
- **§12.4:** suppression no longer names `discover` samples.
- **Reading R-39**, and a §25 reopen trigger for a query-less sample.

Evidence 1.63 restates T159, X31(n) and C-10.7-3 to match, and SUPP-1 and C-12.4-1 no longer name `discover` samples.

**A same-family review came first** (`workplans/active/UPMS_D4_0_61_Evidence_1_63_Increment_11b_Claude_Review.md`, sha `50c81b74c1b5f8642b891ba42e0d763975d56fb4dad244d5d8c15fc12882d46e`). It reviewed the first drafts, committed at `b3366b9`, which no review record bound. Its findings:
- **F1, Medium:** annex test T159 was not named beside R14 item 1.
- **F2, Medium:** "structure part" is undefined for `discover`.
- **F3 to F5, Low.**

The drafts were rebuilt with the repairs (`1ce3b0c`). The hashes above are the rebuilt texts.

**The code:** `25d413d..dce85c8` on `upms-increment-11b` (worktree `.dev/wt11b`):
- **`discover._page`** adds `"hub_orientation": {"served_by": "upms_get_overview"}` to the result, and `hub orientation: upms_get_overview;` to the rendering's closing line.
- **Docstring and README** text is updated (I-211).
- **The README** fix of F5, after the whole suite.
- **The test** `OwnerD196.test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub`, over eight similar events:
  - first, a search with text proposes some of them;
  - `discover` then lists no proposal, states similarity as not evaluated, names `get_overview` in the result and the text, and does not offer it as a call.
- **T159's test** asserts the label too.
- **The mutants** `c11b_d196_proposal_served` and `c11b_d196_hub_dropped`.

## 2. Evidence

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `20ec19f` | the whole suite (complete) | 1,043 tests OK, no leaked directories | `.dev/logs/wt11b_a3_unix.log` |
| `90ad9e3` | `test_increment11b_db` (F-I11BR4-01's repair) | 56 tests OK | `.dev/logs/i11b_a4_mod.log` |
| `c6c4371` | `test_increment11b_db` and `test_overview`; the two `c11b_d196_` mutants | 103 tests OK; 2 of 2 killed | `.dev/logs/i11b_d196_mod.log`, `tests/review_mutants_result_increment_11b_d196.md` |
| `ecbcf7d` (only `tests/README.md` changes after it) | the whole suite | 1,044 tests OK, no leaked directories | `.dev/logs/wt11b_d196_unix.log` |

## 3. What to falsify, and the output

1. **Do D4 0.61 and evidence 1.63 state D-196 faithfully, and change nothing else?** Do the change maps replay?
2. **Is the owner's reading of annex R14 item 1, and of annex test T159 with it, coherent with the accepted annex 6.28 and core 6.30?** Is Claude's reading of "through `get_overview`" (a labeled pointer, not a next call) adequate? Raise a SERIOUS CHALLENGE if either is not.
3. **Does 11b at `dce85c8` realize D4 0.61 §10.7?** Does the X31(n) test discriminate, and do its mutants?
4. **Is F-I11BR4-01 resolved at `90ad9e3`?**
5. **Anything else in the delta.**

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.61, Evidence 1.63 and Increment 11b Review, Independent Round Five (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of F-I11BR4-01 and of SC-11B-01 under D-196;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (a) whether D4 0.61 and evidence 1.63 are fit for the owner to ratify, PASS or NO-PASS;
  - (b) PASS or NO-PASS for increment 11b at `dce85c8` within its stated scope, under the accepted authority with D4 0.61 and evidence 1.63 as ratified. Say what (b) depends on.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
