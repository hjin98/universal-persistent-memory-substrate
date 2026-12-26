# Core 6.34 · Amendment, draft 1: four questions

25 December 2026 · SSDP 7.2.1 · D3 (architecture) · Written by Claude (AI, Opus 5.6) · **PROPOSED: not reviewed, not ratified, not built.** An author cannot accept its own text: Codex reviews it, then you decide.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§12.4, 12.5, 14.2 and 15.1 |

The core is in force by D-208, and this hash is the one of that record. The file is not edited. "Old" is the exact text, found once in the file. Each question can be answered alone. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said.

| No. | Question | Recommended |
| --- | --- | --- |
| 1 | You remove words from a very long note. May the old text be blocked before the cleaned one can be read? | Yes, if the cleaned text is saved in the same step as the block |
| 2 | A restore finds a text with its key, but no record of it. Does the text count as saved? | No. It is reported as "text found, record missing", never as lost |
| 3 | May a restore wait for you, although it should take at most four hours? | Yes. The four hours count its work, not the wait for your answer |
| 4 | What does "60 seconds" promise for keys and opened texts? | After 60 s nothing old is used any more. It does not promise that the memory is empty |

A "record" is what UPMS stores about a text: where it belongs, who may read it, where it comes from. A "removal" is any request that blocks something: a deletion, a correction, words taken out. A "part" is a piece of a note in one language; a long mixed note has very many.

**SERIOUS CHALLENGES, both to the core:**

- **§14.2, the row "Plaintext and key caches"** (question 4). I confirm Codex's F-A12-01. The row does not say whether it limits use or presence, nor what holds while the computer sleeps. Read as a limit on presence, no program can meet it. D4 §9.6 reads it so ("live at most 60 s").
- **§12.5 together with §14.2** (question 1), raised by the reports P17 and P20 and by Codex's review of P17. One step for block and cleaned note, and 2 s for the block, do not go together for very long notes in any form measured so far.

Until you decide, nothing here is claimed as met.

## 1. Removing words from a very long note (D-221, question 5)

**Today.** The program writes the cleaned note with all its parts. Then, in the same step, it blocks the old one. Until that step ends, the old words can be read, and every other removal waits.

| Parts of the note | 12,000 | 182,909 (10 MiB) |
| --- | --- | --- |
| Time until the block | 1.7 to 2.0 s | 21.9 s |

(Report P17; made-up texts, a busy computer.) **It is not the text that takes long, but the records of its parts.** Writing them earlier does not help: that alone took 20 to 22 s, and the old words stay readable meanwhile (report P20).

| Choice | What it means for your data |
| --- | --- |
| **1. Block the old note and save the cleaned text in one step; open the cleaned note when its parts are written (recommended)** | The old words go sooner. **The price:** for a while you can read neither. For the longest notes expect about the time of today, some 20 s, or more. The note says that the cleaned text is saved and not yet open. Needs one more stored state, new code and tests |
| 2. As now (no change) | You always see one of the two. The old words of a very long note stay readable for some seconds, and other removals wait behind it. The target of 2 s stays missed there, and is reported |
| 3. Block at once and write the cleaned text afterwards | The fastest block. But in between the words you wanted to keep stand only in the blocked note. If the writing fails, something true is hidden and nothing safe stands in its place. The old text could not be erased until then |

*Reason:* choice 1 blocks early and never without a saved replacement. That is the difference to choice 3. Short notes can stay as they are, in one step.

**What happens in between, with choice 1:**

