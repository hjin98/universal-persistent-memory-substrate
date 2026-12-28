# P68R · The faster coordination search keeps its limits and reuses nothing withdrawn

26 and 27 December 2026 · SSDP 7.2.1 · base F154 · D4 0.85 and evidence 1.89 with Amendments 1 to 23 and 25 to 27, D2 1.18. Written by Claude (AI). Not reviewed independently.

P68 made the search over coordination records faster by asking for many records at once. Codex found two faults in it (F-B67-08, F-B67-09) and two gaps in its tests (F-B67-10). All of them were right. They are repaired, and the search is faster than before.

## What was wrong, and what is so now

**1. A withdrawn key was used again (F-B67-09).** A key that many records share is opened once. After that its text was handed out from memory without a question. If the key was removed between two records, the next record still got it. The same was true for the key offer, for the conflicts of a key and for the overview, and for a key whose 60 seconds had ended.

Now each use asks again whether a removal reached the key and whether its time still runs (`coordination._use_again`). The key is still opened only once.

**2. Some work ran outside the time limit (F-B67-08).** D4 §16 stops a search after its time and calls the total a lower bound. Six places did not keep to that:

| Place | Before | Now |
| --- | --- | --- |
| Search: which records there are | One statement for all records, no limit in the database | Pages of 256 records. Each statement ends when the time ends |
| Count in `discover` | No limit in the database. A batch that came back too late was counted | Each statement ends in time. A late batch adds nothing. Earlier batches stay |
| Conflicts of the records found | Looked up after the search, with no limit at all | Part of the same time. See below |
| Conflicts: rights of the other records | All at once, however many | 256 at a time |
| Key offer | All open records at once | Pages of 256 |
| Suppressions in the rights check | Read all suppressions of every tenant for each batch | Asks only for those of the records at hand; the index that exists serves it |

**If the time does not hold the conflicts**, the found records are still shown. Their `conflicts` field is `null`, which means "not looked for". An empty list would mean "none". Coverage names one part `conflicts` with the number of records, and the answer has the status `budget_limited`. The total and the numbers of the search itself do not change. This follows the rule that the unexplored counts already have (I-211).

A search that uses all its time would then never show conflicts. So a tenth of the time is kept for them when there are coordination records (`CONFLICT_SHARE = 0.1`). **The tenth is my choice, not a contract value.** The owner may change it.

**3. Each query text was normalised three times.** Once is enough: the result is the same for all three rules. The test compares the three analyses with those that each rule gives by itself.

**4. The unsteady test (`test_T148_T167_coverage_and_resource_boundary_across_hidden_worlds`) was a fault of the test.** It compares two searches made one after the other. The answer states the age of waiting spans in whole seconds, as D4 §10.5 asks. When a second passes between the searches, the ages differ. With a pause of 1.1 seconds the old test fails each time. Now both answers are read at one moment, and the comparison is as strict as before. With the same pause it passed 3 of 3 times. There is no fault in the product here.

**5. The planted fault `c11b_r3_no_final_check` does matter.** It removes the last look at the clock in the count. On F154 it changed nothing that anyone could see, because another check reported the stop with the same words. In the new code it shows: without that look, a count that ends late names a different part when more than one batch of hidden records follows. A reader could learn from that that hidden records exist. A new test compares the two cases and fails with the fault.

**6. The line "Saved, waiting to open" now gives the reason and has a test (brief, and F-B68-07, last part).** The text in force asks for the reason. Amendment 18 §12.5: "A reader who may know of the replacement sees "saved, waiting to open" with the age and the reason wherever its text or spans would stand." The census in coverage has a new field `reasons`: how many of the counted records wait for each reason. The text reads for example "Saved, waiting to open: 2 records (oldest 12 s; reason: kms 1, queued 1). Named records: …". No waiting record gives no line. An unknown number or reason is written as "unknown". Only records that the reader may read are counted, as before. The test covers a text answer with an exact total, with "at least", with an unknown number and with none.

No point of the review was rejected. No contract text, migration or index changed.

**A fault of my own, found and repaired.** My first form of the suppression lookup asked once for each record. All new tests passed. The whole run of `test_hidden_changes` then failed in `test_W75_the_checks_of_a_build_end_at_10000`, which passes on F154. I timed three forms with 20,000 controls:

