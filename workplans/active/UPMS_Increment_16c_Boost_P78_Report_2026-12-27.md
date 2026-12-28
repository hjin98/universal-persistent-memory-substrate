# P78 · Custody of opened text and proofs of replies (B69, first half) · 27 December 2026

Governing SSDP version: none stated in the task, so the method of 7.2.1 applies. D4 implementation on the merged state F160. Author: Claude (Opus 5.6). This is a proposal for Codex's review; the author accepts nothing. In force: Amendments 1 to 23 and 25 to 28 of D4 0.85 with evidence 1.89 (27: part A only). Input: the Codex review B69 (`UPMS_Increment_16c_Boost_P55D_P55E_P72S_Sol_Review_2026-12-27.md`), findings F-B69-01 to -05 and -10, its notes on tests, and the lead's question about the failing arrival test. No migration and no changed text was needed. No serious challenge.

## Results by finding

| Finding | Holds? | Was | Now |
| --- | --- | --- | --- |
| F-B69-01, custody | yes | A commit's result carried an opened preview or offer. From the commit to the delivery nobody was registered as its holder | One shared rule in `CommitResult`: a result names its preview or offer and does not carry it. `deletion.preview_page` and `coordination.offer_result` open the stored one as registered readers. So nobody holds it in between, and a step never waits for its own hold |
| F-B69-01, snapshot | yes | `holding` did not check the snapshot that was read before it: a stored offer, preview or plan was opened after a removal from a snapshot before it | These openings use `Committer.reading`, which refuses with `payload_unavailable{key}` |
| Arrival test (from the lead) | product fault | See the next section | See the next section |
| F-B69-02, reply to a worker | yes | A key or opened fields went out after a removal, or after the 60 s, if the reply had waited | `Daemon.hand_over` asks before each piece of the frame whether the job's barrier and its time still stand. Before the first byte the worker gets the refusal with its code. Later the connection ends without a whole frame |
| F-B69-03, copy of a vector body | yes | A scan of a resident copy did not note its segment, so a removal did not count as one of what the page used | One line in `similarity._eligible_vectors` |
| F-B69-03, cut page | **no change** | The review says that a cut page keeps rows opened with a withdrawn key | A cut page is always of the index layer. It has nothing that the scope's shared key opened. Proof below |
| F-B69-04, closed result | yes | With the key store out, a repeated request answered without `request_id` and `result_available` | `Committer.commit` applies the proof that it already had for late replies. `Connection._refusal` does the same for a page that cannot be opened. A bare refusal of this kind has its size entry first |
| F-B69-05, two steps of a reissue | yes | A child that was refused before its entry answered without its identity. A late child reply could carry the proof of the resolution | Each step sets its own request and proof (`crypto.answering`). The end checks the child's time with the child's proof, then the resolution's time with that of the resolution |
| F-B69-10, attempt wrapper | yes | A second attempt around `read()` in `overview.py` | Removed |

## The failing arrival test

`BarrierArrival.test_p36r_removals_go_before_a_record_and_a_close_that_waited_over_a_minute_behind_a_lock` was right. **The product was wrong.** `Connection._dispatch` registered the whole of `record_coordination` as a reader of all scopes. A save gives way to a waiting removal and waits until no removal is left (Amendment 10, §16; W-55). The removal waited for that same reader until its 2 s were over. So each waited for the other.

The removal owes its confirmation here. Core §9.4 with Amendment 21 lets it wait for holders of covered material, and this save held none. I repaired the product and left the test alone. The registration of the whole operation is gone. P76 found the same cause on its own.

The lead also asked that the save look at its offer again after the wait. It does, and it did before: the preparation has its own reader, which ends before the save's turn. Over the wait the save keeps only record identities and digests. In its turn it opens the offer again (`_admit_offer`) or compares the labels again (`_ComparisonChanged`).

## Why the cut page stays as it is

