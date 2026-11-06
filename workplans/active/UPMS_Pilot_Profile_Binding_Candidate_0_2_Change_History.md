# UPMS Pilot Profile Binding, Change History (Candidate 0.1 → 0.2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.1, the edits give 0.2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_1.md` | `e5f385aa32bd4a314fdf4488c6a5c16e067de8e785e5b905ab04b5b881894c28` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` | `cdf597da05b1f0f02fab60161d595c10f105ab607aed36304af6833b4a5701b5` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-04 | Accepted. A secondary node with a synchronous standby, payload mirror and log copy; P-2 per fault class, destroying every local copy | §2, §3.5, P-2, P-10 |
| F-G0-02 | Accepted. P-3 covers every outcome of the new log protocol | P-3 |
| F-G0-05 | Accepted. The substitute tokenizer must never undercount and carries a claim limit; remaining input is probed | §3.2, P-6 |
| §5 of the review (P-7, P-8, P-9, lifecycle workload, file KMS) | Accepted. Latency objective, inventory search method, single-segment scope, a proposed pilot lifecycle workload, and the file KMS not qualifying by selection | P-7 to P-9, §3.6, §3.7 |
| R-1 assessment | Accepted. Allocation enforced; host free space monitored | §2, §3.4 |
| Unbound owner choices | Not repairable by the author; listed as owner questions | §7 |

## Edits

### P.2.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.1
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.2
````

### P.2.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md`.
````

### P.2.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` (the executable evidence specification).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` (the executable evidence specification).
````

### P.2.4 capacity

Was:

````text
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once | Author's reading of core §14.2; flagged for review (§7, item 1) |
````

Now:

````text
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), enforced as a filesystem quota or a dedicated volume, not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once. The host volume's free space is monitored as well, and ingestion stops if it falls below the reserve (D4 §16) | Author's reading of core §14.2; flagged for review (§7, item 1) |
````

### P.2.5 recovery

Was:

````text
| Recovery | The RPO and RTO targets of §14.2 apply to this instance as one site: the off-site copy of §3.5 is the second site | Core §12.4, §14.2, D-65, D-84 |
````

Now:

````text
| Recovery | Core §14.2 promises three things: no loss of acknowledged commits for **process** failure and for **single-node** failure, and a site-loss RPO of 15 minutes for the canonical store and 0 for the recovery log, with an RTO of 4 h. On a one-workstation instance, single-node failure loses the only copy, so the second promise needs a **secondary node** with synchronous copies (§3.5; D4 §14.3, reading R-10) | Core §12.4, §14.2, D-65, D-84 |
````

### P.2.6 tokenizer

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). The tokenizer used for context assembly (core §10.4) must be the model's actual tokenizer; where Codex does not expose it, the feasibility probe P-6 (§6) decides the conservative substitute | Per run |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Context assembly (core §10.4) uses the model's actual tokenizer when UPMS has it. Otherwise a **substitute that overestimates** is used, chosen by probe P-6, and every allowance it measures carries the claim limit "measured by a substitute tokenizer"; agreement on fixed texts alone does not qualify a substitute (D4 §10.8) | Per run |
````

### P.2.7 allocation

Was:

````text
| Allocated capacity | **OWNER**; proposed 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation fit within the rest at the pilot size by the estimates of D2 §11 | Proposed |
````

Now:

````text
| Allocated capacity | **OWNER**; proposed 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced as a quota or a dedicated volume. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; probe P-1 measures it) | Proposed |
````

### P.2.8 secondary node (F-G0-04)

Was:

````text
### 3.5 Off-site target for the recovery log and backups

D-65 and D-84 require a **synchronous off-site copy** of the recovery log ("its recovery point is zero"), and §14.2's site-loss RPO of 15 minutes for the canonical store requires its backups to leave the site too.

| Item | Binding | Status |
| --- | --- | --- |
| Off-site target | **OWNER**: a second machine reachable over SSH, or a cloud object store with conditional writes, or another place the owner controls. Its identity, region and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
| Recovery-log copy | Each log entry is acknowledged only when the off-site copy has made it durable (D4 §12.2) | Core §12.4 |
| Canonical and payload backups | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the host, copied off-site; rotation within 7 days (core §14.2) | Proposed |


````

Now:

````text
### 3.5 Secondary node and off-site copies

Core §14.2 and D-65 together require: no loss of acknowledged commits when the primary node is lost; a recovery log whose off-site copy is synchronous ("its recovery point is zero"); and canonical backups that survive the loss of the site. One secondary node off the primary's site meets all three.

