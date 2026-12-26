# Core 6.34 · Amendment, draft 5: five questions

25 December 2026 · SSDP 7.2.1 · D3 (architecture) · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not reviewed, not ratified, not built.** Draft 4 did not pass Codex's fourth review as a whole. This draft takes in what that review demands, and stands alone. An author cannot accept its own text: Codex checks it, then you decide.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§10.5.3, 10.5.5, 12.4, 12.5, 14.2 and 15.1 |

The core is in force by D-208. The file is not edited. "Old" is the exact text, found once in the file. Each question can be answered alone. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said.

| No. | Question | Recommended | Its price |
| --- | --- | --- | --- |
| 1 | You remove words from a very long note. May the service stop showing the old words before you can read the cleaned note? | Yes, if the cleaned text is saved in the same step | For a while you can read neither text. If a fault lasts, or other removals keep coming, this has no end. Until the step is saved, the old words can still be read. No time is measured |
| 2 | After a restore, a text and its key are found, but not the saved proof of which note this is and who can read it. Does the text count as saved? | The text needs its verified record to be restored. | An authorized restore operator can be told that unverified text was found. Details about the note need proof of access. Archive rotation can remove the only copy. Service stays closed until the original is purged from the restored live stores and the required checks pass. That wait counts toward any restore time target. |
| 3 | May a restore wait for you? | Any restore can stay closed while it lacks required proof or an allowed acceptance of a gap. Only an archive restore with no time target may hold up opening for an optional copy. | After loss of a replica-protected site, the four-hour target runs from loss of service to verified basic service, including every wait, even when an archive is used. A timed restore can open without the optional copy once its other requirements are met. A copy found later needs a new restore. |
| 4 | What does "60 seconds" promise for keys and opened texts? | The check before each covered use refuses an expired attempt. Its deadline is at most 60 seconds after the attempt starts. | If the computer stops between the check and the act, or during the act, that one act can still start or finish late. A hanging process can keep old text without limit. Slow work is refused or begun anew. A save that committed late stays saved. A stopped or hung process may give no reply. A later authorized retry of the same request reports the recorded effect if known at the restored point, or says the outcome is still unknown. An answer finished in time can leave after key withdrawal only if current rights, the session and the release checks still allow it. |
| 5 | **Two parts, one vote.** (a) What may a record that an agent cannot read change in what it sees? (b) May a refused write tell it something? | (a) Ordinary changes your agent cannot read leave its view the same if the read gets equally far. Work on them can use up time or the internal work allowance and leave an incomplete answer. Deletions, corrections and restrictions still take effect, including when your agent cannot see their source. It may lose access to affected material. A private ordinary close can leave an obligation looking open. (b) Yes, within the limit named beside | (a) An agent may repeat work, miss a private change or conflict, or see a partial answer more often. Every overview or context page, even an empty one, gives the two warnings once. A direct answer about a readable coordination record gives only the status warning. The warning takes room. If the warning itself cannot fit, the agent gets only a short recovery reply, without a page or warning. (b) For your own authorized agent sessions in the single-owner slice, an agent allowed to change a readable record may learn from a generic refusal that its proposed change no longer fits. The refusal supplies no hidden act, actor, status or identity. A shared slice needs a separate decision before this exception can be used there. |

**Words used.**

| | |
| --- | --- |
| Record | The saved proof of which note this is and who can read it. "Hidden": an agent may not read it |
| Removal | A request that makes the service stop showing something: a deletion, a correction, words taken out |
| Commit | The moment at which a step is saved, whole or not at all |
| Controlled boundary, fences | An answer that has crossed the boundary is already being sent. The fences are two checks: that the worker has cleared the material, and that no affected send remains inside the service |
| Worker | A helper process that prepares texts, for example for search |
| Attempt | One piece of work on sealed texts. It starts when it sets its time limit, before it asks for its first key |
| Archive, replica, log | A backup file; a second machine elsewhere that holds a copy at all times; the list of removals and restrictions, kept apart |
| Single-owner slice | This first version, with you as its only human user |

**SERIOUS CHALLENGES.** Until you decide, nothing here is claimed as met.

- **Core §§12.5 and 14.2** (question 1). One step for the removal and the cleaned note, and 2 s until it is confirmed, do not go together for very long notes in any form measured so far. That does not prove that it is impossible, nor from what size it fails.
- **D4 §14.4 with evidence X12 and U4** (question 2). The only copy of a cleaned text can lie in the safety archive that the restore has just written. D4 looks only in the restored state and the log.
- **Core §§12.4 and 14.2 with annex R12** (questions 2 and 3). One unreadable archive can hold a proof that is needed. To search without end defeats the four hours. To go on without it can defeat the promise of the restore.
- **Core §14.2 and annex R11 with D4 §9.6, R-14 and Amendment 4** (question 4). No program can promise that a text is gone after 60 s, nor that a stopped worker ends in time.
- **Core §§6.9, 10.5.3, 10.5.5 and 14.2 with D4 §§11.3 and 12.1 and Amendment 10** (question 5): against D1 F-46.2, and against the core's own rules AC1 and F3. D1 stays as it is.