| | |
| --- | --- |
| You or an agent read the note | "The cleaned text is saved and not yet open." A search says that this note was not looked at. It never says "nothing found" because of it |
| The first step fails | Nothing is blocked and nothing is confirmed. The old note stands, and a request that is already in the log is settled as today |
| The writing of the parts fails, or the service ends | The old words stay blocked. The cleaned text is safe. The work goes on by itself, also after a new start. If it keeps failing, the note stays closed, and the status shows it with its age |
| Does the block hide something true? | Yes, for that time: the words you kept cannot be read. It is said openly and nothing is lost |
| The recovery log | As today: the removal and its outcome. Opening restricts nothing, so it gets no entry |
| A backup made in between | It holds the saved text and its state. After a restore the opening goes on |
| A backup made before the removal | As today: the old words never return; the cleaned text comes from another copy or is listed as missing (question 2) |
| You delete the cleaned note in between | The deletion counts at once, and the opening ends |

Old (§12.5):
> Publishing the replacement and applying the original revision's deletion barrier happen atomically; no acknowledgement occurs until both are durable and the release fence is complete.

New:
> Saving the complete replacement text and applying the original revision's deletion barrier happen atomically; no acknowledgement occurs until both are durable and the release fence is complete. That commit holds all of the replacement that cannot be derived later without the original's text: its identity, retained bytes, position mapping, ancestry, owner, home scope and restriction tags. The barrier never commits without it. If it cannot commit, the original stays in force and the request is not acknowledged. The acknowledgement does not wait for the opening below, and says when one is outstanding.
>
> **Opening a long replacement.** Where the records of its spans would delay that commit past its target (§14.2), they may follow in later, bounded commits. Until they are complete the replacement is **saved, not yet open**:
> - Nothing of it is served, exported or derived from. A reader entitled to it is told this state, and coverage counts it as not evaluated, never as absent. The original stays blocked.
> - One last commit checks that the spans cover the retained bytes and that no barrier stands against it, and opens the whole replacement at once, under the rights and restrictions then in force.
> - The work needs no repeated request, no model and no text of the original. The purge of the original's text does not wait for it; the content-free span metadata that it needs is kept until it ends.
> - Each of these commits lets a waiting barrier go first. A barrier on the replacement applies in this state too; a deletion ends the opening.
> - After an interruption, or a restore whose cut holds the first commit, opening goes on from the saved text, within any containment in force. While it fails, the replacement stays closed, and its state and age are reported. The original's barrier is never lifted for it.

Old (§14.2):
> Target ≤ 2 s; no success while the fence is unfinished

New:
> Target ≤ 2 s from the arrival of the request, the wait for its turn included (for a scheduled deletion from the start of its execution); a miss is reported; no success while the fence is unfinished

Old (§15.1, T04):
> crash between staging and commit, purge the original, restore an old backup

New:
> crash between staging and commit, and for a long text also between that commit and its opening, purge the original, restore an old backup and one made before the opening

Old (§15.1, T04):
> removed spans and old UPMS-derived representations never return.

New:
> removed spans and old UPMS-derived representations never return. A replacement that is saved and not yet open is served by no route and reported as such, and it opens complete.

**Changes below (named, not written).** D4 §12.5 (the state, and from what size: **initial default** more than 10,000 parts, proposed by P17 and P20), §5.1 or §5.2 (one stored mark, so one step of the database schema and a row in the table of §5.4), §§10.4, 10.5 and 18 (what an answer says), §13.2 (the 2 s count from the request; in D4 this is so far a "proposed reading"), §§14.4, 14.5 and 20. Evidence: T04, V-12, T112, I-5 and new rows with a cut at each step.

**Not known.** Nobody has measured the first step alone at 10 MiB. It reads, cuts, seals and stores the text, so it can still miss 2 s. It is measured before the code is accepted.

**And a very long save? (F-A9-31)** Removals go before saves. If they never pause, a very long save has no promised end. The core contains no such promise, and I propose none. A promise for both would need two things: every step under the lock is short, and a waiting save gets a turn after a fixed number of removals. For saves the first would change that a saved note can be read at once (core §9.5). That is a question of its own.

*What would reopen it:* the first step alone misses 2 s at 10 MiB; a way of reading that cannot tell "not yet open" from "not there".

## 2. A text with its key, but without its record (F-A11-18)

