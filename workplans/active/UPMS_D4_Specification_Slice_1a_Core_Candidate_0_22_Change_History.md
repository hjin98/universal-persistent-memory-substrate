# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.21 → 0.22)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.22 changes only the header after the Codex review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS; no Serious Challenge, SC20-D4-01 closed). Each replaced passage is quoted verbatim; applied in order to 0.21, the edits give 0.22 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| R21-01 to R21-04 | No change to §16.1: the findings are in the checker, its tests and the evidence, repaired there | — |
| Editorial | Kind and companions | Header |

## Edits

### E4.22.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.21
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.22
````

### E4.22.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Revision 0.22 changes only its bindings: the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS) found the checker short of §16.1, not §16.1 wrong, and the checker is repaired. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22_Change_History.md`.
````

### E4.22.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_23.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_24.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````