| Records asked for | One lookup each (my first form) | All suppressions (F154) | One lookup for all (now) |
| --- | ---: | ---: | ---: |
| 1 | 4.5 ms | 41 ms | 4.2 ms |
| 256 | 7.7 ms | 41 ms | 10 ms |
| 256, planner without statistics | **2,138 ms** | 39 ms | 91 ms |
| 5,000 | 116 ms | 99 ms | 270 ms |

The product asks for 256 records at a time in most places, with their keys and closing acts beside them, and for up to 2,048 when a search fixes its spans (`index.Snapshot`). The form now used has no such collapse, and the failing test passes again. For very large batches in a store with very many suppressions it is slower than F154.

## Reproduced first

| Finding | On F154 |
| --- | --- |
| F-B67-09 | Codex's probe `b67_cache` passes, so the batch returned the old labels. The new test fails there for the search, the offer, the conflicts and the offered rows, and for ended time in the last three |
| F-B67-08 | A statement that hangs for 20 s ran 20.1 s with a limit of 2 s. `discover` counted both records of a batch that came back too late |
| F-B67-08, suppressions | One check of two records read 3,001 suppressions of others |
| F-B67-10 | P68's test compared sets. The reversed order was not visible to it |
| Three normalisations | Counted: 3 for each text |

On the new code Codex's cache probe stops at the second use with `KeyWithdrawn`. That is what the finding asked for. Codex's comparison of the readers of F137 with the new ones passes, in order and with equal coverage. In my copy of that script only the new time argument and the folder of the old modules differ.

## Time

1,000 records, half of them open. F154 ran first and the final code directly after it, 27 December 00:54 to 00:59, load 17 to 20. Median of three, wall time in ms, then the number of statements. The key cache was empty at the start.

| Operation | Own keys, F154 | Own keys, now | One key, F154 | One key, now |
| --- | ---: | ---: | ---: | ---: |
| Whole search | 3266; 2,592 | **2504**; 2,760 | 5120; 11,276 | **4350**; 11,648 |
| Which records there are | 405; 2,013 | 427; 2,096 | 239; 1,017 | 262; 1,078 |
| Count | 65; 12 | 57; 12 | 56; 12 | 73; 12 |
| Rows of an offer | 125; 511 | 148; 521 | 36; 12 | 83; 32 |
| Whole key offer | 831; 3,654 | 937; 3,694 | 242; 161 | 358; 241 |
| Whole `discover` | 137; 107 | 124; 115 | 122; 107 | 149; 117 |
| Overview L1 | 265; 664 | 249; 761 | 256; 287 | 276; 273 |

An earlier pair with my first form of the suppression lookup gave 3055 to 2261 ms and 4565 to 4101 ms for the search.

- **The gain of P68 is kept.** P68 measured 8.6 s for F137 and 3.3 s after its change. The search now takes 2.5 s, against 3.3 s for F154 in the same minutes. The new part comes from normalising once.
- **The key offer is about 0.1 s slower at 1,000 records.** It now asks in pages. That is the price of the bound.
- With the real limit of 1 s, both versions establish all 1,000 records and find 2 (own keys) or 5 (one key). Both say `budget_limited`.
- To keep the number of statements low, the time limit in the database is set again only when the last setting is 5 ms old. So a statement can end up to 5 ms late.

These are single runs on a shared host with made-up data, not acceptance figures.

## What is now checked

New tests in `test_lookup_plans_db`, `test_search_waiting_db`:

- a key is asked before each use, after a removal and after its 60 s, in all four places;
- a statement that hangs ends with the time limit, in the search, the count and the conflicts;
- conflicts that were not looked for read as unknown, in a search and in `get_context`;
- a late batch adds nothing, and the earlier ones stay;
- windows, pages and batches of 1, 2 and 256 give each record once in the right order, with hidden and closed records between them;
- after the answer is built and before it is sent: the end of a record, its correction by a new one, a new restriction tag, a suppression, and the loss of the right to read. What is sent has the new state. For the lost right nothing of the records is sent;
- the check of a few records does not read the suppressions of others;
- one normalisation for each text;
- the line about records that wait to open, with their reasons.

