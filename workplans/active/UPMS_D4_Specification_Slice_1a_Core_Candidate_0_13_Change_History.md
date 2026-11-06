# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.12 → 0.13)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.13 applies owner decision D-143 (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`). Each replaced passage is quoted verbatim; applied in order to 0.12, the edits give 0.13 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` | `95c13bdc6ab59a66e5130f60089a8a446e68e8f127f6525d515893fbdce59f3c` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-143 | The serving plane stores keyed hashes and ciphertext; index, segment and hub keys; an in-memory cache for decrypted embedding segments; logs without content; crash dumps off; stated leakage; disk encryption optional | §5.2, §9.6, §15, §22, R-13 |
| D-143 | `upmsd` enforces the 64 GiB allocation itself; §9.2's tier table points to §9.6 | §9.2, §16 |
| Editorial | Companions and parents | Header |

## Edits

### E4.13.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.12
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.13
````

### E4.13.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76); revision 0.12 was ratified (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`). Revision 0.13 makes application-level encryption the default at rest (D-143, `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`): the serving plane stores keyed hashes and ciphertext, not plaintext (§9.6), and UPMS enforces its allocation itself (§16). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13_Change_History.md`.
````

### E4.13.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_13.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_15.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.13.4 Parents

Was:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); core 6.25 with the retrieval-and-scale annex of 6.21 and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); owner decisions D-1 to D-137 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

Now:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); core 6.25 with the retrieval-and-scale annex of 6.21 and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); owner decisions D-1 to D-143 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

### E4.13.5 §5.2 serving plane (D-143)

Was:

````text
Index tables of the serving plane hold derived plaintext (§9) and are covered by deletion (§12.6).
````

Now:

````text
Index tables and files of the serving plane hold **no plaintext** either: keyed hashes and ciphertext only (§9.6); they are covered by deletion (§12.6).
````

### E4.13.6 §9.6 encryption at rest (D-143)

Was:

````text
## 10. Retrieval

````

Now:

````text
### 9.6 Encryption at rest of the serving plane (Contract; D-143)

UPMS keeps nothing readable at rest by its own means, whatever the host's storage; disk or volume encryption is an optional extra layer, never a precondition (D-143; core §14.3: "Searchable plaintext, embeddings, adapters, hubs and diagnostic metadata remain sensitive").
- **Index keys.** Each scope has a 256-bit **index key**, versioned, wrapped by its scope key in the KMS and cached unwrapped for at most 60 s, like a data key (§15). Without it, the lexical and structural routes of that scope are reported unavailable in execution coverage, with no plaintext fallback.
- **E1.** Every token the analyzer emits (§9.1: folded forms, stems, words, bigrams, trigrams, for each representation) is stored as `HMAC-SHA-256(index key, analyzer_version ‖ representation ‖ token)` truncated to 128 bits. Term dictionaries, document frequencies and per-segment statistics use the same keyed terms. Positions and offsets are stored as numbers. A query's tokens are keyed in the same way for each scope it searches. A collision can only make a dictionary report as present a term that is absent, never the reverse, so pruning keeps D2 §3's guarantee; a false positive costs a scan.
- **E2.** Identifier values, declared index terms and coordination-key identifiers are stored as keyed hashes for exact lookup; the text shown for a match comes from the protected canonical field or payload, decrypted at read.
- **A.** Each segment's vectors are encrypted with AES-256-GCM under a segment key wrapped by the scope key. Searching uses an in-memory cache of decrypted segments, bounded by the profile (**initial default** 4 GiB, about 2.7 million 384-dimension vectors); a segment not in the cache is decrypted for the query, at about 1.2 s per million vectors on the pilot host (P-12), and the plan's timing says so. The cache is dropped at shutdown and, for a segment, at any barrier affecting it.
- **Hub lines, renderings and stored plans** are stored encrypted, hub lines under a per-scope hub key wrapped like the index key, and decrypted at read.
- **Rotation.** A new index key version rebuilds E1 and E2 for its scope (§9.5); until then the plan uses the version the segment was built with.
- **Logs and diagnostics** carry no content, identifier or query text: identities, counts and codes only.
- **Process memory.** `upmsd` and its workers run with crash dumps disabled (`RLIMIT_CORE` = 0). Unwrapped keys live at most 60 s; decrypted segments live in the cache above. If the host's swap is not encrypted, cached data may be paged to it: a stated residual of the host (profile §3.1), outside UPMS's control.
- **What the files still reveal** without the keys: sizes, counts and timing; which keyed terms occur and co-occur, where, and how often within a scope, from which frequency analysis may guess common words; and which identifiers are equal. Per-scope keys prevent linking these across scopes. Plaintext is never revealed.

## 10. Retrieval

````

### E4.13.7 §9.2 E1 keyed

Was:

````text
postings `(term, span, positions[], offsets[])`
````

Now:

````text
postings `(keyed term, span, positions[], offsets[])` (keyed and encrypted at rest, §9.6)
````

### E4.13.8 §9.2 A encrypted

Was:

````text
from the pinned local model, in an exact flat index
````

Now:

````text
from the pinned local model, in an exact flat index, encrypted at rest (§9.6)
````

### E4.13.9 §16 allocation enforced by UPMS (D-143)

Was:

````text
The allocation is enforced as a filesystem quota or a dedicated volume (profile §3.4), and both
````

Now:

````text
`upmsd` enforces the allocation itself against the measured size of its data directory (a host quota or dedicated volume may add enforcement where the host provides one, profile §3.4), and both
````

### E4.13.10 §15 serving-plane keys

Was:

````text
- Each unit has its own 256-bit data key; payloads and protected columns are encrypted with AES-256-GCM, with the unit's identity as associated data.
````

Now:

````text
- Each unit has its own 256-bit data key; payloads and protected columns are encrypted with AES-256-GCM, with the unit's identity as associated data. Index, segment and hub keys (§9.6) are per scope or per segment, are wrapped and cached like data keys, and are listed in the key inventory; they protect derived representations, so per-unit erasure is unaffected by them.
````

### E4.13.11 R-13 reading

Was:

````text
| R-12 | "Bulk" means plan-selected targets, more than 100 units, or a whole scope | Core §7.3.6 names whole-scope deletion as its example and §14.2 gives the delay without a definition; plan-selected deletions are the case where the requester cannot see every target by identity | A D3 definition of "bulk" |
````

Now:

````text
| R-12 | "Bulk" means plan-selected targets, more than 100 units, or a whole scope | Core §7.3.6 names whole-scope deletion as its example and §14.2 gives the delay without a definition; plan-selected deletions are the case where the requester cannot see every target by identity | A D3 definition of "bulk" |
| R-13 | Core §14.3's "Searchable plaintext, embeddings, adapters, hubs and diagnostic metadata remain sensitive" is met by application-level protection of the whole serving plane (§9.6), not by host disk encryption | D-143: depending on host disk encryption reaches beyond UPMS's scope | A runtime or workload whose search cannot work over keyed terms |
````

### E4.13.12 §22 default

Was:

````text
| Tokenizer for budgets |
````

Now:

````text
| Keyed hashing and encryption at rest | HMAC-SHA-256 truncated to 128 bits for index terms and identifiers; AES-256-GCM for segments and hub lines (`cryptography`) | §9.6 |
| Tokenizer for budgets |
````
