# D4 0.85 · Amendment 20, draft 2: small corrections

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** It replaces draft 1, which did not pass review. An author cannot accept its own text: Codex checks it, then you decide.

# For you

**Two votes, on four small places** where today's rules are wrong or silent. Nothing stored changes.

## Vote 1: what the status, a refusal and a hint say

| | What changes for you |
| --- | --- |
| **Waiting work** | `upms status` shows how long work has waited. Where the program cannot know this exactly, it says "at least" or "unknown". Work that pauses after a failure stays visible |
| **A refused comparison** | Before saving an obligation or decision, the agent asks for similar keys. If their comparison keeps changing, it gets a refusal and can try again. No offer, obligation or decision is saved by the refused attempt |
| **Chinese searches** | The hint "try two or more characters" gets "three or more for traditional Chinese". Two are too few there |

**Yes (recommended).** **The price:** Waiting work can show "at least" or "unknown," and earlier worker exits can show as only partly counted. A clock change can still affect the ages. New code is needed.

**No or blank** leaves the current rules in force.

## Vote 2: the list of texts to repair

Status lists notes whose text failed its last check. A note can stay on the list after it comes back. Checks normally run every five minutes. **A stuck disk can keep the list old for as long as it is stuck.** Status also counts unfinished text reads that the language detector stopped waiting for.

**Yes (recommended).** You get a repair list without waiting for its text checks. **The price:** the list can be stale for as long as a check is stuck.

**No or blank** leaves the current startup repair list rule and leaves the display and recheck policy open.

## Not part of these votes

Shall a daily backup that failed be tried again on the same day? Shall an agent be told later that a comparison was incomplete at first? Those two questions remain open. The current failed-backup warning stays visible. A repeat of an offer can still leave out a warning that some labels could not be compared. A later rule must show a material limit without revealing hidden records.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the votes. **Vote 1 ratifies Texts 1, 3 and 4; vote 2 ratifies Text 2.** Neither needs the other. Draft 1 also had a Text 5, on `restore_incomplete`; it left, because Amendment 17 owns the restore. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The core's Amendment 1 (D-223) is not in use, and nothing here uses it. No file is edited.

**"Old" and "New":** the old text stands exactly once in the named file and is the present text. Where an accepted amendment holds the present words, the old text stands in that amendment's file.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§18, 20 (vote 1); 8.2 step 7, 21 (vote 2) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-18-36 (vote 1), C-21-3 (vote 2); the new rows W-79 (vote 2) and W-80 (vote 1) in §4.10 |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its text of §20, W-53, W-54 |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | the hint in its Text 1 (§9.1) |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its row W-58 |

**Scientific record: none material,** because these are rules for the owner's status, messages and one hint; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE SC-A20-01, answered by Text 1.** Codex raised it against D4 §20 and W-53/W-54 (review of P33R, carried into review 1): the ratified words ask for exact ages and counts that the kept records cannot always give.

## Text 1: ages and gaps in the status (§20)

**The problem is real.** Amendment 10 asks for "the time since the oldest such job became due". For a merge, a lost index part or a part dropped in a purge, no record holds that time. After a restart, nobody can know when a worker last asked. "Due" also lets work in a retry pause vanish from the line. The merged program shows an exact age where only a part is known (F-B37-01 to -06).

Old (Amendment 10, its text of §20):
> for each kind of work with a job that is due the time since the oldest such job became due and, from 60 s on, the time since a worker last asked for that kind (since the first due time, if none ever asked), for each kind of work how often its worker ended itself over its leases in the last 300 s

New:
> for each kind of work, by the rules below ("Times of the work lines"), the age of its oldest outstanding work, the time since a worker last asked for it, and how often its worker ended itself over its leases in the last 300 s

The rest of the sentence, "with the last reason (`null` at zero), coverage statistics,", stands, follows directly and says the same as the rules.

Old (D4 §20, its end):
> `hostcheck` (every host-check finding, §16.1).