## 1. Removing words from a very long note (D-221, question 5)

**Today.** The program writes the cleaned note with all its parts (a part is a piece in one language), and in the same step it stops showing the old one. Until that step is saved, the old words can be read, and other removals wait.

| Parts of the note | 12,000 (four runs) | 182,909 (10 MiB, one run) |
| --- | --- | --- |
| Time until the removal is confirmed | 1.73 to 2.04 s | 21.9 s |
| Time until a correction of another note, sent just after it, is confirmed | 1.72 to 2.03 s | 21.9 s |

(Report P17; made-up texts, a busy computer. Examples, not limits.) Most of the time goes into the records of the parts. From what size choice 1 is worth it is not measured.

| Choice | What it means for your data | What is measured |
| --- | --- | --- |
| **1. Stop showing the old words and save the cleaned text in one step; open the cleaned note later (recommended)** | The service stops showing the old words without waiting for all the parts. Before the first commit the old words remain eligible to read. After it, new reads cannot use them. Releases that already crossed the controlled boundary can finish. Confirmation waits for the fences. The cleaned text is saved at that commit under the existing backup and recovery rules. It can stay unreadable indefinitely if a fault persists or removals keep taking priority. Neither the first commit nor the wait to open has been timed. **Also:** one more stored state, new code and tests | Nothing |
| 2. Prepare the cleaned note in private; then one short last step shows it and hides the old one | You always see one of the two, and the core's one step stays. Other removals may wait less. **The price:** the old words stay readable while it prepares | P20, at 182,909 parts: preparing took 20.0 to 22.2 s, the last step 17.8 to 21.1 s, or 6.6 to 6.9 s in a trimmed form. All miss 2 s. A cheaper form that Codex names (attach a finished table) is **not measured** |
| 3. As now (no change) | You always see one of the two. The old words of a very long note stay readable for some seconds. The 2 s stay missed there, and that is reported | The table above |
| 4. Stop showing the old words at once and write the cleaned text afterwards | The fastest. But if the writing fails, the words you wanted to keep stand only in the hidden note | Nothing |

*Reason:* only choices 1 and 4 can hide the old words before the long work is done. Only choice 1 saves the cleaned text in the same step, under the existing backup and recovery rules. If a time with neither text is worse for you than some more seconds with the old one, take 2 or 3. Choice 2 can be tried without a new core rule.

**In between, with choice 1:**

| | |
| --- | --- |
| You, or an agent that may know of the note | It is "saved, waiting to open". A reader entitled to know of the replacement can ask for its status. Search reports eligible waiting notes in the selected population as unchecked, with an authorized count or “unknown”. It names only notes the reader may know about, within the answer's limit. |
| Someone who may not know of it | Sees no difference |
| The first step is not saved | Nothing has changed, and nothing is confirmed |
| It is saved, but the confirmation fails | The old words stay hidden. If you send the request again, you are told what was saved and how far the opening is |
| The opening fails, or the service ends | The old words stay hidden. The cleaned text stays saved as far as the backup and recovery rules reach. The work goes on by itself. The status shows how long it has waited and why, or that the reason is not known |
| A backup | One made in between holds the saved text and its state. After one from before the removal, the old words do not return where the log proves the removal |
| You delete the cleaned note | The opening ends for good |
| The note has opened | All its parts can be read at once. A search index may follow later; the search says so |

Old (§12.5):
> Publishing the replacement and applying the original revision's deletion barrier happen atomically; no acknowledgement occurs until both are durable and the release fence is complete.

New:
> Saving the complete replacement and applying the original revision's deletion barrier happen in one commit, the first commit; no acknowledgement occurs until both are durable and the release fence is complete. If that commit fails, neither takes effect. The first commit binds the verified bytes and recoverable key before the original can be purged. It also binds the exact replacement revision and all that is needed to finish it without the original's text or key: byte order and offsets, mapped provenance, the rules that form its spans, owner, home scope and restriction tags. After the first commit, the old text stays blocked even if acknowledgement fails. A retry returns the recorded outcome and, if the caller may see it, the current opening state.
>
> **Saved, waiting to open.** The span records of a long replacement may follow in later, bounded commits, the opening batches; D4 states from what size. Until the last of them, a reader entitled to know of the replacement is told "saved, waiting to open"; for any other reader it changes nothing.
> - **Reads.** Count eligible waiting revisions as unevaluated even without span rows, with an exact authorized count or unknown. Ordinary reads, exports and derived work never use their payload.
> - **Restart, copies and restore.** The work is durable and goes on after a restart. Preserve that binding, pending status and restart state in archives and replicas at the same cut. On restore resume under replayed controls and containment. A donor is another copy from which a restore takes single records. An eligible donor supplies only state proved for the restored revision.
> - **Opening batches.** Every opening batch, including publication, yields admission to queued barriers and rechecks effective controls before committing. An effective deletion cancels the work permanently.
> - **Completion.** The spans are checked against the saved bytes, their order and their provenance. The last commit publishes the canonical spans together and queues derived work. Search reports any remaining index gaps separately.
> - **Status.** While opening is blocked, show the elapsed wait and an authorized reason, or say the reason is unknown.
> - **Limit.** The restored log and §12.7 still bound the no-return claim.

