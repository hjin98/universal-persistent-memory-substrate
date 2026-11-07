# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.20 → 0.21)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.21 answers the Codex review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.20, the edits give 0.21 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20.md` | `6146cbb74d045b016611dd5099ff62e1d6eb38c3bc98b2ff3c7b19b21cfb60ab` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC20-D4-01 | Acceptance completes, validation included, before the deadline; bounded messages; the report's lateness stated in all its parts, no exact instant promised | §16.1 |
| R20-01 | Collection that cannot be arranged stays the supervisor's duty, retried at its next run; the report is kept | §16.1 |
| R20-02 | A separate pending note, whether or not every check reported | §16.1 |
| R20-03 | Rows need exactly their fields, with numbers where numbers belong | §16.1 |
| Editorial | Companions | Header |

## Edits

### E4.21.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.20
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.21
````

### E4.21.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21_Change_History.md`.
````

### E4.21.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_22.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_23.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.21.4 SC20-D4-01: acceptance boundary, message limits

Was:

````text
The supervisor accepts a check's result only when it is well formed (a known check, findings of that check with every field, a known level and an action for every warning and unknown) and received before the deadline, and keeps the first such result; a malformed message is ignored and takes no check's place.
````

Now:

````text
The supervisor accepts a check's result only when it is well formed (a message of at most 64 KiB naming a known check, with at most 64 findings of that check, each with every field, a known level and an action for every warning and unknown) and its acceptance, validation included, completes before the deadline; a result still being received or validated at the deadline is rejected. It keeps the first such result; a malformed, over-long or over-full message is ignored and takes no check's place.
````

### E4.21.5 SC20-D4-01, R20-01, R20-02: lateness and pending

Was:

````text
A check process that has not exited by then, for example one in an uninterruptible kernel wait that no signal interrupts, is collected whenever it exits, outside the report, and the report says it was still pending. The report can be later than the deadline only by the grace and by time in which the supervisor itself is not scheduled.
````

Now:

````text
A check process that has not exited by then, for example one in an uninterruptible kernel wait that no signal interrupts, is collected whenever it exits, outside the report, and the report carries a separate note that it was still pending, whether or not every check had already reported; if the supervisor cannot arrange that collection, it keeps the duty and retries it, without waiting, at its next run. The report can be later than the deadline by the grace, by the processing of the one bounded message being handled at the deadline, by building the report, and by any time the supervisor itself is not scheduled; no exact instant is promised.
````

### E4.21.6 R20-03: row grammar

Was:

````text
A table is accepted only whole: a truncated header, or any row that cannot be parsed, makes the result `UNKNOWN`,
````

Now:

````text
A table is accepted only whole: a truncated header, or any row that cannot be parsed (each row must have exactly its expected fields, with numbers where numbers belong), makes the result `UNKNOWN`,
````