New:
> `hostcheck` (every host-check finding, §16.1).
>
> **Times of the work lines.** Work is *outstanding* from the moment something makes it necessary until it is done, also while a pause holds it back, after a failed or lost attempt or before a merge. Show held-back work as paused.
>
> *Age.* Date outstanding work from the earliest still unserved input, language change, rebuild request, key rotation or change of eligibility that made it necessary. A failed or lost attempt does not change this time. Where a cause has no recorded time (for example a merge, a lost or outdated index part, or a part that a purge dropped), give the time since the work was first seen still outstanding as a lower bound, or say unknown. A later cause with a recorded time does not hide an earlier one without. Give the exact oldest age when all outstanding ages of that kind are established. Otherwise give the greatest established age or lower bound as a lower bound, or say unknown if neither exists.
>
> *Last asking.* Use the last observed request for that kind if there is no gap after it. If it is certain no worker has ever asked, use when its first work became outstanding. Show a known silence from 60 s on. If a gap, such as a restart of the service, prevents knowing the last request, give only uninterrupted observed silence of at least 60 s as a lower bound, or say unknown while it is shorter. A new observed request ends this uncertainty.
>
> *Ends.* For each kind, count lease ends in the reported portion of the preceding 300 s and give the last reported reason, or `null` if no end was reported. A report must establish the interval it covers. An empty report alone does not establish coverage of earlier time. While the reports cover only a part of that time, mark the number as partial. While they cover none of it, the number is `null`, "not known". An unmarked zero says that the whole time is covered.
>
> The marks stand in the data and in the text. These work lines describe owner status. Their ages assume a stable clock across the times used. A clock step can make the displayed subtraction wrong. The rules do not change dispatch or search coverage.

Old (Amendment 10, W-53):
> With a controlled clock: no worker, read at 59 s and at 60 s; a worker for one kind only; two due jobs, of which one is finished → the age is then that of the other; a worker that asks and finishes nothing → its asking is recent and the age grows; no due job → nothing is shown. Mutants: finishing one job resets the age; any worker counts for every kind |

New:
> With a controlled clock and a reference that knows every true time. **Basic:** no worker, read at 59 s and at 60 s; a worker for one kind only; two outstanding jobs, of which one is finished → the age is then that of the other; a worker that asks and finishes nothing → its asking is recent and the age grows; no outstanding job → nothing is shown. **Pauses:** an append of new text, a requested rebuild and a merge, each read while a pause holds it back, alone and beside a younger job that can run → each shown as paused; the age of the append and of the rebuild goes on exactly, that of the merge by "No record". **Recorded causes:** a corrected language on an old note; a rebuild request; a key rotation; embedding allowed later, with its model present all the time; two notes of which the later one in order has the earlier time → each age counts exactly from the earliest cause that is still unserved. **No record:** a merge, and a lost part, each alone → unknown, or a lower bound no greater than the reference. The part lost at 10 s, a rebuild requested at 100 s while it is still lost, read at 160 s → at least 60 s; a greater bound up to 150 s is right too. A note that waits for its corrected language while an unrelated purge drops its earlier part → the time since the correction, unmarked only if the service still knows that the part had held the note, otherwise a lower bound or unknown; never the time since the note's commit. **Restart:** an asking at 0 s, a restart at 50 s, new work at 60 s; read at 100 s → unknown, read at 200 s → at least 150 s (a service that kept the asking over the restart shows 100 s and 200 s exactly). After the restart case observe a new request, and 60 s later require an exact 60 s for that kind alone. A new instance, not restarted, that no worker ever asked → counted exactly from its first work. **Pass:** In status data and text, require exact ages when supported and the greatest supported lower bound when an older age is unknown. An age is supported by a recorded cause; what the service first saw may raise a bound, and need not. Fail an unmarked value for an unrecorded cause even if it happens to equal the reference age. No lower bound exceeds the reference. At 59 s of known silence require no silence line; at 60 s require it. Mutants: finishing one job resets the age; any worker counts for every kind; a paused job left out; the request hides the lost part; the note's commit used after the purge; the silence after the restart given without a mark; every known age marked as a bound |

Old (Amendment 10, W-54):
> No end; three ends for two reasons; 300 s later → `0` and `null`; 3 and the last reason; `0` and `null`. Mutant: another kind of exit counted |

New:
> **Reports cover the 300 s:** no end; three ends for two reasons; 300 s later → `0` and `null`; 3 and the last reason; `0` and `null`, all unmarked. Ends for one kind of work only → the other shows `0` and `null`. **A gap:** the service has started and no worker has asked yet → the number is `null`. Service and worker start anew 1 s after an end. Make the first empty report cover a nonempty interval after restart → `0` marked as partial, and `null`; then one end → 1 marked as partial, and its reason; 300 s of reports without a gap → unmarked again. Require the partial mark in data and text. Also replace only the worker while keeping earlier reports. Retain the observed ends and mark any interval the reports do not cover. **Pass:** no unmarked number differs from the ends that the harness caused in the 300 s, and none is marked while the reports cover them whole. Mutants: another kind of exit counted; an empty first report taken as an unmarked zero; every number marked as partial; the earlier ends lost with the worker |

