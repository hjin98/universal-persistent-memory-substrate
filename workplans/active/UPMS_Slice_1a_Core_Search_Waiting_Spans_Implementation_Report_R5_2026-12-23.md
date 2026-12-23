# UPMS Slice 1a-core · search waiting spans · R5 implementation report

23 December 2026 · SSDP 7.2.1 · D4 repair for Claude recheck. D-209 and D-210 bind D4 0.85 and Evidence 1.89 with Amendment 1. I checked §§9.3–9.5, 10.3–10.5 and 10.10. I found no Serious Challenge. The repair required no schema, service-limit or owner-tool pin changes.

| Finding | Repair and evidence |
| --- | --- |
| F-SWSR4-01 | Both forms failed in E1 and E2 before the fix. Purge retired the part and the scheduler stopped offering work. E1 still found the note in canonical text but reported it waiting. The restore-shaped E2 search missed the exact issue match. See `pre-directed.log` and `pre-permanent.log`. One tier- and version-specific rewind now serves all three tiers. I removed the separate missing-exact-body branch. The four permanent `recover_purge_E*` cases require append and then E1 waiting zero or an E2 structural match. |
| F-SWSR4-02 | I replaced the sum over skipped rows with a count of unique part IDs before the report drops those IDs. Named components without a part ID count once per scope. Unreadable delivery excerpts count once per source revision. Eligible spans from a wholly unavailable exact route join the set of spans missed by a partial route. The many-part and cross-block tests check deduplication. `test_exact_routes_that_did_not_run_evaluate_zero_spans` checks a missing index key and an unbuilt E2. A continuation carries the fact that an earlier window missed work. It now reports the evaluated span count as unknown because the earlier count is unavailable. `test_next_window_does_not_claim_spans_skipped_in_an_earlier_window` checks that case. |
| F-SWSR4-03 | Skipped entries carry JSON null for `parts` where inapplicable, including late metadata stops, context projection, discover and unexplored counts. Search and discover response checks are in `test_search_waiting_db`, `test_increment11a_db` and `test_increment11b_db`. |
| F-SWSR4-04 | The loss tests require the first note or span back. The equality case has surviving parts at the same commit position as the loss. The single-edit tests below check counts and names. |
| F-SWSR4-05 | Recorded limits. A rewound probe can scan a large covered suffix until the next publication. The reviewer measured about 0.5 s at 60,000 spans and estimated one to three seconds at 120,000. Coverage entries still grow with scopes × phrasings and can displace the page. The related A stream dependency limit can temporarily lose a surviving neighbour's vector. Exact search can still find the note and one append restores the vector after the fault ends. |

## Published part retirement

| Code path | Why surviving work is reachable |
| --- | --- |
| `purge._rewrite` on loss | Retires the lost part and, for A, its dependent tail. In that transaction, `rewind_scan` moves seek points at or beyond the first lost position to just before its first span. Earlier points already revisit the gap. An empty published set uses the initial point. In-flight publication checks the published IDs and must reselect after retirement. |
| `purge._rewrite` with a readable body | A replacement carries the surviving exact postings or A vectors and takes no forward seek point. The same rewrite is used for ordinary purge and corrected-vector cleanup. |
| `IndexJobs.publish` on rebuild | Exact tiers retire only parts ending at or before the cut after proving replacement coverage or retaining retry entries for isolated holes. A keeps backed streams needed for those holes and rewinds for losses past the cut. |
| `IndexJobs._publish_rotation` | Both exact tiers complete staged replacement before the old E1/E2 parts retire and the new key and parts become current together. An append invalidates the pending completion proof. |
| `IndexJobs.publish` on merge | The replacement carries the surviving inputs before retirement. A failed merge keeps the input parts. |
| Staged discard, orphan cleanup, append and restore | Queue reset, disk reserve and obsolete-stage discard touch building parts only. Both orphan cleaners and `retire_abandoned_a` exclude published parts. Append adds a part. Restore omits serving bodies. Damaged published descriptors can offer rebuild until replaced or retired by purge. |

## Test evidence

PostgreSQL 16.15 and Python 3.12.16. I ran at most five suite processes at `nice -n 19` with the pinned model and tokenizer. The regression matrix reported **2,481 tests in 77 modules**, 9 skips, zero failures and zero errors. The module counts and skip names are in `module-results.log`. The skips were seven Gate B fixtures requiring the relocatable E24 PostgreSQL build and `patchelf`, one compatibility ABI that could not reach the egress guard, and one peer-authentication case requiring a second mapped kernel UID. TCP served most fixtures. The B-3 capacity and upgrade-image modules ran over Unix sockets. The core modules ran on the final code. Earlier auxiliary fixture runs exercised paths outside the continuation change. I excluded `test_increment16c8b` because it imports the prohibited reference chunker test.

The reviewer counts probe reported 1, 3 and 9 unavailable parts at zero, two and eight alternatives on the start, and 1 every time on R5. With the index key unavailable it reported three evaluated spans before and zero after. See `pre-counts.log` and `post-counts.log`.

