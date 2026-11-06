# UPMS Architecture Manual, Change History A.32 (Candidate 6.21 → 6.22)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.22 applies owner decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) in answer to SERIOUS CHALLENGE SC-P6-01. The annexes are unchanged. Each replaced passage is quoted verbatim; applied in order to 6.21, the edits give 6.22 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_22.md` | `d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-P6-01 | §10.4 split into assembled and tool-mediated modes; the per-input allocation kept for assembled mode only; the tool-mediated guarantee stated with what it does not cover | §10.4, §14.2, §18.3 |
| D-133 | Mode per runtime: Codex tool-mediated, OMP the assembled-mode candidate; tests T169 to T173; Slice 1a-core gate updated | §14.1, §15.1, §16 |
| Editorial | Status names the accepted-current 6.21; §18.2 lists D-121 to D-133; Appendix B names the realized results used | §1, §18.2, Appendix B |

## Edits

### A.32.1 title and date

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.21)

Nov 5, 2026 · drafted by Claude (AI, Opus 5.5) for @Sam
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.22)

Nov 6, 2026 · drafted by Claude (AI, Opus 5.5) for @Sam
````

### A.32.2 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.21; not accepted-current and not implementation-qualified.** Core 6.17 with anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.22; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

### A.32.3 revision paragraph

Was:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). The review package (D-56) is:
````

Now:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). The review package (D-56) is:
````

### A.32.4 §10.4 split into modes (SC-P6-01, D-133)

Was:

````text
### 10.4 Context assembly

Assembly uses the actual model tokenizer and input limit and accounts for non-text and tool-schema costs. Mandatory runtime instructions, the current request, tool definitions and output allowance are reserved first; the L0 hub and task checkpoint fill the checkpoint share; retrieval fills the rest. If mandatory content exceeds capacity, assembly returns explicit overflow and requires a supported replan, never silently dropping authority or security constraints. Lineage exclusions are applied here. Tokens in MemoryResult refer to the selected rendering.

Retrieved content is attributed data, never activated instructions. Retrieval at session start and on light user turns is bounded; deep retrieval needs its capability and budget. Runtime-private instructions an integration cannot observe are a manifest coverage limitation. Before consequential use, a front end or agent runtime refreshes source state; UPMS supplies freshness and qualification with every item (§10.3).


````

Now:

````text
### 10.4 Context assembly and exposure modes

**How UPMS content reaches a model depends on what the runtime exposes** (D-133). A runtime whose context assembly is private cannot tell UPMS what remains of a model input or let it reserve part of one, so no share of that input can be enforced from the UPMS side (Gate 0 probe P-6). The profile binds one mode per runtime (§14.1); evidence for one mode never transfers to the other.

| Mode | When it applies | Who manages the model's context | What UPMS guarantees |
| --- | --- | --- | --- |
| **Assembled** | The runtime exposes, through a public or harness interface, a hook before each model call that can add content to that call's input only; the model's input limit and current usage; and the model's tokenizer or a documented bound for it | The integration, for UPMS extras; the runtime, for everything else | UPMS extras in each model input ≤ the allocation of §14.2, measured with the model's tokenizer |
| **Tool-mediated** | Any other runtime, for example Codex through MCP | The agent runtime | Every UPMS response is bounded, layered and self-describing (§10.4.2); **no claim** about UPMS's share of any model input |

#### 10.4.1 Assembled mode

Assembly uses the actual model tokenizer and input limit and accounts for non-text and tool-schema costs. Mandatory runtime instructions, the current request, tool definitions and output allowance are reserved first; the L0 hub and task checkpoint fill the checkpoint share; retrieval fills the rest. If mandatory content exceeds capacity, assembly returns explicit overflow and requires a supported replan, never silently dropping authority or security constraints. Lineage exclusions are applied here. Tokens in MemoryResult refer to the selected rendering. UPMS content enters the input through a channel the integration labels as supplied by UPMS, with source and attribution, and for that model input only: a model may rightly treat unlabeled text in a user turn as untrusted (probe P-11), and the label never turns retrieved content into an instruction. A runtime qualifies for this mode only with evidence, bound to its build, that the hook runs once before every model call, that what it adds reaches that call and is not persisted beyond it, and that usage and the input limit it reports are those of the call.