*Kept and shown:* only marks and "paused" are new. What was observed may live in memory; after a restart the gap is named. *For* the owner: "Does work stand still?" *Ordered:* the lines by D-221, the marks with this vote.

## Text 2: the repair list and the hanging reads (§§8.2, 21)

**The problem is real, but small.** D4 §8.2 says that a lost text "is listed for repair". It says neither where the list is shown nor when a text leaves it. The program looks again every 5 minutes, apart from the status, so that a hanging disk cannot stop the status (F-B33-06). The same disk can stop the looking, and then the list stays as it was for as long as the disk hangs. It also shows a number of hanging reads that no text defines (F-B33-10, its second half).

Old (D4 §8.2 step 7):
> otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2).

New:
> otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2). For the owner, status labels the repair list as last checked and shows it without opening payloads. Recheck in the background at an initial interval of five minutes. A stalled check can leave the list stale until a check completes. Remove a listed payload after verified repair or a recheck that reads the recorded bytes. Only still-eligible entries may be repaired.

Old (D4 §21):
> | What is unprocessed or unavailable? | Coverage `processing` and `availability` (§10.5) |

New:
> | What is unprocessed or unavailable? | Coverage `processing` and `availability` (§10.5). For the owner also `upms status`: the texts listed for repair (§8.2), and, while there is one, the number of hanging reads with its limit. These are the payload reads of the deferred language detection (§8.3) that this run of the service stopped waiting for and that have not ended; no other read is counted |

Old (evidence, C-21-3):
> | C-21-3 | Coverage `processing`/`availability` answer what is unprocessed | O4 |

New:
> | C-21-3 | Coverage `processing`/`availability` answer what is unprocessed; for the owner also the repair list and the hanging reads in `upms status` | O4, W-79 |

Evidence §4.10 adds:

> | W-79 | §§8.2, 21; Q4-3 | The repair list and the hanging reads | Without the online replica and with a controlled clock. **List.** Make an archive, then make three texts unreadable and start → each reads `payload_unavailable` and is listed, and the list is labeled as last checked. Compare status to the harness's last successful observations, updated immediately for verified kit repairs. Make the first readable again and read the status before the next check → still listed; after the check that is due within five minutes → gone, and the others stay. A read of the wrong bytes must leave the item listed: put them in the place of the second, and check again. Repair the third with the kit between two checks → gone at once. Then make the second readable, hold a recheck beyond five minutes and require status to answer with the cached list without opening a payload for it. Release the held check and verify the updated list. **Reads.** Hold one deferred read before its wait expires and require it to count only after the service gives up waiting. Let the deferred reads hang up to the limit, and beside them one read of another kind → the number equals the limit. Check the reported limit alongside the hanging-read counts. End one → one less; end all → no number. The status of another person shows neither the list nor the number. **Pass:** each as stated, in data and text. Mutants: the status opens a listed payload; a text leaves the list on a failed or wrong read; a text that is back never leaves; a kit repair waits for the next check; no label; the other read counted; a read counted while the service still waits for it |

*Kept and shown:* the list with its label, and the number of hanging reads. The label is new; the rest exists in the merged program. *For* the owner: "What is unavailable?" (core §17.2). *Ordered:* the display goes with vote 2.

## Text 3: a key offer whose comparison keeps changing (§18)

**The problem is real.** The program compares a new key with stored label vectors before the commit. If a vector that it did not compare is there at the commit, it prepares the offer again, a few times, and then refuses. The refusal reaches an agent as `processing_deferred{reason: comparison_changed}`. §18 allows that code only for a saturated queue.

Old (D4 §18):
> asked for while the processing queue is saturated (§16); nothing was started |

New:
> asked for while the processing queue is saturated (§16); nothing was started. For a new key offer (§12.1 item 1), prepare the comparison again if, at commit, an eligible candidate or the named key has a usable stored label-vector version the attempt did not compare, including a vector that was absent at preparation. If this happens on every attempt within the finite retry limit, return `processing_deferred` with reason `comparison_changed`. Commit no offer, terminal request binding or result, offer release, or recovery-log operation for the attempt. The same request ID and logical arguments may be sent again under §6.2. Apply the normal rules for sending and accounting for the refusal (§§10.10, 13.1). |

The name stays: it says what happened and names no record.

Old (evidence, C-18-36):
> | C-18-36 | `processing_deferred` | Q4-6 |

New:
> | C-18-36 | `processing_deferred` | Q4-6, W-80 |

Evidence §4.10 adds:

