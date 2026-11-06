# UPMS Architecture Manual, Change History A.33 (Candidate 6.22 → 6.23)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.23 repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 6.22, the edits give 6.23 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_22.md` | `d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_23.md` | `0da6e3647cd58e30c3ba955c47c38eb87297ef153168f94e5ed71b3e574a6467` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC622-01 | Every response is content plus a control envelope of bounded size that is always sent and recorded; at a zero allowance the envelope alone, with `budget_limited`; T169 covers zero balance, below-item limits, continuations, refetches, retries and writes | §10.4.2 item 2, §14.2, T169 |
| F622-01 | Reuse needs shown availability to the current consumer; window identity necessary, not sufficient; reuse disabled for runtimes that cannot show it; T170 adds same-window discard, resume and fork | §10.4.2 item 3, T170 |
| F622-02 | Assembled-mode qualification needs every call path and a complete pre-send input or conservative bound; OMP named a candidate with P-11's limits stated; T172 distinguishes the UPMS message from the model's echoes and checks accounting against measured input | §10.4.1, §14.1, T172 |
| F-D218-01 | A session-start push is recorded like any release (its attribution is D2 1.9 §10.7) | §10.4.2 item 6 |
| Editorial | §1.4 parent status; D2 1.9 bound as a co-dependency and cited in item 7, T173 and §18.2; §18.3 | §1.4, §10.4.2, §15.1, §18.2, §18.3 |

## Edits

### A.33.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.22)
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.23)
````

### A.33.2 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.22; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.23; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

### A.33.3 revision paragraph

Was:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). The review package (D-56) is:
````

Now:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). The review package (D-56) is:
````

### A.33.4 §1.4 D1 parent status

Was:

````text
**A D1 parent is now required.** Candidate 5 needed none because it certified nothing it recorded. Its reopen triggers 1 (source-reliability scores) and 4 (custody of realized scientific records) now fire. The parent is the D1 formulation candidate 1.20, which is unaccepted (1.16 is accepted-current until it is ratified); this manual must not redefine its meanings and cites them as D1 F-n.
````

Now:

````text
**A D1 parent is now required.** Candidate 5 needed none because it certified nothing it recorded. Its reopen triggers 1 (source-reliability scores) and 4 (custody of realized scientific records) now fire. The parent is the D1 formulation candidate 1.20, accepted-current since its ratification (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); this manual must not redefine its meanings and cites them as D1 F-n.
````

### A.33.5 §1.4 D2 parent status

Was:

````text
**A D2 parent is now required for retrieval.** Owner decisions D-101 to D-120 make retrieval rest on a relied-on error property (no false-negative pruning, retrieval annex R6), measured translation error, asymmetric evaluation and latency targets; core 6.17's condition "no consumer relying on a guaranteed approximation bound" no longer holds for retrieval. The parent is the D2 retrieval method candidate 1.3, which is unaccepted. **No other D2 parent is required** while the remaining conditions of D1 §9 hold: no numeric score, calibrated confidence or automatic source-assessment mapping; no statistical comparison model or threshold relied on by screening; no screening, small-model score or adapter output deciding a consequential outcome without confirmation. Any of these reopens the domain determination, and D2 authority is required first.
````

Now:

````text
**A D2 parent is now required for retrieval.** Owner decisions D-101 to D-120 make retrieval rest on a relied-on error property (no false-negative pruning, retrieval annex R6), measured translation error, asymmetric evaluation and latency targets; core 6.17's condition "no consumer relying on a guaranteed approximation bound" no longer holds for retrieval. The parent is the D2 retrieval method 1.7, accepted-current since its ratification (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); this candidate's context modes also rely on the proposed D2 1.9 (§2 reference tokens, §7.3, §10.7), which must be ratified with it. **No other D2 parent is required** while the remaining conditions of D1 §9 hold: no numeric score, calibrated confidence or automatic source-assessment mapping; no statistical comparison model or threshold relied on by screening; no screening, small-model score or adapter output deciding a consequential outcome without confirmation. Any of these reopens the domain determination, and D2 authority is required first.
````

### A.33.6 §10.4.1 qualification (F622-02)

Was:

````text
A runtime qualifies for this mode only with evidence, bound to its build, that the hook runs once before every model call, that what it adds reaches that call and is not persisted beyond it, and that usage and the input limit it reports are those of the call.
````

Now:

