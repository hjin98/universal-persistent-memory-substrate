# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.14 → 0.15)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.14, the edits give 0.15 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14.md` | `7ac66fb82f7ab08542ec20ba6d1086a6d51b4a9d0b1ef6738ec17da619e83483` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15.md` | `b2c4d4c8a9e5386a67ff7e392a65e4b64681c04425ae131c7147084148572327` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-82 | R-1 makes host quota or volume enforcement optional, as §16 does | §24 |
| F-G0-83 | `key_inventory` keyed by key and version, with kind and subject; derived-key wrapping, caching, barrier behavior and lifecycle stated | §5.2, §15 |
| F-G0-84 | A decrypted copy expires within 60 s of the unwrap that authorized it; late decryptions discarded; R-14 aligned | §9.6, §24 |
| Editorial | Companions | Header |

## Edits

### E4.15.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.14
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.15
````

### E4.15.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15_Change_History.md`.
````

### E4.15.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_16.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_17.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.15.4 §5.2 key inventory schema (F-G0-83)

Was:

````text
| `key_inventory` | `unit_id` | `wrapped_dek`, `scope_key_ref`, `copies[]` (`wrapper`, `cache`, `replica`, `backup` with identity and rotation date), `state` (`live`, `destroy_pending`, `destroyed`) | No key destroyed while it protects a surviving unit (R11) |
````

Now:

````text
| `key_inventory` | `(key_id, key_version)` | `key_kind` (`unit_data`, `scope_index`, `scope_hub`, `segment`), `subject_ref` (the unit, scope or segment it protects), `wrapped_key`, `scope_key_ref`, `copies[]` (`wrapper`, `cache`, `replica`, `backup` with identity and rotation date), `state` (`live`, `retired`, `destroy_pending`, `destroyed`) | One live version per `(key_kind, subject_ref)`, except during a rotation's rebuild; no key destroyed while it protects a surviving unit, segment or hub line, or while a backup holding what it protects survives (R11) |
````

### E4.15.5 §9.6 copy expiry from the unwrap (F-G0-84)

Was:

````text
**Every decrypted copy expires at most 60 s after it was decrypted** (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life. A segment is used again after expiry only by decrypting it anew, which first unwraps its segment key from the KMS, so the cache never outlives the KMS's authorization by more than 60 s;
````

Now:

````text
**Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**, and so at most 60 s after its own decryption (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life, and a decryption that completes after its unwrap's deadline is discarded unused. A segment is used again after expiry only by unwrapping its key anew and decrypting it again; since every copy dies within 60 s of the last moment the KMS authorized it, no segment result is served more than 60 s after the KMS revokes the key;
````

### E4.15.6 §15 derived-key lifecycle (F-G0-83)

Was:

````text
Index, segment and hub keys (§9.6) are per scope or per segment, are wrapped and cached like data keys, and are listed in the key inventory; they protect derived representations, so per-unit erasure is unaffected by them.
````

Now:

````text
Index, segment and hub keys (§9.6) are per scope or per segment, are wrapped by the scope key, are cached unwrapped for at most 60 s from their unwrap like data keys, and are listed in the key inventory by kind and version (§5.2). They protect derived representations, which barriers handle by ancestry and regeneration (§13.2), so a barrier on a unit does not drop them, and per-unit erasure is unaffected by them. A superseded version is `retired` once nothing uses it and is destroyed when the last backup holding what it protected rotates; a segment's key is destroyed likewise after its segment is retired.
````

### E4.15.7 R-1 (F-G0-82)

Was:

````text
| R-1 | "Capacity" in the disk-admission row means the instance's allocated capacity, enforced as a quota or dedicated volume, with the host volume's free space also monitored (profile §2, §16) | The host volume cannot satisfy the row as written | A D3 clarification of core §14.2 |
````

Now:

````text
| R-1 | "Capacity" in the disk-admission row means the instance's allocated capacity, which `upmsd` enforces against its data directory's measured size (§16; a host quota or dedicated volume may add enforcement where the host provides one), with the host volume's free space also monitored (profile §2, §16) | The host volume cannot satisfy the row as written; D-143 keeps UPMS from requiring host storage changes | A D3 clarification of core §14.2 |
````

### E4.15.8 R-14 from the unwrap

Was:

````text
| R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the moment of its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````

Now:

````text
| R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the KMS unwrap of the key that decrypted it, and so also from its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````
