# Increment 16c boost P65: the outage combinations of W-66 and W-67 · 26 December 2026

Written by Claude (Opus 5.6). Not independently reviewed. SSDP 7.2.1 (no other version is assigned). Texts: D4 0.85 and evidence 1.89 with Amendments 1 to 17, 19 to 23 and 25. Base: `boost/F135`.

## Result

- Evidence gap 7 is closed for the key store, the log copy and the data replica: five operations, each step, each outage alone, in pairs and together. The limits are below.
- One product defect was found and repaired: **F-P65-01**.
- No contradiction was found in the ratified text. Three places need a reading (last section but two).

## F-P65-01: an owner's control was acknowledged without its record

**What is wrong.** D4 §13.1 asks for a size-only entry before any write acknowledgement is sent. If that entry cannot commit, the caller gets only `release_unavailable` (C-13.1-7, C-13.1-8). `Connection._logged_control` returned the success directly. It serves `set_session_grant`, `set_permissions`, `set_scope_config` and `add_restriction_tag`. With the standby out after the confirmed commit, `set_session_grant` was acknowledged. W-67 says "Require no acknowledgement".

**Evidence.** Before the repair, `set_session_grant` answered success in each case where the reply's record could not commit. The mutant `p65_unrecorded_control` puts the old code back and fails with `{} != {'error': 'release_unavailable'}`.

**Repair.** Six lines in `daemon.py`, one in `delivery.py`. The entry holds the size of the reply that is sent. An instance without a tokenizer now gives `release_unavailable` for these four operations, as the agent operations already do.

**With P66.** P66 changes the lines just above and has the same one-line change in `delivery.py`, where it renames `bare_error` to `bare`. Its copy still returns the ordinary acknowledgement without a record, so this repair is needed there too. When the two are joined, write `bare=True`. P66 also turns a database error during the record into `release_unavailable` for its own reply; this repair does not.

**Not repaired, by reading the code only.** `capture_direct`, `capture_turn`, `session_open`, `config_apply`, `restore_resolve` and `restore_review` also seem to return a success without a size-only entry. I did not run them or look at every owner operation, and W-66 and W-67 do not name them. Whether §13.1 covers them needs a decision: reading I-78 lists the answers without an entry and does not list these.

## The cases and their required answers

K is the key store, L the log copy, R the data replica. The answers were derived from §§12.5, 13.1, 14.2 and 15 before the program was run. They stand as a literal table (`ANSWERS`) in the test.

| Sign | Required answer | Required state |
| --- | --- | --- |
| k, l, r | `payload_unavailable{kms}`, `recovery_log_unavailable`, `replica_unavailable`, each with `pending:true` and the request ID | The entry stands. No decision in both copies |
| .k, .l, .r | The same codes alone | No entry, no row, no effect |
| K, R | `payload_unavailable{kms}` or `replica_unavailable` with `result_available:false`, the request ID and `outcome: committed` | Decided, one effect |
| D | As K, with the deletion's `deletion_id` and `status: requested` | Decided, the marker stands, no sealed result |
| x | Only `release_unavailable` | Decided, one effect |
| ok | The acknowledgement | Decided, one effect |

| Operation | The outage starts | K | L | R | KL | KR | LR | KLR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `correct`, `set_session_grant` | before the request | k | l | r | l | k | l | l |
| | after the entry is in both copies | k | l | r | k | k | r | k |
| | after the confirmed commit | ok | l | x | l | x | l | l |
| | after the decision | K | ok | R | K | K | R | K |
| `redact` | before the request | .k | l | .r | .k | .k | .r | .k |
| | after the entry is in both copies | k | l | r | k | k | r | k |
| | after the confirmed commit | ok | l | x | l | x | l | l |
| | after the decision | K | ok | R | K | K | R | K |
| `delete_confirm` | before the request | D | l | r | l | r | l | l |
| | after the entry is in both copies | D | l | r | l | r | r | r |
| | after the confirmed commit | ok | l | x | l | x | l | l |
| | after the decision | K | ok | R | K | K | R | K |
| Controller's barrier in parts | before the request | D | .l | r | .l | r | .l | .l |
| | after the entry is in both copies | D | l | r | l | r | r | r |
| | after the confirmed commit | ok | l | x | l | x | l | l |

