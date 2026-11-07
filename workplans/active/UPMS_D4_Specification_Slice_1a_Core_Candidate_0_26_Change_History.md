# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.25 → 0.26)

7 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.26 applies D-147 (`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md`) after the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to 0.25, the edits give 0.26 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25.md` | `1f161cf781c13e1c16c5c28ebda1f09eb412f703d434f724622b5096b2fe6522` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26.md` | `a600891be3115a3df5216544cb142545ccab7d96a58fc5450da16af80cb67028` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC29-D4-01, D-147 (a) | The null cipher is a stated residual on every dm-crypt-reliant finding | §16.1 |
| R29-01, R29-02, D-147 (b) | systemd-coredump only by its standard path and only in plain form, else `UNKNOWN`; discarding handlers by exact path; any other handler keeps dumps | §16.1 |
| R29-03 | sysfs path markers read below the host root | §16.1 |
| R29-04 | No specification change: the evidence gains the assertion | — |
| Editorial | Kind and companions | Header |

## Edits

### E4.26.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.25
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.26
````

### E4.26.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Revision 0.22 changes only its bindings: the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS) found the checker short of §16.1, not §16.1 wrong, and the checker is repaired. Revision 0.23 realizes owner decision D-145 (`UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md`) and repairs the fresh review of the ratified 0.22 by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`): stored user crash dumps and hibernation with unencrypted swap are warnings; a local file system over a network block device is not a local disk; relocated and further client records are searched. Revision 0.24 realizes D-146 (`UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md`) and repairs the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`): systemd-coredump keeps nothing only with both `Storage=none` and `ProcessSizeMax=0` in its effective configuration; `OK` for the data directory needs every storage path to end in a recognized local disk. Revision 0.25 repairs the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`): only recognized dm-crypt types count as encryption, a local disk needs its local interface established, an active apport handler warns whatever its configuration file says, systemd-coredump's file syntax is read exactly, and a malformed swap table is judged as a whole. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Revision 0.20 answers the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS, SC19-D4-01): the deadline bounds the report, not the check process's exit; results are accepted only before the deadline and only when well formed; tables are accepted only whole. Revision 0.21 answers the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS, SC20-D4-01): acceptance must complete before the deadline, messages are bounded, the report's lateness is stated with all its parts and no exact instant is promised, a pending check process is always noted and its collection kept as a duty, and tables are parsed field by field. Revision 0.22 changes only its bindings: the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS) found the checker short of §16.1, not §16.1 wrong, and the checker is repaired. Revision 0.23 realizes owner decision D-145 (`UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md`) and repairs the fresh review of the ratified 0.22 by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`): stored user crash dumps and hibernation with unencrypted swap are warnings; a local file system over a network block device is not a local disk; relocated and further client records are searched. Revision 0.24 realizes D-146 (`UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md`) and repairs the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`): systemd-coredump keeps nothing only with both `Storage=none` and `ProcessSizeMax=0` in its effective configuration; `OK` for the data directory needs every storage path to end in a recognized local disk. Revision 0.25 repairs the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`): only recognized dm-crypt types count as encryption, a local disk needs its local interface established, an active apport handler warns whatever its configuration file says, systemd-coredump's file syntax is read exactly, and a malformed swap table is judged as a whole. Revision 0.26 applies owner decision D-147 (`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md`) after the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`): the check states its limits instead of emulating the host's software, so findings that rely on dm-crypt state that a null cipher is not detected, systemd-coredump is read only in a plain form and only under its standard path, and sysfs paths are read below the host root. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26_Change_History.md`.
````

### E4.26.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_31.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_32.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_28.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.26.4 D-147 (a): null-cipher residual

Was:

````text
integrity, verity and LUKS2 integrity subdevices encrypt nothing and are followed to their storage, and any other type is `UNKNOWN`;
````

Now:

````text
integrity, verity and LUKS2 integrity subdevices encrypt nothing and are followed to their storage, and any other type is `UNKNOWN`. The cipher of a mapping cannot be read without administrator rights, so a mapping deliberately set to the null cipher is not detected; every finding that relies on dm-crypt (swap `OK`, hibernation onto encrypted storage, an encrypted disk) says so (D-147, a stated residual);
````

### E4.26.5 D-147 (b): crash-dump INFO criterion

Was:

````text
`INFO` when the handler is configured to keep nothing: a handler that discards, or systemd-coredump whose effective `[Coredump]` configuration (logical lines joined at a trailing backslash, the section name compared exactly; a comment inside a continued line makes it `UNKNOWN`) (the main file from the highest-priority of `/etc`, `/run`, `/usr/local/lib` and `/usr/lib`, then the drop-ins in name order, a name masking the same name below it)
````

Now:

````text
`INFO` when the handler is configured to keep nothing: a handler that discards (exactly `/bin/false`, `/usr/bin/false`, `/bin/true` or `/usr/bin/true`), or systemd-coredump, named by its standard path (`/usr/lib/systemd/systemd-coredump` or `/lib/systemd/systemd-coredump`), whose effective `[Coredump]` configuration (the main file from the highest-priority of `/etc`, `/run`, `/usr/local/lib` and `/usr/lib`, then the drop-ins in name order, a name masking the same name below it; section names compared exactly) is entirely in plain form, with no line continued by a backslash, and
````

### E4.26.6 D-147 (b): crash-dump UNKNOWN and other handlers

Was:

````text
since `Storage=none` alone still writes each dump to disk while it is processed (D-146); `UNKNOWN` when an applicable configuration source cannot be read
````

Now:

````text
since `Storage=none` alone still writes each dump to disk while it is processed (D-146); `UNKNOWN` when an applicable configuration source cannot be read or is not in plain form (D-147); any other handler, including one whose name resembles a known one, keeps dumps
````

### E4.26.7 R29-03: sysfs paths below the host root

Was:

````text
in its sysfs path, a virtio, Xen or MMC disk, or NVMe whose controller's transport is PCIe
````

Now:

````text
in its sysfs path (the path below the host root, so nothing outside the host's own sysfs can count), a virtio, Xen or MMC disk, or NVMe whose controller's transport is PCIe
````
