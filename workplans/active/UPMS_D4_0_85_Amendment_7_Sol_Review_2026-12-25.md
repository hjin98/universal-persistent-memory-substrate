# Amendment 7, draft 3 · Independent Sol review

25 December 2026 · Governing protocol SSDP 7.2.1 · D4 evidence only · GPT-6.2 Sol reviewing Claude Opus 5.6.

**NO-PASS.** Subject `UPMS_D4_0_85_Amendment_7_Draft_3_2026-12-25.md`, SHA-256 `c99de7db239441b44c24302ebef1813bd6535118ad7b2187022abe050d8829a3`. All 18 bound-file hashes match. The blockers are in the proposed evidence text and its account to the owner. No new SERIOUS CHALLENGE to accepted authority.

| Question | Verdict |
| --- | --- |
| 1. Parent obligations | **NO-PASS.** The independent exhaustive comparison and revised sample sizes are sound in principle. The population, per-route coverage and complete surviving inputs are underspecified (F-A7-01–02). |
| 2. Wrong product passes | **NO-PASS.** A wrong publication or a scan masquerading as indexed execution can survive the checks (F-A7-01–03). |
| 3. Right product fails or cannot run | **NO-PASS.** Correct pruning, candidate confirmation and capped or paged execution are conflated. The rules for representability and divided runs need repair (F-A7-01, 03–05). |
| 4. Bounded English plans at increment 20 | **NO-PASS as written.** The split and limits are permissible and disclosed. The claimed broad-plan coverage is optional, and the frozen-candidate requirement is missing from the operative note (F-A7-06). |
| 5. Sizes, plan counts and trial account | **NO-PASS.** The counts can serve as proposed fixture parameters. The owner account overstates what the trials established and omits material tuning and failure history (F-A7-07). |
| 6. E2 key expiry | **PASS.** A fresh authorized unwrap on expiry is compatible with D4. Every incomplete comparison must fail T145 (F-A7-08). |

## Findings and replacement wording

**F-A7-01 · must · Reference population and route agreement.** The reference in evidence §2.2 scans original text. Draft 3 never says how it independently gets rendering insertions or E2 fields, and “spans that production searched” can reject a lawful prune or accept an unexamined span reported as searched. An original hit can mask a lost rendering hit in the same group and cite the same range (§9.4). Replace **Reference** and the searched-span comparison with:

> At each comparison pin the same snapshot, plan, reader and analysis versions. Use §2.2 to derive eligible spans from canonical state, reconstruct renderings from canonical edits, and match E2 over canonical recorded fields and extractions. The independent matcher scans all eligible inputs. Compare per-route exact hits, representations, provenance and cited byte ranges, and the resulting exact groups. Account for each eligible input by observed posting evaluation, a sound prune or an exact delta scan.

**F-A7-02 · must · Publication oracle trusts the product’s membership.** A merge can move a surviving member into a different segment, edit a summary in place or copy an old index for a rebuild. Global membership and exact terms for each self-declared segment can still agree. Record-level equality can also hide a missing span of a multi-span record or a missing rendering. Replace **Segments, summaries and postings** with:

> Run one two-input merge per tier. Record input segment identities and span and representation membership before deletion and before merge. Hold a barrier-committed deletion in each selected input until publication, and assert that the other deletions are purged. Observe replacement by a fresh segment with exactly the surviving union. Unaffected segments retain their membership and summaries. Observe a fresh, complete rebuild from fidelity inputs at the current versions. Check published membership and delta against the canonical fixture ledger. Only the last appended eligible E1 spans and second rendering wait after merge. All eligible inputs are covered after rebuild. At both comparisons no published segment contains a deleted input. Compare exact dictionaries and postings per span and representation, including E1 positions and byte offsets and E2 identifier type and extractor version. Query a deletion-only lexical term and issue identifier for each held deletion and an insertion-only term for each rendering.

**F-A7-03 · must · Confirmation and pruning need separate checks.** A correct engine may read a posting-selected phrase candidate to reject it after positional confirmation. Removing exclusions does not fix that false failure. Conversely, the exemption for an exclusion used as an alternative can hide full scans in the intended broad plans. Replace the candidate and read rules under **What counts as agreement** with:

> For each applicable route, the harness observes actual segment prunes, posting-derived candidates and confirmation reads. Exercise at least one lawful E1 summary prune at each comparison and check every observed prune under D2 §3.3. The harness independently derives the permissible confirmation candidates from the checked version-correct postings using a conservative positive predicate. It may reduce phrases to their constituent terms and negated atoms to true. Require posting-derived candidates for every route that retains a positive restriction. The 130 broad plans must retain one on every alternative. Scan the delta separately.

**F-A7-04 · must · Complete evaluation needs an explicit execution boundary.** A correct plan with 50 hits can exceed the ordinary engine budget or produce a 30-item page with a continuation (D2 §§6–7, evidence T165). Replace “skipped or stopped by a limit” and its surrounding failure rule with:

> Run the production exact-route evaluator in the harness with sufficient work and candidate allowances. Compare the complete result before response pagination. Any skipped input, execution cut or incomplete result fails.

**F-A7-05 · must · Freeze a runnable plan manifest and make the share rule unambiguous.** Three characters do not ensure representability after normalization and analysis. “Each share” and “all shares together” give conflicting readings for (b); equal digests and individually passing shares do not prove every plan ran twice. Replace the length rule and share clauses with:

