# UPMS increment 16c · P97 implementation report

27 December 2026 · SSDP 7.2.1 · Codex (AI) · For independent review

## Changes

D-246 draft 5 and D-248 draft 4 govern with D-242–D-245 and D-247. The drafts and base texts match their ratification hashes. Delta against the P97 base is **533 lines added, 96 removed** in `src`, including README. Relative-path SHA-256 over Python and SQL under `src` is `8bcdc26705fa68cbb2976d4f3b0c77f872918e6c46c0f9df2183615c5190f4b1`.

- Amendment 3 adds language ranges and narrowing intersections, full-width formula signs with original error positions, the absence hint and the per-passage notice. V-10 changes sentence stops for new identification and binds I-12/v3. W-56 checks the existing underscore rule. Compiler 5 refuses older continuations and recompiles authorized reissues.
- Amendment 6 adds separately encrypted signs to E1, with up to four code points per flank. The check binds the segment, revision, whole ordered run, current generations and comparison identity. Unresolved borders can affect term, phrase and unrecorded reference answers under either polarity, including when classifying a later proposal. Repeated redactions carry known prior gaps. Physical purge removes affected entries. README calls for one existing-route E1 rebuild. No SQL migration.
- F-CH-03 handles Unicode punctuation around whole names and record identifiers, normalizes new declarations and uses the existing backfill for old lookup keys. F-CH-04 keeps the cited bytes inside the excerpt when the match fits its layer limit.

## Evidence

Baseline witnesses reproduced both CH defects and the false exact zero. The oracle found a sign-builder defect at a whitespace-plus-mark cluster and now checks the repaired rule. Seed 970110 gave 47,311 exact crossings in 10,000 texts with zero missed signs. T167 held visible projections equal and reported the injected resource cutoff without exposing the hidden reference or its border metadata.

**Disposable measurement.** PostgreSQL 16.15 over TCP, 24 synthetic notes, 96 spans, one E1 segment, one exact-negative formula, six warmups and 30 timed daemon calls per layout, embeddings disabled. Logical ciphertext was 26,737 and 34,814 bytes (**+8,077**), excluding database page and filesystem overhead. Median was 107.581 and 106.542 ms (**−1.039 ms**), with p95 of 124.978 and 119.258 ms. An earlier run gave **+13.258 ms** median. Both runs preceded the last continuation and proposal-notice fixes. Sequential phases on the shared host leave the latency effect unresolved.

**Regression and faults.** P97 (28), lifecycle (36), index (50), waiting (72), discover (62), restore (63), P86 (21), overview (100), overview replay (2) and reference chunker (58) passed in whole-module runs or reruns. The first 327-test run exposed the context compiler import and the old T147 oracle. Both were corrected. The opt-in two-file 2 GiB test passed. All planned module runs could use their required sockets. Logs are under `scratch/logs/`. All 43 P97 faults were killed at named assertions. All 4,830 anchors passed.

T147 and waiting cases Q4-7(c), Q4-7(d) and Q4-8(e) follow D-248 §9.1’s “An unresolved border leaves the affected atom unknown on incident spans without a confirmed hit, under either polarity and also where postings are pruned.” P86 follows D-246’s “Refuse incompatible continuations and recompile authorized reissues.” Seven old anchors were relocated and the obsolete compiler-survival fault was retired.

## Open and evidence limits

- **SC-P97-01, D4 §§8.3 and 14.6.** Deferred work stays held on an old binding. A finished review clears containment, after which `RestoreReview.prepare` refuses a refresh. Proposed wording is “The re-authenticated owner may renew the processor binding of a scope previously released from containment. Deferred work resumes after approval of the exact current binding.”
- **F-P97-02** records the broad-run daemon background exception at `publication_ready`. **F-P97-03** records the D187R-2 orientation budget failure before population in both P97 and base-tree runs. **C-9.1-15, F-CH-01 and F-LEAD-E2-01** remain open for border reading. **Q-CH-1** remains open for names joined to other words.
- **Null and lineage.** One P97 implementation lineage used 43 single-fault variants and two measurement treatments on the same synthetic corpus, with entries disabled and enabled. The oracle shares Unicode tables with the program. The seed and fixtures were reused for debugging. The full W-110 fence and entry-state matrix, legacy gap recovery, P91/P96 integration and pilot-scale qualification were outside this evidence.
- **Tensions.** Searched D1 1.22 F-44–46 and F-54, D2 1.18 §§3–4 and 7, D-208/D-209, D-245/D-248, the CH review and T167. D-208 retains F-D207-R3-01 (Astra, editorial). Codex Sol’s F-A6d-07–10 and -12 informed ratified corrections. F-A6d-11 and F621-01 retain the timing residual. I did not reach the primary F-LEAD-E2-01 or hosted issue history. No delegation.