> | W-80 | §§6.2, 10.10, 12.1, 13.1, 18; C-13.1-7, -8 | A comparison that keeps changing | Use candidates that only their vector shows as similar. **Once.** Between comparison and commit publish the missing vector of a readable candidate, on a second copy replace it by one that matches, and on a third publish that of the named key → an offer that names the match, and one offer in all. **Every time.** On separate copies exhaust the bounded retries by publishing or replacing a readable candidate's usable vector, and then the named key's, between each preparation and its commit check → `processing_deferred{reason: comparison_changed}`. Verify the refusals create no offer, terminal request binding or result, offer release, or recovery-log operation. Through an agent session require the normal size-only entry before sending the refusal. **Again.** Send the same request without the change → an offer that names the match, its one stored result. **Hidden.** Change only the vector of a record that the caller may not read, between each preparation and its commit check → at equal work the same answer as without that record. **Pass:** each as stated; the refusal comes after finitely many tries and carries no key, record or number of records. Mutants: the refusal stored as the result; the offer committed with the old comparison; a vector that was absent at preparation ignored; the named key left out of the check; the hidden vector counted; the size-only entry left out; tries without end |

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
> Require unknown for that span, no hit from the negation, and the exact hint sentence of §9.1, in data and text. Then follow the hint: ‘續部署’ on the corrected ‘後續部署’ fixture must hit without a hint.

W-56 asks for "the added sentence" and needs no change of its own: it now means the longer one.

*Kept and shown:* the hint, about ten words longer. *For* any reader of an answer: "How do I ask better?" *Ordered:* D-224, vote 1.

## Left out, because today's words settle it

**F-P36R3-01, "tenant owner" against scope owner (§14.6).** The text is right and says what the core says (§12.7: an unproven restore serves "only the tenant owner"). This slice has one human user (§4.1) and one personal scope per user (§5.2). So the owner of every scope that the product can make is the tenant owner, and the program's narrower question gives the same answer. The difference shows only in a test scope that belongs to a service. It is a matter for the code. The code must use the tenant-owner rule. The mismatch has been shown in a service-owned test scope, and reach through the supported single-owner slice has not been shown.

## Needs its own text

| Question | The choice, in one sentence |
| --- | --- |
| **A daily backup that failed** (F-B33-10, §14.5) | After a failed run, wait for the next day as the program does now, with the warning standing, or try again the same day, which protects sooner but builds the whole archive and uploads it again at each try? |
| **The first limitation of a key offer** (P42, question 1, §12.1) | Keep with the offer which candidates could not be compared, so that a repeat says so too, or leave it as now, where a repeat can look more complete than its comparison was? |

*On the first:* §14.5 says what happens to a run that was *missed*, not to one that *failed*. §23 leaves the pace of retries to the code, but not whether the day's backup may be given up. Three cases differ today, as I read `trigger_status` and `tick`: a failed run waits for the next slot, an interrupted one is tried after a minute, and one refused for disk space is tried again each minute. I recommend trying again the same day with growing pauses. The text should follow Amendment 19, whose record of attempts it needs.

*On the second:* an existing test demands today's behavior. It is another matter than W-80, which tests the race before the commit. D1 F-46 bears on it, and a list of candidates is only one design.

## The read-through

I searched D4, evidence, the core and the accepted amendments for the words of each change.

