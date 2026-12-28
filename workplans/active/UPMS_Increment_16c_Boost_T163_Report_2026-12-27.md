# T163: tests for cases that no test ran as a whole

27 December 2026 · SSDP: no task assigns a version (package 7.2.1) · D4 · base F160 · by Claude (AI, Opus 5.6). Not independently reviewed. Read against D4 0.85 and evidence 1.89 with Amendments 1 to 23 and 25 to 28 (27: part A), in the one-text drafts of `cons086`.

Tests only. `src/` is unchanged. One new test fails: it shows a defect of the product (F-T163-01). One older test fails on the base too (F-T163-02).

## Findings

**F-T163-01 · should · A retried confirmation can show a token that never works.** D4 §12.6 gives a fresh preview "with its own confirmation token".
- How: a `delete_confirm` ends in `preview_changed`, and its first reply never goes out, because its right was fenced or cancelled. The same request then returns the stored preview with the stored token. That token names the release that was never sent, and `deletion.confirmation` accepts only a token whose release was sent. The answer is `not_found_or_unauthorized`, each time.
- Effect: nothing is deleted that should not be. The owner has a way out: `delete_preview` with the `preview_ref`, or a new preview.
- Test: `test_W62_a_retry_after_a_lost_reply_gives_a_token_that_confirms`. **It fails and stays so until the repair.**
- Smallest repair, in `deletion.preview_page`; not applied here. If the release of `prior_token` was not sent, set `prior_token` to `None`, so that a new token is issued. Then let `validate` replace the stored token: drop `and "confirmation_token" not in saved`. I tried it in a temporary copy: the 9 tests of `test_deletion` that match W62, T17 or `preview` pass, the new one among them. I ran nothing else against it.

**F-T163-02 · test only · `test_CM8_each_acknowledgement_waits_for_its_entry` fails on F160 as well** (`test_p47`, case `index_key_rotate`). It sends one request ID first to `rebuild` and then to `index_key_rotate`. The product refuses that (`IndexJobs._unused`, D4 §6.2: one request has one operation). The test needs a second `new_id()`. It is outside my piece, so I left it.

No serious challenge.

## The parts and their tests

**New** marks what I wrote.

| Part | Tests | Open |
| --- | --- | --- |
| W-62, a confirmation with a changed preview while a second removal waits | **New** `test_W62_a_confirmation_makes_its_changed_preview…` (`test_deletion`): the change comes before the log entry, and at the commit; in a third copy the fresh preview is confirmed | Order is read from commit positions, since the second removal may fence the first reply |
| W-62, first part (what gives way) | Tests of W-55 and S7, not changed | "Each save later commits once" is not joined to this case |
| W-63 (a) | **New** `test_W63_a_one_area_starts…` (`test_overview`): L1 of the home area, the second and a third one, and L0; 8a and 8e apart | The 7 days themselves are older tests |
| W-64 | **New** `test_W64_each_kind_of_page…` and `test_W64_where_no_row_fits…` (`test_hidden_changes`): L0, L1, context, context with a task; first, next, source, deadline-cut and empty pages; open and closed task; owner; `expand`; recovery; bare envelope | The equal-work comparison of hidden checkpoints stays with W-47 |
| W-90 R4 | **New** `test_W90_R4_only_the_holder_itself_ends…` (`test_readers`), see below | See below |
| W-90 R3 | Table below | Table below |
| T180 | Table below | Table below |

### W-90 R4: the kinds come from the code

`custody()` reads the syntax tree of `src/upms/*.py`. It finds each call that registers a reader and each insert of a release right. The set must equal the rows of the test, so a new place fails until it has a row. The row is proved too: the call stack of the reader must name the place. Today: 13 places with readers and 2 kinds of rights.

- For each reader a removal commits while it holds. Then a part of the same work ends, a later reader ends, and somebody else reports that it let go. None may allow the confirmation. The end of the holder does.
- The sender has its own case (`send_owner`). The worker's acknowledgement is the existing `test_ENC_1_i_an_acknowledgement_binds_the_process_the_epoch_and_the_leases`.
- **For the merge with P78:** the table fails until it has two more rows: `"coordination.offer_result": self.offer_at_first` and `"deletion.preview_page": self.preview_of_a_confirmation`. P78 has both scenarios in `Holders`; they must be in the new base class `HolderCase`, or `Custody` does not see them. P78 also changes this file, so merge by hand.
- Limits. The scan knows `.holding(`, `.reading(` and the insert into `release_right`; custody taken in another way is not seen. The race of registration against receipt is not run for each kind, only in `test_p72r_a_refresh…` and `test_p72s_an_offer…`. T02 (a) with fixed bytes only, against a sender with source text, is not separate. Child processes are not scanned.

