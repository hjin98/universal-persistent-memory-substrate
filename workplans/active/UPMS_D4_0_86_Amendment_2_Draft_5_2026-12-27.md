# D4 0.86 and evidence 1.90 · Amendment 2, draft 5: tags, restore, limits and small corrections

27 December 2026 · SSDP 7.2.1 · D4 and evidence, with short edits of D3 (core, annex) and D2 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 4: every vote that stands here passed there, some with named words. Those words are worked in, and this draft itself has not been reviewed (`answers-to-review-3.md` lists each change). The three votes that did not pass (1a/b, 3a/b and 11) have moved to Amendment 4. An author cannot accept its own text.

**How to vote.** Each row is one vote. Joined letters are one vote. A yes adopts words. It accepts no program and closes no evidence row. The numbers are those of draft 4, so 3 and 11 are missing.

| Vote | What it says | Text | If it waits |
| --- | --- | --- | --- |
| 1c | a question before a tag is set | D4 §7.1 | **harm:** one mistake locks a note for good |
| 1d | agents set no tags | D4 §8.1 | **harm:** an agent can hide a record from its owner |
| 2a/b | restore from a folder, and the fixed warning | core §12.4; D4 §§14.4, 14.5; W-42 | the folder search stays out of use |
| 4 | the preview names a key that is left over | D4 §12.6 | a name stays and nobody says so |
| 5a; 5b | tokens beside other scripts; after a redaction | D4 §8.2; §12.5 | no test can cite the rule |
| 6a–c | the daily limits do not count local models | core §14.2; D2 §7.3, annex R9, R15; D4 §§10.6, 16 | the program breaks a limit that nobody wants |
| 6d/e | a store beyond the pilot limit | core §14.2, AC1; D4 §16 | no warning when the store grows too large |
| 7a; 7b | what answers say about gaps; the lists of a preview | D4 §10.5; X31 | text and program differ, no harm |
| 8a; 8b; 8c | suppression, closed records, a lost text | D4 §§12.4, 12.3, 9.5 | the program does more than the text says, no harm |
| 9 | index parts of another version | D4 §§9.3, 10.4 | during a rebuild every search says "incomplete" |
| 10a; 10b; 10c | three sentences that say something else | D4 §§8.3, 8.2, 10.1 | text and program differ, no harm |

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` (D-243) | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` (D-243) | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |

D4 and evidence are read with Amendment 1 (draft 6, `6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`), in force since today (D-244). Each old text stands exactly once in its file, before and after Amendment 1 is applied (checked by script). New W rows go below the last W row, new rows of Appendix B after the last row of their section.

**Overlaps.**
- **Amendment 3, draft 2** and **Amendment 4, draft 1** (both proposals): no old text in common, and the same result in every order. This draft uses W-96 to W-98, W-100, W-102 to W-106, W-111 and W-112. Amendment 3 keeps W-94, W-95 and W-107 to W-110, Amendment 4 W-99, W-101, W-113 and W-114. Point 9 serves the rebuild of Amendment 3 too.
- **No vote here needs Amendment 4,** and none becomes untrue by it. Until it is adopted and built, a tagged record cannot be deleted directly, the words of searches stay after a deletion, and nothing is recorded about who opened a backup.
- A later consolidation must carry the edits of the core and the annex. Profile 0.61 is not touched.
- **Inside this draft:** 5a and 10b change different words of §8.2; 7a and 10b different parts of X31. Each vote can stand without the others.

## 1. Setting a restriction tag (F-CF-01)

**What is wrong.** No tag is defined in this slice, so every tag bars everyone, the owner included. After `upms add-restriction-tag` nobody can read, correct, redact or directly delete the record, and no operation takes the tag back. A deletion of the whole scope leaves the record out without a word. The one way out today is indirect: deleting a source also removes a tagged rendering of it. **For the user this means: set no tags for now.** Whether the owner may delete such a record is a question for the core and stands in Amendment 4. The two votes here only keep the mistake from happening.

### 1c. A question before a tag is set (D4)

**Place.** D4 §7.1, end.

Old:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).

New:
> There are no deny entries and no inheritance (core §7.3.2, §7.3.5).
>
> **Setting a tag.** A direct-entry request that sets a tag first shows the record's identity and the tag, and says: "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back." It adds "You can still delete the record." where §12.6 allows that, and else "You cannot delete it directly either." The yes holds for this authenticated actor, this exact revision and this tag. At the commit the service checks the right and all three again, and refuses a changed revision or a tag without such a yes. Without a terminal, `--yes` gives it. The words hold as long as the configuration defines no tag.

