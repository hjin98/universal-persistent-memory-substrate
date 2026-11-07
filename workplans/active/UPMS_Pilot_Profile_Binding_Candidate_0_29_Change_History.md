# UPMS Pilot Profile Binding, Change History (Candidate 0.28 → 0.29)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.29 names D4 0.23 and evidence 1.25 and the revised checker's run of record. Each replaced passage is quoted verbatim; applied in order to 0.28, the edits give 0.29 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_28.md` | `f0dc4c0e8dac949dec5742bb4a233934d4cd0d94cefb97908c71f85a7c2bbc0e` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_29.md` | `92c33cd98af8e6801fec9a09db4204f6e67ea3a1fc8367166144099d3e65b596` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-145 | The run of record now reports the crash-dump and hibernation warnings and Antigravity's records | §3.1 |
| Editorial | Companions | Header |

## Edits

### P.29.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.28
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.29
````

### P.29.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 named the current companions and the checker run of record; revision 0.21 named the repaired companions and the run of record with its provenance; revision 0.22 named the companions of package 1.20; revision 0.23 named those of package 1.21; revision 0.24 named those of package 1.22; revision 0.25 named evidence 1.21; revision 0.26 named evidence 1.22; revision 0.27 named evidence 1.23; revision 0.28 names evidence 1.24. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_28_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 named the current companions and the checker run of record; revision 0.21 named the repaired companions and the run of record with its provenance; revision 0.22 named the companions of package 1.20; revision 0.23 named those of package 1.21; revision 0.24 named those of package 1.22; revision 0.25 named evidence 1.21; revision 0.26 named evidence 1.22; revision 0.27 named evidence 1.23; revision 0.28 named evidence 1.24; revision 0.29 names D4 0.23 and evidence 1.25 and the run of record of the revised checker. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_29_Change_History.md`.
````

### P.29.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.29.4 host check run of record

Was:

````text
| Encryption at rest | **Decided (D-143):** application-level by default. UPMS stores no memory content, identifier or searchable plaintext in readable form whatever the host's storage (D4 §9.6, §15); the host disk is **not** required to be encrypted, and an encrypted volume is an optional extra layer. **Residual:** the host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused); data in UPMS's memory caches may be paged to it. Encrypting or disabling swap is recommended, not required (D-140's swap clause as a recommendation); the owner will turn `/swapfile` off (D-144). The host check (D4 §16.1, D-144) reports this and the other host settings outside UPMS's authority; its run of record (`probes/gate0/results/hostcheck_2026-11-06.json`, a diagnostic snapshot that names the checker's digest, Python version and time, home directory shown as `~`) found, besides `/swapfile`, the session records of Codex, OMP and Claude Code in the owner's home, apport handling user crash dumps, no kdump, hibernation offered with no kernel-configured destination, and `ptrace_scope` 1; the owner's intent to turn `/swapfile` off is an intent, not yet a change | Decided |
````

Now:

````text
| Encryption at rest | **Decided (D-143):** application-level by default. UPMS stores no memory content, identifier or searchable plaintext in readable form whatever the host's storage (D4 §9.6, §15); the host disk is **not** required to be encrypted, and an encrypted volume is an optional extra layer. **Residual:** the host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused); data in UPMS's memory caches may be paged to it. Encrypting or disabling swap is recommended, not required (D-140's swap clause as a recommendation); the owner will turn `/swapfile` off (D-144). The host check (D4 §16.1, D-144) reports this and the other host settings outside UPMS's authority; its run of record (`probes/gate0/results/hostcheck_2026-11-06.json`, a diagnostic snapshot that names the checker's digest, Python version and time, home directory shown as `~`) found eight warnings, no unknowns: `/swapfile`; hibernation offered with no kernel-configured destination while `/swapfile` is active (D-145); user crash dumps kept by apport (D-145); the session records of Codex (two places), OMP, Claude Code and Antigravity in the owner's home; and, as information or safe, no kdump, `ptrace_scope` 1 and the data directory on a local disk; the owner's intent to turn `/swapfile` off is an intent, not yet a change | Decided |
````
