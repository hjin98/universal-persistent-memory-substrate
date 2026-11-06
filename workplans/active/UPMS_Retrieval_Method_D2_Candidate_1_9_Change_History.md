# UPMS Retrieval Method, Change History (D2 Candidate 1.8 → 1.9)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.9 repairs SC-D218-01 and F-D218-01 of the Codex review of core 6.22 and D2 1.8 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 1.8, the edits give 1.9 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_8.md` | `9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1` |
| `UPMS_Retrieval_Method_D2_Candidate_1_9.md` | `9f993ee4b327899b696a27536c44af14ebed0ce0c3c0be3f9a814b7594f5de12` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-D218-01 | `x_max` is a per-task ceiling; the requirement is the exceedance rate `p_x ≤ q_x`, declared, counted per independent episode and decided at `α_s` in the §10.6 lineage | §10.3, §10.7 |
| F-D218-01 | `X` includes control envelopes and an attributed session-start push; setup cost `S` reported separately; unknown compactions never zero; claims need both conditions measured | §2, §10.7 |
| Review question 3 | Decision-basis responses capped at 8,000 reference tokens each in tool-mediated mode, further pages from the task budget (proposed) | §7.3 |
| Editorial | Core 6.23 named as consumer | Header, §0.1, §7.3, §14 |

## Edits

### D.19.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.8
````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.9
````

### D.19.2 Kind

Was:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.8. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`).
````

Now:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.9. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`); revision 1.9 repairs SC-D218-01 and F-D218-01 of the Codex review of core 6.22 and D2 1.8 (`UPMS_Candidate_6_22_Independent_Review.md`): the context-cost ceiling becomes an exceedance-rate requirement in the qualification lineage, and the cost envelope counts session-start pushes and reports setup and unknown compactions (`UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md`).
````

### D.19.3 Status

Was:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.22, which it serves. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

Now:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.23, which it serves. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

### D.19.4 parents: core 6.23

Was:

````text
| Core candidate 6.22 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_22.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.8: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
````

Now:

````text
| Core candidate 6.23 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_23.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.9: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
````

### D.19.5 X, S definitions (F-D218-01)

Was:

````text
| `X(τ)`, `n_call(τ)`, `n_comp(τ)` | Context cost of a task `τ`: the returned context UPMS released to the session during the task, summed; the number of UPMS calls; the compactions the runtime reported during it (§10.7) | reference tokens; counts |
````

Now:

````text
| `X(τ)`, `n_call(τ)`, `n_comp(τ)`, `S(σ)` | Context cost of a task `τ`: the returned context UPMS released for it (content and control envelopes, and an attributed session-start push), summed; the number of UPMS calls; the compactions the runtime reported during it, or `unknown`; and the setup cost of a session `σ`, the size of UPMS's tool definitions and usage procedure (§10.7) | reference tokens; counts |
````

### D.19.6 §7.3 decision-basis per-response cap

Was:

````text
| Decision basis | 2 s; with deep retrieval, its budget (proposed 10 s) | 50,000 tokens (plus fidelity checks of every interpretation relied on); with deep retrieval, its budget | within the allocation (assembled mode) or the task budget's returned-context component (tool-mediated mode); with deep retrieval, its budget | complete execution over the stated population, or the gap stated in the answer |
````

Now:

````text
| Decision basis | 2 s; with deep retrieval, its budget (proposed 10 s) | 50,000 tokens (plus fidelity checks of every interpretation relied on); with deep retrieval, its budget | within the allocation (assembled mode); in tool-mediated mode ≤ 8,000 reference tokens per response, with further pages drawn from the task budget's returned-context component; with deep retrieval, its budget | complete execution over the stated population, or the gap stated in the answer |
````

### D.19.7 §7.3 tool-mediated note

Was:

````text
**In tool-mediated mode** (core 6.22 §10.4.2) a returned-context limit applies to each response, in reference tokens; the agent may ask for less in the call; the task budget's returned-context component bounds what UPMS releases over a task. No limit is derived from, or converted into, a share of a model input.
````

Now:

````text
**In tool-mediated mode** (core 6.23 §10.4.2) a returned-context limit applies to each response's content, in reference tokens; the control envelope is bounded separately by the profile; the agent may ask for less in the call; the task budget's returned-context component bounds what UPMS releases over a task. No limit is derived from, or converted into, a share of a model input.
````

### D.19.8 §10.3 exceedance requirement (SC-D218-01)

Was:

````text
A variant is acceptable only if, for every consequence class and workload family it is qualified for, every requirement of that class holds as decided in §10.6, and, componentwise, the 95th percentiles of measured elapsed engine time and of internal tokens are within the effective engine cap and the internal-token limit, returned context is always within its limit, and the share of budget-limited stops is at most `b_max`; and its context cost (§10.7) is reported for every evaluated task, and is within `x_max` where the owner has set one.
````

