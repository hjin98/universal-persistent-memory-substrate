# Amendment 7, draft 4 · Second Sol review

25 December 2026 · SSDP 7.2.1 · D4 evidence only · GPT-6.2 Sol reviewing Claude Opus 5.6. The draft incorporates wording from my first review, which limits independence for that wording.

**NO-PASS.** Subject `UPMS_D4_0_85_Amendment_7_Draft_4_2026-12-25.md`, SHA-256 `023f6a721dbbc27fe8a67a512145b29f0967e09a10d549821c18b8c364c9179b`. All 19 bound-file hashes match. The old T145 row occurs once.

| Question | Verdict |
| --- | --- |
| 1. Prior findings and changed phrases | **NO-PASS.** Independent E2 extraction is right. The proposed observation of indexed execution needs a stronger witness. See the dispositions below. |
| 2. Wrong pass, right fail, full size | **NO-PASS.** The source exposes places to observe the required behavior. The current checks admit false passes, an avoidable merge-fixture failure, and plans that can drive full scans at full size. F-A7-09–13 and F-A7-16. |
| 3. Owner’s trial account | **NO-PASS.** The recorded trial outcomes are accurately summarized. The account omits demonstrated escapes of draft 2 and presents an existing renewal path as future work. F-A7-14–15. |
| 4. Internal consistency and ratification | **NO-PASS.** Repair the evidence wording before ratification. The D-217 split and D2 §9.4 comparison remain compatible. |

**Prior findings.** F-A7-01 closes for the reference definition, with the rendering witness still open. `e2.py:28–66,75–86` reads recorded fields and persists rule extractions as postings. `index_reference.py:243–301,315–334` independently extracts identifiers and distinguishes rendering hits. F-A7-02 remains open for publication and F-A7-03 for read attribution. F-A7-04 closes for treatment of incomplete answers, with the comparison boundary still open. F-A7-05 closes for prechecks, plan freezing and the share partition, with version binding still open. F-A7-06 closes for sizes and the frozen candidate, with cost control still open. F-A7-07 closes for the earlier numerical and run-history corrections, with the omissions below. F-A7-08 closes as a requirement to preserve expiry and incomplete coverage, with its implementation status corrected below.

## Findings and replacement wording

**F-A7-09 · must · Opening postings is insufficient.** E1 selects span refs internally (`index.py:699–724`). E2 selects locators per atom and confirms them separately (`e2.py:185–212,240–268`). Neither returns its candidate list. A product can open postings and judge sibling spans from the same record's payload after one legitimate read. Record-level observations pass. A rendering legitimately reads its cited source span (`index_jobs.py:249–286`). Replace the read and coverage rules with:

> Exercise one or more lawful E1 summary prunes at each comparison and check every actual prune under D2 §3.3. For each eligible span and route, observe a sound prune, use of that segment’s postings to select spans for confirmation, or an exact delta scan. For positive-restricted routes, each logical span and representation read or judged for confirmation must be permitted by a conservative positive predicate over the independently checked, version-correct postings for that route. Rendering confirmation may also examine its cited source span.

**F-A7-10 · must · Purge can edit a summary in place and pass.** A purge can edit a non-merge segment holding a deleted span and leave its surviving dictionary and postings exactly right. That segment is affected, so the current unchanged-segment rule misses it. T145 owns this check under evidence C-9.3-7. Also, a held multi-span deletion can leave a sibling in a third segment even when the merge is correct. The product refuses merges once a deletion in the scope is `purging` (`index_jobs.py:783–786`). Replace the held-deletion sentence and the first three publication sentences with:

> Hold the selected deletions after the barrier and before live purge starts. In each tier, the selected inputs must contain all indexed spans and representations of the held deletions. Purge the other deletions. Across purge and merge, check that each affected segment is retired and its replacement, if any, has a fresh identity and exactly the surviving membership. For the merge this is the surviving union of both inputs. Unaffected segments keep their identities, membership and summaries.

**F-A7-11 · must · Observe the production groups.** `index_jobs.py:288–302` returns route execution, while `search.py:1276–1297,1368–1376` assembles the result groups and applies a separate fixed candidate cap at lines 1405–1412 and 1458–1489. A harness can pass by grouping correct evaluator output itself while production loses or misgroups a rendering. Replace the first two Agreement sentences with:

> Exercise the production exact-route evaluator and production exact-group assembly on the pinned population. In the harness give both stages enough work and candidate allowance to complete. Compare their complete per-route hits, representations, provenance, cited byte ranges and exact groups before pagination.

