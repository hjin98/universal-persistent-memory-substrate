# D4 0.85 · Amendment 16, draft 11: what a hidden record may change in the overview, with changes to the architecture bounds and their test

25 December 2026 · Written by Claude (AI, Opus 5.6), the rules largely after the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text. Codex's reviews 1 to 10 did not pass drafts 1 to 10. This draft answers review 10 and has not been reviewed.

# For you

You chose the rule on 25 December in question 5 of the architecture changes. This single vote covers the detailed rules, the rules for deciding what fits on a page, and their test. If no entry fits, the reply can still carry a page with the warning, the required counts and the other information about what the page covers, within the same limits. It gives a next step when one is available and explains why when none is available. The service needs the code and evidence before it uses these rules.

*Overview:* the page an agent reads first. *Checkpoint:* a saved note of where work stands. *Allowance:* how much text an agent may be sent for one task.

**Shall these detailed rules take effect?** *Recommended: yes.*

- If you close "send the report" privately, an agent that can still read the original can see it as open. Under the present rules the private close can make it vanish.
- When the overview is catching up, only batches (changes saved together) with changes the agent may see count toward its limit of 1,000 batches.

**The price**

- The agent may repeat work, or miss a private update or conflict.
- If your agent has permission to close or replace an entry it can read, a general refusal can tell it that the change no longer fits what is stored. The refusal gives no details about a private change. This exception applies in the version of the service with one owner, and only to your authorized agent sessions. A shared version needs its own decision before this exception can apply.
- The starting limit is 10,000 checks of individual changes. The service has 0.2 seconds to build the overview. Safety checks and delivery can take longer. An agent without a checkpoint it can use may get a partial overview every time, even when all the changes are readable. The count of older changes may be missing. The service can keep refusing the same later page when the agent tries again. A slow or partial reply can suggest private work.
- Private deletions, corrections and restrictions can still remove an entry.
- Each agent overview or task-summary page carries two warnings, even when the page is empty: there may be a newer checkpoint that the agent cannot read, and a change of status or a conflict that it cannot read. Other agent replies that show an obligation, decision or similar entry it may read carry the second warning alone. If no entry fits, a warning that applies can still be sent with the required page information. The page uses the agent's allowance for the task, and the warnings leave less room for entries. If the warning and required page information cannot fit together, the agent gets only the short reply. It gives a next step when one is available and explains why when none is available.

Only you see the two totals since the service started, for builds that hit a work or time limit after checking something private. The totals do not establish why a build stopped.

Small trials timed some checks. We do not know how often pages would be cut short or how much room the warnings would take.

**No or blank.** These detailed rules stay unused. A private close can still hide a line, and a private update can still make the overview out of date. The current rules still start from a checkpoint the agent may read and warn about private checkpoints on each agent overview or task-summary page that carries content. A reply with no page carries no warning.

# The texts, for the reviewer

SSDP 7.2.1. Texts A to C amend D4 and its evidence. Text D amends the core's bounds and their test. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 5 of the core's Amendment 1 (D-223) into use, and none of its other four questions. No file is edited.