### W-90 R3: other purposes after a removal

| Path | Test | Open |
| --- | --- | --- |
| History of a corrected revision | `test_HIST1_V44_V47…` | Expiry in this path |
| Vector search after a language correction | **New** `test_W90_R3_a_corrected_language_tag…` (`test_increment11e_db`) | The query vector is a stand-in |
| A note whose source is deleted | `test_T84_checkpoint_references…`, `test_CH3_link_only…` | – |
| Merge with a purge held | `test_T145_merge_uses_all_surviving_inputs` (E1, against the reference) | E2 and A not compared so |
| Cut overtaken while copying | `test_BK1_V2_post_snapshot…` | – |
| Cut between barrier and purge; proved and unproved restore; a log without the removal | **New** `test_W90_R3_a_cut_between_the_barrier_and_the_purge…` (`test_deletion`), four restores | The tier rules after the acknowledgement |
| Archive before a restore | `test_BK1_BK11e_T156_live…` | No blocked unit in that archive |
| T16(a) U3, U4 | `test_what_is_deleted_stays_refused_in_every_branch…` (`test_upgrade_serving`) | – |
| Expiry of a covered input after the removal, in each path | Only as U5 and U9 of T180, without a removal | **Not run as a joint case** |

### T180

U4 and U6 do not exist in the table of parts.

| Part | Existing tests | New test for the gap | Still open |
| --- | --- | --- | --- |
| U1 | `test_p55_*`, `test_p55c_a_key_is_checked_again…`, `test_p55b_a_search_whose_time_ends…` | `test_T180_U1_a_redaction_is_refused…` (`test_lifecycle`): waits at the payload store, the key store (twice) and the database | – |
| U2 | `test_p55c_U2_*`, `test_p55e_U2_*` | `test_T180_U2_a_private_act…` (`test_committer`): paused before the act and during it | – |
| U3 | `test_p55b_U3…`, `test_p55c_U2_no_segment…` | `test_T180_U3_a_batch_rebuilt…` (`test_long_text_index_db`): one input removed between the builds, for E1, E2 and A | F-B64-02 |
| U5 | `test_p55b_U5…`, `test_p55c_U11_*` | `test_T180_U5_a_check_that_time_ends_keeps_the_pin…` (`test_backup`) | – |
| U7 | `test_p55c_U7_*`, `test_p55e_U7…` | `test_T180_U7_a_finished_answer…` (`test_p47`): corrected source, withdrawn read permission and cancelled right, each in time and late, with a control | Reassembly and substitution |
| U8 | `test_p55c_U7_U8_*`, `test_p55c_U8…`, `test_p55e_U8_*` | None | Torn and one-copy appends with a stopped process (replica); an entry whose existence is unknown, blocked by time alone |
| U9 | None | `test_T180_U9_the_archive_keys_need_no_time…` (`test_committer`): in time, expired, clock unreadable, each beside an ordinary use; only four modules export keys | The import at a restore |
| U10 | The boundaries listed by P55C | None | Attended suspend and process stop; expiry at every boundary |
| U11 | `test_p55c_U11_*`, `test_p55e_U11_*` | None needed | – |
| U12 | `test_U12_*`, `test_p55b_U3…` | None | Item 3: timing at the bound workload |

The mapping of the existing tests rests on their names, the reports P55C and P55E, and reading the ones that I built on. I did not run or re-read all of them.

## Planted faults

18 rows `t163_*`, one block at the end of `tests/review_mutants.py`. All 18 were run and killed at an assertion. `--check-anchors`: 4383 definitions, 0 invalid.

| Test | Faults |
| --- | --- |
| W-62 | `confirmation_waits_for_removals` |
| W-62, lost reply | None: the test fails on the product itself. It passes with the repair in a copy |
| W-63 (a) | `all_areas_start_in_one`, `one_area_has_no_start` |
| W-64 | `notice_on_the_first_page_only`, `notice_in_the_data_only`, `no_notice_page` |
| W-90 R4 | `partial_discard_ends_custody`, `cancel_ends_a_send`, `unlisted_custody` |
| W-90 R3 | `language_change_hides_the_vector`, `restore_keeps_a_blocked_payload` |
| T180 | `redaction_reads_outside_its_time` (U1), `one_check_for_two_acts` and `checked_act_refused_at_its_end` (U2), `removed_input_in_the_next_batch` (U3), `pin_ends_before_the_check` (U5), `finished_answer_passes_a_fence` (U7), `archive_keys_need_time` (U9) |

