# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.17 → 0.18)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.17, the edits give 0.18 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17.md` | `2cd1a08e16156f1b0443ea71c1f181f8220c090edf6fdf6e4a58dc3994bfd5ad` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` | `f97d65bf8df22d6066103535190a18b9c10db496a5978e91c096349734b001b7` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-HC-01 | zram is `OK` only without a backing device; otherwise judged by it | §16.1 |
| HC-F01 | Swap `OK` only if every storage path is dm-crypt | §16.1 |
| HC-F02 | Hibernation judged by its destination; no destination is `INFO` with the user-space caveat | §16.1 |
| HC-F03 | Absence told apart from unreadability; unreadable or unestablished is `UNKNOWN` | §16.1 |
| HC-F04 | Decoded mount points; every FUSE type warns; unrecognized types `UNKNOWN`; heuristics labeled | §16.1 |
| HC-F05 | A separate, time-limited process; failures and timeouts `UNKNOWN`; no gating | §16.1 |
| HC-F07 | Memory-inspection wording distinguishes UPMS's non-dumpable processes | §16.1 |
| HC-F08 | Non-Linux: one `UNKNOWN` per check; disk encryption `INFO`; profile-bound record paths; limited heuristics stated | §16.1 |
| Review question 1 | `upms status` and notices show unknowns too | §16.1, §20 |
| Editorial | Companions | Header |

## Edits

### E4.18.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.17
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.18
````

### E4.18.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 adds the host confidentiality check of D-144 (§16.1, §20). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 added the host confidentiality check of D-144 (§16.1, §20); revision 0.18 repairs the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS): §16.1 now rests on storage-path encryption, the hibernation destination, explicit `UNKNOWN`s, decoded mounts, a separate time-limited process and corrected wording. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18_Change_History.md`.
````

### E4.18.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_19.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_20.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.18.4 §16.1 rewritten (SC-HC-01, HC-F01 to HC-F05, HC-F07, HC-F08)

Was:

````text
### 16.1 Host confidentiality check (Contract; D-144)

