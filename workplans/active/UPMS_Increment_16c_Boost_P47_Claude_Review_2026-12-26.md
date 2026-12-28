# UPMS Increment 16c Boost P47 · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Code and tests: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with their ratified amendments, chiefly Amendment 14, draft 11 (D-226).

**NO-PASS.** Two musts, one should, four limits. The sealed results, the marker, its proof and the required log prefix held in what I read and ran. The order of live decisions is only partly built: common open entries that cannot touch a deletion still hold it for the whole outage.

## Findings

### F-RP47-01 · must · Entries that cannot affect a deletion still block it

Place: `logged.py`, `_changes_later_operation`, the last line `return True`.

§14.2 lets an earlier decision blocked by the key service delay a deletion **only if** that operation can change the deletion's authorization, confirmed targets or effects, schedule or cancellation, or required durability. The code knows four kinds (grant, cancellation, schedule, archive copy). Every other kind counts as a prerequisite. I ran three cases with the key service out. Each time the later deletion was admitted, stayed `pending`, and its target had no tombstone:

| Earlier open entry | Why it cannot matter |
| --- | --- |
| The same preview confirmed again under a new request ID, after that deletion had already committed | It creates no barrier (§14.1) and changes nothing |
| The owner's attestation "no outside copies" for another, finished deletion | It names another deletion |
| A restriction tag on another record | The record is neither a target nor an affected unit. It was in the same scope, so a check of the visible effects is needed before passing it |

The first case is the worst. The first confirmation now answers with a refusal, so a person or client may well confirm again with a new ID. That one repeat then holds every later deletion until the key service returns, including scheduled ones run by the controller. By reading, permission changes of another scope, backup settings that leave the replica switch alone, and corrections or redactions of unrelated records do the same.

The report says that other kinds "retain priority where independence cannot be established from these entry facts". For the first two cases the entry facts suffice: the second confirmation has no allocated identity and names its deletion, and the attestation names its deletion.

Shortest repair: compare `deletion_id` for a confirmation without allocated identities and for the attestations of a deletion. For tags, permissions, corrections and redactions, compare their target and scope with the barrier's units and with the scopes and effects of its confirmed plan, read from the store. Keep `True` where that proves nothing. If a kind is to stay a prerequisite for good, that needs a D4 reading.

### F-RP47-02 · must · The resolver does not use the rule

Place: `logged.py`, `retry_replica`, which calls `_resolve_before(self.log.head + 1)` without a barrier. The repeat of a reissue in `restore.py` also calls it without one.

Only the deletion's own call passes `barrier=`. Case: the key service is out and an unrelated grant is open. The log copy is also away, so the deletion is admitted locally and answers `recovery_log_unavailable` with the pending pair. The log copy then returns and the key service does not. The resolver stops at the grant with `payload_unavailable{kms}`, and the deletion is not applied. The target stays readable until the caller repeats the request or the key service returns. §14.2 as amended says that the resolver completes the pending step "when its other prerequisites are met". They are.

How I know: I ran this sequence with a stand-in log copy and made the exact call that `retry_replica` makes. Afterwards the target had no tombstone. I did not run it with a real standby.

Shortest repair: in the live resolver, after a key outage on one entry, go on to later `deletion_barrier` entries and test each against the blocked ones, as the caller's path does. Raise the outage at the end. Leave start-up as it is, since the amendment keeps its order there.

### F-RP47-03 · should · A failed backup can keep the instance from starting

Places: `committer.py`, `_store_result` and `_check_archive_result_key`; `daemon.py`, start-up.

If the scope key that protects archive results is missing or replaced, the nightly backup fails, as before. Before P47 that failure was recorded in the clear. Now its log entry is appended first and its result then cannot be sealed, so the entry stays open until the key is repaired. I ran both versions:

| After one failed backup | F75 | P47 |
| --- | --- | --- |
| Open entries | none | the failed attempt |
| Start-up resolution, scope key missing | passes | refused, `reason: key` |
| Start-up resolution, scope key replaced | passes | not run; the open entry and its check are the same |
| Next permission change, key replaced | commits | pending |
| Status warning `last_attempt_failed` | shown | absent |

Without a replica, start-up calls that resolution unguarded, so the instance does not open. By reading, a missing key also blocks a deletion in another scope whose own key is healthy, because `_resolve_before` passes entries only for reason `kms`, not `key`.

The refusal to store a clear result is right (§6.2). F75's behavior was no good either: its permission change was sealed under the wrong key, and the backup after the key repair then failed. What is wrong is that the entry is logged before anyone looks at the key.

Shortest repair: run the key check in `ArchiveCopy.prepare`, before the entry, so an unusable key leaves nothing open. Keep the check at the commit for the small window between. Let a proven independent entry be passed for reason `key` too. The missing warning is a matter for D4 §14.5: Amendment 14 says that today's text gives no separate record for such an attempt.

### Limits

- **F-RP47-04 · Two safeguards have no test.** I removed each alone and all 19 selected tests passed: (a) the transitive check in `_resolve_before` (an entry that depends on a blocked entry waits too); (b) the term `self.log.pending` there. (a) guards order when the key service returns in the middle of a pass and needs a test. (b) looks unreachable, since a failed copy raises another error first; drop it or show its case.
- **F-RP47-05 · A sealing refusal for another cause loses its fields.** `daemon.py` no longer wraps the sealing in `in_force`. If the standby goes away after the fence, the error comes from the surrounding transaction, outside the inner `try`, and names neither the deletion nor `outcome: committed`. By reading only. It belongs to the piece that builds the replies.
- **F-RP47-06 · A lost marker reads as deleted content on a repeat.** If both marker and sealed body are gone, the first delivery refuses, but a repeat goes through `open_result` and by reading gets `result_content_deleted`. It takes a damaged database row. The same `None, None` check in `_stored` would close it.
- **F-RP47-07 · A marker can answer `kms` with a healthy key service.** `open_result` raises that for any marker. By reading, only the repeat of a reissue reaches it, until the controller has sealed the result (one per tick).

