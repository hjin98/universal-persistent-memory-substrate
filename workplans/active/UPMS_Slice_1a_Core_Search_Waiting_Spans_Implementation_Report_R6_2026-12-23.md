# UPMS Slice 1a-core · search waiting spans · R6 implementation report

23 December 2026 · GPT-6.2 Sol (AI) · SSDP 7.2.1 · D4 0.85 with Amendment 1, bound by D-209 and D-210.

## SERIOUS CHALLENGE · D4 purge of a damaged part

D4 §12.7 says the purge worker “rewrites every segment holding a target into a new segment without it and publishes it atomically.” §9.3 says “deletion and merge produce new segments built from the complete surviving input.” §9.5 allows rebuild. Discarding a published part and rebuilding on a later append needs an explicit D4 exception. I left purge as supplied.

Three tests in `r6-purge-repeated.log` passed with zero skips. I changed one byte of a published body holding the target and a survivor. In separate E1, E2 and A stores the controller failed the rewrite 29 times, retained the damaged body and offered no tier job. The deletion stayed in `purge_failed{live_surface}`. Erasure across the live tables and recovery of the surviving note under this fault remain open.

Body damage means a failure reading stored bytes with a usable key. E1 and E2 raised `InvalidTag` when opening postings. Decode and `segment_format` errors are other body failures. A reported `payload_unavailable{embedding_segment}`. Key lookup, unwrap authentication, lease expiry, key statement timeouts and `KmsUnavailable` or `payload_unavailable{kms}` are key access failures and call for retry with the body intact. An authorized damage recovery would remove the body, retire its segment keys, rewind the scan and continue purging. Its test must verify erasure across live tables and recovery of survivors by append.

## Search changes

| Finding | Change and check |
| --- | --- |
| F-SWSR5-01 | A wholly skipped E1 route now emits one entry per phrasing and scope with all eligible spans, including renderings. I used the trial's early return when neither representation ran and kept separate accounting if either representation ran. `test_whole_e1_outage_counts_all_spans_once_per_phrasing_and_scope` checks one and two affected scopes. |
| F-SWSR5-02 | Later cursor windows and windows cut short by the candidate cap or engine deadline report an `unavailable_parts` lower bound. I extended the trial to cover an engine stop during similarity. `test_availability_is_a_lower_bound_across_candidate_windows` checks 1 exact on a complete run, then 1 and 0 as lower bounds on two windows. The three `test_similarity_budget_*` cases check stopped similarity and eligibility. |
| F-SWSR5-03 | I kept the conservative behavior and corrected the comment and `src/upms/README.md` (I-207). The token's mark also covers coordination records. A precise separate mark would have to track missed spans through the cursor cut, which can fall inside a checked block, and preserve the mark on page replays and shrunk windows. `r6-f03-checked.log` checks three spans evaluated in the first window and `unknown` on the final one. |
| F-SWSR5-04 | Two tests distinguish all five edits. The whole-E1 outage case checks double subtraction, omitted renderings and counting two scopes as one. `test_availability_keeps_named_components_and_embedding_damage` checks the part name in the key and the `embedding_segment` reason. |

## Tests and mutants

The 43-module run on R6 recorded **1,456 passed, 1 failed and 1 skipped** (1,458 cases). Per-module counts are in `r6-module-results.log`. Search waiting, rebuild, and structured retrieval passed 65, 48, and 90 cases respectively, with zero skips in those modules. The tests used Python 3.12.16, PostgreSQL 16.15, fixture Unix sockets, the supplied model and tokenizer, and at most four test processes at `nice -n 19`.

