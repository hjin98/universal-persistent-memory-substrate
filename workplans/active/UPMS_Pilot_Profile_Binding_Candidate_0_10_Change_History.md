# UPMS Pilot Profile Binding, Change History (Candidate 0.9 → 0.10)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.10 repairs F-G0-67 of the Codex review of package 1.8. Each replaced passage is quoted verbatim; applied in order to 0.9, the edits give 0.10 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_9.md` | `dc214a98a4b13292ecdb86374141c3fa7853318676f126d27f4354c7d044ff03` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_10.md` | `7c5bb780015f04f091fba95f2c82ef7c6f18d080b1f0268fd19066c901c54976` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-67 | The P-1 footprint ratio stated as including the probe table's own index; Appendix A and §6 cite the current probe record | §3.4, §6, Appendix A |

## Edits

### P.10.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.9
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.10
````

### P.10.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_9_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_10_Change_History.md`.
````

### P.10.3 Companions

Was:

````text
`UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md` (probe results)
````

Now:

````text
`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` (probe results)
````

### P.10.4 Capacity (F-G0-67)

Was:

````text
(an estimate; P-1 measured 2.0 bytes of table per payload byte for small rows, which does not yet include indexes)
````

Now:

````text
(an estimate; P-1 measured 2.0 bytes per payload byte for a synthetic table of 400-byte rows, including that table's own primary-key index; it demonstrates nothing about the complete D4 schema, derived indexes, payload store, backups or workload)
````

### P.10.5 §6 reference

Was:

````text
on synthetic data (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`).
````

Now:

````text
on synthetic data (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`).
````

### P.10.6 Appendix A reference (F-G0-67)

Was:

````text
as recorded in `UPMS_Gate0_Probe_Results_2026-11-06.md`.
````

Now:

````text
as recorded in `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`.
````
