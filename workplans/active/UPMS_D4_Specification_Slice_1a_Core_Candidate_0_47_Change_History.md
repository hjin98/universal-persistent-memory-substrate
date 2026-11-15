# UPMS D4 Specification, Change Map (Candidate 0.46 → 0.47)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.47 repairs SC-D446-01 of `UPMS_D4_0_46_Backup_Repairs_Astra_Review.md`. It remains conditional on the owner's ratification of core 6.29 and annex 6.28.
- **What changes.** A restore record lists the operation entries the restore leaves unresolved, in the restore record and in its `restore` log entry, so the classification survives process restarts and later restores.
- **At start-up.** Any entry so listed, of any kind and including `restore_resolution`, is excluded from automatic resolution until recorded outcome evidence is recovered or the owner dispositions it. It is never committed, voided or executed at start-up.
- **What does not change.** D-150's ordinary-start-up rule for an intact latest state is unchanged.

F-D446-01 is repaired in evidence 1.49; profile 0.53 only names this revision. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46.md` | `154529a726316fadb1e3e2258d0cf5f244701f2d2e2c58e57bb121a87d51785c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47.md` | `d4968b1d5d6369f19884159c3100bf595420614396499361044399c32f21e36c` |

## Edits

### 0.47.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.46
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.47
````

### 0.47.2 kind

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46_Change_History.md`.
````

Now:

````text
**Revision 0.47** repairs SC-D446-01 of `UPMS_D4_0_46_Backup_Repairs_Astra_Review.md`: entries a restore leaves unresolved are listed durably and excluded from start-up's automatic resolution. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47_Change_History.md`.
````

### 0.47.3 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_52.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_53.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49.md` (the acceptance evidence).
````

### 0.47.4 §5.2 restore_record

Was:

````text
| `restore_record` | `restore_id` | `fault_class`, `archive_id?`, `backup_position`, `log_position_applied`, `proof` (`proven`, `unproven_acknowledged`), `gap_interval`, `unproven_interval?`, `acknowledged_at?`, `missing_references[]` | §14.4 |
````

Now:

````text
| `restore_record` | `restore_id` | `fault_class`, `archive_id?`, `backup_position`, `log_position_applied`, `proof` (`proven`, `unproven_acknowledged`), `gap_interval`, `unproven_interval?`, `acknowledged_at?`, `missing_references[]`, `unresolved_entries[]` (the positions of the operation entries the restore left unresolved, SC-D446-01) | §14.4 |
````

### 0.47.5 §14.1 restore

Was:

````text
| `restore` | Restore record identity, positions, `proof` |
````

Now:

````text
| `restore` | Restore record identity, positions, `proof`, and the positions of the operation entries it left unresolved |
````

### 0.47.6 §14.2 start-up exclusion

Was:

````text
(d) each unresolved operation entry is decided:
````

Now:

````text
(d) an operation entry listed in any restore record's `unresolved_entries` (§14.4), or in a `restore` log entry, and not yet decided by a `disposition` is **not decided at start-up by any rule**, whatever its kind (`restore_resolution` included). It is never committed, voided or executed, and its scope stays contained (`restore_unresolved`) until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3; SC-D446-01). Every other unresolved operation entry is decided:
````

### 0.47.7 §14.4 listing

Was:

````text
   - an operation entry with no decision is decided against the replay state
````

Now:

````text
   - every entry this step leaves unresolved is listed in the restore record's `unresolved_entries` and in its `restore` log entry (step 4), so the classification survives process restarts and later restores, and start-up never decides it (§14.2 (d));
   - an operation entry with no decision is decided against the replay state
````
