# D4 0.85 · Amendment 9, draft 2: corrections of the text, and eight questions

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not reviewed, not ratified.** It needs an outside review and the owner's ratification. The sources of each point are in `UPMS_Increment_16c_Open_Text_Points_2026-12-25.md` (L1 to L13 there are A1 to A13 here, L14 to L20 are B1 to B7). Draft 1 was not reviewed.

**What changed since draft 1:** the pieces it waited for are built. B1 is settled by the text as it stands and is now the clarification A14. A10 shows less than before, so it is a question now (B9). A15 is new. B2 has the wording that the outside reviewer gave. B7 has a third line. B8 is new. The numbers of the other points stay, so A10 and B1 are empty.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | Part A: §§3.1, 9.1, 9.6, 10.5, 10.7, 10.8, 12.6, 14.6, 18, 24. Part B: §§9.1, 10.3, 11.1, 13.2, 14.4, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | Part A: T60, T155, T159, T168, BULK-1, ENC-1, S-8, §§8, 8.1. Part B: BK-11, W-23, a new row W-37 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of T97 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its text of §10.8 and of CM-6 |

The two specifications are in force by D-209, with Amendments 1 to 6 and 8. No file is edited; this text is read with them.

## Why

The pieces of increment 16c met sentences that are missing, that contradict each other, or that no program can meet. **Part A** corrects the text and takes nothing from the owner. **Part B** has eight questions with a choice. **Part C** names what stays open.

## Part A. Corrections

"Old" is the exact text, found once in the named file.

**A1. Child processes that hold text or keys (§9.6, ENC-1 (f), C-9.6-9).**

Old (D4):
> All four UPMS processes (`upmsd`, `upms-worker`, `upms-mcp` and `upms`, §3.1) disable crash dumps

New:
> Every UPMS process that receives keys or memory content (`upmsd`, `upms-worker`, `upms-mcp`, `upms`, §3.1, and every child process of theirs that runs UPMS code and receives them) disables crash dumps

Old (evidence):
> (f) the core-dump limit and dumpability of `upmsd`, each `upms-worker`, `upms-mcp` and `upms`, read before the first key or content reaches each;

New:
> (f) the core-dump limit and dumpability of `upmsd`, each `upms-worker`, `upms-mcp`, `upms` and the language identifier's process, read before the first key or content reaches each;

Old (evidence):
> (f) for all four processes, `RLIMIT_CORE` is 0

New:
> (f) for each of these processes, `RLIMIT_CORE` is 0

*Why:* the language identifier now runs in its own process and receives notes; the text did not name it. The rule becomes stricter. *Tests:* ENC-1 (f) reads one more process.

**A2. A busy, lost or late language identifier (§18).**

Old (D4):
> | `payload_unavailable{reason}` | §8.2, §15 |

New:
> | `payload_unavailable{reason}` | §8.2, §15. Also a capture whose language identifier is busy, lost or out of time: the capture is not saved, and the same request may be sent again |

*Why:* no row named this case, and two reports chose two codes. This is the code that the capture returns today. *Tests:* those of piece P15 (`test_large_capture_db`) keep their expectation.

**A3. The reasons why a search had no vector (§24, R-28).**

Old (D4):
> the cap's cut, a capture in progress, a saturated worker or a model error.

New:
> the cap's cut, a capture in progress, a saturated worker, a model error, or no part of tier A that the search could use, with each scope's own reason. A built tier A in which nothing passes the filters is no such reason.

*Why:* §10.3 step 7 already asks each page to repeat its window's reason; the closed list left one out. The last sentence follows §10.4: a false reason would withhold a true absence. *Tests:* a search over an unbuilt tier A, published between two pages; a filter that admits nothing in a built one.

**A4. Sizes when a count was stopped (§10.7, T159).**

Old (D4):
> the final answer's execution coverage lists unexplored parts with their sizes (R14 items 3, 4).

New:
> the final answer's execution coverage lists unexplored parts with their known sizes (R14 items 3, 4; D1 F-54). If a cap stopped the count, each size is `unknown`, with the number counted so far; a scope in which nothing was counted has `null`, never 0.

Old (evidence):
> the final answer lists unexplored parts with sizes |

New:
> the final answer lists unexplored parts with sizes, each equal to the reference's. In a second run a cap stops the count: every readable scope has an entry, no size is called exact, and none that was not counted is 0 |

*Why:* D1 F-54 and annex R14 ask for *known* sizes, and D2 §7.4 lets a cap stop the count. D4 and T159 left out "known", so a stopped count could not pass. *Tests:* T159 gets the second run. `discover.py` has stated `null` since piece P22.

