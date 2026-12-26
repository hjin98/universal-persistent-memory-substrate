# Core 6.34 · Amendment, draft 2: five questions

25 December 2026 · SSDP 7.2.1 · D3 (architecture) · Written by Claude (AI, Opus 5.6), partly in the reviewer's words · **PROPOSED: not reviewed, not ratified, not built.** Draft 1 did not pass Codex's review; this draft replaces it and stands alone. An author cannot accept its own text: Codex reviews it, then you decide.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§10.5.3, 10.5.5, 12.4, 12.5, 14.2 and 15.1 |

The core is in force by D-208. The file is not edited. "Old" is the exact text, found once in the file. Each question can be answered alone. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said.

| No. | Question | Recommended | Its price |
| --- | --- | --- | --- |
| 1 | You remove words from a very long note. May the old text be blocked before the cleaned one can be read? | Yes, if the cleaned text is saved in the same step as the block | For a while, and for as long as the opening fails, you can read neither text. How long is not measured |
| 2 | A restore finds a text with its key, but no record of it. Does the text count as saved? | No; it is reported as "text found, record missing or unverified", not as lost | In this rare case words that exist stay unreadable |
| 3 | May a restore wait for you? | Only a restore from archives; after the loss of a site the four hours stay, your answers included | After the loss of a site, the memory can open without a text that you could have supplied later |
| 4 | What does "60 seconds" promise for keys and opened texts? | After 60 s nothing old is used any more, with three exceptions | Old text can stay in memory for any length of time, and a finished answer can leave after you withdrew the key |
| 5 | What may a record that an agent cannot read change in its answer? | Nothing; every such answer says that something newer may exist | An agent can take for open what you closed in private |

A "record" is what UPMS stores about a text: where it belongs, who may read it, where it comes from. A "removal" is any request that blocks something: a deletion, a correction, words taken out. A "part" is a piece of a note in one language; a long mixed note has very many.

**SERIOUS CHALLENGES.** Until you decide, nothing here is claimed as met.

- **Core §12.5 with §14.2** (question 1). One step for block and cleaned note, and 2 s for the block, do not go together for very long notes in any form measured so far. That is no proof that it is impossible.
- **D4 §14.4 with evidence X12 and U4** (question 2). A cleaned text can survive only in the archive that the restore has just written. The evidence demands that it is used; D4 looks only in the restored state and the log.
- **Core §14.2, row "Plaintext and key caches", with D4 §9.6** (question 4). Read as a limit on presence, no program can meet it. D4 reads it so ("live at most 60 s").
- **Core §§10.5.3 and 14.2 with D4 §11.3** (question 5): against D1 F-46.2 and Amendment 10, and against the core's own rules AC1 and F3.

## 1. Removing words from a very long note (D-221, question 5)

**Today.** The program writes the cleaned note with all its parts. In the same step it blocks the old one. Until that step ends, the old words can be read, and other removals wait.

| Parts of the note | 12,000 (four runs) | 182,909 (10 MiB, one run) |
| --- | --- | --- |
| Time until the removal is confirmed | 1.73 to 2.04 s | 21.9 s |
| The same for a removal waiting behind it | 1.72 to 2.03 s | 21.9 s |

(Report P17; made-up texts, a busy computer. Examples, not limits.) Most of the time goes into the records of the parts, not into the text.

| Choice | What it means for your data | What is measured |
| --- | --- | --- |
| **1. Block the old note and save the cleaned text in one step; open the cleaned note later (recommended)** | The old words should go sooner, and never without a saved replacement. **The price:** for a while you can read neither. If the opening keeps failing, that lasts until it is repaired. One more stored state, new code and tests | **Not measured:** the time of the first step, the time until the note opens, and the size from which this is worth it |
| 2. Prepare the cleaned note in private; then one short last step shows it and blocks the old one | You always see one of the two, and the core's one step stays. Other removals may wait less. **The price:** the old words stay readable while it prepares | P20, at 182,909 parts: preparing took 20.0 to 22.2 s. The last step took 17.8 to 19.1 s, or 21.1 s from a side table, or 6.6 to 6.9 s in a trimmed form. All miss 2 s. A cheaper form that Codex names (attach a finished table) is **not measured** |
| 3. As now (no change) | You always see one of the two. The old words of a very long note stay readable for some seconds. The 2 s stay missed there, and that is reported | The table above |
| 4. Block at once and write the cleaned text afterwards | The fastest block. But if the writing fails, the words you wanted to keep stand only in the blocked note | Not measured |

