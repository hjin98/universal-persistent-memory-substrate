# UPMS Pilot Profile Binding, Candidate 0.7

**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_7_Change_History.md`.
**Date:** 6 November 2026
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; every other choice is the author's proposal under the owner's delegation ("Continue working autonomously … Leave questions for me to the end", 6 November 2026), which authorizes proposal work, not acceptance.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session. No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** core 6.21 §§14, 16, 18.1 and its retrieval-and-scale annex R15, R17 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); D2 1.7 (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); owner decisions D-121 and D-122 (`UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`).
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` (the executable evidence specification).

---

## 1. What a bound profile is, and what this one binds

Core 6.21 defines an architecture family; §14 says "the profile below binds the pilot instance with configurable defaults, and evidence applies only to the instance it exercised". Gate 0 requires a **bound profile** (core §16). This text separates three kinds of binding, following the core's own split (§14.2, §14.3, §17.1):

| Kind | Meaning | Who changes it | Where |
| --- | --- | --- | --- |
| **Family constraint** | A value or rule the core or annex fixes for the pilot; this text only restates which instance satisfies it | The owning D3 text, through review and ratification | §2 |
| **Instance binding** | The concrete host, runtime, product and resource choices of this pilot instance; evidence is bound to them | The owner, or the author where the core delegates the product (§17.1), recorded as a new profile revision | §3, §4 |
| **Unset value** | A value D2 and D-122 leave to the owner after calibration | The owner, after calibration and before qualification | §5 |

A change to an instance binding invalidates only the evidence that depends on it (core §14.2). Every evaluation and qualification record attaches the profile revision it ran under.

## 2. Family constraints restated

The pilot parameters of core 6.21 §14.2 and annex R15 apply **unchanged**. This profile adds no relaxation and no tightening, with three instance clarifications that the core leaves to the instance:

| Row | Instance clarification | Basis |
| --- | --- | --- |
| Pilot languages | English (`en`) and Simplified Chinese (`zh-Hans`). Traditional Chinese and every other language are stored, cited and retrieved by character n-grams and embeddings, with structuring reported as unavailable | D-121; core §5.9 |
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), enforced as a filesystem quota or a dedicated volume, not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once. The host volume's free space is monitored as well, and ingestion stops if it falls below the reserve (D4 §16) | Author's reading of core §14.2; flagged for review (§7, item 1) |
| Recovery | Core §14.2 promises three things: no loss of acknowledged commits for **process** failure and for **single-node** failure, and a site-loss RPO of 15 minutes for the canonical store and 0 for the recovery log, with an RTO of 4 h. On a one-workstation instance, single-node failure loses the only copy, so the second promise needs a **secondary node** with synchronous copies (§3.5; D4 §14.3, reading R-10) | Core §12.4, §14.2, D-65, D-84 |

## 3. Instance bindings

### 3.1 Host

| Item | Binding | Status |
| --- | --- | --- |
| Host | The owner's workstation: x86-64, 32 hardware threads, 62 GiB RAM, one NVMe volume of 920 GB with about 113 GB free at the time of writing, Ubuntu 22.04.5 LTS | Observed by the author on 6 November 2026 (read-only checks); re-recorded at qualification |
| Disk encryption at rest | **OWNER**: whether the host volume is encrypted (for example LUKS). Searchable plaintext in indexes, and database columns that are not encrypted per unit, rely on it (core §14.3: "Searchable plaintext … remain sensitive") | Unknown |
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account; the only outbound connections are to the secondary node (§3.5) and the KMS (§3.6) | Proposed |
| Tenancy | One tenant, one human user (the owner), no groups, no agent principals (those are Slice 1a-team) | Core §16 (Slice 1a-core is single-user) |

### 3.2 Agent runtime

