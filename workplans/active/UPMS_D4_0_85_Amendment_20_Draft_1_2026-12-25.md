# D4 0.85 · Amendment 20, draft 1: small corrections

25 December 2026 · Written by Claude (AI, Opus 5.6), the rule on ages largely in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on five small places** where today's rules are wrong or silent. Nothing stored changes.

| What | What changes for you |
| --- | --- |
| **1. Waiting work** | `upms status` shows how long work has waited. Where the program cannot know this exactly, it says "at least" or "unknown". Work that pauses after a failure stays visible |
| **2. Texts to repair** | The list of notes whose text could not be read may be a few minutes old. A note that is back can still stand on it. The status also shows how many attempts to read a text are stuck |
| **3. A refused save** | If the comparison with similar entries keeps changing while an agent saves an obligation or a decision, the save is refused with that reason. Nothing is saved, and the agent can send it again |
| **4. Chinese searches** | The hint "try two or more characters" gets "three or more for traditional Chinese". Two are too few there |
| **5. Unfinished restore** | The message for a restore that is unfinished or was stopped gets its line in the list of messages |

**Yes (recommended).** The status and the messages then say what is true. **The price:** you will see "at least" and "unknown" more often, above all after a restart. Points 1 and 4 need new code.

**No or blank.** The rules stay. They ask for exact times that the program cannot always know, the hint stays too short, and points 2, 3 and 5 stay unexplained.

**Not part of this vote.** Two questions have a real price and need a text of their own: whether a daily backup that failed is tried again on the same day, and whether an agent is told later that a comparison was incomplete at first. Until then both stay as they are.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The core's Amendment 1 (D-223) is not in use, and nothing here uses it. No file is edited.

**"Old" and "New":** the old text stands exactly once in the named file and is the present text. Where an accepted amendment holds the present words, the old text stands in that amendment's file.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§8.2 step 7, 18, 20, 21 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-18-36, C-21-3; the new rows W-79 to W-81 in §4.10 |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its text of §20, W-53, W-54 |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | the hint in its Text 1 (§9.1) |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its row W-58 |

**Scientific record: none material,** because these are rules for the owner's status, messages and one hint; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE, answered by Text 1.** Codex raised it against D4 §20 and W-53/W-54 (review of P33R): the ratified words ask for exact ages and counts that no record can give.

## Text 1: ages and gaps in the status (§20)

**The problem is real.** Amendment 10 asks for "the time since the oldest such job became due". For a merge, a lost index part or a part dropped in a purge, no record holds that time. After a restart, nobody can know when a worker last asked. "Due" also lets work in a retry pause vanish from the line. The merged program shows an exact age where only a part is known (F-B37-01 to -06).

Old (Amendment 10, its text of §20):
> for each kind of work with a job that is due the time since the oldest such job became due and, from 60 s on, the time since a worker last asked for that kind (since the first due time, if none ever asked), for each kind of work how often its worker ended itself over its leases in the last 300 s

New:
> for each kind of work with outstanding work the age of the oldest and, from 60 s on, the time since a worker last asked for that kind, for each kind of work how often its worker ended itself over its leases in the last 300 s, all by the rules below ("Times of the work lines"),

The rest of the sentence, "with the last reason (`null` at zero), coverage statistics,", stands and follows directly.

Old (D4 §20, its end):
> `hostcheck` (every host-check finding, §16.1).

