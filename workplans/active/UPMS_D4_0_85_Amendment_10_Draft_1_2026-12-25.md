# D4 0.85 · Amendment 10, draft 1: questions for the owner

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not reviewed, not ratified.** It needs an outside review and the owner's answers. The corrections, which need no choice, are in `UPMS_D4_0_85_Amendment_9_Draft_3_2026-12-25.md`. Neither file needs the other.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 11.1, 13.2, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | I-5; new rows W-45 to W-54 in §4.10 |

Both are in force by D-209, with Amendments 1 to 6 and 8. No file is edited. "Old" is the exact text, found once in the named file. Each question can be answered alone. The wording is that of the recommendation.

## The questions in short

| No. | Question | Recommended |
| --- | --- | --- |
| 1 | How long may saving a note take when the memory is large? | At most 2 s, up to 100,000 records |
| 2 | Shall short Chinese notes be found by an exact search? | Yes, with the Chinese rules |
| 3 | An agent may not read the newest checkpoint of a task. What does it see? | The one before it, with a warning |
| 4 | "Changes since the last checkpoint": whose checkpoint? | Your last one, from any session, and named |
| 5 | Who sees changed rights of agent sessions? | You see all, an agent its own |
| 6 | What stands where earlier changes were not counted? | "not counted" instead of 0 |
| 7 | Does the readable text of the overview carry key, time and change? | Yes |
| 8 | Shall `upms status` show how full the memory is? | Yes |
| 9 | Shall it show work that stands still? | Yes |
| 10 | Shall it show a worker that keeps ending itself? | Yes |
| 11 | Removing words from a very long note: block the old text first? | Have a draft for the core written; until then as now |
| 12 | May a save that has waited 60 s go before a removal? | Decide it in the same draft; until then no |

A "record" here is one saved version of a note or message. An "agent" is a program such as Codex that uses the memory for you.

## 1. How long may saving a note take? (B3)

**Today.** Saving gets a little slower as the memory grows, because the program adds up how much space is used. With 100,000 records a small save took about 0.6 s in all; the adding took about 15 ms of it. The rules allow this growth (annex R13). They give no limit in seconds.

| Choice | What it means for your data |
| --- | --- |
| **1. At most 2 s, up to 100,000 records (recommended)** | Nothing stored changes. A later version that saves more slowly fails its test |
| 2. No limit, only measured | Nothing changes. Saving could become slow without a failed test |
| 3. No growth at all | The program keeps a running total for each area. A wrong total could refuse notes or let an area grow past its limit without a sign |

*Reason:* 100,000 records is the size this product is made for, and there is room up to 2 s. The 2 s are new here; no earlier decision gives them for saving.

No sentence of D4 changes. Evidence §4.10 adds:

> | W-45 | annex R13 | What a save does before it is acknowledged | On the qualified host, with no other work in UPMS: 20 direct entries, 20 notes and 20 corrections each of 1 KiB and of 100 KiB, in a store with 100 and in one with 100,000 records. Trace everything from the request to the acknowledgement: statements, rows and bytes read and written, jobs started. No index segment, summary, extraction, merge or embedding is started or written. No payload of another record is read. The sum of used space reads at most one row for each stored payload; every other row and byte count is at most 1.2 times that of the small store. Each save is acknowledged within 2 s. Mutants: a save that builds an index segment; one that starts a merge; one that reads every payload in one statement |

The sizes, the 20 and the 1.2 are proposals. The time a deletion's preview takes is not part of this question.

## 2. Short Chinese notes (B4)

**Today.** Some words, such as "部署", are written alike in simplified and traditional Chinese. The program then cannot tell which it is and does not use its Chinese rules. An exact search for this two-character word misses the note. The answer says that a part was skipped. The index of such text can also become very large: one record of 119 KB had 119,245 entries, and 38 under another language tag.

| Choice | What it means for your data |
| --- | --- |
| **1. Use the Chinese rules for these notes, and search such words by both sets of rules (recommended)** | These notes are found by an exact search. A search still reaches traditional notes by the old rules. The index is built anew once; your notes do not change. A traditional text written only in shared characters may be cut into other words than a reader of it would choose |
| 2. Index such notes by both sets of rules | Finds the most, but the very large index stays |
| 3. Leave it | You find such notes by similarity, where that is available, or after you correct the language tag by hand |

*Reason:* no instance is in use yet, so building the index anew costs least now. The effect on traditional texts and on the order of results is **not measured**. The retrieval bench should compare choices 1 and 2.

