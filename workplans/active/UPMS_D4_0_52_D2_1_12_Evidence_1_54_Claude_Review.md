# UPMS Review: D4 Candidate 0.52, D2 Candidate 1.12 and Evidence Candidate 1.54 (Claude, not independent)

**Date:** 28 November 2026
**Reviewer:** Claude (AI, Opus 5.5) subagent, not independent. The three candidates were written by Claude, so this review is by the author's model family. Under AGENTS.md it is not independent review and cannot accept anything. Its PASS or NO-PASS lines are recommendations only.
**Governing method:** SSDP 7.2.1. No task or workplan assigns a `protocol_version`.
**Mode:** read only. The only file written is this record. Nothing was committed, no test was run, and no subagent was launched.

## Inputs

Candidates at `a4384e1` on `upms-candidate-6-d1-formulation` (main checkout), with their change maps and predecessors:

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` | `36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md` | `4c0da1fa3c0d436b83b3684147aa73776145fb6d5114ffb56642eefad0b846d6` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (predecessor, ratified) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `UPMS_Retrieval_Method_D2_Candidate_1_12.md` | `43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md` | `13b202a60b9f26b0aa4175f8d632b81a6177c7a65e55839622308b67ce073f57` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` (predecessor, ratified) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` | `a122cfa20d8e05e6d16e571288a1541bb30dcbc9c711dadb06e8c647b64fde55` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md` | `502ed5e883c06a8c630ce2849a098369cdffcca82cd032244da969939c2cc780` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` (predecessor, ratified) | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |

Decisions, questions and authority read:

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` (D-186 to D-190) | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` |
| `UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` |
| `UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` (core, accepted) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (D1, accepted) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (profile, accepted) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `.dev/wt11a/src/upms/README.md` at `a32291a` (readings I-77, I-204, I-207, I-208, I-212, I-213) | `38d84c87165c91dcfa6a69c4d979a8efa25550ce7734b6e86500618510c83a46` |

Each predecessor's hash matches the hash in its ratification record. I read `.dev/wt11a/src/upms/search.py` and `delivery.py` at `a32291a` only to check what the texts describe (the page fit, `_recovery`, `MAX_REASSEMBLY`). I did not review that code.

## Change-map replay

For each map, a script parsed every `Was:` / `Now:` pair in order, checked that each `Was` occurred exactly once in the text at the moment it was applied, replaced it, and compared the result with the successor byte for byte.

| Map | Edits | Each `Was` unique when applied | Replay equals successor |
| --- | --- | --- | --- |
| D4 0.51 → 0.52 | 17 | yes | yes |
| D2 1.11 → 1.12 | 12 | yes | yes |
| Evidence 1.53 → 1.54 | 22 (the 23rd `###` heading is §4.14, inside edit 1.54.10's `Now`) | yes | yes |

The SHA-256 values printed in the three maps equal the computed ones. **All three change maps are exact.**

Appendix B counts were recomputed from the rows of 1.53 and 1.54 by taking each row's status cell. 1.53 has 747 rows: covered 688, later-slice 3, not-testable 22, owner-blocked 3, partial 1, structural 30. 1.54 has 759 rows: covered 698, later-slice 3, not-testable 22, owner-blocked 3, partial 2, structural 31. **The stated counts are right.** Whether the "covered" labels are earned is a separate question, taken up in P52-9.

---

## SERIOUS CHALLENGEs

### SC-P52-01 — A third part of the response, outside the accepted core's two-part rule, introduced silently (route: **D3**, core 6.29; it also affects D2 1.12 and D4 0.52)