Now:

````text
A variant is acceptable only if, for every consequence class and workload family it is qualified for, every requirement of that class holds as decided in §10.6, and, componentwise, the 95th percentiles of measured elapsed engine time and of internal tokens are within the effective engine cap and the internal-token limit, returned context is always within its limit, and the share of budget-limited stops is at most `b_max`; and its context cost (§10.7) is reported for every evaluated task; where the owner has set a per-task ceiling `x_max`, the **exceedance rate** `p_x`, the share of tasks with `X(τ) > x_max`, is at most `q_x`, decided like every rate of this section (§10.6).
````

### D.19.9 §10.3 q_x placeholder

Was:

````text
`x_max` none until calibration shows the cost distribution (§10.7);
````

Now:

````text
`x_max` none until calibration shows the cost distribution (§10.7), and `q_x` = 5% once it is set;
````

### D.19.10 §10.7 rewritten (SC-D218-01, F-D218-01)

Was:

````text
### 10.7 Context cost (D-133)

**What is measured.** For every evaluated task `τ`: `X(τ)`, the sum of the returned context of every UPMS result released to the session from the task's first call to its end, in reference tokens (and in model tokens where the mode measures them); `n_call(τ)`; and `n_comp(τ)`, the compactions the runtime reported during the task, or `unknown` where it reports none. `X` counts **release, not consumption** (core §8.2): a result the agent's code repeats or discards counts once.

**How it is reported.** Per consequence class, workload family and language: the median and 95th percentile of `X`, of `n_call` and of `n_comp`, beside the task's indicators (§10.2), for the variant and for its comparison condition (core §15.2), under the same task budget. A variant that settles a task with less context is better only at equal or better outcomes; `X` never offsets a confident error or an unjustified abstention, so it does not enter `U` (§10.3).

**What may be claimed.** A claim that a variant saves context or reduces compaction is made only from `X` and `n_comp` measured on the same tasks as its outcomes, with the comparison condition, and only for the runtime and mode measured. Before calibration no ceiling is set; afterwards the owner may set `x_max`, the 95th-percentile ceiling a variant must meet (§10.3).


````

Now:

````text
### 10.7 Context cost (D-133)

**What is measured.** For every evaluated task `τ`: `X(τ)`, the sum, in reference tokens (and in model tokens where the mode measures them), of everything UPMS released for the task: the content and control envelope of every result from the task's first UPMS call to its end, plus any session-start push (core 6.23 §10.4.2 item 6) attributed to the session's first task; `n_call(τ)`; and `n_comp(τ)`, the compactions the runtime reported during the task. Where the runtime has no channel that reports compactions, `n_comp(τ)` is `unknown`, which is never counted as zero. For every session `σ`, `S(σ)`, the size of UPMS's tool definitions and usage procedure, is reported once as **setup cost**, separately from `X`. `X` counts **release, not consumption** (core §8.2): a result the agent's code repeats or discards counts once, and nothing here measures what entered the model's input.

**How it is reported.** Per consequence class, workload family and language: the median and 95th percentile of `X` and of `n_call`; `n_comp` over the tasks where it is known, with the number of tasks where it is unknown; and `S` per condition; beside the task's indicators (§10.2), for the variant and for its comparison condition (core §15.2), under the same task budget. A variant that settles a task with less context is better only at equal or better outcomes; `X` never offsets a confident error or an unjustified abstention, so it does not enter `U` (§10.3).

**As an acceptance requirement.** Once the owner sets `x_max`, the exceedance rate `p_x` of §10.3 is a rate like the others: the qualification plan declares it for the classes and workload families it applies to, counts one task per class per independent episode, and decides it by the one-sided upper bound at the attempt's level `α_s` in the single lineage of §10.6. It is a per-task ceiling with a bounded exceedance share, not a statement about an observed percentile.

**What may be claimed.** A claim that a variant releases less memory text or causes fewer compactions is made only from `X`, `S` and `n_comp` measured on the same tasks as its outcomes, with the comparison condition and with setup differences stated, and only for the runtime and mode measured. A compaction claim needs `n_comp` known for both conditions. No claim about the model's context or attention is made from `X`, which measures release.


````

### D.19.11 §14 hand-off

Was:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.22's modes, the reference unit, per-response limits in tool-mediated mode, release sizes recorded per result, and task-level accounting for §10.7.
````

Now:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.23's modes, the reference unit, per-response content limits and the control envelope in tool-mediated mode, release sizes recorded per result and per push, task-level accounting and setup cost for §10.7.
````

### D.19.12 open question 5

Was:

````text
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.22 §14.1, P-11).
````

Now:

````text
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.23 §14.1, P-11).
````
