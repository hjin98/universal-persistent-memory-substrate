# Core 6.34 · Amendment, draft 3: five questions

25 December 2026 · SSDP 7.2.1 · D3 (architecture) · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** Codex's second review passes each question only with exactly its replacements. This draft puts them in and stands alone. An author cannot accept its own text: Codex checks it, then you decide.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§10.5.3, 10.5.5, 12.4, 12.5, 14.2 and 15.1 |

The core is in force by D-208. The file is not edited. "Old" is the exact text, found once in the file. Each question can be answered alone. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said.

| No. | Question | Recommended | Its price |
| --- | --- | --- | --- |
| 1 | You remove words from a very long note. May the service stop showing the old words before the cleaned note can be read? | Yes, if the cleaned text is saved in the same step | For a while, and for as long as the opening fails, you can read neither text. How long is not measured |
| 2 | A restore finds a text and its key, but not the saved proof of which note this is and who can read it. Does the text count as saved? | No. It is reported as found but not verified, not as lost | Words that still exist stay unreadable, and the ordinary clearing of old archives can remove the only copy |
| 3 | May a restore wait for you? | Only a restore from archives that has no time target. After the loss of a site that the replica protects, it is four hours until basic service returns, your answers included | That clock runs on also when the restore uses an archive. The memory can open without a text that you could have supplied later |
| 4 | What does "60 seconds" promise for keys and opened texts? | They are checked before each new use, and refused after 60 s | Three exceptions. One act can still start or finish late if the computer stops just after the check. A hanging process can keep old text without limit. An answer finished in time can leave after you withdrew the key |
| 5 | **Two parts, one vote.** (a) What may a record that an agent cannot read change in what it sees? (b) May a refused write tell it something? | (a) Nothing, if both reads get equally far; each page says that something newer may exist. (b) Yes, but only while you are the only human user | An agent may repeat work, miss a private change or conflict, or see a partial answer more often. A refusal can tell it that a record it can read was changed in private |

A "record" is the saved proof of which note this is and who can read it. A "removal" is a request that makes the service stop showing something: a deletion, a correction, words taken out. A "part" is a piece of a note in one language; a long mixed note has very many.

**SERIOUS CHALLENGES.** Until you decide, nothing here is claimed as met.

- **Core §§12.5 and 14.2** (question 1). One step for the removal and the cleaned note, and 2 s until it is confirmed, do not go together for very long notes in any form measured so far. That does not prove that it is impossible, nor from what size it fails.
- **D4 §14.4 with evidence X12 and U4** (question 2). The only copy of a cleaned text can lie in the safety archive that the restore has just written. D4 looks only in the restored state and the log.
- **Core §14.2 and annex R11 with D4 §9.6 and R-14** (question 4). Read as a limit on presence, no program can meet the row. Read as a limit on use, it still needs an exception for a stop between the check and the act.
- **Core §§6.9, 10.5.3, 10.5.5 and 14.2 with D4 §§11.3 and 12.1** (question 5): against D1 F-46.2 and Amendment 10, and against the core's own rules AC1 and F3. D1 stays as it is.

## 1. Removing words from a very long note (D-221, question 5)

**Today.** The program writes the cleaned note with all its parts, and in the same step it stops showing the old one. Until that step is saved, the old words can be read, and other removals wait.

| Parts of the note | 12,000 (four runs) | 182,909 (10 MiB, one run) |
| --- | --- | --- |
| Time until the removal is confirmed | 1.73 to 2.04 s | 21.9 s |
| Time until a correction of another note, sent just after it, is confirmed | 1.72 to 2.03 s | 21.9 s |

(Report P17; made-up texts, a busy computer. Examples, not limits.) The table times the confirmation, not the moment from which the old words are no longer shown. Most of the time goes into the records of the parts, not into the text. From what size choice 1 is worth it is not measured.