- **Failure.** The index subcase of `test_X21_hub_reuses_what_a_few_hits_leave_after_an_oversized_checkpoint` in `test_increment16c8c_db` found 632 tokens of hub and hits where the fixture expected more than 642. The case passed four isolated reruns and one run with its preceding case on each of R5 and R6. The failure remains in the module result. See `r6-test_increment16c8c_db.log` and `r6-context-status.log`.
- **Skip.** `test_X31_d_second_kernel_uid_is_refused_before_authentication` in `test_increment16c8f_db` requires a second kernel UID unavailable in this namespace.
- **Harness.** Two module logs, `r6-test_increment16c8b_db.log` and `r6-test_increment16c6c_db.log`, report all 88 and 83 tests passed and the fixture sentinel succeeded before a shell edit caused the wrappers to exit 2. The daemon rerun also passed all 34 cases. The mutant-launcher fixture initially compared two spellings of its temporary path. Using the physical path passed all five cases.

The two regression tests failed on the R5 export as expected, with three assertion failures across two tests (`r6-search-control-r5.log`). The final mixed-rendering probe passed one test (`r6-mixed-rendering.log`). The two E1 window probes showed that damage can appear in either an early or a late window, with a lower bound in both cases (`r6-e1-windows.log`).

The R5 room probe returned a page at all seven sizes on R6. With 20 simulated scopes and eight alternatives, the structure used 16,828 of 17,400 tokens in this run (`r6-room.log`). One scope lived in PostgreSQL. `r6-key-retry.log` passed one test with three tier cases. Injected `kms` or `key` errors kept the body on repeated purge ticks, and purge finished when access returned.

The five `sws_r6_*` definitions each changed one unique anchor in an isolated source copy. `r6-controls.log` passed both named tests with zero skips. Five mutant test runs produced six intended assertion failures, zero errors and zero skips.

| Edit | Observed instead of expected |
| --- | --- |
| `double_skip` | 0 evaluated spans instead of 2 |
| `skip_originals_only` | 3 instead of 2, and 1 instead of 0 |
| `availability_no_scope` | 1 unavailable part instead of 2 |
| `availability_no_name` | 2 unavailable parts instead of 3 |
| `availability_no_a_damage` | 2 unavailable parts instead of 3 |

Each mutant log is named `r6-sws_r6_<edit>.log`.

## Findings, scope and variants

The search findings, context-test failure and damaged-body purge are the material findings from this work. I launched no agents. The null envelope for this code recheck covers synthetic PostgreSQL search, paging, page sizing, rebuild, purge and mutation results. Outside it are production key outages, restore and erasure, page fit and latency at scale, retrieval quality and the restricted reference chunker files.

I exercised two implementation states, the R5 export and R6. I read the reviewer's trial and adapted its reporting changes, selecting on accurate part and span counts and a fitting recall page. The five mutants branched independently from R6 as counterfactuals. I corrected the scratch launch path, isolated the purge records by deletion and then by tenant, and used a one-byte change that preserved the rest of each damaged body. After the first focused run I moved the new A window fixture into its own quota budget. The F-SWSR5-03 probe was also tightened to check all spans in the first window. The same fixtures served development and verification.

## SHA-256

The baseline is the supplied export. The owner tool pins none of the edited files.

| File | Export | R6 |
| --- | --- | --- |
| `src/upms/search.py` | `d3c4b64ef8f248183dd656adfb17314b6337efcefd959c5ad4868eb0737c6719` | `a0b3f15f40419fbb4a475e8505f3d4f0fc3452e21a1140f904e51866793d583a` |
| `src/upms/README.md` | `4d687d7c58e4c5efed0dc708dd8a1c6d374cce8dd18b59258b9a7cb6bb3cf9b9` | `0a577903eda9fb99e9b2a5ec3c14ea2f974f2453ae5b938c0f671700910c8bed` |
| `tests/test_search_waiting_db.py` | `8c5b4ac512ab57932d1a3d54aebe734e61d7e4e3e41f0f52408be58f8a57fdb0` | `53c379908c1ce7711f707f37c550f161d86102c1b60994de4d462d1a0d78bbba` |
| `tests/review_mutants.py` | `779dd33449403851ecba69c1459f69d2938e394438ee4d158baae500edf62cf6` | `d06124b1259a65be0c5d5939304c8a62d264225c42d3d4c736d37f85dc5f313d` |