| Item | Binding | Status |
| --- | --- | --- |
| Integration | Codex CLI with UPMS as a stdio MCP server (core §14.1: "a local or self-hosted Codex integration using supported MCP interfaces") | Core |
| Codex build | `codex-cli 0.166.0` observed; the exact build is pinned at qualification and every qualification record names it | Observed; pinned later |
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). Probe P-6 establishes which applies; if neither, no allocation can be measured and **no agent-facing read** is available (D4 §10.10) | Per run |
| Session identity | Decided by probe P-4: either one session per Codex session whose model context is shown not to be shared, with resume and compaction continuing it and a fork treated as sharing its parent's context, or all of the owner's agent sessions counted as one (core §8.2) | Gate 0 evidence |
| Capture path | **OWNER**, after probe P-5: (a) **MCP-only**: UPMS captures only what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap; or (b) **MCP plus a session-log capture adapter** that reads Codex's local session records and captures each turn, users' text as class R and agents' text as class M (core §7.1). Option (b) is needed for the annex's "captured turns" (R7.2 case 2); option (a) is simpler and reports its gap honestly | Owner choice |
| Destructive operations from agent sessions | The default session grant (D4 specification §7.2) gives agent sessions `read` and `write` on the owner's personal scope; deletion, redaction and corrections of records the session did not write need the owner's direct entry through the UPMS command line, unless the owner widens the grant. **OWNER** confirms or widens | Proposed default |

### 3.3 Canonical store, payloads and indexes

| Item | Binding | Status |
| --- | --- | --- |
| Canonical records, E0 and E2 | PostgreSQL 16 (core §14.3 initial default), one cluster for this instance, with `wal_level=replica`, synchronous commit on, data checksums on | Proposed; installation needs the owner's approval (P-1) |
| Protected payloads | An object store with put-if-absent semantics: a local directory store behind the D4 object-store interface, one object per deletion unit, encrypted per unit (§3.6). An S3-compatible server is a later option | Proposed |
| E1 lexical index | Positional postings in PostgreSQL tables partitioned by segment, under the versioned analyzer of D4 §9; per-segment term dictionaries are the pruning summaries (annex R2 first-product default) | Proposed (D4 product choice, core §17.1) |
| A similarity index | A local multilingual sentence-embedding model run on the host, with an exact (flat) nearest-neighbour index per segment; a local processor, so no content leaves the host | Proposed; the model's download needs the owner's approval (P-7) |
| Processors | Only local processors are bound: the analyzers, the language identifier and the embedding model. **No external processor is bound**, so external model calls, external embedding and translation services are denied for every scope (core §7.4, §14.2) | Proposed |

### 3.4 Capacity

| Item | Binding | Status |
| --- | --- | --- |
| Allocated capacity | **OWNER**; proposed 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced as a quota or a dedicated volume. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; probe P-1 measures it) | Proposed |
| Free-space margin of the host | The instance refuses to start if the host volume has less free space than the allocated capacity still unused plus the reserve | Proposed |

### 3.5 Secondary node and off-site copies

Core §14.2 and D-65 together require: no loss of acknowledged commits when the primary node is lost; a recovery log whose off-site copy is synchronous ("its recovery point is zero"); and canonical backups that survive the loss of the site. One secondary node off the primary's site meets all three.

| Item | Binding | Status |
| --- | --- | --- |
| Secondary node and services | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It hosts two **separate services with separate endpoints**: the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy**; plus a copy of the **KMS state** (D4 §15) and the encrypted backups. The owner states whether the two services share a failure domain (one machine and one network path do). Only an outage of the log copy alone keeps captures and recall going (core §12.4); an outage of the data replica, or of both, withholds acknowledgement and release (core §13; D4 §14.3). Placing the log copy on a third location, such as an object store with conditional writes, removes the shared failure domain. Identities, locations and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
| Without a secondary node | The instance may run for development, but it cannot claim the single-node row of §14.2 and Gate 0 is not passed on it (D4 reading R-10) | — |
| Recovery-log copy | Each log entry is acknowledged only when the secondary has made it durable (D4 §14.2) | Core §12.4 |
| Payload mirror | Each payload object is acknowledged only when the secondary has made it durable (D4 §8.2) | Proposed |
| Backups | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the primary, stored on the secondary with payload and key-inventory snapshots at matching recovery cuts (D4 §14.3); rotation within 7 days (core §14.2) | Proposed |