New:
> `hostcheck` (every host-check finding, §16.1).
>
> **Times of the work lines.** Work is *outstanding* from the moment something makes it necessary until it is done, also while a pause holds it back, after a failed or lost attempt or before a merge. Show held-back work as paused.
>
> *Age.* Date outstanding work from the earliest still unserved input, language change, rebuild request, key rotation or change of eligibility that made it necessary. A failed or lost attempt does not change this time. Where a cause has no recorded time (for example a merge, a lost or outdated index part, or a part that a purge dropped), give the time since the work was first seen still outstanding as a lower bound, or say unknown. A later cause with a recorded time does not hide an earlier one without. If any outstanding work of a kind has an age that is a lower bound or unknown, mark the oldest age of that kind as a lower bound. If no age is known, say unknown.
>
> *Last asking.* If it is certain that no worker ever asked for the kind, count from when its first work became outstanding, by the same rules. After a gap in the history, such as a restart of the service, give only the silence observed since then as a lower bound, or say unknown.
>
> *Ends.* Count the ends that were reported for the last 300 s. While the reports cover only a part of that time, mark the number as partial. While they cover none of it, the number is `null`, "not known". An unmarked zero says that the whole time is covered.
>
> The marks stand in the data and in the text.

Old (Amendment 10, W-53):
> With a controlled clock: no worker, read at 59 s and at 60 s; a worker for one kind only; two due jobs, of which one is finished → the age is then that of the other; a worker that asks and finishes nothing → its asking is recent and the age grows; no due job → nothing is shown. Mutants: finishing one job resets the age; any worker counts for every kind |

New:
> With a controlled clock and a reference that knows every true time. **Basic:** no worker, read at 59 s and at 60 s; a worker for one kind only; two outstanding jobs, of which one is finished → the age is then that of the other; a worker that asks and finishes nothing → its asking is recent and the age grows; no outstanding job → nothing is shown. **Pauses:** an append, a rebuild and a merge, each read while a pause holds it back, alone and beside a younger job that can run → shown as paused, and the age goes on. **Recorded causes:** a corrected language on an old note; a rebuild request; a key rotation; embedding allowed later; two notes of which the later one in order has the earlier time → each age counts from the earliest cause that is still unserved. **No record:** a merge; a lost part, and then a rebuild request while it is still lost; a corrected note whose part an unrelated purge dropped → a lower bound or unknown; a known age beside it is kept and marked. **Restart:** an asking at 0 s, a restart at 50 s, new work at 60 s, read at 200 s → at least 150 s, or unknown. A new instance that no worker ever asked → counted from its first work. **Pass:** every unmarked time equals the reference, no lower bound exceeds it, and where neither holds the line says unknown. Mutants: finishing one job resets the age; any worker counts for every kind; a paused job left out; the request hides the lost part; the note's commit used after the purge; the silence after the restart given without a mark |

Old (Amendment 10, W-54):
> No end; three ends for two reasons; 300 s later → `0` and `null`; 3 and the last reason; `0` and `null`. Mutant: another kind of exit counted |

New:
> **Reports cover the 300 s:** no end; three ends for two reasons; 300 s later → `0` and `null`; 3 and the last reason; `0` and `null`, all unmarked. **A gap:** the service has started and no worker has asked yet → `null`; service and worker start anew 1 s after an end, and the first report is empty → `0` marked as partial, and `null`; then one end → 1 marked as partial, and its reason; 300 s of reports without a gap → unmarked again. **Pass:** no unmarked number differs from the ends that the harness caused. Mutants: another kind of exit counted; an empty first report taken as an unmarked zero |

*Kept and shown:* only marks and "paused" are new. What was observed may live in memory; after a restart the gap is named. *For* the owner: "Does work stand still?" *Ordered:* the lines by D-221, the marks with this vote.

## Text 2: the repair list and the hanging reads (§§8.2, 21)

**The problem is real, but small.** D4 §8.2 says that a lost text "is listed for repair". It says neither where the list is shown nor when a text leaves it. The program looks again every 5 minutes, so that a hanging disk cannot stop the status (F-B33-06). It also shows a number of hanging reads that no text defines (F-B33-10, its second half).

Old (D4 §8.2 step 7):
> otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2).

New:
> otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2). `upms status` shows this list to the owner as the last look left it and reads no payload for it. A text leaves the list when it is repaired, or at a later look that can read it. The looks are 5 min apart (**initial default**), and more if the disk hangs, so the list can still name a text that is back.

Old (D4 §21):
> | What is unprocessed or unavailable? | Coverage `processing` and `availability` (§10.5) |