I first made the cut page drop every row after a relevant removal. That broke `test_p61b_last_release_cut_returns_a_fresh_partial_page`, which demands that the rows of records that still stand are kept. I then looked at what a cut page holds. `partial_page` always packs the index layer, whatever the reader asked for. An index row has times, kinds, authors and identities. Only an event's excerpt is opened with the shared key, and the index layer leaves it out. The rows of withdrawn records are dropped already. So the reply holds nothing of what the removal withdrew, and I took my rule out again.

`test_p78_a_cut_page_has_nothing_that_a_withdrawn_key_opened` shows it: an index page opens nothing with a key of the scope, the rows of the cut page are the same as those of the index page, and the text is nowhere in the reply. This test passes on F160 too. The review's probe asks only whether an event row is there, and that is not enough to show a fault. **Codex should check this reading first.**

## Tests that B69 names

- **Stored offer** (`test_readers`). The fixture now states that the offer has a second page. My first repair of it still failed once in a whole run, because the labels were random and sometimes only one was similar. The labels now differ only by a number. Seven repeats in a row gave several pages each time.
- **11 rows against 12** (`test_hidden_changes`). **The test was at fault.** Its database is shared by the whole class. In a whole run the pages had up to 29 rows and were cut at the limit of 9,000 tokens that the test sets; I measured 8,612 to 8,852 tokens. Identities and tokens are random, so the last row fits or not. The limit is now 90,000, and the test states that no row remains.
- **U12 keep** (`test_index_rebuild_db`). The clock now passes 60 s after staging, and the test shows that the time of the batch is over. The switch then runs with one waiting note and opens only that note's text. The time that a switch takes under load stays open as F-B69-09.

One more test was wrong, on F160 as well: `test_p47…test_CM8_each_acknowledgement_waits_for_its_entry` gave one request identity to a rebuild and to a rotation. One request has one operation (D4 §6.2), and the product refuses that. The rotation now has its own identity.

## Weak points and open items

1. **A neighbour gap that I did not touch.** `purge.py`, `_execute`: a scheduled deletion computes its fresh preview without a registered reader, before the logged step. The file belongs to P77.
2. **A preview or offer needs one more opening** after its commit. If the key store fails just then, the owner is told that the request is done and its page is not available. The same request gives the page later.
3. **The check of a worker's reply costs one query per piece of the frame.** Its latency was not measured.
4. **A reissued child whose stored result holds a fresh preview** now shows only the identity of that result. Before, it showed the document without a release.
5. **If both steps of a reissue are late, the reply names the new request.** §14.4 says "the step actually blocked"; with both blocked, the choice is mine.
6. **A reissue whose new request is stopped before its entry** says only that the time is over. Nothing is proved of that request then.
7. A search with a stored plan is still registered as a whole, for all scopes, as P72S did it.
8. `_opened_page` and `_opened_offer` are the old bodies under new names, so that opening and delivery have one reader.
9. The planted fault `p78_save_waits_in_a_removals_way` ends in a `KeyError` where the test reads the removal's result; that is the form of the failure that the lead saw.
10. An early log of the fail-first run held a synthetic data key of a disposable database. I removed it from the logs, and the test no longer prints it.

## Lines in files of others

P77: `similarity.py`, the first line of `_eligible_vectors`. In `deletion.py`: `referenced_preview`, `preview_page`, `_opened_page`, `status_page`; `_affected` is untouched. P76 also changes `committer.py`, `daemon.py`, `logged.py` and `restore.py`. In temporary copies my changes went onto its files, and onto P77's, without a conflict of text. The joined state was not run.

## Measurements

Product code against F160 (`src/upms/*.py`): +140 and −98, so **net +42**, comments, docstrings and blank lines included. One row of `src/upms/README.md` was corrected.

## Runs

TCP on 127.0.0.1, nice 19, at most two test processes. Logs: `DEV/logs/boost/P78`.

**Before the repair.** On F160 three of the review's four probes that concern this piece failed (`base-probes.log`), among them the one on the cut page, whose reading I do not share; the stored offer passed once it had several pages. The arrival test failed (`base-arrival.log`). The new tests ran against the source of F160 (`before.log`): the custody, snapshot, worker, copy and closed-result tests failed at their assertions. Two only show that the old source has no such place: the one about a page that cannot be opened (no `_opened_page`) and the one about a frame that waits (no `job` argument). The reissue test failed there in two of its cases, the closed result and the late new request; that run was on screen only.