**A5. Languages served by n-grams (§9.1, T60, C-9.1-11).**

Old (D4):
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> Coverage counts the spans whose language has no analyzer of its own and names these languages as served by n-grams only (§10.5), never as not found (core §5.9, T60).

Old (evidence):
> the Korean note is served by n-grams and reported `degraded: n-gram only`, never as not found;

New:
> the Korean note is served by n-grams, counted, and its language named as served by n-grams only, never as not found;

*Why:* §10.5 gives the fields; the quoted string stands in no answer. C-9.1-11 takes the same words. *Tests:* none changes.

**A6. Quantities of things that are not built (§10.5).**

Old (D4):
> `availability` counts only records the reader may know exist (RT5).

New:
> `availability` counts only records the reader may know exist (RT5). A quantity of a surface that this slice does not build, such as deletion markers, is stated as not evaluated, never as a number.

*Why:* `expand` said 0 deletion markers, and `search` says "not evaluated". Nothing counts them. *Tests:* one assertion for `expand` (built in piece P22).

**A7. The layer of `explain_access` (§10.8 and CM-6, as Amendment 6 point 2 writes them).**

Old (Amendment 6):
> An answer that is the envelope alone, and an operation outside the layer table, states `detail: null`

New:
> An answer that is the envelope alone, and an operation outside the layer table, states `detail: null`. `explain_access` gives its answer inside the envelope and states its layer whenever that answer is there

Old (Amendment 6):
> where the answer is the envelope alone with `detail: null`.

New:
> where the answer is the envelope alone with `detail: null`; `explain_access` still states `index`.

*Why:* the two rules contradicted each other for this one read. *Tests:* CM-6 stops accepting either value at a zero allowance.

**A8. A scope with an undecided operation after a restore (§14.6).**

Old (D4):
> - It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150).

New:
> - It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150). Such a scope is closed to every read, capture and change of its records, the owner's direct entry included, until its last undecided entry is dispositioned (§14.4).

*Why:* §14.4 says "closed" and §14.6 serves the owner in a contained scope. It was not said which holds when both apply. The stricter one is what §14.4 says and what the product does. *Tests:* one read by the owner in BK-4's or BK-10's closed scope.

**A9. A missing standby after a restore (§18).**

Old (D4):
> | `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3) |

New:
> | `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3). After a restore with the replica enabled, while the new standby or its key service is missing: `reason` is `replacement_standby_required` or `secondary_kms_unavailable` |

*Why:* the product gives these reasons, RL-1 now tests one of them, and no text names them. *Tests:* none changes.

**A10.** Now question B9.

**A11. The simulated year (T97, as Amendment 4 point 6 writes it).**

Old (Amendment 4):
> 8,333 in each of months 5 to 12, spread evenly.

New:
> 8,333 in each of months 5 to 12, spread evenly over the days of each month. This slice offers no "delete suggested"; that part of core T97 has nothing to test here.

*Why:* "evenly" did not say within what, and no D4 rule makes that offer. *Tests:* the full-size setting follows the days as the small one does.

**A12. The store beside T155 and T168.**

Old (evidence):
> | T155 | RT11 | Delete a term-bearing span under sustained capture at 1 event/s |

New:
> | T155 | RT11 | Delete a term-bearing span under sustained capture at 1 event/s: at increment 16 without a background store, at increment 20 beside 100,000 records (D-217) |

Old (evidence):
> many deletions across segments during ingestion and a rebuild;

New:
> many deletions across segments during ingestion and a rebuild (the burst of D-128: at increment 16 from an empty store, at increment 20 beside 100,000 records, D-217);

*Why:* the owner decided this in D-217; the rows do not say it.

**A13. Lists and citations in the evidence.** Add to §8, before the row "T174 to T179 (core 6.29)":

> | T169 (core 6.25) | CM-1, CM-5, T17 |
> | T170 (core 6.25) | CM-2, T149 |
> | T171 (core 6.25) | CM-3 |
> | T172 (core 6.25) | CM-4 |
> | T173 (core 6.25) | CM-5, I-6 |

Old (evidence):
> Of the product surfaces D1 1.20 §11 marks

New:
> Of the product surfaces D1 1.22 §11 marks

Old (evidence):
> Every contract section of the D4 specification 0.41 and the cases that stimulate it.

New:
> Every contract section of the D4 specification and the cases that stimulate it.

*Why:* the rows were missing, and the citations are out of date. The paragraph of D1 is the same in 1.20 and 1.22. A row in this map says where to look, not that a case has passed.