*Reason:* only choices 1 and 4 can block the old words before the long work is done, and only choice 1 does it without risk to the words you keep. If a time with neither text is worse for you than some more seconds with the old one, take 2 or 3. Choice 2 can be tried without a new core rule.

**In between, with choice 1:**

| | |
| --- | --- |
| You, or an agent that may read the note | "Saved, waiting to open." A search says that this note was not looked at; it never says "nothing found" because of it |
| Someone who may not read it | Sees no difference |
| The first step fails | Nothing is blocked and nothing is confirmed |
| The opening fails, or the service ends | The old words stay blocked, the cleaned text is safe, the work goes on by itself. The status shows why it waits and for how long |
| A backup made in between | Holds the saved text and its state. After a restore the opening goes on |
| A backup from before the removal | As today: the old words do not return where the log proves the removal. A cleaned text found in another copy keeps the state that it has there |
| You delete the cleaned note | The opening ends for good |

Old (§12.5):
> Publishing the replacement and applying the original revision's deletion barrier happen atomically; no acknowledgement occurs until both are durable and the release fence is complete.

New:
> Saving the complete replacement and applying the original revision's deletion barrier happen in one commit; no acknowledgement occurs until both are durable and the release fence is complete. The commit binds the exact replacement revision, its sealed bytes with a recoverable key, and all that is needed to finish it without the original's text or key: byte order and offsets, mapped provenance, the rules that form its spans, owner, home scope and restriction tags. If it fails, neither takes effect.
>
> **Saved, waiting to open.** The span records of a long replacement may follow in later, bounded commits; D4 states from what size. Until the last of them:
> - No route releases its payload or derives from it. A reader entitled to know of it is told "saved, waiting to open", and a plan counts it as not evaluated and claims no absence across it. For any other reader it changes nothing.
> - The work is durable. It goes on after a restart, or a restore whose cut holds it, under the controls and the containment then in force. Archives and the replica hold the revision, its key and its state at one cut.
> - Waiting barriers go before each of its commits. A deletion of the replacement ends the work for good.
> - The last commit checks the spans against the saved bytes, their order and their provenance, rechecks the controls in force, and makes the whole replacement readable at once.
> - While opening fails, neither text is readable, and the status says why and for how long. The original's barrier is never lifted for it.

Old (§14.2):
> Target ≤ 2 s; no success while the fence is unfinished

New:
> Target ≤ 2 s from the receipt of the confirmed request, or from when a scheduled removal is due, to the acknowledgement, the wait for its turn included; a miss is reported; no success while the fence is unfinished

Old (§15.1, T04):
> crash between staging and commit, purge the original, restore an old backup

New:
> crash between staging and commit, and for a long text also between that commit and its opening, purge the original, restore an old backup and one made before the opening

Old (§15.1, T04):
> removed spans and old UPMS-derived representations never return.

New:
> removed spans and old UPMS-derived representations never return. A replacement that waits to open is served by no route, and it opens complete or not at all.

