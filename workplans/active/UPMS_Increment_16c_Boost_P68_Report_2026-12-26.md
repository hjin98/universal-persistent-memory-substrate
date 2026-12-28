# P68 · Search and count over coordination records

26 December 2026 · SSDP 7.2.1 · base F137 · D4 0.85 and evidence 1.89 with Amendments 1 to 17, 19 to 23, 25 and 26.

A search asked the database about 24 times for each coordination record that it may read, and about 40 times counted over the whole operation in P58. Nearly all of these questions were the access check, one record at a time. The product already has the same check for many records at once. The search, the count, the key offer and the conflicts of a key now use it. No contract text, migration or index changes.

## What was measured first

P58's fixture was repeated on F137 with 200 closed and open records (about a minute). Fixing the records that a reader may see (the population) took 4,801 statements, 536 ms wall and 340 ms processor time. That is 24 statements for each record:

- about 11 for the access of the record and 11 for the access of its key entry: owner, scope, session, grant, rights, tags, suppression, deletion, containment and inactive renderings;
- one for the key entry and one for the wrapped key of the text.

Unwrapping one key per record took 27 ms cold and 5 ms from the cache. Decryption took 2 ms. So the time was neither keys nor decryption. It was the access check, about half in the database and half in Python around it. No key rule was touched.

P58 counted 40 for each record over the whole search. The rest comes from the step after a hit: for each hit the search asks which other open records share its key, and checks each of them again. With one key for 1,000 records the whole search sent 144,403 statements.

## What changed

| Place | Before | Now |
| --- | --- | --- |
| `search._coordination_population` | `authz.readable` and `load_key` for each record | `coordination.checks` for each 256 rows (`CHECKED_ROWS`), at the row where the time limit is checked anyway |
| `coordination._open_rows` (key offer) | the same, for each open record | `coordination.checks` once |
| `discover._coordination` (count) | `authz.readable` for each record | `authz.readable_revisions` for each page of rows |
| `coordination.same_key_relations` (conflicts of a key, once for each hit) | `authz.readable` for each peer | `authz.readable_revisions`, through the `prefetch` that `projection_rows` already had for the overview |
| `authz._BATCH_INPUTS` | a join that the planner may answer by reading all of `record` | the same rows, looked up by identity, as P58 did in its places |

`coordination.checks` is new. It returns the check "may this caller use this revision" and a function that gives a key. It holds no access rule: the rule is `authz.readable_revisions`, which `index.Snapshot`, the span side of the count and the overview already use. `load_key` is still there for single keys and shares its lookup and its opening with `checks`.

A key that many records share is now opened once for each batch. A key that a record does not need, because the record is hidden or filtered out, is still not opened.

The overview is unchanged. It already asked for its records together.

Net product lines: 38 (`coordination.py` 33, `search.py` 3, `discover.py` 1, `authz.py` 1). `search.py` no longer uses `rendering`, so its import is gone.

## What each reader gets

**Old and new side by side.** A script loaded the modules of F137 beside the new ones and asked both on the same data and compared the results: population (records, statuses, skipped parts, records without a readable key, damaged records), count, open rows, conflicts of a key, whole search answers, a key offer and `discover`. There were four generated stores of about 300 changed records each. They mixed: open and closed records, closing acts that are hidden, deleted or suppressed, restriction tags, suppression, archive, deletion, hidden keys, damaged texts, shared keys, contained (restored) scopes, scopes of another tenant, changed grants and ended sessions. Twelve callers asked on the explicit and the proactive route: the owner and their agent, a member and their agent, an agent without a read right, ended and unknown sessions, a session of another person, a stranger and their agent, a service, and nobody. Every result was the same, apart from one page size that is explained below.

Limits of this comparison:

- The states were written by SQL, not made by the product's own operations. Two unique indexes were dropped for it, because the product has one person for each tenant today. So a "member" exists only in the fixture.
- Fresh identifiers in the answers were normalised before comparing.
- In two of the stores the key offer failed on a damaged text, in the old and the new code alike. In the other two it was compared as an answer.
- The waiting state was the same in both answers, but this script made no waiting coordination records of its own. `test_search_waiting_db` passes.
- The four stores ran before the last one-line change (`Key.public`). Three of them ran again after it, with one difference, described next.
- **One difference was seen, and it is not caused by this change.** In one repeated run the first page of the offer held 20 records in the old code and 21 in the new, of 83 in both. The script compared the page size exactly. A page is filled up to 4,000 tokens, and it contains identifiers and a continuation token that are new in each call. The same page was then measured 12 times with each code. Its size varies by about 30 to 40 tokens within one version, and the ranges of old and new overlap (page of 21 records: 3870 to 3891 new, 3873 to 3901 old). One more record takes about 150 tokens, so a page near the limit can hold one more or one less. After that the script compared the offer record by record and field by field over six calls each, without the page counts, and found no difference.

