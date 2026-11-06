# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.16 → 0.17)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.17 adds the host confidentiality check of owner decision D-144 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Each replaced passage is quoted verbatim; applied in order to the ratified 0.16, the edits give 0.17 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17.md` | `2cd1a08e16156f1b0443ea71c1f181f8220c090edf6fdf6e4a58dc3994bfd5ad` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-144 | Host confidentiality check: read-only, never blocking, run at start, daily and on demand; its checks and levels; shown in `upms status` and `upms hostcheck`; not given to agents | §16.1, §20 |
| Editorial | Companions, parents | Header |

## Edits

### E4.17.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.16
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.17
````

### E4.17.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89); revision 0.16 was ratified with evidence 1.14 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`). Revision 0.17 adds the host confidentiality check of D-144 (§16.1, §20). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17_Change_History.md`.
````

### E4.17.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_18.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_13.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_19.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.17.4 Parents

Was:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); core 6.25 with the retrieval-and-scale annex of 6.21 and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); owner decisions D-1 to D-143 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

Now:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); core 6.25 with the retrieval-and-scale annex of 6.21 and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); owner decisions D-1 to D-144 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

### E4.17.5 §16.1 host confidentiality check (D-144)

Was:

````text
## 17. Configuration (Contract)
````

Now:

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

## 17. Configuration (Contract)
````

### E4.17.6 §20 commands

Was:

````text
`status` (purge debt, scheduled deletions, storage growth by month, queue depth, coverage statistics, integration defects such as missing declarations).
````

Now:

````text
`status` (purge debt, scheduled deletions, storage growth by month, queue depth, coverage statistics, integration defects such as missing declarations, and host-check warnings, §16.1), `hostcheck` (every host-check finding, §16.1).
````