**"Old" and "New", or a row of the table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`. All texts here are one vote, Text D included.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§6.2, 10.10, 11.1, 11.3, 12.1, 13.1, 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T17, T46, T56, OVL-1, V-5, V-40, PG-1, CM-1, CM-6, Q3-2, Q3-9 (a), (l) and (m), C-10.8-2, C-10.10-7, C-10.10-10, C-10.10-15, C-11.1-9, C-11.3-1, C-11.3-2, C-13.1-7, C-13.2-11, C-18-30, the coverage counts of Appendix B; the new rows W-75 to W-77 in §4.10 |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §1 (summary), §10.4.2 item 2 (structure and zero allowance), and §15.1 T169 (two clauses, Text D) |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` (the core's Amendment 1) | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | section 5, the paragraph on the fixed notice (Text D) |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of §11.2 (point 3) |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its item 7, for C-13.2-11 and V-60 |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its texts of §§11.1 (earlier changes), 12.2 and 20; W-47, W-50 |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | its two texts of §11.1 in Text 8c |

The core's Amendment 1 is ratified by `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` (D-223), `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7`.

**Scientific record: none material,** because these are rules for access and display. No scientific result was made, chosen or read, and no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE, open until the owner decides:** the present texts of §§11.1 to 11.3 and 12.1 let an ordinary hidden change show through, against D1 F-46.2 and core Amendment 1, section 5 (F-B28-01, F-B28-02; reviews 1 to 6). Texts A to C are the proposed repair in D4. Draft 2 let an earlier count that a cap had cut stand on a current page. That is taken back. The core's bounds and their test still contradict the notice page of D-223 (reviews 5 and 6); Text D is the proposed repair in D3.

**How the texts fit together.** Text A says once which changes a view may use, what a build may spend, and that a hidden change alone changes nothing. Text B applies the same decision to the status of a coordination record. Text C gives the one notice and its place in §§10.10, 13.1 and 18. Text D brings the core's bounds into line with it. All other places point to these four.

## Text A: one decision for each change, and the caps of a build

Old (D4 §11.3):
> A read applies the projection function to every commit beyond the watermark, bounded by the read-time scan budget (1,000 commits and 200 ms per read, including a whole L0 assembly, core §14.2). If the budget cannot cover the gap, every affected line, or the whole hub when the affected lines cannot be identified, is returned with `stale: true, partial: true`

New:
> **Eligible changes.** A *change* is one record, control or grant change that a commit wrote. It is *eligible* for a view if it lies in the scopes of the view, the reader may know that it exists, and it can affect this view. The catch-up beyond the watermark, the change entries and the earlier count of §11.1 and the check at release all use this one decision. A mixed commit gives only its eligible changes. The start and the age window of the overlay select among eligible changes; they do not decide what is eligible. Corrections, deletions, redactions, suppressions, archive state and current rights act on every line, with their authorized notices, even if their source is not eligible.
>
> **Caps of a build** (core §§10.5.3, 14.2), for all sections of L0 together, any reassembly included:
> - *Work:* 1,000 distinct commits beyond the watermark that hold an eligible change, and 10,000 eligibility checks, each of one change (**initial default**). Fetch candidates in bounded batches from a bounded scan. Charge each eligibility check before it runs. Reuse a decision only while its inputs and applicable rights and controls still hold. Any required new check uses the remaining work and time. A sentinel may establish that more input exists, without judging it beyond the cap.
> - *Time:* 200 ms elapsed from the start of the build, with checks, I/O, opening and the final fit. Stop projection work at expiry and discard any late result, including a late final fit.
>
> **A hidden change alone changes nothing.** If two reads both finish, or both stop at the same readable point, a change that is not eligible and acts on no line of the view makes no difference to what is shown: no status, count, coverage, date, start, page, cursor, offer or recovery. Opaque positions may differ, but their form and budgeting keep a changed position from moving a size, a page boundary or a cursor.
>
> **At release.** For any recheck or reassembly use the remaining projection limits. An ordinary hidden change, an unrelated grant or an unrelated control alone does not cause reassembly. Keep the applicable release and send checks (§13.1). The bounded incomplete reply and the required safety checks may finish after the projection cutoff. They do not run another projection step. If a later page cannot safely serve rows before the cutoff, return a bounded incomplete refusal. For the same pending page, use one generic incomplete refusal for any projection cap that prevents safe delivery. Give no cap name or hint about what stopped the build. Release no row and advance no cursor. The caller can retry with the original continuation unchanged. Keep the existing refusal if the release fence cannot be satisfied.
>
> **The earlier count and the cutoff.** When an earlier count is required, compute it last, within the same caps. A *cutoff* is a cap that leaves needed work undone. An unfinished count is null and is never reported as zero. If the affected coverage cannot be identified, mark the whole hub. Use the same public outcome for all caps. At any cutoff, mark all unfinished coverage stale and partial (`stale: true, partial: true`), including the overlay if its earlier count is unfinished, with null read time

The rest of the old sentence, "and no current consistency token", stands and follows directly, with Amendment 12's text on `as_of`, the opaque position and the coverage after it.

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
> **Status for a reader.** Which coordination records are chosen, and their status, successor, order, conflicts and cues, come from the inputs that are eligible for the reader (§11.3) at the cut of the page, before anything is selected. This holds for overviews, contexts and their hits, `expand`, `search`, key offers and their re-delivery, and every other reply that shows the status of such a record. Judge an ordinary closing or superseding act by the reader's scope, rights and tags at the page cut. An act excluded by those checks contributes no status, successor, conflict, cue or source, including after payload purge. A later tag can exclude the act. Where only the act's eligibility changes, derive status again from the remaining eligible inputs. Apply each mandatory restriction, correction, deletion, redaction, suppression and archive rule independently, with its authorized effects and notices. Withhold an affected line where the applicable control requires it. Preserve explicit and historical recall rules.
>
> **Offers and changes.** Whether every page of an offer was released (item 1) is judged by the rows that the caller may see now. The stored status and the existing checks decide every change. Only an agent session of the sole owner that is allowed to close or supersede a readable record may learn, by a generic `revision_conflict`, that the stored state no longer permits it. This refusal is the same for every kind of hidden act and gives no `current_revision` and no clue to the act, its actor, status or identity. An attempt without that right is recorded as a conflict, as above, with the same reply and effect whether a hidden act exists or not. If the caller may read the conflicting revision, §6.2 applies. Apply the current release rules to a conflict detail on first delivery and on retry. Release a stored current revision only if it can still be disclosed. Otherwise omit that detail or use the applicable release refusal. A retry never adds a conflict detail the stored result did not contain; the stored result itself stands (§6.2). A slice with several principals needs its own decision before it uses this exception (core §10.5.5).

Old (Amendment 4, its text of §11.2):
> A line that cannot be divided and has a source the reader may not read is withheld.

New:
> A line that cannot be divided and has a source the reader may not read is withheld. An excluded ordinary act (§12.1) is no source of derived status. This does not remove a mandatory control or its authorized effect.

Old (Amendment 10, its text of §12.2):
> A checkpoint that the reader may not read, or that is suppressed, changes nothing in the answer.

New:
> An unreadable or suppressed checkpoint is excluded from selection. An ordinary hidden checkpoint can affect reply time, or cause generic incompleteness through the elapsed or internal check cap of §11.3. Preserve mandatory controls and their authorized notices.

*Kept and shown:* nothing new is stored. *For* an agent: "Is this still to do?" *Ordered:* goes with the vote.

## Text C: the one notice, and its place in §§10.10, 13.1 and 18

Old (Amendment 12, Text 8c, its text of D4 §11.1):
> Each agent overview or context page carrying content includes the fixed checkpoint warning once in data and once in text. Reserve its room before packing. If no lawful content page fits, use bounded recovery. Once core question 5 and its required follow-through take effect, its full placement and fit rule governs even if 8c was declined. It covers empty pages, requires only the status sentence on a direct answer carrying readable coordination content, and leaves a bare recovery envelope without a notice.

New:
> **The fixed notice:** "a newer checkpoint that you cannot read may exist. A status change or conflict that you cannot read may also exist." Every agent overview or context page, including a genuinely empty page, takes both sentences. For another agent answer, test candidate pages with the status sentence when they carry readable coordination content. If no permitted item fits on an otherwise content-bearing page, use the notice that would apply to the first permitted item at the unadvanced cursor, or both sentences for an overview or context. Serve that notice with bounded recovery only if it and all required page material fit in both forms. An empty direct answer with no such candidate carries no notice. A write acknowledgement and a bare recovery envelope carry none. The notice stands once in data and once in text, never depends on a hidden record, and is not stored in an offer or result. `search` charges it to its structure part and the task allowance, every other reply by §10.10; a page carrying the notice is released, rechecked and recorded by §13.1. Keep mandatory coverage and choose both forms, the charge and the recovery from the same outgoing page decision. For a recovery call on a charged page, judge the task allowance after charging that page. Apply §10.10's existing order, margins and `task_ref` rule to that balance.

Old (Amendment 12, Text 8c, its text for Amendment 10, §11.1):
> the agent warning "a newer checkpoint that you cannot read may exist" follows §11.1’s placement and fit rule;

New:
> an agent session gets the fixed notice of this section;

Old (D4 §10.10):
> - When the content allowance is zero, that is,

New:
> - **The notice comes first.** For the rules below on a zero allowance, on a `search` where no item fits and on the recovery of the other operations: Apply the notice-and-recovery rule of §11.1 before choosing an envelope-only result. A search recovery page with no item has zero excerpt cost. Its notice and required structure must fit both the structure and task allowances. If they do not fit, send the bare envelope and use the applicable recovery rule. When no permitted item fits on a page that would carry an item, report the limit and leave the cursor unadvanced. The applicable recovery under §§10.10 and 11.1 takes the place of the ordinary item continuation in this case.
> - When the content allowance is zero, that is,

Old (D4 §10.10):
> the response is the envelope alone with `status: budget_limited`, the counts and

New:
> the response has `status: budget_limited`, the counts and

Old (D4 §10.10):
> or escalation, §10.6). A continuation, refetch or retry at a zero allowance gets the same answer.

New:
> or escalation, §10.6). If §11.1 permits the notice with recovery, send it with the applicable bounded recovery. Otherwise send the envelope alone. For each continuation, refetch or retry, apply these rules using the current permissions, requested limits and remaining task allowance.

Old (D4 §10.10):
> but no one-item `search` page fits, the answer is the envelope alone, `budget_limited`.

New:
> but no one-item `search` page fits, the answer is `budget_limited`. If §11.1 permits the notice with recovery, send it with the applicable bounded recovery. Otherwise send the envelope alone.

Old (D4 §10.10):
> and never offers a call that cannot progress, such as the request it answers, unchanged.

New:
> and never offers a call that cannot progress, such as the request it answers, unchanged. The transient projection-cutoff refusal in §11.3 is a retry of the pending page using the caller's original arguments. It is separate from recovery for a page that cannot fit. The refusal does not echo the continuation token.

Old (D4 §13.1):
> A response without memory content (an envelope-only response, a write acknowledgement), other than