New:
> | What is unprocessed or unavailable? | Coverage `processing` and `availability` (§10.5). For the owner also `upms status`: the texts listed for repair (§8.2), and, while there is one, the number of hanging reads with its limit. These are the payload reads of the deferred language detection (§8.3) that this run of the service stopped waiting for and that have not ended; no other read is counted |

Old (evidence, C-21-3):
> | C-21-3 | Coverage `processing`/`availability` answer what is unprocessed | O4 |

New:
> | C-21-3 | Coverage `processing`/`availability` answer what is unprocessed; for the owner also the repair list and the hanging reads in `upms status` | O4, W-79 |

Evidence §4.10 adds:

> | W-79 | §§8.2, 21 | The repair list and the hanging reads | Make two texts unreadable and start → both read `payload_unavailable` and are listed. Make one readable again and read the status before the next look → still listed. After the look → gone, and the other stays. Repair the other with the kit → gone at once. Without the online replica, let every payload read hang and read the status → it answers with the last list and starts no payload read. For the deferred detection let all reads up to the limit hang, and beside them one read of another kind → the number equals the limit; end one → one less; end all → no number. **Pass:** the list equals the harness's own record as of the last look, and the number equals the reads it holds. Mutants: the status reads a payload; a text leaves the list unread and unrepaired; a text that is back never leaves; the other read counted |

*Kept and shown:* the list, as before, and the number of hanging reads; both exist in the merged program. *For* the owner: "What is unavailable?" *Ordered:* yes (core §17.2).

## Text 3: a key offer whose comparison keeps changing (§18)

**The problem is real.** The program compares a new key with stored label vectors before the commit. If another vector is there at the commit, it prepares the offer again, a few times, and then refuses. The refusal reaches an agent as `processing_deferred{reason: comparison_changed}`. §18 allows that code only for a saturated queue.

Old (D4 §18):
> asked for while the processing queue is saturated (§16); nothing was started |

New:
> asked for while the processing queue is saturated (§16); nothing was started. Also, with the reason `comparison_changed`, a call for a key offer (§12.1 item 1) if at each of its tries the stored label vectors that it had compared, of records that the caller may read, were no longer the same at its commit. No offer is stored, the refusal is not the request's result (§6.2), and the same request may be sent again |

The name stays: it says what happened and names no record.

Old (evidence, C-18-36):
> | C-18-36 | `processing_deferred` | Q4-6 |

New:
> | C-18-36 | `processing_deferred` | Q4-6, W-80 |

Evidence §4.10 adds:

> | W-80 | §§12.1, 18 | A comparison that keeps changing | Publish the missing vector of a readable candidate, and separately that of the named key, between comparison and commit, once → an offer that names the match. Change the candidate's vector at every try → `processing_deferred{reason: comparison_changed}`, and no offer, stored result, release of an offer or log entry. Send the same request again without the change → an offer that names the match. Change only the vector of a record that the caller may not read, at every try → the same answer as without that record. **Pass:** each as stated, and the refusal carries no key, record or number. Mutants: the refusal stored as the result; the offer committed with the old comparison; the hidden vector counted |

*Kept and shown:* nothing new is kept. *For* the agent: "Was it saved?"

## Text 4: the hint for Chinese fragments (Amendment 12)

**The problem is real.** Since Amendment 13 the rule on parts of Chinese words also covers a note corrected to traditional Chinese (`Hant`), whose shortest unit is three characters. A search for "部署" there is reported as not evaluated, with a hint to try two or more. The reader has just done that.

Old (Amendment 12, Text 1, §9.1):
> Try two or more consecutive Chinese characters within one passage."

New:
> Try two or more consecutive Chinese characters within one passage, or three or more for text marked as traditional Chinese."

The hint is one fixed sentence in every case, so it does not tell which note caused it.

Old (Amendment 13, W-58):
> Require unknown for that span and no hit from the negation.