| Module, run whole | Result |
| --- | --- |
| test_readers and test_large_capture_db (first run together) | 59 OK, 2 skipped; with the arrival test |
| test_hidden_changes, test_overview, test_coordination, test_increment16c7_db | 192 OK |
| `test_committer` | 46 OK |
| `test_contained_restore_db` | 17 OK |
| `test_daemon` | 36 OK, 4 skipped |
| `test_deletion` | 90 OK |
| `test_increment11c_db` | 42 OK |
| `test_increment16c5_db` | 23 OK, 4 skipped |
| `test_increment16c5_round1` | 20 OK, 2 skipped |
| `test_increment16c5_round2` | 8 OK |
| `test_increment16c8b_db` | 91 OK, 16 skipped |
| `test_index_rebuild_db` | 92 OK |
| `test_lifecycle` | 28 OK, 2 skipped |
| `test_logged` | 41 OK |
| `test_opening` | 32 OK, 1 skipped |
| `test_p47` | 98 OK |
| `test_p65` | 12 OK |
| `test_p74` | 19, of which 2 errors in `CaptureCuts`: no Unix sockets here (`test_BK6_known_configuration_replay_and_disable_at_the_gate`, `test_W67_capture_refusal_separates_the_commit_and_reply`) |
| `test_readers` | 16 OK |
| `test_release` | 23 OK |
| `test_restore` | 62, one failure: `test_r6t01_…` wanted the old short refusal. Corrected and passed alone; the module was not run again |
| `test_restore_assembly` | 71 OK, 33 skipped |
| `test_serving_exclusion_db` | 33 OK |
| `test_session_capture` | 55, 1 skipped, one failure: `test_direct_explain_release_failure_emits_no_evaluation`. It fails on F160 too and is not of this piece; left as it is |
| `test_worker_leases_db` | 70 OK |

The run of `test_readers` that failed on the offer fixture is `readers-first.log`; the table shows the run after its repair. `test_restore` and `test_committer` each held one older expectation without `request_id` and `result_available`. Amendment 14, §14.2, demands both, so the tests now demand more than before.

**Not run here:** the classes that need Unix sockets, which the sandbox refuses. They are 33 skipped tests of `test_restore_assembly` (daemon, standby and physical recovery), two of `test_large_capture_db`, and the skipped ones named above. `test_large_capture_db` ran with 1 MiB, not with the full 10 MiB.

**Planted faults.** 15 with the prefix `p78_`, and all 15 fail. Eight older ones lost their anchor: `c11c_preview_reference_recommits`, `c11c_r2_offer_crosses_sessions`, `c11c_r3_offer_requires_declarations`, `c16c8b_r2_bk10_pending_reissue_not_resumed`, `p55e_late_work_without_its_entry`, `p72s_offer_unregistered` and `p72s_preview_unregistered` were moved to the new place and fail there; `p72s_fresh_preview_unregistered` went, because `p72s_preview_unregistered` now covers its place. Five other `p72s_` faults still fail. The anchor check is clean (4,379). Logs: `mut.log`, `mut2.log`.

## The four questions