**What holds today.** §12.6 allows no direct deletion of a tagged record, so the question ends with "You cannot delete it directly either."

**Cost.** Scripts that set tags need `--yes`.

### 1d. Agents set no tags (D4)

**Place.** D4 §8.1, "Model-derived session writes".

Old:
> which authored records carry only as their writer sets them (core §7.4).

New:
> which authored records carry only as their writer sets them (core §7.4). In this slice an agent's call sets no tag: a request that names one is refused with `plan_invalid{reason: restriction_tags}`. Tags that a record already has stay, and derived representations keep the union of their inputs' tags.

**Why.** Core §7.4 lets a writer choose tags. This limits the calls of agents in this slice and not the core's rule. D4 §12.1 names no argument for tags, but the program takes `restriction_tags` in `record_coordination` and `close_coordination` from an agent too. The agent's user could then neither see nor delete the record, and nobody would say so. (Found by reading the source; no probe was run.)

**Witness for 1c and 1d.** New row:
> | W-111 | §§7.1, 7.2, 8.1; core §7.4 | Setting a tag | **1c.** By direct entry set a tag with yes, no and end of input; without a terminal, with and without `--yes`; send the service a tag without a yes, and with the yes for another actor, revision or tag. Between the yes and the commit correct the record; on a copy take the right away. **1d.** From an agent session name a tag in `record_coordination` and in `close_coordination`; then have it close a readable record while direct entry tags that record, and a record that has a tag already. Tag a record that has index entries and a label vector, with a counting stand-in for each processor. → 1c: A tag is set only with the yes for this actor, revision and tag, and the exact words come first, with the last sentence that fits §12.6 as it stands. The changed revision and the lost right are refused. 1d: Requests that name a tag are refused and store nothing. A record with a tag is absent for the agent and is not closed. Each derived entry that remains has the tag of its record, and no processor gets the text of a tagged record. Mutants: a tag without a yes; a yes for another revision taken; the right checked before the question only; the agent's tag stored; the tagged record closed by the agent; a derived entry without the tag; tagged text sent |

Appendix B, §7.1: `| C-7.1-11 | Direct entry asks before it sets a tag | W-111 | open | |` and §8.1: `| C-8.1-15 | An agent's call sets no tag | W-111 | open | |`

**Recommendation: yes to both.**

## 2. Restore from a folder, and the fixed warning (P81 T-1, F-CC-04)

**What is wrong.** D4 §14.5 has a restore search a folder for the newest valid archive. P81 built it. But the fixed warning then says "It has checked no other backup", although the search has just checked several. The warning means something else: nobody looked in them for cleaned notes. The words are the owner's choice (D-236).

### 2a/b. One vote (D3, D4 and evidence)

**Place.** Core §12.4, "The first confirmation".

Old:
> Preparing this confirmation consults no other archive and uses no live-instance data.

New:
> Preparing this confirmation starts after the selection, consults only the selected archive and uses no live-instance data. Before the selection, discovery in a folder reads of the other archives only what it needs to verify that they are valid, their cut and their creation time.

**Place.** D4 §14.4, step 1.

Old:
> Preparing this confirmation consults no other archive and uses no live-instance data.

New:
> Preparing this confirmation starts after the selection, consults only the selected archive and uses no live-instance data. Before the selection, discovery in a folder (§14.5) reads of the other archives only what it needs to verify that they are valid, their cut and their creation time.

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
> | W-100 | §§14.4, 14.5; BK-2, W-42, C-14.4-35 | Restore from a folder | A local and a remote folder with: archive A, held after its snapshot and finished last, so that it has the earlier cut and the later creation time; archive B with the latest cut, which lacks a cleaned note's replacement that A holds; a copy of B's cut created earlier; a damaged archive with a still later cut; another file. Restore from the folder; name B itself; use a folder without a valid archive. Decline once. → The folder offers B by its cut, names the rejected ones, and shows cut, time and the exact warning. Naming B gives the same confirmation. Before the selection only validity, cut and creation time are read; after it only B. No answer says that A holds the replacement. Declined, or without a valid archive, nothing is loaded. Refusal leaves live data unchanged except for access records required by §14.1. Mutants: the archive created last offered; the damaged one offered; the old warning; the replacement mentioned; A read after the selection |

