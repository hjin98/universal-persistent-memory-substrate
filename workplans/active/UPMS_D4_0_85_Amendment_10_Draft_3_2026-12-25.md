# D4 0.85 · Amendment 10, draft 3: five questions and one package

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** In its outside review (`UPMS_D4_0_85_Amendment_9_10_Sol_Review_3_2026-12-25.md`) draft 2 failed on question 4 only. This draft repairs that and needs a check of the changed sentences and the owner's answers. The corrections, which need no choice, are in `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md`. Neither file needs the other.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 11.1, 12.2, 12.6, 13.2, 20, 24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | I-5; new rows W-40, W-45 to W-55 in §4.10 |

Both are in force by D-209, with Amendments 1 to 6 and 8. No file is edited. "Old" is the exact text, found once in the named file. Each question, and the package, can be answered alone. The wording is that of the recommendation.

| No. | Question | Recommended |
| --- | --- | --- |
| 1 | When does deleting "everything in an area" wait an hour? | When it removes all that the one who asks can read there |
| 2 | How long may saving a note take? | At most 2 s, up to 100,000 records |
| 3 | Shall short Chinese notes be found by an exact search? | Yes, with the Chinese rules |
| 4 | What does an agent see of the last checkpoint? | The last one it may read, with a warning; two clear starting points for "changes since" |
| 5 | Removing words from a very long note: block the old text first? | Have a draft for the core written; until then as now |
| 6 | The package "Defaults" | Yes |

A "record" is one saved version of a note or message. An "area" is a scope, for example one project. An "agent" is a program such as Codex that uses the memory for you.

## 1. When does a deletion wait an hour? (A14)

**Today.** Deleting a whole area waits one hour, and you can cancel it. The text does not say what "whole" means if something is left that the one who asks cannot see.

| Choice | What it means for your data |
| --- | --- |
| **1. It is judged by what the one who asks can read (recommended)** | An agent that deletes all it can see always leaves you the hour. Some small deletions wait too, for example that of the only note in an area |
| 2. It is judged by all records | If a hidden note is left, the deletion runs at once. That also tells the agent that something hidden is there |

*Reason:* the hour protects you from a mistake, and choice 1 gives nothing away about hidden notes.

Old (D4):
> or when it deletes a whole scope (§24 reading R-12).

New:
> or when it deletes a whole scope: in at least one scope that it touches, it removes every live event, checkpoint, rendering and coordination record that the requester can read there, and there is at least one (§24 reading R-12). What goes with a target counts as removed. No other kind of record counts, such as key entries, controls, results, releases or tombstones. The preview shows whether the deletion is bulk and its delay, and the `confirmation_token` binds both. They are judged again at a re-delivery and at the confirmation, and a change is `preview_changed`. After the confirmation of a scheduled deletion they stay as confirmed.

Old (D4):
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope |

New:
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope. The 100 count the units named; a whole scope is judged by what the requester can read |

Evidence §4.10 adds:

> | W-40 | §12.6, R-12 | The boundary of a whole scope | Explicit deletions of (a) the only event of a scope that also holds an applied rendering of it; (b) the same with one independent note beside it; (c) by an agent session, all it can read, beside a record it cannot; (d) the only coordination record of a scope, whose key entry stays → (a), (c), (d) `scheduled`, (b) at once; (c) answers as it does without the hidden record. The preview states bulk and delay. (e) Preview one of two readable notes, remove the other, confirm; (f) preview the only note, add another, confirm → `preview_changed` both times, and the fresh preview states the new classification. On parallel copies of (e) and (f) re-deliver the old preview by reference → `preview_changed` without a token. (g) Add an unrelated note with no new dependency during the hour → the deletion still runs at its time. Mutants: a rendering, a key entry or a hidden record counted as left; the change of (e) not noticed |

The program follows most of this. As I read it, it counts key entries as something left, and it may cancel a waiting deletion in case (g). Both would change.

## 2. How long may saving a note take? (B3)

**Today.** With 100,000 records a small save took about 0.6 s. The rules demand that the work has a bound (annex R13). They name no time.

