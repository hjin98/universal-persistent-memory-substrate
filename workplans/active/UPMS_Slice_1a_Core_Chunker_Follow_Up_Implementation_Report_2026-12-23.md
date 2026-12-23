# Slice 1a-core chunker follow-up

23 December 2026 · SSDP 7.2.1 · D4 implementation evidence for review. The merged export is the baseline. D-209 and D-210 bind D4 0.85, evidence 1.89 and Amendment 1. No SERIOUS CHALLENGE to their text arose.

## Repairs and findings

- **F-CHR2-01.** On the baseline, deletion and redaction reached `purge_failed`. Correction stopped at the old body with `payload_unavailable`. The current-identity deletion control passed. The segment reader now checks the locator number against the sealed segment's identity prefix. The full identity still binds the sealed data, and search checks it against the plan before opening vectors. `EarlierIdentityPurge` checks the three operations and the control. It verifies removal of the original body and destruction of its key, the surviving vector's exact bytes, and which identity search opens. `ChunkIdentity` covers the old delta and continuation during a rebuild. The baseline and final runs are in `chunker-red-identity.log` and `chunker-follow-up-db.log`.
- **F-CHR2-02.** At a forced 513 positions, one span should count in each case. The baseline reports 3 in one batch and 0 after merge, after a two-batch rebuild, and after the next append finishes the same span. The worker now records a skip even when the span continues. Publication keeps that record and identity's length marker across batches and merges. Search checks marked records using the existing locator comparison and counts each eligible span that intersects a missing chunk once. The existing marker and published locators supply the evidence, so no table or limit changes. `SkippedPassageMerge` checks one batch, merge, a rewrite after an unrelated purge, and removal from the count after purging the skipped record. `SkippedPassageRebuild` and `SkippedPassageAppend` check both batch boundaries. See `chunker-red-skips.log` and `chunker-follow-up-db.log`.
- **F-CHR2-03.** Fixed cases use hand-derived byte ranges, token boundaries, and block types. They cover the indented code line, the marker run, both 48-token header boundaries, the pipe-only delimiter, and vertical tabs at the two delimiter edges and in the header. `StagedIdentity` checks that the first current rebuild batch retires and removes an earlier identity's staged body and that publication uses only current parts. Three existing mutant entries now anchor on the current score loop and rendering predicates.

The number-to-identity audit covered plan construction and continuation, readiness, refresh, waiting locators, the scheduler, staged rebuild, merge, outbox coverage and purge. Search, refresh, merge and coverage bind the full applicable identity. The worker resolves the staged segment by full identity. Purge was the path that needed the historical number check. An unused published segment remains stored with its key. A targeted purge rewrites its survivors under the same historical identity and destroys the replaced key. Search can report partial similarity when a selected catalog part is incompatible. The purge fix covers the sealed vector format and dimensions in this export.

The only edits to files shared with search R4 are `similarity.py:191–194`, `index_jobs.py:1178–1179,1317–1324` and `search.py:848–855`. The owner-tool pin list contains none of the edited files. Version 1 matched the export over 240 texts, 1,188 windows and model inputs, and 30 byte-for-byte vectors. Its identity and label purpose also matched. See `chunker-v1.log`.

## Verification

The focused database run passed 9 of 9, with zero skips. On the baseline, the three earlier-identity operations fail and their control passes. All four forced-length cases give the reported wrong count. The database runs used disposable PostgreSQL 16.15 over Unix sockets. The runner used Python 3.12.16, the pinned local model and tokenizer, and at most five test processes at `nice -n 19`.

The final runs covered 45 modules and reported **1,412 passes, 19 skips and 1 failure**. The table highlights the closest checks. `chunker-module-results.log` gives every module's counts and names all skips. Seventeen required rclone, which was omitted from the test path to avoid its configuration. The other two required a compat syscall path or a second kernel UID unavailable in the test namespace.

| Module | Passed | Skipped |
| --- | ---: | ---: |
| `test_chunk_structure` | 51 | 0 |
| `test_increment10b` | 20 | 0 |
| `test_increment10b_db` | 51 | 0 |
| `test_search_waiting_db` | 53 | 0 |
| `test_increment16c8b_db` | 83 | 5 |
| `test_increment16c8d_db` | 10 | 0 |

In `test_increment16c8c_db`, the excerpt subcase of `test_X21_get_context_splits_its_bound_and_reuses_the_unused_share` measured 464 tokens against a strict lower bound of 522. The case builds E1, stubs query embedding, and checks that waiting-span accounting is bypassed. Four isolated export runs and one isolated final run passed. The cause of the intermittent packing result remains open. The failure and reruns are in `chunker-final-test_increment16c8c_db.log` and the `chunker-8c-*.log` files. Counts above retain the module run's failure and exclude the isolated reruns.