**A14. What "deletes a whole scope" means (§12.6, R-12, BULK-1).**

Old (D4):
> or when it deletes a whole scope (§24 reading R-12).

New:
> or when it deletes a whole scope, that is, when it leaves the requester no readable record there, where every record that the deletion itself removes counts as gone (§24 reading R-12).

In R-12, old (D4):
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope |

New:
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope. The 100 count the units named; a whole scope is judged by what stays readable for the requester |

*Why:* the product once saw "something else left" where only a rendering of the deleted note remained, which goes with the note. The deletion then ran at once instead of waiting its hour. Two reviews of different model families read the sentence in force as it is written out here. Some small deletions now wait that did not wait before; none runs earlier. *Tests:* BULK-1 adds: "an explicit deletion of the only event of a scope that also holds an applied rendering of it is `scheduled`; with one independent note beside them it proceeds at confirmation" (built in piece P24).

**A15. Who starts a worker again (§3.1).**

Old (D4):
> each a durable attempt submitted to `upmsd` |

New:
> each a durable attempt submitted to `upmsd`. A lasting `upms-worker` runs its work in child processes and starts a new one when a child has ended itself over its leases (§9.6) |

*Why:* §9.6 makes a worker exit that still holds a key past its time. Nothing said that another follows, and indexing stood still. *Tests:* `LastingWorker` and `Restarts` in `test_worker_leases_db`.

## Part B. Eight questions for the owner

Each has a recommendation. The wording is that of the recommendation.

### B1. Settled

See A14.

### B2. After a restore: a redacted text whose cleaned copy only the newest backup holds

You removed words from a note. Later you restore an older backup. The removed words never come back; that is settled. The question is the cleaned note. Before it restores, the program writes a backup of the present instance, and that backup holds the cleaned note.

The texts disagree. §14.4 looks only in the restored state and the log and calls the note missing. Core T04, D4 §14.1, evidence X12 and U4 of Amendment 8 call it missing only where *no copy* survives. The code follows §14.4.

| Choice | What it means for your data |
| --- | --- |
| **1. Take it from the backup just written (recommended)** | The cleaned note is there after the restore. If that backup cannot be read, it is listed as missing. Costs new code in the restore |
| 2. Always list it as missing | The note is gone from the running instance, though the backup file still holds it. U4, X12 and §14.1 change, and core T04 needs a change at D3 |

Old (D4):
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, so removed text never returns. Before a committed replacement is listed as missing, it alone is recovered, by its recorded identity, from the archive that step 1 wrote of the live instance, if that archive passes step 1's complete validation and its keys are available. All later barriers and erasures apply to it before any release. If no such copy survives, the replacement is listed as missing and never reconstructed from the original, and the retained text is stated as lost (D-205 A3).

*Tests:* U4 as it stands. `test_BK1_X12_proven_pre_redaction_cut_purges_original_and_labels_missing_replacement` and the U4 tests of P12b, which expect "missing" in every branch, change. New: the live archive damaged; the replacement deleted later in the log. *Until it is built, U4 is not met.* The outside review of piece P12 found the same contradiction (F-B11-05); the wording above follows its proposal.

### B3. May saving a note take longer as the memory grows?

Annex R13 says that a save does "bounded work under the bound workload". It does not say whether the work may grow with the store. No test names R13.

| Choice | What it means for your data |
| --- | --- |
| **1. A fixed limit up to the size this product is made for, 100,000 records (recommended)** | Saving gets slightly slower with a large memory, but stays under 2 s. No change to the database. The quota check, the part that grows, took about 15 ms at 100,000 records, and a small save about 0.6 s in all |
| 2. No growth at all | Needs a running total per area, kept right by every save, purge and restore. A wrong total would refuse notes or pass the quota without a sign |

No sentence of D4 changes. Evidence §4.10 adds:

> | W-37 | annex R13 | An acknowledged commit does bounded work under the bound workload | Direct entry, note and correction, 20 of each, in a scope with 100 records and in one with 100,000. Before each acknowledgement no segment, summary, vector or rule extraction is written and no embedding runs. The number of SQL statements is the same in both, and each is acknowledged within 2 s. Mutants: a commit that builds an E1 segment; a commit that reads the payload of every record |

*Same answer for F-P4-02:* the indexes that would make a small deletion's preview faster (17 ms to about 1 ms) need a schema step. Under choice 1 none is needed now. The 2 s are those of BK-2 (Amendment 6); their use here is new. The size of 100,000 closes at increment 20 under D-217's rule for the other cases, if the owner agrees.

