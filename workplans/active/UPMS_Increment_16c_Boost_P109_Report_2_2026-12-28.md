# P109 · Checkpoint span marks, revision 2

28 December 2026 · SSDP 7.2.1 · D-250 point 3 · Core §5.1, D4 §§5.2 and 5.4, W-115.

**SC-P109-01 resolved by the revised order.** The ratified text requires the dedicated field and search rule. Declared step 51 adds the checked nullable column and view. It preserves stored span rows on both upgrade and restore. Readers including ordinal correction see the translated mark and null notation through `open_span`. The physical opening verifier handles hidden redaction replacements, which exclude checkpoints.

Only old checkpoint writers emitted `checkpoint_retrieval_v1` and `checkpoint_reference_list_v1`. Ordinary capture and rendering leave notation empty, redaction copies it, and the mathematical value is `latex`. Exact strings suffice for translation. The channel distinguishes unmarked checkpoints from ordinary spans for eligibility. D-249 indexes keep their identity because their ranges and analyzer inputs are the same. The schema-44 private stage replays stored span numbers under the build-51 pin.

**Query measurements.** 50,390 spans in 5,000 synthetic records, 15 interleaved warm PostgreSQL execution-time samples per query. Medians in milliseconds for reconstructed schema-50 queries, first P109 and revision 2.

| Query | 50 | P109 | Rev. 2 |
| --- | ---: | ---: | ---: |
| Worker batch | 31.223 | 37.278 | 35.655 |
| Search population and border input | 129.828 | 140.753 | 140.273 |
| Border gap maps | 1.179 | 1.172 | 1.168 |
| Deferred language step | 0.333 | 0.363 | 0.354 |
| Deferred language census | 25.138 | 25.276 | 24.995 |

Against 50, worker, search and deferred step cost 4.432, 10.445 and 0.021 ms more. Worker and search hash the extra event join. The deferred step retains indexed access. Border runs reuse the population and query gap maps separately. No median rose against first P109. The discarded filtered join instead chose per-span index probes. [Plans and timings](../../scratch/logs/r2-bench.txt) · [Filtered join](../../scratch/logs/r2-bench-filtered-join.txt)

**Witnesses.** All 14 admitted registries upgraded through the real command with old marks stored. Fresh, upgraded and restored checkpoints agreed on word search, ordinal correction, history, expansion and core and worker inputs. Restore replayed a committed older correction. All seven requested modules passed whole (159 tests). Eleven private-stage and notation checks also passed. Unix sockets worked. [Upgrade](../../scratch/logs/r2-upgrade.txt) · [Regression](../../scratch/logs/r2-regression.txt) · [Migration contract](../../scratch/logs/r2-migration-contract.txt) · [Private stage](../../scratch/logs/r2-private-notation.txt)

**Faults and lineage.** Two R2 variants came from first P109. The filtered join was discarded. Ten single faults of the final variant died at their intended assertions, including the restored recovery-key target. All 5,075 anchors matched. [P109](../../scratch/logs/r2-mutants-p109.txt) · [T145](../../scratch/logs/r2-mutants-t145.txt) · [Guards](../../scratch/logs/r2-mutants-guard.txt) · [Anchors](../../scratch/logs/r2-anchors.txt)

**Closing scope.** Added 22 and removed 20 source lines against first P109. Searched ratified text and P103/P109 records. Found no ratified row-move requirement. F-RP103-04, F-RP103-10 and owner disposition of W-115 remain open. Other Amendment 8 points and D1/D2 tensions were outside this change. Results are synthetic. The full suite, full-size T145 and deployed throughput were outside the run. No agents ran.