**The kept test** is a small form of this. Its expectations are written by hand from D4 §§7.1 and 12.1, not taken from the old code. It also passes on F137.

**One moment.** The check of a batch and the use of its answer lie in one read snapshot, as before. The final check before release is unchanged and still asks for each revision by itself.

## Measurements

1,000 records, half of them open. F137 and P68 ran one after the other within 20 minutes on a shared host with a load of 22 to 33. Median of three; wall / processor time of the test process in ms; then statements. "Cold" means an empty key cache.

| Operation | Own keys, F137 | Own keys, P68 | One key, F137 | One key, P68 |
| --- | ---: | ---: | ---: | ---: |
| Population, cold | 2334 / 1566; 24,001 | 412 / 306; 2,013 | 2183 / 1482; 24,001 | 238 / 163; 1,017 |
| Population, warm | 2220 / 1440 | 309 / 203 | 2178 / 1407 | 178 / 101 |
| Count | 980 / 639; 11,004 | 57 / 16; 12 | 1065 / 671; 11,004 | 64 / 17; 12 |
| Rows of an offer, cold | 1151 / 767; 12,508 | 120 / 78; 511 | 1100 / 710; 12,508 | 42 / 13; 12 |
| Whole search, cold | 8591 / 4622; 24,578 | 3298 / 2866; 2,590 | 34090 / 12384; 144,403 | 5131 / 3471; 11,274 |
| Whole key offer | 11430 / 3654; 51,642 | 879 / 394; 3,654 | 10438 / 3303; 50,145 | 259 / 82; 161 |
| Whole `discover` | 2462 / 753; 11,098 | 140 / 26; 106 | 2538 / 758; 11,098 | 140 / 24; 106 |
| Overview L1 | 266 / 101 | 266 / 100 | 265 / 94 | 256 / 86 |

The test fixture sets a high time limit for the whole search, so these rows show the full cost. All measurements were taken before the last one-line change (`Key.public`).

**A recall with its real limit of 1 s** (18 runs for each tree, most of them in turn):

| | F137 | P68 |
| --- | --- | --- |
| Records whose access was established | 171 to 195 of 1,000, "lower bound" | 1,000 of 1,000, "exact" |
| Records whose text was compared | none | about 255 in 14 runs; in 4 runs about 767 were reached and 256 of these stayed undecided |
| Hits found | 0 | 2 to 5 |
| Answer | `budget_limited` | `budget_limited` |

**So a recall over 1,000 records still stops early and says so.** It now finds something, and it names the exact number of records. At 200 records it is complete.

What is left in the population is about one statement for each opened text, the lookup of its wrapped key: 2,000 lookups, about 180 ms of the 412 ms.

## What stays open

1. **The text comparison now decides how far a search comes.** About 2.4 s of the 3.0 s of a whole search at 1,000 records with values of about 280 characters. `analyzer.query_analyses` normalises the same text three times, once for each rule. Sharing that work would help most. `analyzer.py` belongs to P55B at the moment, so nothing was changed.
2. **The wrapped key of each text is still looked up singly.** Asking for them together would need a new argument of `_open`. P55B changes that function, and several test doubles copy its signature. The gain is at most 180 ms for 1,000 records.
3. **The batch reads every control of the tenant.** With 20,000 suppressions or deletions a batch costs 10 to 13 ms (explicit) or 31 to 48 ms (proactive), however small it is. One check by itself costs 6 to 8 ms there. So a store with very many controls and only a few coordination records pays up to 40 ms more for each search. `same_key_relations` runs once for each hit, so there the batch is used only for more than 8 records. The number 8 comes from this measurement (break-even at 2 to 3 records explicit, 6 to 9 proactive). A filter of the controls by the asked references would remove the effect. It would change the shared access statement, so it is left as a proposal.
4. **The last check before release** asks about 11 statements for each named revision. It belongs to P55B's area and was left alone.
5. **The search checks its time limit at the same places as before.** One batch of 256 now runs between two checks: about 10 to 50 ms.

## Tests

