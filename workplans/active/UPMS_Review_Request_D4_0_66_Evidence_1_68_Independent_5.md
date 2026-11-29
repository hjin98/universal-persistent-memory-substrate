# UPMS Review Request: D4 0.66 and Evidence 1.68, the Recovery Fit (Independent Round Five, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round four and decide as stated in §2.** Your round four (`workplans/active/UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md`, sha `ee9262e6604ba2c067632ba6092940b4dec9b3c56cc23f9a12a72985cd7e202a`) recommended NO-PASS on one Medium finding, F-D465-01. It found SC-D462-01, F-D464-01 and F-D464-02 repaired, and no SERIOUS CHALLENGE. Claude wrote the repair; your review is the independent one. Scope, parents and the owner decision are as in the round-one request (`UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`).

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66.md` | `76fdf36262de1cfca0daa344d710e6f3107dc0a3f2c933c3d1c4a2c14c010611` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66_Change_History.md` (8 edits from 0.65) | `0b2a32d28500f632d4674eeed4d96fd6aeca4453a1630018387e5c1cb31f0535` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68.md` | `039c60e03b515cae0bd24f47256eeeaff6d0a385f97732bdcc32fcace7906b6c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68_Change_History.md` (7 edits from 1.67) | `c7beaf3eb45c7179001f908a9ef8a6ca2c9c12a3855681b9e307bfa7bb9856d2` |

**F-D465-01** is repaired along the lines of your proposed statement:
- **§10.10, "A way forward, or why there is none."** An envelope-only answer offers the cheapest recovery whenever one is available.
  - **A zero `max_content`** is not by itself a reason to offer none. Where the class's limits and the task allowance hold the first page, the answer offers the recovery that a too-small positive bound would get, keeping `task_ref`. A spent allowance follows §10.6's escalation.
  - **Where no call can help,** the envelope states `recovery_unavailable{reason}`: either `page_over_limits` or `coverage_unavailable`, the latter when the restore coverage of §14.4 step 4 cannot be read or exceeds its bound.
  - It never drops required coverage, and never offers the request it answers again unchanged.
- **Elsewhere in D4.** §10.5 lists the field; §10.7, and `search`'s "no class holds" case, state it; reading R-41.
- **Evidence.** Q3-9 (m) covers a zero `max_content` with allowance for five operations, and (n) the terminal states. There are four mutants and a new row, C-10.10-21; Appendix B now counts 781 rows.

Your sentence about "any available narrower request or required owner/operator action" was not adopted as an obligation. A narrower request is not forbidden beside `recovery_unavailable`, and R-41 names an operator action as a reopen trigger.

## 2. What to falsify, and the output

1. Do the change maps replay? Do the texts repair F-D465-01, and change nothing else?
2. Is the new bullet coherent with the zero-allowance rule of §10.10, with §10.6 and with the per-operation recoveries? For example: is "the recovery it would offer at a positive `max_content` too small for that page" well defined for every operation?
3. Are Q3-9 (m) and (n) derivable, and are their mutants killable?
4. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.66 and Evidence 1.68 Review, Independent Round Five (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of F-D465-01;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.66 and evidence 1.68 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
