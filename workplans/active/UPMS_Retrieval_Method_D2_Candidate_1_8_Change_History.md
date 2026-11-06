# UPMS Retrieval Method, Change History (D2 Candidate 1.7 → 1.8)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.8 applies owner decision D-133 for core 6.22. Each replaced passage is quoted verbatim; applied in order to 1.7, the edits give 1.8 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Retrieval_Method_D2_Candidate_1_8.md` | `9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-133 (b) | Reference tokens as the returned-context unit where the model tokenizer is unavailable; per-response limits in tool-mediated mode; no share of a model input | §2, §7.3 |
| D-133 (c) | Context cost per task measured and reported with outcomes; claims of saving only from measurement; `x_max` after calibration | §2, §10.3, §10.7 |
| Editorial | Status, parents, hand-off, open question 5, Appendix A | Header, §0.1, §14, Appendix A |

## Edits

### D.18.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.7
````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.8
````

### D.18.2 Kind

Was:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.7. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repairs SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`).
````

Now:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.8. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`).
````

### D.18.3 Date

Was:

````text
**Date:** 5 November 2026
````

Now:

````text
**Date:** 6 November 2026
````

### D.18.4 Status

Was:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.3. Not accepted, not ratified; D2 1.3 governs until this revision is reviewed and ratified. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

Now:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.22, which it serves. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

### D.18.5 Author

Was:

````text
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, at the product owner's request "Start drafting" (5 November 2026); revision 1.1 under the owner's delegation of the revise-and-review cycle; revision 1.4 after the owner's answer "Go ahead" to the evaluation plan recorded as D-122; revisions 1.5 to 1.7 under the owner's delegation of the revise-and-review cycle. No subagents were used.
````

Now:

````text
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, at the product owner's request "Start drafting" (5 November 2026); revision 1.1 under the owner's delegation of the revise-and-review cycle; revision 1.4 after the owner's answer "Go ahead" to the evaluation plan recorded as D-122; revisions 1.5 to 1.7 under the owner's delegation of the revise-and-review cycle; revision 1.8 after the owner's answer "Yes, draft it" recorded as D-133. No subagents were used.
````

### D.18.6 parents: core 6.22, D-133

Was:

````text
| Core 6.21 with the retrieval-and-scale annex | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md`, `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | Accepted-current D3 consumer: realizes the structures and records this method assumes (§14) |
````

Now:

````text
| Core 6.21 with the retrieval-and-scale annex | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md`, `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | Accepted-current D3 consumer: realizes the structures and records this method assumes (§14) |
| Core candidate 6.22 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_22.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.8: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
````

### D.18.7 C unit; context-cost quantities

Was:

````text
| `C(π)` | Returned context: tokens of the rendered result handed to the consumer | tokens |
````

Now:

````text
| `C(π)` | Returned context: the size of the rendered result handed to the consumer, in model tokens where the mode measures them (assembled mode), otherwise in reference tokens (below) | tokens or reference tokens |
| `X(τ)`, `n_call(τ)`, `n_comp(τ)` | Context cost of a task `τ`: the returned context UPMS released to the session during the task, summed; the number of UPMS calls; the compactions the runtime reported during it (§10.7) | reference tokens; counts |
````

### D.18.8 reference-token unit

Was:

````text
Every reported rate states its denominator, its reference set and the versions it was measured at.
````

Now:

````text
Every reported rate states its denominator, its reference set and the versions it was measured at.

**Reference tokens** (D-133). Where the runtime's model tokenizer is not available to UPMS, returned context is counted in reference tokens: the token count of the rendered result under a public byte-level BPE tokenizer that the profile pins by name, library version and encoding-file hash (proposed: `o200k_base`). A reference token is a unit of size chosen to treat languages more evenly than bytes do; it is **not** a claim about the model's tokens, and no guarantee states model tokens from it. Where a runtime reports measured model tokens, the ratio of model tokens to reference tokens is reported per language as information, never used as a bound.
````

### D.18.9 §7.3 decision-basis returned context

Was:

````text
| Decision basis | 2 s; with deep retrieval, its budget (proposed 10 s) | 50,000 tokens (plus fidelity checks of every interpretation relied on); with deep retrieval, its budget | within the allocation; with deep retrieval, its budget | complete execution over the stated population, or the gap stated in the answer |
````

Now:

