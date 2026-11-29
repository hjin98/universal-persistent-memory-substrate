# UPMS Owner Questions, Set 22: D4 0.61, Evidence 1.63 and Increment 11b's Acceptance (29 November 2026)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ruled on set 21 (D-195, D-196; `UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`, sha `83ffad10…`). Since then:
- **Claude drafted D4 0.61 and evidence 1.63** to state D-196, and realized it in 11b.
- **A Claude review**, not independent, found two Medium and three Low findings in the first drafts (`UPMS_D4_0_61_Evidence_1_63_Increment_11b_Claude_Review.md`). The drafts were rebuilt before any independent review.
- **Astra's round five** (`UPMS_D4_0_61_Evidence_1_63_Increment_11b_Independent_5_Astra_Review.md`, sha `8a31b421f62c9142776bdee4657ae586245ec3bcdf661523fe512affb593f4f7`) recommends:
  - **(a) PASS:** D4 0.61 and evidence 1.63 are fit for you to ratify;
  - **(b) PASS:** increment 11b at `dce85c8`, within its stated scope, conditional on that ratification.
  - She found no new finding and no SERIOUS CHALLENGE.
  - F-I11BR4-01 is resolved, and SC-11B-01 is resolved in direction by D-196.

## 1. Ratify D4 0.61 and evidence 1.63?

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` |

- **What they change from the accepted D4 0.60 and evidence 1.62.** They state D-196 and nothing else:
  - `discover` serves no similarity proposal, and states similarity as `not_evaluated` with reason `no_query_text`;
  - it names `get_overview`, labeled, as hub orientation, in its result and its rendering, counted as content, not as an offered call;
  - reading R-39 records your reading of annex R14 item 1 and of annex test T159 for this slice;
  - suppression and the evidence rows no longer name `discover` samples.
- **Review.** Each change map replays byte for byte, and Astra replayed both.
- **The annex.** Its text stays as it is; its next revision is to state the R14 and T159 reading (documentary debt).
- **Question:** ratify both, replacing D4 0.60 and evidence 1.62 as accepted-current?
- **Recommendation:** ratify.

## 2. Accept increment 11b at `dce85c8`?

- **Code:**
  - commit `dce85c80ac45dc01be70f95671dcd15736091303`, branch `upms-increment-11b` (worktree `.dev/wt11b`);
  - 11a merged at `5583336` (D-189);
  - nothing pushed.
- **Scope.**
  - `discover`: counts, unknown structure, pages, `plan_ref` re-issue, the filter bound, no proposals and the hub pointer;
  - narrowing with unexplored parts;
  - `expand` over chunks;
  - the search-side items merged from 11a.
- **Runs** (the author's; Astra checked that they apply but did not rerun them):
  - the whole suite at `ecbcf7d`: 1,044 tests OK, with no leaked directories. Only `tests/README.md` changes after it.
  - the 11b and overview modules at `c6c4371`: 103 tests OK;
  - the targeted mutants of each round, all killed: 14 in round three's repairs and 2 for D-196.
- **Stated limits accepted with it**, as recorded in `src/upms/README.md` (I-211) and the reviews:
  - a later `discover` page can be refused by a budget-limited count that stops at another checkpoint (F-11B-R3-02);
  - the summary by scope and kind can outgrow a page over many scopes (F-11B-R3-05);
  - the routed recovery defects of other operations (C-10.3-22 stays `partial`, set 19 §3).
- **Question:** accept 11b at `dce85c8` within this scope, under D4 0.61 and evidence 1.63 as ratified in §1?
- **Recommendation:** accept, if §1 is ratified. Acceptance would not merge to `main`, push or tag anything. Those stay separate requests.

## 3. Still open

- **Owner Questions 19 §3.** May Claude repair the other operations' routed recovery defects (C-10.3-22) in their own "recovery fit" increment, now that 11b is done?
- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** core §7.4 for tagged records in the E2 index.
