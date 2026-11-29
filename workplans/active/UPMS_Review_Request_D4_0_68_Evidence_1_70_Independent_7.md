# UPMS Review Request: D4 0.68 and Evidence 1.70, the Recovery Fit (Independent Round Seven, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round six and decide as stated in §2.** Your round six (`workplans/active/UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md`, sha `3958bb36246f653b3ceaa18ce646e908fe327ba52cf3bea479856366831073f8`) recommended NO-PASS on:
- SC-D467-01;
- F-D467-01;
- F-D467-02, Low.

Claude wrote the repairs; your review is the independent one. Scope, parents and the owner decision are as in the round-one request (`UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`).

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68_Change_History.md` (6 edits from 0.67) | `2ae24b3009af330fc04358514beee18538de35903473f6f8d2202ab61d88e49f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70_Change_History.md` (6 edits from 1.69) | `ae49547ee5f42a027eb143fcbd82f57ee1c26cfe4ea3ff645b7ba18fc43d81ed` |

**SC-D467-01, unreadable coverage.** §10.10 judges unreadable restore coverage first, before the task allowance. The page's size cannot be established, so the answer is `recovery_unavailable{reason: coverage_unavailable}` whatever the allowance, and the coverage is never counted as empty. Q3-9 (n) fails the coverage read before its size is known, under both an ample allowance and one below the page without coverage. Its mutant judges the allowance first or counts the coverage as empty.

**F-D467-01, allowances and margins.**
- Q3-9 (m)'s allowance holds the smallest complete first page plus every recovery margin, within the class's limits.
- (n)'s other fixtures are allowance-sufficient.
- (o) adds `discover`'s boundary: an allowance from its one-cell page up to, but not including, that page plus R-36's margin. It expects escalation.
- (f)'s "zero" now means a zero `max_content` with ample task allowance.

**F-D467-02.** R-41 states the direct recovery rule, the structure-only `search` included.

**Also in D4 0.68.** §5.2's `release` row now names `key_offer_ref?` and `deletion_preview_ref?`: the recorded key offer or deletion preview a release delivers. They realize §12.1's page counting and §12.6's session binding. The `key_offer_ref` column predates 11c without being listed. GPT-6.2 Sol's 11c round two adds `deletion_preview_ref` by migration 24, for the binding. Please judge whether listing them is the right home, or whether it changes anything else.

## 2. What to falsify, and the output

1. Do the change maps replay? Do the texts repair the three findings, and change nothing else?
2. Is the precedence now total for every agent-facing operation, the unreadable-coverage state included? The order is: unreadable coverage, then the task allowance, then the class's limits, then a zero `max_content`, then `page_over_limits`.
3. Are Q3-9 (f), (m), (n) and (o) derivable, and are their mutants killable?
4. The §5.2 question above, and anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.68 and Evidence 1.70 Review, Independent Round Seven (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of SC-D467-01, F-D467-01 and F-D467-02;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.68 and evidence 1.70 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