New:
> Require unknown for that span, no hit from the negation, and the hint of §9.1 with its words on traditional Chinese, in data and text. Then follow the hint: ‘續部署’ on the corrected ‘後續部署’ fixture must hit without a hint.

W-56 asks for "the added sentence" and needs no change of its own: it now means the longer one. Its pass condition is the exact sentence, in data and text.

*Kept and shown:* the hint, about ten words longer. *For* any reader of an answer: "How do I ask better?" *Ordered:* D-224, vote 1.

## Text 5: `restore_incomplete` (§18)

**The problem is real.** §18 calls every error "a typed code with fields" and lists them. This is the only code of the program without a row. It is in use for restores that are unfinished or were stopped by a check.

Old (D4 §18):
> | `restore_unresolved` | A scope contained after restore because an operation entry's outcome could not be established (§14.4) |

New:
> | `restore_unresolved` | A scope contained after restore because an operation entry's outcome could not be established (§14.4) |
> | `restore_incomplete{restore_id?, step?, reason?, cause?}` | A restore that is not finished, or that a check stopped. An instance whose restore is not finished serves no memory (§14.4). Also a request that arrives while a restore is about to replace the instance, and a start, `init` or restore command while another process holds the instance (`instance_running`). `step`, `reason` and `cause` are words of a fixed list, without content |

Evidence §4.10 adds:

> | W-81 | §§14.4, 18 | A restore that is not finished | Stop a restore while it loads, then start the instance → refused with `restore_incomplete`, the restore's identity and the step; no read, search or capture is served. Send a request while a restore is about to replace the live instance → `restore_incomplete`, and nothing is read or changed. Start a second `upmsd` and a restore command beside a running instance → `restore_incomplete{reason: instance_running}`; the running one goes on, unchanged. Let a check fail on a file whose path holds a marker word → the marker is in no field and no line. **Pass:** each as stated. Mutants: a half-loaded instance opened; the system's own error text passed on; the second start ends the first |

*Kept and shown:* nothing new. *For* the owner: "Why does it not start?" *Ordered:* yes, the list of §18 is meant to be complete.

## Left out, because today's words settle it

**F-P36R3-01, "tenant owner" against scope owner (§14.6).** The text is right and says what the core says (§12.7: an unproven restore serves "only the tenant owner"). This slice has one human user (§4.1) and one personal scope per user (§5.2). So the owner of every scope that the product can make is the tenant owner, and the program's narrower question gives the same answer. The difference shows only in a test scope that belongs to a service. It is a matter for the code: before a second scope owner can exist, `authz.containment` must ask for the tenant owner.

## Needs its own text

| Question | The choice, in one sentence |
| --- | --- |
| **A daily backup that failed** (F-B33-10, §14.5) | After a failed run, wait for the next day as the program does now, with the warning standing, or try again the same day, which protects sooner but builds the whole archive and uploads it again at each try? |
| **The first limitation of a key offer** (P42, question 1, §12.1) | Keep with the offer which candidates could not be compared, so that a repeat says so too, or leave it as now, where a repeat can look more complete than its comparison was? |

*On the first:* §14.5 says what happens to a run that was *missed*, not to one that *failed*. §23 leaves the pace of retries to the code, but not whether the day's backup may be given up. Three cases differ today, as I read `trigger_status` and `tick`: a failed run waits for the next slot, an interrupted one is tried after a minute, and one refused for disk space is tried again each minute. I recommend trying again the same day with growing pauses. The text should follow Amendment 19, whose record of attempts it needs.

*On the second:* an existing test demands today's behavior, and a stored list of candidates must not give away hidden records.

## The read-through

I searched D4, evidence, the core and the accepted amendments for the words of each change.

