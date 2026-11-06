# UPMS Pilot Profile Binding, Change History (Candidate 0.11 → 0.12)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.12 repairs F-G0-73 of the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`). Each replaced passage is quoted verbatim; applied in order to 0.11, the edits give 0.12 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` | `a1767ec5217e6844a0bab3c6830d565ad1d436fe19952320613eead201595f05` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_12.md` | `c9039d782ce2dd5e7bacff879725ab1702c244b347f8b9058d608ec2f03e30f4` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-73 | P-6's pass condition records tool-mediated mode as the consequence instead of the superseded refusal | §6 |
| Editorial | Companions | Header |

## Edits

### P.12.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.11
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.12
````

### P.12.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_11_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaces P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_12_Change_History.md`.
````

### P.12.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.12.4 P-6 consequence (F-G0-73)

Was:

````text
If either is unavailable, **every agent-facing read** is recorded as unavailable with Codex (D4 §10.10, reading R-9)
````

Now:

````text
Where either is unavailable, assembled mode is unavailable for the tested runtime, which runs in tool-mediated mode (core 6.25 §14.1; §3.2). P-6 found both unavailable for Codex 0.166.0; its operational evidence is I-6 and CM-1 to CM-7 of the evidence specification
````