**Changes below (named, not written).** D4: §12.5 (the state, the size, what a retry answers), §§5.1, 5.2 and 5.4 (how the state is stored), §§10.4, 10.5 and 18 (what each kind of read says, exact or unknown counts), §12.6 and exports, §13.2 (queue, writing, fence and misses reported apart; the separate 2 s from the barrier's commit stay), §§14.4, 14.5, 16 and 20. Evidence: T04, T112, V-12, U4; I-5, where long redactions are then judged by the 2 s; the target for saves on an idle computer (W-45) stays. New cases: a cut at each step, hidden against absent, rights withdrawn, a retry, a deletion during the opening.

**A very long save (F-A9-31).** Removals go before saves. If they never pause, a very long save has no promised end. The core contains no such promise, and I propose none here.

*What would reopen it:* the first step alone misses 2 s at 10 MiB, or choice 2 in its cheaper form meets it.

## 2. A text with its key, but without its record (F-A11-18)

**Today.** You removed words from a note. Later the instance is lost and an older backup is restored. The log knows of the removal. The core (T04) says that the cleaned note is listed as missing "where no copy of it survives". It does not say what a copy is. A case can be made in which only the sealed text and its key are found, and no record in any copy.

| Choice | What it means for your data |
| --- | --- |
| **1. No: a copy is the confirmed record with its text (recommended)** | Every copy that the restore knows is used, also when record and text lie in different ones and fit together. A text alone is not shown and not called lost; you are told that it was found. **The price:** in this rare case words that exist stay unreadable, and the ordinary rules for old files can remove them |
| 2. Yes: make a new record from the old note's record and the log | UPMS would have to guess who may read the text and which restrictions it had. A wrong guess can show it to a program that must not see it |
| 3. As choice 1, and the log also keeps the record from now on | The case can then hardly arise for later removals. The log keeps more about your notes, and what it keeps, who sees it and what a deletion removes from it must be decided first. A question of its own; not included here |

*Reason:* a key that opens a text does not prove that this text was the confirmed one, nor who may read it.

Old (§12.4, "Restore closure"):
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.

New:
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.
> - **A surviving copy of a redaction's replacement** is its exact committed revision together with a payload verified against that revision and a usable key. The restore takes it from every eligible copy it knows, the archive it has just written included. The two may come from different copies if both fit the history that the restore selected. Later controls apply in log order; barriers and containment govern release. The replacement is never rebuilt from the original.
> - **A payload whose committed revision cannot be verified** is not such a copy, even if its key opens it. It is not served, and no record or right is made up for it. Retention and tombstones apply to it as before.
> - **What the restore reports** keeps four cases apart: record missing; record present, text unavailable; text found, record missing or unverified; deleted. Only an established loss is called lost. Each reader sees of this only what they may read.

Old (§15.1, T04):
> which is listed as missing where no copy of it survives

New:
> which is listed as missing where no copy of it survives (§12.4)

**Changes below (named, not written).** D4 §§14.4 and 5.2 (`restore_record`), T04 as Amendment 6 words it, X12 and U4 together, so that they ask for the same. Cases: the archive just written as the only source; a pair from two copies; a pair that does not fit; an unreadable text; a later barrier; no copy at all. **Amendment 11 is not finished by this answer:** its findings F-A11-14 to -17 and -20 stay open, and so does the planned row W-42.

*What would reopen it:* the case is met in a real restore.

## 3. May a restore wait for you? (F-A11-19)

**Today.** If a whole site is lost, UPMS should run again within four hours. This holds **only with the online replica**, a second machine elsewhere. The pilot has archives alone, and for them the core promises no time. The core does not say whether your answers count in the four hours. No exception for them is stated, so I read it as Codex does: they count.

**One answer is needed in any case.** Before anything is served, the restore must know that it has the newest log. With the replica it asks you whether replication stayed switched on. With archives alone it asks whether you accept a gap (core §12.7). Without this answer nothing opens. After the loss of a site the four hours are then missed, and reported as missed.

| Choice | What it means for your data |
| --- | --- |
| **1. The four hours stay, your answers included. Only a restore from archives may wait for you (recommended)** | The number keeps its plain meaning: four hours without service. **The price:** after the loss of a site the restore does not wait for a further copy of a text. If you answer late, it opens without that text. A copy found later then needs a new restore, until a rule for bringing in a single text exists |
| 2. The four hours count the restore's work, not the time in which only your answer is missing | The restore can wait for you on both paths, and no text is left out because you were late. **You give up the four hours as a limit on the time without service.** It can last for days, and the target still counts as met. The time without service would have to be shown beside it, and only a proven wait for your answer could be left out |
| 3. The restore never asks for a copy | It could leave out a text although you hold a copy and have time to say so |

*Reason:* choice 1 loosens nothing. The pilot loses nothing by it, since it has no replica.

**What the new question of Amendment 11 ("I cannot find a cleaned text. Have you another copy?") may do:**

| | After the loss of a site, with the replica | From archives |
| --- | --- | --- |
| Before it asks | It has tried every copy that it knows | The same |
| While it asks | All other work goes on | The same |
| No answer when all else is ready | It opens without the text and reports it as "not recovered", not as lost and not as your decision | It stays closed and waits, as long as you do |
| It may not | Hold up the opening | Take silence for an answer |

Old (§14.2):
> RTO ≤ 4 h

New:
> RTO ≤ 4 h from the loss of service to minimum service (annex R12), waits for the owner included; a miss is reported as a miss

Old (§12.4):
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.

New:
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.
>
> **Questions to the owner during a restore** are asked as early and as few times as possible, and work that does not depend on the answer goes on. Silence is never an answer. The proof of the latest log position, or the owner's acknowledgement where §12.7 allows it, stays a condition of serving. A question for a further copy of a single text comes only after every usable copy that the restore knows has been used, and it says how a later copy can still be brought in.
> - **A restore from archives** has no time target and may wait for the answer. "Go on without another copy" is always offered and recorded as the owner's decision.
> - **No other restore** waits for it. Without an answer when all else is ready, it opens without the text and reports it as not recovered, neither as lost nor as the owner's decision.

**Changes below (named, not written).** D4 §§5.2, 14.3 and 14.4 (order of the questions; the times of the loss, the start and each question; "unknown" if the time of the loss is not known), 14.5 and 14.6. Evidence X18 and C-14.3-4, T156 and T176: late, missing and invalid answers, a device that does not answer. Amendment 11, Q1: its option 1 becomes possible for archives; for the replica it needs the path above. A larger profile (D2 §13) states its own times.

*What would reopen it:* you want choice 2; an accepted rule for bringing in a single text later.

## 4. What the 60 seconds promise (F-A12-01 to -04, F-B23-01, F-B23-05)

**Today.** Your notes are stored sealed. To use one, UPMS fetches a key and opens the text in memory. The core gives "caches" 60 s. D4 made of it that keys and texts "live at most 60 s". That is not true today: if the database, the disk or the key store hangs, the service waits with the text in hand. Each review found further places, and the last list is a sample. The program's clock also stands still while the computer sleeps.

**What no program can promise:** to erase something while the computer sleeps; to end a process that waits for a dead disk; to be stopped by nothing between looking at the clock and acting. Memory that a program lets go is also not wiped at once, and the computer can write it to its disk. **So presence cannot be promised. Use can, with exceptions.**

| Choice | What you get | What it costs, also for running work |
| --- | --- | --- |
| **1. A limit on use (recommended)** | Each piece of work sets its end before it asks for its first key. After it, nothing old is opened, passed on, stored or put into an answer. The clock runs on during sleep | **Three exceptions:** what is under way when the computer stops may still end late; a finished answer may still leave, also after you withdrew the key; a process that hangs may keep old text for any length of time. A slow save or read is refused or begun anew; the same request saves once. A removal's block stays from its commit. A long restore or upgrade fetches its keys again and again. The serving session stays. Every place where a text is used or passed on must be found and checked |
| 2. Only the caches | Nothing to build | After a hang of an hour an old text can still go into an answer. The contradiction between core and D4 stays |
| 3. Repair place by place | No interruptions where repaired | Nobody can say that the last place is found |
| 4. End for each watched process, which is stopped when it is over | A hanging process usually loses its old text soon. Proven only once its exit is seen; no help while the whole computer sleeps | One hanging request cuts off all others, unanswered. A running save is settled at the new start; a removal is confirmed only after it; the serving session is lost each time; a long restore or upgrade needs an exception. It needs all of choice 1 and a watchman |
| 5. A small process of its own that alone holds keys and texts | A clean border; its end leaves the rest running | The largest rebuild. Copies already passed on live by themselves |

*Reason:* choice 1 is the smallest that is true. What a removal protects does not hang on the 60 s: a removal blocks at once, by comparison in the store (core §9.4). The 60 s serve the case that a key is withdrawn. If you need more than "not used", for example because others can touch the computer, choice 5 is the one to look at.

**A new start of the service for this?** Choice 1 does not need it, so the core gets no sentence about it. If D4 wants it later, the conditions of F-A12-03 apply.

Old (§14.2):
> ≤ 60 s TTL plus barrier invalidation before any new release

New:
> No use later than 60 s after the first request for a key, sleep and stops included (rule below the table); plus barrier invalidation before any new release

Old (§14.2):
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).

