# UPMS Pilot Profile Binding, Candidate 0.1

**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal.
**Date:** 6 November 2026
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; every other choice is the author's proposal under the owner's delegation ("Continue working autonomously … Leave questions for me to the end", 6 November 2026), which authorizes proposal work, not acceptance.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session. No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** core 6.21 §§14, 16, 18.1 and its retrieval-and-scale annex R15, R17 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); D2 1.7 (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); owner decisions D-121 and D-122 (`UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`).
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` (the executable evidence specification).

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
| Disk admission ("reserve max(2 GiB, 20% of capacity)") | **Capacity** means the storage allocated to this UPMS instance (§3.4), not the host volume. Read against the host volume, which is about 88% used, the reserve would exceed the free space and stop all nonessential ingestion at once | Author's reading of core §14.2; flagged for review (§7, item 1) |
| Recovery | The RPO and RTO targets of §14.2 apply to this instance as one site: the off-site copy of §3.5 is the second site | Core §12.4, §14.2, D-65, D-84 |

## 3. Instance bindings

### 3.1 Host

| Item | Binding | Status |
| --- | --- | --- |
| Host | The owner's workstation: x86-64, 32 hardware threads, 62 GiB RAM, one NVMe volume of 920 GB with about 113 GB free at the time of writing, Ubuntu 22.04.5 LTS | Observed by the author on 6 November 2026 (read-only checks); re-recorded at qualification |
| Disk encryption at rest | **OWNER**: whether the host volume is encrypted (for example LUKS). Searchable plaintext in indexes, and database columns that are not encrypted per unit, rely on it (core §14.3: "Searchable plaintext … remain sensitive") | Unknown |
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account; the only outbound connections are to the off-site target (§3.5) and the KMS (§3.6) | Proposed |
| Tenancy | One tenant, one human user (the owner), no groups, no agent principals (those are Slice 1a-team) | Core §16 (Slice 1a-core is single-user) |

### 3.2 Agent runtime

| Item | Binding | Status |
| --- | --- | --- |
| Integration | Codex CLI with UPMS as a stdio MCP server (core §14.1: "a local or self-hosted Codex integration using supported MCP interfaces") | Core |
| Codex build | `codex-cli 0.166.0` observed; the exact build is pinned at qualification and every qualification record names it | Observed; pinned later |
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). The tokenizer used for context assembly (core §10.4) must be the model's actual tokenizer; where Codex does not expose it, the feasibility probe P-6 (§6) decides the conservative substitute | Per run |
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
| Allocated capacity | **OWNER**; proposed 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation fit within the rest at the pilot size by the estimates of D2 §11 | Proposed |
| Free-space margin of the host | The instance refuses to start if the host volume has less free space than the allocated capacity still unused plus the reserve | Proposed |

### 3.5 Off-site target for the recovery log and backups

D-65 and D-84 require a **synchronous off-site copy** of the recovery log ("its recovery point is zero"), and §14.2's site-loss RPO of 15 minutes for the canonical store requires its backups to leave the site too.

| Item | Binding | Status |
| --- | --- | --- |
| Off-site target | **OWNER**: a second machine reachable over SSH, or a cloud object store with conditional writes, or another place the owner controls. Its identity, region and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
| Recovery-log copy | Each log entry is acknowledged only when the off-site copy has made it durable (D4 §12.2) | Core §12.4 |
| Canonical and payload backups | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the host, copied off-site; rotation within 7 days (core §14.2) | Proposed |

### 3.6 Key management

Each deletion unit's payload is encrypted under its own data key, wrapped by a scope key in the KMS (annex R11). Per-unit cryptographic erasure is **not claimed** until the KMS is qualified (annex R11 item 3).

| Item | Binding | Status |
| --- | --- | --- |
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with its own storage and unseal key held off the host; (b) a cloud KMS in an account the owner controls; (c) a file-based key store on the same host, which is **not** a qualifying KMS and leaves per-unit erasure unclaimable for the life of the instance. The author proposes (a) for the pilot | Owner choice; blocks Gate 0 |
| Key cache | At most 60 s, with barrier invalidation before any new release (core §14.2) | Core |

## 4. Product choices delegated to D4

Language and frameworks, schemas, serialization, libraries, analyzers, the embedding model, ranking weights and the KMS product are D4 choices (core §17.1). The D4 specification states them as **initial defaults** with the contracts each must meet; a replacement that meets the same contracts needs no profile revision, but it does need the evidence that depended on the replaced product to be rerun.

## 5. Values left unset

The values of D2 1.7 §§7.3, 10.3, 10.6 and 13 and annex R15's budgets stay proposals until the owner sets them **after calibration and before qualification** (D-120, D-122). That includes the error schedule's default `α_s = α / 2^s` and the declaration-defect bound of R15. This profile neither sets nor narrows them.

## 6. Gate 0 feasibility probes

Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. **None has been run.** Every probe below installs or downloads software or contacts another machine, which needs the owner's approval; none touches the owner's existing data.

| Probe | What it establishes | Procedure | Pass condition |
| --- | --- | --- | --- |
| P-1 Storage | PostgreSQL 16 installs and runs within the allocation, with checksums and synchronous commit | Install from the distribution's PostgreSQL repository; initialize a cluster in the UPMS data directory; run the D4 schema migrations on an empty database | Cluster starts; migrations apply; a crash (`kill -9`) after an acknowledged commit loses nothing |
| P-2 Backup and restore | Base backup and write-ahead-log archive restore to a point; restore time at the corpus envelope | Load a synthetic corpus at the §14.2 envelope; back up; destroy the cluster; restore off-site copies | Restore within the 4 h RTO; recovered position within 15 min of the loss |
| P-3 Recovery log off-site | Synchronous append latency and outage behavior | Append entries through the D4 log writer to the off-site target; cut the network | Median and 95th-percentile acknowledgement latency recorded; during the cut, log-writing commits fail with `recovery_log_unavailable` and none is acknowledged; after it, a retry commits once |
| P-4 Session identity | Whether the Codex build gives each session a model context not shared with others, and what an MCP server can observe of it | Start, resume, compact and fork Codex sessions with a probe MCP server that records its process, environment and MCP handshake data, without content | A stable, unforgeable session key is found, and resume and compaction keep it while separate sessions differ; otherwise the conservative rule of core §8.2 is bound |
| P-5 Capture path | What content an MCP server receives, and whether a session-log adapter can read turns with their speaker and input mode | Inspect, with the owner's consent, the structure (not the content) of Codex's local session records; run a probe adapter on a test session | The owner can choose §3.2's capture option with a known coverage statement |
| P-6 Tokenizer | Which tokenizer measures the model's input for context assembly | Compare token counts the integration reports with counts from candidate tokenizers on fixed texts | A tokenizer within 2% of the reported counts, or a conservative overestimate factor recorded |
| P-7 Local processors | The language identifier, Chinese segmenter, English stemmer and embedding model run locally within the pilot latency targets | Download pinned versions; run them on fixed English, Chinese and mixed texts | Deterministic output for fixed inputs; recorded throughput |
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable | Run the chosen KMS; exercise the D4 key-inventory operations | Unwrap denied when the KMS is down, with barriers still enforced; the key inventory lists every copy |
| P-9 Purge throughput | A segment rewrite at the bounded segment size fits the 24 h live-surface target under sustained ingestion | Rewrite the largest segment the D4 sizing rule allows while capturing at 1 event/s | Rewrite time and purge debt recorded; the sizing rule holds with margin |

## 7. Questions this text leaves open

1. Whether "capacity" in core §14.2's disk-admission row may be read as the allocated capacity (§2). If not, the row needs a D3 clarification, since the host volume cannot satisfy it.
2. The four **OWNER** rows: disk encryption, capture path, off-site target, KMS; plus the capacity allocation and the agent-session grant.
3. Approval to install PostgreSQL 16 and to download the pinned local processors, Python runtime and libraries named in the D4 specification, for probes P-1 to P-9.

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of the core, D1 and D2 texts. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record.
- **Observed facts:** the host figures of §3.1 and the Codex build number, from read-only commands on 6 November 2026. No software was installed, no probe was run, and no realized result was produced.