**Today.** You removed words from a note. Later the instance is lost and an older backup is restored. The recovery log knows of the removal. The core (T04) says: the cleaned note is listed as missing "where no copy of it survives". It does not say what a copy is. A case can be made in which only the sealed text and its key are found, and in no copy the record. Does that count?

| Choice | What it means for your data |
| --- | --- |
| **1. No: a copy is the record and the text (recommended)** | The two may come from different backups. A text alone is not shown again and not called lost. You are told that it was found, and it stays where it is until you decide. **The price:** in this rare case words that exist physically stay unreadable |
| 2. Yes: make a new record for it from the old note's record and the log | Works only if the old note's record is in the backup. UPMS would have to guess what it cannot check: who may read it, which restrictions it had. A wrong guess can show a text to a program that must not see it. A large mechanism for a rare case; for the same reason you decided against rebuilding the text (D-205, A3) |
| 3. As choice 1, and from now on the log also keeps the record, without any text | The case can then hardly arise for later removals. The log grows, for a very long note by one line for each part. Possible later: the words below already allow it |

*Reason:* a key that opens the text shows for which record it was once written. It does not show that this text was the confirmed one, nor who may read it.

Old (§12.4, "Restore closure"):
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete.

New:
> Dissent is therefore never lost silently; dissent whose context was lost is shown with what is missing, not as complete. **A surviving copy** of a record that has a payload is its committed record together with that payload. They may come from different copies of this instance whose histories agree; the record may also come from the log. A payload without its committed record is not a surviving copy, even if its key opens it: nothing then establishes its scope, owner, sources and restrictions, or that it is what was committed. It is not served, and no record is made up for it. The restore lists the record as missing and says beside it that a text was found without a record; it does not call that text lost. Unless a tombstone covers it, it stays where it was found until the owner decides about it.

Old (§15.1, T04):
> which is listed as missing where no copy of it survives

New:
> which is listed as missing where no copy of it survives (its committed record with its payload, §12.4)

**Changes below (named, not written).** Amendment 11 can go on from draft 3, whose rule on the record this confirms. D4 §14.4 step 3 (the list of what is missing gets the remark). Evidence X12: its words "where a copy of its payload survives" become record and payload; U4 of Amendment 8 and the planned W-42 (i) follow.

*What would reopen it:* the case is met in a real restore; a log that keeps the record (choice 3).

## 3. May a restore wait for you? (F-A11-19)

**Today.** If a whole site is lost, UPMS should run again within four hours. This holds **only with the online replica**, a second machine elsewhere. The pilot is set up for archives alone, and for them the core promises no time. The core does not say when the four hours begin and end, nor whether your answers count.

**You are needed in any case.** Before anything is served, the restore must know that it has the newest log. For that it asks you whether the replica stayed switched on, or, if this cannot be shown, whether you accept a gap (core §12.7, D4 §14.4). So no restore of this kind ends without you. The new question of Amendment 11 ("I cannot find a cleaned text. Have you another copy?") is one more.

| Choice | What it means for your data |
| --- | --- |
| **1. Yes. The four hours count the restore's work, not the time in which only your answer is missing (recommended)** | The number says something that UPMS can keep. Your waiting time and the whole time without service are shown beside it. **The price:** if you answer late, you are without the memory for more than four hours, and the target still counts as met |
| 2. No. Your answer counts too; if it does not come, the restore opens without that text | Service is not held up by one text. But you must answer the question about the log anyway, so this gains little. It also needs a new way to bring a text in later, with its own checks |
| 3. No. The restore never asks for a text | It could list a text as missing although a copy exists. That contradicts T04 |

*Reason:* a program cannot promise when a person answers. It can promise to ask early, to ask everything together, and to work on meanwhile. For the question about a single text you can always say "go on without it".

This loosens a target in force as Codex reads it (its review counts your answers in). It is your decision, not a mere clarification.

Old (§14.2):
> RTO ≤ 4 h