1. **Findings.** The arrival fault was in the product. F-B69-01, -02, -04, -05 and -10 hold, and -03 holds for the copy of a vector body only. Four tests were wrong or unstable, two more expected too little, and one fails on F160 for another reason (`test_direct_explain_release_failure_emits_no_evaluation`). The gap in `purge._execute` is open. No other agents or tools were launched.
2. **Realized results.** Software test results on synthetic data only; no scientific results and no gate evidence. Examined: the paths above, by test. Not examined: Unix-socket and native worker runs, the joined state with P76 and P77, load and latency, the full input size, other holders of opened text beyond those named.
3. **Variants.** One line of repairs, with these changes after seeing results: the cut-page rule was written, failed an older test and was removed; the worker check was moved out of the serving turn, because it waited for itself there; the reissue test was rearranged three times; the offer fixture was repaired twice. Selection: the sentences in force and the tests named here. All descend from F160.
4. **D1/D2.** I relied on no D1 or D2 authority for a consequential judgment, so I searched for no tensions. B69 links F-B69-03 to D1 F-46; my reading of the cut page rests on D4 §11.3 and §15.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/committer.py` | `e9cad4952e252fa2c84a10b96a21aa236b7c5d6a7c2f895ba6c31fb58ee6bad5` |
| `src/upms/coordination.py` | `e6b8219eeb16b78c2d009e6f1a61a945cdf5973f42f79f30d023f29c7fa5fb6b` |
| `src/upms/crypto.py` | `a9bf070da0dad67446c4d9655dff4d3a10e94df24333283ec2dad6e1d59bd685` |
| `src/upms/daemon.py` | `a337ce6d7a2907339e15c7d3292ed6621606cab9207609cb4ae2f313cbbb56f6` |
| `src/upms/deletion.py` | `9fc1226db483394a4093451c6c59cf9a69755ed62b95a1322a275e613abd99d0` |
| `src/upms/logged.py` | `8eb5c4360fab223577f3347eecc1cd4461893b4accfc19ad582bb889b2dac893` |
| `src/upms/overview.py` | `5934a55f20fbd0d9ddf8fc0a7de13e1cd2a78929a732756e3a69aca6ff0100c8` |
| `src/upms/README.md` | `963660b385445d3325bebd4a81bccaccba5b6f2c123d4fe85519877263b64e7f` |
| `src/upms/restore.py` | `ae38877479f0ab5e82dc184f520c2b30e961d79038602a7142f08db40a8fce70` |
| `src/upms/similarity.py` | `0921929d2c4f38cbf5da7ff162862953471b405ff1145a1ee87f2ff598189b21` |
| `tests/review_mutants.py` | `a2b84f509e022557c11b4a8f1c6f6917581054d677ec6cd481f0886af9a90bb1` |
| `tests/test_committer.py` | `9245874527f4dcfca9786ddf542832d06e071730870b15f6cdf3f6cb2c877ef7` |
| `tests/test_contained_restore_db.py` | `9d3cf9738f81d8b5ac548f14af4936a49b3a61979360b13b5a24448b9e3e3ec4` |
| `tests/test_deletion.py` | `7508cef0aad3ce8939d7ed82ba41ecc61b988a5a32feb0c937a41e3438d3b1ff` |
| `tests/test_hidden_changes.py` | `11d59cde65f148379a01bd1a064122fc663c0de61b30a6bdf56585ce6a57365c` |
| `tests/test_increment16c5_db.py` | `8881c20e449ec56812e373bcd86c7e92e7722891facde9ee452fa42b7b6cd2cf` |
| `tests/test_increment16c5_round1.py` | `28fc8e7c772c19ebd619090dd4fba3123ad4c758c4a59e79f15644d0c79b24f3` |
| `tests/test_increment16c5_round2.py` | `8dcedcb128e14398f729a8d9a9eae03bf793d0652b159ddf8fd032b971512500` |
| `tests/test_increment16c7_db.py` | `13c3740e45556b9193ddcdfe6a0060591c1ea433cbc4c5ee0d2aea81290cd2fa` |
| `tests/test_increment16c8b_db.py` | `5e72cdad0b5752dcabaa88dccf40183c5adbc8abc829104f03d241bf18b6bfeb` |
| `tests/test_index_rebuild_db.py` | `428495b17396bc65825b7bbd6a745244fa44ddd9a88ea987610f1fd6fde0358f` |
| `tests/test_opening.py` | `07467ac07c91ff7379db67aade69107cad0fcb0fdcf39dfa09783a51574da7e3` |
| `tests/test_p47.py` | `e678b8836be5b8a4aadf8e57008cb86bb2f74b9bcda1892e6c6df3e3a9709390` |
| `tests/test_readers.py` | `83c7bca2bac90eb934556aae21f11ef5a885cbdcf29924406e52148451af5161` |
| `tests/test_restore.py` | `701ab896196e898e4a2173662edfe46d9aa9b2c84c529c44601b739907830974` |
