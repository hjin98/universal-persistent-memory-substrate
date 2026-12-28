# Increment 16c · Boost T4 · Claude review · 25 December 2026

**NO-PASS, narrow.** Two of the named repairs are incomplete (F-RT4-01, F-RT4-02). Each needs one assertion. The other repairs hold.
SSDP 7.2.1, D4 review. Reviewer: a Claude agent. Author: Codex (GPT-6.2 Sol). The review concerns tests only: T4 changes no product code, and I found no product fault. No acceptance is given here.

## Findings, by weight

**F-RT4-01 · medium · F-CTR-02 (BK-11). The check that the search really finds the distinct source can never fail.**
Place: `test_increment16c8b_db.ArchiveCases._search_position`, `if retired: self.assertIn(args["query_text"], json.dumps(result))`.
- What goes wrong: after a restore, the test should show that a fresh search still finds the captured text, so that the refusal of the retired position hides something real. But the answer repeats the query in its own plan (`unresolved`). A restore that loses the source, or a search that finds nothing, passes.
- How I know: in a store without the word, a search for a fresh word gave `groups.exact == []`, and the word was still in the JSON of the answer.
- The refusal checks are sound: exact frame, no right, no body, exact error, no query and no token in the envelope.
- Shortest repair: `self.assertTrue(any(args["query_text"] in (item["excerpt"] or "") for item in result["items"]))`. The merged tree has one more caller of the helper, `test_increment16c8e_db` (BK-11 d); it gains from the same line.

**F-RT4-02 · medium · F-CTR-06 (TE-02). Repeated rows in the text of an answer are not seen.**
Place: `test_increment16c8d_db`, the retried key offer; `test_contained_restore_db.assert_bounds`, the paged search.
- F-CTR-06 asks to tokenize both texts, *count occurrences* and check the marks on each page. The sizes and marks are done. Occurrences are counted in the JSON only; for the text the tests ask only that each JSON row is present.
- What goes wrong: an agent reads the text. A page whose text repeats earlier rows, or shows a row that its JSON does not have (the hidden record, for example), passes.
- How I know: I made the offer's text repeat the rows of all earlier pages. The test stayed green. For the search I have this from reading only: its test needs Unix sockets, which my sandbox does not have.
- Shortest repair, for the offer: on each page compare `re.findall(r"^(\S+) commitment open by ", text, re.M)` with the page's `revision_id` list. In scratch copies this passes on the sound product and fails on the fault. For the search: compare the number of `[record ` lines with the number of items.
- The preview needs nothing more: its text is one fixed notice, compared on every page.

**F-RT4-03 · low, matters at full size · F-B3-06 (T97). The simulated clock can run backwards unnoticed.**
Place: `test_increment16c8c_db.PilotYear`, the times on the last day of the month; `dbclock.InjectedClock.at`.
- Arrivals now fill the whole month, as Amendment 4 point 6 allows and the finding asked. Corrections, deletions, burst and maintenance therefore moved into the last day. The clock runs on at the real rate between two moves, and `at` accepts an earlier time.
- The room was days. It is now one hour for the last day's captures and the indexing of the whole month, and three hours for 1,000 burst deletions with their purges. A slower full run moves the clock back. Commit times then go backwards, and the run proves less than it says or fails on a sound product.
- I did not see it happen. At the default size one month's three lifecycle operations take 5 to 6 s, so 1,000 need about half an hour on a small store, and more on a store of 58,000 events.
- Shortest repair: in `PilotYear`, before each move, assert that the clock is not already past the new time.

**F-RT4-04 · low · T159. The embargo window is missing, and the report does not say so.**
The review of T1 and T3 asked for separate language *and embargo* windows. The language and month windows are there. A count that takes in one embargoed span and drops one eligible span of the same month and language still passes. Shortest repair: give the embargoed records a day of their own and expect 0 for a window over that day. Otherwise list it as open.