New:
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).
>
> **The 60 s limit use, not presence.** Before a piece of work first requests or makes a key to stored content, it sets an end at most 60 s ahead; every copy and everything made from it inherits the earliest end. The end is checked before each use, hand-over and commit, before an answer counts as complete, and again after every wait. What is overdue is refused or discarded; only a new attempt that opens everything anew gets a new end. The clock also runs during sleep and stops; if it cannot be read, the end has come. **Exceptions:** an act already begun when the computer, the process or a device stops may finish late; an answer completely assembled in time may still leave under current rights and barriers (§§8.2, 9.4); a process that hangs may keep old content in memory for any length of time, unused. The key of one archive and the recovery key count for their run. Stricter D4 rules stay.

Old (§15.1, end of T179):
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |

New:
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |
> | T180 | Use after 60 s. Hold the database, the payload store and the KMS in turn while a read, a save, a redaction and a worker step have a key or a text open; stop a process and suspend the computer for longer than 60 s: afterwards nothing overdue is used, handed on, committed or put into an answer; the caller learns what expired and what is committed; a new attempt has at most one effect. An answer assembled in time may leave, and is refused after a barrier. Acts begun before a stop are recorded, not failed |

**Changes below (named, not written).** D4 §§3.2, 5.4, 9.6 ("live at most 60 s"), 13.2, 14 to 16 and reading R-14: the list of all places with their owners; when a cache lets go; sealed results; temporary files; what is outside the clock (a recipient, work already handed to the system). The stricter worker rule of Amendment 4 stays. The profile's rules for the computer. Evidence S-7 and ENC-1; the separate proofs of F-A12-04 and F-D3-14, instead of the planned W-60. The annex's "at most 60 s" (R11) points to §14.2 and takes its new meaning. F-A12-01 to -04, F-B23-01 and -05 stay open until the places are shown to hold.