| Choice | What it means for your data |
| --- | --- |
| **1. At most 2 s, up to 100,000 records, on a computer with nothing else to do (recommended)** | Nothing stored changes. A later version that saves more slowly fails its test |
| 2. Only measure it | Nothing changes. Saving could become slow without a failed test |

*Reason:* 100,000 records is the size this product is made for, and there is room up to 2 s. The number is new; no earlier decision gives it for saving. It costs one large test run. It says nothing about a busy computer.

No sentence of D4 changes. Evidence §4.10 adds:

> | W-45 | annex R13 | What a save does before it is acknowledged | On the qualified host, idle, with the online replica disabled and the local recovery log on the profile's disk: 20 direct entries, 20 notes and 20 corrections, half of 1 KiB and half of 100 KiB, the same ones in a store that holds 100 records at the start and in one that ends at no more than 100,000. Each is acknowledged within 2 s. From the request to the acknowledgement no index segment, summary, extraction, merge or embedding is started or written, and no payload of another record is read. Statements, rows and bytes are reported for each operation, in pairs for the two stores, with the sum of used space apart; no limit on their growth is set. Mutants: a save that builds an index segment; one that starts a merge; one that reads every payload in one statement |

A limit on how the work grows would be a separate decision. I propose none.

## 3. Short Chinese notes (B4)

**Today.** Some words, such as "部署", are written alike in simplified and traditional Chinese. The program then cannot tell which it is and does not use its Chinese rules. An exact search for this two-character word misses the note. The answer says that a part was skipped.

| Choice | What it means for your data |
| --- | --- |
| **1. Use the Chinese rules for notes in shared characters (recommended)** | An exact search finds them by two characters. Notes that are clearly traditional still need three characters |
| 2. The same, and two characters for clearly traditional notes too | Finds more. The index gets larger, and one more rule has to be written and tested |
| 3. Leave it | You find such notes by similarity, where that is available, or after you correct the language tag by hand |

*Reason:* it closes the gap for the notes met so far, and no instance is in use yet, so building the index anew costs least now. **Not measured:** the size of the new index and the effect on the order of results. Both are measured before the change is accepted.

Old (D4):
> - `zh-Hans` (and `zh` with script `Hans`): dictionary word segmentation

New:
> - `zh-Hans` (and `zh` with script `Hans`, or with script `Hani` where the characters do not tell the script): dictionary word segmentation

Old (D4):
> a query whose language is `und` is analyzed under every pilot language's rule and the fallback, and the routes are unioned.

New:
> a query whose language is `und` is analyzed under every pilot language's rule and the fallback, one that is `zh` with script `Hani` under the Chinese rule and the fallback, and the routes are unioned.

Shared notes then have dictionary words and pairs of characters. A clearly traditional note is reached only by the fallback, whose units are three characters long. The analyzer gets a new identity, used for indexing and checking alike (D2 §3 item 1), and E1 and E2 are rebuilt (§9.5). Evidence §4.10 adds:

> | W-46 | §9.1, §9.5; D2 §3 | Chinese text whose script cannot be told | With the tags of the real splitter: a shared note with "部署", an explicit `zh-Hans` note with it, an explicit `zh-Hant` note with it, and a second `zh-Hant` note that holds a shared run of at least three characters. Query "部署" → the first two, with exact byte ranges, from postings of words or pairs; the traditional note is not found, and coverage names it as not evaluated for this word. Query the shared run → the second `zh-Hant` note, by the fallback alone; with the fallback disabled for the query this hit is lost. Assert tags and postings. An index of the old analyzer is never read by the new one, nor the reverse. Report index size and results before and after. Mutants: the new rule for notes only; for queries only; no fallback for the query |

## 4. What does an agent see of the last checkpoint? (B6)

A checkpoint is the saved state of a task. The overview shows the last one and the changes since then.

**Today.** If an agent may not read the newest checkpoint, it sees the one before it, as if that were the newest. If the hidden one closed the task, the task still looks open. That the older one is shown is settled (Amendment 4, point 3). Two things are open: a warning, and from which checkpoint the changes are listed. As I read the program, it starts from your own last one in both cases below.