Old (D4):
> - `zh-Hans` (and `zh` with script `Hans`): dictionary word segmentation

New:
> - `zh-Hans` (and `zh` with script `Hans`, or with script `Hani` where the characters do not tell the script): dictionary word segmentation

Old (D4):
> a query whose language is `und` is analyzed under every pilot language's rule and the fallback,

New:
> a query whose language is `und`, or `zh` with script `Hani`, is analyzed under every pilot language's rule and the fallback,

The analyzer gets a new identity (D2 §3 item 1), used for indexing and for checking alike, and E1 and E2 are rebuilt (§9.5). Evidence §4.10 adds:

> | W-46 | §9.1, §9.5; D2 §3 | Chinese text whose script cannot be told | Notes and queries with the tag that the real splitter gives: "部署" alone, in a mixed note, and beside a traditional and a simplified note that hold the same word. Start with an index of the old analyzer, then rebuild. Before the rebuild the old index is used only by its own version. After it, the dictionary entry exists, the exact search finds each note that holds the word with the exact byte range, and the traditional and simplified controls are found as before. Mutants: the new rule for queries only; for notes only; the old index read with the new rule |

## 3 to 7. What the overview shows (B6)

The overview is the short page an agent or you read at the start. Nothing stored changes under any choice here. The sixth place of draft 2, notes with own and imported text, is already settled by the core (Amendment 9, A19).

**3. An agent may not read the newest checkpoint of a task.** A checkpoint is the saved state of a task. *Today* the agent sees the one before it, as if it were the newest. If the hidden one closed the task, the task still looks open.

| Choice | What it means |
| --- | --- |
| **1. The one before it, and always the line "a newer checkpoint that you cannot read may exist" (recommended)** | The agent is warned. The line is always there, so it does not tell that a hidden one exists |
| 2. As today, without the line | The agent can take an old state for the present one |
| 3. Leave the task out | The gap itself tells the agent that something is hidden |

Old (D4):
> - the latest checkpoint of each open task;

New:
> - for each task, the latest checkpoint that the reader may read, with its time, if the task is open by it; for an agent session always with the line "a newer checkpoint that you cannot read may exist". A checkpoint that the reader may not read changes nothing in the answer, the start of the overlay included;

**4. "Changes since the last checkpoint": whose?** *Today* it is the last one written for you, by any agent in any session and for any task. If the agent asks for one task, it is the last one of that task.

| Choice | What it means |
| --- | --- |
| **1. As today, and the page names the checkpoint and its task (recommended)** | A new session goes on where the last one stopped. Changes before a checkpoint of another task are not in this list, and the name shows it |
| 2. Only checkpoints of the same session | Nothing is passed over, but each new session starts with the changes of 7 days |

Old (D4):
> since the reader's last checkpoint watermark,

New:
> since the watermark of the last checkpoint that the reader's principal wrote, from any session, and that the reader may read (of the named task, when `get_context` names one), which the overlay names with its task,

**5. Who sees changed rights of agent sessions?** *Today* you see all of them. An agent sees only its own.

| Choice | What it means |
| --- | --- |
| **1. As today (recommended)** | An agent does not learn which other agents work for you |
| 2. An agent sees all changes in areas it can read | It learns of other sessions and their rights. It needs this for nothing today |

Old (D4):
> permission and grant changes;

New:
> permission changes, and grant changes: the owner sees those of every session, an agent session only its own;

**6. What stands where earlier changes were not counted?** With a checkpoint, only the changes since then are listed. *Today* the number of earlier ones then says 0, though there are some.

| Choice | What it means |
| --- | --- |
| **1. "not counted" (recommended)** | The page no longer says something untrue |
| 2. Count them each time | The true number, but each overview takes longer as the memory grows |

Old (D4):
> with a count of earlier changes; pageable.

New:
> with a count of earlier changes in the second case and `null`, "not counted", in the first; pageable.

**7. Does the readable text carry the key, the time and what changed?** *Today* only the data part has them. An agent that reads only the text misses them.

| Choice | What it means |
| --- | --- |
| **1. Yes (recommended)** | Text and data say the same. Lines get longer, so a page holds fewer; the rest is on the next page |
| 2. No | Shorter pages. The text alone does not show, for example, when something changed |

Old (D4):
> Nothing unprocessed is presented as known.

New:
> Nothing unprocessed is presented as known. The text of a line carries the key, the time and the kind of change that its data carry.