*What would reopen it:* a need to protect the memory itself; a place that cannot be checked; a key store on another machine.

## 5. What may a hidden record change in an answer? (F-B28-01, F-B28-02)

You can mark a record so that an agent may not read it. "Hidden" means this here. Two things still show through.

**Today.**

- **(a) The count.** The overview is brought up to date in the background. If that lags, a read adds the missing changes itself, up to 1,000. Beyond that the answer is called "stale". Hidden changes count too. In a test with a small limit, one hidden record made the answer stale. So an agent can see that something happened that it may not know of.
- **(b) The close.** An agent sees the open obligation "send the report". You close it with a hidden record. The line vanishes from the agent's overview, and if it asks for that record it is told "not found", although it may read it. It is not told that the obligation is closed.

**Is this a contradiction? Yes: SERIOUS CHALLENGE.**

- (a) D1 F-46.2 says: "Hidden records are never counted". Core §§10.5.3 and 14.2 and D4 §11.3 count every commit, and the count sets a mark that the reader sees. For checkpoints it also contradicts Amendment 10: a hidden one "changes nothing in the answer".
- (b) The core contradicts itself. It applies every close (§10.5.3, OV1), and withholds a line made from something that the reader may not read (OV2). Together a readable record vanishes, and that tells of the hidden one, which AC1, F3 and §10.3 forbid. D1 F-46.2 speaks by its letter of coverage and counts, and Amendment 10 of checkpoints. So (b) goes against their purpose, not their letter.

D1 stays as it is; the core and D4 have to follow it.