### 3.6 Key management

Each deletion unit's payload is encrypted under its own data key, wrapped by a scope key in the KMS (annex R11). Per-unit cryptographic erasure is **not claimed** until the KMS is qualified (annex R11 item 3).

| Item | Binding | Status |
| --- | --- | --- |
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. The author proposes (a). Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | Owner choice; blocks Gate 0 |
| Key cache | At most 60 s, with barrier invalidation before any new release (core §14.2) | Core |

### 3.7 Pilot lifecycle workload

Purge feasibility (P-9) and the aggregate purge case (T168) need a bound lifecycle workload and maintenance concurrency (annex R11 item 2); D2 §13's values are for a larger profile and do not bind the pilot. **OWNER** sets them; the author proposes, scaled to the pilot envelope:

| Item | Proposed pilot value |
| --- | --- |
| Deletions | 1% of event revisions per month, spread uniformly, with bursts of 1,000 deletions in an hour |
| Corrections and redactions | 0.5% of event revisions per month |
| Rebuilds | One full re-index and one embedding-model change per year |
| Maintenance concurrency | At most 2 concurrent merges, 1 purge rewrite and 1 rebuild per tier; purge has priority over merges |

## 4. Product choices delegated to D4

Language and frameworks, schemas, serialization, libraries, analyzers, the embedding model, ranking weights and the KMS product are D4 choices (core §17.1). The D4 specification states them as **initial defaults** with the contracts each must meet; a replacement that meets the same contracts needs no profile revision, but it does need the evidence that depended on the replaced product to be rerun.

## 5. Values left unset

The values of D2 1.7 §§7.3, 10.3, 10.6 and 13 and annex R15's budgets stay proposals until the owner sets them **after calibration and before qualification** (D-120, D-122). That includes the error schedule's default `α_s = α / 2^s` and the declaration-defect bound of R15. This profile neither sets nor narrows them.

## 6. Gate 0 feasibility probes

Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. **None has been run.** Every probe below installs or downloads software or contacts another machine, which needs the owner's approval; none touches the owner's existing data.

