# UPMS Pilot Profile Binding, Change History (Candidate 0.35 → 0.36)

7 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.36 names D4 0.30 and evidence 1.32, and reports the data directory's disk as presented rather than physically local. Each replaced passage is quoted verbatim; applied in order to 0.35, the edits give 0.36 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_35.md` | `012b3fa91de5c93a07f46fd01e812f9e6e5c3463d88d333d491810e3077abe61` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_36.md` | `b8039ba2305b063f455d2ba38091fc7854d8a6c5daed66334c5b462b74f636de` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC33-D4-01 | The host snapshot reports the data directory's disk as presented, not as physically local | §3.1 |
| Editorial | Companions | Header |

## Edits

### P.36.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.35
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.36
````

### P.36.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 named the current companions and the checker run of record; revision 0.21 named the repaired companions and the run of record with its provenance; revision 0.22 named the companions of package 1.20; revision 0.23 named those of package 1.21; revision 0.24 named those of package 1.22; revision 0.25 named evidence 1.21; revision 0.26 named evidence 1.22; revision 0.27 named evidence 1.23; revision 0.28 named evidence 1.24; revision 0.29 named D4 0.23 and evidence 1.25 and the run of record of the revised checker; revision 0.30 named D4 0.24 and evidence 1.26 and its run of record; revision 0.31 named D4 0.25 and evidence 1.27; revision 0.32 named D4 0.26 and evidence 1.28; revision 0.33 named D4 0.27 and evidence 1.29; revision 0.34 named D4 0.28 and evidence 1.30; revision 0.35 names D4 0.29 and evidence 1.31. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_35_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS; revisions 0.16 to 0.18 named the current companions; revision 0.19 recorded the host check of D-144 and the owner's intent to turn `/swapfile` off; revision 0.20 named the current companions and the checker run of record; revision 0.21 named the repaired companions and the run of record with its provenance; revision 0.22 named the companions of package 1.20; revision 0.23 named those of package 1.21; revision 0.24 named those of package 1.22; revision 0.25 named evidence 1.21; revision 0.26 named evidence 1.22; revision 0.27 named evidence 1.23; revision 0.28 named evidence 1.24; revision 0.29 named D4 0.23 and evidence 1.25 and the run of record of the revised checker; revision 0.30 named D4 0.24 and evidence 1.26 and its run of record; revision 0.31 named D4 0.25 and evidence 1.27; revision 0.32 named D4 0.26 and evidence 1.28; revision 0.33 named D4 0.27 and evidence 1.29; revision 0.34 named D4 0.28 and evidence 1.30; revision 0.35 named D4 0.29 and evidence 1.31; revision 0.36 names D4 0.30 and evidence 1.32. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_36_Change_History.md`.
````

### P.36.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_29.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_31.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_30.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_32.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.36.4 SC33-D4-01: the host snapshot no longer claims physical locality

Was:

````text
 1 and the data directory on a local disk;
````

Now:

````text
 1 and the data directory on a disk presented as local (where its blocks are physically stored is not examined, D4 0.30);
````
