# Increment 16c boost P65B: an entry for every acknowledgement of a write, and two gaps of the outage table · 26 December 2026

Written by Claude (Opus 5.6). Not independently reviewed. SSDP 7.2.1 (no other version is assigned). Texts: D4 0.85 and evidence 1.89 with their amendments in force on 26 December 2026. Base: `boost/F147`.

## Result

- 18 owner and adapter writes answered without the size-only entry of D4 §13.1. All now get it in one place of the dispatcher.
- After a log conflict, a memory request, a captured turn and an accounted control now hear only `release_unavailable`.
- The outage table now has an index worker that holds the fence, the loss of the session that watches the fence, and the primary database.
- One of the new tests fails and stays so. It shows a product defect that belongs to P66R (F-B65-03).
- Nothing was accepted, committed or ratified. Five questions about the text are open (below).

## What was wrong

D4 §13.1, as amended by A13 and A14: "A response without memory content (an envelope-only response, a write acknowledgement) […] commits instead a **size-only accounting entry** […] before it is handed to the send owner." If the entry cannot commit, "send only `release_unavailable` and the protocol reply identifier".

P65 repaired four controls (F-P65-01). I went through every operation of the dispatcher. These 18 still answered without an entry:

`capture_direct`, `capture_turn`, `session_open`, `config_apply`, `restore_resolve`, `restore_review`, `backup_config_set`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads`, `restore_prepare_live`, `scope_key_rotate`, `index_key_rotate`, `deletion_outside_answer`, `approve`, `rebuild`.

The first six are those of the brief. The other twelve are those of Codex's F-B65-09. I found no further one.

## What changed

- **One place.** `Connection._answer` in `daemon.py` runs the operation. If it is one of the 18 (`RECEIPTS`), `_acknowledged` writes the entry before the reply goes. The scope lookup, the size and the commit are one step. If any part fails, the answer is `release_unavailable` alone and the write stands. The four controls of P65 and the bare acknowledgement of P66 use the same step.
- **`session_open`.** If its entry fails, the connection forgets the session. The same request then opens it again.
- **`restore_prepare_live`.** If its entry fails, the instance leaves its quiet state. Otherwise it would have stayed closed, because nobody had been told to go on.
- **Without a tokenizer** nothing can be sized. The 18 writes are then refused before anything is written. This is a change of behaviour for direct entry. While a restore is closed they still run.
- **Log conflict.** See the next section but one.
- `src/upms/README.md`: I-74 and I-78 say this.

A test puts every operation of the dispatcher into one group. A new operation fails that test until somebody decides its group.

## Replies judged as not covered

| Reply | Why |
| --- | --- |
| `ping`, `status`, `hostcheck`, `explain_capture`, `backup_status`, `backup_inventory`, `backup_kit`, `deletion_outside_question` | They are neither "an envelope-only response" nor "a write acknowledgement". They show the owner the state of the system. |
| `restore_resolve` and `restore_review` without a request ID, `rebuild` with `status` | These forms only show what stands. They write nothing. |
| The page of a reissued deletion | It carries memory content and already has its release record. A second entry would count it twice. |
| Any of the 18 while the restore stays closed | No committer serves then, so nothing can be recorded. The existing tests of a restore ask for the plain answer. This is the weakest exemption: no sentence states it. |

The first row is my reading, and Codex reads it otherwise. For my reading: §10.10 speaks of "Every result returned to an agent session". `status` and `backup_status` must also answer while nothing can commit. Against it: the parenthesis in §13.1 can be read as two examples of "a response without memory content", which would include every reply. Three replies are near the line. `backup_inventory` with a new scan records what it lists. `backup_kit` can create the signing key once. `deletion_outside_question` may count as "deletion status", which §13.1 names among memory content.

## The refusals before an operation starts

| Gate | Who needs an entry | What they hear |
| --- | --- | --- |
| Log conflict | A memory request by an agent or the owner, a captured turn, and the seven controls whose refusals are accounted. `restore_review` is one of them | Changed: `release_unavailable` alone. After a conflict every commit is refused, so the entry can never stand |
| Log conflict | Every other operation of the owner, `session_open`, `begin_send`, `end_send` | Unchanged: `recovery_log_unavailable{reason: log_conflict}`. The exemption is I-78's "`upmsd`'s refusals before any operation runs" |
| Gate after a restore | Agent sessions and captured turns | Unchanged. The entry is written if the standby and the keys are there, else `release_unavailable` |
| Closed restore | Memory requests | Unchanged. §18 (A17) states the entry |
| Log replay at an ordinary start | Nobody gets one today | Unchanged. F-B65-03 names it, so it is P66R's. The agent's adapter already turns the code into `release_unavailable` |

I-78 names two codes after "refusals before any operation runs", and `log_conflict` is not one of them. So the exemption in the second row rests on the general words. The owner still sees the conflict in `backup_status`.

The gate after a restore gives the owner's memory requests a bare `replica_unavailable`, while the log conflict now gives them `release_unavailable`. The two differ because existing tests ask for the named reason of §18 (A9) there. No text explains the difference.

## The outage table

- **A worker with a lease.** `test_W66_W67_a_workers_lease_is_answered_before_every_outage`: `delete_confirm` with all seven sets of K, L and R, `correct` and `redact` with L and KLR. At two seconds the answer is the deadline code alone. After clearance it is the remaining dependency.
- **The session that watches the fence ends.** The fence keeps its precedence: the deadline code, not success.
- **The primary database** (Amendment 26, part C). New class `Primary`: `redact`, `set_session_grant`, `delete_confirm` and the controller, each cut at the entry and at the decision, and at delivery where there is a reply; first attempt, without its record, and a retry. `correct` was already in `test_p47.DatabaseOutage`, so it is not repeated.

## Findings

- **F-P65B-01, repaired.** The 18 replies above.
- **F-P65B-02, repaired.** `restore_prepare_live` would have left the instance closed for ever when its reply was lost at the entry. It follows from the repair and had to be solved with it.
- **F-P65B-03, open, P66R.** An outage while a retry looks up a deletion that is already decided gives `payload_unavailable{database}` without `request_id`, `outcome` and `result_available`. §14.2 asks for them. This is part of F-B65-03. **`test_p65.Primary` fails here on purpose** (`delete_confirm`, cut at delivery, "a retry").
- **F-P65B-04, open.** Refusals of `capture_direct` (`replica_unavailable`, `payload_unavailable{database}`) go out without an entry, those of `capture_turn` have one. W-67 asks for `release_unavailable` alone "with the standby unavailable and required reply accounting blocked", while `test_replica` asks for `replica_unavailable`. I changed neither.
- **F-P65B-05, open.** `upms add` makes a new request ID for each call and does not show it. After `release_unavailable` a repeat by the owner makes a second record.
- **F-P65B-06, repaired in the test.** `test_W66_a_right_that_returns_before_the_accounting_gives_the_ordinary_reply` failed on F147 (F-B65-10). It counted attempts where the text counts entries.
- **F-P65B-07, repaired in the test.** `BlockedReissue`, step "at delivery", depended on timing, on F147 too. It now cuts at the fence of the committed change.

## Questions for the text

1. Does "a response without memory content" in §13.1 include the owner's reads of the system's state?
2. "So a retry returns the result (§6.2)" cannot hold for eight of the 18: `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads`, `restore_prepare_live` have no request identity. A repeat is a new write or a refusal.
3. What may a write acknowledge while the restore stays closed and nothing can be recorded?
4. Is `log_conflict` one of I-78's refusals before any operation runs?
5. Is `deletion_outside_question` "deletion status"?

I raise no SERIOUS CHALLENGE. Question 2 comes nearest: the sentence is true only for operations with a request identity.

## Measurements

Capture is the hot path. The entry is one more small commit after the capture's own. It cannot go into the write's transaction: if the entry failed there, the write would be rolled back, and §13.1 wants its outcome unchanged. No other commit follows a capture that could carry it. With the online replica the entry also waits once for the standby.

`capture_direct` and `capture_turn` through the daemon's dispatcher, real PostgreSQL, `fsync` on. Old and new code in turn, 60 samples of each kind per run, same minutes. Median wall time in ms, with the processor time per call in brackets. "Fresh" opens a new connection for each capture.

| Run (load) | Direct, old → new | Turn, old → new | Fresh, old → new |
| --- | --- | --- | --- |
| 1 (12, 10) | 396 (8.8) → 444 (8.6) | 400 (9.2) → 454 (9.6) | 400 (11.6) → 463 (11.8) |
| 2 (11, 10) | 373 (8.9) → 457 (8.9) | 375 (9.3) → 457 (9.9) | 384 (11.6) → 472 (12.1) |
| 3 (11, 12) | 380 (8.5) → 461 (9.2) | 379 (8.9) → 457 (10.1) | 393 (11.2) → 467 (12.3) |
| 4 (23, 29) | 450 (11.0) → 572 (12.1) | 458 (11.5) → 572 (13.4) | 455 (14.1) → 584 (16.2) |

So a capture takes about 50 to 85 ms longer at a load near 11, which is 12 to 23 %, and up to 1.2 ms more processor time. Run 4 fell into a rise of the load and shows 115 to 130 ms. Every commit is slow on this host at that time, so the share says more than the milliseconds. The standby's part was not measured.

## Runs

All in the sandbox over TCP, `nice 19`, at most two test processes, except for a short time early on, when I ran more by mistake and stopped the surplus.

| Run | Result |
| --- | --- |
| `test_p65` | 12 tests, **1 failure**: F-P65B-03 |
| `test_p47` 84, `test_daemon` 36 (4 skipped), `test_contained_restore_db` 12, `test_session_capture` 55 (1), `test_deletion` 89, `test_archive_ops` 42, `test_skeleton` 38 (1), `test_lifecycle` 25 (2), `test_serving_exclusion_db` 32, `test_stalled_upload_db` 2 (1), `test_gateb_routing` 71 | OK |
| `test_increment16c5_db` 23 (4), `16c6a_db` 84, `16b_db` 25, `16c8b_db` 91 (16), `16c8e_db` 21 (8), `16c8f_db` 18 (17), `11c_db` 42, `11e_db` 17, `11e_repair_db` 19 | OK |
| `test_worker_leases_db` 65, `test_index_rebuild_db` 84, `test_save_work_db` 19 (9), `test_restore` 62, `test_upgrade_serving` 17 (5) | OK. This batch began before the change for the log conflict |
| `test_increment16c6c_db` 85 (23), same earlier batch | 2 errors: `RoundTwoMirror`, refused sockets |
| `test_increment16c8a_db` 46 (5) | 1 error: `RetiredNamesMirror`, refused sockets |
| `test_logged` 38 | 1 error: `bare_error` (F-B66-07). It is in the unchanged file of F147 and belongs to P70's repair |
| `test_restore_assembly` 70 (33) | 3 errors. One was a stand-in without a release boundary; I gave it one. After that its class `RestoreLogic` (27 tests) has 2 errors, the same two as on F147: `test_p54x_the_fence_of_a_reissued_request_…` |
| `test_replica`, classes `ReplicaCases`, `ReplicaMirrorCases`, `ReplicaNodeLoss`, `ReplicaBackups`, 41 tests, with the log copy as a file instead of its socket | 4 fail, and the same 4 on F147. Two need the real socket service (`RL1f_g`, `T13c`). `C18_37_a_start…` is F-B65-10. `BK6_frame_boundary…` still asks for `log_conflict` where F-B66-07 wants `release_unavailable` |
| Anchor check | 4075 definitions, 0 invalid |

`test_gateb_integration` was cut off by my own limit of 15 minutes. It has no result.

**Run outside the sandbox:** all of `test_replica`, `test_migration_contract` (39 errors here: its set-up may not write below `/tmp`), the socket and `InitCase` tests of `test_daemon`, the 33 skipped tests of `test_restore_assembly`, the skipped tests of the other modules above, `RoundTwoMirror` and `RetiredNamesMirror`. A test that starts its own `upmsd` without the stand-in tokenizer will now get `release_unavailable` for a write. I changed two fixtures for this (`test_daemon`, `test_migration_contract`); there may be more.

## Mutants

17, prefix `p65b_`. Each fails at an intended assertion.

| Mutant | What it plants |
| --- | --- |
| `a_write_is_left_out`, `no_write_is_recorded` | An acknowledgement without its entry |
| `reply_beside_its_entry` | The reply goes although the entry failed |
| `lookup_before_the_step`, `size_outside_the_step` | A part of the step stands outside it |
| `session_stays_open`, `quiesced_for_ever` | What the lost reply leaves behind |
| `listing_is_a_write`, `rebuild_state_is_a_write`, `page_is_counted_twice`, `closed_restore_is_silent` | The four replies that are left alone |
| `written_and_never_sized` | A write that could not be acknowledged |
| `turn_of_another_session` | An entry that names a session that is not the owner's |
| `conflict_is_told` | The refusal after a log conflict without its entry |
| `worker_is_no_fence`, `outage_ends_the_watch`, `outage_without_its_phase` | The outage table |

`outage_ends_the_watch` survived its first test, which ended only one of the sessions that watch. The test now ends each. The test of `outage_without_its_phase` fails by one case without the mutant (F-P65B-03) and by seven with it. Five older mutants of P65 and P66, whose anchors I moved, were run too and fail.

## The four questions

**Findings.** F-P65B-01 to -07 above. I launched no agents. The tools gave no further finding.

**Realized results.** Synthetic test results, planted faults and timings; I produced and ran them. Examined: the replies, the rows of the entries and their sizes, the effects of the writes, the log in both copies, the state after a retry. For 13 of the 18 writes the real handler ran with a failing entry. `restore_prepare_live` ran with its archive step replaced. `approve`, `backup_reconcile`, `restore_attest_continuity` and `restore_repair_payloads` have only the test with a stand-in handler. Not examined: real Unix sockets, the log service, the cost of the standby round trip, the whole suite, live providers, owner data. I counted a result as material if it can change what a caller is told or what is recorded.

**Variants.** One design of the repair, with at least four changes after seeing results: the entry's place in the dispatcher, the session that is forgotten, the end of the quiet state, and the log conflict. The tests changed at least ten times, mostly their fixtures; two changes corrected tests of others (F-P65B-06, -07). Both are lower bounds: part of my earlier history is known to me only from a summary. The timings compare two code versions, old and new, in four final runs and three earlier ones; the earlier ones used an earlier version and showed about 65 to 130 ms more at a load of 23 to 29. Nothing was selected by them. There are no held-out data.

**Tensions with D1 and D2.** No judgement here rests on D1 or D2, and I did not search for tensions there. For D4 §13.1 and I-78 I read F-B65-03, F-B65-09, F-B65-10 and F-B66-07 (all by Codex, open when I read them) and F-P65-01 (Claude, repaired). The conflict of my reading with F-B65-09 about the owner's reads is open.

## Changed files

Against F147. The product code grew by 32 lines net (`daemon.py` +58 −26, `delivery.py` +1 −1).

| File | Lines | SHA-256 |
| --- | --- | --- |
| `src/upms/daemon.py` | +58 −26 | `8ac6ebb2c6dc6e6ae34ed9e4f44834ce14d1ffb68b8535851a2623598ff6f3f8` |
| `src/upms/delivery.py` | +1 −1 | `01e84960c69ffc4a4a9012b84929403c6db959d1afc46b3a58d5aef1f61a8db6` |
| `src/upms/README.md` | +2 −2 | `829c3623764d03259981e1be4333ce00929c33af59026ac578ec379117434622` |
| `tests/README.md` | +6 −1 | `0f68d38d345a0c4fbd1546e8a460783868292d1fee3de3874c76d1e1bc383020` |
| `tests/review_mutants.py` | +61 −8 | `e515d172787e96abd67b893d79168052a128ac611da0a125f38aaf08eefd0218` |
| `tests/test_contained_restore_db.py` | +53 −2 | `420c0df9b87a4af69098718db8bfdf25d57ddbdf2fec1d9fc0d93680e145149d` |
| `tests/test_daemon.py` | +4 −4 | `76a94127a4784554c7ff0b9bc075bc38aa1978cd342ec10e717b1170ed9c276b` |
| `tests/test_migration_contract.py` | +2 −1 | `9ec04dfbf89c8558714792ed14e10cbcc7dcfbec7add3f3c1a71c38e3d51f760` |
| `tests/test_p47.py` | +251 −9 | `d31a564980b7645d9e7f51a49e8777dec0c7799f89f83951eee1488d08643185` |
| `tests/test_p65.py` | +137 −8 | `5102b826089cd4010bac6c3ad2f21e7238814b4c17b44541e514886c0e9e9047` |
| `tests/test_restore_assembly.py` | +2 −0 | `c35fff8aff66d9f02cc066f912b00e591b024983c049e5ca0fb1604b75a05535` |

**For the merge.** P66R works on `_outage_refusal` and on the handling of outages near it. I changed that function in two lines: it takes another refusal than the outage, and `begin_send` and `end_send` are no memory requests there. P72 may touch the lines around `_answer`.