| Words | Found, and left because it fits |
| --- | --- |
| "due", "oldest", "last asked", "ends" | Amendment 10, page "Defaults", e and f; core §9.5; X25; C-20-6. D4 §10.5 and C-10.5-10 measure the oldest waiting span that a search counts, from its commit; the work lines measure another thing. "Due" for commitments and deletions is another matter |
| "listed for repair", "repair" | D4 §20 (`repair-payloads`), §8.2 (the owner's repair), C-8.2-14, -15, -17, X26, Q4-3 |
| `processing_deferred` | Q4-6; §16 "reports deferred processing". Amendment 9 A2 gives a busy language identifier its own code, and that stays |
| The hint | Amendment 12: W-56 and its owner page, which does not quote it; Amendment 13: Text 4, W-58. Amendment 10, question 3, already says that traditional notes need three characters |
| "log entry", "size-only" | D4 §§10.10, 13.1, C-13.1-7 and -8: the refusal of Text 3 is accounted for like every other |

**With the open drafts** (11 draft 8, 14 draft 11, 15 draft 8, 16 draft 11, 17 draft 4, 19 draft 3, 21 draft 1). None changes an old text used here. Amendment 16 replaces "with the last reason (`null` at zero), coverage statistics," in the same sentence of §20; Text 1 ends just before it, so either order works. Amendment 15 adds a sentence at another place of W-58. Amendments 14, 15, 16 and 19 change other rows of §18, and Amendment 14 other steps of §8.2. Nothing here touches §14.

## Limits: what is not proved

- I ran no product test and measured nothing. What the program does is read from the merged source and the reports.
- **Not built:** Text 1, but for parts; the label of Text 2; the new sentence of Text 4. The rest of Texts 2 and 3 describes the merged program as I read it. W-79 and W-80 have not been run as written.
- **Changed clocks (F-B37-04)** stay open. Text 1 says that a step of the clock can make an age wrong; no test here steps the clock.
- **"Kind of work"** stays as in Amendment 10. The program reads it as one lane of the index worker.
- **Status with the online replica.** It still reads the files of the mirror, so a hanging mirror can hold it up (report of P42, "Not done", 2). W-79 therefore runs without the replica.
- **Cost of the status (F-B37-08).** With many waiting spans the status reads for about a second. No text gives it a limit, and this one adds none.
- **`restore_incomplete`** still has no row in §18. That goes to Amendment 17.

## Change map

**Draft 1 to draft 2.** The repairs of review 1, word for word except where the second table says otherwise. Code marks were added.

| Finding | Where |
| --- | --- |
| SC-A20-01, F-A20-01 | Text 1: *Age*, *Last asking*, *Ends*; W-53, W-54 |
| F-A20-02 | Text 2: §8.2, W-79; vote 2 |
| F-A20-03 | Text 3: §18, W-80 |
| F-A20-04, -05 | with Text 5 to Amendment 17: its row of §18, W-81, T10 (e), C-18-37, row 5 of the page |
| F-A20-06 | "For you" |
| F-A20-07 | "Not part of these votes"; "Left out" |
| F-A20-08 | the end of §20's rules; Limits |

| Departure from the review's words | Reason |
| --- | --- |
| §20: "with the last reason (`null` at zero)," is not deleted | Amendment 16, draft 11, uses these words as its old text; without them it could not be put in. The sentence before is built anew, so the phrase is no longer detached, and it says the same as *Ends* |
| §20, *Last asking*: "such as a restart of the service" added; "or say unknown" is "or say unknown while it is shorter" | The first keeps draft 1's example. Without the second, a service that always says unknown would pass |
| W-53: "After the restart case …" and "Fail a mutant …" stand under **Restart** and under the mutants | One place each |
| W-79: "Make the second readable" before the held check | "Verify the updated list" needs a change to show |
| W-80: "Keep the same-request retry and hidden-only control" is carried out, not quoted | It is an instruction |
| Page: "Yes to 1, 3, 4 and 5 as revised?" and row 5 are out; the rows have no numbers | Text 5 left, and there are two votes |
| Page: "until a check finishes" is "for as long as it is stuck" | The same, said more plainly |

**Mine, from reading it as a builder and as a tester:**

| Where | What could go wrong | Now |
| --- | --- | --- |
| W-53, purge | A right service that still knows the correction's time shows it exactly and would have failed | Exact, or marked; never the note's commit |
| W-53, "supported" | A tester could not tell which bound is demanded | A recorded cause supports; a first sight may raise the bound. The lost part has numbers: at least 60 s, at most 150 s |
| W-53, merge in a pause | "The age goes on" cannot hold for a merge without a record | It follows "No record" |
| W-53, restart | "At least 150 s, or unknown" let the lazy answer pass | Unknown at 100 s, at least 150 s at 200 s; exact for a service that kept the asking |
| W-53, embedding | Without a model the start of the work is not on record, so an exact age could not be asked | The model is present all the time |
| W-54 | Ends of one kind shown for both, or every number marked, would have passed | A case for two kinds, and "none is marked while …" with its mutant |
| W-79 | A list without its label, or shown to another person, would have passed | Both are tested |
| W-80 | A candidate that its words already match would hide a wrong comparison; endless tries would have passed | Only the vector shows the match; finitely many tries |
| W-58 | "Words on traditional Chinese" left the sentence open | The exact sentence |

**Sources of draft 1:** Text 1, the §20 wording in the review of P33R and the proposal in Claude's review of P33; Text 2, P42, question 3, F-B33-06 and F-B33-10; Text 3, P42, question 2, and F-B33-07; Text 4, P43, question 1.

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
| `UPMS_D4_0_85_Amendment_20_Draft_1_2026-12-25.md` | `43c0636b2e36626cb0ea561ee1b36a249ad3b1a99c16b5cc279dfc7ad81d4f2c` |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_1_2026-12-25.md` | `1be1e2752b6c7ee30073a8eb0ed3f93c94b2cef90d95b281d15cd3f5ca60c516` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core, read only) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