New:
> A page carrying the notice uses the release-record path and charges the actual outgoing content and structure sizes, even if it releases no items. Recheck the permissions and controls on the inputs used to choose its notice, coverage and recovery under the applicable release and send rules. The release right covers the scopes of those inputs until send under §13.2. Record only items actually served as released. Use the existing accounting rule for a bare envelope. Any other response without memory content (an envelope-only response, a write acknowledgement), other than

Old (D4 §18):
> `budget_limited` (not an error: a response whose content allowance is zero; the envelope alone, §10.10)

New:
> `budget_limited` is a response status. For a delivery with no item that fits, apply §§10.10 and 11.1. Send the bounded recovery with the notice page when required and it fits. Otherwise send the recovery envelope alone. For terminal search execution, apply §16 and serve checked items and their page continuations within the delivery bounds.

**What this replaces in Amendment 12:** all five sentences of 8c for §11.1. The first now has two sentences of notice and covers empty pages; "Reserve its room before packing" becomes the test of each candidate page with its notice; the recovery is made exact; the last two only announced this text. Votes 8a, 8b, 8d and 8e stand word for word. A stale or cut page still has a null time; only what makes a page stale changes. In W-64 the case "With core Q5’s recommended rule in force" is now the one that applies.

*Kept and shown:* the notice. *For* an agent: "Can I rely on this status?" *Ordered:* goes with the vote.

## Text D: the core's bounds, and their test

The same vote changes the architecture's structure and zero-allowance rules and their test. The core's existing rules still tie structure to memory text and require the envelope alone at zero allowance. Your yes includes these core changes and Texts A to C. A no leaves the current rules in force. The limits stay at their current values. One paragraph of the core's Amendment 1, section 5, changes with them.

Old (Core §1, summary of 6.30):
> sends them as a bounded **structure part** beside its content

New:
> sends them in a bounded **structure part** under the rules of §10.4.2

Old (Core §10.4.2, item 2, the structure part):
> Its **structure part** is sent with the content and carries no memory text. It holds the identities, counts and coverage, the cut statement and the continuation.

New:
> Its **structure part** may accompany the control envelope with or without memory text. It contains no memory text. It holds identities, counts and coverage, the cut statement, an applicable fixed notice, and a continuation when one is served.

Old (Core §10.4.2, item 2, zero allowance):
> When the allowance is zero, because the task budget is spent or the agent asked for less than any item needs, the response is the envelope alone, with status `budget_limited`, the counts, the scope statement for a read of records and the cheapest way forward (a narrower request, a smaller layer, a re-issue at a larger class, or escalation, annex R9 item 3); a continuation, refetch or retry at a zero balance gets the same answer, never content.

New:
> When the task budget is spent or the requested limit excludes every item, return `budget_limited` with counts, the scope statement for a read of records and the applicable bounded recovery. Where the fixed-notice rule of §10.5.5 calls for a page and the notice and all required page material fit within their bounds in both forms, serve that page with no item. Otherwise send the envelope alone. Apply these same bounds and fit rules to a continuation, refetch or retry.

Old (Core §15.1, T169):
> at a zero allowance the response is the envelope alone with `budget_limited`, counts, the scope statement for a read of records and the cheapest way forward, and the same holds for a continuation, a refetch, a retry and a write result

New:
> at a spent task allowance require the envelope alone. When task room remains but the requested content limit is too small for any item, require the notice-and-recovery page if §10.5.5 calls for it and the notice and all required page material fit in both forms. In that limited-request case, require the envelope alone if the notice page is inapplicable or does not fit. For these two allowance cases check `budget_limited`, counts, the scope statement for reads of records, and applicable recovery, including on a continuation, refetch, retry and write result

Old (Core §15.1, T169, the layer):
> an `index` response carries no text beyond its exact excerpts

New:
> an `index` response's memory text is limited to the exact excerpts it serves. Check its envelope, structure, required coverage and applicable fixed notice under their own rules