**F-RT4-05 · low · F-CTR-09 (W-4). The repair is right but repeats its work.**
`log_custody.Report` hashes every occurrence of every word, ten digests for each of two forms. On 200,000 words with 3,000 different ones this took 3.7 s; over the set of words it took 0.08 s, with the same digests. The full suite records large texts. Shortest repair: collect the words in a set and hash once after the loop.

## Answers

**1. Is each finding repaired at its cause?**

| Finding | Judgement |
| --- | --- |
| F-CTR-01 | Yes. The whole tombstone table is compared with the exact pairs of target and deletion. The other scope is read after both restarts of both twins. |
| F-CTR-02 | The refusal: yes. The distinct source: no (F-RT4-01). |
| F-CTR-04 | Yes. The time is bound to the synced bytes. The digest is taken before the sync, so a later write earns nothing. Publication on the secondary syncs and links inside the watched root, so sound files keep their credit. |
| F-CTR-05 | Yes. A skip, a missing record, an empty one or a short window fails. The full window is demanded only with `UPMS_V16_FULL_WINDOW=1`; only such a run counts for D-215. |
| F-CTR-06 | Sizes, marks and JSON rows: yes. Rows in the text: no (F-RT4-02). |
| F-CTR-07 | Yes. Setup has its own task, no cell can be skipped, and two exact confirmation retries race four reads. |
| F-CTR-08 | Yes. Value, author, status and labels must be on the line of the same handle. |
| F-CTR-09 | Yes, at a needless cost (F-RT4-05). |
| F-CTR-10 | Yes. Each acknowledged text is read back after the restart. |
| F-CTR-11 | Yes. The second connection opens after the first eight reads. |
| F-B3-03 | Yes, by reading. Marks, version and model files are pinned outside the attempt rows, and the worker's real inputs are compared for both attempts. |
| F-B3-04 | Yes. L0 and L1, at 1,000 and 1,001 commits, over all pages, with a record that must show. |
| F-B3-05 | Yes. My probe shows that the semantic route still serves survivors after the burst, after each crash and after the purge, so the check is not empty. |
| F-B3-06 | Yes: corrections, whole event set, late check of the right, spread arrivals. See F-RT4-03 for the full size. |

The added checks for BK-10 (i), T13 (d), T145 and W-18 answer the smaller remarks of the same reviews. T159 does so in part (F-RT4-04).
The report names as open: all full-size runs, the real-time V-16 run, the service inventory report, the joint overload and crash schedule, and qualified rows for T17, T149 and T169/T170. That is fair. It does not name F-RT4-01, -02 and -04.

**2. Does the change weaken anything?** No right, deadline, deletion or restore is touched. I found no assertion removed without a stronger one. T97's deletions are no longer spread over 12 days; the text does not ask for that. The exact refusal frame in BK-11 is stricter than the texts: a later harmless field in the envelope would fail it. The finding asked for this, so I leave it.

**3. Would each test fail on its fault, for the right reason?** On the merged tree I ran four registered edits. Three fail at the intended assertion: `barrier_identity` (pairs of target and deletion), `preview_duplicate` (row count), `spent_confirmation` (refused instead of budget-limited). `wrong_program` was skipped: it needs Unix sockets. The anchor check of the merged registry reports 2,461 definitions and none invalid. My own edit survived (F-RT4-02).
Load: the W-18 loop waits up to 30 s for a disk verdict of each tier, which is patient enough. I found no dependence on today's date.

**4. Is it the smallest clear change?** Nearly. The frame check in `_search_position` can shrink: the lines on `sizes`, `bounds`, the pattern of the release reference and the number types do not serve the finding. The loop of F-RT4-05 can go.

## Merge

Five changed test files differ from the report's hashes (README, registry, 8b, 8d, restore assembly). I compared the last three with T4's own tree: the differences are other pieces' tests and the extra answers that a restore now asks of the owner. No T4 test failed on the merged tree, so there is no fault to assign to the merge.

## What was run