**F-A7-12 · must · Bind analyzer authority before choosing plans.** The export's `analyzer.py:16,67–73` is version 1 and sends `zh/Hani` to fallback. D-221 requires a new analyzer identity and Chinese analysis for that tag. Both sides can otherwise pin the export's stale rules and agree. Replace “versions” in Plans and the supplemental-span sentence with:

> Fix the analysis and extractor versions required by the accepted specification, including Amendment 10. If a rule is missing from (c), fix an additional product-tagged span in the fixture before capture, and keep the 400 plans.

**F-A7-13 · must · The hit cap does not bound confirmations.** In (b), `(fixture AND NOT fixture) OR ((n1 OR … OR nk) AND NOT absent)` can meet the hit and positive-alternative quotas while admitting nearly every span for confirmation. E1 treats each negated atom as possible (`index.py:326–332,716–724`). Add to Plans:

> In (b), apply the 100-record cap to permissible published E1 confirmation candidates as well as exact hits, at both comparisons. Record the planned E1 delta size separately.

**F-A7-14 · must · Update the owner's key and mutant account.** E2 already requests fresh authorized unwraps for select/decode and confirmation (`e2.py:170–212,236–256`). P8 introduced this path and P18/P22 revised its failure handling. This source review establishes no full-size completion. Trial 2 also reports that absent E2 path postings and a dropped merge member passed the checks required by draft 2 (F-T145-12–13). Replace the renewal heading and paragraph, and add the trial sentence:

> **E2 renewal and closure.** The merged code implements fresh authorized unwraps on expiry during reading, decoding and confirmation. Before T145 closure, verify renewal and honest unavailable coverage on the candidate, with the 60-second deadline and barrier invalidation preserved. Every incomplete comparison fails.
>
> Trial 2 found that draft 2's required checks missed absent E2 path postings and a merge that dropped a member.

**F-A7-15 · limit · Scope the runtime estimate.** Trial 2 extrapolated one predecessor run from a tenth-size store. The added checks, repeated stores for shares and the evidence §7 mutation runs are outside that estimate. No full-size memory or runtime for the final checks was measured. Replace the full-size trial bullet with:

> Full (b) has never run. The 26–40 hours extrapolate one unshared draft-2 run from one-tenth size. The draft-4 checks, extra share stores and mutation runs were unmeasured.

**F-A7-16 · must · Require the rendering-masking trajectory.** The unique-word query can hit the rendering alone. A product can still discard its insertion fact only when the original also matches, and the named mutant never triggers. Add to Plans:

> For each rendering, include a plan that must return both an original-text hit and an insertion-backed hit citing that same original span at each comparison.

## Review record

**Read.** Drafts 3–4 and the first Sol review. D1 1.22 F-43–46 and F-50, D2 1.18 §§3–4, 6–7 and 9.4, annex 6.32 R2/R4–R7 and RT3/T145, D4 §§7.1, 9.1–9.6 and 15, evidence §§1–2.2, 4.3 and 7 and the affected clause map, the applicable amendments and D-206/D-208/D-209/D-217/D-221. Traced the F-ENV generator and the merged analyzer, reference, index, worker, purge and search paths. Read the trial records, scaling study and integration check, same-family reading and P8/P18/P22 records. The trial script and change list informed feasibility only.

**Material findings and null envelope.** F-A7-09–14 and F-A7-16 are the material findings, including those from source inspection. Digest and text checks found no additional defects. No agents. I produced and ran zero product, mutant or probe results. I reviewed prior realized results as reported, without raw logs or per-plan traces. The findings apply to the bound draft and inspected export. Full-size feasibility, resource use, current-candidate agreement and closure remain unverified.

**Variants.** One newly evaluated amendment variant, Claude’s draft 4 descended from draft 3, with draft 3 used for comparison. One merged source export inspected. Two historical trial lineages were reviewed through their reports, drafts 1 and adjusted 2 on base `667c022`. Trial 2 included four one-tenth starts and a modeled full-size layout. Zero new executable variants.

**Recorded D1/D2 tensions.** Searched active review and closure records, W-22, semantic history and local authority refs for completeness and absence (F-43–46), rendering attribution (F-50), covering and current-version summaries (D2 §§3–4), and independent agreement (D2 §9.4). Found D-209's disposition of SC-16C8C-01/F-080-01 on unprocessed spans, the stale-generation repair F-D205-R2-02, and the shared-script issue F-CT5A-02 answered in authority by D-221. F-W22-02 and F-FS7-04 concern scale evidence. D-208 resolves SC-D205-R3-01 for comparative inference, outside this deterministic case. No new SERIOUS CHALLENGE to accepted D1 or D2 surfaced. Raw trial records, private or remote issue records and unsearched refs were outside reach.