New:
> RTO ≤ 4 h from the start of the restore to minimum service (annex R12), not counting time in which the restore can only wait for an answer of the owner; that time and the whole time without service are reported beside it (§12.4)

Old (§12.4):
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.

New:
> Tombstones outlive every backup or export that could reintroduce the target; identity reuse is forbidden.
>
> **Questions to the owner during a restore.** A restore asks only what this manual or an accepted rule below it leaves to the owner. It asks as early as it can, puts its questions together, and goes on with all work that does not depend on the answers. Only when no such work is left does it count as waiting. Silence, unreadable input or the end of the input is never an answer, and nothing is served while a question on the latest log position is open. A question about a copy of a single text always offers "go on without it": the text is then listed as not recovered by the owner's decision, not as lost, and every other rule of the restore stays. The restore record states the working time, the waiting time and the questions that caused it.

**Changes below (named, not written).** D4 §14.3 (the row on the loss of a site), §14.4 (order of the questions; "go on without it"), §5.2 (`restore_record`). Evidence X18 and C-14.3-4: working time against the four hours, waiting apart, with a late and with a missing answer. Amendment 11, Q1: its option 1 becomes possible. D2 §13 (proposed values for a larger profile, not binding) says "Within the RTO" and would take over the new meaning; no word of D2 changes.

**Limit.** A text left out in this way can come back only through a new restore, until D4 has a rule for bringing it in later. The restore says this before you choose.

*What would reopen it:* you switch the online replica on and need a time that holds without you; a restore that measures more than four hours of its own work.

## 4. What the 60 seconds promise (F-A12-01 to -04, F-B23-01, F-B23-05)

**Today.** Your notes are stored sealed. To use one, UPMS fetches a key and opens the text in memory. The core gives "caches" 60 s. D4 made of it that keys and texts "live at most 60 s". That is not true today: if the database, the disk or the key store hangs, the service waits with the text in hand. Five reviews each found further places. The last list is a sample, not complete (F-B26-04). As the code is written, its clock also stands still while the computer sleeps.

**What no program can promise:**

- **Sleep or stop.** While nothing runs, nothing can be erased. The text stays in the sleeping memory.
- **A disk that does not answer.** Even a killed process can stay, with its memory, until the device answers. (General knowledge of Linux; not tried here.)
- **The last moment.** A program looks at the clock and then acts. If the computer falls asleep exactly in between, that act happens after waking.
- **Traces.** Memory that a program lets go is not wiped at once. If the computer swaps or hibernates, memory goes to its disk.

So presence cannot be promised. **Use can:** who uses a text is running, and can look at the clock first. No watchman is needed for that.

| Choice | What you get | What it costs |
| --- | --- | --- |
| **1. A limit on use, with one end for each piece of work (recommended)** | Each request sets its end before it asks for its first key. After it, nothing old is opened, passed on, stored or put into an answer. This is checked at a few exits, not at every place where something may hang. The clock runs on during sleep | A text can stay in memory for longer while something hangs. It is not used. Needs new code at the exits |
| 2. Say only that the 60 s are for the caches | Nothing to build | After a hang of an hour an old text could still go into an answer, also after you withdrew the key |
| 3. Repair place by place | No interruptions | Nobody can say that the last place is found |
| 4. One end for each watched process, set before anything is opened; the process is ended when it is over | Presence is shorter in most cases, not in the four above | One hanging request cuts off all. And because `upmsd` always works for somebody, one end for the whole process would come every minute; it would need one end for each request, as in choice 1, and the watchman as well |
| 5. A small process of its own that alone holds keys and texts | A clean border; ending it leaves the rest running | The largest rebuild: search, rendering, language and extraction would move there, and every text passes between processes. The four limits stay |

**What each does to work that is running:**