P68's comparison test now also requires the order of the search, the offer and the conflicts.

**Planted faults.** 27 new ones (`p68r_`). Each was run and each fails at an assertion of its test. 14 older ones pointed at text that is gone. They now point at the new text, and `c11b_r3_no_final_check` points at its new test. These, the other faults of P68 and `p13_native_deadline` were run again. All fail. `--check-anchors` reports 4,204 definitions and none invalid. Four of my faults survived at first. For two I made the test stronger, one I moved to the test that sees it, and one I made larger, because the smaller edit skipped no record.

**Two existing tests** patch `CHECKED_ROWS` at its new place, `coordination` (`test_lookup_plans_db`, `test_increment16c8a_db`). `test_opening` reads one more value for each waiting record. No expected result of an older test was changed.

## Runs

TCP on 127.0.0.1, at most two processes at once. "Final" means the final product code.

| Module | Tests | Result |
| --- | ---: | --- |
| `test_coordination` | 24 | OK, final |
| `test_search_waiting_db` | 71 | OK, 1 skipped, final |
| `test_lookup_plans_db` | 17 | OK, final |
| `test_increment11a_db` | 90 | OK, final |
| `test_increment11b_db` | 62 | OK, final |
| `test_increment11c_db` | 42 | OK, final |
| `test_opening` | 28 | OK, 1 skipped, final |
| `test_overview` | 97 | OK, final |
| `test_structure` | 9 | OK, final |
| `test_hidden_changes` | 49 | **1 failure**, final; unsteady test, see below |
| `test_increment16c6a_db` | 84 | OK, final |
| `test_increment16c8a_db` | 46 | 7 failures in one test, as on F154; 1 error, needs a Unix socket; 5 skipped; final |
| `test_increment11e_repair2_db`, `test_release` | 11, 23 | OK, final |
| `test_index` | 48 | 3 failures, 1 skipped, the same three as on F154; final |
| `test_increment10b_db`, `test_increment16c8d_db` | 60, 30 | OK. These started before or during the last product changes and were not repeated |

**The failure in `test_hidden_changes`** is one part of `test_W75_a_cut_at_release_belongs_to_the_build_that_it_ends` ("the notice alone"). It did not come back in 15 runs of the test on each tree. The test takes the smallest page it sees and allows 20 tokens more. Page sizes change with the random identifiers. I counted: 5 of 180 pages did not fit that bound on F154, and 6 of 180 on the new code. So the test is unsteady by itself. I left it alone, because it is outside this piece.

The three failures in `test_index` are the tests `test_S1_…_blocked_cleanup`. I did not look for their cause. The Unix-socket test to run outside the sandbox is `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`.

## What stays open

1. **A key offer has no time limit of its own.** No text sets one: D4 §16 limits the work of the engine, and §§10.10 and 12.1 limit an offer by its content and pages. Its batches are bounded now, its total time is not.
2. **One very large shared key** is still held in memory with all its rows while its conflicts are compared. The time limit ends that in a search, but not in an offer.
3. **Conflicts that were cut off have no call of their own.** The reader sees that they are unknown and can ask for the record itself.
4. **An ended 60 s inside the search** is reported as `payload_unavailable` for the remaining records. The last check before sending refuses the whole answer. This handling is older and lies in P55E's area.
5. **The search for link parents** reads the whole table of controls for each batch (0.3 ms at 3,000 controls). This is older and was not part of the finding.
6. The text says "1 records" for one waiting record. I left the wording.
7. **Which record waits for which reason** is not in the search answer when there are several reasons. It gives the number for each reason. `expand` and `get_history` give the reason of one record.
8. **Seven failures outside this piece.** `test_increment16c8a_db.CanonicalProtection.test_DENY1_directory_and_permission_revision_fail_closed_on_real_operations` fails in seven parts, on unchanged F154 in the same way: `release_unavailable` comes where the test asks for `not_found_or_unauthorized`. P68 reported this module without it on F137. I did not look for the cause.

## Weak points

- The hanging statement is a `pg_sleep` put in front of the real one. A real slow plan was not produced.
- The cut in `get_context` is made by raising the time error, not by waiting.
- The delivery test covers one point between build and release.
- The share test uses a pause of 1.85 s in a limit of 2 s. On a very slow host it could fail without a fault.
- The author wrote the code, the tests and the planted faults.

