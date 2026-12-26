# D4 0.85 · Amendment 16, draft 2: what a hidden record may change in the overview

25 December 2026 · Written by Claude (AI, Opus 5.6), the rules largely after the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text. Codex's review 1 did not pass draft 1. This draft answers it and has not been reviewed.

# For you

One vote. You decided the rule itself on 25 December (question 5 of the architecture changes). This vote is on its detailed rules and checks. The service still needs code and evidence before it can use them.

*Hidden:* marked so that an agent may not read it. *Overview:* the summary page that an agent reads first.

**Shall these detailed rules take effect?** *Recommended: yes.*

- You close "send the report" in private. The agent still sees it, as open. Today it vanishes.
- Ordinary hidden changes no longer use up the overview's allowance of 1,000 saves.
- Overviews and task summaries warn the agent that it may be missing something hidden.

**The price**

- The agent may repeat work, or miss a private update or conflict.
- It can see an entry as open and still be refused when it tries to close or replace it, without learning who acted or what they did.
- Checking changes can use up a separate allowance (proposed: 10,000 changes) or the 0.2 seconds for building the view. The answer is then incomplete, even if few readable changes wait. That, or a slow answer, can hint at something private.
- Deletions, corrections and access restrictions, hidden ones too, can still remove an entry.
- The warnings take room on every such page, even an empty one, and use up the agent's task allowance sooner. Other answers that show an obligation, decision or similar entry carry a shorter one. If room is tight, the agent gets only the warning and a way to go on, or only the latter.

Only you see how often each limit ended a view after something private was checked. This does not prove the cause, and restarts with the service.

**Not measured:** the time for checking, how often it cuts an answer, the room for the warnings.

**No or blank.** The new rules stay unused. Hidden updates can still make the overview out of date, and a private close can still hide an entry. The present warning stays.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, following D3. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 5 of the core's Amendment 1 (D-223) into use, and none of its other four questions. No file is edited.