Three notes. (1) The fault that evidence names for W-63 (a), "L1 starts at the later one", gives no wrong page here. The start would be outside the area, and the release check refuses the whole reply (`release_unavailable`). So I planted two others. (2) The restore fault is killed by the row "the log brings the removal". A cut after the barrier does not hold the payload at all. (3) The U5 fault ends the pin before the check begins, not at the refusal.

## Runs

Sandbox: TCP, no Unix sockets; load 10 to 25. All modules that I changed ran whole:

| Module | Tests | Result |
| --- | --- | --- |
| `test_committer`, `test_lifecycle`, `test_backup`, `test_overview`, `test_hidden_changes`, `test_increment16c6a_db` | 48, 29, 147, 99, 52, 84 | OK (2 skipped in `test_lifecycle`) |
| `test_increment11e_db`, `test_readers` | 18, 13 | OK, after the change below |
| `test_deletion` | 93 | 1 failure, F-T163-01 |
| `test_p47` | 97 | 1 failure, F-T163-02 |
| `test_long_text_index_db` | 40 | 3 failures (subtests of one older test), 2 skipped. Caused by my own test; after the change below I ran only the two classes concerned: OK. **Not rerun whole** |

The first whole runs showed that three of my tests disturbed others, or were disturbed, through the database that a class shares. Each now has its own class: `RemovedBetweenTwoBuilds`, `VectorAfterCorrection` and `Custody`. For the last one the helpers of `Holders` moved to a base class `HolderCase`, by one new class line.

`CrossScope.second_scope` (`test_increment16c6a_db`) can now be called twice in a class. One test of each other module that uses it ran: `test_increment16c8b_db`, `test_increment16c8c_db`, `test_bulk_delay_db`, `test_upgrade_serving`: OK.

No new test needs a Unix socket. The full suite was not run.

## Changes after a result

The tests were not all right at once. After a first run I changed at least these: the waits of U1 (the sealed bytes come before any key, so that wait takes no time of the request); the unreadable clock of U9; the bounded wait of W-62 (with the fault it hung); the column and the fourth restore of W-90 R3; the two faults of W-63 (a), third version; the three class moves. Earlier the scenarios of W-62, W-63, W-64 and R4 were corrected too; I have no full count. No expected result was taken from what the product did, with one point to check: I first expected no `gap_interval` after a proved restore. The product records one, and an older mutant requires it, so the test now reads `unproven_interval`.

## Answers

1. Findings: F-T163-01 and F-T163-02. No other tools or agents made findings; I started no agents.
2. Realized results: only test runs and planted faults, as listed. Examined: the parts above. Not examined: the parts marked open, real suspend, a replica, Unix sockets, the full suite. This is no gate evidence.
3. Variants: no scientific or parameter variants. Test versions: see "Changes after a result"; a lower bound. The criterion was the text of evidence and D4, not a better number.
4. D1 and D2: no consequential judgment rests on them. I made no search for recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/review_mutants.py` | `3bf1eadde343b8675c56afaf246d3e9c53eda42e0f1f92d5e1a42d19d8ae8b89` |
| `tests/test_backup.py` | `d9bd4e8e59a76b2851f71007f67723023ffc7f522c961e4bacdfdbeb96dcbb7d` |
| `tests/test_committer.py` | `beb48c4d86c0bfe3bc9b20a3af15021558ec7c60a68a245de92bf983604aa929` |
| `tests/test_deletion.py` | `4fe55f55989d8a14a48cd3e9fefa7c44672036f621459bdf1bafc52e65eac6e4` |
| `tests/test_hidden_changes.py` | `16a073dd817d940ce3e783f657d8ef8c31dc9073cfede0e0240926d1b6507092` |
| `tests/test_increment11e_db.py` | `959805912dc50d9c732236cb0fcc3e27178b189346e2498fca5e67ac122bfd26` |
| `tests/test_increment16c6a_db.py` | `b50a4d0bbb3927e87844ce9a30d9d264597a1143eca36c45e438691eb8f2ee22` |
| `tests/test_lifecycle.py` | `32122d35ca9a079dd9e36a948c19084f3f3e64ddaa6f25c1e97648c5ccf8cf30` |
| `tests/test_long_text_index_db.py` | `165e2f46c4d2734a012541fb79ebdc406881a950275555c3b3d1f0c70f98cd35` |
| `tests/test_overview.py` | `3895dfbc602de475cbe9158502cfbfab65a1fb38412c5f017780d05e60776207` |
| `tests/test_p47.py` | `c4979d6b2bd6ad68177392b244e99038f3094acedbb01f00ae4791bd6eef3e52` |
| `tests/test_readers.py` | `956e0998a6e02cdc75b93a9d09edbcc1a119c0ef7042a1dbd0d3e61c708c376c` |
