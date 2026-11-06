# UPMS Pilot Profile Binding, Change History (Candidate 0.10 → 0.11)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137). Each replaced passage is quoted verbatim; applied in order to 0.10, the edits give 0.11 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_10.md` | `7c5bb780015f04f091fba95f2c82ef7c6f18d080b1f0268fd19066c901c54976` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` | `a1767ec5217e6844a0bab3c6830d565ad1d436fe19952320613eead201595f05` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-136 | Codex bound in tool-mediated mode with reuse off, the reference tokenizer and no push | §3.2 |
| D-137 | OMP recorded as an unqualified assembled-mode candidate | §3.2 |
| Editorial | Parents, companions, core version, §7 item 3 | Header, §2, §7 |

## Edits

### P.11.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.10
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.11
````

### P.11.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_10_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_11_Change_History.md`.
````

### P.11.3 Parents

Was:

````text
**Parents (accepted-current):** core 6.21 §§14, 16, 18.1 and its retrieval-and-scale annex R15, R17 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); D2 1.7 (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); owner decisions D-121 and D-122 (`UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`).
````

Now:

````text
**Parents (accepted-current):** core 6.25 §§10.4, 14, 16, 18.1 with the retrieval-and-scale annex of 6.21, R15 and R17, and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); owner decisions D-121 to D-137.
````

### P.11.4 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` (probe results) and `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` (SC-P6-01, from P-6).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.11.5 §2 core version

Was:

````text
The pilot parameters of core 6.21 §14.2 and annex R15 apply **unchanged**.
````

Now:

````text
The pilot parameters of core 6.25 §14.2 and annex R15 apply **unchanged**.
````

### P.11.6 Model row: tool-mediated mode (D-136)

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). **P-6 found neither:** the model's tokenizer is not public, Codex reports no remaining input and offers no per-input reservation, so under D4 §10.10 **no agent-facing read** is available with Codex 0.166.0. Under D-131 this is routed to D3 as SC-P6-01 (sustained by the Codex review of package 1.7); its revision 2 proposes a hook-bounded release rule, pending a hook probe, which would change this row only once ratified | Per run; blocked by SC-P6-01 |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). **Context mode: tool-mediated** (core 6.25 §10.4.2, §14.1; D-133, D-134): P-6 found that Codex 0.166.0 gives an MCP server no remaining input and no per-input reservation, so UPMS bounds each response's content and the content released per task, always sends a control envelope of at most 256 reference tokens, and claims nothing about the model's context (D4 §10.10). **Reference reuse: off**, since Codex's interface cannot show that a released span is still available to the agent (core §10.4.2 item 3). **Sizes:** reference tokens, `o200k_base` through `tiktoken` 0.14.0 pinned with its encoding hash (D2 1.11 §2; D4 §22); the model's tokenizer is not used. **No session-start push** through MCP | Bound (D-136) |
````

### P.11.7 Assembled-mode candidate row (D-137)

Was:

````text
| Integration | Codex CLI with UPMS as a stdio MCP server (core §14.1: "a local or self-hosted Codex integration using supported MCP interfaces") | Core |
````

Now:

````text
| Integration | Codex CLI with UPMS as a stdio MCP server (core §14.1: "a local or self-hosted Codex integration using supported MCP interfaces") | Core |
| Assembled-mode candidate | The OMP harness (omp 18.0.11) with open-weight models is an **unqualified** candidate for assembled mode (P-11; core §14.1; D-137); its qualification (complete pre-send accounting, message-level non-persistence, retries and compaction) follows once Slice 1a-core runs on Codex. It is a test runtime, not a pilot integration | Candidate (D-137) |
````

### P.11.8 §7 item 3

Was:

````text
3. **SC-P6-01** (P-6), sustained: the context-allocation rule of core §10.4 and §14.2 cannot be realized through Codex 0.166.0's MCP interface. Revision 2 proposes a hook-bounded release rule; the next evidence is a hook probe, which needs the owner to trust the probe hooks (`/hooks`) or allow `--dangerously-bypass-hook-trust` for one run. D3, with D2, must then revise the rule, with review and ratification, before any agent-facing read is available.
````

Now:

````text
3. **SC-P6-01** (P-6) is answered for authority by the ratified core 6.25 and D2 1.11 (tool-mediated mode for Codex); its operational closure needs D4 0.10 and evidence 1.7 reviewed and their cases run (I-6, CM-1 to CM-7).
````