Old (§14.2):
> Target ≤ 2 s; no success while the fence is unfinished

New:
> Target ≤ 2 s from the receipt of the confirmed request, or from when a scheduled removal is due, to the acknowledgement, the wait for its turn included; a miss is reported; no success while the fence is unfinished

Old (§15.1, T04):
> crash between staging and commit, purge the original, restore an old backup

New:
> crash between staging and commit, and for a long text also between the first commit and its opening, purge the original, restore an old backup and one made before the opening

Old (§15.1, T04):
> removed spans and old UPMS-derived representations never return.

New:
> removed spans and old UPMS-derived representations never return. A replacement that waits to open behaves as §12.5 states.

**Changes below (named, not written).** D4 §§5.1, 5.2, 5.4, 10.4, 10.5, 12.5, 12.6, 13.2, 14.4, 14.5, 16, 18 and 20: the state, the size, a retry, counts, exports, the times. Evidence T04, T112, V-12, U4 and I-5, where long redactions are then judged by the 2 s. New cases: a failed fence and the retry, hidden against absent, rights withdrawn, a deletion, correction or second redaction during the opening.

**Work without a promised end (F-A9-31).** Removals go before saves, and now also before each step of an opening. The core promises no end for either, and I propose none.

*What would reopen it:* the first step alone misses 2 s at 10 MiB, or choice 2 in its cheaper form meets it.

## 2. A text with its key, but without its record (F-A11-18)

**Today.** You removed words from a note. Later the instance is lost and an older backup is restored. The log knows of the removal. The core (T04) says that the cleaned note is listed as missing "where no copy of it survives". It does not say what a copy is. It can happen that only the sealed text and its key are found, and no record in any copy. How often is not known.

| Choice | What it means for your data |
| --- | --- |
| **1. No: a copy is the text together with its record (recommended)** | The restore looks for the cleaned note in the copies it knows. Text and record may come from different copies if they fit together. **The price:** Words may survive without proof of which record they belong to or who may read them. Ordinary archive rotation can remove the only copy. An authorized restore operator can be told that unverified text was found. Details about the note need proof of access. If the text was not recovered and an unchecked source could still supply it, mark the gap and report “not recovered”. A found but unverified text keeps its own label. Service stays closed until the restore cleanup succeeds, and that wait counts toward any recovery time target. Archive copies still follow their rotation rules. |
| 2. Yes: make a new record from the old note's record and the log | UPMS would have to guess who may read the text and which restrictions it had. A wrong guess can show it to a program that must not see it |
| 3. As choice 1, and the log also keeps the record from now on | The case can then hardly arise for later removals. The log keeps more about your notes. What it keeps, who sees it and what a deletion removes from it must be decided first. A question of its own; not included here |

*Reason:* a key that opens a text does not prove that this text was the confirmed one, nor who may read it.

Old (§12.4, "Restore closure"):
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.

New:
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.
> - **A surviving copy of a redaction's replacement** is what this rule accepts. Make bounded checks of known eligible sources, including any safety archive made for this restore, and recover the exact committed replacement before service whenever a verified copy is found. Record unchecked sources, and keep service closed if a missing check prevents required proof, containment, the promised recovery point or minimum service. Use the committed record at its replay position, or verify its exact binding to that position and history from a donor. Accept separate bytes and a usable key only when they verify against that binding. A donor does not move the restore cut or supply later rights or state. Replay controls in order and apply containment. Purge the original from the restored live surfaces before service. The ordinary live purge target still applies outside this restore. Never rebuild the replacement from the original.
> - **A payload without such a binding** is not a surviving copy, even if its key opens it. It is not served, and no record or right is made up for it. Retention and tombstones apply to it as before.
> - **What the restore reports.** Show affected record details only on established entitlement. An operator entitled to inspect the restore may see an unbound-object diagnostic under the existing custody rules. Keep missing record, unavailable text for a known record, unverified surviving text and effective deletion distinct. A source that could not be checked establishes no loss. When the loss of a replacement is established, list it as missing for readers entitled to know of it. An unverified surviving payload does not establish loss. If the text was not recovered and an unchecked source could still supply it, mark the gap and report “not recovered”. A found but unverified text keeps its own label. Service stays closed until the restore cleanup succeeds, and that wait counts toward any recovery time target. Archive copies still follow their rotation rules. T04 reports the applicable outcome under §12.4.

Old (§15.1, T04):
> which is listed as missing where no copy of it survives

New:
> whose recovery outcome is reported under §12.4

**Changes below (named, not written).** D4 §§14.4, 14.1 (the entry of a redaction) and 5.2 (`restore_record`), T04 as Amendment 6 words it, X12 and U4 together, so that they ask for the same. Cases: the safety archive as the only source; a pair from two copies; a pair that does not fit; a newer log with more restrictions; an unchecked copy; purge before service.

*What would reopen it:* the case is met in a real restore.

## 3. May a restore wait for you? (F-A11-19)