| Choice | What it means for your data |
| --- | --- |
| **1. Always the line "a newer checkpoint that you cannot read may exist", and two starting points (recommended)** | The agent is warned, and the line gives nothing away because it is always there. **Continuing a task** starts from the last checkpoint of that task that can be read, whoever wrote it. **The overview** starts from the last one that you wrote, for any task and in any session, and names it; without one it lists 7 days |
| 2. The same, but for the overview only checkpoints of the same session count | Nothing is passed over, but each new session starts with the changes of 7 days |
| 3. As today, without line and name | An agent can take an old state for the present one |

*What choice 1 means if others share an area with you:* a colleague's checkpoint can start the continuation. You wrote one, then something changed, then a colleague saved a newer one for the same task. Continuing the task shows the colleague's, and the changes since it. The change in between is not listed there; the overview lists it, because it starts from yours. In the overview, changes before your checkpoint of another task are not listed; the name shows it.

Nothing stored changes.

Old (D4):
> The latest checkpoint of a task is the one projected.

New:
> For each reader, the checkpoint of a task that is projected is the latest one, by any author, that this reader may read and that is not suppressed. It is chosen before the task's state and the context are derived. Continuing a task (`get_context` with a `task_ref`) starts from it, for the checkpoint shown and for the changes since it. A checkpoint that the reader may not read, or that is suppressed, changes nothing in the answer.

Old (D4):
> - the latest checkpoint of each open task;

New:
> - the latest checkpoint (§12.2) of each task that is open by it, with its time; an agent session gets once, with or without an open task, the line "a newer checkpoint that you cannot read may exist";

Old (D4):
> since the reader's last checkpoint watermark,

New:
> since the watermark of the last checkpoint that the reader's principal wrote, for any task and in any session, that the reader may read and that is not suppressed, which the overlay names with its task (when a task is continued, since the watermark of that task's checkpoint by §12.2 instead),

Evidence §4.10 adds:

> | W-47 | §§11.1, 12.2; X21 | A hidden checkpoint | A task whose readable checkpoint is followed by a hidden one that closes it, with a visible change between the two, against the same task without the hidden one → for the agent session the same lines, counts and start of the overlay, opaque positions aside, and the visible change is listed. The owner sees the task closed. Separately: a closing checkpoint that the agent may read → closed for both; a suppressed one; no readable checkpoint → the changes of 7 days. In each case, and with no open task, the agent session gets the warning exactly once. Mutants: the hidden one removes the line of the task; it moves the start; no warning without an open task |
> | W-48 | §§11.1, 12.2; OVL-1 | The two starting points | The caller writes checkpoint A for a task; a visible change follows; another principal writes B for the same open task; another visible change follows. The caller can read all of it. `get_context` with the task → B, and the changes since B, without the one between A and B. The overview → it starts at A, names A and its task, and lists the change between. Then the caller writes C for another task in another session → the overview starts at C, and the continuation still at B. A caller without a checkpoint of its own → the overview lists 7 days. Mutants: the continuation filters by author first; B starts the overview |

## 5. Removing words from a very long note (B8)

**Today.** You remove words from a note. The program first writes the cleaned note. Then, in one step, it blocks the old note and shows the cleaned one. **Until that step the old words can still be read.** For very long notes this took:

| Length of the note, in pieces | 12,000 | 60,000 | 180,000 |
| --- | --- | --- | --- |
| Time | 1.4 s | 6.6 s | 20.4 s |

Each was measured once, on made-up text and a busy computer. They are examples, not limits. Another removal has to wait during this time. The core's target is 2 s. It stays, and very long notes miss it.

**The question:** shall the old note be blocked first, and the cleaned text follow?

| Choice | What it means for your data |
| --- | --- |
| **1. Have a draft for the core (D3) written that works this out; you decide on that draft (recommended)** | Nothing changes until then. Every removal reports its times openly |
| 2. Keep the one step for good | You always see the old or the cleaned note, never a gap. The old words of a very long note stay readable for some seconds after your request |