Each row is walked: the step that blocks is repaired, the same request is sent again, and the next answer is compared, until the request is through. The controller has no wire reply; its state is compared. The test that covers all of these now is `test_p65.Table`. Before it, `test_replica` covered `correct` with R at the confirmed and the unconfirmed commit and one walk with K, L and R together. `test_p47` covered `delete_confirm` and the controller's marker with K, and single failures of the log at the entry and at the decision. No test covered a pair or all three for `redact`, `set_session_grant`, `delete_confirm` or the controller.

| Other case of W-66 and W-67 | Test |
| --- | --- |
| The reply's own record fails, at each kind of answer: only `release_unavailable`, same state | New: `Table` (`without_record`) |
| An open send at the barrier commit, then a dependency fails: at 2 s the deadline code alone; with the record blocked only `release_unavailable`; after a restart no fresh deadline; after clearance the remaining dependency | New: `Fence`. `delete_confirm` with all seven sets, the other three with L and KLR. Before: `test_p47`, a decision append that hangs for all four, a log that fails at once for `delete_confirm` |
| Killed runs: after the local entry; after both entries; after the commit; after the local decision; after both decisions | New: `Killed`, five operations each |
| A real start while the outage lasts | New: `Killed`, five orders of repair |
| The real standby: commit not replayed; commit confirmed, then standby lost | New: `Standby`, five operations. Before: `test_replica`, `correct` only |
| Order with unrelated grants and cancellations, own cancellation, uncertain append, late cancellation | Before: `test_p47` `Ordering`, `JointOrdering`, `CancellationAdmission` |
| Overlapping retry, changed arguments, right withdrawn | Before: `test_p47` |
| Corrupt or missing proof, later status sealed as the result, legacy marker | Before: `test_p47` |
| Archive that still lists the target; restore from a cut before both operations | Before: `test_deletion` |
| Surviving unsealed row, unreadable row, missing row after a restore; resolution and its child | Before: `test_restore_assembly`, `test_increment16c5_round1` (BK-10 (g)) |
| Capture with a mirror failure or the standby out | Before: `test_p47`, `test_replica` |
| Primary database out (Amendment 26, part C) | None. **Waits for P66** |
| Part E of Amendment 26 | Not tested, as asked |

## What was left out, and why

- **Restart orders.** A killed run uses one of five orders of outage and repair, not all. A start asks for K, L and R in a fixed order that does not depend on the operation. Each order meets each operation once.
- **Fence.** `correct`, `redact` and `set_session_grant` run with L and KLR only. The deadline is selected before any dependency is looked at. `delete_confirm` shows this for all seven sets.
- **Correction with replacement text.** Only a retraction runs. Replacement text has the same staging step before the entry as a redaction. This equality is from the text and the shared code, not from a run.
- **Worker fence.** W-66 also asks for a worker held across the barrier commit with the decision blocked. `test_worker_leases_db` holds a worker without an outage. The combination was not run. **This stays open.**
- **An outcome of `void` during an outage** is not in the table. `test_p47` has single cases.

## Limits of the fixture

- **Isolated standby fault.** In `Table` and `Fence` the replica's failure is injected at the confirmation, as W-67 asks, so that the reply can still be recorded. `Standby` uses the real server.
- **The injected fault is stricter than the product** in one place: it also refuses a confirmation that the product already holds in memory. `p47b_confirmed_checks_replica_again` covers that rule.
- **Log copy.** It is a file behind the same interface. Its socket and its 5 s limit are not tested here.
- **Key store.** The outage is its own availability switch, not a stopped service.
- **Controller.** Its inline limit is set to 64 bytes so that a small barrier is written in parts.

## Text that needs a reading

1. §14.2 does not say which of K and R comes first inside the canonical commit. The table takes the seal before the confirmation. The product asks the standby first when it is really down. A caller cannot see the difference then, since the reply's record fails too.
2. The stored result of a deletion says `requested`. Its acknowledgement says `serving_blocked`, as §12.6 asks. §6.2 says that a retry returns the stored result. I kept both as they are.
3. After the confirmed commit with only R out, W-67 wants no acknowledgement, and nothing else is needed if the reply could be recorded. The table therefore judges this case with the record blocked.

## Runs

All in the sandbox over TCP, with `nice 19`, beside other work (load 12 to 30). PostgreSQL and the standby are real.

