# UPMS Pilot Profile Binding, Change History (Candidate 0.20 → 0.21)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.21 names the repaired companions and the run of record with its provenance. Each replaced passage is quoted verbatim; applied in order to 0.20, the edits give 0.21 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_20.md` | `a3e3745f0cbb4d07356c9e19b004b5fe63dbe1722f10e6997333e441925c3d60` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_21.md` | `f83a078a6c039b5c679940a30817a3163e2fb3e107cd9bed62f20fb12aed1cc4` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| Package 1.18 review, question 2 | The run of record is a diagnostic snapshot carrying the checker's digest, runtime version and time; it is not qualification evidence | §3.1 |
| Editorial | Companions D4 0.19 and evidence 1.17 | Header |

## Edits

### P.21.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.20
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.21
````

### P.21.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 names the current companions and the checker run of record. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_20_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 named the current companions and the checker run of record; revision 0.21 names the repaired companions and the run of record with its provenance. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_21_Change_History.md`.
````

### P.21.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.21.4 run of record provenance

Was:

````text
| Encryption at rest | **Decided (D-143):** application-level by default. UPMS stores no memory content, identifier or searchable plaintext in readable form whatever the host's storage (D4 §9.6, §15); the host disk is **not** required to be encrypted, and an encrypted volume is an optional extra layer. **Residual:** the host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused); data in UPMS's memory caches may be paged to it. Encrypting or disabling swap is recommended, not required (D-140's swap clause as a recommendation); the owner will turn `/swapfile` off (D-144). The host check (D4 §16.1, D-144) reports this and the other host settings outside UPMS's authority; its run of record (`probes/gate0/results/hostcheck_2026-11-06.json`, from the revised checker) found, besides `/swapfile`, the session records of Codex, OMP and Claude Code in the owner's home, apport handling user crash dumps, no kdump, hibernation offered with no kernel-configured destination, and `ptrace_scope` 1; the owner's intent to turn `/swapfile` off is an intent, not yet a change | Decided |
````

Now:

````text
| Encryption at rest | **Decided (D-143):** application-level by default. UPMS stores no memory content, identifier or searchable plaintext in readable form whatever the host's storage (D4 §9.6, §15); the host disk is **not** required to be encrypted, and an encrypted volume is an optional extra layer. **Residual:** the host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused); data in UPMS's memory caches may be paged to it. Encrypting or disabling swap is recommended, not required (D-140's swap clause as a recommendation); the owner will turn `/swapfile` off (D-144). The host check (D4 §16.1, D-144) reports this and the other host settings outside UPMS's authority; its run of record (`probes/gate0/results/hostcheck_2026-11-06.json`, a diagnostic snapshot that names the checker's digest, Python version and time, home directory shown as `~`) found, besides `/swapfile`, the session records of Codex, OMP and Claude Code in the owner's home, apport handling user crash dumps, no kdump, hibernation offered with no kernel-configured destination, and `ptrace_scope` 1; the owner's intent to turn `/swapfile` off is an intent, not yet a change | Decided |
````
