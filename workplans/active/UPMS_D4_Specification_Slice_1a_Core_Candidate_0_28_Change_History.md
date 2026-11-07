# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.27 → 0.28)

7 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.28 repairs the Astra review of package 1.31 (`UPMS_Gate0_Specification_1_31_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to 0.27, the edits give 0.28 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_27.md` | `ddc22ca47533e77082f4d8eaef0e34e6e7353ea0df4691503f0edc9c0f9ba71b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_28.md` | `28f0b72a6e4590c6372253b6d40830ad0e83139d026250871a2a27397ace7ad4` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC31-D4-01 | The main-file search is no longer assumed: the result is established under both version readings and is `UNKNOWN` where they differ | §16.1 |
| R31-01 | Plain form checks every character (tab, newline, printable ASCII) before splitting into lines | §16.1 |
| R31-02, R31-03 | Evidence only | — |
| Editorial | Kind and companions | Header |

## Edits

### E4.28.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.27
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.28
````

### E4.28.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Revision 0.22 changes only its bindings: the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS) found the checker short of §16.1, not §16.1 wrong, and the checker is repaired. Revision 0.23 realizes owner decision D-145 (`UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md`) and repairs the fresh review of the ratified 0.22 by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`): stored user crash dumps and hibernation with unencrypted swap are warnings; a local file system over a network block device is not a local disk; relocated and further client records are searched. Revision 0.24 realizes D-146 (`UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md`) and repairs the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`): systemd-coredump keeps nothing only with both `Storage=none` and `ProcessSizeMax=0` in its effective configuration; `OK` for the data directory needs every storage path to end in a recognized local disk. Revision 0.25 repairs the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`): only recognized dm-crypt types count as encryption, a local disk needs its local interface established, an active apport handler warns whatever its configuration file says, systemd-coredump's file syntax is read exactly, and a malformed swap table is judged as a whole. Revision 0.26 applies owner decision D-147 (`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md`) after the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`): the check states its limits instead of emulating the host's software, so findings that rely on dm-crypt state that a null cipher is not detected, systemd-coredump is read only in a plain form and only under its standard path, and sysfs paths are read below the host root. Revision 0.27 repairs the Astra review of package 1.30 (`UPMS_Gate0_Specification_1_30_Astra_Review.md`): the null-cipher statement reaches the owner on every path, and plain form is defined line by line. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_27_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Revision 0.22 changes only its bindings: the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS) found the checker short of §16.1, not §16.1 wrong, and the checker is repaired. Revision 0.23 realizes owner decision D-145 (`UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md`) and repairs the fresh review of the ratified 0.22 by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`): stored user crash dumps and hibernation with unencrypted swap are warnings; a local file system over a network block device is not a local disk; relocated and further client records are searched. Revision 0.24 realizes D-146 (`UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md`) and repairs the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`): systemd-coredump keeps nothing only with both `Storage=none` and `ProcessSizeMax=0` in its effective configuration; `OK` for the data directory needs every storage path to end in a recognized local disk. Revision 0.25 repairs the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`): only recognized dm-crypt types count as encryption, a local disk needs its local interface established, an active apport handler warns whatever its configuration file says, systemd-coredump's file syntax is read exactly, and a malformed swap table is judged as a whole. Revision 0.26 applies owner decision D-147 (`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md`) after the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`): the check states its limits instead of emulating the host's software, so findings that rely on dm-crypt state that a null cipher is not detected, systemd-coredump is read only in a plain form and only under its standard path, and sysfs paths are read below the host root. Revision 0.27 repairs the Astra review of package 1.30 (`UPMS_Gate0_Specification_1_30_Astra_Review.md`): the null-cipher statement reaches the owner on every path, and plain form is defined line by line. Revision 0.28 repairs the Astra review of package 1.31 (`UPMS_Gate0_Specification_1_31_Astra_Review.md`): plain form is checked character by character before the text is split into lines, and where systemd versions differ in which main configuration file they read, a result that depends on it is `UNKNOWN`. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_28_Change_History.md`.
````

### E4.28.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_33.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_29.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_34.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_30.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.28.4 SC31-D4-01: main-file applicability

Was:

````text
(the main file from the highest-priority of `/etc`, `/run`, `/usr/local/lib` and `/usr/lib`, then the drop-ins in name order, a name masking the same name below it; section names compared exactly)
````

Now:

````text
(a main file, then the drop-ins in `/etc`, `/run`, `/usr/local/lib` and `/usr/lib` in name order, a name masking the same name below it; section names compared exactly; since systemd versions differ in which main file they read, some only `/etc/systemd/coredump.conf` and others the highest-priority of the four directories that has one, the result is established under both readings and stands only where they agree)
````

### E4.28.5 R31-01: characters before lines

Was:

````text
is entirely in plain form (every line blank,
````

Now:

````text
is entirely in plain form (every character a tab, a newline or printable ASCII, checked before the text is split into lines; every line blank,
````

### E4.28.6 SC31-D4-01: UNKNOWN where the readings differ

Was:

````text
`UNKNOWN` when an applicable configuration source cannot be read or is not in plain form (D-147);
````

Now:

````text
`UNKNOWN` when an applicable configuration source cannot be read or is not in plain form, or when the result depends on which main file the installed version reads (D-147);
````