**The accepted text.** Core 6.29 §10.4.2 item 2 says: "Every response has two parts." The **content** is the memory text, and it is bounded by the class limit, the agent's limit and the task's returned-context component. The **control envelope** holds "status, error codes, identities, counts and coverage, the cut statement, a continuation and the cheapest call…". It "is at most a profile size (§14.2), is not charged to the task's content allowance, and is always sent". Core §14.2 ("Context allocation", tool-mediated) binds "each response's content within its class's per-response limit … plus a control envelope ≤ 256 reference units", and says that the task component "bounds the **content** released per task". Item 7 says the guarantee bounds content. T169 requires the release accounting to equal "the sum of every content part, envelope and push". Profile 0.60 restates the 256-token envelope.

**What the candidates do.**
- D4 0.52 §10.10 and D2 1.12 §2 take identities, counts, coverage, cut statements and continuations out of both the content and the envelope. They put them in a third part, `G`. Its bound (2,500 / 6,000 / 12,000) is not a profile size. It is charged to the task allowance, which core says is not charged with this material.
- D2 1.12 narrows `E` to "status, error codes, sizes and bounds, counts, next-call hints" and still cites "core 6.25 §10.4.2 item 2" for that definition. The cited item says the opposite.
- D2 1.12 §7.3 keeps "returned context stays inside the context allocation of core §14.2". A search answer of `C + G + E` with `G` up to 12,000 exceeds that allocation (content + 256).
- D4 0.52 §10.10 still says "has two parts (core §10.4.2 item 2)".
- Neither candidate names the core clauses it departs from. Neither change map routes the departure to D3.

**Why this is serious.**
- AGENTS.md forbids silently changing an upstream contract from a lower domain.
- D-186 rules on direction only: "They do not change accepted text". It called for "a D4 revision and a D2 note", not a core change. So ratifying D4 0.52 and D2 1.12 as written would bind texts that contradict accepted-current core 6.29.
- D4 0.52's own §25 trigger ("any reading of §24 is found to change a parent") fires on R-33. It also fires, by the same pattern, on R-29 (core §9.5 as R-29 reads it; see P52-12) and on R-27, which reads core §14.2's per-query "2 s work budget" per build.
- The root defect lies in core itself. With its 256-unit envelope bound, core §10.4.2 item 2 cannot be realized for a `search` answer: SC-R10-A measured about 1,950 reference tokens of structure. So D3 owns the repair, not D4.
- One part of the repair is not decided by D-186: charging `G` to the task allowance. D2 1.12 §7.3 attributes it to D-186 ("The task budget's returned-context component bounds `C + G` over a task (D-186)"), but D-186 says only that the structure goes "in a bounded part of their own, outside the content limit". The charge is the author's choice. It is conservative, since it keeps D4 0.51's per-task accounting, but it contradicts core and is presented as an owner ruling.
- **D1 consequence.** Core grounds the envelope's coverage on D1 F-46 ("so that a limitation is stated even when no content fits"). With coverage moved out of `E`, an envelope-only answer (zero allowance, or "no `search` item fits") carries only status, counts and next calls. D4 0.51 already behaved this way, but D2 1.12 now writes it into the method. Whether `budget_limited` plus counts meets F-46.1 and F-46.2 (the scope note "is stated whether or not hidden matches exist") needs D3's ruling.

**Suggested repair.**
1. Write a D3 note, a core delta or candidate 6.30, that amends §10.4.2 items 2 and 7, §14.2's context allocation and T169 to recognize the structure part. It should give the structure part's bound and owner, state whether the task component charges it, and say what an envelope-only answer must state under D1 F-46. The note should be ratified with D4 0.52 and D2 1.12.
2. Alternatively, the owner's ratification record could name the departing core clauses explicitly, as a bound erratum.
3. In D2 1.12, re-cite `E`'s definition to the amended core, and label the task-allowance charge as a proposal that needs the owner's confirmation, not as D-186.
4. In D4 0.52, replace "two parts (core §10.4.2 item 2)" and add the departures to §24 as parent changes routed to D3.

---

## Findings

### P52-1 — High — D4 §10.3 step 8, §10.10, §16 (page limit), §22; evidence T165, PG-1: the structure limit cuts pages, but D4 states no cut rule, and the page-size defaults no longer fit any class

