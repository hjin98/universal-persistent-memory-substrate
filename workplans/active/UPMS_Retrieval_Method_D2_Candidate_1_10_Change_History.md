# UPMS Retrieval Method, Change History (D2 Candidate 1.9 → 1.10)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.10 repairs SC-D219-01 of the Codex review of core 6.23 and D2 1.9 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS), with SC623-01's content-only reading. Each replaced passage is quoted verbatim; applied in order to 1.9, the edits give 1.10 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_9.md` | `9f993ee4b327899b696a27536c44af14ebed0ce0c3c0be3f9a814b7594f5de12` |
| `UPMS_Retrieval_Method_D2_Candidate_1_10.md` | `0f1bb05895879dd61f9920852b6c6dc30724a759780faeee8c2f34150d7a74c0` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-D219-01 | `C` is content; `E` the control envelope; limits, estimates, admission, cuts, `k*` and the §10.3 requirement concern `C`; `E` only enters `X` | §2, §7.3 |
| SC623-01 | The task budget's component bounds content released, not total release | §7.3 |
| Editorial | Core 6.24 cited | Header, §0.1, §10.7, §14 |

## Edits

### D.110.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.9
````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.10
````

### D.110.2 Kind

Was:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.9. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`); revision 1.9 repairs SC-D218-01 and F-D218-01 of the Codex review of core 6.22 and D2 1.8 (`UPMS_Candidate_6_22_Independent_Review.md`): the context-cost ceiling becomes an exceedance-rate requirement in the qualification lineage, and the cost envelope counts session-start pushes and reports setup and unknown compactions (`UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md`).
````

Now:

````text
**Kind:** Numerical method family (D2), first candidate, revision 1.10. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`); revision 1.9 repairs SC-D218-01 and F-D218-01 of the Codex review of core 6.22 and D2 1.8 (`UPMS_Candidate_6_22_Independent_Review.md`): the context-cost ceiling becomes an exceedance-rate requirement in the qualification lineage, and the cost envelope counts session-start pushes and reports setup and unknown compactions (`UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md`); revision 1.10 repairs SC-D219-01 of the Codex review of core 6.23 and D2 1.9 (`UPMS_Candidate_6_23_Independent_Review.md`): `C` is the content of a result, the control envelope `E` is a separate quantity, and every limit, estimate, cut and witness is stated against one of them (`UPMS_Retrieval_Method_D2_Candidate_1_10_Change_History.md`).
````

### D.110.3 Status

Was:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.23, which it serves. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

Now:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.24, which it serves. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
````

### D.110.4 parents: core 6.24

Was:

````text
| Core candidate 6.23 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_23.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.9: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
````

Now:

````text
| Core candidate 6.24 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_24.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.10: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
````

### D.110.5 C as content; E defined (SC-D219-01)

Was:

````text
| `C(π)` | Returned context: the size of the rendered result handed to the consumer, in model tokens where the mode measures them (assembled mode), otherwise in reference tokens (below) | tokens or reference tokens |
````

Now:

````text
| `C(π)` | Returned **content**: the size of the memory text in the rendered result handed to the consumer (excerpts, renderings, evidence, previews, key offers, result records), in model tokens where the mode measures them (assembled mode), otherwise in reference tokens (below) | tokens or reference tokens |
| `E(π)` | **Control envelope**: the size of the rest of the rendered result in tool-mediated mode (status, error codes, identities, counts and coverage, cut statements, continuations, next-call hints), which carries no memory text (core 6.24 §10.4.2 item 2); in assembled mode `E = 0` and everything UPMS adds is `C` | reference tokens |
````

### D.110.6 X as C + E

Was:

````text
| `X(τ)`, `n_call(τ)`, `n_comp(τ)`, `S(σ)` | Context cost of a task `τ`: the returned context UPMS released for it (content and control envelopes, and an attributed session-start push), summed; the number of UPMS calls; the compactions the runtime reported during it, or `unknown`; and the setup cost of a session `σ`, the size of UPMS's tool definitions and usage procedure (§10.7) | reference tokens; counts |
````

Now:

````text
| `X(τ)`, `n_call(τ)`, `n_comp(τ)`, `S(σ)` | Context cost of a task `τ`: everything UPMS released for it, `C + E` over its results plus an attributed session-start push, summed; the number of UPMS calls; the compactions the runtime reported during it, or `unknown`; and the setup cost of a session `σ`, the size of UPMS's tool definitions and usage procedure (§10.7) | reference tokens; counts |
````

### D.110.7 §7.3 quantity uses (SC-D219-01, SC623-01)

Was:

````text
**In tool-mediated mode** (core 6.23 §10.4.2) a returned-context limit applies to each response's content, in reference tokens; the control envelope is bounded separately by the profile; the agent may ask for less in the call; the task budget's returned-context component bounds what UPMS releases over a task. No limit is derived from, or converted into, a share of a model input.
````

Now:

````text
**Which quantity each rule constrains.** Every returned-context limit (class, agent-requested and the task budget's component), the estimate and admission of §7.2, the runtime cut of §7.4, the reachability witness `k*` of §10.1 to §10.2 and the requirement of §10.3 that returned context is within its limit all concern `C`. `E` is bounded per response by the profile (core 6.24 §14.2) and enters only the release accounting `X` (§10.7). **In tool-mediated mode** (core 6.24 §10.4.2) the limits apply per response, in reference tokens; the agent may ask for less in the call; the task budget's component bounds the content UPMS releases over a task, not total release, since envelopes are additional. No limit is derived from, or converted into, a share of a model input.
````

### D.110.8 §14 hand-off

Was:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.23's modes, the reference unit, per-response content limits and the control envelope in tool-mediated mode, release sizes recorded per result and per push, task-level accounting and setup cost for §10.7.
````

Now:

````text
**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.24's modes, the reference unit, `C` and `E` measured separately for every result, per-response content limits and the bounded control envelope in tool-mediated mode, release sizes recorded per result and per push, task-level accounting and setup cost for §10.7.
````

### D.110.9 open question 5

Was:

````text
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.23 §14.1, P-11).
````

Now:

````text
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.24 §14.1, P-11).
````

### D.110.10 §10.7 core reference

Was:

````text
plus any session-start push (core 6.23 §10.4.2 item 6) attributed to the session's first task;
````

Now:

````text
plus any session-start push (core 6.24 §10.4.2 item 6) attributed to the session's first task;
````
