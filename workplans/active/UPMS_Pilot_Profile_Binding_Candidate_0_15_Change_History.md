# UPMS Pilot Profile Binding, Change History (Candidate 0.14 → 0.15)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`). Each replaced passage is quoted verbatim; applied in order to 0.14, the edits give 0.15 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_14.md` | `8588af1099967035bc39528b89623b6459b530f6cd0112927911ee5fde998b86` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_15.md` | `1f12671a1031af3bc289a387c13be6fc3905e2541dbc881ff366d1eae05cc444` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-143 | Application-level encryption by default; the encrypted volume no longer required; swap a recommended, not required, change; the allocation enforced by `upmsd` | §2, §3.1, §3.4, §7 |
| Editorial | Companions | Header |

## Edits

### P.15.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.14
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.15
````

### P.15.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 records D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_14_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.25 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Revision 0.9 follows the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`, NO-PASS): it takes the corrected probe verdicts of `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`, the decision erratum `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` and SC-P6-01 revision 2. Revision 0.10 follows the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, NO-PASS, F-G0-67) and cites probe results revision 3. Revision 0.11 binds the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136, D-137): Codex in tool-mediated mode with reuse off, the reference tokenizer, and OMP as an unqualified assembled-mode candidate. Revision 0.12 replaced P-6's superseded consequence (F-G0-73 of `UPMS_Gate0_Specification_1_9_Independent_Review.md`); revision 0.13 named its current companions; revision 0.14 recorded D-139 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) and the two editorial notes of `UPMS_Gate0_Specification_1_11_Independent_Review.md`. Revision 0.15 applies D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): application-level encryption by default, no disk encryption required, the allocation enforced by UPMS. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_15_Change_History.md`.
````

### P.15.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` and `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` (probe results).
````

### P.15.4 encryption at rest (D-143)

Was:

````text
| Disk encryption at rest | **Decided (D-127):** the storage holding UPMS data is encrypted at rest. **Not yet carried out:** the root volume is plain ext4, with no device-mapper volume. **Decided (D-140):** a dedicated 64 GiB LUKS2 volume mounted as the UPMS data directory, which meets §3.4 and D-127 together, with UPMS's temporary files kept on it; swap encrypted or disabled. The host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused), which must be encrypted, for example with a random key each boot, or switched off first. Searchable plaintext in indexes, and database columns that are not encrypted per unit, rely on it (core §14.3: "Searchable plaintext … remain sensitive"). No real memory content is stored before it is done | Owner action; blocks Gate 0 |
````

Now:

````text
| Encryption at rest | **Decided (D-143):** application-level by default. UPMS stores no memory content, identifier or searchable plaintext in readable form whatever the host's storage (D4 §9.6, §15); the host disk is **not** required to be encrypted, and an encrypted volume is an optional extra layer. **Residual:** the host has an unencrypted 64 GiB `/swapfile` (observed 6 November 2026, unused); data in UPMS's memory caches may be paged to it. Encrypting or disabling swap is recommended, not required (D-140's swap clause as a recommendation) | Decided |
````

### P.15.5 disk admission enforcement

Was:

````text
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), enforced as a filesystem quota or a dedicated volume, not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once. The host volume's free space is monitored as well, and ingestion stops if it falls below the reserve (D4 §16) | Author's reading of core §14.2; flagged for review (§7, item 1) |
````

Now:

````text
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), enforced by `upmsd` itself against its data directory's measured size (D4 §16; D-143), not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once. The host volume's free space is monitored as well, and ingestion stops if it falls below the reserve (D4 §16) | Author's reading of core §14.2; flagged for review (§7, item 1) |
````

### P.15.6 allocation enforcement

Was:

````text
| Allocated capacity | **Decided (D-127):** 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced as a quota or a dedicated volume. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; P-1 measured 2.0 bytes per payload byte for a synthetic table of 400-byte rows, including that table's own primary-key index; it demonstrates nothing about the complete D4 schema, derived indexes, payload store, backups or workload) | Decided; not yet provisioned |
````

Now:

````text
| Allocated capacity | **Decided (D-127):** 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced by `upmsd` itself, with a host quota or dedicated volume as an optional addition (D-143). The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; P-1 measured 2.0 bytes per payload byte for a synthetic table of 400-byte rows, including that table's own primary-key index; it demonstrates nothing about the complete D4 schema, derived indexes, payload store, backups or workload) | Decided; not yet provisioned |
````

### P.15.7 §7 item 2

Was:

````text
2. **Owner actions and facts still needed:** which second machine, at which site, how it is reached, and its failure domains, and whether the recovery-log copy can sit on a third place (D-125); setting up OpenBao on both machines and storing its recovery material as D-139 says; creating the encrypted 64 GiB volume and encrypting or disabling swap (D-140). Each needs root or credentials the author does not hold.
````

Now:

````text
2. **Owner actions and facts still needed:** which second machine, at which site, how it is reached, and its failure domains, and whether the recovery-log copy can sit on a third place (D-125); setting up OpenBao on both machines and storing its recovery material as D-139 says; and, optionally, encrypting or disabling swap (D-143 makes the encrypted volume unnecessary). Each needs root or credentials the author does not hold.
````
