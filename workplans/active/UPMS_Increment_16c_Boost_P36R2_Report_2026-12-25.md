# Increment 16c, boost P36R2: repairs of the acceptance tests — 25 December 2026

Implementer's record. SSDP 7.2.1. Tree: a copy of the newest merged state (40 pieces). In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10. Amendment 11 is a parked candidate. Only tests, their mutants and their README changed. **No product file changed.** Independent review and owner acceptance remain open.

## 1. What was repaired

The findings are those of the Sol review of P36R.

**F-B27-02, U4** (`tests/test_upgrade_serving.py`). The old test asked the restored store whether the text was there and then expected just that. So a lost text passed. Now the fixture and the copies that the test leaves decide.

- **Only the archive that the command wrote has the text.** The test opens this archive and finds the text's part in it. It destroys every copy in the instance. Then it asks for the exact bytes by a read.
- **No copy is left.** The archive is destroyed too. The test asks for the exact missing reference, the notice in the history and the refusal of the text.
- Both cases run before the first start and after the entry is decided. In the second branch two texts are concerned.
- **Result notices by identity.** The log is read while the command waits for its answer. The results of the decided entries after the restored archive must be exactly those with `missing_since_restore`. The redaction's own result is one of them, and the repeated request names it.
- **The purge comes before the service.** The first start is stopped right after its purge. The restore is not open, the socket does not serve, and the originals are gone. The process is killed there. The next start finishes the restore.
- **The closed scope is refused.** A read in the scope is refused with `restore_unresolved` exactly when `status` lists the scope as closed. In the U4 command test it is not listed today (SC-P36R-01), so the refusal itself is shown elsewhere: in this process, and by the command in `TheWayBack`, where a contradictory log closes the first scope. There a read and a capture of the owner are refused with the exact error.
- **"unknown" by the command.** A new test. Before the acknowledgement, the owner's capture and read are refused. After it, the owner reads the exact text. An agent with a valid credential opens a session, and that succeeds. Its read and its note are then refused with `scope_contained` and the restore's identity, without content. The old check could also pass when the session failed to open.

**F-B27-03, W-37** (`tests/test_large_capture_db.py`). The test compared sizes only. Now it records which identities a capture allocates before it asks for its turn. A successful capture shows which of them is the revision. Each manifest must name that revision and size. Each attempt has exactly one start row and one failure row, and there is nothing else.

**F-B27-04, T17** (`tests/test_increment16c8c_db.py`). Each fresh preview must carry a token. At the end the test confirms three of them, each alone. Each confirmation must succeed and delete exactly the target and its rendering. For this, the fixture now makes one target with its rendering after the other, so that one deletion does not change the preview of the next.

**F-B27-05, TE-02** (`tests/test_increment16c8d_db.py`). The history of the deleted rendering is read by its logical identity, at all three details. It has exactly one row, `deleted`, with no author and no session in the JSON or in the text.

**F-B27-06, W-55** (`tests/test_large_capture_db.py`). A new key offer now races the removals too. An offer has no record. So the position of every coordination write is now read from its own request. My first form read it from the answer and stopped with a `KeyError` under two faults, because the answer had been revoked. The order is now judged first.

**F-B27-07, the wording.** "Refused once", said of a continuation token, stands only in the P36 report (line 21) and the P36R report (line 32). Both are frozen records, so I left them. No README, source or test says it. **The correct statement:** a token whose visible projection has changed is refused with `history_changed` each time it is used, and the reader starts again at the first page. A token whose projection is unchanged continues.

## 2. What stays open

- **SC-P36R-01 (SERIOUS CHALLENGE, known; for the owner).** The start that writes the archive decides the undecided entry. U4 wants it unresolved. The two subtests are as they were, and fail.
- **F-B11-05 and Amendment 11 (known; for the owner).** The program never takes a replacement text from the archive that the command wrote. D4 §14.4 step 3 looks only in the restored state and in the log. U4 and core T04 want the text where a copy survives. The new subtests ask for the bytes, are marked OPEN, and **fail today, three times**. Until now a check that accepted either state hid this. A check beside them still holds: a text is served whole, or it is listed, said and refused; never a mixture.

I have no new question about the texts and found no new fault of the product.

## 3. Runs

At most two test processes at once, nice 19.

| Module | Result |
| --- | --- |
| `test_increment16c8d_db` | 30, pass |
| `test_large_capture_db` | 38 (2 skipped), pass; at 1 MiB, not at the full 10 MiB |
| `test_increment16c8c_db` | 36 (2 skipped), pass, at reduced sizes. `test_T159_…`, which failed in P36R (F-P36R-01), passes in this tree; I did not look for the reason |
| `test_upgrade_serving`, over the stand-in below | 14 tests, exactly the five subtests listed below fail |
| `test_upgrade_serving.U4RestoreAfterTheUpgrade`, without the stand-in | 1, pass |

Logs: `.dev/logs/boost/P36R2`.

**To run outside the sandbox,** which has no Unix sockets, from the tree, with `UPMS_PG_BIN` set, `UPMS_PG_TCP` unset and a short `TMPDIR`:

    PYTHONPATH=src:. python -W ignore -m unittest -v tests.test_upgrade_serving

Expected: exactly **five** failed subtests, no other failure, and nothing skipped for want of sockets.

| Test of `U4OverTheInstance` | Subtest | Times | Why |
| --- | --- | --- | --- |
| `test_the_restore_command_before_the_first_start` | "U4: the entry is unresolved and its scope is closed" | 2 | SC-P36R-01 |
| the same | "U4: the text comes back from the archive that the command wrote" (`secret`) | 1 | F-B11-05 |
| `test_the_restore_command_over_the_upgraded_instance` | "U4: the text comes back …" (`secret`, `elsewhere`) | 2 | F-B11-05 |

