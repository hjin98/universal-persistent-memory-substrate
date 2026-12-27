# Amendment 28, draft 2 · Claude review 2

27 December 2026 · Claude (AI, Opus 5.6) · SSDP 7.2.1. Input SHA-256 `c30440fa39ba8741a3ac395f0b0369b2f3d2ccd5afe2cb0be73a351b7d6050e6`. Lines: F154 `daemon.py` unless named.

| Point | Verdict |
| --- | --- |
| 1, 2, 4, 6 | **PASS**, identical to draft 1 |
| 7 | **PASS**, true and testable |
| 3 | **NO-PASS**, F-RA28-01 to -05 |
| 5 | **NO-PASS**, F-RA28-02, -06; new §18 text right |
| 8 | **NO-PASS**, F-RA28-07 |
| 9 | **NO-PASS**, F-RA28-08; the challenge is separable |

Quoted old sentences are in force, except in F-RA28-01.

## Findings

**F-RA28-01 · must · 3, §18.** Amendment 13 replaced the quoted `recovery_log_unavailable` description. Quote: “§14.2. This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2.”

**F-RA28-02 · must · 3 against 5.** Point 5 promises the owner exact reasons at the post-restore gate, where a missing standby blocks every entry. Point 3 does not exempt them, nor others such as `archive_failed`. Replace exemptions 3 and 4 and the §18 addition with:

> - A refusal of a direct owner request that stores no result, unless §14.2 governs it or an admitted operation answers with an envelope. It gives its code and §18 fields, and never says that nothing was saved. A log conflict gives `recovery_log_unavailable{reason: log_conflict}` alone.
>
> §18's accounting rule for `restore_incomplete` stands for operations that answer with an envelope and for captured turns.

**F-RA28-03 · must · 3, views.** “Applicable release checks” names no record. These views hold no memory text. A release record would need send rights in `cli.py:292–312, 566–573, 586–587`. Replace that paragraph and the three recommended sentences with:

> A backup rescan, a recovery-kit offer, the outside-copy question, and what `restore resolve` and `restore review` show before a choice need a size-only entry. They are not the deletion status named above. The entry holds no kit, code or secret. If it cannot commit, nothing is shown. What the operation already did stands.

In CM-8, replace “fail protected release after authorization and” with “fail its entry and”, and “the release precedes send” with “the entry precedes send”.

**F-RA28-04 · must · 3, scope.** Some replies cannot have an entry. Add before the list:

> This section covers replies to operations of the owner, an agent session or a captured turn. It does not cover authentication, `begin_send`, `end_send`, the index worker's protocol, a refusal before a session exists, or `release_unavailable`, `release_revoked` and `fenced`.

**F-RA28-05 · must · 3, code.** Today a rescan passes the post-restore gate, where no entry may commit. After “without a rescan still answer.” add: “A rescan waits until the gate opens.” Replace the **Code** paragraph with:

- C1, 862–869: give the direct owner the named refusal there; 903–904 would add `copy` for `restore_resolve`.
- C2, 861: a rescan no longer passes.
- C3, 934–936 and 2428–2431: add `backup_kit`, `backup_inventory` and `deletion_outside_question`; exempt only inventory without a rescan and rebuild status.
- C4, 852–854 and 1379–1404: every refusal of a captured turn gets its entry; today only outages, a conflict and the gate do.
- README I-78 and I-159; `tests/test_p47.py:1416–1417, 1498–1519, 1568–1576`.

**F-RA28-06 · must · 5.** Evidence cannot cite a draft's “point 3”. Replace “Check the A9 diagnostic paths under point 3.” with “Check that the replies that §18 excepts still answer.” Introduction: “Points 5 and 8 use point 3.”

**F-RA28-07 · must · 8.** The code raises `replica_unavailable` alike before and after the commit (`replica.py:215–249`, `mirror.py:77, 90`, `capture.py:640–652`). The draft's distinction needs a new marker. One rule suffices without code. **New:**

> Run the mirror cut with accounting usable and the standby cut with accounting blocked, each on owner direct capture and on captured turns, apart from the log-writing request and the post-restore gate. Make each cut before the commit, and separately after it but before publication. A direct capture always gives `replica_unavailable`, without an entry. A captured turn gives a recorded `replica_unavailable` in the mirror cut and `release_unavailable` alone in the standby cut. Read what was saved from the durable state. Require no saved acknowledgment and no pending pair.

