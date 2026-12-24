# Amendment 4, Draft 5 · Sol Review 5

**NO-PASS for owner ratification.** The worker fence contract is repaired. Its evidence still permits a pass without checking both acknowledgement bindings or proving that the worker discarded dependent plaintext before clearance.

SSDP 7.2.1 · Export baseline `940e88f` · `UPMS_D4_0_85_Amendment_4_Draft_5_2026-12-24.md` SHA-256 `bc308633daadf04face78f0c39354278d4ec0003621487b15546b5e5f8775e0b`

| Finding | Verdict | Draft 5 disposition |
| --- | --- | --- |
| F-A4-23 | **PASS** | Binds the acknowledgement to the worker process, barrier epoch and affected leases. Retains dependent-plaintext discard, late-reply exclusion and confirmed process exit. |
| F-A4-24 | **NO-PASS on evidence** | Adds the named-input refusals and the independent authorization/registration race. It copies Review 4’s wording, including an `or` that permits testing just one acknowledgement mismatch. See F-A4-26. |
| F-A4-25 | **PASS** | Preserves every other ENC-1(h) fixture and X31(i)’s `compiler_version`, path and issue assertions. The exact coordination hit, canonical `key_ref`, protected field and same-label decoy checks survive. |

## Required replacements

**F-A4-26 · NO-PASS · Point 1, ENC-1(i) acknowledgement binding.** A run that exercises only the wrong-process case can pass even if an acknowledgement from the right process for an earlier epoch clears the current fence. Replace the sentence beginning “Present a drop acknowledgement” with:

> With the affected leases held fixed, present two invalid acknowledgements in separate cases. Use another registered worker process with the current barrier epoch, then use the bound process with an earlier epoch. Require the current worker fence to stay in force in both cases.

**F-A4-27 · NO-PASS · Point 1, S-7 and ENC-1(i) worker clearance.** The inherited key-cache checks and the late-reply installation check can pass while the cooperating worker retains dependent plaintext or uses a late reply without caching it. Replace the shared instruction beginning “Hold an authorized reply” with:

> Give the cooperating worker an affected lease and dependent fixture plaintext. Require both to be gone before its acknowledgement clears the worker fence. Separately hold an authorized reply across the barrier and require that the worker neither installs nor uses it after clearance.

The simplification introduced no new loss from Review 4’s requested wording. Optional wording for Point 1 is to quote the complete replacement KMS row in §3.2 so the retained credential-custody clause is explicit.

## Examination and limits

Read Drafts 4 and 5, Reviews 3 and 4, the verified `draft-4-to-5.diff`, the affected D4 0.85 and evidence 1.89 clauses under D-209–D-212, and relevant portions of D1 1.22 and its accepted F-46.3 reading, D2 1.18, core 6.34, annex 6.32, and profile §3.7. Compared two Claude text revisions in one lineage. The verdict applies to Draft 5.

Searched D1 F-43/F-46, D2 §§3.4, 5 and 7.2, and B20/I-208 for exact-route, unevaluated-delta and hidden-key coverage tensions. Found the same-stop and readable-keyless issues F-I11AR2-01/02 and their recorded 11a repairs, the F-11B-R2-09 evidence gap, F621-01’s resource qualification in T148/T167, and D-209’s disposition of SC-16C8C-01. D-208 lifts the comparative-method suspension and records F-D207-R3-01 as editorial. No new D1 or D2 conflict was found. Live issues, private correspondence and the full predecessor archive were outside reach.

F-A4-26 and F-A4-27 are all material findings, including from the static tool checks. No agents were used. I produced, ran and reviewed no realized results. The null envelope covers tests, mutants, executed variants, held-out data, timing, worker eviction and restart, installed behavior, and full-size qualification. The local skill files were outside the permitted read scope. This report is the only file written.