### B4. Short Chinese notes

Some words, such as "部署", are written alike in simplified and traditional Chinese. The product cannot tell which it is and then does not use its Chinese rules. An exact search for such a two-character word misses the note; the answer says that a part was skipped. The index of such text is also very large: one record of 119 KB had 119,245 entries instead of 38.

| Choice | What it means for your data |
| --- | --- |
| **1. Use the Chinese rules here too (recommended)** | Such notes are found by an exact search. The index is built anew once. No instance is in use yet, so it costs least now |
| 2. Leave it and measure it in the retrieval bench | You find such notes by similarity, or after you correct the language tag by hand |

Old (D4):
> - `zh-Hans` (and `zh` with script `Hans`): dictionary word segmentation

New:
> - `zh-Hans` (and `zh` with script `Hans`, or with script `Hani` where the characters do not tell the script): dictionary word segmentation

The analyzer gets a new identity (D2 §3 item 1), so E1 and E2 are rebuilt under §9.5. *Tests:* W-23 adds the record "部署" with the tag that the splitter gives it. *Not measured:* the effect on traditional texts and on ranking. The entry counts come from two different tags of one record, not from a trial of this change.

### B5. Further pages of `get_context` while the index is being built

An agent reads page one of its context. Then the similarity index is finished. Page two is refused, and the agent must start again. For `search` the text prevents this; for `get_context` it says nothing.

| Choice | What it means for your data |
| --- | --- |
| **1. The same rule for both (recommended)** | The agent gets its further pages. Nothing stored changes |
| 2. Leave it | The agent starts again and spends part of its allowance twice |

Old (D4):
> A page of a window that had no vector states that window's reason again, without a new inference (reading R-28).

New:
> A page of a window that had no vector states that window's reason again, without a new inference (reading R-28). The hits of `get_context` are paged by the same rules.

*Tests:* the trajectory of F-B4-01 through `get_context`. The outside review of piece P18 found no sentence that asks for this today, so it is a choice and not a fault.

### B6. What the overview shows

§11.1 leaves open what an agent or you see in six places. Nothing stored changes under any choice.

| Place | Today | Recommended |
| --- | --- | --- |
| The newest checkpoint of a task is hidden from the reader | The one before it, with its time | The same |
| "Since the reader's last checkpoint" | The last one of the same person, from any session | The same |
| An event with a mix of own and imported text | Only its place, no quotation | The same |
| Changed rights of agent sessions | An agent sees its own; you see all | The same |
| Number of earlier changes when a checkpoint exists | 0, though there are some | "not counted" (`null`) |
| The readable text of a line | Lacks the key, the time and what changed; the data part has them | Has them too. Lines get longer, so a page holds fewer |

**Recommended: all six as in the last column.** The alternative is to leave the points open; the tests then neither ask for nor forbid any of them.

Old (D4):
> - the latest checkpoint of each open task;

New:
> - the latest checkpoint of each open task that the reader may use, with its time;

Old (D4):
> deletions (by opaque identity and kind, never deleted content), permission and grant changes;

New:
> deletions (by opaque identity and kind, never deleted content), permission changes, and grant changes, of which an agent session sees only its own;

Old (D4):
> R- and X-class events appear only as locators (time, source, author) (core §10.5.1, T64);

New:
> an event with an R or X class, alone or beside others, appears only as a locator (time, source, author) (core §10.5.1, T64);

Old (D4):
> change entries for every commit since the reader's last checkpoint watermark, or for the last 7 days when there is none, with a count of earlier changes; pageable.

New:
> change entries for every commit since the watermark of the last checkpoint that the reader's principal wrote, or for the last 7 days when there is none, then with the number of earlier changes (`null` otherwise); pageable.

Old (D4):
> Nothing unprocessed is presented as known.

New:
> Nothing unprocessed is presented as known. The text of a line carries its key, time and change as its data do.

*Tests:* T36 and T46 compare these points instead of leaving them open; `overview.py` changes for the last two rows.

### B7. Three more lines in `upms status`

The product is made for 100,000 live records. Amendment 4 asks that the simulated year "reports" how many there are, but no command shows it. Separately, if no worker process runs, new notes are never indexed, and only the queue depth hints at it. And a worker that keeps ending itself over its keys looks healthy from outside.

| Choice | What it means for your data |
| --- | --- |
| **1. Show all three (recommended)** | You see how near the limit you are, that indexing stands still, and that a worker keeps restarting. The second and the third line are built |
| 2. Show none; the two that are built go | The test counts the records by itself. Waiting work shows only as a queue that does not shrink |