*Tests for 3 to 7.* Evidence §4.10 adds one row for each answer that is taken:

> | W-47 | §11.1; X21 | A hidden checkpoint | A task with a readable checkpoint and a newer hidden one that closes it, and the same task without the hidden one → the agent session gets the same page in both, with the line; the owner sees the task closed. Mutant: the hidden one moves the overlay's start |
> | W-48 | §11.1; OVL-1 | The start of the overlay | Checkpoints of two tasks from two sessions of one principal, and one of another principal → the start is that of the text, and the overlay names it; `get_context` with a task takes that task's. Mutant: the other principal's checkpoint |
> | W-49 | §11.1; V-36 | Changed grants | Changes for two sessions → the owner sees both, each session its own, in the controls and in the overlay. Mutant: the filter in one of the two places only |
> | W-50 | §11.1; OVL-1 | The number of earlier changes | With and without a checkpoint → `null` and the exact count. Mutant: 0 |
> | W-51 | §11.1 | Text and data of a line | Every kind of line → key, time and change in the text equal those in the data. Mutant: the time left out |

## 8 to 10. Three lines in `upms status` (B7)

Each can be taken alone. None changes stored data. The second and the third are built in a first form; the kinds of work and "asked but nothing finished" are new.

**8. How full is the memory?** *Today* no command shows how many records there are. The product is made for 100,000 records and 10 GiB of text.

| Choice | What it means |
| --- | --- |
| **1. Show the number of live records and their bytes, beside these two limits (recommended)** | You see how near the end of the tested size you are. It does not say how much room an area has left; that is a separate limit |
| 2. Do not show it | You learn it only when things get slow or are refused |

After "storage growth by month," in D4 §20 insert:
> the number of live event revisions and the bytes of their stored payloads as the quota counts them, each beside its bound of core §14.2,

**9. Does work stand still?** *Today* the status shows how long work has waited while no worker asked for any. A worker that asks but finishes nothing looks healthy.

| Choice | What it means |
| --- | --- |
| **1. Show, for each kind of work, how long none has asked and how old the oldest open job is (recommended)** | You see that new notes are not being indexed, and whether a worker is missing or stuck |
| 2. Do not show it | Only a queue that does not shrink hints at it. The part that is built goes |

After "queue depth," in D4 §20 insert:
> for each kind of work with a job that is due, the age of the oldest such job and, from 60 s on, the time since a worker last asked for that kind,

**10. Does a worker keep ending itself?** A worker ends itself when it cannot give back a key in time. That is safe. If it happens again and again, work stands nearly still.

| Choice | What it means |
| --- | --- |
| **1. Show how often in the last 5 minutes, and the last reason (recommended)** | You see the cause |
| 2. Do not show it | It looks like slow indexing. The part that is built goes |

After what question 9 inserts, or after "queue depth," without it, insert:
> for each kind of work how often its worker ended itself over its leases in the last 300 s, and the last reason (`null` at zero),

*Tests.* Evidence §4.10 adds one row for each answer that is taken:

> | W-52 | §20 | Live inventory | After captures, a correction, a deletion that is purged and one that is not → number and bytes equal an independent count from the store. T97 reads both from `upms status`. Mutant: purged records counted |
> | W-53 | §20 | Work that stands still | No worker; a worker for one kind only; a worker that asks and finishes nothing; then a healthy one → the two times for each kind follow an independent clock, the second falls to nothing when that kind is asked for, the first only when the job is done. Mutant: any worker resets every kind |
> | W-54 | §20 | Ends over leases | No end, three ends for two reasons, then 300 s → `0` and `null`; 3 and the last reason; `0` and `null`. Mutant: another kind of exit counted |

## 11. Removing words from a very long note (B8)

**Today.** You remove words from a note. The program first writes the cleaned note. Then, in one step, it blocks the old note and shows the cleaned one. **Until that step the old words can still be read.** For most notes this takes a moment. For very long ones it took:

| Length of the note, in pieces | 12,000 | 60,000 | 180,000 |
| --- | --- | --- | --- |
| Time | 1.4 s | 6.6 s | 20.4 s |

Each was measured once, on made-up text and a busy computer. They are examples, not limits. Another removal has to wait during this time. After the step, new answers no longer hold the old words. If a program that is still sending cannot be stopped within 2 s, the removal is shown as unfinished and the old text stays blocked.

