# D4 0.86 and evidence 1.90 · Amendment 2, draft 2: deletion, restore, limits and small corrections

27 December 2026 · SSDP 7.2.1 · D4 and evidence; points 1 and 6 also D3 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not reviewed.** An author cannot accept its own text.

The conformity reports CA to CI and the pieces after them compared the program with the texts in force. This draft holds the ten points that need new words. Each can be decided alone. What concerns text across the borders of its spans (points 1 to 3 of draft 1 and findings F-CH-01, -05, -06, Q-CH-1) went to Amendment 3.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §§7.1, 12.6, 24 R-12 (point 1); §§14.4 step 1, 14.5 (2); §§12.6, 24 R-43 (3); §§12.1, 12.6 (4); §§8.2, 12.5 (5); §16 (6); §10.5 (7); §§9.5, 12.3, 12.4 (8); §§9.3, 9.7, 10.3, 16 (9); §§8.2, 8.3, 10.1, 14.1 (10) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | X14 (1); X31 (7, 10); SUPP-1, X27 (8); new rows W-96 to W-106 and rows of Appendix B |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.3, invariant AC1 (1); §14.2 (6) |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md`, the proposed consolidation, round 5 | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` | the same four places, if it is adopted |

Each old text stands exactly once in its file, those of the core once in both editions (checked by script). New W rows go below W-93. New rows of Appendix B go after the last row of their section. W-94, W-95 and the rows C-9.1-14, C-9.1-15 and C-10.4-5 of draft 1 are left to Amendment 3.

**Overlaps.**
- **Amendment 1** (with the owner now): no place in common. Both change D4 §14.4 (it step 4, this step 1), core §14.2 (it "Backups" and "Recovery", this "Processing limits" and "Corpus envelope") and what a deletion status shows. The script applied both in both orders, with the same result. If its point 7b is adopted, the lines of points 3 and 4 stand beside the lists that it names.
- **Core 6.35.** The old texts are the same, so points 1 and 6 can be decided before or after it. A later consolidation must carry them. Annex 6.33 and profile 0.61 are not touched.
- **Amendment 3** (in work): it may change §§9.3 and 9.5 for a new version of the extraction. Points 8c and 9 add sentences there and change none.
- **Inside this draft:** points 5 and 10b change different words of one sentence in §8.2; points 7 and 10b different parts of X31; points 1, 3 and 4 different places of §12.6. Each can stand alone.

## 1. The owner can delete an own record that has a restriction tag (F-CF-01, SERIOUS CHALLENGE)

**What is wrong.** Core §12.3 says who may delete: "The owner of an item, with `write`". D4 §7.1 item 3 lets a tag that the reader does not satisfy take away every right. No tag is defined in this slice, so every tag bars everyone. After `upms add-restriction-tag` the owner cannot delete the record, a deletion of the whole scope leaves it out without a word, and no operation takes the tag back. The text stays for good. The program follows D4, so the text must change first.

The core is not clear by itself: its invariant AC1 releases "content or existence … only within its restriction tags". A preview that names the record tells the owner that it exists. So this point needs two small changes of the core (D3). They belong to it, and a yes adopts all its words together.

**Place.** Core §12.3.

Old:
> **Who may delete.** The owner of an item, with `write`;

New:
> **Who may delete.** The owner of an item, with `write`, by direct entry also when the item carries restriction tags that the owner does not satisfy (the owner is then shown its identity, kind, scope, time and tags, and no content);

**Place.** Core, invariant AC1.

Old:
> and only within its restriction tags | 7.3.4 | 1a-core |

New:
> and only within its restriction tags, except what §12.3 shows the owner who deletes an own tagged item | 7.3.4, 12.3 | 1a-core |

**Place.** D4 §7.1, item 3.

Old:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny), correction state,

New:
> restriction tags (the reader must satisfy every tag; unknown tag semantics deny; the one exception is §12.6, "Tagged records"), correction state,

**Place.** D4 §7.1, end.

Old:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).

New:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).
>
> **Setting a tag.** `add-restriction-tag`, and every other direct-entry request that sets a tag, first shows which record it concerns and says: "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back. You can still delete the record." It asks once and sets nothing without a yes. Without a terminal it needs `--yes`. These words hold as long as the configuration defines no tag. An agent session sets no tag: a tag in its request is refused with `plan_invalid{reason: restriction_tags}`, since the record would be hidden from its owner too.

**Place.** D4 §12.6, before "Confirm".