````text
A runtime qualifies for this mode only with evidence, bound to its build, that the hook runs once before every model call on every path the profile allows (retries, compaction, subagents and long turns included); that what UPMS adds reaches that call and the UPMS message itself is not carried into later calls (text the model writes about it is the model's output, not UPMS content); and that UPMS can compute, before the call is sent, the complete input or a conservative upper bound on it, including the runtime's own additions and the output reservation. A usage figure that is an estimate, or that has undercounted the measured input, does not meet the last condition by itself.
````

### A.33.7 §10.4.2 item 2 envelope and exhaustion (SC622-01)

Was:

````text
2. **Bounds.** A response is at most the smallest of its consequence class's returned-context limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9). Sizes are counted in the profile's **reference unit** (D2 §2), which does not claim to equal the model's tokens. A response cut to its bound says so (§10.3), with exact or lower-bound counts, a continuation and the cheapest call that would obtain the rest.
````

Now:

````text
2. **Bounds.** Every response has two parts. Its **content** (memory text: excerpts, renderings, evidence, previews, key offers, result records) is at most the smallest of its consequence class's per-response limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9). Its **control envelope** (status, error codes, identities, counts and coverage, the cut statement, a continuation and the cheapest call that would obtain the rest) carries no memory text, is at most a profile size (§14.2), and is always sent, so that a limitation is stated even when no content fits (D1 F-46). Both parts are recorded in the release accounting. When the content allowance is zero, because the task budget is spent or the agent asked for less than any item needs, the response is the envelope alone, with status `budget_limited`, the counts and the cheapest way forward (a narrower request, a smaller layer, or escalation, annex R9 item 3); a continuation, refetch or retry at a zero balance gets the same answer, never content. Sizes are counted in the profile's **reference unit** (D2 §2), which does not claim to equal the model's tokens. A response cut to its bound says so (§10.3), with exact or lower-bound counts.
````

### A.33.8 §10.4.2 item 3 availability (F622-01)

Was:

````text
3. **No repeats while known present.** Release records (§8.2) tell UPMS what it released to a session. It may replace a span already released with a reference only where the runtime identifies the session's context window, the window has not changed since the release, and the rendering is unchanged (annex R9 item 4); on a compaction, a changed window or an unknown state it sends the span. An explicit refetch is always served under current eligibility and budget.
````

Now:

````text
3. **No repeats only where availability is shown.** Release records (§8.2) tell UPMS what it released to a session, which proves exposure, not that the text is still available to the consumer. UPMS may replace a span already released with a reference only where the exact revision and rendering are **shown to be available to the current consumer** (annex R9 item 4): an unchanged window identity is necessary but not sufficient, since an agent's code may discard a result within one window. Without such evidence, and always after a compaction, resume, fork, restart or any unknown state, it sends the span under current eligibility and budget, or reports the budget limit. An explicit refetch is always served under current eligibility and budget. For a runtime whose interface cannot show availability (Codex through MCP, P-4 and P-6), the profile disables reuse.
````

### A.33.9 §10.4.2 item 6 push recorded (F-D218-01)

Was:

````text
At most the L0 hub is pushed at session start, where the runtime supports session-start context; nothing is pushed during a turn.
````

Now:

````text
At most the L0 hub is pushed at session start, where the runtime supports session-start context, and it is recorded like any release; nothing is pushed during a turn.
````

### A.33.10 §14.1 OMP candidate (F622-02)

Was:

````text
**Context mode per runtime** (§10.4, D-133). Codex through MCP is **tool-mediated**: P-6 found no remaining-input figure and no per-input reservation in its MCP interface. The **OMP harness** (oh-my-pi) with open-weight models is the candidate for **assembled** mode: P-11 found a hook before every model call that can add to that call's input without persisting it, the input limit and current usage, and per-call token usage; its models' tokenizers are public. OMP is a test runtime for assembled mode at the owner's request (D-133 (e)); it is not a second product integration, and Codex remains the first. A runtime's mode is evidence bound to its build and changes only by a profile revision.
````

Now:

````text
**Context mode per runtime** (§10.4, D-133). Codex through MCP is **tool-mediated**: P-6 found no remaining-input figure and no per-input reservation in its MCP interface. The **OMP harness** (oh-my-pi) with open-weight models is a **candidate, not qualified,** for assembled mode: in P-11 (omp 18.0.11, one model, three runs of three calls each) a `context` hook ran before each call and could add to that call's input, the message lists before later calls had the same length as without the addition, the configured input limit and a usage estimate were available, and each completed call reported its measured usage; but the estimate was 17% to 20% below the measured input, and retries, compaction, subagents, longer turns and message-level non-persistence were not tested, so §10.4.1's conditions are not met. OMP is a test runtime for assembled mode at the owner's request (D-133 (e)); it is not a second product integration, and Codex remains the first. Until a runtime is qualified, every runtime runs in tool-mediated mode. A runtime's mode is evidence bound to its build and changes only by a profile revision.
````

### A.33.11 §14.2 envelope size

Was:

````text
| Context allocation | **Assembled mode:** mandatory content and output first; UPMS extras ≤ min(8,000 tokens, 20% of remaining input), split 25% checkpoint share (L0 hub and task checkpoint) and 75% retrieval, unused budget reusable. **Tool-mediated mode:** each response within its class limit (D2 §7.3) in reference units; the task budget's returned-context component bounds release per task (annex R9); UPMS tool definitions together ≤ 2,000 reference units and the usage procedure ≤ 1,000 (initial defaults); at most the L0 hub (≤ 1,500) pushed at session start |
````

Now:

````text
| Context allocation | **Assembled mode:** mandatory content and output first; UPMS extras ≤ min(8,000 tokens, 20% of remaining input), split 25% checkpoint share (L0 hub and task checkpoint) and 75% retrieval, unused budget reusable. **Tool-mediated mode:** each response's content within its class's per-response limit (D2 §7.3) in reference units, plus a control envelope ≤ 256 reference units (initial default); the task budget's returned-context component bounds release per task (annex R9); UPMS tool definitions together ≤ 2,000 reference units and the usage procedure ≤ 1,000 (initial defaults); at most the L0 hub (≤ 1,500) pushed at session start |
````

### A.33.12 T169 exhaustion cases (SC622-01)

Was:

````text
| T169 | Tool-mediated bounds (§10.4.2): for every read and content-bearing mutation result, at each `detail` layer, with and without an agent-requested limit and near the end of the task budget: the response is within the smallest bound, counted in reference units; a cut response states the cut, the counts and the cheapest next call; an `index` response carries no text beyond its exact excerpts |
````

Now:

````text
| T169 | Tool-mediated bounds (§10.4.2): for every read and content-bearing mutation result, at each `detail` layer, with and without an agent-requested limit, near the end of the task budget, **at a zero balance** and with an agent limit **smaller than any item**: the content is within the smallest bound and the control envelope within its size, both counted in reference units; at a zero allowance the response is the envelope alone with `budget_limited`, counts and the cheapest way forward, and the same holds for a continuation, a refetch, a retry and a write result; a cut response states the cut and the counts; an `index` response carries no text beyond its exact excerpts |
````

### A.33.13 T170 availability (F622-01)

Was:

````text
| T170 | No repeats only while known present (§10.4.2, annex R9 item 4): a span released in one window is replaced by a reference in the same window; after a compaction, a changed window identity, a new rendering or an unknown window state, the span is sent; an explicit refetch is served; none of these bypasses eligibility or the budget |
````

Now:

````text
| T170 | Reuse only where availability is shown (§10.4.2, annex R9 item 4): a reference replaces a released span only where the test runtime shows the exact span available to the current consumer; in the same window after the agent's code discarded the result, after a resume, a fork, a compaction, a restart or in an unknown state, the span is sent or the budget limit reported; with reuse disabled by the profile, no reference ever replaces a span; an explicit refetch is served; none of these bypasses eligibility or the budget |
````

### A.33.14 T172 direct injection and accounting (F622-02)

Was:

````text
| T172 | Assembled-mode conformance (§10.4.1): on a qualified runtime, the hook runs once before each model call of a multi-call turn; UPMS content reaches that call, labeled, and is absent from the next call's input unless added again; extras stay within the allocation measured with the model's tokenizer; on a runtime without these, assembled mode is refused and tool-mediated mode applies |
````

Now:

````text
| T172 | Assembled-mode conformance (§10.4.1): on a runtime claimed qualified, over multi-call turns, retries and compaction, the hook runs once before each model call; the UPMS message reaches that call, labeled, and is not itself present in any later call's input (identified by a message identity or digest, so that text the model wrote about it is distinguished from it); before each call UPMS's computed input, or its upper bound, is never below the provider's measured input for that call, and extras stay within the allocation; on a runtime without these, assembled mode is refused and tool-mediated mode applies |
````

### A.33.15 §18.3 6.23

Was:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65).
````

Now:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9).
````

### A.33.16 D2 1.9 reference in item 7

Was:

````text
Context cost per task is therefore measured, not assumed (D2 1.8 §10.7; §15.2).
````

Now:

````text
Context cost per task is therefore measured, not assumed (D2 1.9 §10.7; §15.2).
````

### A.33.17 D2 1.9 reference in T173

Was:

````text
| T173 | Context cost is measured (D2 1.8 §10.7):
````

Now:

````text
| T173 | Context cost is measured (D2 1.9 §10.7):
````

### A.33.18 D2 1.9 reference in §18.2

Was:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.8 |
````

Now:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.9 |
````