**The price of blocking first:** for a while you see neither the old nor the cleaned note. The core demands one step for both today (core §12.5), so that rule would change. A crash, a backup or a restore in between must not lose the cleaned text, and each needs new tests.

One such case exists. If an area is full, you can take a wrong text back at once and add the right one when there is room (§12.3). That hides the text. It does not remove the words.

**Do not delete the note and save the cleaned text anew to be faster.** Draft 2 of Amendment 9 advised this, and it was wrong. If the note is the only one in its area, the deletion waits an hour. A crash or a refused save between the two steps can lose the text. The new note is another record, without the history of the old one.

Until a new core rule is in force, only the reporting becomes exact:

Old (D4):
> The acknowledgement target is 2 s (core §14.2).

New:
> The acknowledgement target is 2 s (core §14.2), counted from the request (**proposed reading**; the core does not say from when). For every barrier the time from the request to the acknowledgement or the failure is reported, and in it, apart, the waiting for its turn, the writing up to the commit, and the time from the commit to the cleared fence; a phase that was not reached is `null`. The deadline below runs from the commit and is reported by itself.

Old (evidence):
> | I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target |

New:
> | I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target, for each barrier with the times that §13.2 names, failed ones included. Beside the usual load, redactions of texts of 12,000, 60,000 and 180,000 spans, which are reported and not judged by the 2 s, each with a small non-bulk deletion waiting behind it, which is judged as every other barrier is |

*Consequence:* a small deletion behind a very long redaction misses the 2 s today, so I-5 fails there until the core draft is decided or the program gets faster. That is intended: the case shows the real wait.

## 6. The package "Defaults": one yes or no

Seven small settings. Nothing stored changes. **Recommended: yes.** With a no, each stays as it is in the text and comes back to you singly.

| | What you get |
| --- | --- |
| a | An agent sees only its own changed rights, not those of other agents. You see all (B6) |
| b | Earlier changes are counted exactly. Where they were not counted, the page says "not counted", never 0 (B6) |
| c | The readable text of the overview carries the key, the time and what changed, as its data do. Where only time, source and author may be shown, it shows only these (B6) |
| d | `upms status` shows how many records and how much text the memory holds, beside the limits it is made for (B7) |
| e | It shows whether work stands still, and whether a worker is missing or stuck (B7) |
| f | It shows whether a worker keeps ending itself, and why (B7) |
| g | Removals always go before saves, as the rules in force say (D4 §16). Today the program lets a save go first after 60 s; that exception goes |

**The limit of g:** if removals keep coming without a pause, a very long save has no promised end. It is not confirmed until it is written, so you are never told that something is saved when it is not. A removal can still wait for one write that has begun; how long is not known. Whether both can be given a promise is a further question for the core draft of question 5.

Old (D4):
> permission and grant changes;

New:
> permission changes, and grant changes: the owner sees those of every session, an agent session only its own, each in the scopes they may read;

Old (D4):
> with a count of earlier changes; pageable.

New:
> with an exact count of earlier changes in the second case and `null`, "not counted", in the first; pageable.

Old (D4):
> Nothing unprocessed is presented as known.

New:
> Nothing unprocessed is presented as known. The text of a line carries the key, the time and the kind of change that its data carry, and only fields permitted for that line; a locator carries time, source and author alone.

Old (D4):
> storage growth by month, queue depth, coverage statistics,

New:
> storage growth by month, the number of live event revisions and the bytes of all protected payloads, protected columns and records other than events included, each beside its bound of core §14.2, queue depth, for each kind of work with a job that is due the time since the oldest such job became due and, from 60 s on, the time since a worker last asked for that kind (since the first due time, if none ever asked), for each kind of work how often its worker ended itself over its leases in the last 300 s with the last reason (`null` at zero), coverage statistics,

For g no sentence changes. Evidence §4.10 adds:

