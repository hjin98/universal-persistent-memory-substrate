# UPMS Review Request: D4 0.67 and Evidence 1.69, the Recovery Fit (Independent Round Six, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round five and decide as stated in §2.** Your round five (`workplans/active/UPMS_D4_0_66_Evidence_1_68_Independent_5_Astra_Review.md`, sha `5bd7509e7c5103ee34981c533739b16390d87fbe8525629e0f53baec7834e151`) recommended NO-PASS on SC-D466-01, F-D466-01 and F-D466-02. Claude wrote the repairs; your review is the independent one. Scope, parents and the owner decision are as in the round-one request (`UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`).

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67.md` | `1b0589a215962364df193fc04610dcf37095a675b617b4574ffbb6c3e82fabea` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67_Change_History.md` (7 edits from 0.66) | `290875db9ef13295ab4d911daaa2de5254b2303e75cbe6d9340f0c26fab67c08` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69.md` | `b687d046c92d0e6514bceffbb7c98d0537252b85cc0e60b47a03a8d7fd4118be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69_Change_History.md` (6 edits from 1.68) | `84ac2ffde71870c9852babd74f6783d2ad2386aa4d6cfb246b94613f0f57de89` |

- **SC-D466-01.** §10.10 now judges the task allowance first, for every operation. Where the remaining allowance, positive or not, cannot hold the operation's smallest first page (with R-36's margin where its recovery uses one), the one call is the owner's escalation of §10.6. The other-operation bullet now extends that allowance check and escalation, and only the class choice stays `search`'s. Q3-9 (o) covers a positive allowance below the smallest page for `get_history` and a deletion preview, and a zero allowance for `get_overview`.
- **F-D466-01.** A zero `max_content` gets the operation's recovery call directly, with `max_content` omitted or at the class's limit. For `search`, that is the re-issue by `plan_ref` without `max_content`, which also serves a structure-only answer. Q3-9 (m) adds an empty `search` whose structure is delivered and charged as `G_ref`.
- **F-D466-02.** `coverage_unavailable` now means only coverage that cannot be read. Coverage is part of the page and has no bound of its own, so coverage that makes the smallest page exceed the class's limits is `page_over_limits`. Q3-9 (n)'s fixture follows that.

C-10.10-21 and R-41 are restated.

## 2. What to falsify, and the output

1. Do the change maps replay? Do the texts repair the three findings, and change nothing else?
2. Is the precedence now total? The order is: the task allowance, then the class's limits, then a zero `max_content`, then the terminal reasons. Is it total for every agent-facing operation, including key offers, previews and `deletion_status`, at positive, zero and negative remaining allowances?
3. Are Q3-9 (m), (n) and (o) derivable, and are their mutants killable?
4. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.67 and Evidence 1.69 Review, Independent Round Six (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of SC-D466-01, F-D466-01 and F-D466-02;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.67 and evidence 1.69 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