````text
| Decision basis | 2 s; with deep retrieval, its budget (proposed 10 s) | 50,000 tokens (plus fidelity checks of every interpretation relied on); with deep retrieval, its budget | within the allocation (assembled mode) or the task budget's returned-context component (tool-mediated mode); with deep retrieval, its budget | complete execution over the stated population, or the gap stated in the answer |
````

### D.18.10 §7.3 tool-mediated note

Was:

````text
### 7.4 Runtime caps
````

Now:

````text
**In tool-mediated mode** (core 6.22 §10.4.2) a returned-context limit applies to each response, in reference tokens; the agent may ask for less in the call; the task budget's returned-context component bounds what UPMS releases over a task. No limit is derived from, or converted into, a share of a model input.

### 7.4 Runtime caps
````

### D.18.11 §10.3 context cost requirement

Was:

````text
A variant is acceptable only if, for every consequence class and workload family it is qualified for, every requirement of that class holds as decided in §10.6, and, componentwise, the 95th percentiles of measured elapsed engine time and of internal tokens are within the effective engine cap and the internal-token limit, returned context is always within its limit, and the share of budget-limited stops is at most `b_max`.
````

Now:

````text
A variant is acceptable only if, for every consequence class and workload family it is qualified for, every requirement of that class holds as decided in §10.6, and, componentwise, the 95th percentiles of measured elapsed engine time and of internal tokens are within the effective engine cap and the internal-token limit, returned context is always within its limit, and the share of budget-limited stops is at most `b_max`; and its context cost (§10.7) is reported for every evaluated task, and is within `x_max` where the owner has set one.
````

### D.18.12 §10.3 x_max placeholder

Was:

````text
**Proposed starting values for the owner to set after calibration and before qualification** (D-120, D-122; §10.6): `ε_db` = 1%,
````

Now:

````text
**Proposed starting values for the owner to set after calibration and before qualification** (D-120, D-122; §10.6): `x_max` none until calibration shows the cost distribution (§10.7); `ε_db` = 1%,
````

### D.18.13 §10.7 context cost

Was:

````text
---

## 11. Footprint and rebuild estimates
````

Now:

````text
### 10.7 Context cost (D-133)

**What is measured.** For every evaluated task `τ`: `X(τ)`, the sum of the returned context of every UPMS result released to the session from the task's first call to its end, in reference tokens (and in model tokens where the mode measures them); `n_call(τ)`; and `n_comp(τ)`, the compactions the runtime reported during the task, or `unknown` where it reports none. `X` counts **release, not consumption** (core §8.2): a result the agent's code repeats or discards counts once.

**How it is reported.** Per consequence class, workload family and language: the median and 95th percentile of `X`, of `n_call` and of `n_comp`, beside the task's indicators (§10.2), for the variant and for its comparison condition (core §15.2), under the same task budget. A variant that settles a task with less context is better only at equal or better outcomes; `X` never offsets a confident error or an unjustified abstention, so it does not enter `U` (§10.3).

**What may be claimed.** A claim that a variant saves context or reduces compaction is made only from `X` and `n_comp` measured on the same tasks as its outcomes, with the comparison condition, and only for the runtime and mode measured. Before calibration no ceiling is set; afterwards the owner may set `x_max`, the 95th-percentile ceiling a variant must meet (§10.3).

---

## 11. Footprint and rebuild estimates
````

### D.18.14 §14 hand-off

Was:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12.
````

Now:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.22's modes, the reference unit, per-response limits in tool-mediated mode, release sizes recorded per result, and task-level accounting for §10.7.
````

### D.18.15 open question 5

Was:

````text
4. Whether the qualification sizes of §10.6 at the limits the owner sets are affordable to generate and to audit.
````

Now:

````text
4. Whether the qualification sizes of §10.6 at the limits the owner sets are affordable to generate and to audit.
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.22 §14.1, P-11).
````

### D.18.16 Appendix A realized results

Was:

````text
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated. Every number marked initial default or proposed is a placeholder for measurement or the owner's setting.
````

Now:

````text
- **Realized results:** none produced or run by this text; revision 1.8 relies on Gate 0 probes P-6 and P-11 (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`, `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md`) for what runtimes expose. **Variants:** none evaluated. Every number marked initial default or proposed is a placeholder for measurement or the owner's setting.
````
