# UPMS Pilot Profile Binding, Change History (Candidate 0.2 → 0.3)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.2, the edits give 0.3 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` | `cdf597da05b1f0f02fab60161d595c10f105ab607aed36304af6833b4a5701b5` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` | `d192506acd0d2a39c7bfb9993a04e4526381a248ff6bed0c20509a9be90c662a` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-05 | Accepted. Byte-count bound with its byte-level BPE premise; no allowance when neither holds; remaining-input availability decides `get_context` | §3.2, P-6, question 5 |
| F-G0-12, F-G0-13 | Accepted. P-3 covers the log-first outcomes, including local-log loss, uncertain durability, torn tails and recall during an outage | P-3 |
| F-G0-14 | Accepted. KMS state on the secondary for each KMS option; P-2 loses the local KMS state and checks decryption | §3.5, §3.6, P-2 |
| Owner questions (review §6) | Recovery-key dependency and the context question added | §7 |

## Edits

### P.3.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.2
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.3
````

### P.3.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revision 0.2 repaired the Codex review of 0.1; revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md`, `UPMS_Pilot_Profile_Binding_Candidate_0_3_Change_History.md`.
````

### P.3.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` (the executable evidence specification).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md` (the executable evidence specification).
````

### P.3.4 tokenizer (F-G0-05)

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Context assembly (core §10.4) uses the model's actual tokenizer when UPMS has it. Otherwise a **substitute that overestimates** is used, chosen by probe P-6, and every allowance it measures carries the claim limit "measured by a substitute tokenizer"; agreement on fixed texts alone does not qualify a substitute (D4 §10.8) | Per run |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Context assembly (core §10.4) uses the model's actual tokenizer when UPMS has it; otherwise the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). Probe P-6 establishes which applies; if neither, no allowance can be measured and `get_context` is unavailable (D4 §10.8) | Per run |
````

### P.3.5 secondary node with KMS state (F-G0-14)

Was:

````text
| Secondary node | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It runs a **synchronous PostgreSQL standby**, a **payload mirror** and the **recovery-log copy**, and receives the encrypted backups. Its identity, location and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
````

Now:

````text
| Secondary node | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It runs a **synchronous PostgreSQL standby**, a **payload mirror**, the **recovery-log copy** and a copy of the **KMS state** (D4 §15), and receives the encrypted backups. Its identity, location and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
````

### P.3.6 KMS recovery (F-G0-14)

Was:

````text
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with its own storage and unseal key held off the host; (b) a cloud KMS in an account the owner controls; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. The author proposes (a) for the pilot | Owner choice; blocks Gate 0 |
````

Now:

````text
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. The author proposes (a). Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | Owner choice; blocks Gate 0 |
````

### P.3.7 P-2 (F-G0-14)

Was:

````text
| P-2 Backup and restore, per fault class | Each fault class of D4 §14.3 recovers what it promises; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; commit and acknowledge new events, including payloads, after the last backup. **Node loss:** destroy every local copy on the primary (database, payload store, key inventory, local log, local backups) and promote the secondary. **Corruption:** restore to a recovery cut from the secondary's backups | Node loss loses no acknowledged commit or payload; corruption restores a consistent cut; both apply the log before serving; within the 4 h RTO |
````

Now:

````text
| P-2 Backup and restore, per fault class | Each fault class of D4 §14.3 recovers what it promises; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; commit and acknowledge new events, including payloads, after the last backup. **Node loss:** destroy every local copy on the primary (database, payload store, key inventory, local log, local backups **and the local KMS state**) and promote the secondary. **Corruption:** restore to a recovery cut from the secondary's backups | Node loss loses no acknowledged commit or payload, and every restored payload **decrypts** with the surviving KMS state; corruption restores a consistent cut; both apply the log before serving; within the 4 h RTO |
````

### P.3.8 P-3 (F-G0-12, F-G0-13)

Was:

````text
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2 | Append through the D4 log writer to the secondary; then (a) cut the network before the append, (b) drop the acknowledgement after a durable append, (c) crash after the local append and before replication, (d) crash after the off-site acknowledgement and before the commit | Latency recorded; (a) commits fail `recovery_log_unavailable`; (b) and (c) leave the commit in doubt, never acknowledged, and complete once when the secondary is reachable; (d) completes at start; in every case the canonical store and both log copies agree, and a restore from each resulting state applies the same entries |
````

Now:

````text
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2 | Append through the D4 log writer to the secondary; then (a) cut the network before the append, (b) drop the acknowledgement after a durable off-site append, (c) crash after the local append and before replication, (d) lose the local log after an off-site append, (e) report a durability failure after a complete local write, (f) tear the local tail; during (a), run captures and recall | Latency recorded; log-writing operations return `pending` and are never acknowledged until resolved; captures and recall continue throughout (a); every case resolves each entry to a commit or a void exactly once after reconciliation; the canonical store and both log copies agree, and a restore from each resulting state applies the same entries |
````

### P.3.9 P-6 (F-G0-05)

Was:

````text
| P-6 Tokenizer and remaining input | Whether UPMS can use the model's actual tokenizer, and whether Codex can tell an MCP server the remaining input | Check what the integration exposes; where the actual tokenizer is unavailable, compare candidate substitutes against the integration's reported counts on texts including code, Chinese and tool schemas | The actual tokenizer is used; or a substitute that **never undercounts** on the test texts is chosen and its claim limit recorded; whether remaining input is available is recorded (D4 §10.8) |
````

Now:

````text
| P-6 Tokenizer and remaining input | Whether UPMS can use the model's actual tokenizer or the byte bound, and whether Codex can tell an MCP server the remaining input | Check what the integration exposes; establish from the model provider's documentation or the tokenizer itself whether the model's tokenizer is byte-level BPE; compare the byte bound with reported counts on texts including code, Chinese and tool schemas as a sanity check, not as the justification | The actual tokenizer, or the byte bound with its byte-level premise documented; whether remaining input is available is recorded. If remaining input is unavailable, `get_context` is recorded as unavailable with Codex (D4 §10.8, reading R-9) |
````

### P.3.10 question 2

Was:

````text
2. The **OWNER** rows: disk encryption, capture path, the secondary node, KMS, capacity allocation, the agent-session grant and the pilot lifecycle workload.
````

Now:

````text
2. The **OWNER** rows: disk encryption, capture path, the secondary node, the KMS **with its state recovery and the credentials needed to recover the recovery-log key**, capacity allocation, the agent-session grant and the pilot lifecycle workload.
````

### P.3.11 question 5

Was:

````text
4. The proposed decision D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`), on three inspection surfaces this slice uses.
````

Now:

````text
4. The proposed decision D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`), on three inspection surfaces this slice uses.
5. If probe P-6 shows Codex cannot report remaining input, whether to accept `get_context` as unavailable with Codex, or to ask D3 for a different context rule under the memory-service profile.
````

### P.3.12 appendix

Was:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; for revision 0.2, the Codex review of 0.1.
````

Now:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 and 0.2.
````