Then run the two mutants that need the command, `p36r2_open_before_the_purge` and `p36r2_purged_after_the_opening`. Look for the assertion named in section 4, because their test fails without them as well.

**The stand-in.** Here I ran the real command and the real `upmsd` over a scratch library that carries Unix sockets over TCP on the loopback address and imitates the peer's identity. It is not in the tree. With the old tests it gave the same two failures that the reviewer saw over real sockets. It is not evidence for the socket path.

## 4. Mutants

`review_mutants.py --check-anchors`: 2,912 definitions, 0 invalid. Every mutant below fails at an intended assertion.

| Mutant | Test | What the test sees |
| --- | --- | --- |
| `p36r2_same_size_wrong_input` (reviewer's) | W-37 | another revision in the manifest |
| `p36r2_no_fresh_preview_token` (reviewer's) | T17 | no token |
| `p36r2_fresh_token_of_no_release` | T17 | the confirmation is refused |
| `p36r2_deleted_history_author` (reviewer's) | TE-02 | an author in the row |
| `p36r2_offer_goes_first` (reviewer's) | W-55 | the offer's position before the removals |
| `p36r2_agent_served_while_contained` | U4 in this process, and "unknown" by the command | the agent gets the text |
| `p36r2_lost_result_unnamed` | U4 in this process | the lost result has no identity |
| `p36r2_open_before_the_purge` | U4 by the command | `open` where `replaying` is due |
| `p36r2_purged_after_the_opening` | U4 by the command | the original still stored after the purge |

The older mutants of the changed tests were run again and also fail there: `p36_` `refusal_is_the_result`, `exception_after_a_minute`, `short_saves_go_first`, `other_producers_overspend`; `p36r_` `record_goes_first`, `close_goes_first`, `failure_of_an_earlier_input`, `saturation_is_an_attempt`, `first_confirmation_refused`, `author_of_a_deleted_rendering`, `author_of_a_private_rendering`, `original_kept_until_a_start`, `missing_text_unlisted`, `missing_result_unsaid`. `p36_owner_served_early` has its own test in another module, which did not change. I ran it against the changed U4 test and `TheWayBack`, and both catch it. Everything by the command ran over the stand-in.

## 5. Weak points

- The U4 command tests and their mutants have not run over real Unix sockets as they stand.
- A test that fails today cannot show by its result alone that it catches a fault. For the command mutants I read the assertion.
- In T17, two calls repeat one confirmation. The token of only one of their answers is confirmed; the other is checked as present.
- W-37 learns the place of the revision among the allocations from a capture that succeeds. If the product allocates in another order when it refuses, the test needs a change.
- The stop after the purge uses a test failpoint of the product. "Does not serve" is checked at that moment, not over the whole start.
- In U4, the texts are destroyed as files in the instance's store. Other donors, such as a mirror, are not part of the fixture.

## 6. The four questions

- **Material findings,** also from tools: none new. The known ones are in section 2. No other agents took part.
- **Realized results.** I produced and reviewed development test results on synthetic fixtures. Examined: the modules and mutants of sections 3 and 4. **Null envelope:** real Unix sockets, full sizes (10 MiB, 100,000 records), the pilot corpus, production instances and the rest of the suite were not examined. "Nothing new" holds only for what was examined. Materiality: whether a result bears on a point of the brief or shows a wrong product state. No gate evidence was prepared.
- **Variants.** No product variant. Nine new mutants: the reviewer's four faults and five of mine, one for T17 and four for U4. They are deliberate defects, not candidates. Tests changed after I saw results: T17 three times (a target set that I had predicted wrongly, a second fixture, the expected bound of a receipt), W-55 once, U4 twice (a scratch folder, and a refusal check that also met a deleted record) and one mutant that did not anchor. The stand-in needed about five repairs before the socket tests passed over it. No expectation was relaxed to match the product: each new one follows the text, and the ones that the product misses stay failing.
- **Recorded tensions with D1 and D2.** The expectations come from D4 0.85 and evidence 1.89. I searched `workplans/active/` of this tree for recorded serious challenges of 20 to 25 December, and D1 1.22 for deletion, restore and missing records. I also searched D2 1.18 for deletion, redaction and restore, in the main working copy, because it is not in this tree. I found no recorded tension with either on these points. D1 asks that "as held then" names what a restore may have lost, which fits U4. From the Sol review of P36R, read and not checked again: F-W26-01 (`deleted` as a marker of D1 §11) is open and touches the deleted row of F-B27-05. One known tension is with D3: core T04 against D4 §14.4, section 2. Not reached: issues outside the repository, other branches, private deliberation. Predecessors were not read.

## 7. Changed files

| File | SHA-256 |
| --- | --- |
| `tests/test_upgrade_serving.py` | `ea0f275cd1dfcbd34d0e785698fbe6cd2f0ee6ab063764bc21afb2d774ce18db` |
| `tests/test_large_capture_db.py` | `594efdd3dbf092a38852cb8c6a586c2a128bb5523bf20eb3d0781cc93b071652` |
| `tests/test_increment16c8c_db.py` | `ae4c2c431947ac5310e248a1445e97530fceac31d1b901f77862156c78fab937` |
| `tests/test_increment16c8d_db.py` | `3dfd7604b33d9263a7e07833faf141086dc0fbc7dbf753412c0a9f6984238404` |
| `tests/review_mutants.py` | `2c7ec9ca8e6a0aa97343b4dd5894fae6fc82b95fc72b3707d9f643e5abd9ebc2` |
| `tests/README.md` | `ac71d7eabb8312e6260bd9b3076dbb29bcf6ffd06b7a05a2f213670a51bb8f8e` |

This report is new. Its hash is in the hand-back.
