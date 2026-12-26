# D4 0.85 · Amendment 16, draft 1: what a hidden record may change in the overview

25 December 2026 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** An author cannot accept its own text. No review has seen this draft yet.

# For you

One vote. You decided the rule itself on 25 December (question 5 of the architecture changes). It stays unused until you accept this detailed text. The program must then still be changed.

*Hidden* means: you marked a record so that an agent may not read it. The *overview* is the summary page that an agent reads first.

**Shall the detailed text take effect?** *Recommended: yes.*

- Hidden changes no longer count when the program decides whether an overview is out of date.
- You close "send the report" in private. The agent still sees it, as open. Today it vanishes for the agent.
- Every overview page tells the agent that something newer may exist that it cannot read. Other answers that show such an entry carry a shorter warning.

**New in this text:**

- If more than 1,000 changes wait for the overview, one read checks at most 10,000. Beyond that the answer is marked incomplete.
- `upms status` shows you how many answers stayed incomplete after hidden changes were checked. The count restarts with the program.

**The price:**

- An agent may repeat work that you closed in private, or miss a private change or conflict. If it should know, close without the mark.
- If it tries to close such an entry itself, it is refused. So it learns that something changed, but not what.
- Checking many hidden changes can use up the time for an answer, which is then incomplete.
- The warnings take room on every page. If room is very short, the agent gets only the warning, or only a hint on how to go on.
- An agent can still lose sight of an entry through your private deletions and restrictions.

The text deletes nothing and changes nobody's rights.

**Not measured:** how long the check takes, how often it leaves an answer incomplete, how much room the warnings take. The 10,000 is my choice.

*No or blank.* Your rule stays unused. Hidden changes still count, a private close still makes the entry vanish, and agents get only today's warning about saved task states.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, following D3. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 5 of the core's Amendment 1 (D-223) into use, and none of its other four questions. No file is edited.