| | A save | A removal | A restore | An upgrade | The serving session (D4 §5.4) |
| --- | --- | --- | --- | --- | --- |
| **1. Use** | If overdue, refused or begun anew. The same ID saves once | The block stays from its commit. Later steps fetch the key anew | Each step fetches its keys anew; the run is not cut | Not touched | Not touched |
| 2. Caches only | Goes on after the hang | As 1 | Goes on | Not touched | Not touched |
| 3. Place by place | Goes on where repaired | As 1 | Its places are not searched yet | Not searched | Not touched |
| 4. End the process | Cut without an answer, those of others too; the log decides an open entry at the new start | The block stays; the answer comes only after the new start, when its fence is clear. That case still fails now and then (F-B23-10, F-B26-08) | Would need an exception, or a long one never ends | The new start must wait for it | Lost each time; the new start must pass every check again |
| 5. Small process | Only its step with the text is cut | As 1; the exit of the small process proves quickly that keys are gone | Needs the small process too | Not touched, but for the check of the archive | Stays |

*Reason:* choice 1 is the smallest that is true. What a removal protects does not hang on the 60 s: a removal blocks at once and by comparison in the store, not by a clock (core §9.4). The 60 s serve the case that a key is withdrawn. For that, "not used any more" is what counts. D4's accepted reading R-14 already speaks of use, and lets a segment that is searched often be opened again every minute.

**May UPMS end and restart itself for this?** The new text allows it to D4 and does not demand it. Then the conditions stand below, so that a later step needs no new core.

Old (§14.2):
> ≤ 60 s TTL plus barrier invalidation before any new release

New:
> Use ends ≤ 60 s after the key was requested, sleep and stops of the computer included; presence in memory is not limited (rule below the table); plus barrier invalidation before any new release

Old (§14.2):
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).

New:
> Retention controllers, deadlines and the planned narrative and adapter lifetime rows of candidate 5 are removed (change history A.3).
>
> **The 60 s for keys and opened content limit use, not presence.**
> - **What counts.** Every key that opens stored content or a representation derived from it, everything opened with it, and every copy of both and text made from them, in every UPMS process. A request or worker attempt sets its end before it asks for its first such key, at most 60 s ahead. All that it opens, makes or takes over has this end, or the earlier one that a copy taken from a cache already has. Only a new unwrap gives a new end, and only to what it opens anew. A key that UPMS makes counts from its making.
> - **What ends.** From its end on, a key opens nothing, and neither a copy nor anything made from it is handed to another process, stored, published or made part of a response. What was computed with it meanwhile is discarded. The work lets it go and is refused or begins anew; what is already committed stays and is reported as committed. A cache lets a copy go at its end. The clock runs while the computer sleeps and while a process is stopped. If it cannot be read, the end has come.
> - **What does not count.** A response completely assembled before the end: barriers, current rights and the release fence decide about it (§§8.2, 9.4). A result that was sealed before the end, or that holds no readable content, such as keyed index entries. Text that a caller sends, during its request. Keys that open no stored content. The content key of one archive and the recovery key given for one run: they end with that run.
> - **What is not promised.** If the computer, the process or a device stops between the check and the act, each act already begun can come late. While nothing runs, or a device does not answer, a copy can stay in memory for longer, unused. Memory that was let go is not shown to be erased; swap and hibernation belong to the host.
> - **Ending a process.** D4 may end a process that holds something overdue; nothing here demands it. It is then a process failure under the row "Recovery". Its exit is confirmed; it starts only through ordinary admission, and not while an owner's stop, a restore or an upgrade holds it back; a barrier stays in force and is not acknowledged until its fence is shown to be clear. A stricter D4 rule for workers stays.

Old (§15.1, end of T179):
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |

New:
> A crash runs no shutdown archive, and the next start runs the missed scheduled archive |
> | T180 | Use after 60 s. Hold the database, the payload store and the KMS in turn while a read, a save, a redaction and a worker step have a key or a text open; stop a process for longer than 60 s; suspend the computer: afterwards no overdue key opens anything, and nothing overdue is handed on, stored, published or put into a response; the same request then succeeds with a fresh key and has one effect; a response assembled in time is released, and refused after a barrier. An act begun before a stop may end after it, and the test records it |

