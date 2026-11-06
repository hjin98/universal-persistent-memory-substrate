# UPMS Pilot Profile Binding, Change History (Candidate 0.13 → 0.14)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.14 records D-139 to D-142 and the editorial notes of the package 1.11 review. Each replaced passage is quoted verbatim; applied in order to 0.13, the edits give 0.14 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_13.md` | `76905a496aea5fa19d18f30a51618f1348e0429158f8978e7f3d3fc5eba9328a` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_14.md` | `8588af1099967035bc39528b89623b6459b530f6cd0112927911ee5fde998b86` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-139 | OpenBao recovery material offline, off both nodes | §3.6 |
| D-140 | LUKS2 volume; swap encrypted or off; the unencrypted `/swapfile` noted | §3.1 |
| D-141 | MCP-only capture at the start; the adapter qualified in parallel | §3.2 |
| D-142 | D-130's reading confirmed; §7 item 5 removed | §7 |
| Package 1.11 review notes | §6 states P-6's historical failure apart from the accepted replacement; §7 item 3 names D4 0.12 and evidence 1.9 | §6, §7 |

## Edits

### P.14.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.13
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.14
````

### P.14.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 only names its current companions. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_13_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 records D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_14_Change_History.md`.
````

### P.14.3 encryption (D-140)

Was:

````text
The author proposes a dedicated 64 GiB LUKS2 volume mounted as the UPMS data directory, which meets §3.4 and D-127 together; swap and temporary files remain a residual for the owner.
````

Now:

````text
**Decided (D-140):** a dedicated 64 GiB LUKS2 volume mounted as the UPMS data directory, which meets §3.4 and D-127 together, with UPMS's temporary files kept on it; swap encrypted or disabled. The host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused), which must be encrypted, for example with a random key each boot, or switched off first.
````

### P.14.4 capture path (D-141)

Was:

````text
| Capture path | **Decided (D-129):** chosen after P-5, which has run. Coverage of each option: (a) **MCP-only** captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap, since an MCP server never receives user turns; (b) **MCP plus a session-log capture adapter** reads Codex's local session records, which have speaker roles and a per-content-item provenance field (`user`, `tool`, `harness`, …) from which the owner's typed text could be captured as class R and the agent's output as class M (core §7.1); a candidate rule captured the known prompts of three synthetic sessions exactly, but **its coverage is not established** (compaction, mixed-content messages, missing records, project filtering, fork replication and other builds are untested), and input mode (typed, pasted or dictated) is not available. The record format is internal to Codex, so the adapter is pinned to the Codex build, and it captures only sessions whose working directory is under a configured project root, since the records cover all of the owner's Codex work. Option (b) is needed for the annex's "captured turns" (R7.2 case 2). The author recommends (b) | **OWNER** chooses (a) or (b) |
````

Now:

````text
| Capture path | **Decided (D-129):** chosen after P-5, which has run. Coverage of each option: (a) **MCP-only** captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap, since an MCP server never receives user turns; (b) **MCP plus a session-log capture adapter** reads Codex's local session records, which have speaker roles and a per-content-item provenance field (`user`, `tool`, `harness`, …) from which the owner's typed text could be captured as class R and the agent's output as class M (core §7.1); a candidate rule captured the known prompts of three synthetic sessions exactly, but **its coverage is not established** (compaction, mixed-content messages, missing records, project filtering, fork replication and other builds are untested), and input mode (typed, pasted or dictated) is not available. The record format is internal to Codex, so the adapter is pinned to the Codex build, and it captures only sessions whose working directory is under a configured project root, since the records cover all of the owner's Codex work. Option (b) is needed for the annex's "captured turns" (R7.2 case 2). The author recommended (b) | **Decided (D-141):** (a) MCP-only at the start; (b) is qualified in parallel and enabled only by a later profile revision once its coverage is shown |
````

### P.14.5 KMS recovery (D-139)

Was:

````text
| KMS | **Decided (D-126): option (a) with OpenBao** (erratum 1: Vault or another product only as a D4 substitution with its own evidence), from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **OWNER** names where the unseal material and recovery credentials are kept; blocks Gate 0 and P-8 |
````

Now:

````text
| KMS | **Decided (D-126): option (a) with OpenBao** (erratum 1: Vault or another product only as a D4 substitution with its own evidence), from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **Decided (D-139):** the unseal material and recovery credentials are kept offline, off both nodes, in the owner's password manager with a printed copy kept apart from both machines; the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8 |
````

### P.14.6 §6 P-6 summary (editorial)

Was:

````text
**Not met:** P-6, sustained as SC-P6-01.
````

Now:

````text
**Not met:** P-6 (no remaining input or per-input reservation through Codex's MCP interface), which made assembled mode unavailable for Codex; SERIOUS CHALLENGE SC-P6-01 that it raised is answered by the ratified core 6.25 and D2 1.11 (tool-mediated mode), and its operational evidence is still to run.
````

### P.14.7 §7 items 2 to 5

Was:

````text
2. **Owner actions and names still needed:** the secondary machine, its site, endpoints and failure domains (D-125); where the KMS unseal material and recovery credentials are kept (D-126); the encrypted 64 GiB UPMS volume (D-127); and the capture option (D-129).
3. **SC-P6-01** (P-6) is answered for authority by the ratified core 6.25 and D2 1.11 (tool-mediated mode for Codex); its operational closure needs D4 0.10 and evidence 1.7 reviewed and their cases run (I-6, CM-1 to CM-7).
4. The P-4 residuals: whether compaction keeps the session key, and whether the agent's code cell can set `_meta`.
5. Whether the owner confirms the author's interpretation of D-130 (erratum 1).


````

Now:

````text
2. **Owner actions and facts still needed:** which second machine, at which site, how it is reached, and its failure domains, and whether the recovery-log copy can sit on a third place (D-125); setting up OpenBao on both machines and storing its recovery material as D-139 says; creating the encrypted 64 GiB volume and encrypting or disabling swap (D-140). Each needs root or credentials the author does not hold.
3. **SC-P6-01** (P-6) is answered for authority by the ratified core 6.25 and D2 1.11 (tool-mediated mode for Codex); its operational closure needs the cases of the ratified D4 0.12 and evidence 1.9 to run (I-6, CM-1 to CM-8).
4. The P-4 residuals: whether compaction keeps the session key, and whether the agent's code cell can set `_meta`.


````
