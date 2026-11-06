# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.18 → 0.19)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.19 repairs the Codex review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.18, the edits give 0.19 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` | `f97d65bf8df22d6066103535190a18b9c10db496a5978e91c096349734b001b7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` | `c8b8727d1cf73438dc14dbdf8e5ce250f94349114ab13812c566f6763999aa95` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| R18-01 | Devices identified by device number; swap by kind; zram recognized by device number | §16.1 |
| R18-02 | The mount visible at the fully resolved path; stacked mounts resolved; unresolvable paths `UNKNOWN` | §16.1 |
| R18-03 | A check process supervised from outside under one deadline from before start; results kept on arrival, later or repeated ones rejected; no name-service lookup | §16.1 |
| R18-04 | Malformed or empty values `UNKNOWN`; unexaminable search places `UNKNOWN` | §16.1 |
| R18-05 | Writes only its report; no bytecode cache from interpreter start; threads are not processes | §16.1 |
| R18-06 | Every warning and unknown carries an action | §16.1 |
| R18-07 | Every backup result states its limitation (the searched client locations are listed by the checker; the contract already required it) | §16.1 |
| Review question 2 | `--json` carries the run's provenance | §16.1 |
| Editorial | Companions | Header |

## Edits

### E4.19.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.18
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.19
````

### E4.19.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Revision 0.19 repairs the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): devices are identified by device number, mounts by the mount visible at the resolved path, values are validated, the check process is supervised from outside it, and every warning and unknown carries an action. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19_Change_History.md`.
````

### E4.19.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_20.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_21.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.19.4 R18-05: read-only scope

Was:

````text
- **Read-only.** The check opens files only for reading, starts no process other than its own check process, and changes no host setting.
````

Now:

````text
- **Read-only.** The check opens files only for reading, writes only its report (to its output, and from the check process to its supervisor), writes no bytecode cache from interpreter start, starts no process other than its own check process (threads inside it are not processes), and changes no host setting.
````

### E4.19.5 R18-03: supervised process

Was:

````text
- **Never blocking.** It runs in a separate process with a time limit (**initial default** 5 s; the checks run together and end by one deadline); `upmsd` starts and serves without waiting for it. A check that fails, or does not finish in time (for example on a stalled file system), is reported `UNKNOWN`, and the other checks are reported as usual.
````

Now:

````text
- **Never blocking.** The checks run in a separate check process, supervised from outside it under one deadline counted from before any check starts (**initial default** 5 s). The supervisor keeps each check's result as it arrives, ends the check process at the deadline, rejects results that come later or twice, and reports every check without a result `UNKNOWN`; the others are reported as usual, so a stall anywhere in the check process, even one that holds the whole process, ends at the deadline. `upmsd` starts and serves without waiting for it. A check that fails, or cannot be started, is `UNKNOWN`.
````

### E4.19.6 R18-01, R18-02, R18-04: identity and validation

Was:

````text
- **Nothing assumed.** A setting that does not exist is told apart from one that cannot be read; one that cannot be read, or a result that cannot be established, is `UNKNOWN`, never `OK`. `OK` means the safe state was established.
````

Now:

````text
- **Nothing assumed.** A setting that does not exist is told apart from one that cannot be read; one that cannot be read, a value not in its expected form (an empty or malformed file), or a result that cannot be established, is `UNKNOWN`, never `OK`. A device is identified by its device number, never by its name; a directory's storage by the mount visible at its fully resolved path, with stacked mounts resolved, and a path that cannot be fully resolved is `UNKNOWN`. A search that cannot examine a place it looks reports `UNKNOWN`, not a negative result. `OK` means the safe state was established.
````

### E4.19.7 R18-01: swap row

Was:

````text
| Swap | For each active swap area: `OK` only if **every** storage path under it passes through dm-crypt
````

Now:

````text
| Swap | For each active swap area, by its kind (a file by the file system holding it, a partition by its node's device number; any other kind `UNKNOWN`): `OK` only if **every** storage path under it passes through dm-crypt
````

### E4.19.8 R18-01: zram identity

Was:

````text
zram: `OK` only when it has no backing device; with one, as that device; `UNKNOWN` if its backing cannot be read |
````

Now:

````text
zram, recognized by device number: `OK` only when it has no backing device; with one, as that device; `UNKNOWN` if its backing cannot be read or is not in the expected form |
````

### E4.19.9 R18-02: data-directory row

Was:

````text
| Data directory | `WARN` on a network file system
````

Now:

````text
| Data directory | Judged by the mount visible at its fully resolved path: `WARN` on a network file system
````

### E4.19.10 R18-04: sync search

Was:

````text
Cloud synchronization: `WARN` when a known sync folder name or marker file is found around it; otherwise `INFO` stating that this search is a limited heuristic |
````

Now:

````text
Cloud synchronization: `WARN` when a known sync folder name or marker file is found around it; `UNKNOWN` when a place it looks cannot be examined; otherwise `INFO` stating that this search is a limited heuristic |
````

### E4.19.11 R18-03, R18-07: backups and administrators

Was:

````text
| External backups, administrators | `INFO`, each stating that it is a limited heuristic: backup tools whose configuration is found, and accounts in the sudo, wheel or admin groups (named or primary); sudoers rules and other privileges are not examined |
````

Now:

````text
| External backups, administrators | `INFO`, every result stating that it is a limited heuristic: backup tools whose configuration is found (`UNKNOWN` when a place it looks cannot be examined), and accounts in the sudo, wheel or admin groups (named or primary) in the local account files, read without a name-service lookup; accounts from a network directory, sudoers rules and other privileges are not examined |
````

### E4.19.12 R18-06: actions

Was:

````text
Each finding states what it means and what the owner can do.
````

Now:

````text
Each finding states what it means; every warning and unknown states what the owner can do, or why nothing can be done.
````

### E4.19.13 Owner question 2: provenance

Was:

````text
`upms hostcheck` shows every finding, and `--json` gives them as data.
````

Now:

````text
`upms hostcheck` shows every finding, and `--json` gives them as data, with the checker's digest, its runtime version and the time of the run.
````