> | W-49 | §11.1; V-36 | Changed grants (a) | Changes for two sessions → the owner sees both, each session its own, in the controls and in the overlay. Mutant: the filter in one of the two places only |
> | W-50 | §11.1; OVL-1 | Earlier changes (b) | Without a checkpoint → the exact count; with one → `null`. Mutant: 0 |
> | W-51 | §11.1 | Text and data of a line (c) | Every kind of line, a locator of an event with several classes and a page that overflows, read to its end → key, time and change in the text equal those in the data; the locator shows time, source and author and nothing else. Mutants: the time left out; a key added to a locator |
> | W-52 | §20 | Inventory (d) | After captures, a checkpoint, a coordination record, a correction, a deletion that is purged and one that is not → both numbers equal an independent inventory of the store, payloads that are not events included. T97 reads them from `upms status`. Mutant: event texts only |
> | W-53 | §20 | Work that stands still (e) | With a controlled clock: no worker, read at 59 s and at 60 s; a worker for one kind only; two due jobs, of which one is finished → the age is then that of the other; a worker that asks and finishes nothing → its asking is recent and the age grows; no due job → nothing is shown. Mutants: finishing one job resets the age; any worker counts for every kind |
> | W-54 | §20 | Ends over leases (f) | No end; three ends for two reasons; 300 s later → `0` and `null`; 3 and the last reason; `0` and `null`. Mutant: another kind of exit counted |
> | W-55 | §16 | Removals first (g) | Several saves that have waited more than 60 s behind a held lock, and saves that have given way for just under and just over 60 s, with two removals waiting → both removals commit before any of these saves. Mutant: the exception after 60 s |

## Changes from draft 1

| Here | Draft 1 | Change | Finding |
| --- | --- | --- | --- |
| 1 | A14 of Amendment 9 | Now a question. Kinds of records named; the hour is shown and bound at the preview and fixed after the confirmation | F-A9-20 |
| 2 | 1 | Only the 2 s are asked. No limit on growth; the choice "no growth" is gone; load, replica, log and end size are fixed | F-A9-25 |
| 3 | 2 | What each rule finds is stated; two characters for traditional notes as a choice; the entry count under another tag is gone | F-A9-26 |
| 4 | 3 and 4 | One question. The checkpoint is chosen before anything is derived from it; both parts follow the same visibility | F-A9-27 |
| 5 | 11 | Phases that were not reached; the waiting deletion is judged; the reading is marked as proposed; the case at a full area | F-A9-30 |
| 6 a, b | 5, 6 | In the package | F-A9-27, -32 |
| 6 c | 7 | Within what a locator may show | F-A9-28 |
| 6 d, e, f | 8 to 10 | All protected bytes; ages from the due time | F-A9-29 |
| 6 g | 12 | The text in force applies; the honest limit | F-A9-31 |

**From draft 2 to draft 3.** The changed sentences, and no others:

| Where | Sentence | Finding |
| --- | --- | --- |
| Title, status line, name of the file of Amendment 9, line 4 of the short table | | |
| 1, W-40 | "On parallel copies of (e) and (f) re-deliver …" is new; (g) "Add an unrelated note with no new dependency …" | F-A9-35 |
| 4, Today | "Two things are open: …" and "As I read the program, …" | F-A9-33 |
| 4, choices | Rows 1 and 2; the paragraph "What choice 1 means if others share an area with you" is new | F-A9-33 |
| 4, D4 §12.2 | The whole new text | F-A9-33 |
| 4, D4 §11.1 | "an agent session gets once, with or without an open task, …"; the whole new text on the watermark | F-A9-33 |
| 4, W-47 | "In each case, and with no open task, …" and the mutants | F-A9-33 |
| 4, W-48 | The whole row | F-A9-33 |
| 5, I-5 | "a small non-bulk deletion" | Review 3, Q5 |

## Limits

- Written from the ratified text, the reports and a reading of the merged source. I ran no product test and measured nothing. All numbers are from reports.
- Every question but 2 needs new code, and so does the package; parts of e and f are built. Until then the new rows are not met.
- On question 1, case (g) is read from the code and not tried.

## What would reopen it

A bench that shows harm from question 3; a measured save above 2 s at 100,000 records; a D3 draft that shows no safe way to block first.
