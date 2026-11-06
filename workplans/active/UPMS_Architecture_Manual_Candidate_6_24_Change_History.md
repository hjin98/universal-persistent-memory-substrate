# UPMS Architecture Manual, Change History A.34 (Candidate 6.23 → 6.24)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.24 repairs the Codex review of 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 6.23, the edits give 6.24 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_23.md` | `0da6e3647cd58e30c3ba955c47c38eb87297ef153168f94e5ed71b3e574a6467` |
| `UPMS_Architecture_Manual_Review_Candidate_6_24.md` | `88788928358dc054adb028d1407aca5004dbe9984a34a008962ba3b118504910` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC623-01 | The task budget bounds content; envelopes are additional, uncharged to the allowance, each bounded, recorded and measured; no hard total-release bound is claimed; the push is bounded content outside any task; T169 checks the cumulative invariant | §10.4.2 items 2, 6, 7; T169 |
| Editorial | D2 1.10 cited | §1.4, §10.4.2, T173, §18.2, §18.3 |

## Edits

### A.34.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.23)
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.24)
````

### A.34.2 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.23; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.24; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

### A.34.3 revision paragraph

Was:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). The review package (D-56) is:
````

Now:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). **Revision 6.24** repairs the Codex review of 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS, SC623-01): the task budget bounds the **content** UPMS releases; control envelopes are additional, bounded per response and measured, and no hard bound on total release is claimed. This is the author's choice between the two coherent options that review named, within D-133 (b), for the owner to confirm at ratification; D2 1.10 reconciles its quantities (change history A.34, `UPMS_Architecture_Manual_Candidate_6_24_Change_History.md`). The review package (D-56) is:
````

### A.34.4 item 2 content bound

Was:

````text
Its **content** (memory text: excerpts, renderings, evidence, previews, key offers, result records) is at most the smallest of its consequence class's per-response limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9).
````

Now:

````text
Its **content** (memory text: excerpts, renderings, evidence, previews, key offers, result records) is at most the smallest of its consequence class's per-response limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9), which therefore bounds the content released over a task.
````

### A.34.5 item 2 envelope not charged (SC623-01)

Was:

````text
is at most a profile size (§14.2), and is always sent, so that a limitation is stated even when no content fits (D1 F-46). Both parts are recorded in the release accounting.
````

Now:

````text
is at most a profile size (§14.2), is not charged to the task's content allowance, and is always sent, so that a limitation is stated even when no content fits (D1 F-46). Both parts are recorded in the release accounting; the envelopes' total grows with the number of calls and is measured, not capped (item 7).
````

### A.34.6 item 6 push bounded

Was:

````text
At most the L0 hub is pushed at session start, where the runtime supports session-start context, and it is recorded like any release; nothing is pushed during a turn.
````

Now:

````text
At most the L0 hub is pushed at session start, where the runtime supports session-start context; it is content bounded by the L0 size (§14.2), outside any task's allowance because no task has begun, and recorded like any release; nothing is pushed during a turn.
````

### A.34.7 item 7 content-only guarantee (SC623-01)

Was:

````text
7. **What the guarantee does not cover.** Per-response bounds do not bound accumulation over a task: the task budget bounds UPMS's total release per task, and the agent, guided by the procedure, decides what to pull.
````

Now:

````text
7. **What the guarantee does not cover.** The guarantee bounds **content**: per response, and per task through the task budget. It does **not** bound total release: control envelopes are additional, each bounded, so their total grows with the number of calls the agent makes, and a session-start push precedes every task. Both are recorded and measured (D2 1.10 §10.7). The agent, guided by the procedure, decides what to pull.
````

### A.34.8 item 7 D2 reference

Was:

````text
Context cost per task is therefore measured, not assumed (D2 1.9 §10.7; §15.2).
````

Now:

````text
Context cost per task is therefore measured, not assumed (D2 1.10 §10.7; §15.2).
````