**"Old" and "New", or a row of the table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`. All texts here are one vote.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§11.1, 11.3, 12.1 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T46, T56, OVL-1, C-11.3-1, C-11.3-2; the new rows W-75 to W-77 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of §11.2 (point 3) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its texts of §§12.2 and 20, and W-47 |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | its two texts of §11.1 in Text 8c |

Read with them, unchanged: `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md`, `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`, its section 5.

**Scientific record: none material,** because these are rules for access and display. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes.

## Text A: what counts, and the three limits (F-B28-01)

Old (D4 §11.3):
> A read applies the projection function to every commit beyond the watermark, bounded by the read-time scan budget (1,000 commits and 200 ms per read, including a whole L0 assembly, core §14.2). If the budget cannot cover the gap,

New:
> A read applies the projection function to every commit beyond the watermark that counts for the reader, bounded by the read-time scan budget (core §§10.5.3, 14.2). A commit **counts for the reader** if §11.1's overlay may show this reader a change entry for it in the scopes of the view. It counts once. Deletions, corrections, suppressions, restrictions and rights in force at the read's snapshot act on every line, whether or not their commit counts.
>
> The budget has three limits: (1) 1,000 commits that count; (2) 10,000 judged changes (**initial default**), where a change is one record, control or grant change that a commit of the gap wrote in the scopes of the view; (3) 200 ms for the whole build of the projection, with judging, I/O, opening and every section of L0. A gap of at most 1,000 commits needs no judging. A step that returns after the 200 ms ends the build, and its result is not used. The reply does not say which limit ended the build, and gives no count or detail of judged changes.
>
> At the same resource outcome, that is, if both reads finish or both stop at the same readable point, a commit that does not count changes nothing in the reply, opaque tokens aside: no status, count, coverage, date, start, page or continuation. Such a commit between the build of a page and its release makes the page begin again only if it is a barrier, a control or a change of rights.
>
> If a limit ends the build before the gap is covered,

The rest of the sentence stands, with Amendment 12's text on `as_of` after it.

Old (Amendment 10, its text of §20):
> with the last reason (`null` at zero), coverage statistics,

New:
> with the last reason (`null` at zero), since the program started the number of overview and context builds for agent sessions, and for limit 2 and limit 3 of §11.3 each the number that this limit ended after at least one change was judged that the reader may not know about, coverage statistics,

These two numbers say that hidden work was there, not that it alone was the cause. *Kept and shown:* the three numbers, without content, in memory only. *For* the owner: "What does hiding cost?" *Ordered:* goes with the vote (core Amendment 1, "What is kept, for whom").

## Text B: the status that a reader sees (F-B28-02)

Old (D4 §12.1):
> A commitment past due shows overdue and is never closed by time.

New:
> A commitment past due shows overdue and is never closed by time.
>
> **Status for a reader.** Every reply takes the status, successor, conflicts and cues of a coordination record from the records and acts that its reader may read. An act that closes or supersedes a record, and that the reader's rights or its restriction tags exclude, is for this reader as if it did not exist: the record stays readable, and without a readable closing act it is open, in overviews, contexts, targeted reads, key offers, conflicts and cues alike. This holds also if that act is later deleted or suppressed. An act that this reader could read but for a deletion, correction, redaction or suppression withholds the line as before. The stored status does not change, and it alone decides every write.
>
> **A refused change.** A caller who may close or supersede a record gets `revision_conflict` if its stored status is no longer open. If the caller may not read the act that changed it, the refusal carries no `current_revision` and no field about that act, its actor, its status or its identity. It tells the caller that the proposed change no longer fits. This slice accepts that, since its one human user's sessions learn only of that user's own hidden acts; a slice with several principals needs its own ruling before it uses this rule (core §10.5.5). A caller who may not close the record gets the same reply with and without a hidden act: its attempt is recorded as a conflict, as above.

Old (Amendment 4, its text of §11.2):
> A line that cannot be divided and has a source the reader may not read is withheld.

New:
> A line that cannot be divided and has a source the reader may not read is withheld. An act that §12.1 treats as if it did not exist for this reader is no source of the line.

Old (Amendment 10, its text of §12.2):
> A checkpoint that the reader may not read, or that is suppressed, changes nothing in the answer.

New:
> A checkpoint that the reader may not read, or that is suppressed, changes nothing in the answer, except through the time and the internal work that a read spends on it (§11.3, limits 2 and 3).

*Kept and shown:* nothing new is stored. *For* an agent: "Is this still to do?" *Ordered:* goes with the vote.

## Text C: the fixed notice

Old (Amendment 12, Text 8c, its text of D4 §11.1):
> Each agent overview or context page carrying content includes the fixed checkpoint warning once in data and once in text. Reserve its room before packing. If no lawful content page fits, use bounded recovery. Once core question 5 and its required follow-through take effect, its full placement and fit rule governs even if 8c was declined. It covers empty pages, requires only the status sentence on a direct answer carrying readable coordination content, and leaves a bare recovery envelope without a notice.

New:
> **The fixed notice** is one text of two sentences: "a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist." Each page of an overview or context for an agent session carries it once in data and once in text, an empty, later, source or cut page included. Any other reply to an agent session that shows a coordination record's key, value, status or conflicts carries the second sentence alone, once in data and once in text; the acknowledgement of a write carries none. The notice belongs to the reply, not to a stored offer or result, and never depends on a record that the reader may not read. Reserve its room before packing. If it fits but no permitted item fits on a page that would have content, send the notice with bounded recovery (§10.10) and no content. If it does not fit, send the recovery envelope alone, without a notice.

Old (Amendment 12, Text 8c, its text for Amendment 10, §11.1):
> the agent warning "a newer checkpoint that you cannot read may exist" follows §11.1’s placement and fit rule;

New:
> an agent session gets the fixed notice by the placement and fit rule of this section;

**What this replaces in Amendment 12, exactly.** Of 8c's five sentences for §11.1:

| Sentence of 8c | Now |
| --- | --- |
| 1, "Each agent overview … once in text." | Replaced: two sentences instead of one, and empty pages too |
| 2, "Reserve its room before packing." | Kept |
| 3, "If no lawful content page fits, use bounded recovery." | Replaced by the last two sentences of the new text |
| 4 and 5, "Once core question 5 …" and "It covers …" | Carried out here, so they go |

Votes 8d and 8e stand word for word. The time of a page is still null on a stale or cut page; only what makes a page stale changes. The name of the start is unchanged. Vote 8c's W-64 fits as it stands: its second case, "With core Q5’s recommended rule in force", is now the one that applies.

**For the code (piece P44).** The page state holds one fixed field for the notice, set once from the operation and the kind of session, and both forms render it. Texts A and B put nothing else on a page.

*Kept and shown:* the notice. *For* an agent: "Can I rely on this status?" *Ordered:* goes with the vote.

## Small places

| Place | Old | New |
| --- | --- | --- |
| D4 §11.1, the overlay | change entries for every commit | change entries for every commit that wrote a record, control or grant change that this reader may know about, |
| Evidence, T46 | closed records leave the exact lines | records closed by an act that the reader may read leave the exact lines |
| Evidence, T56 | so the gap is made by commit volume rather than 50 scopes | so the gap is made by the volume of commits that count for the reader (D4 §11.3) rather than 50 scopes |
| Evidence, OVL-1 | Without a checkpoint the overlay shows the last 7 days with a count of earlier changes | Without a checkpoint the overlay shows the last 7 days with a count of the earlier changes that the reader may know about |
| Evidence, C-11.3-1 | Read-time catch-up beyond watermark within 1,000 commits / 200 ms \| T46, X31(p) | Read-time catch-up beyond the watermark within 1,000 commits that count for the reader, 10,000 judged changes and 200 ms \| T46, X31(p), W-75 |
| Evidence, C-11.3-2 | Budget exceeded: affected lines (or whole hub) `stale, partial`, no consistency token \| T56, V-40 | A limit ends the build: affected lines (or whole hub) `stale, partial`, no consistency token, the limit not named \| T56, V-40, W-75 |
| Amendment 10, W-47 | against the same task without the hidden one → for the agent session | against the same task without the hidden one, both reads finishing or both stopping at the same readable point → for the agent session |

## The new evidence rows

"Two worlds" are two copies of one synthetic store with the same readable history. Only the second has the hidden records. Clock, identities and the length of random tokens are fixed, so that a page does not change its size by chance. "Equal" compares data, text, flags, counts, next calls and every page to the last, opaque tokens aside.

Evidence §4.10 adds:

> | W-75 | §§11.1, 11.3, 20; C-11.3-1, -2 | What counts | **Count.** Pause the projection and stop the 200 ms clock. Give an agent session gaps of 999, 1,000 and 1,001 commits that count. In the second world add 1,001 hidden ordinary commits: notes, a coordination record, a close and a checkpoint. L0, L1 and `get_context` with and without a task → current at 999 and 1,000, stale and partial at 1,001, and equal in both worlds, source pages included. Run the projection and compare again. Control: the same added commits without the mark → stale and partial. **Barrier.** The oldest commit of the gap deletes a readable record through a control that the agent may not read → the record is in no line at 1,000 and at 1,001, and that commit is not counted. **Limit 2,** at the product's own number: beside one readable change, 9,999 hidden changes in more than 1,000 commits → current; one more → stale, partial, null `as_of` and no current token, with the same marks and words as at limit 1. **Limit 3,** with an injected clock: a wait that returns after 200 ms while judging, while reading a line and in the last section of L0 → the same marks, and nothing is read or opened after it. Stop both worlds at the same readable point → equal. **Release.** Four times, a hidden ordinary commit lands between build and release → the page goes out as built. A readable commit there, and a barrier there → the page begins again. **The owner's numbers.** One build ended by limit 2 and one by limit 3, each after judging hidden changes, and one ended by limit 3 without any → after a fresh start `upms status` counts three builds, one for limit 2 and one for limit 3; no reply to an agent has these numbers. **Report,** without a pass mark: the time of a read with 1 and 999 commits that count beside 0, 1,001 and 9,000 hidden changes, and how many of these reads a limit ended. Mutants: every commit counts; no limit 2; the reply names the limit; a barrier skipped because its commit does not count; the clock read only before a wait; any commit makes the page begin again |
> | W-76 | §§11.2, 12.1; T46, T55 | A hidden close | A readable commitment "send the report", written by the agent session, and a readable second record with the same key and another value. In the second world the owner closes the commitment by a hidden act: on separate copies fulfilled, released, and superseded by a hidden record. **Read.** L0, L1, `get_context`, `expand`, `search`, a key offer for a similar key and its re-delivery → equal in both worlds, before and after the projection runs: the commitment is there, open, in the offer and in the conflict, and `expand` opens it. The owner sees it closed. **Controls.** The same close without the mark → it leaves the lines and the offer, and `expand` shows the new status. A readable close that is then suppressed, and on a copy deleted → the line is withheld from the overview. A hidden close that is then deleted → still equal to the world without it. **Refused write.** In the second world the agent session closes the commitment, and on a copy supersedes it → `revision_conflict` without `current_revision` and with the same fields for each kind of hidden act; stored status, acts and records are unchanged, and a later `expand` shows it open. After a readable close → `revision_conflict` with the current revision. A session that may not close it → a recorded conflict, with an equal reply in both worlds. Mutants: the act is applied before rights are judged; the key offer uses the stored status; a suppressed readable close reopens the line; the refusal names the hidden act; the write follows the reader's status |
> | W-77 | §11.1; W-64 | The notice in other replies | For an agent session `search` with a coordination hit, `expand`, `get_evidence` and `get_history` of a coordination record, a key offer and its re-delivery, each on its first and a later page → the second sentence once in data and once in text, and not the first. The same reads of a note without coordination content, the acknowledgement of a write, a bare recovery envelope and every reply to the owner → neither sentence. An overview and a context page that hold coordination lines → both sentences once in each form, and no third. A bound that holds the notice and no item → the notice with recovery. One token less than the notice needs → the envelope alone. The stored key offer does not contain it. Each with and without a hidden record in the store → the same. Mutants: the notice only if a hidden act exists; both sentences in `expand`; the status sentence twice in a context page with a coordination hit; room not reserved |

W-69 to W-74 stay free, because other drafts are being written now.

## What the code does now, and what must change

Read in the merged tree by search, not run.

| Place | Now | Needed |
| --- | --- | --- |
| `overview.py`, `Projection.cut` | Counts every commit of the gap. Over 1,000, it takes off only checkpoints that the reader may not see. No limit on that work | Judge all changes of the gap with the test that `Projection.overlay` already makes; limit 2 |
| `overview.py`, `_accounting_check` | Any commit in the scopes of the view makes the page begin again. After four builds the reply is `release_unavailable` | Judge the commits since the snapshot by the same function |
| `overview.py`, `get` | One notice of one sentence, for overview and context, set in one place | The longer text; the second sentence for `expand` |
| `coordination.py`, `projection_rows` | Takes the applied act before rights are judged, then drops the record if the act is not readable | Judge the act's rights first; tell "excluded" from "withheld by a barrier" |
| `coordination.py`, `_open_rows` | Key offers use the stored status | The reader's status |
| `coordination.py`, `close` and `record` | `revision_conflict`; `current_revision` only if the caller may read it | Nothing; only the test is new |
| Replies of `search`, `get_evidence`, `get_history` and key offers | No notice | The second sentence, with its room |
| `daemon.py`, `op_status` | No such numbers | Three numbers |
| T56 in `test_increment16c6a_db.py` | Fills the gap with commits that write no record. They no longer count | A gap of readable changes |

No stored data and no table change. The stored part of an overview holds only excerpts of events and how far the projection has come; status is computed for each read. So no stored overview has to be built again.

## The read-through

I read core §§6.9, 10.5 and 14.2 with its Amendment 1, and D4 §§6.2, 7.1, 11, 12.1, 12.2 and 13.1 with Amendments 4, 6, 10, 12 and 13.

- **These places already fit and are left alone.** D4 §6.2 (`revision_conflict` "with the current revision, if the caller may read it") and Amendment 13's rules on stored results. D4 §15's row "Read-time scan budget". D4 §12.1's "cites a withdrawn record": the code already asks for a readable act. Amendment 12, 8a, 8b, 8d and 8e. Evidence V-13, V-40, X31 (p), C-16-12, C-21-7, W-48, W-50 and W-63 to W-65. W-47's sentence on the warning was already replaced by 8c.
- **F-D3-52** is answered by the texts of §§11.3 and 12.2 and by W-47. **F-D3-53** is answered by Text C, W-64 and W-77.
- **Retrieval in `get_context`** is no part of the projection build. It keeps its own limits, as now.
- **Drafts not yet accepted.** I found no shared old text with Amendment 11, draft 4, or Amendment 14, draft 1. Draft 4 of Amendment 11 only names this subject. If Amendment 15 changes the check before a key or opened text is used, it meets this text in one place: what ends a build at 200 ms (limit 3).

## Limits: what is not proved

- I ran no product test and measured nothing. One author report gives 7 to 14 ms for judging 25 to 100 records, two samples each on a busy host. If that cost grew evenly, the 200 ms would end a read long before 10,000 changes. Limit 2 then only bounds the work if judging becomes faster; the report in W-75 can show that a smaller number is right.
- **My readings, to check first:** (1) "a direct answer" of the core includes a `search` page with a coordination hit, and leaves out the acknowledgement of a write; (2) a readable close that is suppressed or deleted goes on withholding the line, while a hidden one does not; (3) the sentence on a commit between build and release, which the core does not name, but which follows from its rule that hidden commits act only through time and internal work.
- A judged change can be seen in the time of a reply. D4 §7.2 measures timing as a residual and promises no constant time.
- The three numbers for the owner are lost when the program stops.
- F-B35-03 to -05 belong to piece P44, F-B35-01 and -02 to Amendment 15. Nothing here closes them.
- F-B28-01 and -02 get their text here. They close in the program only when the code exists and W-75 and W-76 have passed.
- *What would reopen it:* several people in one area; a report in which hidden changes alone often end a read; harm from an obligation wrongly held open.

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Core_6_34_Amendment_Sol_Review_4_2026-12-25.md` (F-D3-52, -53) | `024bdcbb69ee9a37e553e0530a8f245f081cb7b715eefaebbcd0232d2aa9e304` |
| `UPMS_Core_6_34_Amendment_Sol_Review_5_2026-12-25.md` | `9e84175d648202808cdc82b14a55a91f8d4c00c6ceaf76aae1b11c43a67b9b9c` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md` | `51a78995f57d9b40d10a92f78b3b74dec0e18380a7cc14af6256f31986de06d0` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Increment_16c_Boost_P32R_Sol_Review_2026-12-25.md` (F-B28-01, -02) | `6783c8ae2250dfbd2bb4138954a67f9cf1c3ba9731cfe5c6691c97565bcfac76` |
| `UPMS_Increment_16c_Boost_P32R2_Report_2026-12-25.md` (the 7 to 14 ms) | `6ffae8623402485339b7571057347f3359336d0e1be6878051970a942ffb2d74` |
| `UPMS_Increment_16c_Boost_P32R3_Sol_Review_2026-12-25.md` (F-B35-01 to -05) | `f8d2e22ac59fa182eee3a6368fbe29a9658ac966548bd2a7b4dfda0051490b23` |
| `UPMS_D4_0_85_Amendment_11_Draft_4_2026-12-25.md`, not accepted, read for clashes | `5a9638877a7dc2ab717cd1b51ce31cc63d414d553c8245839acd5119595e296b` |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md`, not accepted, read for clashes | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