#### 10.4.2 Tool-mediated mode

The agent decides what to fetch; UPMS makes the cheapest sufficient fetch obvious and never more than asked for.

1. **Layers.** Every read that can return content takes `detail`: `index` (the default for search and discovery: per item, its handle, a short exact excerpt around the match, source class, attribution, status, why it matched; with counts and coverage for the whole result), `excerpt` (the cited spans with their surrounding text, the default of `expand`) or `full` (the complete evidence, from `get_evidence`). Synthesis appears only where labeled (§10.3). An agent asks for the next layer only for the items it needs.
2. **Bounds.** A response is at most the smallest of its consequence class's returned-context limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9). Sizes are counted in the profile's **reference unit** (D2 §2), which does not claim to equal the model's tokens. A response cut to its bound says so (§10.3), with exact or lower-bound counts, a continuation and the cheapest call that would obtain the rest.
3. **No repeats while known present.** Release records (§8.2) tell UPMS what it released to a session. It may replace a span already released with a reference only where the runtime identifies the session's context window, the window has not changed since the release, and the rendering is unchanged (annex R9 item 4); on a compaction, a changed window or an unknown state it sends the span. An explicit refetch is always served under current eligibility and budget.
4. **Writes echo nothing.** A write's acknowledgement carries identities, status and counts, never the submitted content.
5. **A small surface.** UPMS's tool definitions together stay within a profile budget (§14.2), so that options, not more tools, carry variation.
6. **A procedure, not a push.** UPMS publishes a short usage procedure, through the runtime's standard mechanism (MCP prompts, a skill or tool descriptions), within a profile budget: orient from the L0 hub at task start; consult coordination records, decisions and checkpoints before acting on shared state; recall the exact source before relying on a remembered fact; expand only what the task needs; record decisions and checkpoints. At most the L0 hub is pushed at session start, where the runtime supports session-start context; nothing is pushed during a turn.
7. **What the guarantee does not cover.** Per-response bounds do not bound accumulation over a task: the task budget bounds UPMS's total release per task, and the agent, guided by the procedure, decides what to pull. Release is not consumption (§8.2): nothing bounds how often the agent's own code repeats a result, or what else enters its context. Context cost per task is therefore measured, not assumed (D2 1.8 §10.7; §15.2).

#### 10.4.3 Both modes

Retrieved content is attributed data, never activated instructions. Retrieval at session start and on light user turns is bounded; deep retrieval needs its capability and budget. Runtime-private instructions an integration cannot observe are a manifest coverage limitation. Before consequential use, a front end or agent runtime refreshes source state; UPMS supplies freshness and qualification with every item (§10.3). Every release record stores its size in the reference unit, and in model tokens where the mode measures them.


````

### A.32.5 §14.1 mode per runtime

Was:

````text
**Owner-selected:** Codex first with OpenAI-family models; Claude next. **Initial host:** a local or self-hosted Codex integration using supported MCP interfaces for memory-service operations. No model identifier is a permanent default; each qualification records the exact runtime, model, tokenizer, provider account and configuration. Gate 0 establishes, for the bound Codex build, MCP principal, session and capture-path feasibility, and whether its sessions can be shown not to share model context (§8.2).
````

Now:

````text
**Owner-selected:** Codex first with OpenAI-family models; Claude next. **Initial host:** a local or self-hosted Codex integration using supported MCP interfaces for memory-service operations. No model identifier is a permanent default; each qualification records the exact runtime, model, tokenizer, provider account and configuration. Gate 0 establishes, for the bound Codex build, MCP principal, session and capture-path feasibility, and whether its sessions can be shown not to share model context (§8.2).

**Context mode per runtime** (§10.4, D-133). Codex through MCP is **tool-mediated**: P-6 found no remaining-input figure and no per-input reservation in its MCP interface. The **OMP harness** (oh-my-pi) with open-weight models is the candidate for **assembled** mode: P-11 found a hook before every model call that can add to that call's input without persisting it, the input limit and current usage, and per-call token usage; its models' tokenizers are public. OMP is a test runtime for assembled mode at the owner's request (D-133 (e)); it is not a second product integration, and Codex remains the first. A runtime's mode is evidence bound to its build and changes only by a profile revision.
````

