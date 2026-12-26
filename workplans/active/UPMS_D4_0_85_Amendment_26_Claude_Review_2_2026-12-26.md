# Review 2 of Amendment 26, draft 2

26 December 2026 · SSDP 7.2.1 · Claude (AI), also author of A's draft 1 · Draft 2: `dda7eec7d5f400000c20476ff478565ff626c13ce514eec0742daf5e75cd5fff`

| Part | Verdict |
|---|---|
| A | **PASS**, two limits |
| B | **NO-PASS**; one sentence is enough |
| C | **NO-PASS**; no new code is needed |
| D | **NO-PASS**; a shorter rule closes the gap |

**Old texts.** Each stands once at its place, assembled where the draft says so. Amendments 14 to 17, 19 and 20 were missing from the copy; I read them on the merged branch, with hashes as in the owner's record.

## A

The named kinds cover every long check found. T145 is a test harness.

- **F-A26-01 (limit). "current authority"** can mean authority over each checked note. Then one deletion voids a long archive check, and a busy instance may never finish one.
- **F-A26-02 (limit). Expiry before the verdict.** What the check then reports is not said. A program that calls the item damaged passes U11.

For both, after "A caller's input has no deadline of its own.":

> An archive, restore or upgrade check may keep past the deadline only its name, each item's identity and sealed digest, and whether the item opened or equalled what it must equal. This counts for those bytes and that check only, while the check itself is authorized, and renews nothing. An item whose deadline passes first is unchecked, not damaged: reopen it or end the check unfinished. A later removal follows its own rules and does not undo the check.

U11, add: "The expired item is reported as unchecked. A deletion during the run does not void the check." The core sentence is right.

## B

- **F-A26-03 (must). No way out.** Set-aside, reissue and review do not clear the hold, and a later restore keeps it. Not even a corrected program reopens it.
- **F-A26-04 (must). Core places left behind.** Core §12.7 ("Before any serving, the restore applies the latest recovery-log position") and T13 ("no serving or derivation until the log is applied") contradict the new §12.4.
- **F-A26-05 (must). No field.** The list of unapplied positions gets no field in §§5.2 and 14.1. `log_position_applied` would name a position that was not applied.
- **F-A26-06 (limit). Little gain.** The draft says that replay proves no complete set today. In its example a stored permission revision differs from its authenticated entry. The restored store is then in doubt, and nothing shows that the damage ends there.

Core §12.4 already says "otherwise the restore stays closed", and the code does that. Replace all of B, without core change or code:

> An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps the whole restore closed. Its known outcome stands.

C-14.4-14 says the same. X17 adds: "Make a committed permission revision conflict. Require the restore closed, also after restart, and the outcome unchanged. Mutant: serve the other scopes."

## C

| Failure of the primary | In force | Draft |
|---|---|---|
| First start, registry unreadable | `schema_unsupported` (Amendment 8, §5.4) | New code |
| Start's replay, retry | None; code says `replica_unavailable` | New code |
| Session lost | M5: `fenced`; agents `release_unavailable` | F-A26-08 |
| Request at any cut, session alive | `release_unavailable` if accounting fails, on the same database; else a name only in reissue | New code, rarely deliverable |
| Restore step 3 | `restore_incomplete{cause: database}` | New code for the owner only |

- **F-A26-07 (must). First start.** The draft contradicts §5.4 without naming it.
- **F-A26-08 (must). Lost session.** Accounting then always fails, so the draft's last rule turns M5's `fenced` into `release_unavailable`.
- **F-A26-09 (must). Two names for one block.** Step 3 already gives the `database` cause (probed), and the §18 row keeps it beside the new code.

Replace all of C with an addition to the `payload_unavailable` row of §18:

> `database`: a failure of the primary database blocks a request or the start's replay, the serving session lives and the reply can be accounted. §5.4, M5 and `restore_incomplete` keep their own answers.

Reissue answers so today; the P57 review found it compatible. Code: `_start_block` turns a database fault into `replica_unavailable` (probed), which is untrue. A failed first connection escapes unnamed (probed). C-18-37 stays, with these answers.

## D

- **F-A26-10 (must). The owner can stay unwarned for good.** Each service start begins a new five minutes, and L0 is shown at session start. An owner who always opens a session right after a start never sees the line. Sleep is undefined.
- **F-A26-11 (limit). The list no longer reads:** a sentence and a paragraph stand among its four cases.
- **F-A26-12 (limit). BK-6** still wants the line in status and L0 "exactly in the warned cases". Add "apart from the wait of core §12.7".

In both bullets "no online replica is enabled" becomes "no online replica counts". After the list:

> L0 leaves out the first two while an enabled replica has counted within the last five minutes of this service run, time asleep not included. Status shows them at once.

A start checks the replica before serving, so a healthy one brings no line. One that returns every five minutes stays quiet. Keep the draft's D4 §14.5 text.

Evidence: "Never counted in this run: both warn at once, also after each restart. Counted, then stopped: status at once, L0 after five minutes. Mutant: the wait restarts with the service."

## Evidence and the owner's part

B's row cannot pass today; D's gives no result for a restart. As changed above, each row can fail on a wrong program. The owner's part omits that B's lock is permanent and that D can stay silent.

## Limits

I read code and probed four calls without a database. Not examined: key rotation in one long transaction, line estimates, Gate B code.