| Probe | What it establishes | Procedure | Pass condition |
| --- | --- | --- | --- |
| P-1 Storage | PostgreSQL 16 installs and runs within the allocation, with checksums and synchronous commit | Install from the distribution's PostgreSQL repository; initialize a cluster in the UPMS data directory; run the D4 schema migrations on an empty database | Cluster starts; migrations apply; a crash (`kill -9`) after an acknowledged commit loses nothing |
| P-2 Backup and restore, per fault class | Each fault class of D4 §14.3 recovers what it promises; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; commit and acknowledge new events, including payloads, after the last backup. **Node loss:** destroy every local copy on the primary (database, payload store, key inventory, local log, local backups **and the local KMS state**) and promote the secondary. **Corruption:** restore to a recovery cut from the secondary's backups | Node loss loses no acknowledged commit or payload, and every restored payload **decrypts** with the surviving KMS state; corruption restores a consistent cut; both apply the log before serving; within the 4 h RTO |
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2, under each outage of D4 §14.3's service matrix | Append through the D4 log writer to the log copy; then (a) stop only the log-copy service, (b) stop only the data replica, (c) cut the shared network path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) lose the local log after an off-site append; (g) report a durability failure after a complete local write; (h) tear the local tail; (i) stop the log copy between the canonical commit and the `commit` decision; during (a) to (c), run captures and recall | Latency recorded; (a) log-writing operations return `pending` while captures and recall continue; (b) and (c) captures return `replica_unavailable` and recall `release_unavailable`, with nothing acknowledged or released without its copies; (d) to (i) every operation entry is decided exactly once after reconciliation, and nothing is acknowledged before its `commit` decision; the canonical store and both log copies agree, and a restore from each resulting state decides and applies the same entries |
| P-4 Session identity | Whether the Codex build gives each session a model context not shared with others, and what an MCP server can observe of it | Start, resume, compact and fork Codex sessions with a probe MCP server that records its process, environment and MCP handshake data, without content | A stable, unforgeable session key is found, and resume and compaction keep it while separate sessions differ; otherwise the conservative rule of core §8.2 is bound |
| P-5 Capture path | What content an MCP server receives, and whether a session-log adapter can read turns with their speaker and input mode | Inspect, with the owner's consent, the structure (not the content) of Codex's local session records; run a probe adapter on a test session | The owner can choose §3.2's capture option with a known coverage statement |
| P-6 Tokenizer, remaining input and assembly | Whether UPMS can use the model's actual tokenizer or the byte bound; whether Codex can tell an MCP server the remaining input; and whether the integration can reserve one allocation per model input and pass it to every read of that input | Check what the integration exposes; establish from the model provider's documentation or the tokenizer itself whether the model's tokenizer is byte-level BPE; compare the byte bound with reported counts on texts including code, Chinese and tool schemas as a sanity check, not as the justification; observe whether Codex issues several UPMS reads for one model input, concurrently or in sequence | The actual tokenizer, or the byte bound with its byte-level premise documented; whether remaining input and per-input reservation are available is recorded. If either is unavailable, **every agent-facing read** is recorded as unavailable with Codex (D4 §10.10, reading R-9) |
| P-7 Local processors | The language identifier, Chinese segmenter, English stemmer and embedding model run locally, deterministically, and within the latency the pilot targets leave for them | Download pinned versions; run them on fixed English, Chinese and mixed texts; measure per-span latency on the query path and throughput on the indexing path | Deterministic output for fixed inputs; query-path latency leaves the retrieval target of §14.2 (p95 ≤ 500 ms warm) achievable, with the margin recorded |
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable; completeness of the key inventory | Run the chosen KMS; exercise the D4 key-inventory operations; then search every store, mirror, backup and cache for each test unit's wrapped-key identifier and ciphertext header, and compare with the inventory | Unwrap denied when the KMS is down, with barriers still enforced; every copy found is in the inventory, and none is missing from the search |
| P-9 Single-segment purge | A rewrite of the largest segment the D4 sizing rule allows fits the 24 h live-surface target with margin under sustained ingestion | Rewrite that segment while capturing at 1 event/s | Rewrite time and purge debt recorded. This sizes one segment only; the aggregate target under the lifecycle workload of §3.7 is T168's, not this probe's |
| P-10 Secondary node | The synchronous standby and payload mirror meet the barrier and capture latency targets | Run captures and barrier commits with the secondary bound | Capture acknowledgement and barrier acknowledgement (≤ 2 s) measured; promotion tested in P-2 |

## 7. Questions this text leaves open

1. Whether "capacity" in core §14.2's disk-admission row may be read as the allocated capacity (§2). If not, the row needs a D3 clarification, since the host volume cannot satisfy it.
2. The **OWNER** rows: disk encryption, capture path, the secondary node, the KMS **with its state recovery and the credentials needed to recover the recovery-log key**, capacity allocation, the agent-session grant and the pilot lifecycle workload.
3. Approval to install PostgreSQL 16 and to download the pinned local processors, Python runtime and libraries named in the D4 specification, for probes P-1 to P-10.
4. The proposed decision D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`), on three inspection surfaces this slice uses.
5. If probe P-6 shows that Codex cannot report remaining input or reserve one allocation per model input, **every agent-facing read** is unavailable with Codex: whether to accept that, or to ask D2 and D3 for a different context rule under the memory-service profile.

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of the core, D1 and D2 texts. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 to 0.4.
- **Observed facts:** the host figures of §3.1 and the Codex build number, from read-only commands on 6 November 2026. No software was installed, no probe was run, and no realized result was produced.