| Run | Result |
| --- | --- |
| `test_p65`, whole module, final code | 9 tests, OK, 790 s |
| Of these: table cells 133, fence cases 13, standby cases 10, killed runs 25 | All as required |
| Neighbours on the final code | OK: `test_p47` 54 tests, `test_daemon` 35, `test_lifecycle` 24, `test_session_capture` 55, `test_skeleton` 38, `test_worker_leases_db` 64, `test_contained_restore_db` 8, `test_long_text_index_db` 34, `test_restore_assembly` 70 (33 skipped), `test_increment16c5_db` 23, `16c8b_db` 90, `16c8e_db` 21 (8 skipped), `16c8f_db` 18 (17 skipped). `16c8a_db`: 46 tests, one error from the sandbox, see below. `16c6c_db`: 85 tests, two errors from the sandbox, see below. |
| Anchor check | 3962 definitions, 0 invalid |

**Run outside the sandbox:** the skipped socket tests of these modules, `test_increment16c6c_db.RoundTwoMirror.test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash` and `test_V29_capture_waits_for_the_real_mirror_stage`, and `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`. These three stop in their set-up with `PermissionError`, because the sandbox refuses Unix sockets. `test_replica` was not run for the same reason.

**Time.** The module needs 13 minutes (90 s of processor time) on the busy host. The brief asked for a few minutes. `Killed` alone takes three, `Table` about five. The two can run side by side.

## Mutants

Sixteen, prefix `p65_`. Each fails, and its test passes without it (whole-module run above).

| Mutant | Kind of answer | First intended failure |
| --- | --- | --- |
| `pending_key_`, `pending_log_`, `pending_replica_without_pair` | k, l, r | The pair is missing |
| `decided_key_`, `decided_replica_as_available` | K, R | `result_available` is true |
| `pair_without_entry` | .k, .r | A pair without an entry |
| `unsealed_without_original` | D | The two result fields are missing |
| `unrecorded_refusal`, `unrecorded_control` | x | The code or `{}` instead of `release_unavailable` |
| `control_sized_as_envelope` | The repair | Recorded size 151, sent size 53 |
| `commit_before_the_copy` | State | A committed row without the entry's copy |
| `retry_is_a_new_request` | ok | The retry does not go on with its entry |
| `other_result_on_retry` | ok, D | `scheduled` instead of `requested` |
| `outage_before_the_fence` | Fence | The log refusal instead of the deadline |
| `unreplayed_commit_is_decided` | Real standby | A decision that must not exist |
| `start_leaves_one_copy` | Killed runs | The decision is missing in the copy |

In the fence and the standby mutant the later cases of the same run fail in their set-up, as a consequence. The first case fails at the intended comparison; I read the whole logs of these two.

## The four questions

**Findings.** F-P65-01, repaired. The other owner operations named under it are open. The worker fence during an outage is not tested. I launched no agents.

**Realized results; what they do not show.** These are synthetic test results. I examined the answers, the log in both copies, the canonical rows on both servers and the effects of the five operations. Not examined: a real log socket and its time limit, a stopped key service, the worker fence during an outage, `void` outcomes, correction with replacement text, a primary database outage, `set_permissions`, `set_scope_config` and `add_restriction_tag` under outages (they share the repaired code), and scale.

**Variants.** One design of the test. I changed it at least nine times after seeing results; this is a lower bound.
- Seven changed the fixture: which cases block the record, the fault on a stored result, the key that stayed in memory for 60 s, the preview's arguments, the controller's later rounds, the fault on local-only commits, and the comparison of an acknowledgement with the stored result.
- Two were wrong expectations of mine, corrected from the text. A start copies a decision that stands in one log before it asks for the standby (§14.2, "Existence", (a)). A confirmed deletion is acknowledged as `serving_blocked` (§12.6).
- The table of required answers was, as far as my record goes, not changed after the first run.
- The repair had two versions. The first recorded the size of an envelope that is not sent; I replaced it before the final runs.
- The criterion was the text each time. There is no held-out data.

**Authority.** No D1 or D2 authority was used for a consequential judgment.

## Changed files

- `src/upms/daemon.py` — `d90b7f45c88a740d835d4194c40a3001d96b0108cfda61d16a2af8694f6f0129`
- `src/upms/delivery.py` — `8269bcca96cc65d403ce7fa3632d5a698e931a5e50a1d2497aff1b7566566184`
- `tests/README.md` — `a2230c8ce91f3ae16d9aeeff5cc00a19b7f518e130e786de8f2e83bcf964145e`
- `tests/review_mutants.py` — `62abbf86ea60819835ba215c0d84876a4bf5c34bb5d3343cad159f4546949c26`
- `tests/test_p65.py` — `ed518927c86bec0d4e634e2b94d38d1292e3f6f5f19e56fd91e292a63bd808ec`