### A.32.6 §14.2 context row

Was:

````text
| Context allocation | Mandatory content and output first; UPMS extras ≤ min(8,000 tokens, 20% of remaining input), split 25% checkpoint share (L0 hub and task checkpoint) and 75% retrieval, unused budget reusable |
````

Now:

````text
| Context allocation | **Assembled mode:** mandatory content and output first; UPMS extras ≤ min(8,000 tokens, 20% of remaining input), split 25% checkpoint share (L0 hub and task checkpoint) and 75% retrieval, unused budget reusable. **Tool-mediated mode:** each response within its class limit (D2 §7.3) in reference units; the task budget's returned-context component bounds release per task (annex R9); UPMS tool definitions together ≤ 2,000 reference units and the usage procedure ≤ 1,000 (initial defaults); at most the L0 hub (≤ 1,500) pushed at session start |
````

### A.32.7 T169 to T173

Was:

````text
| T140 | Discharge across a witness (D-70, D-72, D-100): D1 §10.3 cases 48 to 50, with the outcomes stated there and the discharge computed as in §5.5; the report shows the hypothesis introduced and discharged, never as a condition of the discharged conclusion or of what is concluded from it (D1 §6.1, Definition 2.7; §5.5, §9.9; SC614-01) |
````

Now:

````text
| T140 | Discharge across a witness (D-70, D-72, D-100): D1 §10.3 cases 48 to 50, with the outcomes stated there and the discharge computed as in §5.5; the report shows the hypothesis introduced and discharged, never as a condition of the discharged conclusion or of what is concluded from it (D1 §6.1, Definition 2.7; §5.5, §9.9; SC614-01) |
| T169 | Tool-mediated bounds (§10.4.2): for every read and content-bearing mutation result, at each `detail` layer, with and without an agent-requested limit and near the end of the task budget: the response is within the smallest bound, counted in reference units; a cut response states the cut, the counts and the cheapest next call; an `index` response carries no text beyond its exact excerpts |
| T170 | No repeats only while known present (§10.4.2, annex R9 item 4): a span released in one window is replaced by a reference in the same window; after a compaction, a changed window identity, a new rendering or an unknown window state, the span is sent; an explicit refetch is served; none of these bypasses eligibility or the budget |
| T171 | Writes echo nothing (§10.4.2): every write acknowledgement, including retries, carries identities, status and counts and no submitted content |
| T172 | Assembled-mode conformance (§10.4.1): on a qualified runtime, the hook runs once before each model call of a multi-call turn; UPMS content reaches that call, labeled, and is absent from the next call's input unless added again; extras stay within the allocation measured with the model's tokenizer; on a runtime without these, assembled mode is refused and tool-mediated mode applies |
| T173 | Context cost is measured (D2 1.8 §10.7): each evaluated task reports released reference units, UPMS calls and compactions beside its outcome, for the variant and its comparison |
````

### A.32.8 Slice 1a-core tests

Was:

````text
| Slice 1a-core / Gate 1a-core | **Evidence memory**, single user, Codex via MCP: capture, protected storage, language-tagged capture and original-language citation, scoped lexical and hybrid recall across pilot languages, coverage, checkpoints and coordination records under namespaced keys, release records as provenance, correction, suppression, redaction and explicit deletion with preview; personal scopes; overview projections of coordination records, checkpoints and controls, with read-time catch-up and pageable overlays | A1, A2, AC1, AC6, AC7, CO1, D1–D3, DL1 (preview and propagation), E1, F1, F3, F5, H1, ML1 storage, O1–O4, O6, OV1–OV2, OV3 exact parts, P1, R1, TE-01, TE-02 (candidate 5 set), TE-11, TE-12; T02, T03 part (a), T04, T10, T13, T14, T16 part (a), T17, T25 part (a), T36, T46, T55 single-author part, T56, T60, T62, T63, T64, T84 without erasure obligations, T97, T111, T112; recoverable payload and tombstone state; purge and restore evidence; matched recall and continuity evaluation, with coordination-record capture measured, not assumed |
````

