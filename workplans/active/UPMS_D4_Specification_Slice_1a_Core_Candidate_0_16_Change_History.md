# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.15 → 0.16)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.15, the edits give 0.16 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15.md` | `b2c4d4c8a9e5386a67ff7e392a65e4b64681c04425ae131c7147084148572327` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-87 | A barrier drops the affected unwrapped derived keys from the cache before any new release; wrapped keys survive | §15 |
| F-G0-88 | The revocation claim narrowed to the use of decrypted copies; no result-serving deadline is claimed | §9.6, R-14 |
| F-G0-89 | A test-only key-cache introspection without key material | §15 |
| Editorial | Companions | Header |

## Edits

### E4.16.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.15
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.16
````

### E4.16.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Revision 0.14 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): crash dumps are disabled in all four UPMS processes (F-G0-77) and the decrypted-segment cache keeps core §14.2's 60 s plaintext limit (F-G0-78). Revision 0.15 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): R-1 agrees with §16 (F-G0-82), the key inventory holds every key kind and version (F-G0-83), and a decrypted copy expires within 60 s of the unwrap that authorized it (F-G0-84). Revision 0.16 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): a barrier drops the affected derived keys from the cache (F-G0-87), the revocation claim is narrowed to cache use (F-G0-88), and a test-only key-cache view supports the evidence (F-G0-89). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16_Change_History.md`.
````

### E4.16.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_17.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_18.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_13.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.16.4 §9.6 narrowed revocation claim (F-G0-88)

Was:

````text
A segment is used again after expiry only by unwrapping its key anew and decrypting it again; since every copy dies within 60 s of the last moment the KMS authorized it, no segment result is served more than 60 s after the KMS revokes the key;
````

Now:

````text
A segment is used again after expiry only by unwrapping its key anew and decrypting it again, so after the KMS revokes a key no copy decrypted under it is used more than 60 s later. A response already assembled from a copy before its deadline is released under §13.2's ordinary rules; UPMS makes **no claim** that no such result is sent after a revocation (§24 reading R-14);
````

### E4.16.5 §15 barrier drops derived keys; test introspection (F-G0-87, F-G0-89)

Was:

````text
They protect derived representations, which barriers handle by ancestry and regeneration (§13.2), so a barrier on a unit does not drop them, and per-unit erasure is unaffected by them.
````

Now:

````text
They protect derived representations, which barriers handle by ancestry and regeneration (§13.2); in addition, a barrier on a unit drops from the cache, before any new release, the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2: "barrier invalidation before any new release"). Their wrapped forms survive and are unwrapped again on next use, so the barrier destroys no key and makes no surviving content unrecoverable; per-unit erasure is unaffected by them. In test builds only, `upmsd` and each worker expose an introspection of their key caches (kind, key identity, version, unwrap time; no key material), which the evidence specification uses; production builds do not include it.
````

### E4.16.6 R-14 scope of the bound

Was:

````text
| R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the KMS unwrap of the key that decrypted it, and so also from its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````

Now:

````text
| R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the KMS unwrap of the key that decrypted it, and so also from its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it; the 60 s bound applies to the use of copies, not to the release of responses already assembled from them | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````