**Today.** If a whole site is lost, UPMS should run again within four hours. The target applies to loss of a replica-protected site, even if an archive is used for recovery. The pilot has archives alone, and for them the core sets no time. The core does not say whether your answers count in the four hours. I read it as Codex does: they count.

**Two kinds of questions.** Some answers are needed as proof that the restore has the newest log, or to accept a gap where the core allows that (§12.7). Without them nothing opens. The other kind is new in Amendment 11: "I cannot find a cleaned text. Have you another copy?" Only this one can be skipped.

| Choice | What it means for your data |
| --- | --- |
| **1. The four hours stay a target, your answers included. Only an archive restore with no time target may hold up opening for an optional copy (recommended)** | Four hours is the target from loss of service, including all waits, even if a replica-protected site is restored from an archive. If neither required proof nor an allowed acceptance of a gap is available, service stays closed and can miss the target. Once the required work is done, a timed restore stops waiting for an optional copy. It can open without that copy. Report the gap under the recovery rules in force. Use ‘not recovered’ for an unresolved copy gap, and keep any established loss, unverified surviving text or effective deletion under its own label. Leave the owner decision blank unless the owner expressly chose to continue without the optional copy on an untimed archive restore. A copy found later needs a new restore. An untimed archive restore may wait for the optional copy. **Also:** if nobody knows when the loss began, the report says "unknown" and does not claim the target |
| 2. The four hours count the restore's work, not the time in which only your answer is missing | The restore can always wait for you, and no text is left out because you were late. **You give up the four hours as a limit on the time without service.** It can last for days, and the target still counts as met. The time without service would have to be shown beside it |
| 3. The restore never asks for a copy | It could leave out a text although you hold a copy and have time to say so |

*Reason:* choice 1 loosens nothing. The pilot loses nothing by it, since it has no replica.

Old (§14.2):
> RTO ≤ 4 h

New:
> RTO ≤ 4 h, measured as §12.4 states

Old (§12.4):
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.

New:
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.
>
> **Recovery time.** The four-hour target applies to a replica-protected site loss, even when recovery uses an archive. Measure elapsed time from loss of service to verified minimum service under retrieval annex R12, with discovery, work and waits included. If service has not returned by four hours, report a miss. If the start is unknown, report unknown and do not claim the target was met. Required proof and any acknowledgement allowed by §12.7 still govern opening. Only the optional question about another copy may be skipped at opening.
>
> **Questions during a restore** are asked as early and as few times as possible, and work that does not depend on the answer goes on. Check known eligible sources, record any that could not be checked, and recover any verified copy needed for the selected history before service. Only an untimed archive restore may wait for an optional copy or record the owner's explicit choice to continue without it. An archive restore is untimed only when the protection and profile in force set no time target for that incident. A missed target leaves the proof or allowed acknowledgement, containment, recovery point and minimum service requirements in force. All other restores close the optional prompt when the required work and proof are complete and open under the existing recovery guarantees. Report the gap under the recovery rules in force. Use ‘not recovered’ for an unresolved copy gap, and keep any established loss, unverified surviving text or effective deletion under its own label. Leave the owner decision blank unless the owner expressly chose to continue without the optional copy on an untimed archive restore. Later recovery needs a new restore until a separate import rule is accepted. New evidence about the log always follows the proof rules.

**Changes below (named, not written).** D4 §§5.2, 14.3 to 14.6 (order of the questions; the times of the loss, the start and each question). Evidence X18 with the whole elapsed time, C-14.3-4, T156 and T176: late, missing and invalid answers, an unchecked copy, a newer log found late. Amendment 11, Q1: its option 1 becomes possible for untimed restores from archives. A larger profile (D2 §13) states its own times.

*What would reopen it:* you want choice 2; an accepted rule for bringing in a single text later.

## 4. What the 60 seconds promise (F-A12-01 to -04, F-B23-01, F-B23-05)

**Today.** Your notes are stored sealed. To use one, UPMS fetches a key and opens the text in memory. The core gives "caches" 60 s. D4 made of it that keys and texts "live at most 60 s". That is not true today: if the database, the disk or the key store hangs, the service waits with the text in hand. Each review found further places. The program's clock also stands still while the computer sleeps.

**What no program can promise:** to erase something while the computer sleeps; to end a process that waits for a dead disk; to be stopped by nothing between looking at the clock and acting. Memory that a program lets go is not wiped at once, and the computer can write it to its disk. **So a check before use can be promised, but not that the text is gone.**