Appendix B, §14.5: `| C-14.5-28 | A folder starts discovery; the latest verified cut gets the ordinary confirmation and the one warning | W-100, BK-2 | open | |`

**The other answer.** No search in a folder: "Restore requires a named archive file. Reject directories before validation." (Codex's words). After the loss of a machine the owner then has to find the best file by hand. "Discovery" in §14.5 and BK-2 would need other words, which would come back for a vote. **Recommendation: yes.**

## 4. A coordination key that is left over (F-CI-01, second half)

When the last record under a key is deleted, the key with its label stays, and nobody tells the owner or how to name it.

**Place.** D4 §12.6, Preview.

Old:
> coordination records whose basis cites them;

New:
> coordination records whose basis cites them; each coordination key of a selected record that the caller may read by itself and for which no other live record that the caller may read remains, with its identity and label and the words "This key stays unless you delete it too. It may have records that you cannot see." (a notice: it deletes no key, and its change refuses no confirmation);

**Witness.** New row:
> | W-102 | §§12.1, 12.6; core §12.4 | A key that is left over | Preview the deletion of the only record under a key; of one of two records; of one beside a record that the caller may not read; of one under a key that the caller may not read; and of a note that a coordination record cites. After the first preview give the key a new record and confirm. Then delete the key by its identity. → The key is named in the first and third case with the exact words, and in no other. The new record refuses no confirmation. Deleting the record deletes no key. Mutants: the hidden record told; the hidden key named; the key deleted with the record; the confirmation refused |

Appendix B, §12.6: `| C-12.6-35 | The preview names a readable key that would be left without a readable record | W-102 | open | |`

**Recommendation: yes.** The first half of F-CI-01 needs no words: D4 §6.2 already asks for it, and piece P90 has repaired the program in the merged tree. Offers used before that repair have no link and keep their labels. P90 proposed other words for this notice; this vote covers them.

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

### 6a–c. One vote (D3, D2 and D4)

**Place.** Core §14.2, Processing limits.

Old:
> 100 model calls and 1 million input+output tokens per principal per day |

New:
> 100 model calls and 1 million input+output tokens per principal per day, for generative processing and for any external processing |

**Place.** D2 §7.3.

Old:
> internal tokens also stay within the principal's daily processing limits (core §14.2: "100 model calls and 1 million input+output tokens per principal per day");

New:
> generative processing and any external processing also stay within the principal's daily processing limits (core §14.2); the local embedding of a query does not count against the day, and still counts against the plan's internal-token limit and the engine cap;

**Place.** Annex R9, item 1.

Old:
> the internal-token limit (within the §14.2 processing limits)

New:
> the internal-token limit (it includes the local embedding of the query; generative processing and any external processing also stay within the daily limits of §14.2)

**Place.** Annex R15, "Effective budget".

Old:
> internal tokens: the class limit, within the §14.2 processing limits;

New:
> internal tokens: the class limit; generative processing and any external processing also within the daily limits of §14.2;

**Place.** D4 §10.6.

Old:
> internal tokens `T` = the class limit within the §14.2 processing limits;

New:
> internal tokens `T` = the class limit (the daily limits of core §14.2 hold for generative processing and any external processing, and this slice binds neither);

**Place.** D4 §16, before "Read-time scan budget".

Old:
> | Read-time scan budget | Stale and partial lines (§11.3) |

New:
> | Daily processing limits of core §14.2 | Not counted in this slice, which binds no generative and no external processor (profile, "Processors"). A revision that binds one builds the count first. The limits of each plan and the engine cap of each build hold as before (§10.6) |
> | Read-time scan budget | Stale and partial lines (§11.3) |

**Place.** D4 §16, Processing queue.

Old:
> Saturation stops new nonessential work and reports deferred processing (core §9.5) |

New:
> Saturation stops new nonessential work and reports deferred processing (core §9.5). Within bound processing, the order and the report of overdue work follow D2 §8 |

The last edit changes no duty: D2 §8 holds already, also for the local models. The program lacks its place for the first retrieval of an unprocessed span and the processing window of 30 days (F-CG-06), and is to follow.

**Witness.** New row:
> | W-103 | §§10.6, 16; core §14.2; D2 §7.3 | Limits by day | One principal runs 150 searches with a query vector in a day, each under its own task, beside indexing; one more search whose query is longer than its class's internal-token limit, and one whose embedding reaches the engine cap in a second build of the response. Leave spans unembedded, let a search reach one of them, and hold the queue. Let one bound obligation age past its processing window. → Every one of the 150 has its similarity result, and no answer names a daily limit. The long query is held to the limit of its class and the slow one to the engine cap. The span that a search reached is embedded before the sweep's. The aged obligation is reported as overdue. No processor outside the local ones is bound. Mutants: a stop at 100 calls; the query's tokens not counted in the plan; the sweep served first; the overdue obligation not reported |

Appendix B, §16: `| C-16-24 | The daily limits of core §14.2 hold for generative and any external processing; none is bound; plan limits hold | W-103 | open | |`

### 6d/e. A store beyond the pilot limit: one vote (D3, D4)

Core §14.2 names 100,000 live event revisions, 1 million live records and 10 GiB, and "beyond this, backpressure, archive review and requalification". The program shows two of the three numbers and does nothing at the bound. A total that counts records withheld by a tag tells that they exist, so AC1 needs an exception. It is given to one reader only: the authenticated tenant owner by direct entry in the single-human pilot. All records are that person's own. (`upms status` already reports the growth of the store by month from all records, as C-20-5 asks.)

**Place.** Core §14.2, Corpus envelope.

Old:
> beyond this, backpressure, archive review and requalification.

New:
> beyond this, backpressure, archive review and requalification. **In the single-human pilot (Slice 1a-core)** the authenticated tenant owner, by direct entry, sees the three totals of the tenant and, beyond them, a standing warning; both count withheld records too, and nobody else sees them. Passing these numbers alone refuses no save. Pilot excess triggers warning, archive review and requalification. Quota and reserve still enforce backpressure. Before another human is admitted, this exception ends, the status checks each reader's current entitlement, and pending actions and saved replies are reauthorized or refused.

**Place.** Core, invariant AC1.

Old:
> and only within its restriction tags | 7.3.4 | 1a-core |

New:
> and only within its restriction tags. In the single-human pilot, the authenticated tenant owner by direct entry receives the totals and warning authorized by §14.2. Retrieval coverage still follows D1 F-46.2 | 7.3.4, 14.2 | 1a-core |

**Place.** D4 §16, before "Page limit".

Old:
> | Page limit: 30 returned items |

New:
> | Corpus envelope of core §14.2: 100,000 live event revisions; 1 million live canonical records; 10 GiB of protected payloads | For the tenant owner alone, whose entitlement is checked at each request (access to the command line does not prove it), `upms status` shows each total beside its bound; records withheld by a tag count (core §14.2). While one is over, it adds: "This store is beyond its pilot limit. Searches may be slower or incomplete, and a restore may take longer. Have UPMS tested for this size before it grows further." Saves go on; the scope quota and the disk reserve hold as before |
> | Page limit: 30 returned items |

**Witness.** New row:
> | W-112 | §§16, 20; core §14.2, AC1; D1 F-46.2 | A store beyond the pilot limit | With test bounds, hold each of the three totals just under, at and over its bound by saving and deleting, with one tagged record among them; save by direct entry and from an agent session at each; then reach the scope quota and the disk reserve. Move one total over its bound with a tagged record alone. Ask for the status as the owner by direct entry, and try it from an agent session, as each service principal, and over the command line's channel without the owner's entitlement. In a fixture that admits a second human, ask again as both, and retry a status request that was answered before. → Three totals beside their bounds, equal to a count of the canonical rows, and the exact sentence only while one is over. Every save is accepted until the quota or the reserve refuses it with its own code. The tagged record moves the owner's total and warning. The agent session cannot ask for the status, and no answer that it gets changes when the bound is passed; a service principal, and a caller without the owner's entitlement, gets neither totals nor warning. After the second human is admitted nobody gets them, and the old answer is refused or checked anew. Mutants: the third total missing; the sentence at the bound or after the total fell; a save refused for the envelope; the quota switched off; the totals or the warning given to anyone else; the channel taken for the entitlement; the old answer replayed after the change |

Appendix B, §16: `| C-16-25 | Beyond the corpus envelope the owner's status warns and saves go on | W-112 | open | |`

The slice has no way to archive a note (D4 §1.2 leaves it to Slice 3), so the warning no longer tells the owner to do so.

**The other answer** for 6d and 6e: agents can no longer save beyond the bound. The bound marks what the pilot was made for and not what fits, and a refused note is lost. Exact words would come back. **Recommendation: yes to both votes.**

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
> (c) capture four sessions one after another: a complete one, one with a turn that carries no declarations, one with a turn whose preceding turn is recorded as unknown, and one with a turn that names a preceding turn UPMS does not hold; run a complete plan after each; on a copy let the named preceding turn exist and be hidden from the reader; then `expand` the last turn;

**Place.** X31(c), oracle.

Old:
> (c) `capture.known_gaps` and the text rendering state the first session's missing declarations, the second's unknown preceding turn, and neither for the third;

New:
> (c) `capture.known_gaps` and the text rendering state no session gap after the first session, the missing declarations after the second, the unknown preceding turn as well after the third, and all three gaps after the fourth, without a session's name; the answers for the absent and the hidden preceding turn are the same; the `expand` states that the preceding turn is not held or not readable;

The slice has one personal scope and no filter by session, so a plan "over" one session also sees the others. That is why the order changes. The program has the gaps of `search`; `expand` states only the profile's gap today, so its sentence has to be built.

### 7b. The lists of a preview

**What is wrong.** The text of every answer is to cite "every item by record and span". In a deletion preview and a deletion status the lists stand in the data only. The command line prints both before it asks, so a second copy would only double long previews.

**Place.** D4 §10.5, "Rendering for the agent".

Old:
> Hub text without citations is labeled "orientation" (RT6, T160).

New:
> Hub text without citations is labeled "orientation" (RT6, T160). For previews and status, place readable citations in data and counts in prose: the data of a deletion preview and of a `deletion_status` lists their records, page by page, each with its record and span where the reader may read it; the text gives the number of entries on the page for each list and says that the data names them. The confirmation token comes only with the last preview page (§12.6).

**Witness.** New row:
> | W-104 | §§10.5, 12.6 | The text of a preview | Preview and confirm a deletion with three targets, two dependents and one hidden dependent, over two pages, from an agent session and on a copy by direct entry; read the status after the confirmation and after the purge, over two pages as well. → In the preview and in the status, for each list, the text gives the number of entries on its page and refers to the data, which names each readable entry with its citation. No number in the agent session's preview or status includes the hidden dependent. The owner's answers by direct entry show of it what §12.6 allows and nothing more. The command line prints data and text of both pages before it asks, and no confirmation token comes earlier. Mutants: a number that counts the hidden dependent; no reference to the data; a readable entry without its citation; the status left out; the prompt after page one |

Appendix B, §10.5: `| C-10.5-19 | Preview and status list their records in the data; the text gives the numbers | W-104 | open | |`

**Recommendation: yes to both.**

## 8. Corrections, put-away notes and lost texts (P81, P84)

In the merged tree the program does 8a and 8b. It does 8c but for one thing: its counter of failures belongs to the index tier and not to the rebuild (`index_retry.attempts`), so a failure from before the rebuild can count as one of the two. That has to change.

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
> the old segments serve until the new set covers the population. A span whose text failed to open twice in this rebuild does not hold back the switch if another text of the same scope can be read at the check that decides it; this also holds when the index key is rotated (§9.6). The span stays in the delta and is reported as not evaluated. A text that is repaired must be checked again.

**Why.** An ordinary rebuild did this already; a rotation waited for ever. Then the old key never retires, parts are never merged, and the next rotation is refused. The old parts do not help with that text: a hit is confirmed on the text itself, which cannot be opened.

**Place.** Evidence §4.8, X27, trajectory.

Old:
> a purge crash leaving merge temporaries |

New:
> a purge crash leaving merge temporaries; a rebuild and a rotation of the index key with one payload lost, with every payload shut for a time, and with the lost one put back; one text that failed twice before this rebuild began and once in it; a lost payload whose only readable peer is in another scope, or can no longer be read at the switch |

**Place.** X27, oracle (evidence §4.8).

Old:
> temporaries are removed |

New:
> temporaries are removed; with one payload lost both switches complete and the span is reported as not evaluated; with every payload shut neither does, and both complete without a gap afterwards; the payload put back is found under the new key; a failure from an earlier rebuild and a peer in another scope do not count: the switch needs two failures in this rebuild and a peer of the same scope that can be read at that moment |

**Place.** X27, mutant (evidence §4.8).

Old:
> switching to a partial new set |

New:
> switching to a new set that lacks a span for any reason but the one of §9.5; a rebuild or key rotation that waits for ever for one lost payload; the lost span not reported; an old failure counted; a peer of another scope taken |

Appendix B, §9.5: `| C-9.5-3 | A lost text does not hold back a rebuild or a rotation and is reported | X27 | open | |`

**Place.** Evidence, Appendix B, C-9.5-2.

Old:
> | C-9.5-2 | Old segments serve until the new set covers the population |

New:
> | C-9.5-2 | Old segments serve until the new set covers the population, a span whose text is lost aside (C-9.5-3) |

**Recommendation: yes to each.**

## 9. Index parts of another version (F-CG-02)

**What is wrong.** D4 §9.3 has every part of another version scanned or "reported unevaluated". So with a second version beside a complete first one, each search said "incomplete" and never stated absence, though nothing was left out. Piece P86 has changed the program in the merged tree. The rebuild of Amendment 3 will bring two versions side by side.

**Place.** D4 §9.3.

Old:
> a segment of another version is scanned under the plan's version from canonical text, or reported unevaluated (R6 item 4, T146).

New:
> a segment of another version alone makes no gap. Eligible spans without usable coverage of the plan's own version are scanned from canonical text under that version, or reported unevaluated (R6 item 4, T146).

**Place.** D4 §10.4.

Old:
> execution coverage shows every segment and the delta evaluated, no cap reached

New:
> execution coverage shows every eligible span evaluated under the plan's version, in its segments or in the delta, no cap reached

**Place.** Evidence, Appendix B, C-9.3-4.

Old:
> | C-9.3-4 | Plan uses only own-version segments; others scanned from canonical text or unevaluated |

New:
> | C-9.3-4 | Plan uses only own-version segments; eligible spans without them scanned from canonical text or unevaluated |

The other conditions of §10.4 stay, the one on a query that could not be embedded among them.

**Witness.** New row:
> | W-106 | §§9.3, 10.4; T146; D1 F-45 | Parts of another version | Two scopes, complete under version 1 of a tier. Build version 2 in one scope in steps, and search both under version 1 after each step. Then ask under version 2 while it covers a part, once with one of its parts damaged. Do this for the lexical index, the references and the vectors. In a separate run, with nothing else wrong, make the embedding of the query fail. With 8c adopted, lose the text of one eligible span under version 1 and rebuild. The runs under a version that is not complete are fixtures of this test; they allow no change of version. → Under version 1 the status, the counts and the absence statement never change. Under version 2 every span that it does not cover is scanned or reported, in each scope by itself, and absence is stated only where all were evaluated, and never while the query could not be embedded. The lost span, whose evaluation remains incomplete, prevents the statement of absence. Mutants: the other version's parts reported as a gap; a missing span not reported; an entry of the other version used as an answer; one scope's coverage taken for both; absence stated beside the failed embedding or the lost span |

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
| 1 | Reading an own tagged record, or taking a tag back (D3, core §§7.4, 14.2: "no record-level declassification") | With 1c a mistake is unlikely. Whether the owner may delete such a record is voted in Amendment 4 | Should you be able to take back a tag that you set by mistake? |
| 1 | A second human: tags, deletion status, scheduled deletions and totals | The slice has one human user | None now. It is designed before a second human is let in |
| 1 | D-205 B8: a hidden rendering can refuse a confirmation | Decided so by you; nothing here makes it worse | None, unless you want to reopen B8 |
| 4 | An end for key offers that no write used. The offer is a stored record, and core §12.3 and DL1 allow no deletion by time. P90 proposes: "A key offer that no committed write has used ends 24 hours after its request (**initial default**)", with its text cleared and its identity kept | The proposed names are stored encrypted. But nothing can delete them today, even when a key with the same name is deleted, and no status names them | May UPMS clear a proposed name that nobody has used after some days, without asking? |
| 9 | The change to a second embedding version. D2 §5 item 4 wants both versions to serve until the new one is measured; D4 §9.7 has one version for a plan | No second version is served, and none may be before this is settled | To D2: may one measured version serve all scopes of a plan until the new one covers them and has passed its measurement? |
| 9 | Under version 2, a text part that also holds a filtered-out span is not compared, and the answer does not say so (F-CG-07) | The same | To D4, with the question above: is the number of such parts stated? |

- **P87** (merged): a recent event is cut at 240 bytes without a mark; no answer shows the basis of a decision; `expand` of a checkpoint shows a deleted record's bare identity. Each needs a sentence of D4 or a judgment.
- **P90** (merged) shows the key of a coordination record in a search answer, in the structure part. D2 §2 counts a label as text of memory; D4 §10.10 says that the memory text "is each item's excerpt". P90 proposes to add "and, for a coordination record, its key". `max_content` does not bound the shown key until then. Not reviewed.
- **P90** also leaves open: a restore from a base backup does not show the protection statement (core §12.7), hits of `get_context` show no key, and old stores keep some task names in the clear (by reading).
- **P88 asks the owner of D4** one question on control characters in a note; it stays with that piece.
- **`min_position` for overview, context and `expand`** (F-CA-04): D4 §6.4 names no exception, and core §9.5 says "Queries may request a minimum commit position". A question for D3.
- **No text covers:** a registry entry or hub line that cannot be opened stops a rotation (only read, not proven); empty commits at the disk reserve; `deletion_not_ready`; which letters a tag may have (the program refuses `机密`); an owner's correction of Chinese text to `en`.
- **A second human:** `upms status` would show the scopes of others. Needed before that slice, which is not qualified.

**The program was wrong and is repaired in the merged tree,** by the reports of the pieces: F-CI-01 first half, F-CI-04 and most of F-CI-03 (P90); F-CF-02, -05 (P87); F-CG-01, -02 and most of -03 (P86). **It is still wrong and the text is right:** the rest of F-CI-03 (base backup) and of F-CG-03; F-CG-06; F-CH-02, -07 (P88); F-CH-03, -04; F-CB-01 to -07 (P82); F-CD-01, -02; the old task names and used key offers (Amendment 4). **With Amendment 3:** F-CH-01, -05, -06, F-CE-04, Q-CH-1. C1 to C3 of D-242 are settled by D-244.

## Limits

- By reading. No probe was run for this draft. The statements about the program come from the reports below, and for points 1, 6d/e, 7 and 8 also from its source. Old texts and orders were checked by script.
- The rows of evidence are proposals. None has run in this form.
- **Sources**, SHA-256; the third review is `UPMS_D4_0_86_Amendment_2_Sol_Review_3_2026-12-27.md`, `e3f053cfa1427697abf95022b3191cebdee337adbdb0f0be61fb358e35388ec3`; the second is `UPMS_D4_0_86_Amendment_2_Sol_Review_2_2026-12-27.md`, `60746d3e09ba12fa24587b74a05897499c1e279e77d4910d01872cd2819f53eb`; the first is `UPMS_D4_0_86_Amendment_2_Sol_Review_1_2026-12-27.md`, `3cc1597645f57cc9686dfd6825f4d7bf4a0e73067820f912abbbbbd55fb10c7d`:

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
| `UPMS_Increment_16c_Boost_P86_Report_2026-12-27.md` | `cff149a3958bb107173b2104fcec712a2e39e19354c59c92942b3e02e5f5c10f` |
| `UPMS_Increment_16c_Boost_P87_Report_2026-12-27.md` | `83e3f244c251f795aff8b7ee83149c757ecc2304c3c5f150200615ac24d63111` |
| `UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md` | `6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6` |
| `UPMS_Increment_16c_Boost_P88_Report_2026-12-27.md` (own tree, not merged) | `de66e53674449b750600f637bc7fe6bf41085a14a1965ef01f433b35f0a05516` |
| `UPMS_Increment_16c_Boost_P90_Report_2026-12-27.md` | `d0f969af565a7e3b1bf9bf01d45c2af758a2c6eaea5b9c7cc80d64570901e7da` |
| `UPMS_D4_0_86_Amendment_3_Draft_2_2026-12-27.md` | `ee21f47c1a29061c58593a5a0fe46748998d213a0319f61eb4e4533f621bdf30` |
| `UPMS_Owner_Ratification_Core_6_35_Annex_6_33_Profile_0_61_2026-12-27.md` (D-243) | `8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971` |
| `UPMS_Owner_Ratification_D4_0_86_Amendment_1_2026-12-27.md` (D-244) | `19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43` |

- **Scientific record:** none material. No meaning of D1 changes. Vote 6a–c changes one sentence of D2 on which processing the daily limits count; no value and no method changes.
