# D4 0.86 and evidence 1.90 · Amendment 4, draft 1: own tagged records, the words of searches, who opened a backup

27 December 2026 · SSDP 7.2.1 · D3 (core, annex), D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed earlier wordings of these three subjects as votes 1a/b, 3a/b and 11 of Amendment 2, draft 4: NO-PASS (F-A2d-19, -20, -21). This draft answers those findings and has not been reviewed itself. An author cannot accept its own text.

**How to vote.** Each row is one vote. A yes adopts words. It accepts no program and closes no evidence row.

| Vote | What it says | Text | If it waits |
| --- | --- | --- | --- |
| 1 | the owner can delete an own tagged record | core §12.3, AC1; D4 §§7.1, 7.2, 12.6, R-12; X11, X14 | **harm:** such a record can never be deleted directly |
| 2a | each deletion says that the words of searches stay | D4 §12.6 | **harm:** the owner is not told what is left |
| 2b | a deletion ends the words of a search | annex R3; D4 §§5.2, 6.2, 9.2, 10.1, 12.5, 12.6, 14.1, R-43 | **harm:** deleted words stay stored |
| 3 | which backups a restore opened | core §12.4; D4 §§5.2, 14.1, 14.4 | the core asks for a record that nobody keeps, as today |

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` (D-243) | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` (D-243) | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Each old text stands exactly once in its file. Amendment 2 (draft 5) and Amendment 3 (draft 2) are proposals. They have no old text in common with this one, and every order gives the same result (checked by script). Each vote stands without them and without the others here. New W rows go below the last W row, new rows of Appendix B after the last row of their section. Numbers used: W-99, W-101, W-113, W-114. Profile 0.61 is not touched.

## 1. The owner deletes an own tagged record (F-CF-01, F-A2d-19)

**What is wrong.** Core §12.3 lets the owner of an item delete it. But no tag is defined in this slice, so every tag bars everyone. The owner of a tagged record cannot delete it directly, a deletion of the whole scope leaves it out without a word, and no operation takes the tag back. D4 alone cannot repair this: core §12.3 limits the preview to "what they may read", and AC1 forbids to tell that the record exists.

**The narrow rule.** This slice has "one human user (the owner)" (D4 §4.1). So a tag hides nothing from another person. One reader, the authenticated tenant owner by direct entry, may select a tagged record by its revision or with its scope, and sees identity and kind. Three things stay as they are:
- A selection **by tag** would tell which records carry it. It needs ordinary read, so today it finds nothing.
- What the owner confirmed is what was shown. A first tag turns a text into "restricted", so it needs a new confirmation.
- D-205 B8 goes on for agent sessions, and for whatever is withheld for another reason than a tag.

**Place.** Core §12.3, Preview.

Old:
> The request commits only after confirmation.

New:
> The request commits only after confirmation. **Own tagged records.** In the single-human pilot (Slice 1a-core), the authenticated tenant owner by direct entry may select an own record for deletion by its revision or its scope although restriction tags withhold it. Every step of that deletion shows the records that only tags withhold by identity and kind, and nothing else of them. A selection by tag requires ordinary read. A change of what was shown requires a new confirmation. Before another human is admitted, this exception ends, every status checks the reader's current entitlement, and pending actions and saved replies are reauthorized or refused.

**Place.** Core, invariant AC1.

Old:
> | AC1 | Content or existence is released only with current

New:
> | AC1 | In the single-human pilot, the authenticated tenant owner by direct entry receives the tagged-deletion metadata authorized by §12.3. Otherwise, content or existence is released only with current

**Place.** D4 §7.1, item 3.

Old:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny), correction state,

New:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny; the one exception is §12.6, "Own tagged records"), correction state,

**Place.** D4 §7.2.

Old:
> for any caller without `read` (core §10.1).

New:
> for any caller without `read` (core §10.1). The one exception is the owner's own deletion under §12.6, "Own tagged records".

**Place.** D4 §12.6, before "Confirm".