- `test_lookup_plans_db.Together` is new. The first test counts the statements for nine more records: 9 for a search, 0 for a count, 0 for an offer, 9 for the conflicts of a key. F137 sent 234, 108, 225 and 225. The second test is the kept form of the comparison: ten states, seven callers, batches of 1, 3 and 256.
- P58's test that `record` is not read as a whole failed after the first version, and correctly so. The batch statement joined `record` by a plan that may read all of it. The changed line in `authz.py` repairs that.
- **Five existing test doubles were moved** from `authz.readable` or `rendering.inactive` to `authz.readable_revisions`, because the product no longer calls the old place: one in `test_increment10b_db`, one in `test_increment11b_db`, one in `test_increment16c6a_db`, two in `test_increment16c8a_db`. The doubles let the clock run out when a hidden record is judged, or hide a record. No expected result changed. In one test `CHECKED_ROWS` is set to 3, so that the hidden records are judged after the visible ones, as the test needs. The old mutants of these tests in `test_increment16c8a_db` still fail (see below).
- **One existing test found a fault of this change.** The records of one key now share one `Key` object, and an answer handed out its label table itself. `test_R2_04_offer_later_row_exhausts_the_allowance` changes that table for one offered record, and the change showed in another. No product code changes such a table. `Key.public` now gives each answer its own copy, and the test passes unchanged.
- `tests/README.md` has four new lines.

## Runs

All on this tree, TCP on 127.0.0.1, at most two processes at once. The modules marked * ran again, or for the first time, after the last product change, one line in `Key.public` (see "Tests"). The others ran just before it.

| Module | Tests | Result |
| --- | ---: | --- |
| `test_coordination` * | 23 | OK |
| `test_lookup_plans_db` * | 8 | OK |
| `test_structure` * | 9 | OK |
| `test_increment11c_db` * | 42 | OK; 1 failure before the last change |
| `test_increment10b_db` * | 59 | OK |
| `test_increment11a_db` | 90 | OK |
| `test_increment11b_db` | 62 | OK |
| `test_search_waiting_db` | 70 | OK, 1 skipped |
| `test_increment11e_db`, `_repair_db`, `_repair2_db`, `_repair3_db` | 17, 19, 11, 6 | OK |
| `test_increment16c6a_db` | 84 | OK |
| `test_increment16c6b_db` | 22 | OK |
| `test_increment16c8a_db` | 46 | 45 OK or skipped (5); 1 error, `test_S6_offsite_…`, needs a Unix socket |
| `test_increment16c8b_db` | 90 | OK, 16 skipped |
| `test_increment16c8d_db` (partly after the last change) | 30 | OK |
| `test_hidden_changes`, `test_overview`, `test_deletion` | 41, 94, 86 | OK |
| `test_lifecycle`, `test_release` | 24, 22 | OK, 2 skipped |
| `test_contained_restore_db`, `test_serving_exclusion_db`, `test_session_capture` | 8, 29, 55 | OK, 1 skipped |

Not run: `test_increment16c6c_db` and `test_increment16c8c_db` (Unix sockets; known to be unsteady), the rest of the suite, and `test_S6_offsite_…` outside the sandbox. This piece adds no test that needs a Unix socket.

**Merge.** `git merge-file` of the four product files with P55B, P66, P69, P70 and P71 gives no conflict. The merged code was not run.

## Mutants

All ran once against their test, in `test_lookup_plans_db` and for one in `test_increment11c_db`, and each failed at the intended assertion. The tests pass without them.

| Mutant | What it breaks |
| --- | --- |
| `p68_search_asks_for_each_record` | a search asks for each record by itself |
| `p68_count_asks_for_each_record` | a count does |
| `p68_offer_loads_each_key` | an offer looks up each key again |
| `p68_key_opened_for_each_record` | a shared key is opened for each record |
| `p68_conflicts_ask_for_each_peer` | the conflicts of a key ask for each peer |
| `p68_first_batch_judges_all` | only the first batch is judged |
| `p68_search_leaves_out_the_acts` | closing acts are not judged |
| `p68_key_without_access` | a key is opened that the reader may not read |
| `p68_count_of_hidden_records` | a count has hidden records |
| `p68_conflicts_with_hidden_peers` | a conflict names a hidden peer |
| `p68_labels_shared_by_records` | the offered records of one key share one label table |
| `p68_access_reads_every_record` | the batch reads all of `record` |

The first form of `p68_search_asks_for_each_record` failed with a missing name instead of at the assertion. It was corrected and run again, with `p68_count_asks_for_each_record`, whose text changed too.