| Choice | What you get | What it costs, also for running work |
| --- | --- | --- |
| **1. Checked before each new use (recommended)** | Each piece of work sets its end, at most 60 s ahead, before it asks for its first key. The program looks at the clock before each new use and after every wait. If the time is over, it refuses. The clock runs on during sleep | **Three exceptions. The act after the check:** if the computer stops between the check and the act, or during it, this one act can start or finish late. **The hanging process:** it can keep old text for any length of time. **The finished answer, and what was saved late:** A save that committed late stays saved. A stopped or hung process may give no reply. A later authorized retry of the same request reports the recorded effect if known at the restored point, or says the outcome is still unknown. An answer finished in time can leave after key withdrawal only if current rights, the session and the release checks still allow it. **Also:** a slow save or read is refused or begun anew. A long restore or upgrade fetches its keys again and again. Every place where a text is used or passed on must be found and checked |
| 2. Only the caches | Nothing to build | After a hang of an hour an old text can still go into an answer. The contradiction between core and D4 stays |
| 3. Repair place by place | No interruptions where repaired | Nobody can say that the last place is found |
| 4. End for each watched process, which is stopped when it is over | A hanging process usually loses its old text soon. Proven only once its exit is seen; no help while the whole computer sleeps | One hanging request cuts off all others, unanswered. A running save is settled at the new start; a removal is confirmed only after it; the session is lost each time. It needs all of choice 1 and a watchman |
| 5. A small process of its own that alone holds keys and texts | A clean border; its end leaves the rest running | The largest rebuild. Copies already passed on live by themselves |

*Reason:* choice 1 is the smallest that is true. When a removal’s barrier commits, the service blocks new affected releases and derivations. Confirmation waits until both checks show that the worker has cleared the material and that no affected send remains inside the service. If either check fails, the removal is unconfirmed and its restriction stays in force. The 60 s serve the case that a key is withdrawn. If others can touch the computer, choice 5 is the one to look at.

Old (§14.2):
> ≤ 60 s TTL plus barrier invalidation before any new release

New:
> ≤ 60 s, checked before each new use (rule below the table), plus barrier invalidation before any new release

Old (§14.2):
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).

New:
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).
>
> **The 60 s are a check before use, not a limit on presence in memory.** Use a suspend-aware elapsed clock. Before first requesting or making a stored-content key, set the attempt deadline at most 60 seconds ahead. Check before each covered act and after every wait. Reject if expired or the clock is unreadable. A stop between the last check and its act, or during that act, can let that one act start or finish late. Check again before the next act. A hung process can retain unused material indefinitely. An immutable answer completed in time may leave after key withdrawal if current rights, session and all release fences permit it.
>
> **What the check covers.** Every opened copy and derivative keeps the earliest input deadline. Only independently reopened, currently authorized material in a new attempt gets a new lifetime. Check internal use, cache reuse, handoffs, durable effects and release. Drop expired cache entries at the first safe opportunity and discard expired uncommitted work, subject to the single-act exception. A late committed effect stands and its recorded outcome governs retries. Only the per-archive key and its recovery key may last for that archive operation. Other content stays covered during maintenance, restore and upgrade. An external recipient's copy is outside this clock. Work already handed to the host may finish. A later handoff needs its own check or the completed-answer exception. A worker lease ends at the earlier of its own limit and the deadline above. At the first safe opportunity the worker drops the affected key and plaintext or exits. Check worker use, publication and release as above. The clock exception cannot clear a barrier. Before confirming a barrier, prove worker clearance and send clearance separately. A request to stop a worker is insufficient. Apply the same use and eviction rule to R11’s key inventory.

Old (§15.1, end of T179):
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |

New:
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |
> | T180 | Hold the database, payload store and key store in turn while a read, save, redaction and worker step have material open. Stop a process and suspend the computer past the deadline. The next ordinary use check refuses. Observe late start and late finish of the single checked act separately, with all barrier and release checks still in force. Observe retained unused material separately. Test the completed-answer exception with and without current rights, session and cleared release fences. A stopped or hung process may give no reply. On a later authorized retry of the same request, report the recorded effect or that its outcome is still unknown. Keep the existing retry rules for a restored cut. |

**Changes below (named, not written).** Together with annex R11: D4 §§3.2, 9.6 ("live at most 60 s"), 13.2, 15 and R-14. Also D4 §§5.4, 14 and 16, the profile's rules for the computer, and evidence S-7 and ENC-1, with the separate proofs of F-A12-04 and F-D3-14 instead of the planned W-60. F-A12-01 to -04, F-B23-01 and -05 stay open until the places are shown to hold. If D4 wants a new start of the service, the conditions of F-A12-03 apply.

*What would reopen it:* a need to protect the memory itself; a place that cannot be checked; a key store on another machine.

## 5. What may a hidden record change? (F-B28-01, F-B28-02)

You can mark a record so that an agent may not read it. Two things still show through.

- **The count.** The overview is brought up to date in the background. If that lags, a read adds the missing changes itself, up to 1,000. Beyond that the answer is called "stale". Hidden changes count too. In a test with a small limit, one hidden record made the answer stale. D1 F-46.2 says: "Hidden records are never counted".
- **The close.** An agent sees the open obligation "send the report". You close it with a hidden record. The line vanishes from the agent's overview, and if it asks for that record it is told "not found", although it may read it. The core causes this itself: it applies every close (OV1), and withholds a line made from something that the reader may not read (OV2). That tells of the hidden record, which AC1, F3 and §10.3 forbid.

**One yes covers both parts,** what is read and what a refused write tells. If you want only one of them, say so; that needs a new draft.