Old:
> **Confirm.** `delete_confirm{

New:
> **Own tagged records** (core §12.3). This paragraph holds only for the authenticated tenant owner by direct entry, while the tenant has one human user (§4.1). That entitlement is checked at every step; access to the command line does not prove it. With `write` on the home scope the owner can select a tagged record by its revision or with its whole scope. A selection by tag takes only what the owner can ordinarily read. Each step of the deletion (preview, re-delivery, confirmation, execution, cancellation, status, stored result, retry and receipt after a restore) names every record that only tags withhold, be it a target, a rendering that goes with it or a dependent, by identity and kind with the words "restricted: text not shown". Nothing else of it is shown: no tag, no label and no coordination key. If what was shown changes before the deletion takes effect, a first tag on a record included, a confirmation is refused with `preview_changed`, and a scheduled deletion is cancelled with that reason. A further tag on a record already shown as restricted changes nothing. All other checks stay and are made at each step: rights, containment, barriers and release fences. Every agent session and other principal is refused as before. For them, and for a rendering that is withheld for any other reason, the stated limit on renderings (below) stays as it is. Reading, correction, redaction and suppression stay refused to the owner too. Before another human is admitted, this paragraph ends as core §12.3 says.
>
> **Confirm.** `delete_confirm{

**Place.** D4 §12.6, bulk deletions.

Old:
> coordination record that the requester can read there, and there is at least one

New:
> coordination record that the requester can read there or may delete there as an own tagged record, and there is at least one

**Place.** D4 §24, R-12.

Old:
> a whole scope is judged by what the requester can read |

New:
> a whole scope is judged by what the requester can read or may delete as an own tagged record (§12.6) |

**Place.** Evidence §4.8, X14, oracle.

Old:
> Both withheld on every path |

New:
> The content of both withheld on every path, and their existence too, except the identity and kind that the owner's deletion by direct entry shows (W-99) |

**Place.** Evidence §4.8, X11, oracle.

Old:
> the restricted note never appears in the preview, whose fixed line is present and carries no count |

New:
> the restricted note never appears in the preview of the session, whose fixed line is present and carries no count; in the owner's preview by direct entry it stands by identity and kind (W-99) |

**Seen in the program.** `upms status` lists the scheduled deletions of the whole tenant, by identity and time, without asking who reads (`deletion.scheduled`); only the command line can ask for it. With one human that tells nobody anything new. It has to change before a second one.

**Witness.** New row:
> | W-99 | §§4.1, 6.2, 7.1, 7.2, 12.6, 14.4; core §12.3, AC1; X11, X14, T153, D1 F-46.2, F-53, R8, D-205 B8 | Deletion of an own tagged record | Own tagged records of each kind: a note, a checkpoint, a coordination record under a readable key, a rendering; beside them one plain note with a tagged rendering of it and a tagged note that cites it. **Owner, direct entry:** delete each by identity, the tagged rendering too; the whole scope; select by a tag, used and unused; delete the plain note. After a preview: set a first tag on a target; on a copy a second tag on a tagged one; add a tagged rendering of the target; take `write` away. In the hour of a bulk deletion set a first tag, and on a copy a second one. Read every page, list, number, status, stored result, retry and receipt; ask also over the command line's channel without the owner's entitlement. **Agent session:** the same requests, over a scope with only tagged records and over an empty one; also search with its coverage, overview, context, history and the status of the owner's deletion. **Restore:** (i) an archive from before the tag, with both decisions proved; (ii) the same with only the tag's decision proved; (iii) an archive from between the two, with the log lost and the gap accepted. **Change:** in a fixture that admits a second human, with a deletion scheduled, a preview confirmed by nobody yet and old receipts, ask again as both. → The owner sees each tagged record that the deletion takes or that depends on it, by identity, kind and the fixed words, and no tag, text, label, key or time of it. A selection by tag gives the same answer for both tags. A first tag gives `preview_changed`, before the confirmation and in the hour; the fresh preview shows the record as restricted and can be confirmed. A second tag changes nothing. The new rendering is refused with `preview_changed`. Without `write`, or without the entitlement, nothing is shown. The agent's previews, refusals and statuses are those of a store without the tagged records, except for D-205 B8's stated limit, and no search coverage counts them for anyone. (i) stays deleted; in (ii) and (iii) the record is back with its tag, is unreadable and can be deleted again. After the change nobody gets the exception; the scheduled deletion, the open preview and each old receipt are checked anew or refused. Mutants: the exception for an agent session; the channel taken for the entitlement; a tag, time, label or key shown; a selection by tag that finds a tagged record; a first tag that asks for no new confirmation; a silent scope deletion; a tagged rendering or dependent not named to the owner; redaction opened; the check made at the preview only; an old receipt served after the change |

Appendix B, §12.6: `| C-12.6-33 | In the single-human pilot the owner can delete an own tagged record by direct entry and is shown identity and kind alone | W-99 | open | |`

**To build.** One narrow check in `authz` for this route, used at each step of a deletion. No stored data changes. Until it is built, set no tags. **Recommendation: yes.**

## 2. The words of a search outlive the note that they repeat (F-CI-02, F-A2d-20)

**What is wrong.** Each search is stored with its words. The owner searches for "dismissal of Ms Zanzibar", finds the note and deletes it. The deletion ends as complete, but the stored search still holds the words, and `search{plan_ref}` sends them again. No operation clears a stored search, and no status mentions it. Core §12.4 says that what outlives a deletion holds "no payload text, names of the deleted content".

**Why the last wording was not safe.** It found the searches through the release records, which say which notes an answer named. But the program commits the search first and the release later, in two commits (`search.record_plan`, then the release; confirmed in the source). A backup cut between the two holds the words and not the reason to clear them. After a restore of it, the words would come back, even with a complete recovery log.

**What can be promised.**

| | Today, with 2a | With 2b |
| --- | --- | --- |
| Words of a search whose answer named the note | stay; each deletion says so | end on the live store, and again before a restored store serves |
| Words of other searches, also of one that only counted the note | stay; said | stay; said |
| Older backups | may hold all of it; said | each one that holds words of an ended search is listed, and the deletion waits for it |
| Text already sent outside | stays there | stays there |

### 2a. Say it (D4)

This makes nothing conform. The breach of core §12.4 stays open until 2b is built, and the owner is told.

**Place.** D4 §12.6, before "Copies".

Old:
> **Copies.** For deletion, a backup copy is material

New:
> **Words of searches that stay.** The words of a search are stored with its plan (§9.2), and core §12.4 lets nothing that outlives a deletion repeat its content. As long as no rule of this section in use clears them, each preview of a deletion, each `deletion_status`, and the acknowledgement of a redaction with each retry say: "UPMS also stores the words of searches. They may repeat this content, and nothing clears them yet. Names once proposed for coordination records, and old task names, may stay too. Backups may hold all of these." `deletion_status` lists them among the retained exceptions as "search words, not cleared". `purged_live` and the later states then say nothing about them.
>
> **Copies.** For deletion, a backup copy is material

**Witness.** New row:
> | W-114 | §§12.5, 12.6; core §12.4 | Words that stay are named | Search for a marker, delete the note that was found, and redact the marker in a second note; read each preview, acknowledgement, retry and status, from an agent session and by direct entry, before and after the purge. Do the same with a note that no search ever named. → Every one of these answers has the exact sentences, in both cases, so that they tell nothing about anyone's searches. The status names the retained exception at every state. Mutants: the sentences only where a search exists; the retry without them; the redaction without them; the exception missing at `complete` |

Appendix B, §12.6: `| C-12.6-36 | Until search words are cleared, every deletion and redaction says that they stay | W-114 | open | |`

**Recommendation: yes, now.** It is one sentence in four answers.

### 2b. End them (D3 and D4)

**The rule.** A committed release that names the note ends the whole search and its follow-ups. That clears more than is needed, and never less. The identities of the ended searches go into the recovery log, so a restore needs no release record to clear them again. Copies are counted for the words themselves and not only for the note.

**Place.** Annex R3.

Old:
> so the trail of a discovery is the sequence of its plans (R14).

New:
> so the trail of a discovery is the sequence of its plans (R14). A deletion ends the words and values that a request brought, in every plan with a committed release that names the deleted content, sent or not, and in every plan that re-issues or refines such a one. This may end more words than those that repeat the content. The plan's identity and versions stay, and so does the record of what was released (D1 F-10).

**Place.** D4 §12.6, Surfaces.

Old:
> E2 rows; hub lines; caches;

New:
> E2 rows; hub lines; the words of the searches that this deletion ends (below); caches;

**Place.** D4 §12.6, before "Authored descendants".

Old:
> **Authored descendants** are not deleted; their links render

New:
> **Ending the words of a search.** A deletion, or the removal of an original by a redaction, also ends searches. "Plan" means the stored record of a `search` or a `discover`.
> - **Which.** Each plan with a committed release, sent or not, that names a unit which this deletion purges, also as only waiting; and each plan that re-issues or refines an ended one. The original of a redaction is such a unit, and so are each old revision and each rendering that go with an item. From the barrier on, no release can name the unit, and an ended plan cannot be continued, refined, re-issued or replayed: the call is refused as for an unknown plan. So the set can no longer grow.
> - **Bound.** Before the first word is cleared, and before the payload or key of the target leaves, the identities of the ended plans are durable in the deletion's row (§5.2) and in the recovery log (`ended_plans`, §14.1). A restore ends these plans again before service, whatever releases the restored store holds. If its log holds the barrier but not this entry, it judges the set itself before service, by the rules of this paragraph.
> - **After a restore that may have lost releases,** a plan from before it may have named more than the store knows. Unless the store proves that the last page of such a plan was released, a deletion of a unit from before that restore ends the plan too.
> - **Purge** clears all text and values that the request brought, compiled ones included, in the plan, in cached and stored replies and in what a retry would replay, on every live copy.
> - **Copies.** A backup copy that was cut after an ended plan was recorded and before its words were cleared is a listed copy of this deletion, even if it holds nothing of the target.
> - **Old rows.** An old plain task name, or an old key offer, that belongs to the target is cleared too. Where the store cannot tell whether an old row or plan belongs to the target, the status says so, and `purged_live` is not reported.
> - **What is shown.** The preview gives the identity of each affected plan that the caller's own session recorded, and of no other. If this list changes before the confirmation, the confirmation is refused with `preview_changed`. A search made in the hour of a scheduled deletion is ended too and does not cancel it; the preview says so. Each preview, each `deletion_status`, and the acknowledgement of a redaction with each retry say, in place of any statement above that nothing clears these words: "Searches that named this, and their follow-ups, lose all their words, also those made until this takes effect. Words of other searches stay stored, and so do names that were proposed for coordination records and never used. Older backups may still hold more."
> - **What stays.** The identities, versions and positions of the plans, the releases with their revisions and ranges, and receipts without content. A deletion that was complete before this rule was in use is not opened again on the live store.
>
> **Authored descendants** are not deleted; their links render

**Place.** D4 §12.5.

Old:
> The original revision then follows the deletion lifecycle (§12.6). Retained

New:
> The original revision then follows the deletion lifecycle (§12.6). The acknowledgement and each retry state the search clearing and the limits of retained copies, as §12.6 words them. Retained

**Place.** D4 §5.2, `deletion`.

Old:
> `target_revisions[]`, `bulk` (boolean),

New:
> `target_revisions[]`, `ended_plans[]` (identities only, §12.6), `bulk` (boolean),

**Place.** D4 §14.1, before `deletion_schedule`.

Old:
> | `deletion_schedule` | Deletion identity, target-set digest, `execute_at` |

New:
> | `ended_plans` | Deletion identity, the identities of the plans that the deletion ends (§12.6). Replay clears the words of these plans before service |
> | `deletion_schedule` | Deletion identity, target-set digest, `execute_at` |

**Place.** D4 §5.2, `plan`.

Old:
> | Recorded with the release of its answer (R3) |

New:
> | Referenced by the release of its answer (R3), which may commit later; its words end under §12.6, "Ending the words of a search" |

**Place.** D4 §6.2, Result records.

Old:
> Deleting content a result record shows deletes it from the record too, under the ordinary lifecycle;

New:
> Deleting content a result record shows deletes it from the record too, under the ordinary lifecycle, and §12.6, "Ending the words of a search", ends the replay of a search;

**Place.** D4 §9.2, Request content.

Old:
> the plan with its query text (§5.2, R3)

New:
> the plan with its query text (§5.2, R3; until §12.6 clears it)

**Place.** D4 §10.1, `plan_ref`.

Old:
> - `plan_ref`: re-issues, by reference, a plan the calling session recorded (§10.2).

New:
> - `plan_ref`: re-issues, by reference, a plan the calling session recorded (§10.2) and that no deletion has ended (§12.6).

**Place.** D4 §24, R-43.

Old:
> The plan keeps its query text | SC-I10B-02

New:
> The plan keeps its query text until a purge clears it (§12.6) | SC-I10B-02

**What it costs.** One deleted note can end a whole search and its follow-ups, also when they showed twenty other notes. After a restore, the first deletion of an older note ends every older search with open pages. The recovery log gets one new kind of entry, which an older program cannot read. A deletion can wait for one more backup.

**Two leftovers in old stores** (P90, and by reading). Rows from before 23 November hold plain task names; their keyed form can be computed, so an upgrade step can replace them without loss. Key offers that were used before P90 have no link to their record; only opening each stored offer finds them.

**Witness.** New row:
> | W-101 | §§5.2, 6.2, 9.2, 10.1, 12.5, 12.6, 14.1, 14.4, 24 R-43; core §12.4; annex R3; D1 F-10; T112 | Words of a search | A note with a marker word, corrected once. Searches with the marker whose release names: the present revision; the old one; a rendering of it alone; the note on page two only; the note as only waiting; the note in a release that was committed and never sent. A `discover` with the marker in a filter. Searches with the marker that only count the note. An old plan that names other notes, and one unrelated search. Re-issue and refine one of the first, so that the last plan of the line only counted the note. Put the marker in `query_text`, `semantic_text`, an alternative, a formula and a filter. Delete the item; on a copy redact the marker; on another delete one revision alone. Search again between preview and confirmation, by the same session and by another, and in the hour of a bulk deletion. **Backups:** cut an archive between the plan and its release, between two pages, between the barrier and the `ended_plans` entry, and at each step of the purge; restore each with the log proved, and the first two also with a log that ends before the deletion, then delete the note there. Repeat on a store with old rows that hold plain task names and with an old used key offer, once readable and once damaged. Open every sealed row with the scope key. → No plan of the set, and none in its line, holds text or a value of its request, nor does a cached or stored reply, before `purged_live` and before a restored store serves, for every cut. In a store whose log ended before the deletion, the later deletion ends the plans with open pages. Identities, versions, positions, revisions and ranges stand. Each archive with words of an ended search is a listed copy, also the one that holds nothing of the note. Continuation, refinement, re-issue and replay are refused as for an unknown plan from the barrier on. All other searches keep their words. The session's own new search changes the preview; the other session's does not and is not shown; the one in the hour is ended and cancels nothing. The exact sentences stand in each preview, status, acknowledgement and retry. The damaged old row is reported, and `purged_live` is not. Mutants: `query_text` alone cleared; the compiled values missed; the follow-up missed; the waiting name spared; the old revision or the rendering missed; page one alone looked at; the unsent release left out; a stored reply missed; the payload gone before the entry is durable; the replay that asks the releases alone; the archive cut before the release not listed; the exposure cleared too; the unrelated search cleared; another session's plan shown; `purged_live` beside the damaged row |

Appendix B, §12.6: `| C-12.6-34 | A deletion ends the words of searches whose release named the target, and of their follow-ups, on the live store and in every restore | W-101 | open | |`

**The other answer** is no. Then 2a stays for good, and core §12.4 would need words for it. **Recommendation: yes.** It is a larger piece of work than 2a.

## 3. Which backups a restore opened (F-CI-05, F-A2d-21)

**What is wrong.** Core §12.4 says that "restore access is protected and produces access records". D4 §14.1 says that access records "do not occur in this slice". Nobody keeps any.

**The choice.** Codex offers the full duty: record each attempt durably before the backup is opened, and settle its outcome after a crash. I recommend a smaller duty that is true, for this slice only:
- After the loss of a machine there is nothing that could write a record before the first backup is opened. That is the main use of a restore.
- Whoever holds the recovery key and the kit can open a backup with other tools. A record made by the UPMS command does not catch them.
- With one human user, that person is the only one who opens backups through UPMS.

What an instance can hold for certain is what it was made from. So a successful restore records each backup that it opened, and every other command says that nothing was recorded. The full duty comes back before a second human is admitted.

**Place.** Core §12.4, Backups.

Old:
> restore access is protected and produces access records (A.3 check M4).

New:
> restore access is protected and produces access records (A.3 check M4). **In the single-human pilot (Slice 1a-core)** the restore record is that record: before a restored instance serves, it names each backup whose protected content this restore opened, the time and the outcome. Any other command that opens such content says that no record was kept. No record covers a backup that is opened outside UPMS with its recovery key and kit. Before another human is admitted, each attempt is recorded before access, wherever an instance is there to record it.

**Place.** D4 §5.2, `restore_record`.

Old:
> `missing_references[]`, `replacements_not_recovered[]` (protected

New:
> `opened_backups[]` (§14.4 step 4), `missing_references[]`, `replacements_not_recovered[]` (protected

**Place.** D4 §14.1.

Old:
> the format reserves their kinds so later slices add none.

New:
> the format reserves their kinds so later slices add none. The duty of core §12.4 on access to backups is met by the restore record (§14.4 step 4). A command that opened the protected content of a backup and ends without a restored instance (a test restore, `repair-payloads`, a restore that was declined or failed) says: "This command opened ⟨n⟩ backups. No record of that was kept." If it is stopped before it can say so, nothing tells of the opening.

**Place.** D4 §14.4, step 4.

Old:
> Commit a **restore record** naming the fault class, the archive if any, the cut,

New:
> Commit a **restore record** naming the fault class, the archive if any, each backup whose protected content this restore or its discovery opened (its verified identity, or else its file name, with the time and the outcome: `restored`, `valid` or `rejected`), the cut,

**Witness.** New row:
> | W-113 | §§5.2, 14.1, 14.4, 14.5; core §12.4, M4 | Which backups a restore opened | Restore a named archive without a live instance and beside one; where a restore can search a folder, restore from one with three archives, one of them damaged after its outer signature. Decline once, fail once, stop the command once after the first archive was opened. Run a test restore and `repair-payloads`; list an inventory. → Before it serves, the restored instance's record names every backup that this restore opened, with time and outcome, and no content or key. The commands that end without a restored instance give the exact sentence with the right number. The stopped one leaves no record, and no text of UPMS claims otherwise. The listing says nothing. The live instance is unchanged by a command that was declined, failed or only tested. Mutants: only the chosen archive named; the damaged one missing; the record written after service began; a wrong number; silence after a declined restore; a sentence that claims a record |

Appendix B, §14.4: `| C-14.4-36 | A restored instance names every backup that its restore opened; other commands say that no record was kept | W-113 | open | |`

**What remains.** The record belongs to its instance. A later restore from an older backup does not carry it over. **The other answer** is the full duty now; exact words would come back, with a new kind of log entry and a step on restart. **Recommendation: yes** to the smaller duty. Nothing is urgent here.

## Limits

- By reading. No probe was run, and no row of evidence has run in this form. The statements about the program come from its source in the merged tree of today (`search`, `discover`, `release`, `deletion`, `purge`) and from the reports CF, CI, P87 and P90. Old texts and orders were checked by script.
- **Words of the review not taken as given:** `answers-to-review-3.md` of Amendment 2 lists them with the reasons.
- **Not solved here:** taking a tag back; a second human; an end for key offers that no write used; a way for the owner to list and clear old searches.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. 2b clears the words of a request and keeps the exposure (F-10).

| Source | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_2_Draft_4_2026-12-27.md` | `2df10ef31c0fabf1315408c9437e7923b3dce22951afdb2e808e2ebbac1d1f77` |
| `UPMS_D4_0_86_Amendment_2_Sol_Review_3_2026-12-27.md` | `e3f053cfa1427697abf95022b3191cebdee337adbdb0f0be61fb358e35388ec3` |
| `UPMS_D4_0_86_Amendment_3_Draft_2_2026-12-27.md` | `ee21f47c1a29061c58593a5a0fe46748998d213a0319f61eb4e4533f621bdf30` |
| `UPMS_Owner_Ratification_Core_6_35_Annex_6_33_Profile_0_61_2026-12-27.md` | `8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971` |
| `UPMS_Owner_Ratification_D4_0_86_Amendment_1_2026-12-27.md` | `19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CF_Claude_2026-12-27.md` | `dbe7f02f4752fec87cfcd70206c98e6ce14682956acbf25a1e87f3eab0c052ed` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CI_Claude_2026-12-27.md` | `94ecb0ecd4d37092ba407913b5eee6603a94241fdde14960de43e69d7ca446d4` |
| `UPMS_Increment_16c_Boost_P87_Report_2026-12-27.md` | `83e3f244c251f795aff8b7ee83149c757ecc2304c3c5f150200615ac24d63111` |
| `UPMS_Increment_16c_Boost_P90_Report_2026-12-27.md` | `d0f969af565a7e3b1bf9bf01d45c2af758a2c6eaea5b9c7cc80d64570901e7da` |
