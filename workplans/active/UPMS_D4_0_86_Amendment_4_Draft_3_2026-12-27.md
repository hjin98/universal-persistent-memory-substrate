# D4 0.86 and evidence 1.90 · Amendment 4, draft 3: own tagged records, and saying that search words stay

27 December 2026 · SSDP 7.2.1 · D3 (core), D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 1 (`UPMS_D4_0_86_Amendment_4_Sol_Review_1_2026-12-27.md`): votes 1 and 2a PASS with named words, votes 2b and 3 NO-PASS. Drafts 2 and 3 have only the two that passed, with the named words word for word (table below). 2b and 3 are now Amendment 5. Codex confirmed draft 2 (`UPMS_D4_0_86_Amendment_4_Sol_Confirmation_2026-12-27.md`): vote 2a PASS, vote 1 PASS with named words for W-99 only. Draft 3 puts those in and changes nothing else in the text to be ratified. An author cannot accept its own text.

**How to vote.** Each row is one vote. A yes adopts words. It accepts no program and closes no evidence row.

| Vote | What it says | Text | If it waits |
| --- | --- | --- | --- |
| 1 | the owner can delete an own tagged record | core §12.3, AC1; D4 §§7.1, 7.2, 12.6, R-12; X11, X14 | **harm:** such a record can never be deleted directly |
| 2a | each deletion says that the words of searches stay | D4 §12.6 | **harm:** the owner is not told what is left |

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` (D-243) | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Each old text stands exactly once in its file. Amendment 2 (draft 5), Amendment 3 (draft 3) and Amendment 5 (draft 1) are proposals. They have no old text in common with this one, and every order gives the same result (checked by script). Each vote stands without them and without the other one here. New W rows go below the last W row, new rows of Appendix B after the last row of their section. Numbers used: W-99, W-114, C-12.6-33, C-12.6-36. Annex 6.33 and profile 0.61 are not touched.

| Named words of the review | Where they stand |
| --- | --- |
| F-A4d-01: "Apply this entitlement to tenant status … authorize each later disclosure anew." (five sentences) | D4 §12.6, "Own tagged records", at the end |
| F-A4d-01: "Compare tenant and per-deletion status … an established purge." (two sentences) | W-99, end of the trajectory |
| F-A4d-02: "The status shows this exception at every state. A lifecycle label certifies no clearing of search words." | D4 §12.6, "Words of searches that stay", in place of the last sentence |
| F-A4d-02: "Compare successful responses with and without a matching search at every lifecycle state, including retries." | W-114, end of the trajectory |
| F-A4d-07: "List a readable key only for an ordinarily readable selected record." | D4 §12.6, "Own tagged records" |
| F-A4d-07: W-99 and W-102 pair tagged and readable targets under one key | W-99 only. W-102 belongs to Amendment 2, which is frozen and not in force; an edit of it here would make this text depend on that vote |

No named sentence was changed. W-99 and W-114 also got expected results and mutants for the new steps; those words are mine, and Codex confirmed them, with the words of draft 3 in W-99: the sentences from "Without `write`" to "target page", "Force at least two authorized pages", and the last three mutants.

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
> **Own tagged records** (core §12.3). This paragraph holds only for the authenticated tenant owner by direct entry, while the tenant has one human user (§4.1). That entitlement is checked at every step; access to the command line does not prove it. With `write` on the home scope the owner can select a tagged record by its revision or with its whole scope. A selection by tag takes only what the owner can ordinarily read. Each step of the deletion (preview, re-delivery, confirmation, execution, cancellation, status, stored result, retry and receipt after a restore) names every record that only tags withhold, be it a target, a rendering that goes with it or a dependent, by identity and kind with the words "restricted: text not shown". Nothing else of it is shown: no tag, no label and no coordination key. List a readable key only for an ordinarily readable selected record. If what was shown changes before the deletion takes effect, a first tag on a record included, a confirmation is refused with `preview_changed`, and a scheduled deletion is cancelled with that reason. A further tag on a record already shown as restricted changes nothing. All other checks stay and are made at each step: rights, containment, barriers and release fences. Every agent session and other principal is refused as before. For them, and for a rendering that is withheld for any other reason, the stated limit on renderings (below) stays as it is. Reading, correction, redaction and suppression stay refused to the owner too. Before another human is admitted, this paragraph ends as core §12.3 says. Apply this entitlement to tenant status, including scheduled-deletion listings, from first use. Page all authorized targets before issuing the confirmation token. Before admitting a second human, withdraw it from all new and saved responses. Invalidate previews and cancel scheduled deletions whose shown effects or authority change. Finish established purges and authorize each later disclosure anew.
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

**Seen in the program.** `upms status` lists the scheduled deletions of the whole tenant, by identity and time, without asking who reads (`deletion.scheduled`); only the command line can ask for it. That has to change with this vote, not only before a second human.

**Witness.** New row:
> | W-99 | §§4.1, 6.2, 7.1, 7.2, 12.6, 14.4; core §12.3, AC1; X11, X14, T153, D1 F-46.2, F-53, R8, D-205 B8 | Deletion of an own tagged record | Own tagged records of each kind: a note, a checkpoint, a coordination record under a readable key that also has a readable record, a rendering; beside them one plain note with a tagged rendering of it and a tagged note that cites it. **Owner, direct entry:** delete each by identity, the tagged rendering too; delete the tagged and the readable record of the one key, each alone and both together; the whole scope; select by a tag, used and unused; delete the plain note. After a preview: set a first tag on a target; on a copy a second tag on a tagged one; add a tagged rendering of the target; take `write` away. In the hour of a bulk deletion set a first tag, and on a copy a second one. Read every page, list, number, status, stored result, retry and receipt; ask also over the command line's channel without the owner's entitlement. **Agent session:** the same requests, over a scope with only tagged records and over an empty one; also search with its coverage, overview, context, history and the status of the owner's deletion. **Restore:** (i) an archive from before the tag, with both decisions proved; (ii) the same with only the tag's decision proved; (iii) an archive from between the two, with the log lost and the gap accepted. **Change:** in a fixture that admits a second human, with a deletion scheduled, a preview confirmed by nobody yet and old receipts, ask again as both. Compare tenant and per-deletion status from an unentitled CLI connection before admission. At admission exercise a scheduled deletion and an established purge. Force at least two authorized pages. → The owner sees each tagged record that the deletion takes or that depends on it, by identity, kind and the fixed words, and no tag, text, label, key or time of it. A selection by tag gives the same answer for both tags. A first tag gives `preview_changed`, before the confirmation and in the hour; the fresh preview shows the record as restricted and can be confirmed. A second tag changes nothing. The new rendering is refused with `preview_changed`. Without `write`, refuse the deletion. Without the tagged-deletion entitlement, both status endpoints show only ordinarily visible information. The first usable confirmation token appears on or after the final authorized target page. A key is listed for the readable record alone. The agent's previews, refusals and statuses are those of a store without the tagged records, except for D-205 B8's stated limit, and no search coverage counts them for anyone. (i) stays deleted; in (ii) and (iii) the record is back with its tag, is unreadable and can be deleted again. After the change nobody gets the exception; the open preview is invalid, the scheduled deletion is cancelled where its shown effects or its authority changed, the established purge is finished, and each old receipt is checked anew or refused. Mutants: the exception for an agent session; the channel taken for the entitlement; a tag, time, label or key shown; a selection by tag that finds a tagged record; a first tag that asks for no new confirmation; a silent scope deletion; a tagged rendering or dependent not named to the owner; redaction opened; the check made at the preview only; an old receipt served after the change; the schedule listed to an unentitled connection; the key named for the tagged record; the established purge stopped at the change; a token usable after the first of two pages, restricted identity shown by per-deletion status alone, an affected scheduled deletion executes after admission |

Appendix B, §12.6: `| C-12.6-33 | In the single-human pilot the owner can delete an own tagged record by direct entry and is shown identity and kind alone | W-99 | open | |`

**To build.** One narrow check in `authz` for this route, used at each step of a deletion. The same check guards the list of scheduled deletions. No stored data changes. Until it is built, set no tags. **Recommendation: yes.**

## 2. The words of a search stay after a deletion (F-CI-02)

**What is wrong.** Each search is stored with its words. The owner searches for "dismissal of Ms Zanzibar", finds the note and deletes it. The deletion ends as complete, but the stored search still holds the words. No operation clears a stored search, and no status mentions it. Core §12.4 says that what outlives a deletion holds "no payload text, names of the deleted content".

### 2a. Say it (D4)

This clears nothing and makes nothing conform. The breach of core §12.4 stays open, and the owner is told. Clearing the words is Amendment 5.

**Place.** D4 §12.6, before "Copies".

Old:
> **Copies.** For deletion, a backup copy is material

New:
> **Words of searches that stay.** The words of a search are stored with its plan (§9.2), and core §12.4 lets nothing that outlives a deletion repeat its content. As long as no rule of this section in use clears them, each preview of a deletion, each `deletion_status`, and the acknowledgement of a redaction with each retry say: "UPMS also stores the words of searches. They may repeat this content, and nothing clears them yet. Names once proposed for coordination records, and old task names, may stay too. Backups may hold all of these." `deletion_status` lists them among the retained exceptions as "search words, not cleared". The status shows this exception at every state. A lifecycle label certifies no clearing of search words.
>
> **Copies.** For deletion, a backup copy is material

**Witness.** New row:
> | W-114 | §§12.5, 12.6; core §12.4 | Words that stay are named | Search for a marker, delete the note that was found, and redact the marker in a second note; read each preview, acknowledgement, retry and status, from an agent session and by direct entry, before and after the purge. Do the same with a note that no search ever named. Compare successful responses with and without a matching search at every lifecycle state, including retries. → Every one of these answers has the exact sentences, in both cases, so that they tell nothing about anyone's searches. The status names the retained exception at every state. Mutants: the sentences only where a search exists; the retry without them; the redaction without them; the exception missing at `complete`; a label that is shown as proof that the words are gone |

Appendix B, §12.6: `| C-12.6-36 | Until search words are cleared, every deletion and redaction says that they stay | W-114 | open | |`

**The other answer:** wait for Amendment 5 and say nothing until then. **Recommendation: yes, now.** It is one text in four answers.

## Limits

- By reading. No probe was run, and no row of evidence has run in this form. The statements about the program come from the merged source of today and the reports below. Old texts and orders were checked by script.
- **Not solved here:** taking a tag back; the rules for a second human; clearing search words and recording opened backups (Amendment 5).
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes.

| Source | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_4_Draft_1_2026-12-27.md` | `8486bb984a479a51de20b49905c7a4e16ece3fedaac2d6185b5967aa7678ead0` |
| `UPMS_D4_0_86_Amendment_4_Draft_2_2026-12-27.md` | `73f55093b4b026d006327c244427bce15a8c5a75d30b5a9bcfecc3534c1c3b03` |
| `UPMS_D4_0_86_Amendment_4_Sol_Confirmation_2026-12-27.md` | `2125a8b22bd1767221f00458c0680f39daead1f36b827b9491bccc9645ccaee4` |
| `UPMS_D4_0_86_Amendment_4_Sol_Review_1_2026-12-27.md` | `00e2f051f905ecf25d68e2110bc086e777e123f5f38d938eb6a4119b6eca5d79` |
| `UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md` | `19933d95f04f561c724634c5c9b34f1433747e23bbe8fed04791f70c19cce555` |
| `UPMS_D4_0_86_Amendment_3_Draft_3_2026-12-27.md` | `5a33828caa9fc11cbcf281c9d44cae715fdbeb582b0dc8d1b484b4f776dff350` |
| `UPMS_Owner_Ratification_Core_6_35_Annex_6_33_Profile_0_61_2026-12-27.md` | `8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971` |
| `UPMS_Owner_Ratification_D4_0_86_Amendment_1_2026-12-27.md` | `19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CF_Claude_2026-12-27.md` | `dbe7f02f4752fec87cfcd70206c98e6ce14682956acbf25a1e87f3eab0c052ed` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CI_Claude_2026-12-27.md` | `94ecb0ecd4d37092ba407913b5eee6603a94241fdde14960de43e69d7ca446d4` |
| `UPMS_Increment_16c_Boost_P87_Report_2026-12-27.md` | `83e3f244c251f795aff8b7ee83149c757ecc2304c3c5f150200615ac24d63111` |
| `UPMS_Increment_16c_Boost_P90_Report_2026-12-27.md` | `d0f969af565a7e3b1bf9bf01d45c2af758a2c6eaea5b9c7cc80d64570901e7da` |
