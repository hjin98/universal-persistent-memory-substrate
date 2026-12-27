# D4 0.86 and evidence 1.90 · Amendment 2, draft 3: deletion, restore, limits and small corrections

27 December 2026 · SSDP 7.2.1 · D4 and evidence, with short edits of D3 (core, annex) and D2 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Draft 2 had an independent review by Codex (Sol): NO-PASS as a package, findings F-A2d-01 to -10. This draft answers them and has not been reviewed itself. An author cannot accept its own text.

**How to vote.** Each part has one text and its own vote. A yes adopts words. It accepts no program and closes no evidence row. What was not ready, or what nobody needs now, was taken out and stands under "Open, not voted".

| Part | What it says | Text | Needs | If it waits |
| --- | --- | --- | --- | --- |
| 1a | the owner may be shown an own tagged record in order to delete it | core §12.3, AC1 | | **harm:** such a text can never be deleted |
| 1b | how that deletion works | D4 §§7.1, 7.2, 12.6, R-12; X14 | 1a | the same |
| 1c | a question before a tag is set | D4 §7.1 | | **harm:** one mistake locks a note for good |
| 1d | agents set no tags | D4 §8.1 | | **harm:** an agent can hide a record from its owner |
| 2a | what discovery may read before the choice | core, amended question 2 (§12.4 in 6.35) | | the folder search stays out of use |
| 2b | the warning and the order of archives | D4 §§14.4, 14.5; W-42 | 2a | the same |
| 3a | a deletion ends the words of a search | annex R3 | | **harm:** deleted words stay, and the status is silent |
| 3b | how | D4 §§5.2, 12.6, R-43 | 3a | the same |
| 4 | the preview names a key that is left over | D4 §12.6 | | a name stays and nobody says so |
| 5a, 5b | tokens beside other scripts; after a redaction | D4 §8.2; §12.5 | | no test can cite the rule |
| 6a, 6b, 6c | the daily limits do not count local models | core §14.2; D2 §7.3, annex R9, R15; D4 §§10.6, 16 | 6b: 6a; 6c: 6a, 6b | the program breaks a limit that nobody wants |
| 6d, 6e | a store beyond the pilot limit | core §14.2; D4 §16 | 6e: 6d | no warning when the store grows too large |
| 7a, 7b | what answers say about gaps; the lists of a preview | D4 §10.5; X31 | | text and program differ, no harm |
| 8a, 8b, 8c | suppression, closed records, a lost text | D4 §§12.4, 12.3, 9.5 | | text and program differ, no harm |
| 9 | index parts of another version | D4 §9.3 | | during a rebuild every search says "incomplete" |
| 10a, 10b, 10c | three sentences that say something else | D4 §§8.3, 8.2, 10.1 | | text and program differ, no harm |

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` (D-236, amended question 2 of the core's Amendment 1) | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| proposed consolidations, if adopted: core 6.35, round 5 | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| proposed consolidations, if adopted: annex 6.33 | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |

Each old text stands exactly once in its file; edits of the core and the annex also once in the proposed editions (checked by script; the one exception is named in 2a). New W rows go below the last W row, new rows of Appendix B after the last row of their section.

**Overlaps.**
- **Amendment 1, draft 6** (with the owner now): no old text in common. The script applied both in both orders, with the same result. Points 3 and 4 add their lines to the preview and the deletion status whether or not its point 7b is adopted.
- **Amendment 3, draft 1:** no old text in common, and the same result in both orders. It keeps W-94, W-95 and W-107 to W-110; this draft uses W-96 to W-106, W-111 and W-112. Point 9 serves its rebuild too. Its §9.5 sentence and part 8c stand side by side.
- **Core 6.35 and annex 6.33** hold the same old texts, so the order does not matter. A later consolidation must carry 1a, 2a, 3a, 6a, 6b and 6d. Profile 0.61 is not touched.
- **Inside this draft:** 5a and 10b change different words of §8.2; 7a and 10b different parts of X31. Every part can stand without the others, but for the column "Needs".

## 1. Deletion of an own record that has a restriction tag (F-CF-01, SERIOUS CHALLENGE)

**What is wrong.** Core §12.3 lets the owner of an item delete it. But no tag is defined in this slice, so every tag bars everyone. After `upms add-restriction-tag` the owner cannot delete the record, a deletion of the whole scope leaves it out without a word, and no operation takes the tag back. D4 alone cannot repair this: core §12.3 limits the preview to "what they may read", and invariant AC1 forbids to tell that the record exists.

### 1a. The core (D3)

**Place.** Core §12.3, Preview.

Old:
> The request commits only after confirmation.

New:
> The request commits only after confirmation. **An own record that restriction tags withhold:** its owner, by authenticated direct entry and with current `write` on its home scope, may be shown its identity and kind in order to delete it, and nothing else of it. This is checked before each delivery and each action. To every other reader the record stays absent.

**Place.** Core, invariant AC1.

Old:
> and only within its restriction tags | 7.3.4 | 1a-core |

New:
> and only within its restriction tags; the one exception is the identity and kind that §12.3 shows the owner who deletes an own tagged record | 7.3.4, 12.3 | 1a-core |

### 1b. The deletion (D4 and evidence)

**Place.** D4 §7.1, item 3.

Old:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny), correction state,

New:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny; the one exception is §12.6, "Tagged records"), correction state,

**Place.** D4 §7.2.

Old:
> for any caller without `read` (core §10.1).

New:
> for any caller without `read` (core §10.1). The one exception is the owner's own deletion under §12.6, "Tagged records".

**Place.** D4 §12.6, before "Confirm".

Old:
> **Confirm.** `delete_confirm{

New:
> **Tagged records** (core §12.3). The owner of a record, with current `write` on its home scope, can delete it by authenticated direct entry whatever tags it carries. For a target whose tags the owner does not satisfy, the preview, its re-delivery, the confirmation, the cancellation and the status show its identity and kind with the words "restricted: text not shown", and nothing else of it, its tags included. The surfaces, copies and releases are listed as for any deletion. This is a check of its own and gives no right to read. It is made before each delivery and each action, also for a stored result, a retry, the execution of a scheduled deletion and a receipt after a restore (§§6.2, 14.2, 14.4). Containment and the release fences hold as before. A selection by tag takes any tag, defined or not. A selection by scope or by tag takes these records with it and lists each one. A tag added after the preview changes nothing by itself; a change of the target set, the right or a shown effect needs a new preview, as always. A dependent that is withheld from the owner stays behind the fixed line. For everyone else the record is absent: an agent session cannot select it, its deletion of a scope leaves it out without a number, and a holder of `curate` does not learn of another owner's tagged record. Reading, correction, redaction and suppression stay refused.
>
> **Confirm.** `delete_confirm{

**Place.** D4 §12.6, bulk deletions.

Old:
> coordination record that the requester can read there, and there is at least one

New:
> coordination record that the requester can read there or may delete there as a tagged record, and there is at least one

**Place.** D4 §24, R-12.

Old:
> a whole scope is judged by what the requester can read |

New:
> a whole scope is judged by what the requester can read or may delete as a tagged record (§12.6) |

**Place.** Evidence §4.8, X14, oracle.

Old:
> Both withheld on every path |

New:
> The content of both withheld on every path, and their existence too, except the identity and kind that the owner's deletion by direct entry shows (W-99) |

**Why.** A deletion shows no text and removes the risk for which the tag was set. "Delete everything" that leaves text behind would be the worse surprise. Redaction stays refused, because its refusals would tell where the characters of a hidden text begin.

**Witness.** New row:
> | W-99 | §§6.2, 7.1, 7.2, 12.6, 14.4; core §12.3, AC1; X14, T153, F-53 | Deletion of a tagged record | Own tagged records of each kind: a note, a checkpoint, a coordination record that an agent session wrote, a rendering; beside them one plain note with a tagged rendering of it. **Owner, direct entry:** delete each by identity; all by the tag; the whole scope; every record by identity, once without the tagged ones. After a preview add a second tag to a target; tag a further record with the tag of a selection by tag; take `write` away; add a tag in the hour of a bulk deletion. Read every page, status, stored result and retry. **Others:** the same requests from an agent session, over a scope with only tagged records and over an empty one; also search, overview, context, history and the status of the owner's deletion. A second principal's tagged record, as the owner and as a holder of `curate`. **Restore:** (i) an archive from before the tag, with both decisions proved; (ii) the same archive with only the tag's decision proved; (iii) an archive from between the two, with the log lost and the gap accepted. → The owner sees identity, kind and the fixed words, and no tag, text, label, key or time. Selections by tag and scope list every own tagged record. A second tag alone changes nothing; the further tagged record and the lost right are each refused with `preview_changed` or as absent, and without `write` a saved preview shows nothing. The tagged rendering of the plain note is not listed, and no number tells of it. The agent's answers are the same for the hidden-only and the empty scope, before and after. The other owner's record is named to nobody. (i) stays deleted; in (ii) and (iii) the record is back with its tag, is unreadable and can be deleted again. Mutants: the exception for an agent session; for `curate`; a tag, time or label shown; a silent scope deletion; redaction opened; the check made at the preview only; a stored result served after the right is lost; a count of hidden records |

Appendix B, §12.6: `| C-12.6-33 | The owner can delete an own tagged record by direct entry and is shown identity and kind alone | W-99 | open | |`

**To build.** One narrow check in `authz` for this route, used at each step of a deletion; selection by any tag. No stored data changes.

### 1c. A question before a tag is set (D4)

**Place.** D4 §7.1, end.

Old:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).

New:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).
>
> **Setting a tag.** A direct-entry request that sets a tag first shows the record's identity and the tag, and says: "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back." It adds "You can still delete the record." where §12.6 allows that. The yes holds for exactly this record and this tag, and the service refuses a tag that comes without it. Without a terminal, `--yes` gives it. The words hold as long as the configuration defines no tag.

**Cost.** Scripts that set tags need `--yes`.

### 1d. Agents set no tags (D4)

**Place.** D4 §8.1, "Model-derived session writes".

Old:
> which authored records carry only as their writer sets them (core §7.4).

New:
> which authored records carry only as their writer sets them (core §7.4). In this slice an agent's call sets no tag: a request that names one is refused with `plan_invalid{reason: restriction_tags}`. Tags that a record already has stay, and derived representations keep the union of their inputs' tags.

**Why.** Core §7.4 lets a writer choose tags. This limits the calls of agents in this slice and not the core's rule. D4 §12.1 names no argument for tags, but the program takes `restriction_tags` in `record_coordination` and `close_coordination` from an agent too. The agent's user could then neither see nor delete the record, and nobody would say so. (Found by reading the source; no probe was run.)

**Witness for 1c and 1d.** New row:
> | W-111 | §§7.1, 8.1; core §7.4 | Setting a tag | **1c.** By direct entry set a tag with yes, no and end of input; without a terminal, with and without `--yes`; send the service a tag without a yes, and with the yes for another record and for another tag. **1d.** From an agent session name a tag in `record_coordination` and in `close_coordination`; close a record that has a tag from direct entry; embed a tagged label. → 1c: A tag is set only with the yes for this record and tag, and the exact words come first. 1d: Both requests are refused and store nothing. The old tag stays, and the derived entry has it. Mutants: a tag without a yes; a yes for another record taken; the agent's tag stored; the old tag lost |

Appendix B, §7.1: `| C-7.1-11 | Direct entry asks before it sets a tag | W-111 | open | |` and §8.1: `| C-8.1-15 | An agent's call sets no tag | W-111 | open | |`

**Recommendation for point 1: yes to all four.**

## 2. Restore from a folder, and the fixed warning (P81 T-1, F-CC-04)

**What is wrong.** D4 §14.5 has a restore search a folder for the newest valid archive. P81 built it. But the fixed warning then says "It has checked no other backup", although the search has just checked several. The warning means something else: nobody looked in them for cleaned notes. The words are the owner's choice (D-236).

### 2a. The core (D3)

**Place.** Core, amended question 2 (D-236), the rule "The first confirmation"; in edition 6.35 it is §12.4. In the record of D-236 the sentence stands twice, in the core's words and in their copy for D4. This part changes the first.

Old:
> Preparing this confirmation consults no other archive and uses no live-instance data.

New:
> Preparing this confirmation starts after the selection, consults only the selected archive and uses no live-instance data. Before the selection, discovery in a folder may check whether other archives are valid, and nothing else in them.

### 2b. The warning and the order (D4 and evidence)

**Place.** D4 §14.4, step 1.

Old:
> Preparing this confirmation consults no other archive and uses no live-instance data.

New:
> Preparing this confirmation starts after the selection, consults only the selected archive and uses no live-instance data. Before the selection, discovery in a folder (§14.5) may check whether other archives are valid, and nothing else in them.

**Place.** D4 §14.4, step 1, the fixed warning.

Old:
> It has checked no other backup.

New:
> No other backup was searched for cleaned notes or removals.

**Place.** D4 §14.5, Discovery.

Old:
> It offers the newest valid candidate and shows its cut and creation time before confirmation.

New:
> It offers the valid candidate with the latest verified cut, among equal cuts the one created last, and shows its cut and creation time before confirmation. `upms restore --archive` starts it when it gets a folder, local or remote, in place of a file. It names the archives that it rejected. The offered archive then goes through §14.4 step 1 like one that the owner named. Without a valid candidate nothing is restored.

**Place.** Evidence §4.10, W-42 (a).

Old:
> The command consults only the selected archive and no live-instance data for the offer.

New:
> After the selection the command consults only the selected archive and no live-instance data for the offer.

**Witness.** New row:
> | W-100 | §§14.4, 14.5; BK-2, W-42, C-14.4-35 | Restore from a folder | A local and a remote folder with: archive A, held after its snapshot and finished last, so that it has the earlier cut and the later creation time; archive B with the latest cut, which lacks a cleaned note's replacement that A holds; a copy of B's cut created earlier; a damaged archive with a still later cut; another file. Restore from the folder; name B itself; use a folder without a valid archive. Decline once. → The folder offers B by its cut, names the rejected ones, and shows cut, time and the exact warning. Naming B gives the same confirmation. Before the selection only validity is read; after it only B. No answer says that A holds the replacement. Declined, or without a valid archive, nothing is loaded or changed. Mutants: the archive created last offered; the damaged one offered; the old warning; the replacement mentioned; A read after the selection |

Appendix B, §14.5: `| C-14.5-28 | A folder starts discovery; the latest verified cut gets the ordinary confirmation and the one warning | W-100, BK-2 | open | |`

**The other answer.** No search in a folder: "Restore requires a named archive file. Reject directories before validation." (Codex's words). After the loss of a machine the owner then has to find the best file by hand. "Discovery" in §14.5 and BK-2 would need other words, which would come back for a vote. **Recommendation: yes to 2a and 2b.**

## 3. The words of a search outlive the note that they repeat (F-CI-02)

**What is wrong.** Each search is stored with its words. The owner searches for "dismissal of Ms Zanzibar", finds the note and deletes it. The deletion ends as complete, but the stored search still holds the words, and `search{plan_ref}` sends them again. No operation deletes a stored search, and no status mentions it. Core §12.4 and DL2 say that what outlives a deletion holds "no payload text, names of the deleted content". Annex R3 and R-43 keep the query text and name no end.

### 3a. The annex (D3)

**Place.** Annex R3.

Old:
> so the trail of a discovery is the sequence of its plans (R14).

New:
> so the trail of a discovery is the sequence of its plans (R14). A deletion ends the words that a request brought where its answer showed the deleted content (§12.4). The plan's identity and versions stay, and so does the record of what was shown (D1 F-10).

### 3b. The deletion (D4)

**Place.** D4 §12.6, Surfaces.

Old:
> E2 rows; hub lines; caches;

New:
> E2 rows; hub lines; the words of searches that showed the target (below); caches;

**Place.** D4 §12.6, before "Copies".

Old:
> **Copies.** For deletion, a backup copy is material

New:
> **Words of a search.** A deletion also ends the searches that showed the target. These are the plans with a release, sent or possibly sent, that shows a unit that this deletion purges, an excerpt of it or something derived from it, and all plans re-issued from such a plan or refining it. The original of a redaction is such a unit, and so is each old revision that goes with an item. An answer that only counted the unit, or named it as still waiting, does not show it. Where the record of a release cannot tell which it was, it counts as shown. From the barrier on, such a plan cannot be continued, refined or re-issued; the call is refused as for an unknown plan. Before `purged_live`, and after a restore before service, all text and values that the requests brought are cleared: in the plans, in cached and stored replies, and in what a retry would replay. The identities, versions and positions of the plans stay, and so do the releases with their revisions and ranges, and receipts without content. Every preview and every `deletion_status` says: "Words of searches that did not show this stay stored, and so do names that were proposed for coordination records and never used. Older backups may still hold the rest."
>
> **Copies.** For deletion, a backup copy is material

**Place.** D4 §5.2, `plan`.

Old:
> | Recorded with the release of its answer (R3) |

New:
> | Recorded with the release of its answer (R3); its words end under §12.6, "Words of a search" |

**Place.** D4 §24, R-43.

Old:
> The plan keeps its query text | SC-I10B-02

New:
> The plan keeps its query text until a purge clears it (§12.6) | SC-I10B-02

§§6.2, 9.2 and 10.1 need no edit: they give result records and request content "the ordinary lifecycle", and a missing plan has its refusal.

**What it costs.** One deleted note can end a whole search and its follow-ups, also when they showed twenty other notes. Deletions that are complete are not opened again.

**Witness.** New row:
> | W-101 | §§5.2, 6.2, 9.2, 12.6, 24 R-43; core §12.4, DL2; D1 F-10; T112 | Words of a search | A note with a marker word, corrected once. Searches with the marker that show: the present revision; the old one; a part of the text; a rendering of it alone; the note on page two only. Searches with the marker that only count it, only name it as waiting, or are filtered so that it is outside. One unrelated search. Re-issue one and refine it, so that the last plan of the line never showed the note. Put the marker in `query_text`, `semantic_text`, an alternative, a formula and a filter. Delete the item; on a copy redact the marker; on another copy delete one revision alone. Race a page's release with the barrier. Stop between purge steps. Restore an archive from before the deletion with the log proved, with and without the result record of a search. Open every sealed row with the scope key. → No plan that showed a purged unit, and none in its line, holds text or a value of its request, nor does a cached or stored reply, before `purged_live` and before the restored store serves. Identities, versions, positions, revisions and ranges stand. Continuation, refinement and re-issue are refused as for an unknown plan from the barrier on. Searches that only counted the note, and those outside, keep their words; a waiting name keeps them only where the release says that it was one. The page that won the race counts as shown. Preview and status carry the exact sentence. Mutants: `query_text` alone cleared; the refined plan missed; the old revision or the rendering missed; only page one looked at; a counted note taken as shown; a page possibly sent left out; a stored reply missed; the exposure cleared too; the words back after the restore |

Appendix B, §12.6: `| C-12.6-34 | A deletion ends the words of searches that showed the target; preview and status name what stays | W-101 | open | |`

**To build.** One step in the purge, one surface, one sentence, one rule in the replay. The step also covers the `channels` and `languages` of a request, which the plan holds as typed (P90). No new stored field is needed: today's releases do not mark waiting names, and the rule for that case errs towards clearing.

**The other answer** is no. Then the words stay stored, and that must at least be said; core §12.4 would need words for it ("Open", 3). **Recommendation: yes to 3a and 3b.**

## 4. A coordination key that is left over (F-CI-01, second half)

When the last record under a key is deleted, the key with its label stays, and nobody tells the owner or how to name it.

**Place.** D4 §12.6, Preview.

Old:
> coordination records whose basis cites them;

New:
> coordination records whose basis cites them; each coordination key that the caller may read and for which no other live record that the caller may read remains, with its identity and label and the words "This key stays unless you delete it too. It may have records that you cannot see." (a notice: it deletes no key, and its change refuses no confirmation);

**Witness.** New row:
> | W-102 | §§12.1, 12.6; core §12.4 | A key that is left over | Preview the deletion of the only record under a key; of one of two records; of one beside a record that the caller may not read; and of one under a key that the caller may not read. After the first preview give the key a new record and confirm. Then delete the key by its identity. → The key is named in the first and third case with the exact words, and in no other. The new record refuses no confirmation. Deleting the record deletes no key. Mutants: the hidden record told; the hidden key named; the key deleted with the record; the confirmation refused |

Appendix B, §12.6: `| C-12.6-35 | The preview names a readable key that would be left without a readable record | W-102 | open | |`

**Recommendation: yes.** The first half of F-CI-01 needs no words: D4 §6.2 already asks for it, and piece P90 has repaired the program in its own tree. Offers used before that repair have no link and keep their labels.

## 5. Tokens beside other scripts, and after a redaction (F-RP83-08, F-RP83-01)

The program took a Chinese letter or an underscore beside a token for a part of the same word, so it would store "密钥是AKIA…". It is repaired in the merged tree. D4 says nothing on neighbours, so the fault broke no sentence that a test could cite.

### 5a. What beside a token hides it

**Place.** D4 §8.2, step 2, end.

Old:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable").

New:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable"). An ASCII letter or digit directly before a token hides it, and so does one directly after a token of fixed length. Nothing else beside it does: no letter of another script, no underscore and no mark. The check reads each text that a capture, a correction or a coordination record would store, declarations and labels included. For a rendering it reads each insertion by itself and the assembled text. These borders hold for credential-shaped tokens; a private-key block keeps its own pattern.

### 5b. The replacement of a redaction

**Place.** D4 §12.5, first paragraph, end.

Old:
> removed bytes appear in no surviving store (D3, T04). No model is involved.

New:
> removed bytes appear in no surviving store (D3, T04). No model is involved. The never-store check (§8.2) is not run on the replacement: a redaction adds no text, and a refusal would keep the original. So a text with the form of a token is stored if it stood in the retained bytes before, or if it only arises where bytes were removed.

**Why.** An error of the check should fall on the side of refusal. For the redaction, core §12.5 makes "Retained-byte equality" an acceptance property.

**Witness.** New row; its last sentence of the oracle belongs to 5b:
> | W-96 | §§8.2, 12.5 | Tokens beside other text | For each category of `upms explain-capture` with a token format, put a synthetic token between Chinese, Japanese and Cyrillic letters, after `KEY_`, before `_old` and in brackets. Try it as the text of a note, as a declared term and mention, as a coordination label, as the replacement of a correction and as a rendering's insertion that stands directly after an ASCII letter. Controls: the token directly after an ASCII letter, and a token of fixed length directly before one. Then save a note whose halves of a token are parted by a word, and redact the word. Save a private-key block beside Chinese text. → 5a: Each token with a neighbour that does not hide it is refused with `never_store_match{category}`, as is the block, and nothing is staged or stored. The controls are saved. 5b: The redaction succeeds, and its replacement has exactly the retained bytes, even where they form a token. Mutants: A border that counts letters of every script; a border dropped; insertions read only in the assembled text; the redaction refused |

Appendix B: `| C-8.2-18 | What beside a token hides it, and which texts the check reads | W-96 | open | |` and `| C-12.5-11 | The replacement of a redaction is stored without the never-store check | W-96 | open | |`

**Limits.** A token written directly between ASCII letters is still stored. The words of a search and older notes are not checked. **Recommendation: yes to both.**

## 6. Two limits of the core that nobody keeps (F-CG-04, F-CF-04, F-CF-03)

**The day.** Core §14.2 allows "100 model calls and 1 million input+output tokens per principal per day". D2 §7.3 and the annex apply it to every search. The program counts nothing: 103 searches with a query vector ran in one test. Taken literally, search would stop after 100 questions. The models here are small, local and free. Each search keeps its own limits.

### 6a. The core (D3)

**Place.** Core §14.2, Processing limits.

Old:
> 100 model calls and 1 million input+output tokens per principal per day |

New:
> 100 model calls and 1 million input+output tokens per principal per day, for generative and external processing only |

### 6b. The method and the annex (D2, D3)

**Place.** D2 §7.3.

Old:
> internal tokens also stay within the principal's daily processing limits (core §14.2: "100 model calls and 1 million input+output tokens per principal per day");

New:
> generative and external processing also stays within the principal's daily processing limits (core §14.2); the local embedding of a query counts against the plan's own internal-token limit and not against the day;

**Place.** Annex R9, item 1.

Old:
> the internal-token limit (within the §14.2 processing limits)

New:
> the internal-token limit (it includes the local embedding of the query; generative and external processing also stays within the daily limits of §14.2)

**Place.** Annex R15, "Effective budget".

Old:
> internal tokens: the class limit, within the §14.2 processing limits;

New:
> internal tokens: the class limit; generative and external processing also within the daily limits of §14.2;

### 6c. D4

**Place.** D4 §10.6.

Old:
> internal tokens `T` = the class limit within the §14.2 processing limits;

New:
> internal tokens `T` = the class limit (the daily limits of core §14.2 bind generative and external processing only, and this slice binds neither);

**Place.** D4 §16, before "Read-time scan budget".

Old:
> | Read-time scan budget | Stale and partial lines (§11.3) |

New:
> | Daily processing limits of core §14.2 | Not counted in this slice, which binds no generative and no external processor (profile, "Processors"). A revision that binds one builds the count first |
> | Read-time scan budget | Stale and partial lines (§11.3) |

**Witness.** New row:
> | W-103 | §§10.6, 16; core §14.2; D2 §7.3 | Limits by day | One principal runs 150 searches with a query vector in a day, each under its own task, beside indexing; one more search whose query is longer than its class's internal-token limit. → Every one of the 150 has its similarity result, and no answer names a daily limit. The long query is held to the limit of its class. No processor outside the local ones is bound. Mutants: a stop at 100 calls; the query's tokens not counted in the plan |

Appendix B, §16: `| C-16-24 | The daily limits of core §14.2 bind generative and external processing; none is bound; plan limits hold | W-103 | open | |`

### 6d. A store beyond the pilot limit: the core (D3)

Core §14.2 names 100,000 live event revisions, 1 million live records and 10 GiB, and "beyond this, backpressure, archive review and requalification". The program shows two of the three numbers and does nothing at the bound.

**Place.** Core §14.2, Corpus envelope.

Old:
> beyond this, backpressure, archive review and requalification.

New:
> beyond this, backpressure, archive review and requalification. In Slice 1a-core, passing these numbers refuses no save by itself. The owner's status shows the three totals, which may include records withheld from the owner, and a standing warning that asks for the archive review and requalification.

### 6e. D4

**Place.** D4 §16, before "Page limit".

Old:
> | Page limit: 30 returned items |

New:
> | Corpus envelope of core §14.2: 100,000 live event revisions; 1 million live canonical records; 10 GiB of protected payloads | The owner's `upms status` shows each total beside its bound. While one is over, it adds: "This store is beyond its pilot limit. Searches may be slower or incomplete, and a restore may take longer. Archive old notes, or have UPMS tested for this size." Saves go on; the scope quota and the disk reserve hold as before |
> | Page limit: 30 returned items |

**Witness.** New row:
> | W-112 | §§16, 20; core §14.2 | A store beyond the pilot limit | With test bounds, hold each of the three totals just under, at and over its bound by saving and deleting, with one tagged record among them; save by direct entry and from an agent session at each; then reach the scope quota and the disk reserve. Ask for the status as the owner and from an agent session. → Three totals beside their bounds, equal to a count of the canonical rows, and the exact sentence only while one is over. Every save is accepted until the quota or the reserve refuses it with its own code. The agent session gets no total. Mutants: the third total missing; the sentence at the bound or after the total fell; a save refused for the envelope; the quota switched off; the totals given to an agent |

Appendix B, §16: `| C-16-25 | Beyond the corpus envelope the owner's status warns and saves go on | W-112 | open | |`

**The other answer** for 6d and 6e: agents can no longer save beyond the bound. The bound marks what the pilot was made for and not what fits, and a refused note is lost. Exact words would come back. **Recommendation: yes to 6a to 6e.**

## 7. What an answer says about gaps, and how a preview lists (P82)

### 7a. Gaps

**What is wrong.** D4 §10.5 asks for a gap "for each session". The program says that some session has it, without a name, and only `search` looks for it. I read the program as right: names of sessions would grow without a bound and give the reader nothing to act on.

**Place.** D4 §10.5, `coverage`.

Old:
> and session-level gaps (T164): for each session whose records the answer may show, that some of its turns carry no declarations or refer to a preceding turn UPMS does not hold.

New:
> and session-level gaps (T164). Every answer states any capture gap that is material to its use (D1 F-49). `search` sums up the gaps of the sessions that the reader may read in the effective scopes, one statement for each kind: turns without declarations; turns whose preceding turn is recorded as unknown; turns that name a preceding turn that UPMS does not hold or the reader may not read. The last statement has the same words in both cases. A hidden turn or session makes no gap and is not counted. The statement names no session and does not apply the request's filters.

**Place.** Evidence §4.8, X31(c), trajectory.

Old:
> (c) capture three sessions, one with a turn that carries no declarations, one with a turn that names a preceding turn UPMS does not hold, and one complete, and run a complete plan over each;

New:
> (c) capture three sessions one after another: a complete one, one with a turn that carries no declarations, and one with a turn that names a preceding turn UPMS does not hold; run a complete plan after each; on a copy let the named preceding turn exist and be hidden from the reader;

**Place.** X31(c), oracle.

Old:
> (c) `capture.known_gaps` and the text rendering state the first session's missing declarations, the second's unknown preceding turn, and neither for the third;

New:
> (c) `capture.known_gaps` and the text rendering state no session gap after the first session, the missing declarations after the second, and both gaps after the third, without a session's name; the answers for the absent and the hidden preceding turn are the same;

The slice has one personal scope and no filter by session, so a plan "over" the third session also sees the other two. That is why the order changes.

### 7b. The lists of a preview

**What is wrong.** The text of every answer is to cite "every item by record and span". In a deletion preview and a deletion status the lists stand in the data only. The command line prints both before it asks, so a second copy would only double long previews.

**Place.** D4 §10.5, "Rendering for the agent".

Old:
> Hub text without citations is labeled "orientation" (RT6, T160).

New:
> Hub text without citations is labeled "orientation" (RT6, T160). A deletion preview and a `deletion_status` list their exact records in the data, page by page. The text gives the number of entries on the page for each list and says that the data names them. Every page is shown before a confirmation can be given.

**Witness.** New row:
> | W-104 | §§10.5, 12.6 | The text of a preview | Preview and confirm a deletion with three targets, two dependents and one hidden dependent, over two pages; read the status. → For each list the text gives the number of entries on its page and refers to the data, which names each entry with its citation. No number includes the hidden dependent. The command line prints data and text of both pages before it asks, and no confirmation token comes earlier. Mutants: a number that counts the hidden dependent; no reference to the data; the prompt after page one |

Appendix B, §10.5: `| C-10.5-19 | Preview and status list their records in the data; the text gives the numbers | W-104 | open | |`

**Recommendation: yes to both.**

## 8. Corrections, put-away notes and lost texts (P81, P84)

The program does all three in the merged tree.

### 8a. A suppression holds for the item (F-CC-02, P81 T-2)

**Place.** D4 §12.4, end.

Old:
> still return them with `status: suppressed` (core §6.6).

New:
> still return them with `status: suppressed` (core §6.6). A suppression holds for the item and not only for the revision that it names: it goes on through corrections and redactions until it is lifted.

**Why.** The operation takes a `target_revision`, so one can read that a new revision ends it. Then a note that was put away comes back when a secret is removed from it, and nobody lifted anything. Core §6.6 speaks of the item: "explicit authorized recall still returns the item with its status".

**Place.** Evidence §4.7, SUPP-1, trajectory.

Old:
> lift the suppression and repeat |

New:
> lift the suppression and repeat. Suppress a second event, correct it and query again, redact it and query again, then lift the suppression on its present revision |

**Place.** SUPP-1, oracle (evidence §4.7).

Old:
> after lifting, the proactive routes return it again |

New:
> after lifting, the proactive routes return it again. The second event stays suppressed after the correction and after the redaction, until it is lifted |

Appendix B, §12.4: `| C-12.4-6 | A suppression goes on through a correction and a redaction | SUPP-1 | open | |`

### 8b. Correction and withdrawal of a coordination record (F-CC-01, F-CC-03, P81 T-3)

**Place.** D4 §12.3, first item.

Old:
> On a coordination record: a new revision superseding it.

New:
> On a coordination record: a new revision superseding it. This needs an open record and the right of §12.1 item 4; on a closed one it is refused with `revision_conflict`, since no status returns to `open` (core §6.9). A retraction follows core §§6.1 and 6.3, is possible on a closed record too, and leaves its status as it is. An attempt without the right is recorded as a conflict and changes nothing.

**Why.** Before P81 a new wording for a finished task opened the task again, and a session could replace another's record through `correct` although `close_coordination` refused it.

**Witness.** New row:
> | W-105 | §§12.1, 12.3; core §§6.1, 6.3, 6.9 | `correct` on a coordination record | For records in each of the five states: a new text and a retraction, by the author's session; by a session that is not the author and holds `curate`; by a session with `write_others` and without `curate`. Let a closing commit between the check and the commit of a new text. Repeat each request. → A new text by the author or the curator applies on the open record alone, a curator's under the curator's name; on the others `revision_conflict`, and the status stays. The author's retraction applies in all five and changes no status; the curator's has the effect that core §6.3 gives to a curator's correction. The third caller's attempts are recorded conflicts, change nothing and do not tell that a record is closed. The closing wins the race. Mutants: the state not checked, or before the log only; `curate` not asked; author and curator taken for one right; the retraction refused on a closed record; a status changed by it |

Appendix B, §12.3: `| C-12.3-8 | A correction or retraction of a coordination record keeps the rules of closing and never reopens it | W-105 | open | |`

### 8c. One lost text does not hold up a rebuild (F-CE-02, P84)

**Place.** D4 §9.5.

Old:
> the old segments serve until the new set covers the population.

New:
> the old segments serve until the new set covers the population. A span whose text failed to open at least twice, while another text of the same scope could be read, does not hold back the switch, also when the index key is rotated (§9.6). It stays in the delta and is reported as not evaluated until it can be checked.

**Why.** An ordinary rebuild did this already; a rotation waited for ever. Then the old key never retires, parts are never merged, and the next rotation is refused. The old parts do not help with that text: a hit is confirmed on the text itself, which cannot be opened.

**Place.** Evidence §4.8, X27, trajectory.

Old:
> a purge crash leaving merge temporaries |

New:
> a purge crash leaving merge temporaries; a rebuild and a rotation of the index key with one payload lost, with every payload shut for a time, and with the lost one put back |

**Place.** X27, oracle (evidence §4.8).

Old:
> temporaries are removed |

New:
> temporaries are removed; with one payload lost both switches complete and the span is reported as not evaluated; with every payload shut neither does, and both complete without a gap afterwards; the payload put back is found under the new key |

**Place.** X27, mutant (evidence §4.8).

Old:
> switching to a partial new set |

New:
> switching to a new set that lacks a span for any reason but the one of §9.5; a rebuild or key rotation that waits for ever for one lost payload; the lost span not reported |

Appendix B, §9.5: `| C-9.5-3 | A lost text does not hold back a rebuild or a rotation and is reported | X27 | open | |`

**Place.** Evidence, Appendix B, C-9.5-2.

Old:
> | C-9.5-2 | Old segments serve until the new set covers the population |

New:
> | C-9.5-2 | Old segments serve until the new set covers the population, a span whose text is lost aside (C-9.5-3) |

**Recommendation: yes to each.**

## 9. Index parts of another version (F-CG-02)

**What is wrong.** D4 §9.3 has every part of another version scanned or "reported unevaluated". So with a second version beside a complete first one, each search said "incomplete" and never stated absence, though nothing was left out. Piece P86 changed the program in its own tree. The rebuild of Amendment 3 will bring two versions side by side.

**Place.** D4 §9.3.

Old:
> a segment of another version is scanned under the plan's version from canonical text, or reported unevaluated (R6 item 4, T146).

New:
> a segment of another version alone makes no gap. Eligible spans without usable coverage of the plan's own version are scanned from canonical text under that version, or reported unevaluated (R6 item 4, T146).

**Witness.** New row:
> | W-106 | §§9.3, 10.4; T146; D1 F-45 | Parts of another version | Two scopes, complete under version 1 of a tier. Build version 2 in one scope in steps, and search both under version 1 after each step. Then ask under version 2 while it covers a part, once with one of its parts damaged. Do this for the lexical index, the references and the vectors. → Under version 1 the status, the counts and the absence statement never change. Under version 2 every span that it does not cover is scanned or reported, in each scope by itself, and absence is stated only where all were evaluated. Mutants: the other version's parts reported as a gap; a missing span not reported; an entry of the other version used as an answer; one scope's coverage taken for both |

Appendix B, §9.3: `| C-9.3-10 | Parts of another version make no gap; spans without the plan's version do | W-106 | open | |`

**Recommendation: yes.**

## 10. Three sentences that say something else than the program

### 10a. The mark on a deferred language (F-CA-05)

**Place.** D4 §8.3.

Old:
> new spans are tagged `und` with `language_processing: deferred` and analyzed

New:
> new spans are tagged `und` and recorded as deferred, the capture's result says `language_tags: deferred_contained`, and the spans are analyzed

**Why.** The state exists. The words `language_processing: deferred` appear in no answer, no core text and no test, so nobody can check them.

**Witness.** New row:
> | W-97 | §§8.3, 14.6 | Deferred language, visible | Save a note in a contained scope, read the capture's result and the owner's `upms status`; approve the identifier in the review, let detection run and read the status again. → The result says `language_tags: deferred_contained`; the status counts the note's spans as waiting for their language, and none after detection. Mutants: The result without the word; spans that wait and are not counted |

Appendix B, §8.3: `| C-8.3-7 | The deferral is stated in the capture's result and in the status | W-97 | open | |`

### 10b. Where the token formats are listed (F-CA-06)

**Place.** D4 §8.2, step 2.

Old:
> credential-shaped tokens of the formats listed in configuration

New:
> credential-shaped tokens of the formats built into the program, whose categories `upms explain-capture` names

**Place.** Evidence §4.8, X31(h).

Old:
> (h) capture a token of each configured credential format

New:
> (h) capture a token of each credential format whose category `upms explain-capture` names

**Why.** A list in the configuration could be shortened or emptied by mistake. In the program, each format has its test. There never was such a setting. A new format needs a new version of the program.

### 10c. Other arguments beside a continuation (F-CB-08)

**Place.** D4 §10.1, first item.

Old:
> A continuation (`continuation_token`) and a re-issue (`plan_ref`) carry none (D-187).

New:
> A continuation (`continuation_token`) and a re-issue (`plan_ref`) carry none (D-187). A continuation serves the next page of its recorded plan. Of the other arguments only `min_position`, `request_id`, `task_ref`, `max_content` and `detail` have an effect on it. Every other one, an unknown one included, is ignored; `plan_ref`, `escalate` and `approval_ref` are refused with `plan_invalid`.

**Why.** D4 names no refusal and no permission. The program ignores them. An agent often repeats its query with the token; a refusal would cost a call and protect nothing, as the page names its plan. **The other way,** a refusal as beside `plan_ref`, would tell an agent that changed a filter that the change has no effect. It needs a change of the program; exact words would come back.

**Witness.** New row:
> | W-98 | §10.1 | Arguments beside a continuation | Continue a search with its token alone; on a copy of the same state, with the token and another `query_text`, `filters`, `consequence_class`, `page_size` and an unknown argument; then with `plan_ref`, with `escalate` and with `approval_ref`. → The first two serve the same items of the same plan, at the plan's class and page size. The last three are refused with `plan_invalid`. Mutants: A page of the new query or filter; the class of the call used for the limits |

Appendix B, §10.1: `| C-10.1-14 | What a continuation takes, ignores and refuses | W-98 | open | |`

**Recommendation: yes to each.**

## Open, not voted

| | What is open | Why it can wait | The plain question |
| --- | --- | --- | --- |
| 1 | Reading an own tagged record, or taking a tag back (D3, core §§7.4, 14.2: "no record-level declassification") | With 1b the owner can delete, and with 1c a mistake is unlikely | Should you be able to take back a tag that you set by mistake? |
| 3 | A list of stored searches that the owner can delete; or keeping the words and saying so (D3, core §12.4 and DL2) | 3b covers searches that showed the note | Do you want to see and delete your old searches yourself? |
| 4 | An end for key offers that no write used. The offer is a stored record, and core §12.3 and DL1 allow no deletion by time. Codex's words for D3 are in its review | The proposed names are stored encrypted, and with 3b every preview and status says that they stay. But nothing can delete them, even when a key with the same name is deleted (P90). P90 proposes 24 hours | May UPMS clear a proposed name that was not used for 7 days, without asking? |
| 9 | The change to a second embedding version. D2 §5 item 4 wants both versions to serve until the new one is measured; D4 §9.7 has one version for a plan | No second version is served. It must be settled before one is | To D2: may one measured version serve all scopes of a plan until the new one covers them and has passed its measurement? |
| 9 | Under version 2, a text part that also holds a filtered-out span is not compared, and the answer does not say so (F-CG-07) | The same | To D4, with the question above: is the number of such parts stated? |
| 9 | D2 §8's order for a first retrieval, and overdue obligations (F-CG-06) | No conflict in the texts: D2 §8 holds for the work that is bound. The program lacks the order; obligations come with Slice 2 | None. The program follows |
| 10 | Who opened a backup (F-CI-05). Core §12.4 wants access records for a restore, D4 §14.1 says that they do not occur. The restore record gives time and backup and no person; a test restore and a payload repair leave nothing | One owner holds the kit | To D3: should UPMS record each opening of a backup's content, tests and repairs included, already with one owner? |

- **C1 to C3 of D-242** are in Amendment 1, with the owner.
- **P87, from a report that is not finished:** a recent event is cut at 240 bytes without a mark; no answer shows the basis of a decision; `expand` of a checkpoint shows a deleted record's bare identity.
- **P90** counts the key of a coordination record in a search answer as memory text, as D2 §2 has it. D4 §10.10 says that this text "is each item's excerpt". P90 proposes to add "and, for a coordination record, its key". New, not reviewed. Also open there: a restore from a base backup does not show the protection statement (core §12.7), and old stores keep some task names in the clear (by reading).
- **P88 asks the owner of D4** one question on control characters in a note; it stays with that piece.
- **`min_position` for overview, context and `expand`** (F-CA-04): D4 §6.4 names no exception, and core §9.5 says "Queries may request a minimum commit position". A question for D3.
- **No text covers:** a registry entry or hub line that cannot be opened stops a rotation (only read, not proven); empty commits at the disk reserve; `deletion_not_ready`; which letters a tag may have (the program refuses `机密`); an owner's correction of Chinese text to `en`.
- **A second human:** `upms status` would show the scopes of others. Needed before that slice, which is not qualified.

**The program is wrong and the text is right:** F-CI-01 first half, F-CI-03 (what the owner is told when backup is switched on or off) and F-CI-04 (P90, not merged); F-CH-02, -07 (P88); F-CH-03, -04; F-CG-01, -03 (P86) and F-CG-06; F-CF-02, -05 (P87); F-CB-01 to -07 (P82); F-CD-01, -02. **With Amendment 3:** points 1 to 3 of draft 1, F-CH-01, -05, -06, F-CE-04, Q-CH-1.

## Limits

- By reading. No probe was run for this draft. The statements about the program come from the reports below, and for points 1, 3, 7 and 8 also from its source. Old texts and orders were checked by script.
- The rows of evidence are proposals. None has run in this form.
- **Sources**, SHA-256; the review is `UPMS_D4_0_86_Amendment_2_Sol_Review_1_2026-12-27.md`, `3cc1597645f57cc9686dfd6825f4d7bf4a0e73067820f912abbbbbd55fb10c7d`:

| Source | SHA-256 |
| --- | --- |
| `UPMS_Increment_16c_D4_0_86_Conformity_CA_Claude_2026-12-27.md` | `84deb0b1da0d95add60483c6f6e46150f5cec6842f0c52c52d5c98934b508553` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CB_Claude_2026-12-27.md` | `f61e5021df33552dcce6056d5a2ba234c7955f2723e1fbb7359313aebb8fbd06` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CC_Claude_2026-12-27.md` | `f5a08a2d4ab629eb93de452c2879fb0e2327c6ed4dda444f049155f645d1ace2` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CD_Claude_2026-12-27.md` | `0aacbd40886c5fd1237e2f730b6d1669f0692cad78fe7d13afd561c6851e6817` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CE_Claude_2026-12-27.md` | `f32a94b8c10fea8763f0832e90d7c70042d205fa8fa8a1868092a2d0d866da11` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CF_Claude_2026-12-27.md` | `dbe7f02f4752fec87cfcd70206c98e6ce14682956acbf25a1e87f3eab0c052ed` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CG_Claude_2026-12-27.md` | `614695cafdad976db9b876fc5369fe89e6efa2de69516a2b8d620c8178d7b4fb` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CH_Claude_2026-12-27.md` | `d0c260588974f09e78fc4d22e4bd8d7626c57c138e831ca18c2925cf288888ba` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CI_Claude_2026-12-27.md` | `94ecb0ecd4d37092ba407913b5eee6603a94241fdde14960de43e69d7ca446d4` |
| `UPMS_Increment_16c_Boost_P80_Report_2026-12-27.md` | `2758f5c076ce94cc032635f30a7e099186ebeb398f382a8461f59e6d801cd6aa` |
| `UPMS_Increment_16c_Boost_P81_Report_2026-12-27.md` | `dec7dc08e4aef463b129cb8e654a6c9f672d123842a5ea8f311800820037e984` |
| `UPMS_Increment_16c_Boost_P82_Report_2026-12-27.md` | `8d8f34ab0dee6bbdfb3fa7c97ab722f85a947a6a9d6cfdac122e98015f3797a9` |
| `UPMS_Increment_16c_Boost_P83_Claude_Review_2026-12-27.md` | `ebab0552e2a9a79f9086589296fa7c6240d207d4e5a6b1d2948231a17c59b199` |
| `UPMS_Increment_16c_Boost_P83_Claude_Review_2_2026-12-27.md` | `52652b089efb653cda587c6c7e1e587f82bc8e9437a45d398b9aa4f44e8ab915` |
| `UPMS_Increment_16c_Boost_P83_Report_2026-12-27.md` | `736a63a587d878387d204d7285dade6b68fb431a339e03ed49f6be404ae9c404` |
| `UPMS_Increment_16c_Boost_P84_Report_2026-12-27.md` | `6d8a44f379231a37699435cec227dcc4293302de3c168f9c3d2922f0bb07d71b` |
| `UPMS_Increment_16c_Boost_P86_Report_2026-12-27.md` (own tree, not merged) | `3dc20ce9657977e4de0150bc4a7138daeea6d072929668968660debad5cd0782` |
| `UPMS_Increment_16c_Boost_P87_Report_2026-12-27.md` (own tree, unfinished) | `d8a54c428d36ecc0cc7d7e5d5999e7967ab2149c9eafc48fb645213b552e09ff` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md` | `6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6` |
| `UPMS_Increment_16c_Boost_P88_Report_2026-12-27.md` (own tree, not merged) | `98e0ebde44c2ce1be41961a354875bffadd2b4931438ae03d9f978bffbcfa961` |
| `UPMS_Increment_16c_Boost_P90_Report_2026-12-27.md` (own tree, not merged) | `aaa87b18cc248dbeeed06419d3a9039b87eb36661f930152a143dab5db9f9a43` |
| `UPMS_D4_0_86_Amendment_3_Draft_1_2026-12-27.md` | `cfec8f863d9c0c6e02361f57a2ab8096d743d1cb0a9604f092fc2a745214eb0c` |

- **Scientific record:** none material. No meaning of D1 changes. Part 6b changes one sentence of D2 on which processing the daily limits count; no value and no method changes.