**Problem.**
- §22 says a one-item structure is about 1,950 tokens and that recall holds "about eight" items. At that rate, the default `page_size` 20 and the §14.2 / §16 page of 30 exceed the structure limit in every class: roughly 8 at recall and roughly 18 at 12,000.
- D4 says nothing about what happens when a multi-item page's structure exceeds the limit. §10.3 step 8 and §10.5 define the cut only for "the content bound". The implementation (`accept`/`fit_page`) cuts the page on memory text, structure and the whole, and reports `content_cut`, but no D4 clause says so.
- §16's page-limit row ("`returned` is the number of exact items on the page (30 less the proposals shown)") cannot hold for a session caller.
- T165 (page size 30, "`returned` 30 and the event `page_limit`") and PG-1 (page size 30, "25 exact items and 5 proposals") cannot pass through a session under D4 0.52 unless they run by direct entry. Evidence 1.54 does not revisit them.

**Repair.**
- State the structure cut in §10.3 step 8 and §10.10: exact items before proposals, reported as `cut`, with a continuation, and name the event.
- Either lower the default `page_size` per class or state in §22 and §24 that defaults above the structure limit are always cut.
- Qualify the §16 page-limit row for session callers.
- Re-specify T165 and PG-1 to run by direct entry or at a page size the class holds, and add a case for a structure-cut page.

### P52-2 — Medium — D4 §10.5, §10.6, §10.10, §13.1; evidence C-10.10-2, CM-1: the structure part is not carried through the text, and the allowance check is not stated

**Problem.**
- §10.5's control envelope still lists only `sizes{content_ref, envelope_ref}` and `bounds{class_limit, requested_limit, task_remaining}`. §10.10 adds `sizes.structure_ref` and `bounds.structure_limit`, and §10.5 says "every field present".
- §13.1 still commits "the result's `C_ref` and `E_ref`", against §10.10's "`C_ref`, `G_ref` and `E_ref` (§13.1)".
- §10.6 still says the task component "bounds the content UPMS releases for the task".
- §10.10's intro ("has two parts") and its closing bullet ("content per response and per task") are unchanged.
- §10.10 states only that `C_ref + G_ref` is *charged*. It never states the admission check `C_ref + G_ref ≤ remaining`, although T17 and C-10.10-3 test that check and the implementation enforces it (`whole <= bound.whole`).
- Evidence C-10.10-2 ("has content and a control envelope") and CM-1 ("Each response is content plus envelope … the sum of every content part and envelope") are still two-part.

**Repair.** Edit §10.5, §10.6, §13.1 and the two §10.10 sentences. State the `C + G ≤ remaining` check for a `search` answer. Update C-10.10-2 and CM-1.

### P52-3 — Medium — D4 §10.3 step 7, §16, R-28 to R-30: undefined terms, and collisions with existing ones