| Words | Found, and left because it fits |
| --- | --- |
| "due", "oldest", "last asked", "ends" | Amendment 10, page "Defaults", e and f; core §9.5; X25; C-20-6. "Due" for commitments and deletions is another matter |
| "listed for repair", "repair" | D4 §20 (`repair-payloads`), §8.2 (the owner's repair), C-8.2-14, -15, -17, X26, Q4-3 |
| `processing_deferred` | Q4-6; §16 "reports deferred processing". Amendment 9 A2 gives a busy language identifier its own code, and that stays |
| The hint | Amendment 12: W-56 and its owner page, which does not quote it; Amendment 13: Text 4, W-58. Amendment 10, question 3, already says that traditional notes need three characters |
| `restore_incomplete` | Nowhere in D4 or evidence. `restore_unproven`, `restore_unresolved` and `scope_contained` keep their meaning |

**With the open drafts.** None changes an old text used here. Amendment 16, draft 11, replaces "with the last reason (`null` at zero), coverage statistics," in the same sentence of §20; Text 1 ends just before it, so either order works. Amendments 14, 15, 16 and 19 change other rows of §18, and Amendment 14 other steps of §8.2. Nothing here touches §14.

## Limits: what is not proved

- I ran no product test and measured nothing. What the program does is read from the merged source and the reports.
- **Not built:** Text 1, but for parts, and the new sentence of Text 4. Texts 2, 3 and 5 describe the merged program as I read it; W-79 to W-81 have not been run as written.
- **Changed clocks (F-B37-04).** Ages rest on recorded commit times. If the machine's clock was set in between, an age can be wrong without a mark. Text 1 does not settle this.
- **"Kind of work"** stays as in Amendment 10. The program reads it as one lane of the index worker.
- **Status with the online replica.** It still reads the files of the mirror, so a hanging mirror can hold it up (report of P42, "Not done", 2). W-79 therefore runs without the replica.
- **Cost of the status (F-B37-08).** With many waiting spans the status reads for about a second. No text gives it a limit, and this one adds none.
- **A restore that waits for its log.** To a request the program then answers `restore_unproven`, while the status says `restore_incomplete`. Text 5 does not decide between them; restores during an outage are the subject of Amendment 17.
- No row was added to Appendix B for `restore_incomplete`, so its counts stay; W-81 names §18.

## Change map

This is the first draft.

| Text | Source | Mine besides |
| --- | --- | --- |
| 1 | The §20 wording in the review of P33R, F-B37-01 to -06; the proposal in Claude's review of P33 | "A later cause … does not hide an earlier one"; `null` while the reports cover nothing, as the program has it; the pass conditions |
| 2 | P42, question 3; F-B33-06; F-B33-10, second half | the wording |
| 3 | P42, question 2; F-B33-07 | the wording |
| 4 | P43, question 1 | the wording |
| 5 | the list of codes in the program against §18 | the wording |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_Increment_16c_Boost_P33_Claude_Review_2026-12-25.md` | `26cb82dfe4cbb0cef6282161143d2c4673590ac8f7052437a182000699cd5b34` |
| `UPMS_Increment_16c_Boost_P33R_Report_2026-12-25.md` | `3e31f2212a22b480ed84a0b88bdf7539aeffd49d97f265437b3c3a9e4f8e338d` |
| `UPMS_Increment_16c_Boost_P33R_Sol_Review_2026-12-25.md` | `f1d40b09b96748fe479d18b6a81ad38b5352dab71b33801eb143ec76d817c51b` |
| `UPMS_Increment_16c_Boost_P36R3_Report_2026-12-25.md` | `3642d392d6eeaafd6d5bc8954b9033c7ea521c85af4190a6fcd2437f6cfcf55b` |
| `UPMS_Increment_16c_Boost_P37R3_Report_2026-12-25.md` | `8b7875cd3bb7345a6b8094a7bdd14e8a8d5a1ae2f7307870506373385e6e50af` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
| `UPMS_Increment_16c_Boost_P42_Report_2026-12-25.md` | `ec18255bf6ae82a8a28ae5199f722c9a16e438ff9c2071807fe7e402d4f932d1` |
| `UPMS_Increment_16c_Boost_P43_Report_2026-12-25.md` | `fc4555acffc6739b6190d7b9944dbd39f54c4288c745b600681c607da9e366cf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core, read only) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