## Changed files

**Net product lines: 70** (`coordination.py` 34, `search.py` 20, `discover.py` 13, `analyzer.py` 2, `authz.py` 1).

| File | SHA-256 |
| --- | --- |
| `src/upms/analyzer.py` | `18e19f5930541809726a05cdd4748f8833772554f7990fded9ae35c0bb6f472d` |
| `src/upms/authz.py` | `3b98bdb33e4fe6cb1ab524137f3468f7ff96375359decf68b03c94e909a8fe86` |
| `src/upms/coordination.py` | `a77a132e9a8d4e857ead168d976e8b35b76c2e261c31b946fe13f654ff255a5c` |
| `src/upms/discover.py` | `c39020d1f739650e186b5fc47f7649801433ad9fcd31c61e3c52cee01e49bc17` |
| `src/upms/search.py` | `51d4e661585a440779b2759e37ae069f667d4cf1aad3cb57c8a2e8461202fb54` |
| `src/upms/README.md` | `d90b68fba78fe04800d637092c785537913f18f57f3c058e4824beeb7ff18317` |
| `tests/test_lookup_plans_db.py` | `28741afdb7cc28371ef56a596937b1f2aab11066d7e69edbe47cdd728d682c2c` |
| `tests/test_search_waiting_db.py` | `c57baba1d1062611035853873eb07e9991ed349a207b4a3ddbfbec513ffa3ebc` |
| `tests/test_increment16c6a_db.py` | `783b7d003ea387836c4a3abac7bc8e6c9b0a5873a4672072808815930738e42e` |
| `tests/test_increment16c8a_db.py` | `7bf5bebaac30c374e39a3f416b07686101ce41cc019235855a93b01b34856fa4` |
| `tests/test_opening.py` | `d3ec62574648e92761aa670a6a632859a08a521dd13c9806d98f23117ac52393` |
| `tests/review_mutants.py` | `ffce55fedb6ffba633460f4d14e16470087f7e669be3c34166b00ba304a9d9cd` |
| `tests/README.md` | `87ff801b5f871f17f43627d3c4e55caa2bbabc2fdcd429ad3756065a764e03f9` |

The scripts and logs are in `.dev/logs/boost/P68R`.

## Statements for the record

- **Material findings.** F-B67-08, F-B67-09, the P68 part of F-B67-10 and the last part of F-B68-07 are confirmed and repaired. My own first repair had a fault (one lookup for each record), found by a whole-module run and repaired. Outside this piece: the DENY1 failures on F154, the unsteady `test_hidden_changes` case and the three `test_index` failures. No serious challenge to a text.
- **Null envelope.** I produced and ran synthetic software tests and timings on a shared host. They are not gate evidence and not scientific results. Not examined: owner data, the pilot host, real suspends or slow disks, Unix-socket paths, more than 1,000 coordination records in one search, and an independent review of this change.
- **Variants.** Product states compared: F154, my first form and the final form. Within them: three forms of the suppression lookup, chosen by time in the worst case after a test had failed; and two ways to set the statement limit (before each statement, or when 5 ms old), chosen by the statement count of P68's test. The share of a tenth was set once and not tuned. Test and fault corrections after seeing results are named above. All used the same made-up stores. There was no held-out data. Lineage: F137, P68, F154, P68R.
- **D1 and D2.** The rule that a stop shows nothing of hidden records rests on D1 1.22 F-46 item 2, and the time limits on D2 1.18 §7.3. I searched W22, W26, the open text points and `history/SEMANTIC_EVOLUTION.md` of the tree `wt16m` for F-46, §7.3, "engine cap" and "work budget". Found, all in W22: SC-16C8C-01 with F-080-01 (F-46 item 3, waiting spans), settled by the reading that D-209 ratifies, asserted by Claude (AI) and Sol (AI). F-A4-14 with F-A4-21 (F-46 item 2, skipped parts and hidden matches), settled, D-214, asserted by Sol (AI). F-D207-R3-01 (D2 §10.8, a leftover phrase), low and open, asserted by Astra (AI). None of them speaks against this change. Not reached: GitHub issues, other branches and private deliberations.
