# T164: the evidence points that review B76 left open (F-B76-07)

27 December 2026 · SSDP: no task assigns a version (package 7.2.1) · D4 · base F164 · by Claude (AI, Opus 5.6). Not independently reviewed. Read against D4 0.85 and evidence 1.89 with Amendments 1 to 23 and 25 to 28 (27: part A), in the one-text drafts of `cons086`.

Tests only. `src/` is unchanged. **Two new tests fail. Each shows a defect of the product and stays so until the repair.** One older test fails too, on the unchanged file as well (F-T164-03).

## Findings

**F-T164-01 · should · The backfill of mentions opens a deleted note.** Core §9.4 and D4 §15: after a removal commits, each new use is refused.
- How: `referents.backfill` picks declarations without a lookup key. It asks for a live data key, but not whether the note is deleted. Between the deletion and its purge the key is still live. So the service unwraps the key of a deleted note, opens its mention and stores a keyed digest of it. That can happen after the deletion was confirmed.
- Reach: only declarations without a `mention_key`, so notes that are older than migration 25. Nothing goes to a reader.
- Test: `test_W90_R4_the_backfill_of_mentions_opens_no_deleted_note` (`test_readers`).
- Smallest repair: in its first query add `AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = d.tenant_id AND t.logical_or_revision_id = d.revision_id)`. In a temporary copy the test passes with it. I ran nothing else against it.

**F-T164-02 · should · After a takeover a removal is confirmed while the first daemon still holds the text.** D4 §13.2: a holder clears by its own discard or its confirmed exit, "after a restart too"; "A closed connection or a signal sent is not enough".
- How: the lease of an idle daemon ends after 30 s. A second `upmsd` then takes it, as T10 (e) wants. The second one knows no readers of the first, and the wait passes at once.
- Reach: somebody starts a second daemon beside a living one. The test uses two processes with a `Committer` each. I did not run it with two whole daemons. I read their start and found no check of the first process.
- Test: `test_W90_R4_a_removal_after_a_takeover_waits_for_the_daemon_that_still_lives` (`test_committer`).
- Smallest repair, not tried: `committer.holder` already names host and process. After a takeover, keep each removal unconfirmed until that process has ended. The start time of the process must be added, since process numbers come again.

**F-T164-03 · test only · `test_p55_the_check_of_an_archive_holds_one_key_at_a_time` (`test_backup`) fails after another archive test.** It is older than this piece and I did not change it.
- With `test_T180_U5_a_check_that_time_ends…` before it, it failed in 3 of 3 runs, and with the unchanged test file in 2 of 2. Alone it passed.
- A probe in a copy of the unchanged file showed the second live key: it was left by one of the two checks that the test itself lets run out of time. A run of the garbage collector freed it. So the count depends on when that runs.
- Repair for a decision: collect after each refused check in the test. Or, if a refused check should leave no key even until then, clear its frames in the product, as `Committer.holding` does. I did neither.

No serious challenge. The two texts of F-T164-02 agree: the takeover is allowed, the confirmation is not.

## The points

**New** marks what I wrote. Faults have the prefix `t164_`.

| Point | Test | Fault | Open |
| --- | --- | --- | --- |
| 1. R3, vector | **New** `test_W90_R3_a_corrected_language_tag_withdraws…` (`test_increment11e_db`): after each of two corrections the note is out of E1 and E2, and in again after their next pass. The bodies of A keep their identities, an A pass has nothing to do, and the model is never called | `vector_made_again`, `exact_entry_stays` | – |
| 2. R3, the gap | **New** `test_W90_R3_a_restore_without_the_removal…` (`test_deletion`): status and refusal name the same interval, it begins at the cut and holds the time of the removal. Declining changes nothing. The record then has that interval, and all scopes are contained | `gap_from_the_restore` | – |
| 2. Containment and tiers after it | Existing: `test_BK4_contained_instance_serves…` (`test_contained_restore_db`), `test_BK3_unproven_interval_is_named…` (`test_increment16c8e_db`) | Theirs | – |
| 2. Removal and expired input together | Added to `test_W90_R3_a_cut_between…`, for its four restores: late, the kept note is refused for time and the removed one as not found; in time the kept one is read | `time_never_ends` | Only the read after a restore. Not run: the other paths of R3 |
| 3. R4, race at registration | **New** `Registration` (`test_readers`): for each of the 17 places a removal commits just before and just after it registers. Just after: it is waited for. In both: no key of a removed text is got | `custody_names_no_scope`, `removed_text_is_opened` | `_project_hubs`, before: F-T164-01. An answer registers without scopes and names them with its right, so there "just after" shows only that nothing is opened |
| 3. R4, fixed bytes against source | **New** `test_W90_R4_fixed_bytes_are_excused…`: the same answer, once with its reader gone, once not | `source_excused_with_its_right` | A sender with an unused check |
| 3. R4, late reply | **New** `test_W90_R4_a_key_reply_that_the_removal_overtakes…`: not used, not kept, and its object is gone before the reader ends | `late_key_stays_in_hand` | Memory itself is not looked at |
| 3. R4, restart | **New** `test_W90_R4_a_restart_confirms_only…` (`test_committer`): nobody else gets a live lease. After the kill the next one confirms, and the removal stands | `live_lease_taken` | F-T164-02 |
| 3. R4, child | **New** `HolderWithAChild`: the language process gets no file of the daemon, and the custody lasts until it has ended. `test_the_process_ends_with_its_parent` exists | `child_gets_the_files`, `custody_ends_before_the_child` | The forks of the worker's supervisor: by reading, they come before it has any key |
| 4. U1 | **New** `test_T180_U1_the_bound_of_a_redaction…` (`test_lifecycle`): a clock that stands still, each wait shown to be hit, 59.9 s passes and 60 s is refused, an older key ends the work earlier, a late key is not kept and the next request asks for it | `bound_is_open` | Only the redaction. See the note |
| 5. U2 | Existing, each with before and after the admission. Log: `test_p55c_U2_an_entry…`, `test_p55e_U2_an_entry…`. SQL: `test_p55c_U2_a_commit…`, `test_p55e_U2_the_check…`. Publication: `test_p55c_U2_a_publication…`, `test_p55e_U2_a_staged…` | `p55c_entry_unchecked`, `p55c_commit_unchecked`, `p55c_publication_unchecked` (in the list, not rerun) | – |
| 6. U5 | Added to `test_T180_U5_a_check_that_time_ends…` (`test_backup`): the pin holds until the files of the failed build are gone, and ends then | `pin_ends_before_the_failed_build` | – |
| 6. U9, import | Changed `test_T180_U9_the_archive_keys…` (`test_committer`): the real import in time, late and without a clock, each beside an ordinary use. The search for strings is gone | `import_needs_time` | The function, not a whole restore with a late clock |
| 6. U9, boundary | **New** `test_T180_U9_no_worker_and_no_reader…` (`test_worker_leases_db`): the two operations that give keys or fields refuse each scope key, and ordinary work never asks for an export | `scope_key_for_a_worker` | A new caller of the export inside the service, on a path that this test does not take, is no longer seen |
| 7. W-64, named task | **New** `test_W64_the_context_of_a_named_task…` (`test_hidden_changes`): a page that just fits is the notice with recovery for this task; a token less gives the envelope alone. Each page is judged by its own size, since new references change it by some tokens | `notice_needs_spare_room` | – |