| Choice | What it means for your data | What is measured |
| --- | --- | --- |
| **1. Stop showing the old words and save the cleaned text in one step; open the cleaned note later (recommended)** | The service stops showing the old words, it should do so sooner, and never without a saved replacement. **The price:** for a while you can read neither. If the opening keeps failing, that lasts until it is repaired. One more stored state, new code and tests | **Not measured:** the time of the first step, and the time until the note opens |
| 2. Prepare the cleaned note in private; then one short last step shows it and hides the old one | You always see one of the two, and the core's one step stays. Other removals may wait less. **The price:** the old words stay readable while it prepares | P20, at 182,909 parts: preparing took 20.0 to 22.2 s. The last step took 17.8 to 19.1 s, or 21.1 s from a side table, or 6.6 to 6.9 s in a trimmed form. All miss 2 s. A cheaper form that Codex names (attach a finished table) is **not measured** |
| 3. As now (no change) | You always see one of the two. The old words of a very long note stay readable for some seconds. The 2 s stay missed there, and that is reported | The table above |
| 4. Stop showing the old words at once and write the cleaned text afterwards | The fastest. But if the writing fails, the words you wanted to keep stand only in the hidden note | Not measured |

*Reason:* only choices 1 and 4 can hide the old words before the long work is done, and only choice 1 does it without risk to the words you keep. If a time with neither text is worse for you than some more seconds with the old one, take 2 or 3. Choice 2 can be tried without a new core rule.

**In between, with choice 1:**

| | |
| --- | --- |
| You, or an agent that may read the note | "Saved, waiting to open." A search says that this note was not looked at. It says how many such notes there are, or that the number is not known |
| Someone who may not read it | Sees no difference |
| The first step is not saved | Nothing has changed, and nothing is confirmed |
| The first step is saved, but the confirmation fails | The old words stay hidden. If you send the request again, you are told what was saved and how far the opening is |
| The opening fails, or the service ends | The old words stay hidden, the cleaned text is safe, the work goes on by itself. The status shows for how long it has waited and why, or that the reason is not known |
| A backup made in between | Holds the saved text and its state. After a restore the opening goes on |
| A backup from before the removal | As today: the old words do not return where the log proves the removal |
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