Old:
> **Confirm.** `delete_confirm{

New:
> **Tagged records** (core §12.3). By direct entry, the owner of a record who holds `write` on its home scope can delete it whatever tags it carries. This covers the preview and its re-delivery, the confirmation, the check at `execute_at`, the cancellation and the status. For a target whose tags the owner does not satisfy, each of these shows the revision identity, kind, home scope, commit time and tags with the words "restricted: text not shown", and nothing else of it. A selection by tag takes any tag, defined or not. A selection by scope or by tag takes these records with it and lists each one. A dependent with such a tag stays hidden, as before. A tag set between the preview and the execution takes nothing from this right and refuses no confirmation. An agent session gets none of this. It cannot select such a record, its deletion of a scope leaves the record out, and it reads only the fixed line on records that it cannot see. The same holds for a record of another owner, also for a holder of `curate`. Reading, correction, redaction and suppression stay refused, and every other answer about the record stays as its tags require, also after the deletion. A retry, the decision at a start, a replay and a reissue (§§6.2, 14.2, 14.4) follow the same rule.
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

**Why.** Deletion is not reading: it shows no text and removes the risk for which the tag was set. Redaction stays refused, because its refusals would tell where a hidden text's characters begin; the owner has deletion instead. A scope deletion takes tagged records with it: "delete everything" that leaves text behind is the worse surprise, and the preview names each one before the yes. The owner can also use that preview, without a yes, to see which own records carry tags.

**The tag set by an agent** is a finding of this draft, by reading. D4 §12.1 gives `record_coordination` no argument for tags. The program takes `restriction_tags` there and in `close_coordination`, from an agent session too. An agent can so store a record that its user can neither see nor delete, and that nobody mentions.

**Place.** Evidence §4.8, X14, oracle.

Old:
> Both withheld on every path |

New:
> Both withheld on every path but the owner's deletion by direct entry (W-99) |

**Witness.** New row:
> | W-99 | §§7.1, 12.6, 14.4; core §12.3, AC1; X14, T153 | Deletion of a tagged record | The owner tags an own note, a checkpoint, a coordination record written by an agent session and a rendering; one plain note stays beside them. **Setting.** Answer the question with yes, no and end of input; run without a terminal with and without `--yes`; from an agent session send a tag with `record_coordination` and `close_coordination`. **Delete.** By direct entry, on separate copies: each by identity; all by the tag; the whole scope; all records by explicit identities, once without the tagged ones. Add a second tag between preview and confirmation, and in the hour of a bulk deletion. Crash after the log entry and start again; retry. **Others.** Before and after each deletion ask as an agent session for each identity, for the scope's preview, search, overview, context and history of what cites the note. As the owner, read, correct, redact and suppress. With a second principal's tagged record in the scope, repeat as the owner and as a holder of `curate`. **Restore.** (i) An archive from before the tag, with the log proven. (ii) An archive from between tag and deletion, with the log lost and the interval acknowledged. → Without a yes no tag is set; the agent's tag is refused and nothing is stored. The owner's preview, status and prompt show the five facts and the words "restricted: text not shown", and no byte of text, label or key. The selections by tag and scope list every own tagged record. All records by identity is bulk with the tagged ones and is not without them. The second tag changes nothing. Purge ends with evidence for every surface. The agent's answers are those of a store without the tagged records, before and after; its preview has no count of them. The other owner's record stays and is named to nobody. (i) stays deleted. (ii) is back with its tag, is unreadable, and can be deleted again. Mutants: The exception given to an agent session; given to `curate`; the text, label or size shown; the scope deletion silent about the record; redaction opened; a tag in the hour cancels the deletion; the agent told of the record; a tag set without the question |

Appendix B, §7.1: `| C-7.1-11 | Direct entry asks before it sets a tag; an agent session sets none | W-99 | open | |` and §12.6: `| C-12.6-33 | The owner can delete an own tagged record by direct entry and is shown no content | W-99 | open | |`

**To build.** `authz` and `deletion`: one narrow right for the direct route, used by preview, confirmation, execution and status; selection by any tag; the question in the command; the refusal in `coordination.py` and the tool schema. No stored data changes. Tests that hide a record from an agent session through its own request must do so by direct entry.

**Question to D3, not decided by a yes above.** May the owner, by direct entry, read an own tagged record, or take a tag back that was set by mistake? Core §§7.4 and 14.2 say no ("no record-level declassification"). With one owner, that protects nobody from anybody, and a tag set by mistake costs the note. **Recommendation:** have words written for taking a tag back, by re-authenticated direct entry, recorded in the history. A yes to the question commissions words only.

**Cost.** Small in the program. Scripts that use `add-restriction-tag` need `--yes`. **Recommendation: yes.**

## 2. Restore from a folder, and the fixed warning (P81 T-1, F-CC-04)

**What is wrong.** D4 §14.5 has restore discovery look through a target and offer the newest valid archive. No command did this. Piece P81 built it: `upms restore --archive` with a folder. But then the fixed warning of §14.4 says "It has checked no other backup", although the search has just checked several. What the warning means is still true: nobody looked in them for cleaned notes. The words are the owner's choice (D-236), so only the owner can change them.

**Choice (a), recommended: one wording that is true both ways.**

**Place.** D4 §14.4, step 1, the fixed warning.

Old:
> It has checked no other backup.

New:
> It has looked in no other backup for them.

**Place.** D4 §14.4, step 1.

Old:
> Preparing this confirmation consults no other archive and uses no live-instance data.

New:
> Preparing this confirmation consults no other archive and uses no live-instance data. Discovery (§14.5) comes before it. It opens the other archives of the folder only to find the newest valid one, and does not look in them for cleaned notes or removals.

**Place.** D4 §14.5, Discovery.

Old:
> It offers the newest valid candidate and shows its cut and creation time before confirmation.

New:
> It offers the newest valid candidate and shows its cut and creation time before confirmation. `upms restore --archive` starts it when it gets a folder, local or remote, in place of a file. It names the archives that it rejected. The archive that it offers then goes through §14.4 step 1 like one that the owner named. Without a valid candidate nothing is restored.

**Choice (b): no search in a folder.** The warning stays as it is, and the owner always names the file. After the loss of a machine the owner must then find the newest good backup by hand. The part of P81 is taken out, and "Discovery" in §14.5 and BK-2 need other words, which would come back for a vote.

To keep both the words and the search is no choice: the warning would mislead.

**The core.** Its rule on the first confirmation (question 2 of its Amendment 1, as D-236 has it) speaks of "a selected archive"; edition 6.35 also has the sentence "consults no other archive". I read discovery as the act that selects, so the core needs no change. If the owner of D3 reads it otherwise, (a) needs that sentence there too.

**Witness (a).** New row:
> | W-100 | §§14.4, 14.5; BK-2, C-14.4-35 | Restore from a folder | A local and a remote folder with an old valid archive, a newer valid one that lacks a cleaned note's replacement which the old one holds, a damaged one that is newer still, and another file. Restore from the folder; then name the newer archive itself; then a folder without a valid archive. Decline once. → The folder offers the newer valid archive, names the rejected one, and shows the cut, the time and the exact warning of §14.4. The named file gives the same confirmation. No answer says that the old archive holds the replacement, and none says that no other backup was opened. Declined, or without a valid archive: nothing is loaded or changed. Mutants: The old sentence; the damaged archive offered; the replacement mentioned; two wordings for the two ways |

Appendix B, §14.5: `| C-14.5-28 | A folder starts discovery; the offered archive gets the ordinary confirmation and the one warning | W-100, BK-2 | open | |`

**Cost.** One sentence of the program and its tests. **Recommendation: (a).**

## 3. The words of a search outlive the note that they repeat (F-CI-02)

**What is wrong.** Each search is stored with its words. The owner searches for "dismissal of Ms Zanzibar", finds the note and deletes it. The deletion ends as complete, but the stored search still holds the words, and `search{plan_ref}` sends them again. No operation deletes a stored search, and no status mentions it. Core §12.4 says that what outlives a deletion holds "no payload text, names of the deleted content". Annex R3 and D4 reading R-43 keep the query text and name no end.

**Choice (a), recommended: the deletion takes the words of the searches that showed the note, and says what stays.**

**Place.** D4 §12.6, Surfaces.

Old:
> E2 rows; hub lines; caches;

New:
> E2 rows; hub lines; the words of searches that showed the target (below); caches;

**Place.** D4 §12.6, before "Copies".

Old:
> **Copies.** For deletion, a backup copy is material

New:
> **Words of a search.** Together with the target's own fields, purge clears the text of every plan with a release that names the target, and of every plan re-issued from it or refining it: `query_text`, `semantic_text`, `alternatives`, the formula and the values of its atoms. Identity, versions, positions and releases stay. Such a plan can no longer be continued, refined or re-issued; the call is refused as for an unknown plan. A plan that never showed the target keeps its text. So every preview and every `deletion_status` says: "The words of earlier searches that did not show this stay stored." The rule holds for the original of a redaction too.
>
> **Copies.** For deletion, a backup copy is material

**Place.** D4 §24, R-43.

Old:
> The plan keeps its query text | SC-I10B-02

New:
> The plan keeps its query text until a purge clears it (§12.6) | SC-I10B-02

**Choice (b): say it, and change nothing else.** The Surfaces and R-43 stay. In place of the paragraph above: "**Words of a search.** A deletion does not touch stored searches. Every preview and every `deletion_status` says: "The words of your earlier searches stay stored."" The words then stay for good. The owner of D3 would have to read core §12.4 as not covering a stored search.

**Choice (c): stored searches can be deleted by themselves.** You would choose which. It needs a list of searches, a new kind of deletion target and new words. It does nothing for an owner who does not think of it.

**Why (a).** It is what a person expects of a deletion, and it keeps core §12.4 for the usual case. A search that did not show the note cannot be connected with it by rule; the sentence says so. **Limit:** other words of the same search go too, and a search that showed twenty notes loses its words when one of them is deleted.

**Witness (a).** New row:
> | W-101 | §§5.2, 12.6, 24 R-43; core §12.4, DL2, T112 | Words of a search | A note with a marker word. Search for it in four ways: `query_text`, `semantic_text`, an alternative and a formula with an atom. Re-issue one, refine one, and page one that shows the note only on page two. Make one search with the marker that is filtered so that it does not show the note, and one unrelated search. Delete the note; on a copy redact the marker. Crash between purge steps. Restore an archive from before the deletion with the log proven. Open every sealed plan and result with the scope key. → No plan whose release names the note, and none re-issued from it or refining it, holds text; their identities, versions and releases stand. Continuation, refinement and re-issue are refused as for an unknown plan. The filtered search and the unrelated one keep their text. Preview and status carry the exact sentence. `purged_live` is not reported before the texts are cleared. After the restore the same holds before service. Mutants: `query_text` alone cleared; re-issued plans missed; only page one's release looked at; the unrelated plan cleared; the sentence missing; the texts back after the restore |

Appendix B, §12.6: `| C-12.6-34 | Purge clears the words of searches that showed the target; preview and status name what stays | W-101 | open | |`

**To build.** One step in the purge, one surface, one line. Existing deletions that are complete are not opened again. **Recommendation: (a).**

## 4. What stays of a coordination key (F-CI-01, second half)

**The first half needs no new words.** A key offer kept the label of a deleted key. D4 §6.2 already says: "Deleting content a result record shows deletes it from the record too". The program is wrong there, and piece P90 repairs it.

**What the text lacks.** (i) An offer that no write ever used keeps its label for good, and nothing can delete it. (ii) When the last record under a key is deleted, the key with its label stays, and nobody tells the owner or how to name it.

**Place.** D4 §12.1, item 1, end.

Old:
> It is the recovery of a key offer none of whose rows fits (§10.10).

New:
> It is the recovery of a key offer none of whose rows fits (§10.10). **End of an offer.** An offer that no write has used keeps its text for 7 days (**initial default**); then the text is cleared. A call that needs it is refused as for an unknown offer, and a retry of its request gets the outcome without the text. A new offer can be asked for.

**Place.** D4 §12.6, Preview.

Old:
> coordination records whose basis cites them;

New:
> coordination records whose basis cites them; each coordination key that no other live record the caller may read uses, with its identity and label and the words "stays unless you delete it too" (a notice and no effect: its change refuses no confirmation);

**Why.** An unused offer is a working copy, like a staged file that ends after 1 h. Core §12.3 says "Nothing is deleted by a schedule"; I read this for memory items and not for a proposal that was never taken. The words "the caller may read" keep the preview from telling an agent of a hidden record.

**Witness.** New row:
> | W-102 | §§6.2, 12.1, 12.6; core §12.4 | Ends of offers and keys | Ask for an offer with a marker label and leave it; move the clock to just before and just after 7 days; use, re-deliver and retry it. Use another offer and move the clock. Delete the only record under a key, then one of two records under a key, then one beside a record that the caller may not read. After the preview give the key a new record and confirm. → Before the end the offer works; after it no sealed row holds the label, the calls are refused as for an unknown offer, and the retry gives the outcome alone. The used offer is not ended by time. The preview names the key in the first and third case and not in the second, and the new record refuses no confirmation. The named key can be deleted by its identity. Mutants: A used offer cleared; the label left in the result; the hidden record told; the key deleted without being named |

Appendix B: `| C-12.1-27 | The text of an unused offer ends after 7 days | W-102 | open | |` and `| C-12.6-35 | The preview names a key that would be left without a record | W-102 | open | |`

**Cost.** An agent that returns to an offer after a week asks again. **To build:** a small sweep in the service and one list in the preview. **Recommendation: yes.**

## 5. Tokens beside other scripts, and after a redaction (F-RP83-08, F-RP83-01)

**What happened.** The program took a Chinese letter or an underscore beside a token for a part of the same word, so it would store "密钥是AKIA…". It is repaired in the merged tree; an outside review is still due. D4 says nothing on neighbours, so the fault broke no sentence that a test could cite.

**Place.** D4 §8.2, step 2, end.

Old:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable").

New:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable"). An ASCII letter or digit directly before a token hides it, and so does one directly after a token of fixed length. Nothing else beside it does: no letter of another script, no underscore and no mark. The check reads each text that a capture, a correction or a coordination record would store, declarations and labels included. For a rendering it reads each insertion by itself and the assembled text.

**Place.** D4 §12.5, first paragraph, end.

Old:
> removed bytes appear in no surviving store (D3, T04). No model is involved.

New:
> removed bytes appear in no surviving store (D3, T04). No model is involved. The never-store check (§8.2) is not run on the replacement: a redaction adds no text, and a refusal would keep the original. So a text with the form of a token is stored if it stood in the retained bytes before, or if it only arises where bytes were removed.

**Why.** An error of the check should fall on the side of refusal. For the redaction, core §12.5 makes "Retained-byte equality" an acceptance property.

**Witness.** New row:
> | W-96 | §§8.2, 12.5 | Tokens beside other text | For each category of `upms explain-capture` with a token format, put a synthetic token between Chinese, Japanese and Cyrillic letters, after `KEY_`, before `_old` and in brackets. Try it as the text of a note, as a declared term and mention, as a coordination label, as the replacement of a correction and as a rendering's insertion that stands directly after an ASCII letter. Controls: the token directly after an ASCII letter, and a token of fixed length directly before one. Then save a note whose halves of a token are parted by a word, and redact the word. → Each is refused with `never_store_match{category}`, and nothing is staged or stored. The controls are saved. The redaction succeeds, and its replacement has exactly the retained bytes. Mutants: A border that counts letters of every script; a border dropped; insertions read only in the assembled text; the redaction refused |

Appendix B: `| C-8.2-18 | What beside a token hides it, and which texts the check reads | W-96 | open | |` and `| C-12.5-11 | The replacement of a redaction is stored without the never-store check | W-96 | open | |`

**Limits.** A token written directly between ASCII letters is still stored. Notes saved before the repair are not searched for tokens. The text of a search is not covered.

**Cost.** Words and tests; the program does this now. **Recommendation: yes.**

## 6. Two limits of the core that nobody keeps (F-CG-04, F-CF-04, F-CF-03)

Both are values of core §14.2, so each part has a sentence for the core (D3) and one for D4. The two parts can be answered apart.

### 6a. 100 model calls a day

**What is wrong.** Core §14.2 allows "100 model calls and 1 million input+output tokens per principal per day". D2 §7.3, annex R9 and D4 §10.6 refer to it. The program counts nothing: 103 searches with a query vector ran in one test. Taken literally, the limit would stop meaning search after 100 questions, and indexing too. The models here are small, local and free.

**Place.** Core §14.2, Processing limits.

Old:
> 100 model calls and 1 million input+output tokens per principal per day |

New:
> 100 model calls and 1 million input+output tokens per principal per day, for generative models and for every external processor; local language identification, embedding and comparison do not count |

**Place.** D4 §16, before "Read-time scan budget".

Old:
> | Read-time scan budget | Stale and partial lines (§11.3) |

New:
> | Daily processing limits of core §14.2 | Not counted in this slice. They bind generative models and external processors, and none is bound (profile, "Processors"). Local language identification and embedding, a query's included, are bounded by the class budgets (§10.6) and the processing queue below. A revision that binds such a processor builds the count first |
> | Read-time scan budget | Stale and partial lines (§11.3) |

**D2.** The owner of D2 should confirm that §7.3 reads the row in this way. No D2 value changes: the budgets of each search stay.

### 6b. A store larger than the tested size

**What is wrong.** Core §14.2 names 100,000 live event revisions, 1 million live records and 10 GiB, and "beyond this, backpressure, archive review and requalification". D4 §16 does not mention it. The program shows two of the three numbers and does nothing at the bound.

**Choice (a), recommended: warn, and go on saving.**

**Place.** Core §14.2, Corpus envelope.

Old:
> beyond this, backpressure, archive review and requalification.

New:
> beyond this, backpressure, archive review and requalification; in Slice 1a-core this backpressure is a standing warning to the owner, and saves go on.

**Place.** D4 §16, before "Page limit".

Old:
> | Page limit: 30 returned items |

New:
> | Corpus envelope of core §14.2: 100,000 live event revisions; 1 million live canonical records; 10 GiB of protected payloads | `upms status` shows each of the three numbers beside its bound. While one is over its bound it adds: "This store is larger than the size for which UPMS was tested. Searches may be slower or incomplete, and a restore may take longer." Saves go on |
> | Page limit: 30 returned items |

**Choice (b): refuse new notes of agents beyond the bound,** with `quota_exceeded`, while direct entry goes on. That is backpressure in the usual sense. But the bound marks what was tested and not what fits, and a refused note is lost. Exact words would come back.

**Witness.** New row:
> | W-103 | §§10.6, 16, 20; core §14.2 | Limits by day and by size | **Day.** One principal runs 150 searches with a query vector in a day, each under its own task, beside indexing. **Size.** With test bounds, hold each of the three numbers just under, at and over its bound by saving and deleting; save by direct entry and from an agent session at each. → Every search has its similarity result, and no answer names a daily limit; no processor outside the local ones is bound. The status shows three numbers beside their bounds, equal to a count of the canonical rows, and the exact sentence only while one is over. Every save is accepted. Mutants: A stop at 100 calls; the third number missing; the sentence at the bound itself or after the number fell; a save refused |

Appendix B, §16: `| C-16-24 | The daily limits of core §14.2 bind generative and external processors; none is bound | W-103 | open | |` and `| C-16-25 | Beyond the corpus envelope the status warns and saves go on | W-103 | open | |`

**Cost.** 6a: words only. 6b: one number and one line. **Recommendation: 6a yes; 6b (a).**

## 7. What an answer says about gaps, and how a preview lists (P82)

**What is wrong.** Three sentences of D4 §10.5 ask for something else than the program gives after P82. (i) A gap is to be stated "for each session"; the program says that some session has it, without a name. (ii) The text of every answer is to cite "every item by record and span"; in a deletion preview and a deletion status the lists stand only in the data. (iii) It does not say which reads look for session gaps; only `search` does.

**I read the program as right in all three.** Names of sessions would grow without a bound and give the reader nothing to act on. The command line prints data and text together, so the owner sees the lists before the yes; a second copy would double long previews. `expand`, evidence and history show records that were asked for, so a gap elsewhere does not make them incomplete. A search asks whether something is there.

**Place.** D4 §10.5, `coverage`.

Old:
> and session-level gaps (T164): for each session whose records the answer may show, that some of its turns carry no declarations or refer to a preceding turn UPMS does not hold.

New:
> and, in a `search` answer, session-level gaps (T164), one statement for each kind that some session in the effective scopes has: turns without declarations; turns whose preceding turn is recorded as unknown; turns that name a preceding turn that UPMS does not hold or the reader may not read. A turn that the reader may read proves the gap; a hidden turn or session makes none and is not counted. The statement names no session and does not apply the request's filters. Every other read states the profile's gaps alone.

**Place.** D4 §10.5, "Rendering for the agent".

Old:
> Hub text without citations is labeled "orientation" (RT6, T160).

New:
> Hub text without citations is labeled "orientation" (RT6, T160). A deletion preview and a `deletion_status` list their records in the data; the text gives the number of entries on the page for each list and says that the data names them.

**Place.** Evidence §4.8, X31(c), trajectory.

Old:
> (c) capture three sessions, one with a turn that carries no declarations, one with a turn that names a preceding turn UPMS does not hold, and one complete, and run a complete plan over each;

New:
> (c) capture three sessions one after another: a complete one, one with a turn that carries no declarations, and one with a turn that names a preceding turn UPMS does not hold; run a complete plan after each, and `expand` and `discover` after the last;

**Place.** X31(c), oracle.

Old:
> (c) `capture.known_gaps` and the text rendering state the first session's missing declarations, the second's unknown preceding turn, and neither for the third;

New:
> (c) `capture.known_gaps` and the text rendering state no session gap after the first session, the missing declarations after the second, and both gaps after the third, without a session's name; `expand` and `discover` state the profile's gap alone;

**Why X31(c) changes.** The slice has one personal scope and `search` has no filter by session. So a plan "over" the third session also sees the other two.

**Witness.** X31(c) and a new row:
> | W-104 | §§10.5, 12.6 | The text of a preview | Preview and confirm a deletion with three targets, two dependents, a key and one hidden dependent, over two pages; read the status. → For each list the text gives the number of entries on its page and refers to the data, which names each entry; no number includes the hidden dependent; the command line prints both before it asks. Mutants: A number that counts the hidden dependent; no reference to the data; the prompt before the lists |

Appendix B, §10.5: `| C-10.5-19 | Preview and status list their records in the data; the text gives the numbers | W-104 | open | |`

**Cost.** One line in two texts. **The other way** for each: name up to 10 sessions; repeat the lists in the text; look for session gaps in every read. **Recommendation: yes.**

## 8. Three rules for corrections, put-away notes and lost texts (P81, P84)

The program does all three in the merged tree. No review of P81 and P84 stands beside their reports yet.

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
> On a coordination record: a new revision superseding it. It needs the right of §12.1 item 4 and an open record; on a closed one it is refused with `revision_conflict`, since no status returns to `open` (core §6.9). A retraction needs the same right and is possible on a closed record too, whose status it leaves as it is. An attempt without the right is recorded as a conflict and changes nothing.

**Why.** Before P81 a new wording for a finished task opened the task again, and a session could replace another's record through `correct` although `close_coordination` refused it. §12.1 names superseding and closing and says nothing on a retraction. Core §6.3 lets the author retract.

**Witness.** New row:
> | W-105 | §§12.1, 12.3; core §§6.3, 6.9 | `correct` on a coordination record | For records in each of the five states: a new text and a retraction, by the author's session, by the owner, and by another session with `write_others` and without `curate`. Let a closing commit between the check and the commit of a new text. Repeat each request. → A new text by an entitled caller applies on the open record alone; on the others `revision_conflict`, and the status stays. The retraction applies in all five and changes no status. The third caller's attempts are recorded conflicts, with no new text and no change, and it is not told that a record is closed. The closing wins the race. Mutants: The state not checked; checked before the log only; `curate` not asked; the retraction refused on a closed record |

Appendix B, §12.3: `| C-12.3-8 | A correction or retraction of a coordination record keeps the rules of closing and never reopens it | W-105 | open | |`

### 8c. One lost text does not hold up a rebuild (F-CE-02, P84)

**Place.** D4 §9.5.

Old:
> the old segments serve until the new set covers the population.

New:
> the old segments serve until the new set covers the population. A span whose text failed to open at least twice, while another text of the scope could be read, does not hold back the switch, also when the index key is rotated (§9.6). It stays in the delta and is reported as not evaluated.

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

**Cost of 8.** None beyond what is built. **Recommendation: yes to each.**

## 9. Two versions of the vectors side by side, and other words of the search method (F-CG-02, -05, -06, -07)

None of this shows in the installation of today, which has one version of the vectors. It matters when the bench builds the second one.

**Place.** D4 §9.3 (F-CG-02).

Old:
> or reported unevaluated (R6 item 4, T146).

New:
> or reported unevaluated (R6 item 4, T146). It counts as unevaluated only for eligible spans that no published segment of the plan's version covers.

**Place.** D4 §9.7, item 6 (F-CG-05).

Old:
> Any other configuration needs a revision of this text.

New:
> Any other configuration needs a revision of this text. A change of the embedding version takes effect in a scope only when the published segments of the new version cover every span there that the served version covers, the lost texts of §9.5 aside. Until then the old version serves in that scope, and each proposal names its version.

**Place.** D4 §10.3, item 4 (F-CG-07).

Old:
> Vectors are never ranked before they are grouped by chunk.

New:
> Vectors are never ranked before they are grouped by chunk. Under version 2, a chunk that also holds a span outside the request's filters is not compared, so that no excerpt shows that span. The answer gives the number of such chunks; it alone withholds no absence statement.

**Place.** D4 §16, Processing queue (F-CG-06).

Old:
> Saturation stops new nonessential work and reports deferred processing (core §9.5) |

New:
> Saturation stops new nonessential work and reports deferred processing (core §9.5). The place that D2 §8 gives to a first retrieval, and its window of 30 days, begin with the first extraction by a generative model (Slice 2). Until then every span is indexed and embedded without them |

**Why.** First: with a second version beside a complete first one, every search said "partial" and never stated absence, though nothing was left out. Piece P86 has changed the program. Second: D2 §5 item 4 says "both versions serve until the new one is complete and measured", and a plan here uses one version. With the new sentence the old one serves until the new one is whole, so D2 is kept without a mix of scores. The program does not do this yet; it must before configuration 2 can be served. Third: the program does this, but does not count. Fourth: D2 names two things that D4 passed over in silence.

**For D2 to confirm:** that the second and the fourth sentence satisfy its §5 item 4 and §8. **Not covered:** the same question for E1 and E2 (annex R7.5), which Amendment 3 meets with its new version.

**Witness.** New row:
> | W-106 | §§9.3, 9.7, 10.3, 10.4; D2 §5; T146 | Two versions of the vectors | Embed a scope under version 1. Build version 2 in steps and search after each, under both configurations; adopt configuration 2 halfway; save a note meanwhile; lose one payload. Then, under version 2, search with a language filter over a note whose chunk holds an English and a Chinese sentence. → Under configuration 1 the similarity status, the counts and the absence statement never change while version 2 is built. After the adoption the scope is served by version 1, with that version named, until version 2 covers it, and then by version 2; the lost text does not hold it back. No answer mixes scores of two versions. The mixed chunk is not shown and is counted, and an absence statement that is otherwise due stands. Mutants: The other version's parts reported as left out; the switch at the adoption; a mix of versions; the chunk dropped without its number |

Appendix B: `| C-9.3-10 | Parts of another version count as unevaluated only where the plan's version is missing | W-106 | open | |`, `| C-9.7-12 | A new embedding version serves a scope once it covers it | W-106 | open | |` and `| C-10.3-25 | A chunk with a span outside the filters is not compared and is counted | W-106 | open | |`

