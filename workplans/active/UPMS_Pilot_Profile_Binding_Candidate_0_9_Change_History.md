# UPMS Pilot Profile Binding, Change History (Candidate 0.8 → 0.9)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.8, the edits give 0.9 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_8.md` | `c7ad614bbd95be4852bd008ea8dd6ef9bb06a1c6910c1aa1f1ec09595fd1c295` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_9.md` | `dc214a98a4b13292ecdb86374141c3fa7853318676f126d27f4354c7d044ff03` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-59 | Capture-path coverage claims withdrawn; the adapter check and its limits stated | §3.2 |
| F-G0-60 to F-G0-62 | §6 verdicts follow the corrected probe record: only P-7 met in full; P-1, P-4, P-5 and P-9 supported in part | §6 |
| F-G0-63 | KMS recorded as OpenBao; D-130's condition quoted and its reading put to the owner | §3.6, §6, §7 |
| SC-P6-01 | Sustained; revision 2 and the hook probe referenced | §3.2, §7 |

## Edits

### P.9.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.8
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.9
````

### P.9.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_8_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_9_Change_History.md`.
````

### P.9.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06.md` (probe results) and `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06.md` (SC-P6-01, from P-6).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md` (probe results) and `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` (SC-P6-01, from P-6).
````

### P.9.4 Model row

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). **P-6 found neither:** the model's tokenizer is not public, Codex reports no remaining input and offers no per-input reservation, so under D4 §10.10 **no agent-facing read** is available with Codex 0.166.0. Under D-131 this is routed to D3 as SC-P6-01, whose recommended turn-scoped rule would change this row once ratified | Per run; blocked by SC-P6-01 |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). **P-6 found neither:** the model's tokenizer is not public, Codex reports no remaining input and offers no per-input reservation, so under D4 §10.10 **no agent-facing read** is available with Codex 0.166.0. Under D-131 this is routed to D3 as SC-P6-01 (sustained by the Codex review of package 1.7); its revision 2 proposes a hook-bounded release rule, pending a hook probe, which would change this row only once ratified | Per run; blocked by SC-P6-01 |
````

### P.9.5 Capture path (F-G0-59)

Was:

````text
| Capture path | **Decided (D-129):** chosen after P-5, which has run. Coverage of each option: (a) **MCP-only** captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap, since an MCP server never receives user turns; (b) **MCP plus a session-log capture adapter** reads Codex's local session records, which hold every turn with its speaker and tag each content item's provenance (`user`, `tool`, `harness`, …), so the owner's typed text is captured as class R and the agent's output as class M (core §7.1), while input mode (typed, pasted or dictated) is not available. The record format is internal to Codex, so the adapter is pinned to the Codex build, and it captures only sessions whose working directory is under a configured project root, since the records cover all of the owner's Codex work. Option (b) is needed for the annex's "captured turns" (R7.2 case 2). The author recommends (b) | **OWNER** chooses (a) or (b) |
````

Now:

````text
| Capture path | **Decided (D-129):** chosen after P-5, which has run. Coverage of each option: (a) **MCP-only** captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap, since an MCP server never receives user turns; (b) **MCP plus a session-log capture adapter** reads Codex's local session records, which have speaker roles and a per-content-item provenance field (`user`, `tool`, `harness`, …) from which the owner's typed text could be captured as class R and the agent's output as class M (core §7.1); a candidate rule captured the known prompts of three synthetic sessions exactly, but **its coverage is not established** (compaction, mixed-content messages, missing records, project filtering, fork replication and other builds are untested), and input mode (typed, pasted or dictated) is not available. The record format is internal to Codex, so the adapter is pinned to the Codex build, and it captures only sessions whose working directory is under a configured project root, since the records cover all of the owner's Codex work. Option (b) is needed for the annex's "captured turns" (R7.2 case 2). The author recommends (b) | **OWNER** chooses (a) or (b) |
````

### P.9.6 KMS (F-G0-63)

Was:

````text
| KMS | **Decided (D-126): option (a)**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **OWNER** names where the unseal material and recovery credentials are kept; blocks Gate 0 and P-8 |
````

Now:

````text
| KMS | **Decided (D-126): option (a) with OpenBao** (erratum 1: Vault or another product only as a D4 substitution with its own evidence), from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **OWNER** names where the unseal material and recovery credentials are kept; blocks Gate 0 and P-8 |
````

### P.9.7 §6 status (F-G0-59 to F-G0-62)

Was:

````text
Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. The owner authorized all ten probes (D-130). **P-1, P-4, P-5, P-6, P-7 and P-9 ran on 6 November 2026** on synthetic data (results in `UPMS_Gate0_Probe_Results_2026-11-06.md`): P-1, P-5 and P-7 met their conditions (P-1 without D4 migrations, which do not yet exist); P-4 met them for start, resume, fork and separate sessions, with compaction and `_meta` protection open; P-9 met them on a proxy segment; **P-6 did not**, which SC-P6-01 routes to D3. **P-2, P-3, P-8 and P-10 have not run**: they need the secondary node and the KMS made concrete (D-125, D-126). No probe touches the owner's memory content; P-5 reads the structure, not the content, of Codex's session records.
````

Now:

````text
Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. The owner authorized all ten probes with the condition "once questions 3 to 5 are answered" (D-130; erratum 1: running the probes that need neither the secondary node nor the KMS first is the author's interpretation, which the owner is asked to confirm). **P-1, P-4, P-5, P-6, P-7 and P-9 ran on 6 November 2026** on synthetic data (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`). **Met in full:** P-7. **Supported in part:** P-1 (acknowledged commits survive postmaster kills; no migrations, quota or power-loss evidence), P-4 (start, resume, fork and separate sessions; compaction and `_meta` protection open), P-5 (format discovery and one small adapter check; coverage not established) and P-9 (proxy timing only; purge debt and real segment size unmeasured). **Not met:** P-6, sustained as SC-P6-01. **Not run:** P-2, P-3, P-8 and P-10, which need the secondary node and the KMS made concrete (D-125, D-126). No probe touches the owner's memory content; P-5 reads the structure of Codex's session records and the content only of the author's synthetic probe sessions.
````

### P.9.8 §7 item 3

Was:

````text
3. **SC-P6-01** (P-6): the context-allocation rule of core §10.4 and §14.2 cannot be realized with Codex 0.166.0; D3, with D2, must revise it before any agent-facing read is available.
````

Now:

````text
3. **SC-P6-01** (P-6), sustained: the context-allocation rule of core §10.4 and §14.2 cannot be realized through Codex 0.166.0's MCP interface. Revision 2 proposes a hook-bounded release rule; the next evidence is a hook probe, which needs the owner to trust the probe hooks (`/hooks`) or allow `--dangerously-bypass-hook-trust` for one run. D3, with D2, must then revise the rule, with review and ratification, before any agent-facing read is available.
````

### P.9.9 §7 item 5

Was:

````text
4. The P-4 residuals: whether compaction keeps the session key, and whether the agent's code cell can set `_meta`.
````

Now:

````text
4. The P-4 residuals: whether compaction keeps the session key, and whether the agent's code cell can set `_meta`.
5. Whether the owner confirms the author's interpretation of D-130 (erratum 1).
````
