# Increment 16c, piece P27: an overview answer that is cut

Date: 25 December 2026. Implementer: Claude (Opus 5.6). Base: tree F36. Not independently reviewed yet.
Sources: F-RP22-01 to -04 (`UPMS_Increment_16c_Boost_P22_Claude_Review_2026-12-25.md`) and one test that failed now and then.
Texts: D4 0.85 §§10.8, 10.10, 11.1 to 11.3, 12.1 item 4, 16, 18; evidence 1.89 T46, T56, V-40.

## Result

| Subject | Outcome |
|---|---|
| Occasional failure of `ArchiveRoundTrip` | The test was wrong, the product is right by the text. Repaired in the test. |
| F-RP22-01, large hubs always cut | Repaired in part. 66 and 100 open records on one key are now whole here; 150 are still cut. The limit is in the README. |
| F-RP22-02, wrong reason for a cut source walk | Left as it is. No ratified reason fits. The README now says that the token may be tried again. |
| F-RP22-03, source token on too many lines | Repaired. |
| F-RP22-04, counted rivals missing from the release | Repaired for search and context hits and for key offers. |

## 1. The occasional failure

**Cause.** I forced the cut (the scan clock says "expired") in the same test. The answer is then `stale` and `partial`, has no line, no consistency token and no continuation. That is the reported state. On an uncut read the line or a continuation is always there, and the other stale way (more than 1,000 commits behind) cannot occur on this tiny hub. The answer of the earlier failures was not kept, so this is a strong inference, not an observation of those runs.

**Text.** §11.3 asks for `stale: true, partial: true` and no current consistency token. It names no next step. §10.10 gives a recovery call only when nothing fits the size. So the product is right.

**Change.** The test first forces the cut and checks its marks. Then it repeats the same call while an answer is partial (at most 40 times), also for `get_context`. An uncut answer without the line still fails.

## 2. F-RP22-01: where the time went

At 40 records about 115 ms of the scan were SQL, and about 90 ms of these were the rights check: some 13 statements for each record, each with its own timeout statement. The rest were the key row, two data-key rows, the classes and tags, and one query for each commit of the change list.

**Change.** `coordination.projection_rows` reads its key rows with one query and tells the hub once which records it will ask about. `Projection.prefetch` answers with `authz.readable_revisions`. That set query exists already, and `test_increment16c6b_db` compares it with the single check. Classes and tags come with one more query. A key is opened once, not for each of its records. Two statements for each record remain: its data key and its change entry. No number changed.

**Measured**, old and new code side by side, load 18 to 21 on 32 threads, six calls each, L1 index. Times are medians for the whole call, delivery included, not for the scan alone.

| Records on one key | Old, 200 ms | New, 200 ms | Old, 30 s limit: wall / processor | New, 30 s limit: wall / processor |
|---|---|---|---|---|
| 20 | whole | whole | 152 / 69 ms | 122 / 40 ms |
| 40 | whole | whole | 261 / 141 ms | 157 / 71 ms |
| 66 | 6 of 6 cut | whole | 339 / 203 ms | 211 / 101 ms |
| 100 | 6 of 6 cut | whole | 500 / 307 ms | 267 / 147 ms |
| 150 | 6 of 6 cut | 6 of 6 cut | not measured | 396 / 232 ms |

In an earlier single run the old code cut 2 of 6 calls at 40 records. These are development figures on a shared host, not a qualification. I stopped the run before 200 records.

**Limit.** Pairs are still compared one by one, so the cost grows faster than the number of records. Hubs with many different keys were not measured. `same_key_relations` (search hits, offers) still checks its records one by one.

## 3. F-RP22-02: left, a sentence is missing

The ratified text names one reason for `position_unsatisfied`: `search_projection_changed` (§10.3). §16 has `work_budget`, but for search work, not for this clock. `hub_projection_changed` is itself only an implementation word. The missing sentence, for §11.3 or §18, could be: "A page of one line's sources that the read-time scan budget cuts is refused with `position_unsatisfied{reason: scan_budget}`; its token stays valid and the same call may be made again."

Until then the answer still gives a false reason after a cut. The README (I-118) says so and advises one more try with the same token.

## 4. F-RP22-03

Only a line with `more_sources` (more than 64 sources) carries `source_continuation_token`. A line with 9 to 64 sources counts the rest without a walk, as before P22. With 20 records on a key the L1 index page holds two lines again instead of one. The size of a leading checkpoint was not measured again; its line loses the token by the same condition.

## 5. F-RP22-04