Synthetic data only, local TCP PostgreSQL, nice 19, no more than two test processes at once.
- Controls: T168 crash in the burst, twice (once with printed route counts): passed. T159 at 240: passed; its 18 new calls leave 39,483 of 50,000 tokens, so the budget does not disturb it. The offer test with the repair: passed.
- T97 at its default of 2,400 events: passed, all twelve months and the last check of the release right (1,282 s, without a burst). The author had not completed this run; this closes that gap at the default size only.
- Skipped for want of Unix sockets: X3 and BK-11 (d).
- Variants: five single edits of the product (four registered, one my own), the last one run again with the repaired test. Registered edits were chosen where the merge had changed the product file, or for a finding of weight. My own was chosen because F-CTR-06 names that fault.

**Not checked:** anything that needs Unix sockets (the BK-11 family, X3, W-18 with processes, V-16 in real time, T13 (d), the archive round trip), which I read only; the nine other registered edits; every full-size run; the whole modules, which run elsewhere. I did not re-derive D1 or D2; no judgement here rests on them. I relied on evidence rows T17, T97, T145, T159, T168, TE-02, X3, W-4, W-18, BK-2, BK-11 and V-16 with Amendments 4, 5 and 6. Amendment 8 does not name these rows. No SERIOUS CHALLENGE.

## SHA-256

```text
cfeb98bc44a06f6e20fa5519c0baaf653790ef3748631b6215458e7fa00b6728  T4.diff
74d79029a17f60a0d6e1d76bff89c322c59635b8ecad5f236b1de0c610d0941b  workplans/active/UPMS_Increment_16c_Boost_T4_Report_2026-12-25.md
5c27a57f3c986681b58ed360cf7a884523dc3e7258e63904f4273c41cfefc63d  tests/log_custody.py
d4e2488add6e72377e3f6890de2697d26792b08b8ade0e5e4a448aa1321d8871  tests/README.md
920bd289e3a63db96781e7311bbf3325ccc88484911efcc0acbcc27b90a16f36  tests/review_mutants.py
eee4a16e82b4836ea67f1b986439b58507929b7165ac3333156e239e38befc6b  tests/test_allocation_growth_db.py
adae45f5c0d168ef4e63b2f2cee1943cb661e5063003994994af0adc073a9d94  tests/test_contained_restore_db.py
ab6bfcb0fcd60ccc6a061df9d52a82ff5b9c859a541d145cd101d8ccbf9270fe  tests/test_increment16c5_db.py
f80adf5e79169fc7cb6e5a7c7c8805c99ab6c2c1a8a896341e9c654a874754c7  tests/test_increment16c6a_db.py
08af8ec927cca0a0b1c6064360c87b9d7c07af41430e928df2a2718f6242c98c  tests/test_increment16c8a_db.py
b0a82251646cce2bc577209920192cccb5c32bd30e1c8928b673c0cacec098db  tests/test_increment16c8b_db.py
bb54a5fdec64d45ea081f9f7259d8e2b43b89b1fd44926032b97f221d1c4f79b  tests/test_increment16c8c_db.py
efc5b87e4baf95d47aa4123cadc773365266dfda81c6fe7ae0d42d61f9308fb6  tests/test_increment16c8d_db.py
9926ceaff66997bffa57a8265dd58161304403da00c5d750852a2354efa3a692  tests/test_log_custody.py
4c40a11601442f5c8d393d6a262effdcdd17f61ca87bffda21332f39df4a4f51  tests/test_overview_replay_db.py
65b118c90d78526696610002f30ab5b8b2a9e372f011dda75cb86d4c7f30de03  tests/test_replica.py
40956b849b2a70bac73ca91c7e75df477841c81bfd6a1e4dedf3de8d9f2a988c  tests/test_restore_assembly.py
cea1d40f8eec9521fb4a836ccd5c9a0e9289dbacbb0105fc4492d2b161ba3817  tests/test_stalled_upload_db.py
```