The target of the core is 2 s from your request to the confirmation. It stays the target. Very long notes miss it.

**The question:** shall the old note be blocked first, and the cleaned text follow?

| Choice | What it means for your data |
| --- | --- |
| **1. Have a draft for the core (D3) written that works this out; you decide on that draft (recommended)** | Nothing changes until then. Every removal reports its times openly |
| 2. Keep the one step for good | You never see a gap: always the old or the cleaned note. The old words of a very long note stay readable for some seconds after your request |

**The price of blocking first:** for a while you see neither the old nor the cleaned note. The core now demands one step for both (core §12.5), so this rule would change. The memory needs a new state, "cleaned text is coming". A crash, a backup or a restore in that state must not lose the cleaned text, and each needs new tests.

*Reason for the draft:* a removal should take effect at once, but a gap must not cost you the kept text. That cannot be judged without the worked-out rule.

**Do not delete the note and save the cleaned text anew to be faster.** Draft 2 advised this, and it was wrong. If the note is the only one in its area, the deletion waits an hour. A crash or a refused save between the two steps can lose the text. The new note is also another record, without the history of the old one.

Until a new core rule is in force, only the reporting becomes exact:

Old (D4):
> The acknowledgement target is 2 s (core §14.2).

New:
> The acknowledgement target is 2 s (core §14.2), counted from the request. For every barrier, a failed one too, the time spent waiting for its turn, the time of writing up to its commit, and the time from the commit to the cleared fence are measured and reported apart. The deadline below runs from the commit.

Old (evidence):
> | I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target |

New:
> | I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target. Report for each barrier waiting, writing and commit to fence apart, failed ones included. Among them: redactions of texts of 12,000, 60,000 and 180,000 spans, each with a small deletion waiting behind it; these are reported and not judged by the 2 s |

## 12. May a save that has waited 60 s go before a removal? (B8)

**Today.** A save gives way to removals. After 60 s the program lets it finish all the same, so that it does not wait for ever. If the note is very long, a removal then waits until it is written. The review of piece P25 also found that the 60 s run while the save only stands in line, so several saves can pass a waiting removal one after the other. The rules in force say something else: removals come first (D4 §16).

| Choice | What it means for your data |
| --- | --- |
| **1. Decide it in the same core draft; until then removals always come first (recommended)** | The present exception goes. Under an endless row of removals a very long save could wait without end; it is not confirmed, so nothing you believe saved is lost |
| 2. Allow the exception for good, limited | One save, which has really given way for 60 s, finishes; then the waiting removals go first. A removal can wait for one long save, up to some 20 s at the largest size measured |

*Reason:* a removal is what you asked to happen at once. Whether a save may ever pass it belongs with question 11, since both are about long writing. No sentence changes now.

## Changes from draft 2 of Amendment 9

| Here | There | Change | Finding |
| --- | --- | --- | --- |
| 1 | B3 | Growth is allowed by R13, so only the limit in seconds is asked. Rows, bytes and started work are traced; the deletion's preview is left out | F-A9-10 |
| 2 | B4 | Both sides, the old index and controls are tested; the third way is offered; what is not measured is said. New: a query in shared characters uses both rules, because under the Chinese rules alone it could miss traditional notes that it finds today | F-A9-11 |
| 3 to 7 | B6 | Separate answers. The hidden checkpoint does not move the overlay. The mixed event went to Amendment 9 | F-A9-13 |
| 8 to 10 | B7 | Separate answers; what is counted, when it resets, and zero | F-A9-14 |
| 11 | B8 | The advice to delete is withdrawn. The bound of 10,000 pieces, the promise on keys, and "counted from the commit" are gone. Blocking first is a question for the core | F-A9-02, F-A9-03 |
| 12 | B8 | The exception after 60 s is asked openly | F-A9-02, F-B17-02 |

## Limits

- Written from the ratified text, the reports and a reading of the merged source. I ran no product test and measured nothing. All numbers are from reports.
- That a query in shared characters could lose traditional notes (question 2) is concluded from the text and not tried.
- Questions 2 to 4, 6 and 7 and parts of 8 to 10 need new code. Until then their new rows are not met.
- The question left open in the core is only where its 2 s begin. This text takes the stricter reading, from the request; the D3 draft should say it.

## What would reopen it

A retrieval bench that shows harm from question 2; a measured save above 2 s at 100,000 records; an owner's need for an agent to see other sessions' rights; a D3 draft that shows no safe way to block first.