`same_key_relations` now also returns the records that a row's conflicts rest on, named or only counted, with their key. Hits and offers add them to the release. The offer keeps its order (rows, keys, rivals), which `_admit_offer` reads. The cost: a release checks each of these records, so a hit on a key with very many rivals takes longer to deliver. I did not measure that.

## Checks

- New test `HubReachesItsEnd.test_p27_the_hub_asks_for_many_records_at_once_and_answers_the_same`: at most two more statements for each added record; the same walk with and without the set query, with one tagged and one suppressed record left out. It counts statements, not time.
- Extended: `NamedRivals` (releases of a search page and an offer page), `test_R3_change_unions_…` (no token at 64 sources), `ArchiveRoundTrip`. The stand-in database of `test_R4_expand_keeps_…` follows the changed key query.

**Runs**, all passed unless stated: `ArchiveRoundTrip` (1), `test_overview` (51), `test_coordination` (20), `test_increment16c6a_db` (78), `test_overview_replay_db` (2), `test_increment10b_db` (53), `test_increment11c_db` (40), `test_increment16c7_db` (14), `test_lifecycle` (24, 2 skipped), and of `test_increment16c8d_db` `NamedRivals`, `OfferedConflicts`, `ContextStatus`, `HubReachesItsEnd` (3).
- `test_increment16c6c_db`: 85 run, 23 skipped, 2 errors. Both are `RoundTwoMirror` tests that need a Unix socket, which the sandbox refuses: `test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash` and `test_V29_capture_waits_for_the_real_mirror_stage`. Please run them outside.
- My new test failed once in the class run, because it read only the first page of a hub shared with other tests. It now walks all pages, and the class passes.
- After the runs only a docstring in `coordination.py` was reworded.
- Not run: the full suite and the other modules that call the overview.

**Mutants.** All eight `p27_` mutants fail at an assertion of the intended test: `hub_asks_for_each`, `sources_for_each`, `key_opened_for_each`, `unreadable_record_shown`, `token_on_every_long_line`, `hit_counts_unreleased`, `offer_counts_unreleased`, `closing_as_support`. For `unreadable_record_shown` the release check refuses the page first, so it fails as a walk that ended. Three older mutants needed new anchors and are still rejected: `c13a_duplicate_private`, `c16c6a_same_key_conflict`, `p10_offer_names_hidden_rival`. Anchor check: 2,763 definitions, none invalid.

Logs: `.dev/logs/boost/P27`. Probe: `scratch/probe.py`.

## The four questions

- **Findings.** A cut source walk still reports a changed hub (section 3). A hub of 150 records on one key is still always cut. No SERIOUS CHALLENGE. No agents were launched.
- **Realized results.** Yes: the runs, mutants and timings above, on synthetic records. Not examined: many different keys, 200 records, a quiet host, the delivery time of long rival lists, the full suite, Unix-socket tests.
- **Variants.** Yes. The old code and three stages of the new code were timed (rights and classes as sets; the key opened once; the token change), on the same synthetic fixture, with no held-out data. Each stage was kept because it removed statements and kept the answers. One test was corrected after a failed run.
- **D1 and D2.** No judgment here rests on them. I did not search them for tensions.

## Changed files, SHA-256

- `src/upms/overview.py` — `61f29760a1c1289452086eabe6c61b362cb6badbe25605f445ebf79f57011142`
- `src/upms/coordination.py` — `fa9f5670613dd614bfa4e59e3f40a2b1c7bc33c9418b95d4714554e82eb8e816`
- `src/upms/search.py` — `7efc880ceae2a1e476d6633a67c348989bec5d7bac326f2724af9c3e1848e5f3`
- `src/upms/README.md` — `a7c83b19d55fe24fb6079370e60834c2ba3ac39182e25562a4ab3cb65cf64636`
- `tests/test_overview.py` — `d98dd1d4023b25273199fd93413e91f061ce6f53f65c37a33d68272950d05f52`
- `tests/test_increment16c8d_db.py` — `1530733a3a0af6c88f764868ac504d37ba91d96693f4b4726243c0192a364942`
- `tests/test_contained_restore_db.py` — `b6a2c06554390bd121b7fb94c9cbb39ca554cf8142cae2352baa5dc9efcde5e5`
- `tests/review_mutants.py` — `5aa15524b0f59e8a9eaa74edf0c41068656ba8cd139f3987af5e0a78a9c277a3`
- `scratch/probe.py` — `3daef2c862965909b7b439ca202fb36fe7236d33ae33e6e3480987ee2e407426`
- `scratch/muts.sh` — `c0b1dc9173763e452f26fe4eff002ed739fce2d78516169a8902c90a19465097`