One more mutant, `p68_offer_leaves_out_the_acts`, survived and was taken out of the list. It left the closing acts out of the batch of an offer. The offer then finds by the single check that the act is readable and leaves the record out just the same. Only more statements are sent. So the acts in that batch save work and decide nothing.

Two old mutants had anchors in changed lines and were renewed: `c13a_offer_no_release_check` and `p10_offer_names_hidden_rival`. Both fail their tests. Other old mutants run again, most of them for the tests with moved doubles: `s1_t148_offer_counts_hidden`, `s1_t148_stopped_part_counts_every_row`, `s1_t148_balance_differs_when_stopped`, `c16c8a_t167_ignore_work_deadline`, `c16c8a_t148_scope_note`, `c11a_r10_no_final_check` and `p58_record_joined` fail as intended. `c11b_r3_no_final_check` survives, on F137 too. Anchor check: 3,967 definitions, none invalid.

## Answers to the common questions

- **Material findings.** (a) The cost was the access check, not keys. (b) The text comparison now limits a recall (point 1 above). (c) The old mutant `c11b_r3_no_final_check` survives, on F137 as well as here: `discover` has a later check at its end that hides the removed one, so the test no longer proves that check. It needs its own repair. (d) `test_T148_T167_coverage_and_resource_boundary_across_hidden_worlds` is unsteady on both trees: it compares the age of a waiting span in whole seconds between two calls. It failed in 2 of 3 runs on F137 and in 2 of 3 here, in the same minutes. (e) No defect of a ratified text was found, so there is no SERIOUS CHALLENGE.
- **Realized results; null envelope.** Performance runs on generated data and test runs; no gate evidence. Examined: the operations in the table, at 200 and 1,000 records, one session, one tenant with a second beside it, and the batch check alone at 80,000 records and 20,000 controls. Not examined: whole searches above 1,000 records, real data, several clients at once, `expand` and history, the time difference that hidden records make, and the merged tree with P55B or P66.
- **Variants.** Three versions of the product change: the first without the lookup by identity in `authz.py` and without the conflicts of a key, then this one. The first was changed after a failing test and after the one-key measurement. A third change, the copy in `Key.public`, followed a failing test. The threshold 8 was chosen from one measurement of batch sizes. Batch 256 is the old distance between two time checks; no other value was tried for speed. Batching the wrapped keys was considered and not built. The comparison script was corrected several times (normalised identifiers, a missing name, the member's grants); the exact comparison of the offer's page size was given up after the difference described above, on the evidence given there. An earlier guess, that a spent allowance caused it, was tested and was wrong. The same generated data served for finding and for confirming the gain; there is no held-out set. No earlier runs of others are counted here.
- **D1/D2 authority.** None was used for a consequential judgment. The change keeps D4's rules and calls the check that exists. No search for recorded tensions was made.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/authz.py` | `20c7b5cbc15442a0e20ab5e1a5eb03798ef5764579cbabe21cb8f70d431755da` |
| `src/upms/coordination.py` | `7e51e394484e915f1651445918b6a975c344d0ba330f19a24e0bb90180f99f2d` |
| `src/upms/discover.py` | `be4bce0018001571af041fa9d6f48f08e59c02eda17de7cf4b421d6b507275fb` |
| `src/upms/search.py` | `a230ddf3edc370c50d737ebc494751840df3f882098303b4ad9f41e0545189cd` |
| `tests/README.md` | `dbf9768456c9aae7a8bac537aca8820118080a26ac62a6581e723b3b92b7a965` |
| `tests/review_mutants.py` | `ccd7580c9eb1763ae30583f2e0cb4e41983167caf566ca59f63c67337994d0fd` |
| `tests/test_increment10b_db.py` | `e7c41e4f092acc9d40e210e67941c11fc263c35e80f1232ad6b3e1e9112f0d51` |
| `tests/test_increment11b_db.py` | `fa0120534227b5639c7cbe7cb1f1ef2d47ec484eb727c5f99d0400ce38c55e66` |
| `tests/test_increment16c6a_db.py` | `345286334e59f5d3461d516e43b7f99be542e7bcaa74d05436f908767e349b75` |
| `tests/test_increment16c8a_db.py` | `388fe68d33c7abd65da51c0399650a1ab970bf8633867a625d4153c44818bfb1` |
| `tests/test_lookup_plans_db.py` | `bacdff9039e350d9b3788be147eb18946da70ca6155d2098794d5a252563f8b3` |

The measuring and comparing scripts and all logs are in `.dev/logs/boost/P68`, not in the tree.