A launcher footer error affected three logs. Two complete unittest outputs were preserved separately, and the module with a lost output passed all 24 tests on rerun. The counts use the complete test outputs.

The eight distinct mutant control tests passed. Each mutation ran separately with its named test and failed an assertion.

| Edits | Test |
| --- | --- |
| `window_recount_raw` | `test_indented_code_windows_recount_the_body` |
| `gap_unit_keeps_blank` | `test_blank_line_before_marker_run_stays_with_preceding_chunk` |
| `header_lt`, `header_outer_lt` | `test_header_keeps_the_full_48_token_budget` |
| `bool_ends` | `test_pipe_only_delimiter_leaves_the_setext_heading` |
| `delim_first_vt`, `delim_plain_vt`, `table_leading_ws_cell` | `test_table_vertical_tab_in_delimiter_or_header` |
| `old_stage_kept` | `test_rebuild_discards_staged_unknown_identity` |
| `c10b_flat_pretruncates` | `test_V30_X27_flat_groups_before_topk_and_uses_stable_ties` |
| `c10b_a_serves_retired_vectors`, `c10b_a_rewrite_keeps_retired_vectors` | `test_CH3_V6_A_barrier_and_physical_purge_for_each_target` |

All nine review edits and all three anchor repairs were killed. `chunker-mutants.log` records the edited-source digests, with one `chunker-mutant-<name>.log` per edit and one `chunker-mutant-control-<test>.log` per control.

## Scope of evidence and variants

The material findings are above. I used the reviewer's fixture inputs and mutation definitions. I launched no agents. The older-package symlink was dangling, and the adjacent lowered-threshold copy uses the amended identity. The purge fixture restores the source text basis to publish `e5-2-38d898cf…` before switching to `e5-2-a0be6248…`. The version 1 comparison used the exact merged baseline source preserved before edits.

I produced and checked development evidence for review, including model inputs, windows, vectors, segment and key states, search coverage and test failures. The forced-length fixtures cover original text. The null envelope excludes the independently reviewed reference, production upgrades and key custody, retrieval quality and capacity, real-limit reachability of the 513-position branch, and the full-suite run planned by the integrator. The exact skip count is exercised through `search` under §10.5. The existing status and discovery summaries still read the record marker.

I evaluated three product states in order: the export, the first repair, and the final repair. The final version stores the skip as a revision and chunk pair and rechecks marked records when a catalog exists. After seeing the first results, I isolated the baseline identity operations so a blocked purge could not affect the next case. I adjusted tests to accept partial similarity when it reports an old segment, kept a survivor so the second purge would be immediate, and allowed the source space in the fixed header suffix. I ran 12 single-edit mutants from the final state and used one additional table-row edit in a parser probe. The choice of repair followed the ratified rules, the baseline failures and the smallest change that passed them. The version 1 comparison was against the export.

## SHA-256

| File | Export | Final |
| --- | --- | --- |
| `src/upms/similarity.py` | `e27316cce3c55677259dd030ee960bc068c3d525afb5f7960199e332539cbda4` | `50448547f9f48dddc07cf5e8608b3dd031b1e09bec09aef65a8cc370ea3a142a` |
| `src/upms/index_jobs.py` | `57a2f02a9fabb6ef37e5acecde37b0a35cd1cc50428617b3f12264769deffca8` | `1f4fcb2225f13c631ff5c3aabb234d787a44b1f8b4e617590d7060a2cd3e59e1` |
| `src/upms/worker.py` | `29547c53601991cc3657f335192737f60698a15331d9ac1917bdcfcab3161583` | `5af5f7ddf406267f8268ceaea7a4ea41f4ddc193371e5160bb371b2e1116a2e6` |
| `src/upms/search.py` | `d66564686e8eb8e7e1e1fdb726a183881e164514226cbb3ee7512777df6fde19` | `d5ee31da8b53200901044ee350496fdd18b6af5f6b018c1755ee598241ca5795` |
| `tests/test_increment10b_db.py` | `c6ff0341941873ef766383650785e7202722f71947145df1edaf0745bb34e66f` | `cd67f70cc7afc6fc6a161d6af16953bf73f7a423183b7c384140f1d52f1d4dc5` |
| `tests/test_chunk_structure.py` | `aff3315821919719b1b3b46d5391f78f256a170d522f98e4489403f526e13705` | `add5c1afcbeffd7589f2233c8aafd2a91e867ab754a450a456f1036b519500f3` |
| `tests/review_mutants.py` | `fd1ce4faf9a6922d6ef4c2c8824722c2859af51ed69c791567e88711a2b1864e` | `b9b576a9537aae5ea100fdbc354da71189158f14bf7fd6b5746f462231c54fde` |

This report is new. Its digest is in `chunker-report.sha256.log`.
