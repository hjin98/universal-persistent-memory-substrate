# P39 · reissues, passing outages, publication, overview clock · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10. Sources: the brief P39, and F-B29-01, -03 and -05 of the P37R2 review, added by the coordinator while I worked. No contract text and no schema was changed.

**Waiting for the owner's sentence.** The review raises a SERIOUS CHALLENGE to D4 §14.4 step 3: its rule on a row that cannot be read also covers an outage that passes. I built only the outage branch, by the proposed sentence: "A temporary key-store failure pauses replay or reissue without classifying the entry or its replacement as lost." What the rule makes of a row that is missing or damaged for good is unchanged.

## Repaired

1. **F-B24-12, F-P36-03: a reissued deletion beside another open entry.** `release` refused its preview page, and the log refused its confirmation. Now the page and the confirmation pass, in the scope of the old entry only.
   - The new request must belong to one resolution whose disposition is in the log. Principal, kind, request identity and scope must agree.
   - The page passes only for the actor of the preview, and only if the resolution itself wrote the request into that preview. This is checked when the page is assembled, released and sent. Later parts and a repeated reading go the same way.
   - A deletion is confirmed only with that preview. An ordinary preview under the new identity is refused, and so is the new preview under another identity.
   - Every other read, save and change stays refused.
2. **F-B29-01, F-P37R2-02: a passing outage during a restore.** An outage of the key store, or of the log's copy, now leaves the replay as it is, with its own cause. No scope is closed for it. The same command goes on. The reissue of a correction or redaction no longer says that the text is lost.
3. **F-B29-03, F-P37R2-03: publication.** When a later request completes a correction or redaction, its text is published at once, without the commit lock and not by the language step. It holds the lock of the logged operations, so no deletion can come between the check and the file. If the disk fails, the later request still succeeds, and the staging task tries again every five minutes. A start does so too, as before. A text that was deleted meanwhile is not published.
4. **F-B29-05, F-P37R2-04: how far a change came.**
   - The decision is completed from the committed row. The key of the stored result is no longer needed for it. A refusal still needs it, because its receipt can name identities that only the result holds.
   - `replica_unavailable` says `pending: true` and the `request_id` while the change has no decision, and `outcome` when it has one. A repeat with other arguments, or by somebody who lost the right, does not learn the outcome.
   - An outage after the decision, while the change waits for older senders, says `outcome: committed`. A deletion says its `deletion_id` and `status`. A failed barrier answers as before.
   - A reissue that stops says `resolution: committed`, and how far the new request came. The same command goes on with the same new request.
5. **F-P37R2-06: the overview cases of `test_lifecycle`.** The cause is the real 0.2 s. With the overview's clock twice as fast, two of the three named tests failed; four times as fast, all three failed, as in the P37R2 report. Four overview cases now have the still clock of `test_overview`, and passed with the fast clock underneath. Their demands are unchanged. Each SQL statement still has its real 0.2 s.

## Not repaired

- **F-B23-10 / F-B26-08** (`test_ENC_1_i…` fails now and then). It lies in `release._wait`, which the coordinator is changing for F-B29-07. I did not touch it and did not study it further.
- **A disk error (`OSError`) while a change publishes its own text** still closes the connection, although the change is in force. That is older. Only the later retry is new.

## Questions for the text

1. §14.4 step 3: the sentence above.
2. §§14.2 and 18: `replica_unavailable` speaks only of captures. Missing: "for a change in the log: `replica_unavailable{pending: true, request_id}`; it completes or is voided when the standby answers", and the same for `outcome` after the decision.
3. §18: the new field `resolution: committed` of a stopped reissue.
4. §14.6 and §12.6: a reissued **bulk** deletion is scheduled again. Its execution, `deletion_status` and `cancel_deletion` stay refused while the scope is closed. If the scope opens after `execute_at`, the owner may have lost the time to cancel. By reading, not tested.
5. §12.6: if a reissued deletion ends with `preview_changed`, its new page carries a token for an identity that is used up. The owner needs an ordinary new preview, which the closed scope refuses. By reading, not tested.