| Choice | What an agent can learn | What it costs you | Work for each read |
| --- | --- | --- | --- |
| **1. Reading: an agent sees the status your agent is allowed to see. Writing: one exception (recommended)** | **Reading:** Ordinary changes your agent cannot read leave its view the same if the read gets equally far. Work on them can use up time or the internal work allowance and leave an incomplete answer. Deletions, corrections and restrictions still take effect, including when your agent cannot see their source. It may lose access to affected material. A private ordinary close can leave an obligation looking open. **Writing:** For your own authorized agent sessions in the single-owner slice, an agent allowed to change a readable record may learn from a generic refusal that its proposed change no longer fits. The refusal supplies no hidden act, actor, status or identity. A shared slice needs a separate decision before this exception can be used there. | An agent may repeat work, miss a private change or conflict, or see a partial answer more often. If agents shall know of a close, close without the mark. Every overview or context page, even an empty one, gives the two warnings once. A direct answer about a readable coordination record gives only the status warning. The warning takes room. If the warning itself cannot fit, the agent gets only a short recovery reply, without a page or warning. | More than today: each change in the gap must be judged for this reader. **Not measured** |
| 2. As now, stated as an exception, as you accepted for hidden keys (D-205) | That something hidden happened, and roughly when | An agent can believe that the obligation never existed, or was deleted | As now. D1 would have to change |
| 3. Show "closed, details not readable" | That a hidden record exists, what it did and to which record | The count is not solved. D1 and the core's access rules would have to change | As now |
| 4. Refuse a close that is more hidden than its record | Nothing new from the close | You can no longer close in private. The count and older closes are not solved | As now |

*Reason:* one rule answers both, and it is the one that you chose for checkpoints (D-221): first what the reader may read, then counting and status.

**The two warnings (the fixed notice):** "a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist." The second is the status warning. They never depend on a hidden record, so they tell nothing about one.

**What hidden changes still do.** A deletion, a correction and other restrictions act for everyone, hidden or not. An old line that they make wrong is withheld. How often hidden work cuts an answer short is measured and shown to you.

Old (§10.5.3):
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark,

New:
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark that is eligible to affect the reader's projection (§10.5.5),

Old (§10.5.3):
> If the budget cannot cover the gap, every affected line, or the whole hub when the affected lines cannot be identified, is returned marked stale and partial, never with a current consistency token.

New:
> Before packing pages, count only commits eligible to affect the reader's projection and that the reader may know about. Apply mandatory controls even when their source cannot be counted, and show only their authorized effects. Use one 200 ms elapsed cutoff for the whole projection build, including eligibility work, I/O and all L0 sections. Bound internal eligibility work independently of the public count. At the public count limit, the internal eligibility limit or the elapsed cutoff, including a wait that returns late, mark unfinished coverage stale and partial and issue no current token or freshness claim. Unfinished coverage is every affected line, or the whole hub when the affected lines cannot be identified. Report reply time separately. When both reads finish or both stop at the same readable point, hidden ordinary commits change no shown status, count, coverage, explanation, start point or continuation behavior. A hidden ordinary commit, including a checkpoint, can change the generic incomplete result only through the elapsed or internal work limit. Measure both effects for the owner. Freshness dates and continuation behavior use only the reader’s eligible view. The reply gives no count or detail about hidden work.

Old (§14.2):
> ≤ 1,000 commits and 200 ms per read, including a whole L0 assembly; beyond it, affected lines are marked stale and partial

New:
> ≤ 1,000 commits and 200 ms per read, including a whole L0 assembly; what counts, and what happens at a cutoff, by §10.5.3

Old (§10.5.5):
> Areas the reader cannot read are not mentioned, not even as counts.

New:
> Areas the reader cannot read are not mentioned, not even as counts.
>
> **What a reader's view is made from.** Derive overview, context and direct coordination status from the reader's eligible inputs before choosing checkpoints, status, successors or conflicts. Cached projections and catch-up must give that same view. Hidden ordinary updates leave the same readable view as their absence at the same resource outcome. Apply this reading to §6.9, CO1, OV1 and OV3. Preserve all existing barrier, suppression, archive and rights effects and their authorized notices. A protected correction or deletion still withholds affected material. These views report what is recorded in the reader's view. Canonical write checks and D1's objection and decision rules still apply.
>
> **The fixed notice.** “a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist.” Each agent overview or context page carries the fixed notice once in each form, including an empty page. A direct answer carrying readable coordination content carries only the status sentence of that notice. Reserve room for the required notice before packing. If the notice fits but no permitted item fits on a page that would have content, return the notice with bounded recovery and no content. If the notice cannot fit, return only the bounded recovery envelope. An envelope alone serves no page or readable status and carries no notice. The fixed notice never depends on a hidden record. Keep the existing objection and retrieval coverage statements.
>
> **Exception for writes (to AC1 and F3).** An agent allowed to change a readable record may also learn from a generic conflict refusal that its proposed change no longer fits. Accept that extra disclosure only for the sole human owner's own authorized sessions in the single-owner slice. Reveal no hidden act, actor, status or identity. Keep canonical validation and the rules for recording unauthorized conflicts. A shared slice must settle its write rule before enabling this behavior.