| Choice | What an agent can learn | What it may wrongly believe | Work for each read |
| --- | --- | --- | --- |
| **1. A hidden record changes nothing, and every such answer says that something newer may exist (recommended)** | Nothing, except through time and load: with very many hidden changes a read can run out of time and be called stale | **That an obligation is open which you closed in private.** It can remind you of it, or do the work again. If agents shall know, close it without the mark | More than today: each change in the gap must be judged for this reader. **Not measured** |
| 2. As now, stated as an exception, as you accepted for hidden keys (D-205) | That something hidden happened, and roughly when | That the obligation never existed, or was deleted | As now. D1 would have to change |
| 3. Show "closed, details not readable" | That a hidden record exists, what it did and to which record | Nothing about the status | (b) as now; (a) is not solved. D1 and the core's access rules would have to change |
| 4. Refuse a close that is more hidden than its record | Nothing new from (b) | Nothing, for later closes | As now; (a) and older closes are not solved. You can no longer close in private |

*Reason:* one rule answers (a) and (b), and it is the one that you chose for checkpoints (D-221): first what the reader may read, then counting and status. The fixed sentence is made like D1's for objections (F-7a): it hangs only on what the reader may access, so it tells nothing.

**How the work stays bounded without telling anything.** The program shall judge a change by its stored labels (area, marks) and open no text for that. It counts only what changes this reader's view, and stops after 1,000. The 200 ms hold for everything together. If they end first, the answer is stale, as on any slow computer, and says neither how much was left nor why. **What remains:** with very many hidden changes while the background work stands still, this can happen more often. I count that to the limit on time and load that the core already states (§§10.1, 14.3); Codex should test this reading. Dropping the 1,000 would be simpler still, but the mark would then hang on the speed of the computer alone.

**Limits.** An agent that tries to close such a record itself is refused, as I read the program, and can then guess. The new text allows this with one human user, as for hidden keys. Deletions, corrections and other restrictions still act for everyone.

Old (§10.5.3):
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark,

New:
> A hub read applies the same deterministic projection function to every canonical commit beyond the hub's projection watermark that can change what this reader is shown (§10.5.5),

Old (§14.2):
> ≤ 1,000 commits and 200 ms per read, including a whole L0 assembly; beyond it, affected lines are marked stale and partial

New:
> ≤ 1,000 commits that change what the reader is shown, and 200 ms for all work of a read, including a whole L0 assembly; beyond either, affected lines are marked stale and partial, and the answer tells nothing of commits that the reader may not read

Old (§10.5.5):
> Areas the reader cannot read are not mentioned, not even as counts.

New:
> Areas the reader cannot read are not mentioned, not even as counts.
>
> **A hidden record changes nothing.** An overview, a context answer or a read of a coordination record is computed from the records that its reader may read: rights apply before anything is counted and before a status is derived. A close, a superseding record or a newer checkpoint that the reader may not read changes no line, status, count, mark or warning. "Current" and "recorded state" in §10.5, OV1 and OV3 mean this. Barriers, suppression, restriction tags, changed rights and a record's own archive state act for every reader as before. Every such answer to a reader whose access could miss something says once that newer checkpoints or status changes may exist that they cannot read; this depends on access and configuration alone, never on whether one exists. A refused write may still show that a record was changed; this is accepted only while a slice has one human user (as §5.4).

Old (§15.1, T56):
> affected lines are marked stale and partial, and no current token is returned |

New:
> affected lines are marked stale and partial, and no current token is returned. The same read with and without hidden commits in the gap, more than the budget's number among them, and with a hidden close of a readable obligation: the same lines, statuses, counts and marks unless the time ends, and the readable record can still be opened |