Some host settings can expose what UPMS protects and are outside its authority (D-143's scope principle). `upmsd` checks them at every start, every 24 h and on `upms hostcheck`, and reports; it **only reads** host state, **never changes** a host setting, and **no finding blocks** start or service.

| Check | Finding |
| --- | --- |
| Swap | `WARN` for each swap file or partition not on a dm-crypt device; zram is `OK` |
| Hibernation | `WARN` when a resume device is configured and swap is unencrypted; `INFO` when it is configured on an encrypted device |
| Crash dumps | `WARN` when a kernel crash-dump kernel (kdump) is loaded; `INFO` naming the user-process dump handler and its store, since UPMS's own processes are not dumped (§9.6) but other clients' can be |
| Memory inspection | `WARN` when `kernel.yama.ptrace_scope` is 0 |
| Data directory | `WARN` when it is on a network or user-space file system, or inside a cloud-synchronized folder (by folder name or marker file) |
| Disk encryption | `INFO` only: not required (D-143) |
| External clients | `WARN` for each agent runtime's session records found in the owner's home (Codex, OMP, Claude Code, and the runtime the profile binds), which keep what passes through them unencrypted and which UPMS cannot correct or delete (core §14.1) |
| External backups, administrators | `INFO`: backup tools that may copy the data directory; other accounts that can act as root |

Each finding is `WARN`, `INFO`, `OK` or `UNKNOWN`, with what it means and what the owner can do; a setting that cannot be read is `UNKNOWN`, never assumed safe. `upms status` shows the number of warnings with each warning's summary and action; `upms hostcheck` shows every finding, and `--json` gives them as data. A warning that is new since the previous check is shown once, as a one-line notice, at the next direct-entry command. Findings are host information for the owner, not memory content: no agent-facing result carries them, and `upmsd`'s log records only each check's name and level. On a host other than Linux every check is `UNKNOWN`. **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.


````

Now:

````text
### 16.1 Host confidentiality check (Contract; D-144)

Some host settings can expose what UPMS protects and are outside its authority (D-143's scope principle). `upmsd` checks them at every start, every 24 h and on `upms hostcheck`, and reports.
- **Read-only.** The check opens files only for reading, starts no process other than its own check process, and changes no host setting.
- **Never blocking.** It runs in a separate process with a time limit (**initial default** 5 s; the checks run together and end by one deadline); `upmsd` starts and serves without waiting for it. A check that fails, or does not finish in time (for example on a stalled file system), is reported `UNKNOWN`, and the other checks are reported as usual. No finding, and no exit status, gates start or service; the `--strict` status of the standalone tool is for the owner's own scripts.
- **Nothing assumed.** A setting that does not exist is told apart from one that cannot be read; one that cannot be read, or a result that cannot be established, is `UNKNOWN`, never `OK`. `OK` means the safe state was established.

| Check | Finding |
| --- | --- |
| Swap | For each active swap area: `OK` only if **every** storage path under it passes through dm-crypt (an encrypted sibling device never covers another sibling); `WARN` if some path does not; `UNKNOWN` if that cannot be established. zram: `OK` only when it has no backing device; with one, as that device; `UNKNOWN` if its backing cannot be read |
| Hibernation | Decided by the **destination** of the hibernation image, not by other swap: `WARN` when a configured destination is unencrypted, `INFO` when it is encrypted, `UNKNOWN` when it cannot be resolved; `INFO` when the kernel offers hibernation but configures no destination, noting that user-space tools may choose one this check does not see; `OK` when the kernel does not offer hibernation |
| Crash dumps | Kernel crash-dump kernel (kdump): `WARN` when loaded, `OK` when not, `UNKNOWN` when not reported; the user-process dump handler and its store: `INFO`, since UPMS's own processes are not dumped (§9.6) but other clients' can be |
| Memory inspection | `WARN` when `kernel.yama.ptrace_scope` is 0, explaining that it exposes the user's other **dumpable** processes, such as the agent runtime holding what UPMS released, while UPMS's own processes are non-dumpable (§9.6) and administrators can inspect any process regardless |
| Data directory | `WARN` on a network file system or any user-space file system (`fuse`, `fuseblk`, `fuse.*`, with no exception); `OK` on a recognized local kernel file system; `UNKNOWN` on any other type or when its mount cannot be established (mount points are decoded from their escaped form). Cloud synchronization: `WARN` when a known sync folder name or marker file is found around it; otherwise `INFO` stating that this search is a limited heuristic |
| Disk encryption | `INFO` whether encrypted or not (not required, D-143); `UNKNOWN` when it cannot be established |
| External clients | `WARN` for each agent runtime's session records found in the known locations (Codex, OMP, Claude Code) and in the record paths the profile binds; `UNKNOWN` when a location cannot be examined; otherwise `INFO` stating the locations searched |
| External backups, administrators | `INFO`, each stating that it is a limited heuristic: backup tools whose configuration is found, and accounts in the sudo, wheel or admin groups (named or primary); sudoers rules and other privileges are not examined |

Each finding states what it means and what the owner can do. `upms status` shows the number of warnings **and** of unknowns, with each one's summary and action; `upms hostcheck` shows every finding, and `--json` gives them as data. A warning or unknown that is new since the previous check is shown once, as a one-line notice, at the next direct-entry command. Findings are host information for the owner, not memory content: no agent-facing result carries them, and `upmsd`'s log records only each check's name and level. On a host other than Linux every check is reported `UNKNOWN`, one finding per check. **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.


````

### E4.18.5 §20 status shows unknowns

Was:

````text
and host-check warnings, §16.1), `hostcheck` (every host-check finding, §16.1).
````

Now:

````text
and host-check warnings and unknowns, §16.1), `hostcheck` (every host-check finding, §16.1).
````