**F-RA28-08 · must · 9.** The list omits `deletion_outside_answer` and commands outside the service. Replace “The direct owner controls … can write state.” with:

> These direct owner controls take no client-chosen request ID: `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads`, `restore_prepare_live`, `backup_inventory` with a rescan, and `backup_kit`. `deletion_outside_answer` takes none either: its token carries an identity for each deletion, which a retry uses again. `init`, `upgrade`, `restore --archive` and `restore test` do not go through the service and follow their own sections.

**F-RA28-09 · limit.** `status` gives any admitted human the tenant's scope and deletion identifiers (985–1043). Set-up creates only one, so nothing leaks today.

**F-RA28-10 · wish.** Point 7: “index workers holding old keys” for “holders”. Point 3: drop both choice tables.

## What the owner must decide

1. **Reports and reasons without an entry: yes.** Cost: these replies leave no trace in the accounts.
2. **Point 9, exceptions instead of new identities: yes.** Cost: a repeat after a lost answer can act twice.

Rescan, kit and question need no vote: the text in force asks for their entry.

## For the owner

1. This package corrects nine places and adds no command.
2. Two tests asked for things that do not exist; that is corrected.
3. The upgrade table now lists every version that the program upgrades.
4. When UPMS cannot record anything, you still see its state and why it refused a new request or a typed memory.
5. Such a refusal does not mean that nothing was saved, so look before you repeat.
6. Agents hear a reason only after it was recorded.
7. A backup rescan, a recovery kit, the outside-copy question and the view before a restore choice need a record first, which holds no key.
8. If the confirmation of a deletion or correction is late, the restriction already holds.
9. Ten maintenance commands have no request number, so after a lost answer look first: a repeat can act twice.
10. I recommend yes to both questions; the second also changes the architecture and can wait.

## Operation table

“Now” compares F154 with the draft as corrected above. C1 to C4 are in F-RA28-05.

| Operations | Rule | Now |
| --- | --- | --- |
| `ping`, `status`, `hostcheck`, `explain_capture`, `backup_status`, `backup_inventory` without a rescan, `rebuild` with `status` | Exempt: diagnostics | Yes |
| `restore_acknowledge`, `restore_attest_continuity` | Closed: exempt. Opened: entry | Yes (941–947) |
| `capture_direct` | Success or stored refusal: entry. Other refusal: exempt, also in a closed restore | Yes |
| `capture_turn` | Entry, refusals too | Success, outage, conflict and gate: yes. Closed restore and rejected input: C4 |
| `session_open` | Success: entry. Refusal: no session yet | Yes |
| `config_apply`, `approve`, `rebuild`, `index_key_rotate`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_repair_payloads`, `restore_prepare_live`, `deletion_outside_answer` | Success: entry. Refusal: exempt | Yes |
| `backup_config_set`, `set_session_grant`, `set_permissions`, `set_scope_config`, `add_restriction_tag` | Entry, also for refusals under §14.2. Early gate: exempt; `backup_config_set` passes it | C1 |
| `restore_resolve`, `restore_review` with a choice | As the row above. A reissue page has a release record | C1 |
| `restore_resolve`, `restore_review` before the choice | Entry | No: C3 |
| `backup_inventory` with a rescan | Entry; waits at the gate | No: C2, C3 |
| `backup_kit` | Entry | No: C3 |
| `deletion_outside_question` | Entry | No: C3 |
| `search`, `discover`, `get_context`, `get_overview`, `get_history`, `get_evidence`, `expand`, `explain_access`, `deletion_status`, `delete_preview` | Release record for memory content, else entry. Owner at an early gate: exempt | C1 |
| `save_note`, `save_checkpoint`, `add_rendering`, `record_coordination`, `close_coordination`, `correct`, `redact`, `suppress`, `lift_suppression`, `delete_confirm`, `cancel_deletion`, `deletion_attest` | As the row above | C1 |
| `begin_send`, `end_send` | Outside §13.1 (F-RA28-04) | Yes |
| `index_schedule`, `index_begin`, `index_key`, `index_blocked`, `index_fields`, `index_stage`, `index_publish`, `index_abort`, `index_revoked`, `index_dropped` | Outside §13.1 (F-RA28-04) | Yes |

## Limits

Reading only; nothing was run or measured. Not examined: each nested `status` field, Gate B paths, offline commands beyond their entry points, repeats under point 9. Nothing here rests on D1 or D2.