Now:

````text
| Slice 1a-core / Gate 1a-core | **Evidence memory**, single user, Codex via MCP: capture, protected storage, language-tagged capture and original-language citation, scoped lexical and hybrid recall across pilot languages, coverage, checkpoints and coordination records under namespaced keys, release records as provenance, correction, suppression, redaction and explicit deletion with preview; personal scopes; overview projections of coordination records, checkpoints and controls, with read-time catch-up and pageable overlays | A1, A2, AC1, AC6, AC7, CO1, D1–D3, DL1 (preview and propagation), E1, F1, F3, F5, H1, ML1 storage, O1–O4, O6, OV1–OV2, OV3 exact parts, P1, R1, TE-01, TE-02 (candidate 5 set), TE-11, TE-12; T02, T03 part (a), T04, T10, T13, T14, T16 part (a), T17, T25 part (a), T36, T46, T55 single-author part, T56, T60, T62, T63, T64, T84 without erasure obligations, T97, T111, T112, T169 to T171, T173, and T172 for any runtime bound in assembled mode; recoverable payload and tombstone state; purge and restore evidence; matched recall and continuity evaluation, with coordination-record capture measured, not assumed |
````

### A.32.9 §18.2 D-121 to D-133

Was:

````text
| D-117 to D-120 | Cheap qualified discovery map; exact checks apart from assessments; deduplication within deletion units; larger workload deferred to D2 (`UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md`) | D1 F-43, F-54; D2 §13; annex R4, R10, R14 |
````

Now:

````text
| D-117 to D-120 | Cheap qualified discovery map; exact checks apart from assessments; deduplication within deletion units; larger workload deferred to D2 (`UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md`) | D1 F-43, F-54; D2 §13; annex R4, R10, R14 |
| D-121, D-122 | Pilot languages English and Chinese; evaluation values from calibration, frozen before qualification, decided on confidence bounds (`UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`) | §14.2; D2 §10.6 |
| D-123 to D-132 | Gate 0 answers: three inspection surfaces for Slice 1a-core; confirmation record; secondary node, OpenBao, encrypted 64 GiB allocation, lifecycle workload, default session grant, probe authorization, the context-rule route and qualification after calibration (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`, with erratum 1) | Profile; D4 specification |
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.8 |
````

### A.32.10 §18.3 SC-P6-01

Was:

````text
Revision 6.18 answers the SERIOUS CHALLENGE recorded with D-101 to D-116 (their record §3, as corrected by the D-117 to D-120 record §3): core 6.17 had no governed design for memory beyond its pilot envelope. The answer is the retrieval-and-scale annex with D1 1.20 §16 and D2 candidate 1.3; change histories A.28 and A.29 map it; A.29 to A.31 also map the repairs of the Codex reviews of 6.18 to 6.20. The repairs of earlier revisions are mapped in their change histories, indexed in A.27. Each repair is the author's and needs an independent check.
````

Now:

````text
Revision 6.18 answers the SERIOUS CHALLENGE recorded with D-101 to D-116 (their record §3, as corrected by the D-117 to D-120 record §3): core 6.17 had no governed design for memory beyond its pilot envelope. The answer is the retrieval-and-scale annex with D1 1.20 §16 and D2 candidate 1.3; change histories A.28 and A.29 map it; A.29 to A.31 also map the repairs of the Codex reviews of 6.18 to 6.20. The repairs of earlier revisions are mapped in their change histories, indexed in A.27. Each repair is the author's and needs an independent check.

Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65).
````

### A.32.11 Appendix B realized results

Was:

````text
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated.
````

Now:

````text
- **Realized results:** revision 6.22 relies on the Gate 0 probe results P-6 and P-11 (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`, `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md`), which the author ran; no other realized result. **Variants:** for the context rule, revision 1 of SC-P6-01 proposed a turn-scoped allocation (withdrawn after review), revision 2 a hook-bounded release (not adopted), and D-133 the mode split adopted here.
````
