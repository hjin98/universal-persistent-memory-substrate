# UPMS increment 16c · P86 · 27 December 2026

**Basis.** SSDP 7.2.1, D-242 (D4 0.86 and evidence 1.90), amended core 6.34, annex 6.32 and D2 1.18. Four pre-edit probes reproduced F-CG-01 to -03. Build for Claude review. [Input and source hashes](../../scratch/logs/p86-bindings.log)

**F-CG-01.** Compiler 4 resolves literal IDs against the release snapshot. Only readable records or keys take the identifier route. Unreadable and absent targets give the same lexical plan. Deleted and redacted originals follow that path without redirecting to a replacement. A continuation retains the decision and refuses a changed resolution. A re-issue retains the decision under current eligibility. An interrupted resolution releases no guessed exact items. Explicit Boolean formulas and quoted phrases stay lexical. Alternatives compile like the main phrase. Semantic text reaches only similarity. I-202 now says which IDs leave the lexical phrase.

**Two design forms.** Resolve-first uses one bounded authorization batch and one exact path per literal. Always searching the literal and adding the readable target would also require the eligibility check. It would return citing notes for already-resolved IDs and keep one extra predicate per resolved literal, increasing postings work and potentially page size. Resolve-first preserves I-202's conjunction over unresolved words. Matched fixtures agree on visible plans, counts, stored decisions and metered work. Physical timing remains a separate R5 measurement.

**F-CG-02.** An incompatible A part is reported only where it covers eligible spans missing served-version coverage. The A watermark uses served parts. Both versions now allow absence when fully covered. Proposed §9.3 clarification. “For eligible spans with no published coverage of the plan’s version, scan their incompatible coverage from canonical text or report it unevaluated.” Retire old parts after ratified adoption, full coverage and an owner-set rollback interval. Retention remains open with F-CG-05.

**F-CG-03.** Eligibility cuts make span and n-gram counts lower bounds, and leave und_share and confidence_range unknown. Interpretation and coordination availability counts follow their own coverage. Readable unavailable values still count in the coordination population. Fixed the envelope-only search total, the discover cell total and expand’s unevaluated endpoint and ambiguity counts. F-CG-03 still has open cross-route evaluated-span accounting, partial unexplored cell totals and implicit statuses in skipped and other page counts. [Count audit](../../scratch/p86-count-audit.txt)

**Evidence and limits.** Source delta +133/−46. The orientation test exposed a separate resolver allowance. Resolution now shares the window’s remaining deadline. F-CG-04 (daily limits), F-CG-05 (dual service), F-CG-06 (queue/window) and F-CG-07 (mixed chunks) remain open. Searched I-202/I-204/I-205, D4 readings, D-242 and conformity records. Found the R7.5/D2 §5 versus D4 §9.7 tension and the R-46/D1 F-46.3 reading. Full upstream reviews, D-242 C1–C3, production-scale timing and unrelated maintenance telemetry were outside this pass.

**Runs.** Four baseline and four post-change probe tests. P86 15/15, increment11a 91/91, increment11b 62/62, increment10b 61/61, increment16c8a 47/47 and the matched-key/expand checks 11/11. Both TCP and short-path Unix fixtures ran. Eighteen P86 source mutants descended from the fixed build and each failed its intended assertion. All 4,592 anchors are valid. The reference matcher, full repository suite and production qualification did not run. [Run log](../../scratch/logs/p86-run-summary.log)

**Broader run.** The 166-test run found a stale hidden-key echo assertion, corrected and passed on rerun. BK11g missed its restore checkpoint and BK11 found a synthetic credential marker in retained storage. Both failures reproduced on P86 and the pre-edit source overlay. The rechecks also matched logged scratch-path words in the fixture scan. Those archive findings remain with the archive owner. [Broader run](../../scratch/logs/p86-waiting-and-coverage.log)

## Round 2

**Findings.** Four pre-edit probes reproduced F-RP86-01 and -02. The offered re-issue returned a citing note for one readable ID and false absence for an uncited readable ID. Agent and owner searches reported absence for cited release, processing and control IDs. The probes also reproduced the compiler-number refusal and the compound and qualified ID behavior.

**F-RP86-01 and -02.** The sealed draft records the literal IDs awaiting resolution before offering anything. A completed lookup clears the mark at release. A re-issue retries the unfinished set, retaining earlier completed decisions. A cut supplies no exact answer. Resolution uses canonical span, coordination and key coverage, with the same reader authorization and snapshot. Records outside those exact-route inputs remain lexical. I-202 now says the record has to be searchable. Source delta for this round was +44/−17.

**F-RP86-05 and -06.** The compiler identity comes from one constant. Compatible old pages reproduce either fingerprint form. Changed routes still require a restart. A pre-mark plan re-issued at current eligibility checks its literals again because the old record cannot establish completion. A continuation cut in resolution reports work_budget.

**Limits.** F-RP86-03 remains the permitted filter exclusion of a readable resolved target.  
F-RP86-04 remains the partial context result when the alias lookup cuts off identifier resolution.  
F-RP86-07 remains the archive fixture’s socket-length limit. Round 2 used a plain short temporary directory.  
F-RP86-08 stays open. A compound or typed ID grammar needs rules for mixed resolved and unresolved units. A punctuation-only rewrite would change I-202’s lexical fallback.

**Variants and null envelope.** Three source variants ran. The round-one source reproduced the findings. Claude’s patch promoted a formerly unresolved ID after a later cut, replacing its citing note with the newly readable target. This build preserves the earlier lexical decision, records the draft before delivery and checks the exact-route inputs. No timing qualification, archive restore, reference matcher or full repository suite ran in round 2.

**Round 2 runs.** Six post-edit probes passed, including the retained filter, context and socket limits. P86 and both hidden-key cases passed 23/23. Whole-module runs passed 91 search, 72 waiting, 19 lookup, 74 search and other reads, and 55 context tests. All seven new mutants failed at their intended assertions. All 4,599 anchors are valid. [Runs and variants](../../scratch/logs/rp86-run-summary.log) · [Bindings](../../scratch/logs/rp86-bindings.log)