**Note on U1.** The attempt's own deadline before that of the input is proved in `test_p55_the_acts_of_one_attempt…`. In a redaction the two begin together. A fault that restarts the work's time at each key survived my test and is killed by that one, so I dropped its row. The older faults `p55_each_act_its_own_attempt` and `p55_a_hit_starts_anew` fail in my test too.

## Runs

TCP, no Unix sockets, at most 2 test processes, load 10 to 17. The changed modules ran whole:

| Module | Tests | Result |
| --- | --- | --- |
| `test_committer` and `test_increment11e_db` | 69 | 1 failure: F-T164-02 |
| `test_readers` | 22 | 1 failure: F-T164-01 |
| `test_lifecycle` | 30 | OK, 2 skipped |
| `test_worker_leases_db`, `test_hidden_changes` | 71, 55 | OK |
| `test_deletion` | 99 | OK |
| `test_backup` | 147 | 1 failure: F-T164-03 |

After the whole runs I shortened one line in `test_readers` and added one assertion to the new test in `test_hidden_changes`. Only that class, that test and their faults ran again. The nine older tests that the table names outside these modules ran: OK. The full suite was not run.

Faults: 16 rows, one block at the end of `tests/review_mutants.py`. All 16 were run and killed at an assertion. `--check-anchors`: 4455 definitions, 0 invalid.

For the merge: in `test_readers` the table of `Custody` moved to a base class `CustodyKinds.kinds()`, which three classes use.

## Changes after a result

Several tests were wrong at first, and I changed them after a run: the removal in `Senders` had no tombstone; the recorded gap ends at the start of the restore and not at the acknowledgement, so I compare the unproven interval and only ask that the gap holds the removal; W-64 took four versions, because sizes vary; the child hides its files once it is ready, so they are read at its start. One fault survived and got another place (`time_never_ends`), one was dropped (above).

## Answers

1. Findings: F-T164-01, F-T164-02 and F-T164-03. I started no agents.
2. Realized results: only test runs and planted faults. Examined: the points above. Not examined: what the table calls open, two whole daemons, a replica, Unix sockets, the full suite. This is no gate evidence.
3. Variants: none of a scientific kind or of a parameter. Test versions as above, a lower bound. The criterion was the text of evidence and D4.
4. D1 and D2: no judgment here rests on them. I searched for no recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/review_mutants.py` | `57f22325db3b39e0d24f4818ef630eba90c3bbe9b41614d3b91b4810b67d27e5` |
| `tests/test_backup.py` | `721e8a28662141b5ad5051765bca926116ac11b790d782099aa2dea4b6e33902` |
| `tests/test_committer.py` | `b3b510297820513114e03f216bdfbd57e061202a3a7d0b90976e071c49ea6786` |
| `tests/test_deletion.py` | `40745e9e5fccfdf40001c1c4a7e4c468f81b68e040a5b7efeb8e777d9101773b` |
| `tests/test_hidden_changes.py` | `52c76dc5b416523a86f3b7f9017f05cbeebacc5ed5e6d3d71e7eed02c4cf662f` |
| `tests/test_increment11e_db.py` | `de99bc0da6710be1175bfbb4bf15dcb861e991a396fd2de6ba1a984cd36ce494` |
| `tests/test_lifecycle.py` | `dc2935d574c30c220ff6f9bb09fe1144b7e3f096f60ab5c06c7ff179aafa73d4` |
| `tests/test_readers.py` | `8b50c5c608d7e751fd6acaec91980b68de90bf013d65924f6e146765f1761b16` |
| `tests/test_worker_leases_db.py` | `d094f510ff9c7a55a93a1480b9b8411f3c5889239273440f4b119cf8bc0cd0fc` |