## Answers

**a. Marker.** It holds only `true` and commits together with the restriction. Its proof binds principal, request, digest, result identity, log position, decision, commit position and the deletion row, so altering one of them discloses and seals nothing. The settled result is always the original `requested`. Until then the owner gets the refusal with `deletion_id`, `requested`, the request ID and `result_available: false`; the deletion is in force. After the purge had run during the outage, a repeat still gave the same fields. I made an archive between the barrier and the sealing and restored it twice, with and without the surviving log: the marker survived and was sealed to the right result both times. No test of the piece covers that restore; please add it. Exceptions: F-RP47-06 and -07.

**b. Order.** I found no way for a deletion to pass an entry it depends on. Its own session's grant, its own cancellation or schedule, corrections, redactions and earlier barriers all go first. Restore-held and contained entries are skipped as before. A schedule or cancellation of another deletion is independent, since the plan does not read their state. The fault is the other way round: F-RP47-01 and -02.

**c. Durable prefix.** Held. The whole log up to the deletion's entry is flushed to the required copy before any decision, and the fence waits for the durable decision.

**d. Archives.** I found no unknown archive on a target by reading: a claim is committed before its file is written, so a blocked claim stops the writer. A passing outage does not block the next backup, since the writer settles its open entries first. A key that stays missing blocks backups, which could not succeed anyway, and now also much else (F-RP47-03).

**e. Result-key check.** Still needed. Sealing works under a replaced key of the right length, and the result would be unreadable after the repair. It sits too late (F-RP47-03).

**f. Earlier clear results.** The refusal is right where a result is read. Decisions of committed rows do not open the result, so they are not held up. The upgrade source refuses unsealed archive results already.

**g. The rest.** The changed backup test demands less for six damaged-key cases (no recorded attempt, no warning). That follows from the sealing rule, apart from F-RP47-03. What can go: `self.log.pending` in `_resolve_before`, unless its case is shown. The report states openly that W-66 and W-67, crash cuts and load remain open. It does not state F-RP47-02 or -03.

**Tests.** The new tests fail for the faults they name as far as I read them. The three expected failures are probes for the next piece. The one on cancellation uses a mock connection and could fail for an unrelated reason.

## What I examined

- **Realized results.** I ran the 18 tests of `test_p47` and the two new restore tests on the tree: 17 passed and the 3 expected failures failed. I ran 8 experiments of my own on disposable stores, two of them also on F75, and looked at replies, tombstones, log positions, restored rows and backup states. In the F75 runs the final backup after the key repair failed in both cases; the rows above were printed before that.
- **Variants.** Five code states: P47; F75, rebuilt by reversing the diff, for the comparison in F-RP47-03; and three copies with one fault each, chosen because no listed mutant covered that safeguard. One of the three was caught (the rights check on the targets). I did not rerun the 14 mutants of the report.
- **Not examined.** A real standby or remote target, a real key service, process kills, concurrent calls, load, the full suite, the raw logs that the report names, and the other pieces merged in this tree.
- **D1 and D2.** I relied on neither for a finding, so I searched for no recorded tensions there. No SERIOUS CHALLENGE.

## Hashes

`daemon.py`, `review_mutants.py` and `test_deletion.py` differ from the report's table; the tree holds other merged pieces. The other seven match it.

| File | SHA-256 |
| --- | --- |
| `scratch/P47.diff` | `c9f854957defe8442a12e8e524ce79ba1acdaae2f7db0b009e89cefff42481cc` |
| `workplans/active/UPMS_Increment_16c_Boost_P47_Report_2026-12-26.md` | `336c9b102e92717f9d0d6ccb8b8bc8cb7e619bacbc9c723fe4f1c30f15ea9d16` |
| `src/upms/backup.py` | `effeb0bc6ce8245623ea20f8f51fe414b815e65998b5a25f2f93f6d277d96696` |
| `src/upms/committer.py` | `7ce4e322c9dcda9c1a5be68cb9ac494d2f9b2673f61c80f3c3c76f97f50b75fb` |
| `src/upms/daemon.py` | `7cd86281260eb1f5f4ee894aacaf8e219faf90f077f0fe975b8581f73f72775c` |
| `src/upms/deletion.py` | `f76565412edf789bf562e6cf6e9e54d90300c2c95031acd2f49ccef25363526b` |
| `src/upms/logged.py` | `f9d569b6986f8d52d8e096e5779b4295b9321976075ffffe5151ac8c3d743a1e` |
| `src/upms/purge.py` | `b9fd25076e460df6bb744ab65898a449d33da611e9ab58d7060d17b3e610b7bd` |
| `tests/review_mutants.py` | `8e122adf99d870f10626e2d1e66a4310a56eca746991a2b8d6dcc81b3f5a3c29` |
| `tests/test_backup.py` | `0f62b6d9ab29fd77c264d8431a4ba4e8ac0e40ba0eb1b795ba2fbc88947c3120` |
| `tests/test_deletion.py` | `69ed9cc9bfacb2bece4859e38d21c445fca7765a9de83fb65767f15aca7ceafd` |
| `tests/test_p47.py` | `c02365d5042ad3da8af98f6db28553eebddf13e5d1a12de9bf77e58eb7a6665d` |