Old (§15.1, T56):
> affected lines are marked stale and partial, and no current token is returned |

New:
> affected lines are marked stale and partial, and no current token is returned. The same read with and without hidden ordinary commits in the gap, more than the budget's number among them, and with a hidden close of a readable obligation: the outcomes of §10.5.3, and the readable record can still be opened |

**Changes below (named, not written).** As one approved change with this one: Amendment 10 §§11.1 and 12.2 and W-47. Also D4 §§11.1 to 11.3 (what counts, the internal limit, stored overviews) and 12.1 (status for a reader; the refusal). Evidence T46, T56, OVL-1, C-11.3-1 and -2: whole pages and follow-up calls, hidden against absent, below and above 1,000 visible changes, at each limit, before and after the background work; a readable control, a hidden close and a refused write apart. The time of a read with many hidden changes is reported before the code is accepted.

*What would reopen it:* several people in one area; a measurement in which hidden changes alone often use up a limit; harm from an obligation wrongly held open.

## If you say yes to several

In Codex's words (F-D3-43, -46 and -55; Q means question, a donor is another copy that a restore draws on):

- For any set of yes votes, their order makes no difference to the resulting text.
- Q2 sets copy eligibility and Q3 applies the copy rules in force. Q1 plus Q2 restores a proved pending revision as pending. Q4 covers opening and donor work under the same fences. Q5 preserves Q1’s unchecked coverage for entitled readers. Report the gap under the recovery rules in force. Use ‘not recovered’ for an unresolved copy gap, and keep any established loss, unverified surviving text or effective deletion under its own label. Leave the owner decision blank unless the owner expressly chose to continue without the optional copy on an untimed archive restore. The individual votes need no new dependency.
- A reader entitled to know of the replacement can ask for its status. Search reports eligible waiting notes in the selected population as unchecked, with an authorized count or “unknown”. It names only notes the reader may know about, within the answer's limit.

## What must follow each yes before the rule is used

This draft changes only the core. Until the texts below follow, they contradict the new rule where a contradiction is named, and the rule is not used.

| Yes to | Texts that must follow first |
| --- | --- |
| 1 | The D4 and evidence texts named under question 1 (F-D3-54) |
| 2 | D4 §14.4, D4 §14.1 (the entry of a redaction), T04 as Amendment 6 words it, X12 and U4: the new outcomes, the safety archive as the only source, purge before service (F-D3-50). D-205 (A3) and core §1 can stand |
| 3 | The D4 and evidence texts named under question 3 (F-D3-54) |
| 4 | **Annex R11, item 1,** accepted D3: "caches (§14.2: at most 60 s)" is a limit on presence and contradicts the new rule. Its edit is decided together with this question. With it Amendment 4, where a worker that still holds a key or its text after 60 s "then exits", and its D4 and evidence texts. Both fences and the deadline after the commit stay (F-D3-51) |
| 5 | Amendment 10, §12.2: a hidden checkpoint "changes nothing in the answer"; it needs the exception for time and internal work (F-D3-52). Amendment 10, §11.1, and W-47: "once" becomes once on each page, tested with follow-up pages, empty pages, direct answers and the bare recovery envelope (F-D3-53) |

**To check, question 4:** the owner's tables do not name two exceptions that the core has. The keys of one archive last for that whole archive operation, and work already handed to the computer may finish.

**To check, question 5:** F-D3-40 gave the status sentence to a direct answer "to an agent". The new core sentence (F-D3-48) names no reader, so by its letter it reaches your own direct answers too. The owner's tables follow it word for word.

## What is kept, for whom

**Scientific record: none material,** because these are rules for storage, recovery and access. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes. What the product keeps and shows:

| Question | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | The state "saved, waiting to open", its age and reason | You or an agent: "Did my removal take effect, and where is the cleaned note?" | Yes (core §17.2) |
| 2 | The outcomes of the restore, and unchecked copies | You: "What is gone, and what is only not usable?" | Goes with the question |
| 3 | Time without service, questions and answers, the gaps with their labels | You: "How long was I without the memory, and why?" | Goes with the question |
| 4 | The recorded effect, or that it is unknown | An agent: "Must I send this again?" | Goes with the question |
| 5 | The two warnings; how often hidden work cuts a read short | An agent: "Can I rely on this status?" You: "What does hiding cost?" | Goes with the question |

"Goes with the question" means: it binds only if you say yes to that question. Codex's review cannot accept it for you.

## Limits

- Written from the texts, the reports and Codex's reviews. I ran no product test and measured nothing. Nothing is built; every question needs new code.
- The 2 s, the 60 s, the four hours, the 1,000 commits and the 200 ms are the core's numbers. From when the 2 s and the four hours count is proposed here.
- In Codex's words (F-D3-42): The new first commit, opening delay and cheaper private staging are unmeasured. Keep separate queue, first-commit, fence and opening times, the idle save rule and the post-commit fence deadline. Keep Amendment 11 F-A11-14–17 and -20 and W-42 open. D4 and evidence own the site map, cutoff values other than the stated defaults, test placement for T56/T180, and full-page, restore and expiry witnesses.