## Weak points

- For kinds other than deletions the arguments of the new request are not bound to the old entry; only identity, principal, kind and scope are.
- The list of texts still to be published is in memory. After a crash the start publishes them.
- Publishing holds the lock of the logged operations while it writes one file. A stalled disk holds up other logged changes for that time.
- After a committed resolution a reissue can still answer `reissue_replacement_lost` with the advice `set_aside`, which is no longer possible. This needs the staged text to vanish in between.
- The standby's outage is simulated at the committer. A real standby is a run for the coordinator.
- `restore_command.checked` still turns an outage in the test restore into `restore_incomplete{step: replay}` without the cause (F-B29-09, not mine).

## What is checked

- `UnresolvedDeletionAndContained` now runs the whole way: offer, sending, reading again in parts, confirmation and purge while the second entry is open. In between, six ordinary operations, an ordinary preview under the new identity and the new preview under another identity stay refused. A resolution without its disposition opens nothing.
- The replay is stopped at four places in turn and then goes on, with no closed scope. The reissue of a correction and of a redaction is stopped by the key store and then sent again, and the new text reads as expected.
- The answers after the loss of the standby, before and after the decision, for a restriction, a grant, a correction, a redaction, a deletion and a reissue.
- With the source before this piece the new tests fail, each run alone where one disturbed the next. The deletion case failed there at its first refused page, before I extended it. For the overview cases see repair 5.

## Runs

TCP, nice 19, at most three processes, on the final source. After the module runs only this report was written.

| Module | Tests | Result |
|---|---|---|
| `test_session_capture` | 46 | passed, 1 skipped |
| `test_deletion` | 52 | passed |
| `test_logged` | 22 | passed |
| `test_contained_restore_db` | 5 | passed |
| `test_committer` | 23 | passed |
| `test_lifecycle` | 24 | passed, 2 skipped |
| `test_release` | 19 | passed |
| `test_increment16c5_round1` | 14 | passed, 2 skipped |
| `test_increment16c5_round2` | 8 | passed |
| `test_restore` | 50 | passed |
| `test_increment16c5_db` | 22 | passed, 4 skipped |
| `test_worker_leases_db` | 56 | passed |
| `test_daemon` | 35 | passed, 4 skipped |
| `test_capture` | 27 | passed |
| `test_increment16c8a_db` | 35 | 1 error: no Unix socket here, 5 skipped |
| `test_backup` | 117 | passed |
| `test_large_capture_db` | 39 | passed, 2 skipped |
| `test_credentials` | 11 | passed |
| `test_increment16c8b_db` | 91 | 1 failure: F-P39-01, 16 skipped |
| `test_keys` | 25 | passed |
| `test_skeleton` | 38 | passed, 1 skipped |
| `test_archive_ops` | 36 | passed |
| `test_overview` | 67 | passed |
| `test_increment16c6b_db` | 19 | passed |
| `test_increment16c_db` | 24 | passed, 1 skipped |
| `test_replica` | 72 | passed, 36 skipped |
| `test_restore_assembly` | 51 | passed, 31 skipped |
| `test_increment16c6c_db` | 85 | 2 errors: no Unix socket here, 23 skipped |
| `test_increment16c8f_db` | 18 | passed, 17 skipped |
| `test_serving_exclusion_db` | 28 | passed |
| `test_coordination` | 20 | passed |
| `test_log_custody` | 6 | passed, 1 skipped |
| `test_upgrade_source` | 17 | passed |
| `test_index_rebuild_db` | 84 | passed |

- **Failure in `test_increment16c8b_db`: F-P39-01, older.** `test_Q3_9_overview_and_context_continuations…` got no page for `get_overview`. Alone it failed in every run: 3 of 3 with this piece, and 3 of 3 with the source before it. In the whole module it reached a later step before it failed. I did not look for the cause.
- The three errors in `16c8a` and `16c6c` are the missing Unix socket.
- One test of `16c5` was left out, because it never ends (F-P37R2-05).
- `test_worker_leases_db` passed, `test_ENC_1_i…` included. That is one sample.