The exact histories ran seeds 1–3 for 120 steps each. The start hid spans in all three runs, with 6 affected checks in E1 and 9 in E2. On final R5 every check found no hidden span and every drain ended at zero. See `pre-e1.log` through `pre-e3.log` and `final-e1.log` through `final-e3.log`. A seeds 21–26 ran 40 steps each. All six passed the starting and final code because R4 already repaired A. Disabling both old A rewind calls made seed 21 hide spans under both embedding identities. See `pre-a21.log` through `pre-a26.log`, `post-a21.log` through `post-a26.log` and `control-a21.log`. Python seeds drive operations and PostgreSQL selects some damaged rows at random. The separate two-configuration smoke walk reported zero mismatches and zero waiting or staged A work at the end. See `reviewer-walk.log`.

| Edits | Tests that distinguish them |
| --- | --- |
| m01, m03, m05 | `recover_same_position_1`, `recover_rebuild_tail_False_1`, `recover_purge_1` |
| m09 | `availability_counts_one_part_across_blocks_and_routes` |
| m10, m11, m15 | `similarity_budget_names_interrupted_part_and_later_parts`, `similarity_budget_counts_parts_in_stopped_scope`, `similarity_budget_names_scope_without_snapshot` |
| m12, m13, m14 | `budget_inside_e1_part_names_later_blocks` rejects m12 and m13. `budget_inside_e2_part_counts_only_pending_spans` rejects m14. |
| m16, m18 | `e2_delta_reduces_evaluated_count`, `many_e1_parts` |

All 12 reviewer edits were rejected by the named assertions. The older rewind and response controls and the missing-window-count edit also failed as intended. In all, 18 single-edit mutants ran 20 tests with 19 assertion failures and zero errors or skips. The current-code controls passed in `final-focus.log`, `focus-search-fixed.log`, `final-cursor.log` and the full search and rebuild module logs. See `mutant-anchors-final.log` and the `mut-*.log` logs. The 22 obsolete anchors already present in the affected registry are listed in `affected-anchors-final.log`.

## Findings, evidence boundary and variants

I confirmed the four actionable findings, including the difference between E1 fallback and E2's missing structural match. The A same-position fixture reported two waiting spans in configuration 2. The final test requires the first span to be reported, the append to be offered and vector coverage to return. I launched no agents.

I produced and reviewed disposable PostgreSQL scheduler, purge, rebuild, search, discover and release results, seeded histories and mutation controls. This is code-recheck evidence. The null envelope is the exercised cases and modules above. It excludes production data and custody, a live restore, overlapping tier workers, production performance, retrieval quality, and the separate chunker review.

I tested three successive implementation states. The starting export was followed by the shared rewind and reporting repair, then the guard for earlier unevaluated windows. The A history control removes both existing A rewind calls from the starting export. I read Claude's trial and chose the shared helper to avoid a second implementation. I reused fixtures and seeds and selected by first-span recovery and accurate coverage. There was no held-out evaluation. I corrected fixture setup, isolation and the configuration-2 waiting assertion after observing their results.

## SHA-256

| File | Starting export | R5 |
| --- | --- | --- |
| `src/upms/discover.py` | `63194f1bf4da385f13477c0e9e38a5d2955a7cd3d3789bb9e2122a8d6a90e92e` | `47087ff2b0950243245375eadbce8b818fc7ab033b9255dd0c216f48c2a44cd3` |
| `src/upms/index_jobs.py` | `1f4fcb2225f13c631ff5c3aabb234d787a44b1f8b4e617590d7060a2cd3e59e1` | `c0fda05c5210234340e834af309011a04b2eacab225a6c8ee6548dcd1cce11cd` |
| `src/upms/purge.py` | `c896630ed81e56b85e3426d24cafefbe918b29559cca65d13db853db64ba4c33` | `862f1b0df80db100f51c915572e9f34acedac6e863eade08f42bb7a74eaead8d` |
| `src/upms/search.py` | `d5ee31da8b53200901044ee350496fdd18b6af5f6b018c1755ee598241ca5795` | `d3c4b64ef8f248183dd656adfb17314b6337efcefd959c5ad4868eb0737c6719` |
| `tests/review_mutants.py` | `b9b576a9537aae5ea100fdbc354da71189158f14bf7fd6b5746f462231c54fde` | `c96fb35419732f4132bdc0e549b35ef4f580037672b0192be937dc74b0a08f88` |
| `tests/test_increment11a_db.py` | `0fb3da3e6fcd780b32f0f6a020cd3568507a37817d29d9b70221c8bba25b6918` | `93c587021f1b73f7e665ab5408813fe23619665758f0b0accae2a85c90a21d63` |
| `tests/test_increment11b_db.py` | `d533258dc11e4e765da1962d71f4674d105a38958390e8c77a9bcf4b6a63e5d4` | `1d5ebf2b853484f1cc3219ea05a8884cfd6ef0f1709db64b994b512e1e829aae` |
| `tests/test_index_rebuild_db.py` | `664c3fac72f6f56ea6d83c66508e224b16346ec3c9591f67ce7b904a7e35a238` | `54ac64e73d13b9ecb245c82def48ff6c2881d567aa04d01838b8d69946afe8cc` |
| `tests/test_search_waiting_db.py` | `6afc340412ce4d681dbb4f061aee6ac9fb5a042ad6889b187b3f6f7d5b964da4` | `8c5b4ac512ab57932d1a3d54aebe734e61d7e4e3e41f0f52408be58f8a57fdb0` |
