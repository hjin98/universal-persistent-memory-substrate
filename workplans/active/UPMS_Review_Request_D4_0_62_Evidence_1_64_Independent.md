# UPMS Review Request: D4 0.62 and Evidence 1.64, the Recovery Fit (Independent)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review two candidate texts and decide as stated in §3.** Claude wrote both; your review is the independent one. No same-family review preceded it. The code that realizes them (increment 11c) is being written by GPT-6.2 Sol and will be reviewed separately by a Claude reviewer; it is **not** in scope here.

## 1. The texts and their authority

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` | `873b2785c53d9a9e64deebf80cc76270ff703093373d9602deda1514d1be9738` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62_Change_History.md` (10 edits from 0.61) | `5f70578a5dec999bae9045a22a0e14fd3f03e67788b76ba71a0317dc6672cc1c` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` | `9583b14a41f5dca16d5c72803aafd15fb4916d191d2b9e4519269e66ab83ea79` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64_Change_History.md` (11 edits from 1.63) | `a1b094b69538a4b0f5973962b57096e74035e6a16cd2fbe2236c788db19ed34e` |

**Predecessors, accepted-current (D-197):** D4 0.61 (`c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c`) and evidence 1.63 (`f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e`), in `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md` (`3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d`).

**The owner's decision** D-199 (`UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`, `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e`) lets Claude repair the recovery defects that D4 0.61 reading R-37 routed (SC-I11AR7-01, F-I11AR7-01; evidence row C-10.3-22 `partial`). It says a contract change goes into a D4 revision.

**Parents, unchanged:** core 6.30 with annexes 6.28 and 6.7, D2 1.14 and D1 1.22, as `AGENTS.md` names them.

## 2. What the revision does

- **§10.3 and §10.10:** every next call of every agent-facing result carries the request's `task_ref`. Every recovery call (the one call of an envelope-only answer in which nothing fits, or of an envelope too large to send whole) fits the 256-token envelope with a `task_ref` at its bound. It carries only fixed or bounded fields, no continuation token and no argument list that varies in number. A continuation call need not fit, as for `search`.
- **Reading R-40:** so a recovery offered on a later page starts at the first page, and the earlier pages are sent and charged again.
- **§12.6 and §19:** `delete_preview{preview_ref, task_ref?, max_content?}` re-delivers, from its first page, a recorded preview the caller's session was answered with. It is session-bound, commits nothing and keeps the confirmation-token rule. It is the recovery of every preview, a fresh preview's included.
- **Reading R-37** states the fit for the other operations. It also names a defect Claude found while scoping: `get_history` and `get_evidence` copied the request's continuation token into their recovery.
- **§25:** the trigger for R-37's routed repairs is replaced by one for R-40.
- **Evidence 1.64:**
  - case Q3-9 (RF-1), with trajectories (a) to (h) and its mutants;
  - C-10.3-22 becomes `covered`;
  - a new row C-12.6-31 for `preview_ref`;
  - the section map and Appendix B's counts are updated.

## 3. What to falsify, and the output

1. **Do the change maps replay byte for byte?** Do the texts change only what D-199 and R-37 require?
2. **Is the rule coherent with core 6.30 §10.4.2** (next calls, the envelope, task attribution) and with D2 1.14's task-budget accounting? Here a restart re-sends and re-charges earlier pages.
3. **Is `preview_ref` sound?**
   - Binding: to the principal and session.
   - Indistinguishable refusal (§7.2).
   - It commits nothing and creates no record.
   - Confirmation-token issuance stays "only after every page was released" (core §12.3 and T84/T153 as D4 states them).
   - Bulk, historical and restored previews, and fresh previews of cancelled scheduled deletions.
   - Any confidentiality or replay hazard.
4. **Is the rule complete?** Is there an agent-facing operation or next-call kind it misses, or one it covers that cannot satisfy it without another contract change? Check against D4 0.62 §10.8, §10.10, §11, §12 and §19.
5. **Does Q3-9 discriminate?**
   - Its oracles must be derivable from D4 0.62, not from an implementation.
   - Its mutants must be killable.
   - C-10.3-22 and C-12.6-31 must be correctly stated, and the Appendix B counts must be right.
6. **Anything else in the delta.** Raise a SERIOUS CHALLENGE if accepted parent authority is contradicted, or if the texts are materially ambiguous or unrealizable.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.62 and Evidence 1.64 Review, Independent (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.62 and evidence 1.64 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
