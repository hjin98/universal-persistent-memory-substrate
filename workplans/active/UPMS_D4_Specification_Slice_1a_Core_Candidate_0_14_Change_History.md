# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.13 → 0.14)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.13, the edits give 0.14 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` | `95c13bdc6ab59a66e5130f60089a8a446e68e8f127f6525d515893fbdce59f3c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14.md` | `7ac66fb82f7ab08542ec20ba6d1086a6d51b4a9d0b1ef6738ec17da619e83483` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-77 | Crash dumps disabled in all four UPMS processes before any plaintext or key arrives | §9.6 |
| F-G0-78 | Each decrypted segment copy expires ≤ 60 s after decryption; reuse after expiry needs a fresh KMS unwrap; optional background refresh; peak memory counted; reading R-14 | §9.6, §24 |
| Editorial | Companions | Header |

## Edits

### E4.14.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.13
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.14
````

### E4.14.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14_Change_History.md`.
````

### E4.14.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_15.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_16.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.14.4 §9.6 A cache TTL (F-G0-78)

Was:

````text
Searching uses an in-memory cache of decrypted segments, bounded by the profile (**initial default** 4 GiB, about 2.7 million 384-dimension vectors); a segment not in the cache is decrypted for the query, at about 1.2 s per million vectors on the pilot host (P-12), and the plan's timing says so. The cache is dropped at shutdown and, for a segment, at any barrier affecting it.
````

Now:

````text
Searching uses an in-memory cache of decrypted segments, bounded by the profile (**initial default** 4 GiB, about 2.7 million 384-dimension vectors; the bound counts toward the instance's peak memory, measured at qualification with decryption buffers, scan workspace and concurrent maintenance included, D2 §11). **Every decrypted copy expires at most 60 s after it was decrypted** (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life. A segment is used again after expiry only by decrypting it anew, which first unwraps its segment key from the KMS, so the cache never outlives the KMS's authorization by more than 60 s; `upmsd` may refresh a recently used segment in the background before its copy expires (**initial default**: segments used in the last 10 minutes), at about 1.2 s of CPU per million vectors per refresh on the pilot host (P-12). A segment not in the cache is decrypted for the query, and the plan's timing says so. The cache is also dropped at shutdown and, for a segment, at any barrier affecting it (§24 reading R-14).
````

### E4.14.5 §9.6 process memory (F-G0-77)

Was:

````text
- **Process memory.** `upmsd` and its workers run with crash dumps disabled (`RLIMIT_CORE` = 0). Unwrapped keys live at most 60 s; decrypted segments live in the cache above.
````

Now:

````text
- **Process memory.** All four UPMS processes (`upmsd`, `upms-worker`, `upms-mcp` and `upms`, §3.1) disable crash dumps (`RLIMIT_CORE` = 0 and the process marked non-dumpable) at start, before any key or memory content reaches them; a process that cannot do so exits. Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). Crash dumps of external clients, such as the agent runtime, are outside UPMS.
````

### E4.14.6 R-14 reading

Was:

````text
| R-13 | Core §14.3's "Searchable plaintext, embeddings, adapters, hubs and diagnostic metadata remain sensitive" is met by application-level protection of the whole serving plane (§9.6), not by host disk encryption | D-143: depending on host disk encryption reaches beyond UPMS's scope | A runtime or workload whose search cannot work over keyed terms |
````

Now:

````text
| R-13 | Core §14.3's "Searchable plaintext, embeddings, adapters, hubs and diagnostic metadata remain sensitive" is met by application-level protection of the whole serving plane (§9.6), not by host disk encryption | D-143: depending on host disk encryption reaches beyond UPMS's scope | A runtime or workload whose search cannot work over keyed terms |
| R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the moment of its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````