**Problem.**
- "window", "first cursor", "first block", "group", "fixed work" and "page of a window" now appear in Contract rows, but D4 defines none of them. The candidate-window model exists only in the implementation reading I-207.
- "window" already means the chunker's fixed window (§2, §9.2: "one per window of a span").
- "group" already means the `exact` and `similarity_only` groups (§10.3 step 5) and the route group (§10.2, step 6's `rank_g`). §16's "first block of half its groups" and "first group undecided" mean I-207's key groups, a third sense.
- The oracles of Q3-3 and Q3-4 depend on these terms.

**Repair.** Add a normative candidate-window paragraph to §10.3 or §16 that defines window, cursor, block, key group and fixed work, using I-207's model. Rename "group" in §16 (for example "key group"), and qualify the chunker's "window".

### P52-4 — Medium — D4 §16 (candidate cap and work budget rows), R-29: a contradiction with the candidate-cap row, and an omission from D-187

**Problem.**
- The candidate-cap row still promises "the event `candidate_cap` with a continuation". In the terminal case the window records `candidate_cap` (I-207: "naming what it trimmed as `checked candidates after the cap` with the event `candidate_cap`") and offers no window continuation. I-207 itself says this is "against … D4 §16's continuation with `candidate_cap`".
- D-187 requires that the terminal window "names what it kept and trimmed". §16 says only that it "keeps what it checked", and Q3-3 does not check the naming.
- §16 says "Its one next call", while R-29 says "Its last page offers". Per I-207, page continuations of the terminal window's own items still run, so only the last page carries the re-issue.
- At the largest cap no next call exists. D1 Definition 16.5 asks execution coverage to state "how to continue". The answer should state that no continuation exists, and why.

**Repair.** Add the exception to the candidate-cap row. Add "names what it kept and trimmed" to the work-budget row and to Q3-3's oracle. Say "its last page's one next call". Require an explicit "no continuation: budget limit" statement at the largest cap.

### P52-5 — Medium — D4 §10.10 (zero allowance and "No `search` item fits"): the two cases overlap, and the offered call is under-stated

**Problem.**
- The zero-allowance bullet covers "`max_content` is smaller than any item needs", and the new bullet covers "the allowance is not zero but no item of a `search` page fits … but `max_content` does not". For a `max_content` below the first item's need, both bullets apply, and they prescribe different `next_calls`.
- The implementation's zero case is `bound ≤ 0`.
- The same-class re-issue helps only because the offered call carries no `max_content`: `_recovery` returns `{plan_ref, page_size: 1}`. D4 says only "re-issues at the same class".
- The escalation branch is called "executable", but it is the owner's direct entry. It carries no `approval_ref`, and §10.6 does not say that an owner approval raises the returned-context allowance.

**Repair.** Restrict the zero-allowance bullet to a numeric zero (a spent allowance or `max_content: 0`). State that the offered re-issue omits the caller's `max_content` and states the needed size. Say that the escalation branch is not agent-executable, and give its `approval_ref` flow or say that none exists in this slice.

### P52-6 — Medium — D4 §10.1 (`plan_ref`, optional `query_text`), R-32: the re-issue and its error are under-specified

**Problem.**
- D4 does not say whether a re-issue runs at a new snapshot under current eligibility, or at the original plan's snapshot. Allowing `min_position` implies a new one.
- No lifetime is given for a `plan_ref`. Continuations expire after 1 h (§10.9); plans are recorded durably.
- D4 does not say whether a re-issue of an escalated plan keeps `escalate`.
- No error is given for a new search without `query_text`.
- R-32 does not state that restarting at the first window re-releases earlier windows' items and charges them to the task allowance again.

**Repair.**
- Specify the re-issue's snapshot and revalidation, and a `plan_ref` lifetime.
- Specify `plan_invalid{reason: query_text_required}`, or name the error that is used.
- Add the re-release cost to R-32.

### P52-7 — Medium — D2 1.12 §2, §7.2–§7.4, §10.1, §14: a fourth per-class bound that the method's rules do not see

**Problem.**
- §7.3 still says "Each class has three budgets, compared componentwise". Its table has no structure column. Admission (§7.2 item 4: "every component of its budget (§7.3)") never compares `G`. The runtime cut (§7.4) concerns `C` only, yet D4 and the implementation also cut on `G`.
- The `k*` witness (§10.1) needs a reason for `k* < n`: "would exceed a named budget component". The structure limit is not a named component. A part that fails to fit only because of structure therefore has no admissible reason, and `k*` becomes unknown, which inflates the unknown share.
- §14 still lists "`C_ref` and `E_ref` measured for every result" and "per-response content limits and the bounded control envelope".
- `G` lists "counts" and so does the new `E`. This conflicts with the claim that each quantity is "stated against one of them" (1.10's repair).
- D-186 asks that "a D2 note states the bound on the coverage part". D2 1.12 only says that D4 sets it.
- The change map's claim that "Admission, the runtime cut and the witness `k*` still concern `C` only" is true of the text. That is exactly the gap.

**Repair.**
- Add the structure limit to §7.3, as a fourth componentwise bound with proposed defaults or with D4 named explicitly as the owner of the defaults.
- Have the §7.4 cut and the §10.1 reasons name it. Update §14.
- Give "counts" to exactly one of `E` and `G`, for example "counts named in the envelope's `counts` field".

### P52-8 — Medium — D2 1.12 §2, §7.4, §12 versus D-188: the ruling on inference is not recorded in the method

**Problem.**
- D-188 disposes of SC-R10-B in two ways: the engine cap covers query inference, and it applies per build. D2 1.12 changes neither.
- §2 still defines `t(π)` as "§12's engine component", and §12 still lists similarity search and remote inference apart from the engine. These are the "Against" grounds of SC-R10-B.
- §7.4 still says "Every search runs under hard caps", which D4 R-27 now reads per build.
- D4's own reading rule says "where they differ, the parent governs and the difference is a defect here". So until D2 records D-188, D4 0.52 §10.3 step 7 is a defect against D2 1.11.

**Repair.** Add D-188 to D2 1.12: amend `t(π)` and §7.4 to include the query embedding, and state the per-build application with D-188's "no per-request hard-cap claim".

### P52-9 — Medium — Evidence 1.54, Appendix B: some rows marked "covered" have no case that discriminates them

**Problem.**
- **C-10.1-11** ("`query_text` is required on a new search"). Q3-2 has no new search without `query_text`, and D4 names no error for one (P52-6).
- **C-10.10-15** ("none when no class does"). Q3-2 has no trajectory in which no class holds the page. It also never checks `estimated_content_ref`.
- **C-16-19** (halving). Neither CAP-1 ("a plan that reaches the 2 s work budget") nor Q3-3 (fixed work before the first block; a first block of one group) has a first block of more than one group. The mutant "no halving: go terminal at once" survives.
- **C-10.3-14** (second half, "a page of a window without a vector states its reason again without an inference"). Q3-5 has no page of a window without a vector.
- **C-10.3-12** ("after the exact routes"). Q3-5's oracle does not assert that the exact routes were evaluated completely, so the mutant "run the inference first" survives.
- Q3-2's "naming the smallest class … none in the second" can be read as "no next call". D4 offers a same-class re-issue in that case.

**Repair.** Add these trajectories, oracles and mutants to Q3-2, Q3-3 and Q3-5, or mark the rows `partial` with a reason.

### P52-10 — Medium — Evidence Q3-1, CM-5, CM-1: a trajectory that cannot run, and an oracle that is not independent

**Problem.**
- Q3-1's second trajectory ("an excerpt of more than 1,500 reference tokens") cannot occur at `search`'s only layer. D4 §10.8 bounds an index excerpt at 40 reference tokens, and I-208 gives coordination values the same excerpt.
- No oracle checks that the structure part carries no memory text, which D2 1.12 asserts ("It carries no memory text"). A mutant that puts a third copy of an excerpt, or a whole span, in a structure field escapes `C` and the content limit. CM-1's no-memory-text oracle covers only the envelope.
- CM-5 says "`G_ref` the rest of its two content texts", and an "independent re-tokenization" of the rest is not D4's definition. D4 defines `G_ref` as the two texts' size less `C_ref`. Tokenization is not additive (I-213: "can differ by a few tokens"), so an oracle that tokenizes the rest would fail a correct build.
- CM-5 still cites "D2 1.11 §2", whose `X` has no `G`.

**Repair.**
- Run Q3-1's second trajectory with many items whose memory text together exceeds 1,500, or with a stated test configuration.
- Add a "structure carries no memory text" oracle and its mutant to Q3-1 or CM-1.
- Write CM-5's `G_ref` as `tok(JSON) + tok(rendering) − C_ref`.
- Cite D2 1.12.

### P52-11 — Medium — Evidence 1.54: D4 0.52 readings and clauses without rows

**Problem.**
- R-31 (I-208, accepted under D-190): `key_unavailable` coordination parts, no absence over them, and a lower-bound coordination count. It has no Appendix B row and no case. "key_unavailable" appears nowhere in evidence 1.54.
- D4 §10.5 defines `lower_bound` only as "when a cap stopped counting", so R-31's lower bound also lacks a normative clause.
- The rest have no row:
  - the shrunk window at the first cursor that may serve proposals (§16, token `q`);
  - §10.10's `estimated_content_ref`;
  - R-27's 5 ms rule and its "counted only for an inference that started" rule.

**Repair.** Lift R-31 into §10.3 or §10.5 as a clause and add a row and case for it. Add rows, or `not-testable` reasons, for the others.

### P52-12 — Low — D4 §24 R-27 to R-33: whether each reading is honest about what remains a limit

The readings are mostly honest, and each names what would change it. Gaps:
- **R-33** calls over-counting "the safe direction". That is true for safety, but `discover` (mostly counts) and `get_context` (retrieval hits as `search` index items) count their structure as content, so the SC-R10-A overflow can recur at orientation. Add that as a stated limit and a reopen trigger.
- **R-27** omits two of I-204's stated limits: the inference holds the window's read transaction for up to 1 s, and a hung model at orientation or recall is reported as the cap's stop. "Up to four caps" rests on `MAX_REASSEMBLY = 4` in `delivery.py`, which no D4 clause or §22 default states.
- **R-29** cites core §9.5. That section's continuation token belongs to the post-index overlay scan ("if it cannot cover the gap, it returns explicit partial coverage and a continuation token"). The departure is better located at D4 §16's candidate-cap row and D1 Definition 16.5's "how to continue".
- **R-28** does not say that a refused page can be refused again on restart under the same load, with no progress bound.

### P52-13 — Low — Citations and wording

- D4 §10.10 cites "(D2 1.12 §2)" for the task charge, but the rule is in D2 1.12 §7.3. "How to read" names D2 1.12 only for §2, while D4 also relies on 1.12 §7.3 and §10.7.
- The D4 header bullet "ends with one re-issue at the class with the next larger engine cap" overclaims: at the largest cap there is none.
- D-187 says "next larger class". D4 reads it as "next larger engine cap", so explanation does not go on to decision basis, which has the same 2 s cap. That reading is sensible but should be stated as one.
- D2 1.12's "Acceptance route" still names D1 1.20 and core 6.21, although its status line was updated.
- The symbol `G` does not collide with `S(σ)`. It sits next to `g_f` (the time predictor, §7.1) and the route group `g` (§6, D4's `rank_g`), and a one-line note would help.
- Reusing `position_unsatisfied` for `search_projection_changed` is a stretch. A distinct reason list in §18 would help.

---

## Faithfulness to D-186 to D-190

| Decision | Realized | Not realized, or widened |
| --- | --- | --- |
| D-186 | `C_ref` is the memory text for `search` (§10.10, R-33); the structure is bounded per class; D2 adds `G` to `X` | The departure from core is silent (SC-P52-01). The task-allowance charge is attributed to D-186 but was not decided there (SC-P52-01). D2 does not state the bound (P52-7). Only `search` is converted, stated in R-33 (P52-12) |
| D-187 | `plan_ref` and optional `query_text` (§10.1); a re-issue at a larger class in the recovery list; the terminal window with one escalating re-issue (§16, R-29) | "names what it kept and trimmed" is missing (P52-4). "Next larger class" is read as "next larger engine cap" (P52-13). The re-issue's snapshot is unspecified (P52-6) |
| D-188 | The cap covers the embedding, per build, and R13-1 is a stated limit (§10.3 step 7, R-27, R-28) | Not recorded in D2 (P52-8) |
| D-189 | Merge authority; not a text matter | — |
| D-190 | No similarity past the first cursor (§16, R-30); I-204, I-207, I-208 and I-212 carried as R-27 to R-32 | R-31 has no clause or evidence (P52-11) |

I found no D2 1.12 rule change beyond the `G` and `E` split, apart from what follows from it: §7.3's task component now bounds `C + G`, and `E` is narrowed for every result. The narrowing reclassifies identities, coverage, cut statements and continuations for results with `G_ref = 0` as `C`, matching D4 0.51's existing practice.

## Recommendations (not acceptance; the author's family cannot accept)

| Candidate | Recommendation | Main grounds |
| --- | --- | --- |
| Change maps 0.52, 1.12, 1.54 | **PASS** as change maps | Exact byte-for-byte replay; hashes right |
| D4 0.52 | **NO-PASS** | SC-P52-01; P52-1; P52-2 to P52-6 |
| D2 1.12 | **NO-PASS** | SC-P52-01; P52-7; P52-8 |
| Evidence 1.54 | **NO-PASS** | P52-1 (T165, PG-1); P52-9 to P52-11 |

## Disclosures

**Report your material findings, including from any tools or agents you launched, or state that you have none.** The material findings are SC-P52-01 and P52-1 to P52-13 above. The only tools were shell reads, `sha256sum`, a Python replay of the three change maps, and a Python recount of Appendix B. No agent was launched. The replay and the recount found no defect.

**Did your work produce, run or review realized results or prepare gate evidence? If so, give your null envelope.** No realized results were produced or run, and no gate evidence was prepared. The implementation's README and two source excerpts were read only to check what the texts describe.
- **Examined:** the three candidates in full where changed, plus §10, §13.1, §16, §18, §19, §22, §24 and §25 of D4 0.52; D2 1.12 §§2, 7 and 10 to 14 by search; the evidence rows T17, CM-1, CM-5, CAP-1, T165, PG-1 and §4.14, and every Appendix B row by script; core 6.29 §§9.5, 10.4 and 14.2; D1 1.22 §16.2.
- **Not examined:** the rest of D4 0.52 and evidence 1.54, which is unchanged from the ratified texts; whether the structure measurements (1,950; "about eight") are true; the bench plan; profile 0.60 beyond its context-mode row; core annex 6.28 beyond R9; the implementation's tests and mutants.

**Did your work evaluate more than one variant? If so, count, kind, selection criterion, lineage.** No. One version of each candidate, at `a4384e1`, was reviewed.

**For any judgment relying on accepted D1/D2 authority: what did you search for recorded tensions against it, what could you not reach, and what did you find?**
- **Searched:** `history/SEMANTIC_EVOLUTION.md` (envelope and D2 1.11 entries); the D1 1.22 and core 6.25 / D2 1.11 ratification records ("tension"); owner question sets 17 and 18; the implementation readings I-204 to I-213; core 6.29 §10.4.2 and §14.2 against D2 1.11 §2.
- **Found:**
  - SC-R10-A (D2 §2's envelope against the 256 bound) and SC-R10-B (D2 §2 and §12 against inference under the cap). D-186 and D-188 dispose of them in direction, but D2 1.12 records only the first (P52-8).
  - The open SC-I11A-01 to -03 (baseline ordering, absence quantifier, valid-time filters). These candidates do not touch them.
  - A newly identified tension: D2 1.11 §2's envelope and core §10.4.2 item 2 agree, and both are unrealizable for `search` at the 256 bound. That tension belongs to D3 (SC-P52-01).
  - A possible D1 F-46 consequence for envelope-only answers (SC-P52-01).
- **Could not reach:** Astra's independent review records of 11a in full (read only as quoted in sets 17 and 18); the independent reviews of D2 1.11 and core 6.25 in full; any review of D1 1.22 F-46 for envelope-only answers.