Old (Core's Amendment 1, section 5, "The fixed notice"):
> If the notice fits but no permitted item fits on a page that would have content, return the notice with bounded recovery and no content. If the notice cannot fit, return only the bounded recovery envelope.

New:
> If no permitted item fits on a page that would carry an item, return the applicable notice with required page material and bounded recovery when the whole reply fits in both forms. In that case send only the bounded recovery envelope if no notice applies or the notice page cannot fit. On other pages, if the required notice and required page material cannot fit together in both forms, send only the bounded recovery envelope.

*Kept and shown:* nothing new. *For* an agent: "Why is there no entry here?" *Ordered:* goes with the vote.

## Small places

| Place | Old | New |
| --- | --- | --- |
| D4 §11.1, the overlay | change entries for every commit | change entries built only from eligible changes (§11.3) in each eligible commit |
| Amendment 10, its text of §11.1 | with an exact count of earlier changes in the second case and `null`, "not counted", in the first; pageable. | pageable. With no eligible starting checkpoint, report the exact number of eligible earlier overlay entries if established. Otherwise the count is null and the overlay is stale and partial. With an eligible starting checkpoint the count is null, "not counted". |
| Amendment 10, W-50 | Without a checkpoint → the exact count; with one → `null`. Mutant: 0 | Require the exact number on a completed no-checkpoint view. Cut off only the count, once by work and once by time. Require the same incomplete coverage, no current token and null read time in data and text. Keep the completed checkpoint case separate: `null` on a current page. Mutants: 0; a current page although the count is cut |
| Amendment 10, W-47 | against the same task without the hidden one → for the agent session | against the same task without the hidden one, both reads finishing or both stopping at the same readable point → for the agent session |
| Amendment 10, W-47 | a suppressed one; no readable checkpoint → the changes of 7 days. | a suppressed one; no readable checkpoint → the changes of 7 days. Separate the ordinary hidden or suppressed input from a control with an authorized effect. |
| Evidence, T46 | closed records leave the exact lines | records closed by an act that the reader may read leave the exact lines |
| Evidence, T56 | so the gap is made by commit volume rather than 50 scopes | so the gap is made of real eligible changes in distinct commits rather than 50 scopes, by an independent count that includes eligible controls; the oldest commits restrict and delete a record each |
| Evidence, T56 | Affected lines stale and partial; no current consistency token \| Returning a current token after a partial scan | With time controlled and the check cap unspent, require a current page at 1,000 eligible commits and stale and partial at 1,001, there without a current consistency token. Check the oldest restriction and deletion in both runs, on all pages and in both forms \| Returning a current token after a partial scan |
| Evidence, V-40 | T56: gap including a `projection_version` change → whole hub stale and partial. | T56: gap including a `projection_version` change → whole hub stale and partial. Run the version-boundary whole-hub case separately and require a current view again after catch-up. |
| Evidence, OVL-1 | Without a checkpoint the overlay shows the last 7 days with a count of earlier changes | Without a checkpoint the overlay shows the last 7 days with the exact number of eligible earlier overlay entries, in both forms and through the full walk the same with ordinary hidden changes before and within the 7 days (a count that is cut: W-50) |
| Evidence, C-10.10-7 | Zero allowance: envelope alone, `budget_limited`, counts, `next_calls[]`; same for continuation, refetch, retry \| CM-1, RETRY-1(e) \| covered \| | At zero allowance check `budget_limited`, counts and `next_calls[]` under the applicable recovery rule. For each continuation, refetch or retry, repeat the decision using the current permissions, requested limits and remaining allowance. Where §11.1 allows a notice page, send it with bounded recovery. Otherwise send the envelope alone. \| CM-1, RETRY-1(e), W-77 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. |
| Evidence, CM-6 | each layer's result has exactly the table's contents (for `index` on `search`, exact excerpts of at most 40 reference tokens and no other text; for `index` on `get_history`, no revision text) | Each served layer follows the table for its items and memory text. Check required coverage, the envelope and the applicable fixed notice under their own rules. Any memory text in a `search` at `index` consists of exact excerpts of at most 40 reference tokens each. `get_history` at `index` serves no revision text |
| Evidence, T17 | an offer or preview that does not fit is paginated with an exact count, and no confirmation token or key choice is accepted before its last page was released; a cut result reports `returned` against its total with a continuation; | an offer or preview that exceeds the bound is paginated with an exact count when at least one item fits on the page. No confirmation token or key choice is accepted before its last page is released. A cut page that serves items reports `returned` against the total and gives its applicable continuation. When no permitted item fits on a page that would carry an item, check the applicable recovery under D4 §§10.10 and 11.1 and verify that no item is released and the cursor does not advance; for `get_context`, also force a cut page that serves items and check that overflow is listed as omitted and that its applicable continuation is given; |
| Evidence, C-10.10-10 | Cut result reports `returned` against total with continuation \| T17 \| covered \| D4 0.10 \| | A cut page that serves items reports `returned` against the total and gives its applicable continuation. When no permitted item fits on a page that would carry an item, check the applicable recovery and unadvanced cursor under §§10.10 and 11.1. \| T17, Q3-9, W-77 \| partial \| D4 0.10 covered ordinary pagination. The revised T17 recovery check and W-77 are awaited. \| |
| Evidence, C-10.8-2 | `get_context` overflow listed as omitted with continuation \| T17 \| covered \|  \| | On a `get_context` page that serves items, list overflow as omitted and give its applicable continuation. If no permitted item fits on a page that would carry an item, apply the recovery of D4 §§10.10 and 11.1 and leave the cursor unadvanced. \| T17 \| partial \| The ordinary overflow assertion and the revised T17 recovery check are awaited. \| |
| Evidence, Appendix B, the counts | Counts, computed from the rows below: covered 737, later-slice 3, not-testable 21, owner-blocked 3, partial 3, structural 32, total 799. | The evidence 1.89 base inventory had 737 covered, 3 later-slice, 21 not-testable, 3 owner-blocked, 3 partial and 32 structural rows, 799 in all. For the amended inventory, use the coverage status of each row as amended. |
| Evidence, V-5 | the offer also lists at least five other open records whose exact keys need more than 50 reference tokens each, so that it exceeds 200 after R is removed; retry with `max_content` 200 → R omitted, and the remainder paginated with an exact count | the offer also lists at least five other open records. After R is excluded, choose one fixed `max_content` within the recall limit. Use the pinned tokenizer on the exact JSON and text rendering to establish that each remaining row can fit alone at that cap in its place in the walk, with the required notice, counts and any continuation. Leave room for variation in continuation size. The full remaining offer must exceed the cap. Give the task enough allowance for the full walk. Retry at that cap and follow the ordinary continuations at the same cap. Require R to be absent, the exact remaining counts to agree with the eligible rows, and each eligible row to be served once |
| Evidence, PG-1 | then a content bound that cuts the first page; page through with continuations | then use a content bound that cuts the first page and admits each permitted item alone at its place in the walk, with its required page material in both forms and any applicable notice. Give the task enough allowance for the walk and page through with continuations at that bound |
| Evidence, Q3-9 (a) | (a) `upms_delete_preview` over at least 120 explicit targets; | (a) `upms_delete_preview` over at least 120 explicit targets. Choose targets and effects whose preview carries no readable coordination content; |
| Evidence, C-10.10-15 | No `search` item fits: the envelope alone | No `search` item fits (the notice case is W-77, awaited): If §11.1 permits the notice with recovery, send it with the applicable bounded recovery. Otherwise send the envelope alone. Either goes |
| Evidence, C-13.1-7 | A response without memory content, other than a `search` answer under §10.5, | A response without memory content, other than a page carrying the notice (W-77, awaited) or a `search` answer under §10.5, |
| Amendment 6, item 7, for C-13.2-11 and V-60 | At a zero allowance the envelope alone is sent. | At a spent task allowance, require a nonempty envelope alone. For `search` at `max_content: 0` with enough structure and task room, require the notice-and-recovery page when §11.1 calls for it. Check `C_ref = 0`, the actual `G_ref` of both forms and the full envelope at the send boundary. Otherwise apply §10.10. |
| Evidence, C-13.2-11 | Send-owner write bounded: ≤ content bound plus envelope bound, 1 s timeout then exit \| X15, V-60 \| covered \| revised for D4 0.11 \| | The send-owner write accounts for the exact released content, search structure and envelope sizes. Each is within its §10.10 bound. On successful write completion call `end_send`. If the write times out at 1 s, the send owner exits. \| X15, V-60, W-77 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. revised for D4 0.11 \| |
| D4 §6.2 | A delivery that releases no content (`budget_limited`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result. | A delivery refusal or a bounded delivery, including a page carrying only the fixed notice and required page material under §11.1, leaves the operation's recorded outcome and result record intact. A later retry may receive that result under the current authorization and release rules. |
| Evidence, C-18-30 | `budget_limited`: a response whose content allowance is zero, the envelope alone \| CM-1 \| covered \| | `budget_limited` is a response status. For a delivery with no item that fits, apply §§10.10 and 11.1. Send the bounded recovery with the notice page when required and it fits. Otherwise send the recovery envelope alone. For terminal search execution, apply §16 and serve checked items and their page continuations within the delivery bounds. \| CM-1, Q3-3, W-77 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. |
| Evidence, CM-1 | at a zero allowance the response is the envelope alone with `budget_limited`, counts and `next_calls[]`, also for a continuation, refetch and retry; | at a zero allowance the response has `budget_limited`, counts and `next_calls[]`. At a spent task allowance, require the envelope alone. At zero excerpt allowance with structure and task room, apply the notice case in W-77. Keep the continuation, refetch and retry controls; |
| Evidence, Q3-2 | The envelope alone, `budget_limited`, with one next call stating | Keep the envelope-only oracle for fixtures with no applicable notice or insufficient room for it. W-77 checks the notice-with-recovery case. The envelope alone, `budget_limited`, with one next call stating |
| Evidence, Q3-9 (l) | (l) The envelope alone, `budget_limited`, with one call | (l) As in Q3-2, for a fixture with insufficient room for the notice: the envelope alone, `budget_limited`, with one call |
| Evidence, Q3-9 (m) | and a `search` that finds no item, so its answer has structure and no memory text. | and a `search` that finds no item, so its answer has structure and no memory text. Use a search whose first permitted item carries no readable coordination content for the ordinary re-issue case. W-77 checks the case where charging the notice page changes the recovery to owner escalation. |
| Evidence, C-11.1-9 | Overlay since checkpoint watermark, else last 7 days with earlier count; pageable \| OVL-1 \| covered \| | Overlay of eligible changes since the checkpoint watermark, else last 7 days with earlier count; pageable. An unfinished required earlier count is incomplete overlay coverage. \| OVL-1, W-50 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. |
| Evidence, C-11.3-1 | Read-time catch-up beyond watermark within 1,000 commits / 200 ms \| T46, X31(p) \| covered \| | Read-time catch-up beyond the watermark within 1,000 commits with an eligible change, 10,000 eligibility checks and 200 ms \| T46, X31(p), W-75 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. |
| Evidence, C-11.3-2 | Budget exceeded: affected lines (or whole hub) `stale, partial`, no consistency token \| T56, V-40 \| covered \| | A cap ends the build: affected lines (or whole hub) `stale, partial`, no consistency token. An unfinished required earlier count is incomplete overlay coverage. For the same pending page, use one generic incomplete refusal for any projection cap that prevents safe delivery. Give no cap name or hint about what stopped the build. Release no row and advance no cursor. \| T56, V-40, W-50, W-75 \| partial \| The earlier rule is covered. The added obligations await the new or revised cases listed in this row. |

## The new evidence rows

**Two stores** have the same readable history; only the second has the hidden records. For the comparison of meaning, clock, identities and opaque tokens are controlled. "Equal" compares data, text, flags, counts, charges, next calls and every page to the last, except the content of opaque tokens and identities. Separately, real positions and tokens are used at a fit boundary: content, accounting and recovery stay equal when only hidden commits move the position, and the continuation goes on at the same readable cursor in each store.

Evidence §4.10 adds:

> | W-75 | §§10.10, 11.1, 11.3, 13.1, 20; C-11.3-1, -2; W-64, W-65 | What a hidden change may do to a build | Count eligible commits and eligibility checks by a means apart from the product. **Commits.** 999, 1,000 and 1,001 eligible commits wait; the second store has 1,001 ordinary hidden ones besides (notes, a coordination record, a close, a checkpoint). One commit is mixed, and one holds several eligible changes. L0, L1 and `get_context` with and without a task → current up to 1,000, incomplete at 1,001, equal in both stores, source pages included. The added commits without the mark → incomplete. Include a readable control that counts and an unreadable effective barrier that does not: it removes its line. The agent's own grant change counts, that of another session does not. After the projection has caught up → current, with the same content in both stores. On a copy only hidden work is caught up → still equal. **Checks,** at the product's own cap. Hold time fixed. Test 9,999, 10,000 and 10,001 candidate checks with at most 1,000 eligible commits, first in a narrow physical gap and then in more than 1,000 physical commits → incomplete only at 10,001. In a separate case cross both work caps and require the same generic incomplete result. Observe batch and check sizes at the storage boundary. Reject any fetch, materialization or sort of the whole gap before the cap, or a second unbounded pass, even if the output is right. Test reused decisions under unchanged and changed rights. Keep rebuilds and all L0 sections within the same remaining bounds. The cut of only the earlier count: W-50. **Time,** with an injected clock and waits that return late. Test the incomplete-page and no-page forms separately. Cut before and after the snapshot, during recheck or reassembly, and at final fit. For a served page check the notice and required coverage and the 8d position and time rules in both forms. For the same pending ordinary page and the same pending source page, in separate runs let the eligible-commit cap, the eligibility-check cap and elapsed time each stop delivery. Require the same public refusal and recovery advice, no echoed token, no released row and no cursor advance. Once work fits, retry the original valid continuation and check that no row was lost or repeated. Check that only bounded fallback and safety checks occur after expiry. Stop both stores at the same readable point → equal. **Release.** Between build and release put, one at a time, an ordinary hidden commit, an unrelated control and an unrelated grant, and the hidden commit again at each further release of the same request → the page goes out as built. A visible change, and a barrier on a shown record → built again with what is left of the caps. **Owner's numbers.** Count owner totals with and without hidden work at each cap, once with a retry → each number counts builds, and stays as it is without hidden work. Status by an agent, and by another principal → no such field. A real restart → zero. **Report,** without a pass mark: reply time separately from build cutoff, and ends by cap, for the same readable load with and without hidden changes. Mutants: every commit counts; the whole commit counts as eligible; no cap on checks, or only one on commits; the gap fetched whole before the cap; an old decision used after a change of rights; the cap named; a barrier skipped as not eligible; the clock read only before a wait; any commit builds the page again |
> | W-76 | §§6.2, 11.2, 12.1; T46, T55 | A hidden close | A readable commitment "send the report" of the agent session, and a readable record with the same key and another value. In the second store the owner ends the commitment by a hidden act: on separate copies fulfilled, released, withdrawn, and superseded by a hidden record. **Read.** L0, L1, `get_context` with a hit on it, `expand`, `search` with its order of hits, a key offer and its re-delivery, before and after catch-up, from cached and from canonical rows → equal in both stores: open, in the offer and in the conflict. The owner sees it ended. **Controls.** The same act without the mark → it leaves the lines and the offer, and `expand` shows the new status. Separate the ordinary hidden or suppressed input from a control with an authorized effect. Compare an act hidden at creation, a previously readable act whose tag later excludes it, and a restriction on the target itself. Keep the control effect and notice where required: a suppressed or deleted act that is not excluded still withholds the line. Compare both a close and a supersession before and after suppression, deletion and payload purge. Check the sources, cues and same-key conflicts as well as the displayed status. **Offer.** Release a different row and leave the target row undelivered. Test the same admissible second call before and after the hidden close → refused as incomplete both times. **Change.** With the whole offer released, the session closes, and on a copy supersedes, the commitment → `revision_conflict` in the same form for each kind of hidden act, without `current_revision`; a replay gives the same refusal; no coordination record or act is new or changed, and Amendment 13's rules for the stored result hold. After a readable act both operations → `revision_conflict` with the current revision. **Retry.** For each operation, first store a conflict with an authorized current revision. Restrict that revision and retry the same request. Require no disclosure of the restricted detail and no new mutation or terminal binding. A session without the right → a recorded conflict, equal in reply and effect in both stores. Mutants: the act applied before rights are judged; the stored status in `search`, in the offer or in its admission; a suppressed readable act reopens the line; a purged hidden act withholds it; the refusal names the hidden act; the stored detail is delivered after its restriction; the change follows the reader's status |
> | W-77 | §§10.10, 11.1, 13.1, 13.2, 18; V-60, W-64 | The notice on other pages | For an agent session, one `search` walk with pages with and without coordination content; `expand`, a key offer and its re-delivery → only the second sentence, once in data and once in text, on exactly the pages that carry the content. Test a readable coordination decision at a history layer that delivers its content → the same. Test provenance-only and empty history and evidence pages without a status notice. If an evidence layer serves readable coordination content, it follows the direct-answer rule and gets the same positive check. Acknowledgements, bare envelopes and replies to the owner → none. A context page with a coordination hit → both sentences once, and no third. **Fit.** Distinguish a lawful empty page, a notice-only recovery page and a bare envelope, for each form. Test a search where the first coordination item fits without its notice but not with it, one with zero excerpt allowance and enough structure and task room, and one with no task room. Check both outgoing forms and their charges. Use an `expand` where a readable coordination item is displaced by the notice. Check the release record and task draw-down for both sent forms. In a separate run remove read access to that item after fitting and before release. Require the same permitted reply as for a fresh call under the new rights, or the applicable release refusal. In a separate run commit a barrier on the displaced item after the notice-only release record commits and before `begin_send`. Require the send fence to withhold the committed reply. Use a task balance that would permit the ordinary recovery without the notice charge but is too small after it. Require the owner's escalation when §10.10 calls for it. At the send boundary, check the zero-excerpt search with room for the notice and the spent-task control against V-60. The notice-only page keeps the cursor and the required coverage. No stored offer or result holds it. All of it equal in both stores. W-64's empty, cut and source pages stay. Mutants: the notice chosen by operation alone; only if a hidden act exists; the item tested without its notice; no notice because the item did not fit; charged as an excerpt; required coverage dropped for it |

## What has to change in the code

Read by search in the tree of piece P44, whose last test runs were still going (`overview.py` there: `e2c22d47088e8c34a30ce1c46598dac1623222da05f2f04d7649db8b77780e65`). Nothing was run.

| Place | Now | Afterwards |
| --- | --- | --- |
| **P44:** `Projection.cut` | Counts all commits of the gap; above 1,000 it takes off only checkpoints that the reader may not use; no cap on that work | Bounded batches from a bounded scan, by the one decision; each eligibility check charged before it runs |
| **P44:** `Projection.overlay` | Makes nearly the same decision a second time, with one query for each commit; counts earlier changes with the rest | Reuse a decision while its inputs, rights and controls hold; compute the earlier count last; if it is cut, the overlay is stale and partial |
| **P44:** `Page` | Holds scopes, clock, cut, cursor and notices | Also holds what is left of the work cap and the decisions. One page state gives cut, scopes, clock, cursor, coverage, notice and both forms |
| **P44:** `_accounting_check` with `result.validate` | Any new commit in the scopes builds the page again; after four builds `release_unavailable` | Reassemble only for a change that matters to the page, with what is left of the caps |
| **P44:** the refusal of a later page | `position_unsatisfied` with the reason `scan_deadline`, which names the time cap | One reason for all caps, that names none; the original call can be repeated. In `test_overview.py`, W-75's comparison replaces the `scan_deadline` assertion of `test_p32r_a_source_walk_cut_by_the_deadline_goes_on_at_the_same_source`, and the same one in `test_p44_a_deadline_continuation_retries_its_original_row` |
| **P44:** `build_page`, `CHECKPOINT_NOTICE` | One sentence, chosen by operation and session before the page is known | Chosen from the candidate page; still one field, which `Page.marks` puts in both forms. A lawful empty page, a notice-only page and a bare envelope are three cases. A page with the notice takes the release-record path, with the inputs of its choice checked again |
| **P44:** cached projections | The completed prefix is used across versions | Reuse a compatible projection only after establishing that it yields the reader's canonical view |
| `coordination.py`, `projection_rows` | Takes the applied act first, then drops the record if the act is not readable | The reader's status first; "kept by rights" apart from "kept by a control" |
| `coordination.py`, `_open_rows` (offers and `_admit_offer`) | Stored status | The reader's status, in delivery and admission |
| `coordination.py`, `record` | On a conflict it never names the current revision, not even a readable one | §6.2, as `close` does; same form for all hidden acts. In both operations the release rules are applied again to a stored detail on a retry |
| `search.py`, `_coordination_population`, `_record_rows` | Stored status | The same status decision, for population, order, display and relation sources |
| `history.py`, `_body`; pages of `search`, `expand` and offers | No notice | The second sentence where the page carries a readable coordination record. `get_evidence` serves spans, declarations and relations today, so it needs none |
| `daemon.py`, `op_status` | No such numbers | Two, in the owner's branch, by direct entry |
| T56 in `test_increment16c6a_db.py` | Fills the gap with commits that write no record | Real eligible changes |

Reuse existing stored data where it supports bounded eligibility and preserves the distinction between unreadable and withheld acts after purge. This text fixes no storage layout.

## The read-through

I read core §§6.9, 10.4.2, 10.5 and 14.2 with its Amendment 1, and D4 §§6.2, 7.1, 10.10, 11, 12.1, 12.2 and 13.1 with Amendments 4, 6, 10, 12 and 13. For this draft I read §§10.10, 11.1 to 11.3 and 12.1 and their rows once more in joined form, as the one who has to build them.

- **Left alone because they fit:** D4 §6.2 with Amendment 13; §12.1's "cites a withdrawn record" (the code asks for a readable act); §15's row "Read-time scan budget"; Amendment 12, 8a, 8b, 8d and 8e; evidence V-13, X31 (p), C-16-12, C-21-7, W-48 and W-63 to W-65. W-64 and W-65 already ask for what Texts A and C say; their new cut and fit cases stand in W-75 and W-77.
- **F-D3-52** is answered by §§11.3 and 12.2 and W-47, **F-D3-53** by Text C, W-64 and W-77.
- **Retrieval in `get_context`** is no part of the projection build and keeps its own limits.
- **Drafts not accepted:** Amendments 11, 14 and 15 are separate proposals. I searched Amendment 11, draft 8, Amendment 14, draft 5, and Amendment 15, draft 3, for every old text above, whole and in pieces of 28 characters, and found none. Amendment 14 draft 5 shows the latest attempt separately in protection status. L0 keeps its backup-warning line when a warning holds. Amendment 15 draft 3 requires earlier work budgets to be reconciled before joint use and says no retry resets one. Its draft 4 was still being written and is not compared. Where this draft travels without those files: This copy does not establish whether their named drafts overlap or agree on timing.
- **The last search for the old envelope rule.** I searched D4 0.85, evidence 1.89 with the rows of its Appendix B, and Amendments 1 to 10, 12 and 13 for "envelope alone" and "envelope-only" and their variants, zero or spent allowance, `max_content: 0`, `budget_limited`, "size-only", "no content", "without content", "content-free", "no item", "nothing fits" and `content_parts`, and read each hit in its sentence.

| Hit | Finding |
| --- | --- |
| Amendment 6, item 7 | Contradicts; changed (F-A16-29). It already replaces the words of V-60 in evidence 1.89, "at a zero allowance the write is the envelope alone and nonempty" |
| D4 §6.2, "releases no content (`budget_limited` …" | Counted every `budget_limited` delivery as free of content; changed in draft 5, now in the reviewer's words (F-A16-35). Its effect, that the recorded result stays, is the same |
| D4 §§10.10, 13.1, 18; CM-1, Q3-2, Q3-9 (l), C-10.10-7, -15, C-13.1-7, C-18-30 | Changed already, in draft 4 |
| RETRY-1 (e), V-49, CM-5, CM-8; CM-6 with Amendments 6 and 9; Amendment 4 on RETRY-1 (c) | Fit: the task allowance is spent, or too small for the notice |
| D4 §10.7 and Q3-8 (`discover`); Q3-9 (a) to (d), deletion previews | Fit: `discover` shows no coordination record, and the test of the previews chooses its own targets |
| Q3-9 (g), (m) to (p), Q4-8 | Fit: they ask for the recovery or its reason, or the page is too large with its required coverage |
| D4 §10.5, "Release"; Q3-1 | Fit: a `search` page without items already has a release record and names both content parts |
| D4 §10.10 on recovery calls, R-34, R-40, R-41; C-10.10-6, -16, -19, -21; TE-02 in Amendment 4; W-64 | Fit: they say what a bare envelope carries, not when it is sent |
| D4 §13.2, "unchanged for every released item" | Empty for a page without items; the new sentence in §13.1 covers its scopes (F-A16-31) |

**The same search upward,** in the core 6.34 with its Amendment 1, the tests of both and the annex 6.32 with its R-parts, D1 1.22 and the profile 0.60. Terms: the ones above, "zero balance", "budget-limited", "release record"; and for what a hidden record may change: "hidden", "unreadable", "cannot read", "may know", "existence", "disclose", "count". D4 and evidence once more for every `budget_limited` and "budget-limited".

| Hit | Finding |
| --- | --- |
| Core §10.4.2 item 2, the structure part and "When the allowance is zero"; T169; the summary in §1 | Contradict; changed (Text D) |
| Core §10.4.2 item 2, the other parts, and item 7; the context row of §14.2; profile 0.60, the tool-mediated row | Fit: sizes and what each part carries. The envelope is always sent, with a page or without |
| Core §8.2, F5, T63, on release records | Fit: they ask for a record of each release and of what was released; none calls a page without items free of content |
| Core Amendment 1 §5: "no content" beside the notice | Meant no item; now said, with the required page material (Text D, F-A16-41) |
| D1 F-46, points 1 to 3 | Fit, and forbid nothing here: limits are stated, hidden records are not counted, the scope statement stays. D1 F-7a on objections is another statement and stays |
| Core §§5.4, 5.11, 10.3, 10.5.1, 10.5.5, AC1, F3, OV2, T14, T27; annex, `scope_note`, RT5 | Fit, read with Amendment 1 §5: nothing unreadable is counted or named. The exception for hidden keys (D-205) stays |
| Annex T148, T167; T148/T167 in evidence | Fit: they compare at the same resource outcome and allow hidden work to end a search earlier, as Text A does for the overview |
| `budget_limited` in D4 §10.3 step 2, §10.5, §16, §18 `{estimate}`; T166, X20, Q3-3, C-10.3-3, C-18-17 | Fit: a status or an outcome, also of an answer with items. C-18-30 now names Q3-3 |
| `budget_limited` in D4 §§6.2, 10.10, 18, CM-1, Q3-2, Q3-9 (l), C-10.10-7, C-18-30 | Changed |
| `budget_limited` in D4 §10.7, Q3-8, Q3-9 (a), RETRY-1 (e), V-35 | Fit: no coordination record, a spent allowance, or direct entry |

**A last look at ties to memory text or to an item,** in the core (§1, §§10.4, 10.5, 14.2 and the tests), its Amendment 1 §5, the annex 6.32 and D4 §§10.5, 10.10, 11.1, 13.1 and 13.2. Terms: "structure part", "beside its content", "with the content", "memory text", "returns memory", "no content", "coverage" next to "item", "content" or "answer", "notice", "warning", "only when", "same answer". I found no further contradiction and changed nothing of my own.

| Hit | Finding |
| --- | --- |
| Core §§1, 10.4.2 item 2, T169; Amendment 1 §5 | Changed (Text D) |
| D4 §10.10 and C-10.10-7, "the same answer" | Changed (F-A16-42). No other place promises the same answer to a repeat |
| Core §10.4.2 item 2 and D4 §10.10, first sentences: "when it returns memory, content"; a structure part where the counts do not fit the envelope | Fit: they say when a part must be there, not that it may be there only then |
| D4 §10.10, structure of a `search` answer: "the rest of its two content texts" | Fits: the notice is part of the rest |
| Core §10.4.2 items 1, 3, 4 and 7, the context row of §14.2, T169's bounds and totals | Fit: layers, repeats, sizes. A refetch is served under the current budget |
| D4 §10.5, `content_parts`; §13.1; §13.2 | Fit, or changed already (§13.1) |
| Annex 6.32 | No such tie |

- **Taken out as superfluous:** draft 2's own sentences on the first commit over a cap, on when a page is built again and on unchecked content, and its closing sentence on recall. The reviewer's words now say it.

## Where this draft differs from the reviewer's words

All quoted repairs of reviews 2 to 10 are taken word for word, except here. Where a review settled a point of an earlier table, that point is gone.

| Finding | Reviewer | Here, and why |
| --- | --- | --- |
| F-A16-40, page, the warnings | “The page uses the task allowance.” | “…, and the warnings leave less room for entries” stays from draft 6, because it is a price |
| F-A16-45, the page | “This exception applies …” as the first sentence | The same sentences; this one comes third, after what it refers to |
| F-A16-46, T169 | “An `index` response's …”, with a full stop | A small letter and no full stop, because the clause stands inside T169's sentence |
| F-A16-53, -54 | Sentences with a capital letter | A small first letter and no last full stop, because each stands inside a cell's sentence. In the six rows of -55 the old note of the inventory follows the new one unchanged |
| F-A16-13 | "with null read time and no current token" | "no current token" is the accepted rest of the sentence in §11.3; the order of the sentences is changed so that they join. Said once |
| -13 | The test of a cut count in W-50, W-75 and OVL-1 | In full in W-50; the other two point there |
| -14 | "A served incomplete page keeps required coverage and any established opaque position, with null read time and no current token." | Left out. Amendment 12's 8d says it in the same paragraph; W-75 tests it |
| -14 | The same tests in W-64, W-65 and W-75 | Once, in W-75, which names the other two |
| -15 | "Under vote 8e, name the actual eligible starting checkpoint …" | Left out. 8e's sentence stands in the same §12.2 |
| -15 | The reading of controls in the difference table | The row of draft 2 is gone; Text B says it |
| -16 | "Keep the stored terminal result, binding and receipt, and do not rerun the mutation." | "The stored result itself stands (§6.2)". Amendment 13's Text S has the rest; W-76 tests it |
| -17 | The paragraph in three rules of §10.10 | Once, before the first of them, naming all three |
| -17 | Tests in W-64 and W-77 | Once, in W-77, which names W-64 |
| -18 | "10,000 checks" without a unit | "Each of one change", so that a builder can count them |
| -18 | The last sentence for T56 and V-40 | Only in V-40, which is that case |
| -19 | The sentences also in the code table | There only the places in the code |
| -23 | The replaced words "the response is the envelope alone" | They leave the start of both clauses, because the new sentences say it; "Either goes" joins C-10.10-15 to its rest |
| -23 | – | **My addition:** Q3-9 (l), the key offer, has the same envelope-only oracle as Q3-2 and would reject a lawful notice page |
| -24 | The paragraph in Text C and in §13.1 | In full in §13.1; Text C points there |
| -24 | – | **My addition:** "Any other" in §13.1, and C-13.1-7, which would contradict the new rule |
| -25 | "Release no row and advance no cursor" and the retry test | The sentences of draft 3 that said the same are taken out |
| -25 | One named source-walk test | **My addition:** a second test asserts the same reason |
| -27 | Limits | Draft 3's two points on this are merged into the reviewer's; what is not measured and the way out through the core stay |
| -28 | The sentence for a copy without the three drafts | Used, after what I compared |
| -35 | The status words in D4 §18 | They stand in place of the whole old entry with its name, so that `budget_limited` is not named twice |
| -32 | "Amendment 14 draft 4 shows …" | Draft 5, the present one; it says the same. Draft 4's words on L0 and on the fit of the timing are taken out |
| -40, the page | "both warnings", "the status warning" | Said what each warns of, since the page names them nowhere else; "readable coordination records" is "an obligation, decision or similar entry it may read" |
| -40, the page | "task allowance" | **My addition:** a line that explains "allowance"; "batches" is explained too |
| -38, -41 | Text D's opening | **My addition:** its last sentence, which names the change in Amendment 1 |
| Review 1, F-A16-01 | Judging may be skipped where completeness and both bounds are proved | Left out; review 2 calls that sound while a bounded completeness check remains |

## Limits: what is not proved

- I ran no product test and measured nothing. One author report gives 7 to 14 ms for judging 25 to 100 records, two samples each on a busy host. At an even cost, time would end a build long before 10,000 changes. The number may change; a finite cap must stay.
- **Two kinds of time.** Building, rechecking and the final fit must end within the 200 ms. The last safety checks, the protection notices, the incomplete reply and the delivery may end later; this text sets no time for them (P44 names it as open).
- **An agent without a checkpoint, and later pages.** If the build cannot establish the required older count within its caps, every such build remains partial while that condition persists. A checkpoint the reader can use removes the need for that count. Reuse may help where it establishes the same count within the bounds. A later page can still be refused on each valid retry if the needed work keeps exceeding a cap. How often either happens is not measured. Dropping the older count would avoid the first, but needs a change of core §10.5.1.
- **More than section 5 of the core asks, so not required here:** opaque tokens of one fixed token size (the random part may still vary, R-36; the rule on form and budgeting still needs its fit witness), and a remedy for the effect of hidden work on reply time (§7.2 measures it only). That `record` names a readable current revision follows from D4 §6.2, not from the core; it is in W-76 because the refusals must be compared.
- Many readable changes with little hidden work can also reach the 10,000. Then a gap below 1,000 commits is incomplete, which it is not today.
- F-B35-03 to -05 belong to piece P44, F-B35-01 and -02 to Amendment 15. Nothing here closes them.
- F-B28-01 and -02 get their text here. They close in the program only with the code and W-75 to W-77.
- Much of the wording comes from the reviewer, which limits its independence there.
- *What would reopen it:* several people in one area; a report in which hidden changes alone often end a build; harm from an obligation wrongly held open.

## Change map: draft 10 to draft 11

| Finding | Where |
| --- | --- |
| F-A16-53 | Small places, V-5 |
| -54 | Small places, PG-1 |
| -55 | Small places, C-10.10-7, C-13.2-11, C-18-30, C-11.1-9, C-11.3-1 and C-11.3-2 |

**The look at paging, a cut or a continuation,** in the evidence and the core's tests, stays as in draft 10: T14, RETRY-1, OVL-1, the rest of Q3-9, C-6.2-6, C-10.3-9, C-11.1-11 and -12, C-12.1-3, C-12.6-6 and -10, core T14 and T169 need no change, as reviews 9 and 10 also found. Nothing else changed.

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_16_Draft_1_2026-12-25.md` | `8fa26ee8c9ba8dbae8b46199e46ebb6d12d62adab45ea126cabec30bd1251e1f` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_1_2026-12-25.md` | `dc85b826e16149b6459ddadc95eaadd6cbe1c30c38b69bf7da2b8b4033d05baa` |
| `UPMS_D4_0_85_Amendment_16_Draft_2_2026-12-25.md` | `080871da84f3b9a1c91cbe12525e1685ed7daa7e6c9a2bc354e479e4303c0bf9` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_2_2026-12-25.md` | `077698ee107132572a1c30907b2d9c52faadc88a5e3df210a24182c02d05118c` |
| `UPMS_D4_0_85_Amendment_16_Draft_3_2026-12-25.md` | `6d291ae0fcc74313fa002087366c437b490a53db652f7851bc93a733b86f3d17` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_3_2026-12-25.md` | `041fbf3a211d306aa176a7c3c0a69e741ae1a2ff768416dc8e8a64e246ec8c3b` |
| `UPMS_D4_0_85_Amendment_16_Draft_4_2026-12-25.md` | `58d4597aaab50650bbd80667673363f07bd865ed5c62dcf0c7eb3be1666630a8` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_4_2026-12-25.md` | `cde98e958b5fb1944ff9e023c2fc44ff532825cb3aa448901ceb66ccbef84aee` |
| `UPMS_D4_0_85_Amendment_16_Draft_5_2026-12-25.md` | `a7b7cd79a4a2c2cd98e98e06ce3de131fe29fd9cf2c85bfab4adb00e477424f3` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_5_2026-12-25.md` | `93194f653dc953dc759742e6a3de2b37e3b439bb829a4a5553eef26b0891a0ad` |
| `UPMS_D4_0_85_Amendment_16_Draft_6_2026-12-25.md` | `0ca4aca7431e30d8f76e64e2fca1787ff57e55978dc1508d0a158ec40c898deb` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_6_2026-12-25.md` | `95166f177b9b9fd82c8f5e1d538a7a680794a948429709d0bb253ad86c857f86` |
| `UPMS_D4_0_85_Amendment_16_Draft_7_2026-12-25.md` | `ca0f09ac77ec5c4b4d51f4d7305e2e1fb665bbc47f0a892f935eb1abd1adace3` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_7_2026-12-25.md` | `435356198e62a488608257ec5e29e19d39d85e69f9d0333d1b7f64fa8b71a498` |
| `UPMS_D4_0_85_Amendment_16_Draft_8_2026-12-25.md` | `a99aa4be774f36b3775c0944af650406d4bc3af4c3c04154dd1d50df6df17a13` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_8_2026-12-25.md` | `dccc4ec976f4c50337c4ced77a8e7471c0eb35fd189defcfd0fa0cbad842035c` |
| `UPMS_D4_0_85_Amendment_16_Draft_9_2026-12-25.md` | `73622974263bbbc5e042b7db448981c85a3168ecd6d14f9e88335624a98a162a` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_9_2026-12-25.md` | `98e6725f930a9dc789dc67468228aaed46aa295354aaf854849dcdd9a247b588` |
| `UPMS_D4_0_85_Amendment_16_Draft_10_2026-12-25.md` | `a4868e1a570cf4f3413f02f45fdc1bf36da5e19121042aa164fb3548983d871e` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_10_2026-12-25.md` | `bd031453c29216774891edbf6b4d5906948a92dd7d174ea9b65d9614f2d6233c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md`, searched | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md`, searched | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, searched | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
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
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md`, not accepted, searched for clashes | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_5_2026-12-25.md`, not accepted, searched for clashes | `3d5616ea6a4341fce0d22887630aa33b2b27ffe95cbae668dc7b4059aec478db` |
| `UPMS_D4_0_85_Amendment_15_Draft_3_2026-12-25.md`, not accepted, searched for clashes | `ab224609db0913574a1bd84cc542d57ab53dd4e82033b0aa69c735bbd8b27da7` |