Old (D4):
> storage growth by month, queue depth, coverage statistics,

New:
> storage growth by month, the number and bytes of live event revisions, queue depth, how long work has waited while no worker asked for it (once that exceeds a minute), for each kind of work how often its worker ended itself over its leases in the last 300 s with the last reason, coverage statistics,

*Tests:* T97 reads the number from `upms status`; one case with no worker.

### B8. Removing words from a very long note

You remove words from a note. As soon as that is saved, nobody gets the old words any more, and keys already handed out are called back within 2 s. That holds at every size. But first the product must write the cleaned note, and for a very long one this takes time: 1.4 s for a text of 12,000 pieces, 6.6 s for 60,000 and 20 s for 180,000 (measured once each on synthetic texts, on a busy host). **Until then the old words can still be read.** Other barriers wait during that time too. The same happens, for one save, when a very long note that has given way to deletions for 60 s is at last saved itself.

Core §14.2 sets 2 s as a *target* for the acknowledgement. No sentence says when it begins to count.

| Choice | What it means for your data |
| --- | --- |
| **1. Say it openly (recommended now)** | Nothing changes in the program. The README and the command say: if the words must vanish at once from a very long note, delete the note, then save the cleaned text anew. A deletion does not have to write a new text first; it took 0.12 s for 12,000 and 60,000 pieces and 0.12 s for 180,000 |
| 2. Block the old note first, write the cleaned one afterwards | The old words vanish at once at every size. For a while you see neither the old nor the cleaned note. Needs a change of the core (D3), a schema step and new cases for crash, backup and restore |
| 3. Limit how long a note may be for this | Refuses a valid request and does not help notes that exist |

Old (D4):
> The acknowledgement target is 2 s (core §14.2).

New:
> The acknowledgement target is 2 s (core §14.2), counted like the deadline from the barrier commit. The work before that commit is bounded by the size of what the operation itself writes, or of one capture that has given way to barriers for 60 s; it is measured and stated, and beyond 10,000 spans it may exceed 2 s. Until the commit the original can still be released.

*Tests:* one measured redaction of a text with 10,000 and one with 100,000 spans, reported with the time before and after the commit. *Later, if choice 1 is not enough:* two cheaper forms are named and not measured, attaching prepared rows as a partition (F-B14-07) and taking position and time out of the span rows (piece P25, section 7). The 10,000, the 60 s and "stated" are proposals; no parent text has them. The outside review of piece P25 (F-B17-02) holds that the exception after 60 s needs the owner's decision; choice 1 contains it.

### B9. A check that shows a little less than its words (BK-11)

After a restore every service gets a new secret. The evidence demands that each secret "authenticates". Three services run inside `upmsd` and never open a connection, so no program can show it for them the way it does for the others.

| Choice | What it means for your data |
| --- | --- |
| **1. Check those three at the place that verifies secrets (recommended)** | Nothing changes for you. The check covers the secret, not a connection |
| 2. Keep the words | The case cannot be met as written and stays open |

Old (evidence):
> O₂ and every new service secret authenticate;

New:
> O₂ and every new service secret authenticate, a secret whose service opens no connection of its own at the authenticator that serves the connections;

*Tests:* none changes.

## Part C. Open, no wording here

| Point | Texts | Why it is not here |
| --- | --- | --- |
| May only the exit of a worker prove that it dropped its keys? | D4 §13.2; Amendment 4 point 1; S-7, ENC-1 (g) and (i) | Piece P19 found three sentences of Amendment 4 that demand the acknowledgement, and built it so. The simpler form would need them changed. Its report has the wording. Nothing depends on it now |
| Several leases in one registration | D4 §13.2 | Registering takes about 60 % of the time of an index build of short notes. A question of speed, for the scaling study |
| Size and languages of the store of T145 | T145, F-ENV | Amendment 7 |

## Limits

- Written from reports and the ratified text. I ran no test and changed no code. Where a point says what the product does, I read the merged source or a report.
- B2, B5 and B6 need new code, B7 its first line, and B4 a new analyzer identity. Until then the cases named there are not met.
- In B2 I did not check whether the restore can open the archive of step 1 with the recovery key that it has at that moment.
- Core T56 (50 scopes) and the lists of core §§15 and 16 need a D3 revision, not this text.

## What would reopen it

An outside review of pieces P19 and P25 that changes a sentence quoted here; a deletion of a very long note that turns out no faster than its redaction, for example with a full index (B8); a retrieval bench that shows harm from B4; an archive that cannot be read at that step of a restore (B2).