**Changes below (named, not written).** D4 §§11.1 to 11.3 (what counts; a hidden close is no source of this reader's line; where the sentence stands), §12.1 (status for a reader), §12.2 with Amendment 10: its line on checkpoints and the new sentence become one, so that a page has only one. Whether that fits a full page is not measured. D4 may also tell the one who closes that some readers will not see it. Evidence T46, T56, OVL-1, W-47 (all pages, marks and follow-up calls, in overview and context), C-11.3-1 and -2; the time of a read with many hidden commits is measured and reported before the code is accepted.

*What would reopen it:* several people in one area; a measurement in which hidden changes alone often use up the 200 ms; harm from an obligation wrongly held open.

## What is kept, for whom

**Scientific record: none material,** because these are rules for storage, recovery and access. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes. What the product keeps and shows:

| Question | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | The state "saved, waiting to open", its age and reason | You or an agent that may read the note: "Did my removal take effect, and where is the cleaned note?" | Yes (core §17.2) |
| 2 | The four cases of the restore report | You, after a restore: "What is gone, and what is only not usable?" | Goes with the question |
| 3 | Time without service, questions and answers, texts not recovered | You: "How long was I without the memory, and why?" | Goes with the question |
| 4 | What expired and what is committed, told to the caller | An agent: "Must I send this again?" | Goes with the question |
| 5 | One fixed sentence | An agent: "Can I rely on this status?" | Goes with the question |

"Goes with the question" means: it binds only if you say yes to that question. Codex's review cannot accept it for you.

## Limits

- Written from the texts, the reports and a reading of parts of the code. I ran no product test and measured nothing. All numbers are from reports, on made-up texts and a busy computer.
- Nothing is built. Every question needs new code.
- The 2 s, the 60 s, the four hours, the 1,000 commits and the 200 ms are the core's numbers (initial defaults); no new number is set here. From when the 2 s and the four hours count is my proposal.

## Change map: draft 1 to draft 2

| Finding | Taken? | Where, or why not |
| --- | --- | --- |
| F-D3-01 | Yes, joined with -03 | §12.5, first point of the list. "Exact counts or unknown" and the limit on examples go to D4 |
| F-D3-02 | Yes | §12.5, the commit and the last point but one. That the original is then purged on its normal schedule stands in §12.4 already |
| F-D3-03 | Mostly | §12.5, points 2 and 3. **Not repeated:** the unfinished fence (§9.4), the retry (§4.3), index work (§9.1) and the unproven interval (§12.7) are in the core. "Opening adds no entry to the log" goes to D4 |
| F-D3-04 | Yes | The row of §14.2. The parts reported, I-5 and the save target are named below question 1 |
| F-D3-05 | In part | The weaker promise is in the first table and in §12.5. "One stored mark" is withdrawn. **Not taken: edits of the other core sections and annex R5, R12, R13.** I read them. They already demand eligibility on every path, a consistent cut and stated gaps, and no sentence in them becomes false. D4 and evidence follow as named |
| F-D3-06 | Yes, limited | §12.4, first point. Limited to the replacement of a redaction, which is what was asked; other records keep their present rules |
| F-D3-07 | Yes | §12.4, second and third points. "Stays until the owner decides" is withdrawn |
| F-D3-08 | Yes | The log stays as it is; choice 3 is a separate question; one common oracle is named |
| F-D3-09 | Yes | The smaller choice is now the recommendation; what the looser one gives up stands beside it |
| F-D3-10 | In part | The four hours run from the loss of service to minimum service. The rules for subtracting a wait are needed only for choice 2 and are not written |
| F-D3-11 | Yes | §12.4, "Questions to the owner". Codex's sentence covers the owner's own "go on"; the path without an answer is new here |
| F-D3-12 | Yes, shortened | The rule below the table of §14.2 |
| F-D3-13 | In D4 | The list of places is D4's work; the core names the kinds of act. The two keys that count for a run are named |
| F-D3-14 | Yes | Choices of question 4; T180 is one short row, and the separate proofs go to the evidence |
| F-D3-15 | Yes | Numbers of P17 as measured |
| F-D3-16 | Yes | Choice 2 of question 1; "not measured" stands in the table; the 10,000 parts and the "some 20 s" are withdrawn |
| F-D3-17 | Yes | The column "Its price" and the choices of questions 3 and 4 |
| F-D3-18 | Yes | The names of the states |
| F-B28-01, -02 | Yes | Question 5 |
| Draft 1, question 4: "Ending a process" | Withdrawn | The recommendation does not need it |

## Sources

| Text | SHA-256 |
| --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_1_2026-12-25.md` | `abd2bad793b8335ecbf172c7e56f78061323e71f8006935aa52cb4a35134541b` |
| `UPMS_Core_6_34_Amendment_Sol_Review_1_2026-12-25.md` | `8c77b9971abc2c6008ac9e05433a7b2c716faa68b68845369f9798df99a6e3b7` |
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