**"Old" and "New", or a row of the table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`. All texts here are one vote.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§11.1, 11.3, 12.1 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T46, T56, OVL-1, C-11.1-9, C-11.3-1, C-11.3-2; the new rows W-75 to W-77 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of §11.2 (point 3) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its texts of §§11.1 (earlier changes), 12.2 and 20; W-47, W-50 |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | its two texts of §11.1 in Text 8c |

Read with them, unchanged: `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md`, `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`, its section 5.

**Scientific record: none material,** because these are rules for access and display. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE, open until the owner decides:** the present texts of §§11.1 to 11.3 and 12.1 let an ordinary hidden change show through, against D1 F-46.2 and core Amendment 1, section 5 (F-B28-01, F-B28-02; review 1). Texts A to C are the proposed repair in D4.

**How the texts fit together.** Text A says once which changes a view may use, what a build may spend, and that a hidden change alone changes nothing. Text B applies the same decision to the status of a coordination record. Text C gives the one notice. All other places point to these three.

## Text A: one decision for each change, and the caps of a build

Old (D4 §11.3):
> A read applies the projection function to every commit beyond the watermark, bounded by the read-time scan budget (1,000 commits and 200 ms per read, including a whole L0 assembly, core §14.2). If the budget cannot cover the gap,

New:
> **Eligible changes.** A *change* is one record, control or grant change that a commit wrote. It is *eligible* for a view if it lies in the scopes of the view, the reader may know that it exists, and it can affect this view. A build decides this once for each change and uses the decision for the catch-up beyond the watermark, for the change entries of §11.1 and for the check at release. A mixed commit gives only its eligible changes. The start and the age window of the overlay select among eligible changes; they do not decide what is eligible. Corrections, deletions, redactions, suppressions, archive state and current rights act on every line, with their authorized notices, even if their source is not eligible.
>
> **Caps of a build** (core §§10.5.3, 14.2), for all sections of L0 together:
> - *Work:* 1,000 distinct commits beyond the watermark that hold an eligible change, and 10,000 changes judged (**initial default**). Changes are fetched and judged in bounded batches, and each is charged once, before it is judged.
> - *Time:* 200 ms elapsed, from the start of the build to the final fit, with judging, I/O and opening. A step that returns late is discarded, and no further step begins.
>
> One commit or change more than a work cap allows, or the end of the time, ends the unfinished work. The result is the same in each case and does not say which cap it was. The count of earlier changes (§11.1) is made last; if only this count is unfinished at a work cap, it is "not counted" and no line is marked.
>
> **A hidden change alone changes nothing.** If two reads both finish, or both stop at the same readable point, a change that is not eligible and acts on no line of the view makes no difference to what is shown: no status, count, coverage, date, start, page, cursor, offer or recovery. Opaque positions may differ, but their form and budgeting keep a changed position from moving a size, a page boundary or a cursor.
>
> **At release** the existing fence checks scopes, required coverage, sources, rights and controls (§13.1). The page is built again only if its eligible view changed or the fence requires it, and with what is left of the caps. If they do not suffice, the reply is the incomplete result, or for a later page a refusal that lets the same call continue at the same cursor. Unchecked content is never released. If the fence itself cannot be satisfied, its refusal stands.
>
> **The incomplete result.** If a cap ends the work,

The rest of the old sentence stands, with Amendment 12's text on `as_of` after it: affected lines, or the whole hub, are stale and partial, without a current token and with a null `as_of`.

Old (Amendment 10, its text of §20):
> with the last reason (`null` at zero), coverage statistics,

New:
> with the last reason (`null` at zero), and, for the authenticated owner by direct entry only, two numbers since the service started: how many builds of an overview or context for an agent session the work cap, and how many the time cap, ended after judging a change that the reader may not know about (§11.3; each build counts, no cause or single case is named, and the numbers are kept in memory only), coverage statistics,

**Why the two numbers stay.** The core asks for them: "Measure both effects for the owner" (§10.5.3), and, as kept and shown, "how often hidden work cuts a read short". *For* the owner: "What does hiding cost?" *Ordered:* goes with the vote.

## Text B: the status that a reader sees

Old (D4 §12.1):
> A commitment past due shows overdue and is never closed by time.

New:
> A commitment past due shows overdue and is never closed by time.
>
> **Status for a reader.** Which coordination records are chosen, and their status, successor, order, conflicts and cues, come from the inputs that are eligible for the reader (§11.3) at the cut of the page, before anything is selected. This holds for overviews, contexts and their hits, `expand`, `search`, key offers and their re-delivery, and every other reply that shows the status of such a record. An ordinary close or supersession that scope, rights or restriction tags keep from the reader gives no status, successor or source, also after it is suppressed, deleted or purged. An act that the reader's scope, rights and tags allow, but that a correction, deletion, redaction, suppression or archive state keeps from use, has the effect and the authorized notice that it has today, including a withheld line. The rules for explicit and historical recall stay.
>
> **Offers and changes.** Whether every page of an offer was released (item 1) is judged by the rows that the caller may see now. The stored status and the existing checks decide every change. Only an agent session of the sole owner that is allowed to close or supersede a readable record may learn, by a generic `revision_conflict`, that the stored state no longer permits it. This refusal is the same for every kind of hidden act and gives no `current_revision` and no clue to the act, its actor, status or identity. If the caller may read the conflicting revision, §6.2 applies. An attempt without that right is recorded as a conflict, as above, with the same reply and effect whether a hidden act exists or not. A slice with several principals needs its own decision before it uses this exception (core §10.5.5).

Old (Amendment 4, its text of §11.2):
> A line that cannot be divided and has a source the reader may not read is withheld.

New:
> A line that cannot be divided and has a source the reader may not read is withheld. An act that §12.1 excludes for this reader is no source of its line.

Old (Amendment 10, its text of §12.2):
> A checkpoint that the reader may not read, or that is suppressed, changes nothing in the answer.

New:
> A checkpoint that the reader may not read, or that is suppressed, is not selected. Its mere presence can change only the time of the reply and, through a cap of §11.3, make the result incomplete.

*Kept and shown:* nothing new is stored. *For* an agent: "Is this still to do?" *Ordered:* goes with the vote.

## Text C: the one notice

Old (Amendment 12, Text 8c, its text of D4 §11.1):
> Each agent overview or context page carrying content includes the fixed checkpoint warning once in data and once in text. Reserve its room before packing. If no lawful content page fits, use bounded recovery. Once core question 5 and its required follow-through take effect, its full placement and fit rule governs even if 8c was declined. It covers empty pages, requires only the status sentence on a direct answer carrying readable coordination content, and leaves a bare recovery envelope without a notice.

New:
> **The fixed notice:** "a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist." Each outgoing page for an agent session chooses it from what the page is and carries: an overview or context page, also an empty one, takes both sentences; any other page that carries readable coordination content takes only the second; the acknowledgement of a write and a bare recovery envelope take none. It stands once in data and once in text, never depends on a hidden record, and is not stored in an offer or result. Reserve room for it and for all required coverage, in both forms, before packing. `search` charges it to its structure part and the task allowance, every other reply by §10.10. If the page fits with them but no permitted item does, send it with bounded recovery and no item. If it does not fit, send the bare recovery envelope (§10.10).

Old (Amendment 12, Text 8c, its text for Amendment 10, §11.1):
> the agent warning "a newer checkpoint that you cannot read may exist" follows §11.1’s placement and fit rule;

New:
> an agent session gets the fixed notice of this section;

**What this replaces in Amendment 12:** all five sentences of 8c for §11.1. The first now has two sentences of notice and covers empty pages; "Reserve its room before packing" and the recovery are kept and made exact; the last two only announced this text. Votes 8a, 8b, 8d and 8e stand word for word. A stale or cut page still has a null time; only what makes a page stale changes. In W-64 the case "With core Q5’s recommended rule in force" is now the one that applies.

*Kept and shown:* the notice. *For* an agent: "Can I rely on this status?" *Ordered:* goes with the vote.

## Small places

| Place | Old | New |
| --- | --- | --- |
| D4 §11.1, the overlay | change entries for every commit | change entries, from eligible changes only (§11.3), for every commit |
| Amendment 10, its text of §11.1 | with an exact count of earlier changes in the second case and `null`, "not counted", in the first; pageable. | with an exact count of the eligible earlier changes in the second case, and `null`, "not counted", in the first or if a cap of §11.3 ends the count; pageable. |
| Amendment 10, W-50 | Without a checkpoint → the exact count; with one → `null`. | Without an eligible checkpoint → the exact count of eligible earlier changes; with one, or if a cap ends the count → `null`. |
| Amendment 10, W-47 | against the same task without the hidden one → for the agent session | against the same task without the hidden one, both reads finishing or both stopping at the same readable point → for the agent session |
| Evidence, T46 | closed records leave the exact lines | records closed by an act that the reader may read leave the exact lines |
| Evidence, T56 | so the gap is made by commit volume rather than 50 scopes | so the gap is made of real eligible changes in distinct commits rather than 50 scopes, 1,000 and 1,001 by an independent count that includes eligible controls; the oldest commits restrict and delete a record each; every page is read, V-40's version boundary is kept, and the view is current again after catch-up |
| Evidence, OVL-1 | Without a checkpoint the overlay shows the last 7 days with a count of earlier changes | Without a checkpoint the overlay shows the last 7 days with a count of eligible earlier changes, in both forms and through the full walk the same with ordinary hidden changes before and within the 7 days |
| Evidence, C-11.1-9 | Overlay since checkpoint watermark, else last 7 days with earlier count; pageable \| OVL-1 \| covered \| | Overlay of eligible changes since the checkpoint watermark, else last 7 days with earlier count; pageable \| OVL-1, W-50 \| the earlier rule is covered; the extended OVL-1 and W-50 are awaited \| |
| Evidence, C-11.3-1 | Read-time catch-up beyond watermark within 1,000 commits / 200 ms \| T46, X31(p) \| covered \| | Read-time catch-up beyond the watermark within 1,000 commits with an eligible change, 10,000 judged changes and 200 ms \| T46, X31(p), W-75 \| the earlier rule is covered; W-75 is awaited \| |
| Evidence, C-11.3-2 | Budget exceeded: affected lines (or whole hub) `stale, partial`, no consistency token \| T56, V-40 \| covered \| | A cap ends the build: affected lines (or whole hub) `stale, partial`, no consistency token, the cap not named \| T56, V-40, W-75 \| the earlier rule is covered; W-75 and the revised T56 are awaited \| |

## The new evidence rows

**Two stores** have the same readable history; only the second has the hidden records. For the comparison of meaning, clock, identities and opaque tokens are controlled. "Equal" compares data, text, flags, counts, charges, next calls and every page to the last, except the content of opaque tokens and identities. Separately, real positions and tokens are used at a fit boundary: content, accounting and recovery stay equal when only hidden commits move the position, and the continuation goes on at the same readable cursor in each store.

Evidence §4.10 adds:

> | W-75 | §§11.1, 11.3, 13.1, 20; C-11.3-1, -2 | What a hidden change may do to a build | Count eligible commits and judged changes by a means apart from the product. **Commits.** 999, 1,000 and 1,001 eligible commits wait; the second store has 1,001 ordinary hidden ones besides (notes, a coordination record, a close, a checkpoint). One commit is mixed, and one holds several eligible changes. L0, L1 and `get_context` with and without a task → current up to 1,000, incomplete at 1,001, equal in both stores, source pages included. The added commits without the mark → incomplete. The agent's own grant change counts, that of another session does not. A deletion by a control that the agent may not read removes the line and does not count. After the projection has caught up → current, with the same content in both stores. On a copy only hidden work is caught up → still equal. **Judged changes,** at the product's own cap: 9,999, 10,000 and 10,001, once in at most 1,000 commits and once in more → incomplete only at 10,001, in the same words as at 1,001 commits. Two sections of L0 share both work caps. If only the earlier changes exceed the cap → "not counted" and a current page. **Time,** with an injected clock: a wait that returns late while judging, while reading a line, in the last section and at the final fit → incomplete, null `as_of`, no current token, required coverage kept, and no step begins after it. Cut a later page before and after its snapshot and at the final fit → the same call then continues at the same cursor, and no row is repeated or lost. Stop both stores at the same readable point → equal. **Release.** Between build and release put, one at a time, an ordinary hidden commit, an unrelated control and an unrelated grant, and the hidden commit again at each further release of the same request → the page goes out as built. A visible change, and a barrier on a shown record → built again with what is left of the caps. **Owner's numbers.** Work and time each end a build after a hidden change was judged, once with a retry → each number counts builds. The time cap without hidden work → no change. Status by an agent, and by another principal → no such field. A real restart → zero. **Report,** without a pass mark: reply time and ends by cap for the same readable load with and without hidden changes. Mutants: every commit counts; the whole commit counts as eligible; no cap on judged changes, or only one on commits; the gap fetched whole before the cap; the cap named; a barrier skipped as not eligible; the clock read only before a wait; any commit builds the page again |
> | W-76 | §§6.2, 11.2, 12.1; T46, T55 | A hidden close | A readable commitment "send the report" of the agent session, and a readable record with the same key and another value. In the second store the owner ends the commitment by a hidden act: on separate copies fulfilled, released, withdrawn, and superseded by a hidden record. **Read.** L0, L1, `get_context` with a hit on it, `expand`, `search` with its order of hits, a key offer and its re-delivery, before and after catch-up, from cached and from canonical rows → equal in both stores: open, in the offer and in the conflict. The owner sees it ended. **Controls.** The same act without the mark → it leaves the lines and the offer, and `expand` shows the new status. Suppress, and on a copy delete, the readable act → the line is withheld as before this text; do the same to the hidden act → still equal to the store without it. Repeat both after the payload is purged. **Offer.** Release only a part of an offer that lists the commitment, then try the second call before and after the hidden close → refused as incomplete both times. **Change.** With the whole offer released, the session closes, and on a copy supersedes, the commitment → `revision_conflict` in the same form for each kind of hidden act, without `current_revision`; a replay gives the same refusal; no coordination record or act is new or changed, and Amendment 13's rules for the stored result hold. After a readable act both operations → `revision_conflict` with the current revision. A session without the right → a recorded conflict, equal in reply and effect in both stores. Mutants: the act applied before rights are judged; the stored status in `search`, in the offer or in its admission; a suppressed readable act reopens the line; a purged hidden act withholds it; the refusal names the hidden act; the change follows the reader's status |
> | W-77 | §§10.10, 11.1; W-64 | The notice on other pages | For an agent session, one `search` walk with pages with and without coordination content; `expand`, a key offer and its re-delivery; `get_evidence` and `get_history` at a layer that does deliver such content, and apart from that a page with provenance only and an empty one → only the second sentence, once in data and once in text, on exactly the pages that carry the content. Acknowledgements, bare envelopes and replies to the owner → none. A context page with a coordination hit → both sentences once, and no third. Vary the structure, content and task bounds around the first item, for each form: with room for the required page but no item → page, notice and recovery, charged; below that → the bare envelope with its coverage and recovery. In `search`, `max_content` alone is not charged for the notice. No stored offer or result holds it. All of it equal in both stores. W-64's empty, cut and source pages stay. Mutants: the notice chosen by operation alone; only if a hidden act exists; room not reserved; charged as an excerpt; required coverage dropped for it |

## What has to change in the code

Read by search in the tree of piece P44, whose last test runs were still going (`overview.py` there: `e2c22d47088e8c34a30ce1c46598dac1623222da05f2f04d7649db8b77780e65`). Nothing was run.

| Place | Now | Afterwards |
| --- | --- | --- |
| **P44:** `Projection.cut` | Counts all commits of the gap; above 1,000 it takes off only checkpoints that the reader may not use; no cap on that work | Judge in batches by the one decision, with the work cap |
| **P44:** `Projection.overlay` | Makes nearly the same decision a second time, with one query for each commit; counts earlier changes with the rest | Reuse the decisions; count the earlier changes last |
| **P44:** `Page` | Holds scopes, clock, cut, cursor and notices | Also holds what is left of the work cap and the decisions, so that a rebuild uses the rest |
| **P44:** `_accounting_check` with `result.validate` | Any new commit in the scopes builds the page again; after four builds `release_unavailable` | Validate the eligible page and its fences with bounded work under §11.3 |
| **P44:** `build_page`, `CHECKPOINT_NOTICE` | One sentence, chosen by operation and session before the page is known | Chosen when the page is packed; still one field, which `Page.marks` puts in both forms |
| **P44:** cached projections | The completed prefix is used across versions | Reuse only where it gives the reader's canonical view; otherwise build it anew |
| `coordination.py`, `projection_rows` | Takes the applied act first, then drops the record if the act is not readable | The reader's status first; "kept by rights" apart from "kept by a control" |
| `coordination.py`, `_open_rows` (offers and `_admit_offer`) | Stored status | The reader's status, in delivery and admission |
| `coordination.py`, `record` | On a conflict it never names the current revision, not even a readable one | §6.2, as `close` does; same form for all hidden acts |
| `search.py`, `_coordination_population`, `_record_rows` | Stored status | The same status decision, for population, order, display and relation sources |
| Pages of `search`, `get_evidence`, `get_history` and offers | No notice | The second sentence, with its room |
| `daemon.py`, `op_status` | No such numbers | Two, in the owner's branch, by direct entry |
| T56 in `test_increment16c6a_db.py` | Fills the gap with commits that write no record | Real eligible changes |

No table and no stored data change. P44's page state is the right shape for this: one place for the caps, the cursor and the notice.

## The read-through

I read core §§6.9, 10.5 and 14.2 with its Amendment 1, and D4 §§6.2, 7.1, 11, 12.1, 12.2 and 13.1 with Amendments 4, 6, 10, 12 and 13.

- **Left alone because they fit:** D4 §6.2 with Amendment 13; §12.1's "cites a withdrawn record" (the code asks for a readable act); §15's row "Read-time scan budget"; Amendment 12, 8a, 8b, 8d and 8e; evidence V-13, V-40, X31 (p), C-16-12, C-21-7, W-48 and W-63 to W-65.
- **F-D3-52** is answered by §§11.3 and 12.2 and W-47, **F-D3-53** by Text C, W-64 and W-77.
- **Retrieval in `get_context`** is no part of the projection build and keeps its own limits.
- **Drafts not accepted:** no old text is shared with Amendment 11, draft 4, Amendment 14, draft 2, or Amendment 15, draft 1. Draft 1 of Amendment 15 lets work begin again after an expired key "within the time that the operation already has"; here that is the time cap.

## Where this draft differs from the reviewer's words

The reviewer's sentences were joined into Texts A to C, and each rule is said once. These points differ in content or place:

| Finding | Reviewer | Here, and why |
| --- | --- | --- |
| F-A16-01 | Judging may be skipped where completeness and both bounds are proved | Left out. The entries need the same decision anyway, so the text needs no exemption |
| F-A16-01 | Any change over a cap ends unfinished work | Same, and **my addition:** the earlier count comes last and ends alone at a work cap. Otherwise an agent without a checkpoint would get an incomplete overview whenever the store holds more than 10,000 changes |
| F-A16-02 | "generic incomplete coverage or a bounded same-cursor retry" | The incomplete result for a first page, the retry for a later one. P44 already works so |
| F-A16-03, -04 | A paragraph for reads, one for refusals | Same content; admission of an offer and the refusal stand together. "Withdrawn" went into W-76 |
| F-A16-03 | "Access controls" stand among the controls that go on withholding a line | Left out there, because rights and tags are the first case. If the closing act itself gets a tag later, it counts as hidden from then on; a tag on the record still withholds the record |
| F-A16-05 | Sentences for Text C and for P44 | Once, in Text C |
| F-A16-06 | An earlier count that is not established is "unknown" | "Not counted", the words that Amendment 10 has already. The core asks for no third state |
| F-A16-06 | §12.2 repeats controls, notices and 8e | Points to §11.3; 8e stands anyway |
| F-A16-08 | Three numbers | Two. The core asks how often hidden work cuts a read short, not for the total of all builds |
| F-A16-09 | "Earlier evidence covers the earlier rule …" as a remark | In the status cells of the C rows |
| F-A16-10 | The replaced paragraphs in full | Shortened to the asked length. The cost in task allowance, the refusal, the hint from a slow answer and the present 8c warning are kept |
| F-A16-12 | A note that the two core reviews are missing | Not taken over: they are in the project's folder, with the hashes that D-223 records. They were missing only in the reviewer's copy |

## Limits: what is not proved

- I ran no product test and measured nothing. One author report gives 7 to 14 ms for judging 25 to 100 records, two samples each on a busy host. At an even cost, time would end a build long before 10,000 changes. The number may change; a finite cap must stay.
- **More than section 5 of the core asks, so not required here:** one time bound over the release fence and the protection notices as well (P44 names it as open), opaque tokens of one fixed token size (the random part may still vary, R-36), and a remedy for the effect of hidden work on reply time (§7.2 measures it only). That `record` names a readable current revision follows from D4 §6.2, not from the core; it is in W-76 because the refusals must be compared.
- Many readable changes with little hidden work can also reach the 10,000. Then a gap below 1,000 commits is incomplete, which it is not today.
- F-B35-03 to -05 belong to piece P44, F-B35-01 and -02 to Amendment 15. Nothing here closes them.
- F-B28-01 and -02 get their text here. They close in the program only with the code and W-75 to W-77.
- Much of the wording comes from the reviewer, which limits its independence there.
- *What would reopen it:* several people in one area; a report in which hidden changes alone often end a build; harm from an obligation wrongly held open.

## Change map: draft 1 to draft 2

| Finding | Where it went |
| --- | --- |
| F-A16-01 | Text A, "Eligible changes" and "Caps"; the overlay; C-11.3-1 |
| -02 | Text A, "At release"; W-75, Release and Time |
| -03 | Text B, "Status for a reader"; W-76; code, `search.py` |
| -04 | Text B, "Offers and changes"; W-76, Offer and Change; code, `record` and `_open_rows` |
| -05 | Text C; W-77 |
| -06 | Text B, §12.2; the earlier count in Amendment 10, W-50, OVL-1 and C-11.1-9 |
| -07 | Text A, "A hidden change alone changes nothing"; the preface of the rows |
| -08 | Text A, §20; W-75, Owner's numbers and Report |
| -09 | W-75; T56; the status cells of C-11.3-1 and -2 |
| -10 | "For you" |
| -11 | Text A, "initial default" and batches; the code table; Limits |
| -12 | Lineage, checked again |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_16_Draft_1_2026-12-25.md` | `8fa26ee8c9ba8dbae8b46199e46ebb6d12d62adab45ea126cabec30bd1251e1f` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_1_2026-12-25.md` | `dc85b826e16149b6459ddadc95eaadd6cbe1c30c38b69bf7da2b8b4033d05baa` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Core_6_34_Amendment_Sol_Review_4_2026-12-25.md` (F-D3-52, -53) | `024bdcbb69ee9a37e553e0530a8f245f081cb7b715eefaebbcd0232d2aa9e304` |
| `UPMS_Core_6_34_Amendment_Sol_Review_5_2026-12-25.md` (F-D3-57) | `9e84175d648202808cdc82b14a55a91f8d4c00c6ceaf76aae1b11c43a67b9b9c` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md` | `51a78995f57d9b40d10a92f78b3b74dec0e18380a7cc14af6256f31986de06d0` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Increment_16c_Boost_P32R_Sol_Review_2026-12-25.md` (F-B28-01, -02) | `6783c8ae2250dfbd2bb4138954a67f9cf1c3ba9731cfe5c6691c97565bcfac76` |
| `UPMS_Increment_16c_Boost_P32R2_Report_2026-12-25.md` (the 7 to 14 ms) | `6ffae8623402485339b7571057347f3359336d0e1be6878051970a942ffb2d74` |
| `UPMS_Increment_16c_Boost_P32R3_Sol_Review_2026-12-25.md` (F-B35-01 to -05) | `f8d2e22ac59fa182eee3a6368fbe29a9658ac966548bd2a7b4dfda0051490b23` |
| `UPMS_D4_0_85_Amendment_11_Draft_4_2026-12-25.md`, not accepted, read for clashes | `5a9638877a7dc2ab717cd1b51ce31cc63d414d553c8245839acd5119595e296b` |
| `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md`, not accepted, read for clashes | `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001` |
| `UPMS_D4_0_85_Amendment_15_Draft_1_2026-12-25.md`, not accepted, read for clashes | `dd28e3732fad85d170ddee4bd4465f7fad99486fbeb1a79c4b12ce019af7ca9d` |