**Changes below (named, not written).** D4 §9.6 ("live at most 60 s"), §§3.2 and 15, reading R-14 (count from the request for the key; the clock; the exits). The worker rule of Amendment 4 stays, with the same clock. Evidence S-7 ("live"), ENC-1, and a new row instead of the planned W-60, with the separate proofs that F-A12-04 asks for. The open sentence of I-188 ("the 60 s count while the system runs `upmsd`") falls. The repairs made so far stay as good practice; the places still open are no longer a breach by themselves.

**Depends on work under way.** What an answer says about a change that is already in the log or committed when it is refused is worked on in P37R2 and not decided here. The new text needs only that it is told truthfully.

**Findings.** F-A12-01: taken in; the guarantee is stated with its gap. F-A12-02: the end is set before the first key, and copies inherit the earliest one. A watchman outside the process is needed for presence, not for use. F-A12-03: its conditions stand under "Ending a process". F-A12-04: goes to the evidence. F-B23-05: its challenge is right; the clock does not stop. F-B23-01 and -05 stay open until the exits are built.

*What would reopen it:* a need to protect the memory itself, for example a computer that others can touch; an exit that cannot be checked; a key store on another machine, where withdrawing a key becomes ordinary.

## What is kept, for whom

**Scientific record: none material,** because these are rules for storage and recovery. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes. What the product keeps and shows:

| Question | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | The state "saved, not yet open" and its age. Erased as before: the old text | You or an agent: "Did my removal take effect, and where is the cleaned note?" | Yes (core §17.2) |
| 2 | The remark "text found, record missing" | You, after a restore: "What is gone, and what is only not usable?" | Goes with the question |
| 3 | Working time, waiting time, questions | You: "How long was I without the memory, and why?" | Goes with the question |
| 4 | None new | — | — |

"Goes with the question" means: it binds only if you say yes to that question. Codex's review cannot accept it for you.

## Limits

- Written from the texts, the reports and a reading of parts of the code. I ran no test and measured nothing. All numbers are from reports, on made-up texts and a busy computer.
- Nothing is built. Every question needs new code, question 2 only a little.
- **Initial defaults** are marked. The 2 s, the 60 s and the four hours are the core's numbers; only their meaning is stated.

## Sources

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
| `UPMS_D4_0_85_Amendment_11_Draft_3_2026-12-25.md` | `2be2f9fbae2265db8884b88a3c002d4abeb7a459a85a105108b0e1c7aff2a799` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_3_2026-12-25.md` | `89002f9f531db1bdf5e8b047fe6daf647caeab0038c39422b3296e7fc05025d0` |
| `UPMS_D4_0_85_Amendment_12_Draft_1_2026-12-25.md` | `c244aba2dba3d6ac42a745bec5ff0a81af1a8dac6efee21540f6a7fd47a180fd` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
| `UPMS_Increment_16c_Boost_P17_Sol_Review_2026-12-25.md` | `13c3c9815459d1ff65e859df35895ed85206e07725afd918e8e7fcc789b64781` |
| `UPMS_Increment_16c_Boost_P20_Report_2026-12-25.md` | `f938445e6b9659e8aca53e22e66ac07b92b3b1c03d10bfe3d4006cc02ea8f9e1` |
| `UPMS_Increment_16c_Boost_P37_Sol_Review_2026-12-25.md` | `b27f2bd91d26c092929592b5d6d83683be1795edf58e05189371f8f969020eff` |
| `UPMS_Increment_16c_Boost_P37R_Report_2026-12-25.md` | `9c532b71515b9746400b00caba2ce5f3ebdfc461ebc9da74a9d08f25bd015188` |
| `UPMS_Increment_16c_Boost_P37R_Sol_Review_2026-12-25.md` | `97e4d0c7bfbbb8d09741a9369a7d2a6768fe0cf016e7213e1e2a17b67fc01c5b` |