**Mutants.** 41 new ones (`p39_`); each fails in its intended test. Two first survived, and a test and an intended test were corrected. Ten older anchors had moved and follow the new text; nine of them fail as intended. `c16c8f_q41_skip_pending_barrier` needs a socket here. Anchors: 2965 definitions, 0 invalid.

**To run outside** (Unix sockets, standby): `test_replica`, `test_restore_assembly`, `test_increment16c8f_db`, the skipped cases of `test_increment16c8a_db`, `16c8b`, `16c6c`, `16c5` and `test_daemon`, and the mutant `c16c8f_q41_skip_pending_barrier`.

## Answers

- **Findings.** Those above, with F-P39-01 (a test that depends on its order). From tools: none beyond them.
- **Realized results and null envelope.** I ran and read synthetic tests, mutants and one clock experiment. No gate evidence. Examined: the paths and modules above. Not examined: owner data, a live key store, a real standby, real disks that fail, the whole suite, and every case that needs a Unix socket.
- **Variants.** One product design per repair; none was chosen by comparing results. No product code changed after a test result, except two lines with a wrong name and one missing import. Changed after a result: new tests (one mutant survived because its branch was not reached, one survived because its test did not meet the case, one failed in an unintended way), all named in the logs. The clock experiment had four settings: the old tests at 1, 2 and 4 times the speed, the new ones at 4. All are reported. Earlier rounds: see the P37R2 report.
- **D1/D2 tensions.** No judgment here rests on D1 or D2, so I made no search of my own. The review of P37R2 lists its own. Not reached: other branches and outside records.

## Files (SHA-256)

- `src/upms/README.md` `ea6059c9fb78494bf66200e751ff00fcc8a1c9a89c80332d34fd88a0320096d0`
- `src/upms/capture.py` `54684cb81718309dfb914e89eae2232870f01bcee1ef6501e3e0d0c84fecb01c`
- `src/upms/committer.py` `598506e44428ba7631caaff9d6b7ef70cfc851c3eefcd6733442f10efb39e9c7`
- `src/upms/daemon.py` `93ddb528069f752c4496edd16b0cc44caac4617051cd32bc1c04fbfd57946d51`
- `src/upms/delivery.py` `063373d43bff252289bf4249b21f7057c8516379222c5863b96875aeecbcaf39`
- `src/upms/lifecycle.py` `e68d03dcfb36c5ab2446a28a216527cd1f6fbdc7b54a161a426e79d65d9c26c9`
- `src/upms/logged.py` `1328ed06d7bd737be6d8d77a2d3f2b92265a19d3869bef8ad0fd11b043e38a4e`
- `src/upms/release.py` `51b679344e5f15649c98cd12bc275fa7faf1007ed121804a04487b6d55285fd1`
- `src/upms/restore.py` `b949259789497fa6270cfb0c076592224d8b5fdcfb603f54747b95bcdb8d5919`
- `tests/review_mutants.py` `e49e9595d27b9a5cd7dffd21aa8e3399a22c771b2a94440eea3b709813381339`
- `tests/test_contained_restore_db.py` `6672e7e5689833e4bf0cfa34c6d390358e6208fb7d71f80744e21da8e71f5cf7`
- `tests/test_deletion.py` `18b72a4ca945e7c4fe245549676fda1794e577847d1afa31cc95f49b2b7eea4b`
- `tests/test_increment16c5_round1.py` `4e0d8a32007f528bc2220fd9fae4d4f48fc16b8d15186d1d6c475adcebdd7fc4`
- `tests/test_lifecycle.py` `dadd3fdce52255a175ff5dc0a6c4d5f8f75eb9258c6be0b13fa98ae2f551fdaa`
- `tests/test_logged.py` `16c821c855b4722a66893224b54a9f102ad8bf4b20d3b55975a8a50163d2136e`
- `tests/test_restore.py` `5e1aeba0f1d5ab200c2013c634baf9662aa2285181bff4ee5c257647abcb01d7`
- `tests/test_session_capture.py` `2a948886763a15b0efc31103527994166d6f8a4907583fa65969178319048ef0`