**Changes below (named, not written).** D4: §12.5 (the state, the size, a retry), §§5.1, 5.2 and 5.4 (how the state is stored), §§10.4, 10.5 and 18 (each kind of read, exact or unknown counts), §12.6 and exports, §13.2 (queue, first commit, fence and opening timed apart; the separate 2 s from the barrier's commit stay), §§14.4, 14.5, 16 and 20. Evidence: T04, T112, V-12, U4; I-5, where long redactions are then judged by the 2 s; the target for saves on an idle computer (W-45) stays. The four times across sizes and backup cuts, with a removal beside it, the last batch included. New cases: a failed fence and the retry, hidden against absent, rights withdrawn, a deletion, correction or second redaction during the opening.

**Work without a promised end (F-A9-31).** Removals go before saves, and now also before each step of an opening. If they never pause, neither a very long save nor an opening has a promised end. The core contains no such promise, and I propose none here.

*What would reopen it:* the first step alone misses 2 s at 10 MiB, or choice 2 in its cheaper form meets it.

## 2. A text with its key, but without its record (F-A11-18)

**Today.** You removed words from a note. Later the instance is lost and an older backup is restored. The log knows of the removal. The core (T04) says that the cleaned note is listed as missing "where no copy of it survives". It does not say what a copy is. A case can be made in which only the sealed text and its key are found, and in no copy the saved proof of which note this is and who can read it. How often this happens is not known.

| Choice | What it means for your data |
| --- | --- |
| **1. No: a copy is the text together with that proof (recommended)** | Before the memory opens, the restore takes the cleaned note from the copies it knows, the archive it has just written included. Text and proof may come from different copies if they fit together. **The price:** Words may survive without proof of which record they belong to or who may read them. Ordinary archive rotation can remove the only copy. You may then learn only that some text was found, not which, and only as the one who runs the restore. The old words are purged before the memory opens, and that takes time |
| 2. Yes: make a new record from the old note's record and the log | UPMS would have to guess who may read the text and which restrictions it had. A wrong guess can show it to a program that must not see it |
| 3. As choice 1, and the log also keeps the record from now on | The case can then hardly arise for later removals. The log keeps more about your notes, and what it keeps, who sees it and what a deletion removes from it must be decided first. A question of its own; not included here |

*Reason:* a key that opens a text does not prove that this text was the confirmed one, nor who may read it.

**What the report keeps apart:** the record is missing; the record is there, but its text cannot be read; a text was found, but not verified; deleted. If a copy could not be looked at, that is said, and nothing is called lost because of it.

Old (§12.4, "Restore closure"):
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.

New:
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.
> - **A surviving copy of a redaction's replacement** is what this rule accepts. The safety archive is the one that a restore over a live instance writes first (§12.7). Before serving, recover the exact committed replacement from any known eligible source, including the safety archive just made. Use the committed record at its replay position, or verify its exact binding to that position and history from a donor. Accept separate bytes and a usable key only when they verify against that binding. A donor does not move the restore cut or supply later rights or state. Replay controls in order, apply containment, and purge the original before service. Never rebuild the replacement from the original.
> - **A payload without such a binding** is not a surviving copy, even if its key opens it. It is not served, and no record or right is made up for it. Retention and tombstones apply to it as before.
> - **What the restore reports.** Show affected record details only on established entitlement. An operator entitled to inspect the restore may see an unbound-object diagnostic under the existing custody rules. Keep missing record, unavailable text for a known record, unverified surviving text and effective deletion distinct. A source that could not be checked establishes no loss. T04 reports the applicable outcome under §12.4.

Old (§15.1, T04):
> which is listed as missing where no copy of it survives

New:
> which is listed as missing where no copy of it survives (§12.4)

**Changes below (named, not written).** D4 §§14.4 and 5.2 (`restore_record`), T04 as Amendment 6 words it, X12 and U4 together, so that they ask for the same. Cases: the safety archive as the only source; a pair from two copies; a pair that does not fit; a newer log with more restrictions; a copy that could not be checked; an unreadable text; purge before service. **Amendment 11 is not finished by this answer:** its findings F-A11-14 to -17 and -20 stay open, and so does the planned row W-42.

*What would reopen it:* the case is met in a real restore.

## 3. May a restore wait for you? (F-A11-19)

**Today.** If a whole site is lost, UPMS should run again within four hours. This holds **only with the online replica**, a second machine elsewhere. The pilot has archives alone, and for them the core promises no time. The core does not say whether your answers count in the four hours. No exception for them is stated, so I read it as Codex does: they count.

**Some answers cannot be skipped.** Before anything is served, the restore must know that it has the newest log. With the replica it looks for a mark that replication was switched off, and you confirm that it was not. Before it takes a log left on this computer as proof, it asks you too (Amendment 4). With an archive, if nothing proves the newest log, it asks whether you accept a gap (core §12.7). Without the answer nothing opens, and after the loss of a protected site the clock runs on.

| Choice | What it means for your data |
| --- | --- |
| **1. The four hours stay, your answers included. Only a restore from archives without a time target may wait for you (recommended)** | The number keeps its plain meaning: four hours until basic service returns. **The price:** the loss of a site that the replica protects keeps its clock, also when the restore uses an archive. It does not wait for a further copy of a text. If you answer late, the memory opens without that text. A copy found later then needs a new restore, until a rule for bringing in a single text exists |
| 2. The four hours count the restore's work, not the time in which only your answer is missing | The restore can wait for you on both paths, and no text is left out because you were late. **You give up the four hours as a limit on the time without service.** It can last for days, and the target still counts as met. The time without service would have to be shown beside it, and only a proven wait for your answer could be left out |
| 3. The restore never asks for a copy | It could leave out a text although you hold a copy and have time to say so |

*Reason:* choice 1 loosens nothing. The pilot loses nothing by it, since it has no replica.

**What the new question of Amendment 11 ("I cannot find a cleaned text. Have you another copy?") may do:**

| | After the loss of a site that the replica protects, also when an archive is used | From archives, without a time target |
| --- | --- | --- |
| Before it asks | It has looked at the copies that it knows, and noted those it could not look at | The same |
| While it asks | All other work goes on | The same |
| No answer when all needed work and proof are complete | It opens without the text and reports it as "not recovered", not as lost and not as your decision | It may stay closed and wait, or you say "go on without it", and that is recorded |
| Four hours are over | The miss is reported. If nobody knows when the loss began, the report says "unknown" and does not claim the target | No target |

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
> **Questions during a restore** are asked as early and as few times as possible, and work that does not depend on the answer goes on. Check known eligible sources, record any that could not be checked, and recover any verified copy needed for the selected history before service. Only an untimed archive restore may wait for an optional copy or record the owner's explicit choice to continue without it. An archive restore is untimed if it does not follow a replica-protected site loss. All other restores close the optional prompt when the required work and proof are complete and open under the existing recovery guarantees. Without a usable answer, report the affected text as not recovered, mark the coverage gap and leave the owner decision blank. Later recovery needs a new restore until a separate import rule is accepted. New evidence about the log always follows the proof rules.

**Changes below (named, not written).** D4 §§5.2, 14.3 and 14.4 (order of the questions; the times of the loss, the start and each question), 14.5 and 14.6. Evidence X18 with the whole elapsed time, C-14.3-4, T156 and T176: late, missing and invalid answers, a copy that could not be checked, a newer log found late. Amendment 11, Q1: its option 1 becomes possible for archives without a time target; for the replica it needs the path above. A larger profile (D2 §13) states its own times.

*What would reopen it:* you want choice 2; an accepted rule for bringing in a single text later.

## 4. What the 60 seconds promise (F-A12-01 to -04, F-B23-01, F-B23-05)

**Today.** Your notes are stored sealed. To use one, UPMS fetches a key and opens the text in memory. The core gives "caches" 60 s. D4 made of it that keys and texts "live at most 60 s". That is not true today: if the database, the disk or the key store hangs, the service waits with the text in hand. Each review found further places, and the last list is a sample. The program's clock also stands still while the computer sleeps.

**What no program can promise:** to erase something while the computer sleeps; to end a process that waits for a dead disk; to be stopped by nothing between looking at the clock and acting. Memory that a program lets go is also not wiped at once, and the computer can write it to its disk. **So presence cannot be promised. A check before each new use can.**

| Choice | What you get | What it costs, also for running work |
| --- | --- | --- |
| **1. Checked before each new use (recommended)** | Each piece of work sets its end, at most 60 s ahead, before it asks for its first key. Before each new use, and after every wait, the program looks at the clock. If the time is over, it refuses. The clock runs on during sleep | **Three exceptions. The act after the check:** if the computer stops between the check and the act, or during it, this one act can start or finish late. **The hanging process:** it can keep old text for any length of time. **The finished answer:** one completed in time can still leave after you withdrew the key, if your session and rights still allow it. **Also:** a slow save or read is refused or begun anew. What was saved late stays saved, and a repeated request learns that. A long restore or upgrade fetches its keys again and again. Every place where a text is used or passed on must be found and checked |
| 2. Only the caches | Nothing to build | After a hang of an hour an old text can still go into an answer. The contradiction between core and D4 stays |
| 3. Repair place by place | No interruptions where repaired | Nobody can say that the last place is found |
| 4. End for each watched process, which is stopped when it is over | A hanging process usually loses its old text soon. Proven only once its exit is seen; no help while the whole computer sleeps | One hanging request cuts off all others, unanswered. A running save is settled at the new start; a removal is confirmed only after it; the serving session is lost each time; a long restore or upgrade needs an exception. It needs all of choice 1 and a watchman |
| 5. A small process of its own that alone holds keys and texts | A clean border; its end leaves the rest running | The largest rebuild. Copies already passed on live by themselves |

*Reason:* choice 1 is the smallest that is true. What a removal protects does not hang on the 60 s: a removal acts at once, by comparison in the store (core §9.4). The 60 s serve the case that a key is withdrawn. If you need more than a check before use, for example because others can touch the computer, choice 5 is the one to look at.

**A new start of the service for this?** Choice 1 does not need it, so the core gets no sentence about it. If D4 wants it later, the conditions of F-A12-03 apply.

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
> **What the check covers.** Every opened copy and derivative keeps the earliest input deadline. Only independently reopened, currently authorized material in a new attempt gets a new lifetime. Check internal use, cache reuse, handoffs, durable effects and release. Drop expired cache entries at the first safe opportunity and discard expired uncommitted work, subject to the single-act exception. A late committed effect stands and its recorded outcome governs retries. Only the per-archive key and its recovery key may last for that archive operation. Other content stays covered during maintenance, restore and upgrade. An external recipient's copy is outside this clock. Work already handed to the host may finish. A later handoff needs its own check or the completed-answer exception. Keep D4 0.85 Amendment 4's worker requirements and both barrier fences. Apply this rule to annex R11.

Old (§15.1, end of T179):
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |

New:
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |
> | T180 | The 60 s of §14.2. Hold the database, the payload store and the KMS in turn while a read, a save, a redaction and a worker step have a key or a text open; stop a process and suspend the computer for longer than 60 s: the next check refuses, the caller learns what expired and what is committed, and a new attempt has at most one effect. The exceptions: the one act after its last check, whose late start or finish is recorded, not failed; a hung process; an answer completed in time, which is refused once rights, session or a fence no longer permit it. Test these cases separately, including a stop between check and act. |

**Changes below (named, not written).** D4 §§3.2, 5.4, 9.6 ("live at most 60 s"), 13.2, 14 to 16 and reading R-14: the list of all places with their owners; when a cache lets go; sealed results; partial sends; temporary files. The profile's rules for the computer. Evidence S-7 and ENC-1; checks at a late key, at the return from the system, at the commit and in a partial send; the separate proofs of F-A12-04 and F-D3-14, instead of the planned W-60. F-A12-01 to -04, F-B23-01 and -05 stay open until the places are shown to hold.

*What would reopen it:* a need to protect the memory itself; a place that cannot be checked; a key store on another machine.

## 5. What may a hidden record change? (F-B28-01, F-B28-02)

You can mark a record so that an agent may not read it. "Hidden" means this here. Two things still show through.

**Today.**

- **(a) The count.** The overview is brought up to date in the background. If that lags, a read adds the missing changes itself, up to 1,000. Beyond that the answer is called "stale". Hidden changes count too. In a test with a small limit, one hidden record made the answer stale. So an agent can see that something happened that it may not know of.
- **(b) The close.** An agent sees the open obligation "send the report". You close it with a hidden record. The line vanishes from the agent's overview, and if it asks for that record it is told "not found", although it may read it. It is not told that the obligation is closed.

**Is this a contradiction? Yes: SERIOUS CHALLENGE.**

- (a) D1 F-46.2 says: "Hidden records are never counted". Core §§10.5.3 and 14.2 and D4 §11.3 count every commit, and the count sets a mark that the reader sees. For checkpoints it also contradicts Amendment 10: a hidden one "changes nothing in the answer".
- (b) The core contradicts itself. It applies every close (§10.5.3, OV1), and withholds a line made from something that the reader may not read (OV2). Together a readable record vanishes, and that tells of the hidden one, which AC1, F3 and §10.3 forbid. D1 F-46.2 speaks by its letter of coverage and counts, and Amendment 10 of checkpoints. So (b) goes against their purpose, not their letter.

**One yes covers two parts. If you want only one of them, say so; that needs a new draft.**

| Part | What you accept with a yes |
| --- | --- |
| **What is read** | An agent sees the status your agent is allowed to see, worked out only from what it may read. It can take for open what you closed in private |
| **What a refused write tells** (an exception, only while you are the only human user) | An agent that may change a record it can read tries to, and is refused because you changed it in private. It then learns that its change no longer fits. It is not told who did what. For several people this must be decided anew |

| Choice | What an agent can learn | What it may wrongly believe | Work for each read |
| --- | --- | --- | --- |
| **1. Reading: a hidden ordinary change changes nothing, and each page says that something newer may exist. Writing: the exception above (recommended)** | From a refused write, that a record it can read was changed. From a read, nothing if both reads get equally far; very many hidden changes alone can use up the time, and the answer is then called incomplete | **That an obligation is open which you closed in private.** An agent may repeat work, miss a private change or conflict, or see a partial answer more often. If agents shall know, close it without the mark | More than today: each change in the gap must be judged for this reader. **Not measured** |
| 2. As now, stated as an exception, as you accepted for hidden keys (D-205) | That something hidden happened, and roughly when | That the obligation never existed, or was deleted | As now. D1 would have to change |
| 3. Show "closed, details not readable" | That a hidden record exists, what it did and to which record | Nothing about the status | (b) as now; (a) is not solved. D1 and the core's access rules would have to change |
| 4. Refuse a close that is more hidden than its record | Nothing new from (b) | Nothing, for later closes | As now; (a) and older closes are not solved. You can no longer close in private |

*Reason:* one rule answers (a) and (b), and it is the one that you chose for checkpoints (D-221): first what the reader may read, then counting and status.

**What each page says.** Every page of an overview or a context for an agent carries: "a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist." It stands there always, so it tells nothing. An answer about a single record carries the second sentence. If there is no room for the text and the line, the page gives no text and says how to go on.

**What hidden changes still do.** A deletion, a correction and other restrictions act for everyone, hidden or not. An old line that they make wrong is withheld.

**What remains.** All work of a read has 200 ms, the work on hidden changes included. If hidden changes alone use them up, the answer is called incomplete, although it would not be without them. It gives no number and no reason. How often this happens is measured and shown to you.

Old (§10.5.3):
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark,

New:
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark that is eligible to affect the reader's projection (§10.5.5),

Old (§10.5.3):
> If the budget cannot cover the gap, every affected line, or the whole hub when the affected lines cannot be identified, is returned marked stale and partial, never with a current consistency token.

New:
> Count only commits eligible to affect the reader's projection, including applicable controls, before packing pages. Use one 200 ms elapsed cutoff for the whole projection build, including eligibility work, I/O and all L0 sections. Bound internal eligibility work independently of the public count. At either cutoff, or if a wait returns after the cutoff, mark unfinished coverage stale and partial and issue no current token or freshness claim. Unfinished coverage is every affected line, or the whole hub when the affected lines cannot be identified. Report reply time separately. When both reads finish or both stop at the same readable point, hidden ordinary commits change no shown status, count, coverage, explanation, start point or continuation behavior. If hidden work alone exhausts time, the generic incomplete result may differ. Measure that residual for the owner. The reply gives no count or detail about hidden work.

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
> **The fixed line.** Every agent overview or context page, in each form, carries one fixed line even with no open task. “a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist.” A direct coordination answer with readable content carries the second sentence alone. Reserve room before packing. If the required notice cannot fit with the content, return bounded recovery without the content. The fixed notice never depends on a hidden record. Keep the existing objection and retrieval coverage statements.
>
> **Exception for writes (to AC1 and F3).** An agent allowed to change a readable record may also learn from a generic conflict refusal that its proposed change no longer fits. Accept that extra disclosure only for the sole human owner's own authorized sessions in the single-owner slice. Reveal no hidden act, actor, status or identity. Keep canonical validation and the rules for recording unauthorized conflicts. A shared slice must settle its write rule before enabling this behavior.

Old (§15.1, T56):
> affected lines are marked stale and partial, and no current token is returned |

New:
> affected lines are marked stale and partial, and no current token is returned. The same read with and without hidden ordinary commits in the gap, more than the budget's number among them, and with a hidden close of a readable obligation: the outcomes of §10.5.3, and the readable record can still be opened |

**Changes below (named, not written).** D4 §§11.1 to 11.3 (what counts; a hidden close is no source of this reader's line; stored overviews), §12.1 (status for a reader; the refusal), §12.2 with Amendment 10: its line, once in an answer, becomes the fixed line on every page. D4 may also tell the one who closes that some readers will not see it. Evidence T46, T56, OVL-1, W-47, C-11.3-1 and -2: whole pages and follow-up calls, hidden against absent, below and above 1,000 visible changes, at the time limit, before and after the background work; a readable control, a hidden close and a refused write apart. The time of a read with many hidden changes is measured and reported before the code is accepted.

*What would reopen it:* several people in one area; a measurement in which hidden changes alone often use up the 200 ms; harm from an obligation wrongly held open.

## If you say yes to several

- Every combination and order gives the same text; the changes to T04 (questions 1 and 2) stand side by side.
- 1 with 2: a cleaned note that was waiting to open and is recovered from another copy goes on waiting.
- 2 with 3: a text that is not there when the restore opens is reported as a gap.
- 4 with 1, 2 and 3: the check before each new use holds for the opening and for the restore's own work.
- 5 with 1: a note that waits to open is still named as not looked at.

## What is kept, for whom

**Scientific record: none material,** because these are rules for storage, recovery and access. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes. What the product keeps and shows:

| Question | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | The state "saved, waiting to open", its age and reason | You or an agent that may read the note: "Did my removal take effect, and where is the cleaned note?" | Yes (core §17.2) |
| 2 | The cases of the restore report, and copies that could not be looked at | You, after a restore: "What is gone, and what is only not usable?" | Goes with the question |
| 3 | Time without service, questions and answers, texts not recovered | You: "How long was I without the memory, and why?" | Goes with the question |
| 4 | What expired and what is committed, told to the caller | An agent: "Must I send this again?" | Goes with the question |
| 5 | One fixed line; how often hidden work alone cuts a read short | An agent: "Can I rely on this status?" You: "What does hiding cost?" | Goes with the question |

"Goes with the question" means: it binds only if you say yes to that question. Codex's review cannot accept it for you.

## Limits

- Written from the texts, the reports and Codex's reviews. I ran no product test and measured nothing. All numbers are from reports, on made-up texts and a busy computer.
- Nothing is built. Every question needs new code. A passed text is not a passed program.
- The 2 s, the 60 s, the four hours, the 1,000 commits and the 200 ms are the core's numbers (initial defaults); no new number is set here. From when the 2 s and the four hours count is proposed here.
- **Not done here, although it belongs to the core:** core §16 names no slice for T180, and it lists T56 with 50 scopes in a slice that has one (F-W22-07). The next core change must settle both.

## For the reviewer: readings to check

No replacement contradicts D1 as I read it. Where two texts pull apart, I took the reading that promises less. None of these readings is written into the core.

| No. | Where they pull apart | Reading taken |
| --- | --- | --- |
| 1 | F-D3-21: recover "from any known eligible source" before serving. F-D3-24: record a source that could not be checked, and open. Question 2 can be accepted without question 3 | "Any known source" means any that can be checked. The restore does not promise that it has used every copy |
| 2 | F-D3-28 names two cutoffs, and a third, internal bound on eligibility work. It does not say what the reply shows when that bound is met | The same generic incomplete result as when time runs out. It counts to the measured residual |
| 3 | F-D3-29 speaks of "every agent" page, but of "a direct coordination answer" without naming the reader | Agents only, as in Amendment 10 |
| 4 | F-D3-29 puts the line on every page. Amendment 10 and W-47 ask for it exactly once in an answer | Once on each page. D4 and W-47 must change; until then the two do not agree |
| 5 | F-D3-21 purges the original before service. Core §14.2 allows 24 h for a purge | The stricter rule holds only for a restore, and its time counts in the four hours where they apply |
| 6 | F-D3-26 names Amendment 4 of D4, so the core points to a lower text | The core keeps what Amendment 4 demands and adds nothing to it |
| 7 | F-D3-27 (third sentence) and F-D3-28 (sixth) state one rule twice | Both kept, since both are required. The second says what "the same resource outcome" is |

## Change map: draft 2 to draft 3

"Whole" means every sentence of the replacement, word for word.

| Finding | Where it went | Split, or words changed |
| --- | --- | --- |
| F-D3-19 | §12.5, first paragraph, "Opening batches", "Status" | Whole, in three places |
| F-D3-20 | §12.5, first paragraph and list | Whole, spread over the list. T04 now points to §12.5 |
| F-D3-21 | §12.4, first new point | Whole. Replaces draft 2's point |
| F-D3-22 | §12.4, "What the restore reports" | Sentences 1 and 2 (existing words, rotation) stand in the owner's table of question 2, the rest in the core. "Rare" is withdrawn |
| F-D3-23 | §12.4, "Recovery time"; the row of §14.2 points to it | One change: "R12" is now "retrieval annex R12", the core's name for it |
| F-D3-24 | §12.4, "Questions during a restore" | Whole |
| F-D3-25 | §14.2, first paragraph below the table | Its last sentence ("Test these cases …") stands in T180. The row no longer says "no use later than" |
| F-D3-26 | §14.2, second paragraph below the table | One change: "Amendment 4's" is now "D4 0.85 Amendment 4's" |
| F-D3-27 | §10.5.5, first new paragraph | Whole. Replaces "A hidden record changes nothing" |
| F-D3-28 | §10.5.3 | Whole. Replaces the core's sentence on the exceeded budget, whose rule for the whole hub is kept in one sentence. The row of §14.2 points to it |
| F-D3-29 | §10.5.5, "The fixed line" | Whole |
| F-D3-30 | §10.5.5, "Exception for writes" | Sentence 1 (the price) stands in the owner's tables, the rest in the core. The vote names both parts |
| F-D3-31 | Question 1 | Corrected: confirmation, not block; the neighbor was a correction; no measured cutoff. The measurements are named under "Changes below" |
| F-D3-32 | Questions 2 and 3, "Changes below" | Named |
| F-D3-33 | Questions 4 and 5, "Changes below"; "Limits" for §16 | Named |
| F-D3-34 | First table and tables of choices | Its five phrases are used |

**My own sentences that stand beside the replacements in the core:** §12.5: what else the first commit binds, "If that commit fails …", "Saved, waiting to open", "goes on after a restart", what a donor is, the check of the spans. §12.4: what the safety archive is, the point on a payload without a binding, early and few questions, what "untimed" means. §10.5.3: "Unfinished coverage is …". The words in the rows of §14.2, T04, T56 and T180 (its last sentence apart). The bold headings.

**Drafts 1 and 2 in short:**

| Draft | Outcome |
| --- | --- |
| 1 | Did not pass (F-D3-01 to -18). It promised a limit on presence, a stored mark, a new start of the service, and a restore whose clock stopped for you |
| 2 | Put questions 1 to 4 on a new base and added question 5 (F-B28-01, -02). Did not pass as written; passes with F-D3-19 to -30 |

## Sources

| Text | SHA-256 |
| --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_1_2026-12-25.md` | `abd2bad793b8335ecbf172c7e56f78061323e71f8006935aa52cb4a35134541b` |
| `UPMS_Core_6_34_Amendment_Sol_Review_1_2026-12-25.md` | `8c77b9971abc2c6008ac9e05433a7b2c716faa68b68845369f9798df99a6e3b7` |
| `UPMS_Core_6_34_Amendment_Draft_2_2026-12-25.md` | `17a77076c15a17a0cc4ef5d609c1bb39ab66c7721bbbc0384e4bd1683b9dcdff` |
| `UPMS_Core_6_34_Amendment_Sol_Review_2_2026-12-25.md` | `b0205b5708e953503fc7c6baf5b4af3489060fdbe37c5acaa5f7aec51c9b25b7` |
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
| `UPMS_Increment_16c_Acceptance_Map_W22_Revision_2_2026-12-25.md` | `f62527970071ad050be556aa7a51b07b9924ff1f11102903431f8c56d42ea5d1` |
