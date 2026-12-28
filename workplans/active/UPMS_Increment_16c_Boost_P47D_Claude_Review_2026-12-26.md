# UPMS Increment 16c Boost P47D · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Code and tests: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with their ratified amendments, chiefly Amendment 14, draft 11 (D-226).

**PASS.** The must and the three shoulds of my P47B review are repaired. I found no fault in the product that this piece brings in. One test elsewhere needs the same correction as its two siblings; two limits.

## Findings

- **F-RP47D-01 · should · One replica test still injects its fault in the wrong place.** `test_W67_confirmed_commit_can_decide_without_the_standby` (`tests/test_replica.py`) raises `CopyUnavailable` from the hook `commit.before_decision`. That hook lies outside the narrowed boundary. I raised the same error from the same hook on a store without a replica: it came out raw, not as `recovery_log_unavailable` with the pending pair, which this test expects. So I expect the test to fail; I could not run it here, and the report names only four native controls. The hook is no log access, so the test is wrong and not the product. Repair: fail the append of the decision, as `fail_decision_append` in `test_p47` does.
- **F-RP47D-02 · limit · Some changes still hold a deletion that they cannot alter.** See answer c. It errs on the safe side.
- **F-RP47D-03 · limit, older than this piece · A few log reads were never converted.** In `restore.py`: `_old`, `resolve` (the old entry) and the start of `_deliver_reissue`. By reading, a local read error there comes out raw. The new boundary did not cause it.

## Answers

**a. The joint proof holds.** Key service out, scope reduced to D and the named others, deletion of D confirmed after the open entries:

| Open entries | Deletion | Right? |
| --- | --- | --- |
| Tags on both other records (the old case) | waits; after the repair `preview_changed` | yes |
| Tags on all three others, live and by the resolver | waits | yes |
| Tags on two of three others, live and by the resolver | takes effect | yes |
| Tag, unchanged permissions, two more tags on the last others | waits | yes |
| Two tags, unchanged permissions, retraction of the survivor | takes effect | yes, a retracted record stays readable to the deletion's plan |
| Tag on D itself | waits | yes |
| The same record tagged twice | takes effect | yes |

A rendering that ties two records: the new test covers it, and by reading any tagged source or link of any rendering makes the deletion wait. An entry with an unknown outcome: an uncertain append is settled before the walk; a change that is already stored gets its decision from its row, without the key. Entries that a restore left unresolved are passed over, but their scope is closed and counts as unreadable, so they cannot serve as the survivor. If only some of the tags take effect later, fewer records are hidden, so the proof covers that too.

**b. The builder is right to refuse my rule,** though not quite for the first reason given. Two permission changes that cancel out would leave the same plan in the proper order as well. The real gap is that a later one can still fail: then the first stands alone, and the trial would have shown a plan that never came true. The second reason holds as it stands: storing a corrected text and dropping cached keys are not undone by a rollback. The read-only proof is the better choice.

**c. The repairs.** -02: the refusal is a plain `error` and is still counted. -03: both cases that I ran now pass. -04: the disk error comes out as itself. -06: the pause covers `payload_unavailable`, and the status shows it. -05 has its mutants.

These kinds still hold a deletion. *Allowed by §14.2:* changed permissions of a scope in the plan; a switch of the replica; a grant for the same session; the deletion's own schedule and cancellation; tags and retractions as above. *Allowed only where they touch the plan, but held always:* a permission change elsewhere, `scope_config` (for a deletion without a session its default grant cannot matter), replacement and language corrections, redactions, attestations on shared copies, an earlier barrier that itself waits. The text says "only if that earlier operation can change" the deletion. Read by kind, the code meets it; read by case, it does not. Nobody loses a protection by it, so I do not hold the piece for it. If the reading by kind is meant, one sentence in D4 should say so.

**d. The narrow boundary.** I went through the log accesses that lost the outer wrapper. The appends of a decision and a disposition, the entry reads of the walk and the child's flush have their own. I found no real log fault that is newly reported as something else.

**e. The corrected tests.**
- `test_BK3_iii…`: follows the text. Both cuts lose the acknowledgement of a decision whose entry is authenticated, so §14.2 asks for the pending pair and nothing else. At the second cut the pair names the `restore` entry and not the attestation that the owner sent. §14.4 as amended speaks of "the binding of the step actually blocked" for a reissue; here it holds by analogy.
- The two `test_p47` tests and GP43-02: follow the text, and are better than before, since the product's own wrapper is now under test. GP43-02 no longer fails a follow-up write after the decision; `test_W66_resolution_commit_without_disposition_is_pending` keeps that case.
- `test_V60_X15…`: follows the text. §14.2 gives the fence refusal "only its code and the protocol reply identifier". The test compares the code alone; comparing the whole reply would also catch an extra field.

## What I examined

- **Realized results.** `test_p47` and `test_logged` (68 passed), my five old probes and nine new cases on disposable stores: replies, tombstones, open entries. I read the finished part of the lead's socket run.
- **Variants.** One state of the code, no mutants of my own; I did not rerun the report's 15.
- **Not examined.** Anything that needs Unix sockets, a real standby or key service, process kills, load, the full suite, the raw logs that the report names. The limits -07 to -10 of my last review stay open, as the report says.
- **D1 and D2.** Not relied on, so no recorded tensions searched. No SERIOUS CHALLENGE.

## Hashes

The five product files and four of the test files match the table of the report. `review_mutants.py` differs, since the tree holds other merged pieces.

| File | SHA-256 |
| --- | --- |
| `scratch/P47D.diff` | `abb5383d19e11e53c082af9588b6ba9b37017acfc773a14289f8b7346a23fb54` |
| `workplans/active/UPMS_Increment_16c_Boost_P47D_Report_2026-12-26.md` | `0c6b930850052512465b526e1793c6f53d98f2725bea51e0f153ead993f733d2` |
| `tests/review_mutants.py` | `b0ee88101968d9264ff34d9b3f9c9dbb3d38a3e28eb6053b7752056b0204ce66` |
| `tests/test_increment16c8c_db.py` | `ece7e1eb7d5c99a5a26679043dbab3213be53d13a47bdab9e920263e820a69ec` |