**Cost.** None today. A little work before the second version is used. **Recommendation: yes.**

## 10. Four sentences that say something else than the program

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

### 10d. Who restored a backup (F-CI-05)

**What is wrong.** Core §12.4 says that restore access "produces access records". D4 §1.2 leaves out such records "beyond what restore needs", and D4 §14.1 says that they do not occur. The two do not fit.

**Place.** D4 §14.1.

Old:
> the format reserves their kinds so later slices add none.

New:
> the format reserves their kinds so later slices add none. In this slice the restore record of §14.4, with its log entry, stands for the access record that core §12.4 asks of a restore. It says when and from which backup, and names no person, since the instance has one owner. A test restore, a listing and `repair-payloads` leave no such record.

**Why.** Core §16 gives access records to the slice for teams. With one owner a name would add nothing. **Witness:** BK-1 already reads the restore record; no new row.

**Cost of 10.** Words and two tests. **Recommendation: yes to each.**

## Left out, with the reason

- **For Amendment 3:** points 1 to 3 of draft 1; F-CH-01, -05, -06; Q-CH-1; F-LEAD-E2-01; annex R7.5 for the exact tiers.
- **The program is wrong and the text is right:** F-CI-01 first half, F-CI-03, F-CI-04 (P90); F-CH-02, -07 (P88); F-CH-03, -04; F-CG-01, -03 (P86); F-CF-02 and F-CF-05 (P87); F-CB-01 to -07 (P82); F-CD-01, -02; F-CE-04 with its test in W-56, which draft 1 had as point 2 and Amendment 3 takes over.
- **P87's open findings,** as its report is not finished: a recent event is cut at 240 bytes without a mark; no answer shows the basis of a decision; `expand` of a checkpoint shows a deleted record's bare identity.
- **`min_position` for overview, context and `expand`** (F-CA-04). D4 §6.4 names no exception, and core §9.5 says "Queries may request a minimum commit position". To narrow it is a question for D3.
- **A registry entry or hub line that cannot be opened stops a rotation; empty commits at the disk reserve** (P84). No text covers them. The first was only read and not proven.
- **An owner's correction of Chinese text to `en`** (CE), not seen on the served path. **`deletion_not_ready`** (P80): no text names the reason. **Which letters a tag may have** (N-CH-3): D4 names no limit, and the program refuses `机密`. **A second human** (N-CI-4): `upms status` would show the scopes of others; needed before that slice.

## Limits

- P88 and P90 had handed in no report when this draft was written.
- By reading. No probe was run for this draft. The statements about the program come from the reports below, and for points 1, 3, 7 and 8 also from its source. The old texts and the two orders with Amendment 1 were checked by script.
- The rows of evidence are proposals. None has run in this form. A yes accepts no code and closes no evidence row.
- **Sources**, SHA-256:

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

- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. Points 6a and 9 ask the owner of D2 to confirm a reading.