## Change map: draft 4 to draft 5

Every replacement stands word for word where the review puts it, except as said here. Question 1 has no change.

| Finding | Where it went |
| --- | --- |
| F-D3-45 | §12.4, "What the restore reports"; first table |
| F-D3-46 | First table; "Today"; the rule on the gap in §12.4, in the row of choice 1 and under "If you say yes to several", where it replaces "Report unrecovered eligible text …" |
| F-D3-47 | Reason of question 4; first table; row of choice 1; T180, whole |
| F-D3-48 | §10.5.5: the two notice sentences now stand before the rule that speaks of them; the heading says "notice", not "line". First table and row of choice 1 |
| F-D3-49 | First table and row of choice 1. It replaces the sentences of F-D3-39 on used-up time there too |
| F-D3-50 to -54 | "What must follow each yes before the rule is used"; "Limits" (F-D3-42) |
| F-D3-55 | "If you say yes to several" |

**Further places brought into line:**

- Question 2, row of choice 1: who learns of a found text.
- Question 3, name of choice 1: "hold up opening for an optional copy"; its row: "It can open without that copy."
- Question 4, first table: a stop during the act counts too.
- Question 5: the name of choice 1 no longer says "only from what it may read"; the sentence on a private close stands once in the row; the warnings no longer "stand there always".
- "What is kept", question 3: gaps with their labels, not "texts not recovered".
- "Words used": the fences are two checks; "worker" and "attempt" are new.

**Drafts 1 to 4 in short:** draft 1 promised that keys and texts are gone after 60 s and a clock that stops for you. Draft 2 replaced both and added question 5. Draft 3 took in F-D3-19 to -34, draft 4 F-D3-35 to -43. None passed as a whole.

## Sources

| Text | SHA-256 |
| --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_1_2026-12-25.md` | `abd2bad793b8335ecbf172c7e56f78061323e71f8006935aa52cb4a35134541b` |
| `UPMS_Core_6_34_Amendment_Sol_Review_1_2026-12-25.md` | `8c77b9971abc2c6008ac9e05433a7b2c716faa68b68845369f9798df99a6e3b7` |
| `UPMS_Core_6_34_Amendment_Draft_2_2026-12-25.md` | `17a77076c15a17a0cc4ef5d609c1bb39ab66c7721bbbc0384e4bd1683b9dcdff` |
| `UPMS_Core_6_34_Amendment_Sol_Review_2_2026-12-25.md` | `b0205b5708e953503fc7c6baf5b4af3489060fdbe37c5acaa5f7aec51c9b25b7` |
| `UPMS_Core_6_34_Amendment_Draft_3_2026-12-25.md` | `fa5c8a575ec9a3ad9a7cb7dac3d593c39bea21374d0a08d2a8eb7d4fbefe60c5` |
| `UPMS_Core_6_34_Amendment_Sol_Review_3_2026-12-25.md` | `ca40ba109fdd3e42e4e196912362eab918ae9296a1cb71136dcea45f9d223ce8` |
| `UPMS_Core_6_34_Amendment_Draft_4_2026-12-25.md` | `dde2867c1a5b1271c67923c8d3fd2ba60602d489f2b1d7aecf0e066745e5ba90` |
| `UPMS_Core_6_34_Amendment_Sol_Review_4_2026-12-25.md` | `024bdcbb69ee9a37e553e0530a8f245f081cb7b715eefaebbcd0232d2aa9e304` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
| `UPMS_D4_0_85_Amendment_11_Draft_3_2026-12-25.md` | `2be2f9fbae2265db8884b88a3c002d4abeb7a459a85a105108b0e1c7aff2a799` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_3_2026-12-25.md` | `89002f9f531db1bdf5e8b047fe6daf647caeab0038c39422b3296e7fc05025d0` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
| `UPMS_Increment_16c_Boost_P20_Report_2026-12-25.md` | `f938445e6b9659e8aca53e22e66ac07b92b3b1c03d10bfe3d4006cc02ea8f9e1` |
| `UPMS_Increment_16c_Boost_P20_Sol_Review_2026-12-25.md` | `8f5d73a77427873233c70213b159c2cc03a47010f38000a73c803f858e04ac78` |
| `UPMS_Increment_16c_Boost_P32R_Report_2026-12-25.md` | `2368efd0ab6ef51f7bdd584fa91be2dd380d90b5410f9a3f1a983d2fb8ed6790` |
| `UPMS_Increment_16c_Boost_P32R_Sol_Review_2026-12-25.md` | `6783c8ae2250dfbd2bb4138954a67f9cf1c3ba9731cfe5c6691c97565bcfac76` |
| `UPMS_Increment_16c_Boost_P37_Sol_Review_2026-12-25.md` | `b27f2bd91d26c092929592b5d6d83683be1795edf58e05189371f8f969020eff` |
| `UPMS_Increment_16c_Boost_P37R_Sol_Review_2026-12-25.md` | `97e4d0c7bfbbb8d09741a9369a7d2a6768fe0cf016e7213e1e2a17b67fc01c5b` |