| Item | Binding | Status |
| --- | --- | --- |
| Secondary node | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It runs a **synchronous PostgreSQL standby**, a **payload mirror** and the **recovery-log copy**, and receives the encrypted backups. Its identity, location and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
| Without a secondary node | The instance may run for development, but it cannot claim the single-node row of §14.2 and Gate 0 is not passed on it (D4 reading R-10) | — |
| Recovery-log copy | Each log entry is acknowledged only when the secondary has made it durable (D4 §14.2) | Core §12.4 |
| Payload mirror | Each payload object is acknowledged only when the secondary has made it durable (D4 §8.2) | Proposed |
| Backups | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the primary, stored on the secondary with payload and key-inventory snapshots at matching recovery cuts (D4 §14.3); rotation within 7 days (core §14.2) | Proposed |


````

### P.2.9 KMS and lifecycle workload

Was:

````text
### 3.6 Key management

Each deletion unit's payload is encrypted under its own data key, wrapped by a scope key in the KMS (annex R11). Per-unit cryptographic erasure is **not claimed** until the KMS is qualified (annex R11 item 3).

| Item | Binding | Status |
| --- | --- | --- |
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with its own storage and unseal key held off the host; (b) a cloud KMS in an account the owner controls; (c) a file-based key store on the same host, which is **not** a qualifying KMS and leaves per-unit erasure unclaimable for the life of the instance. The author proposes (a) for the pilot | Owner choice; blocks Gate 0 |
| Key cache | At most 60 s, with barrier invalidation before any new release (core §14.2) | Core |


````

Now:

````text
### 3.6 Key management

Each deletion unit's payload is encrypted under its own data key, wrapped by a scope key in the KMS (annex R11). Per-unit cryptographic erasure is **not claimed** until the KMS is qualified (annex R11 item 3).

| Item | Binding | Status |
| --- | --- | --- |
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with its own storage and unseal key held off the host; (b) a cloud KMS in an account the owner controls; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. The author proposes (a) for the pilot | Owner choice; blocks Gate 0 |
| Key cache | At most 60 s, with barrier invalidation before any new release (core §14.2) | Core |

### 3.7 Pilot lifecycle workload

Purge feasibility (P-9) and the aggregate purge case (T168) need a bound lifecycle workload and maintenance concurrency (annex R11 item 2); D2 §13's values are for a larger profile and do not bind the pilot. **OWNER** sets them; the author proposes, scaled to the pilot envelope:

| Item | Proposed pilot value |
| --- | --- |
| Deletions | 1% of event revisions per month, spread uniformly, with bursts of 1,000 deletions in an hour |
| Corrections and redactions | 0.5% of event revisions per month |
| Rebuilds | One full re-index and one embedding-model change per year |
| Maintenance concurrency | At most 2 concurrent merges, 1 purge rewrite and 1 rebuild per tier; purge has priority over merges |


````

### P.2.10 network exposure

Was:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account; the only outbound connections are to the off-site target (§3.5) and the KMS (§3.6) | Proposed |
````

Now:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account; the only outbound connections are to the secondary node (§3.5) and the KMS (§3.6) | Proposed |
````

### P.2.11 P-2 (F-G0-04)

Was:

````text
| P-2 Backup and restore | Base backup and write-ahead-log archive restore to a point; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; back up; destroy the cluster; restore off-site copies | Restore within the 4 h RTO; recovered position within 15 min of the loss |
````

Now:

````text
| P-2 Backup and restore, per fault class | Each fault class of D4 §14.3 recovers what it promises; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; commit and acknowledge new events, including payloads, after the last backup. **Node loss:** destroy every local copy on the primary (database, payload store, key inventory, local log, local backups) and promote the secondary. **Corruption:** restore to a recovery cut from the secondary's backups | Node loss loses no acknowledged commit or payload; corruption restores a consistent cut; both apply the log before serving; within the 4 h RTO |
````

### P.2.12 P-3 (F-G0-02)

Was:

````text
| P-3 Recovery log off-site | Synchronous append latency and outage behavior | Append entries through the D4 log writer to the off-site target; cut the network | Median and 95th-percentile acknowledgement latency recorded; during the cut, log-writing commits fail with `recovery_log_unavailable` and none is acknowledged; after it, a retry commits once |
````

Now:

````text
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2 | Append through the D4 log writer to the secondary; then (a) cut the network before the append, (b) drop the acknowledgement after a durable append, (c) crash after the local append and before replication, (d) crash after the off-site acknowledgement and before the commit | Latency recorded; (a) commits fail `recovery_log_unavailable`; (b) and (c) leave the commit in doubt, never acknowledged, and complete once when the secondary is reachable; (d) completes at start; in every case the canonical store and both log copies agree, and a restore from each resulting state applies the same entries |
````

### P.2.13 P-6 (F-G0-05)

Was:

````text
| P-6 Tokenizer | Which tokenizer measures the model's input for context assembly | Compare token counts the integration reports with counts from candidate tokenizers on fixed texts | A tokenizer within 2% of the reported counts, or a conservative overestimate factor recorded |
````

Now:

````text
| P-6 Tokenizer and remaining input | Whether UPMS can use the model's actual tokenizer, and whether Codex can tell an MCP server the remaining input | Check what the integration exposes; where the actual tokenizer is unavailable, compare candidate substitutes against the integration's reported counts on texts including code, Chinese and tool schemas | The actual tokenizer is used; or a substitute that **never undercounts** on the test texts is chosen and its claim limit recorded; whether remaining input is available is recorded (D4 §10.8) |
````

### P.2.14 P-7

Was:

````text
| P-7 Local processors | The language identifier, Chinese segmenter, English stemmer and embedding model run locally within the pilot latency targets | Download pinned versions; run them on fixed English, Chinese and mixed texts | Deterministic output for fixed inputs; recorded throughput |
````

Now:

````text
| P-7 Local processors | The language identifier, Chinese segmenter, English stemmer and embedding model run locally, deterministically, and within the latency the pilot targets leave for them | Download pinned versions; run them on fixed English, Chinese and mixed texts; measure per-span latency on the query path and throughput on the indexing path | Deterministic output for fixed inputs; query-path latency leaves the retrieval target of §14.2 (p95 ≤ 500 ms warm) achievable, with the margin recorded |
````

### P.2.15 P-8

Was:

````text
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable | Run the chosen KMS; exercise the D4 key-inventory operations | Unwrap denied when the KMS is down, with barriers still enforced; the key inventory lists every copy |
````

Now:

````text
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable; completeness of the key inventory | Run the chosen KMS; exercise the D4 key-inventory operations; then search every store, mirror, backup and cache for each test unit's wrapped-key identifier and ciphertext header, and compare with the inventory | Unwrap denied when the KMS is down, with barriers still enforced; every copy found is in the inventory, and none is missing from the search |
````

### P.2.16 P-9, P-10

Was:

````text
| P-9 Purge throughput | A segment rewrite at the bounded segment size fits the 24 h live-surface target under sustained ingestion | Rewrite the largest segment the D4 sizing rule allows while capturing at 1 event/s | Rewrite time and purge debt recorded; the sizing rule holds with margin |
````

Now:

````text
| P-9 Single-segment purge | A rewrite of the largest segment the D4 sizing rule allows fits the 24 h live-surface target with margin under sustained ingestion | Rewrite that segment while capturing at 1 event/s | Rewrite time and purge debt recorded. This sizes one segment only; the aggregate target under the lifecycle workload of §3.7 is T168's, not this probe's |
| P-10 Secondary node | The synchronous standby and payload mirror meet the barrier and capture latency targets | Run captures and barrier commits with the secondary bound | Capture acknowledgement and barrier acknowledgement (≤ 2 s) measured; promotion tested in P-2 |
````

### P.2.17 questions 2

Was:

````text
2. The four **OWNER** rows: disk encryption, capture path, off-site target, KMS; plus the capacity allocation and the agent-session grant.
````

Now:

````text
2. The **OWNER** rows: disk encryption, capture path, the secondary node, KMS, capacity allocation, the agent-session grant and the pilot lifecycle workload.
````

### P.2.18 questions 3, 4

Was:

````text
3. Approval to install PostgreSQL 16 and to download the pinned local processors, Python runtime and libraries named in the D4 specification, for probes P-1 to P-9.
````

Now:

````text
3. Approval to install PostgreSQL 16 and to download the pinned local processors, Python runtime and libraries named in the D4 specification, for probes P-1 to P-10.
4. The proposed decision D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`), on three inspection surfaces this slice uses.
````

### P.2.19 appendix

Was:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record.
````

Now:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; for revision 0.2, the Codex review of 0.1.
````