> Fix the fixture seed, capture and batch schedule, versions, plan generator and seed before product comparison. Precheck each plan’s representability on the applicable analyzer rules and all match quotas independently at both comparison states. If (c) lacks a rule under the current analyzer, specify an additional fixed product-tagged span exercising it and keep the 400 plans. Record the entire plan manifest. Each share uses the same product, test, settings and canonical fixture and yields the same logical layouts, deletions and reference expectations. Shares partition the manifest exactly once at each comparison. Apply segment-hit minima per share in (a) and (c), and to the union in (b).

**F-A7-06 · must · Require the coverage that justifies the size split.** “No limit” permits all plans in (a) and (c) to be narrow. Part (c) has only 88 selected F-ENV records and is useful for analyzer coverage. D-217 puts (b) on the frozen candidate at increment 20. Add under **Parts**:

> In (a), require at least one plan to match more than 100 distinct live records at both comparisons. Part (c) exercises all three analyzer rules at small scale. At increment 20 run (b) on the frozen candidate over all 100,000 F-ENV revisions and 10 GiB of fixture payloads, using English original-span tags and the 100-record cap at both comparisons. Full-size broad queries and full-size product language tags remain outside T145.

**F-A7-07 · must · Correct the owner’s trial account.** The first trial failed (a). The second trial used an evolving draft-2 harness before Amendments 8–10. Its successful (a)/(c) runs preceded final harness changes, and (c) did not yet assert post-rebuild hits. The full-size numbers are a tuned reference calculation against a modeled layout, not observed segment coverage. Replace the bullets through “130 and twelve” under **What the owner should know** with:

> Trial 1, draft 1: (a) failed, with two plans incomplete at both comparisons. Trial 2, adjusted draft 2 before Amendments 8–10: (a) and (c) passed their then-current checks; (c)’s post-rebuild hit minima were counted but not yet asserted. The one-tenth (b) took four starts: a tuning stop, a matcher error, a missed E2 segment, and the final failed run. At each comparison 999 complete answers agreed and a different plan was incomplete. The cause was not logged. A controlled-clock probe separately reproduced E2 expiry incompleteness. Full (b) was never run; 26–40 hours is an extrapolation from the tenth, sensitive to segment count and fixture text. The author tuned 130 alternatives, up to twelve issue numbers and end-segment allocation on the same seeded corpus. Reference-only calculation over the modeled full layouts gave minima of 12 E1 plans and two E2 plans. These trials close no part of T145.

In **Why**, replace the year estimate and its explanation with “The scaling study extrapolates about a year for the old procedure, including repeated analysis on both sides (F-FS7-04).”

**F-A7-08 · limit · Key renewal is a product prerequisite.** D4 §§9.6 and 15 retain the cache deadline and require honest unavailable coverage when the key cannot be obtained. Replace the F-T145-19 history entry with:

> Before T145 closure, separately review E2’s fresh authorized unwrap on expiry during reading, decoding and confirmation. Preserve the 60-second cache deadline, barrier invalidation and unavailable coverage when a fresh unwrap fails. In T145 every incomplete comparison fails.

## Review record and limits

**Read.** Draft 3 and its binding table, annex 6.32 R1–R6, RT3 and T145, D2 1.18 §§3–4, 6–7 and 9.4, D1 1.22 F-43–F-46, D4 0.85 §§9.1–9.6 and the relevant execution and key rules, evidence 1.89 §§2.1–2.2 and the relevant retrieval and clause rows, accepted amendment loci, D-206/D-208/D-209/D-217/D-221, the F-ENV generator, both trial records, the scaling study’s T145 section and integration check, and the draft-2 same-family review’s T145 findings. Earlier drafts informed lineage only.

**Material findings and null envelope.** F-A7-01–07 are the material findings. Read-only searches and digest checks supplied document evidence and yielded no separate findings. No agents were used. I reviewed realized results as reported for the two trials, their probes and the scaling study. I produced and ran no realized product results. Trial logs, raw per-plan traces, the draft-2 trial test and its change list, the merged product, post-Amendment-10 feasibility, and full-size execution remain outside this review. No result here closes a case or validates its runtime estimate.

**Variants.** One amendment variant evaluated, Claude’s draft 3 descended from draft 2. Reported results cover two predecessor trial lineages from the same author and base `667c022`: draft 1 and adjusted draft 2. The latter includes four starts at one-tenth size and the reference-only full-size calculation. The plan counts were selected for fixture coverage on reused seeded data without holdout. I evaluated no new test, product or parameter variant.

**Recorded D1/D2 tensions.** I searched active closure and review records, W-22, ratifications and semantic history for D1 F-43/F-44/F-46, D2 §§3.3–3.4/9.4, RT3/T145 and trial/scaling finding IDs, including the D-205/D-207 reviews on the local authority branch. D-209 settles SC-16C8C-01/F-080-01 on D1 F-46.3. D-205 review round 3 records the stale-generation repair (F-D205-R2-02) against D2 §3 and R6. F-CT5A-02 concerns W-23 and the former `Hani` analyzer, addressed for shared-script text by D-221. F-W22-02/F-FS7-04 concern evidence sizing, and F-T145-19 concerns product completion. I found no unresolved tension in the relied-on D1/D2 clauses. Remote issues, private records and unsearched refs are outside reach of this review.