### A.34.9 T169 cumulative invariant (SC623-01)

Was:

````text
| T169 | Tool-mediated bounds (§10.4.2): for every read and content-bearing mutation result, at each `detail` layer, with and without an agent-requested limit, near the end of the task budget, **at a zero balance** and with an agent limit **smaller than any item**: the content is within the smallest bound and the control envelope within its size, both counted in reference units; at a zero allowance the response is the envelope alone with `budget_limited`, counts and the cheapest way forward, and the same holds for a continuation, a refetch, a retry and a write result; a cut response states the cut and the counts; an `index` response carries no text beyond its exact excerpts |
````

Now:

````text
| T169 | Tool-mediated bounds (§10.4.2): for every read and content-bearing mutation result, at each `detail` layer, with and without an agent-requested limit, near the end of the task budget, **at a zero balance** and with an agent limit **smaller than any item**: the content is within the smallest bound and the control envelope within its size, both counted in reference units; at a zero allowance the response is the envelope alone with `budget_limited`, counts and the cheapest way forward, and the same holds for a continuation, a refetch, a retry and a write result; a cut response states the cut and the counts; an `index` response carries no text beyond its exact excerpts; **over a whole task**, with repeated continuations, refetches and retries after exhaustion, the content released never exceeds the task's allowance, no envelope carries memory text, and the release accounting equals the sum of every content part, envelope and push |
````

### A.34.10 T173 D2 reference

Was:

````text
| T173 | Context cost is measured (D2 1.9 §10.7): each evaluated task reports released reference units, UPMS calls and compactions beside its outcome, for the variant and its comparison |
````

Now:

````text
| T173 | Context cost is measured (D2 1.10 §10.7): each evaluated task reports released reference units, UPMS calls and compactions beside its outcome, for the variant and its comparison |
````

### A.34.11 §1.4 D2 1.10

Was:

````text
**A D2 parent is now required for retrieval.** Owner decisions D-101 to D-120 make retrieval rest on a relied-on error property (no false-negative pruning, retrieval annex R6), measured translation error, asymmetric evaluation and latency targets; core 6.17's condition "no consumer relying on a guaranteed approximation bound" no longer holds for retrieval. The parent is the D2 retrieval method 1.7, accepted-current since its ratification (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); this candidate's context modes also rely on the proposed D2 1.9 (§2 reference tokens, §7.3, §10.7), which must be ratified with it. **No other D2 parent is required** while the remaining conditions of D1 §9 hold: no numeric score, calibrated confidence or automatic source-assessment mapping; no statistical comparison model or threshold relied on by screening; no screening, small-model score or adapter output deciding a consequential outcome without confirmation. Any of these reopens the domain determination, and D2 authority is required first.
````

Now:

````text
**A D2 parent is now required for retrieval.** Owner decisions D-101 to D-120 make retrieval rest on a relied-on error property (no false-negative pruning, retrieval annex R6), measured translation error, asymmetric evaluation and latency targets; core 6.17's condition "no consumer relying on a guaranteed approximation bound" no longer holds for retrieval. The parent is the D2 retrieval method 1.7, accepted-current since its ratification (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); this candidate's context modes also rely on the proposed D2 1.10 (§2 reference tokens and content size, §7.3, §10.7), which must be ratified with it. **No other D2 parent is required** while the remaining conditions of D1 §9 hold: no numeric score, calibrated confidence or automatic source-assessment mapping; no statistical comparison model or threshold relied on by screening; no screening, small-model score or adapter output deciding a consequential outcome without confirmation. Any of these reopens the domain determination, and D2 authority is required first.
````

### A.34.12 §18.2 D2 1.10

Was:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.9 |
````

Now:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.10 |
````

### A.34.13 §18.3 6.24

Was:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9).
````

Now:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9). Revision 6.24 repairs the review of 6.23 (SC623-01; SC-D219-01 in D2 1.10).
````
