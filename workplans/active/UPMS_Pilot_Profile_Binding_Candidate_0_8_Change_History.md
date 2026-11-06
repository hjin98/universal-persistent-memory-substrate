# UPMS Pilot Profile Binding, Change History (Candidate 0.7 → 0.8)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.8 records the owner's decisions D-125 to D-130 (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`), and corrects the companion versions. Each replaced passage is quoted verbatim; applied in order to 0.7, the edits give 0.8 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_8.md` | `c7ad614bbd95be4852bd008ea8dd6ef9bb06a1c6910c1aa1f1ec09595fd1c295` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-125 to D-130 | OWNER rows answered or narrowed to what the owner must still name | §3.1, §3.2, §3.4 to §3.7 |
| Probes | Results of P-1, P-4 to P-7 and P-9; P-6 failure routed to D3 as SC-P6-01; ONNX Runtime telemetry disabled; short socket path | §3.1 to §3.4, §6, §7 |
| Editorial | Companions named their 0.7 versions | Header |

## Edits

### P.8.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.7
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.8
````

### P.8.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_7_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.6 followed the Codex reviews of 0.1 to 0.5; revision 0.7 follows the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS), whose F-G0-29 the D4 specification now meets, keeping this profile's claim that the family constraints apply unchanged. Revision 0.8 records the owner's decisions D-125 to D-130 on the **OWNER** rows (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and the results of probes P-1, P-4 to P-7 and P-9 (`UPMS_Gate0_Probe_Results_2026-11-06.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_8_Change_History.md`.
````

### P.8.3 Status

Was:

````text
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; every other choice is the author's proposal under the owner's delegation ("Continue working autonomously … Leave questions for me to the end", 6 November 2026), which authorizes proposal work, not acceptance.
````

Now:

````text
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; rows marked **Decided (D-n)** carry the owner's decision of 6 November 2026 ("I accept all. Proceed.") and say what it still leaves open; every other choice is the author's proposal under the owner's delegation, which authorizes proposal work, not acceptance.
````

### P.8.4 Companions (stale versions)

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` (the executable evidence specification).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` (the executable evidence specification), `UPMS_Gate0_Probe_Results_2026-11-06.md` (probe results) and `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06.md` (SC-P6-01, from P-6).
````

### P.8.5 Host

Was:

````text
| Host | The owner's workstation: x86-64, 32 hardware threads, 62 GiB RAM, one NVMe volume of 920 GB with about 113 GB free at the time of writing, Ubuntu 22.04.5 LTS | Observed by the author on 6 November 2026 (read-only checks); re-recorded at qualification |
````

Now:

````text
| Host | The owner's workstation: x86-64, 32 hardware threads, 62 GiB RAM, one NVMe volume of 920 GB with about 112 GB free on 6 November 2026, Ubuntu 22.04.5 LTS. UPMS runs as the owner's operating-system user without root: PostgreSQL 16 and Python 3.12 from a pinned conda-forge environment (P-1; `probes/gate0/conda-explicit.txt`) | Observed by the author on 6 November 2026; re-recorded at qualification |
````

### P.8.6 Disk encryption (D-127)

Was:

````text
| Disk encryption at rest | **OWNER**: whether the host volume is encrypted (for example LUKS). Searchable plaintext in indexes, and database columns that are not encrypted per unit, rely on it (core §14.3: "Searchable plaintext … remain sensitive") | Unknown |
````

Now:

````text
| Disk encryption at rest | **Decided (D-127):** the storage holding UPMS data is encrypted at rest. **Not yet carried out:** the root volume is plain ext4, with no device-mapper volume. The author proposes a dedicated 64 GiB LUKS2 volume mounted as the UPMS data directory, which meets §3.4 and D-127 together; swap and temporary files remain a residual for the owner. Searchable plaintext in indexes, and database columns that are not encrypted per unit, rely on it (core §14.3: "Searchable plaintext … remain sensitive"). No real memory content is stored before it is done | Owner action; blocks Gate 0 |
````

### P.8.7 Network exposure (P-7 telemetry)

Was:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account; the only outbound connections are to the secondary node (§3.5) and the KMS (§3.6) | Proposed |
````

Now:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account, under a short path (a socket path is limited to 107 bytes; for example `$XDG_RUNTIME_DIR/upms/`), and PostgreSQL listens on a socket only. The only outbound connections are to the secondary node (§3.5) and the KMS (§3.6). Every process runs with `ORT_DISABLE_TELEMETRY=1`, since ONNX Runtime otherwise connects to `mobile.events.data.microsoft.com` (P-7); a qualification case denies all other egress and fails on any attempt | Proposed |
````

### P.8.8 Codex build

Was:

````text
| Codex build | `codex-cli 0.166.0` observed; the exact build is pinned at qualification and every qualification record names it | Observed; pinned later |
````

Now:

````text
| Codex build | `codex-cli 0.166.0` observed with model `gpt-6.1-sol` in P-4; the exact build is pinned at qualification and every qualification record names it. Codex calls tools from an internal code cell, so a UPMS result reaches the model through that cell's output (P-6) | Observed; pinned later |
````

### P.8.9 Model row (P-6)

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). Probe P-6 establishes which applies; if neither, no allocation can be measured and **no agent-facing read** is available (D4 §10.10) | Per run |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). **P-6 found neither:** the model's tokenizer is not public, Codex reports no remaining input and offers no per-input reservation, so under D4 §10.10 **no agent-facing read** is available with Codex 0.166.0. Under D-131 this is routed to D3 as SC-P6-01, whose recommended turn-scoped rule would change this row once ratified | Per run; blocked by SC-P6-01 |
````

### P.8.10 Session identity (P-4)

Was:

````text
| Session identity | Decided by probe P-4: either one session per Codex session whose model context is shown not to be shared, with resume and compaction continuing it and a fork treated as sharing its parent's context, or all of the owner's agent sessions counted as one (core §8.2) | Gate 0 evidence |
````

Now:

````text
| Session identity | **From P-4:** one UPMS session per Codex thread, keyed by the `_meta.sessionId` and `threadId` that Codex sends with every tool call over the server's private stdio pipe; resume keeps it; a fork gets a new thread identity with `forked_from_thread_id` and is treated as sharing its parent's context; separate sessions differ (core §8.2). **Not yet shown:** that compaction keeps the key, and that the agent's code cell cannot set `_meta`; until both are shown, the conservative rule of core §8.2 (all of the owner's agent sessions counted as one) applies to any guarantee that depends on unshared context | Gate 0 evidence (P-4), residuals open |
````

### P.8.11 Capture path (D-129, P-5)

Was:

````text
| Capture path | **OWNER**, after probe P-5: (a) **MCP-only**: UPMS captures only what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap; or (b) **MCP plus a session-log capture adapter** that reads Codex's local session records and captures each turn, users' text as class R and agents' text as class M (core §7.1). Option (b) is needed for the annex's "captured turns" (R7.2 case 2); option (a) is simpler and reports its gap honestly | Owner choice |
````

Now:

````text
| Capture path | **Decided (D-129):** chosen after P-5, which has run. Coverage of each option: (a) **MCP-only** captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap, since an MCP server never receives user turns; (b) **MCP plus a session-log capture adapter** reads Codex's local session records, which hold every turn with its speaker and tag each content item's provenance (`user`, `tool`, `harness`, …), so the owner's typed text is captured as class R and the agent's output as class M (core §7.1), while input mode (typed, pasted or dictated) is not available. The record format is internal to Codex, so the adapter is pinned to the Codex build, and it captures only sessions whose working directory is under a configured project root, since the records cover all of the owner's Codex work. Option (b) is needed for the annex's "captured turns" (R7.2 case 2). The author recommends (b) | **OWNER** chooses (a) or (b) |
````

### P.8.12 Session grant (D-129)

Was:

````text
| Destructive operations from agent sessions | The default session grant (D4 specification §7.2) gives agent sessions `read` and `write` on the owner's personal scope; deletion, redaction and corrections of records the session did not write need the owner's direct entry through the UPMS command line, unless the owner widens the grant. **OWNER** confirms or widens | Proposed default |
````

Now:

````text
| Destructive operations from agent sessions | The default session grant (D4 specification §7.2) gives agent sessions `read` and `write` on the owner's personal scope; deletion, redaction and corrections of records the session did not write need the owner's direct entry through the UPMS command line, unless the owner widens the grant | **Decided (D-129):** default kept |
````

### P.8.13 Canonical store (P-1)

Was:

````text
| Canonical records, E0 and E2 | PostgreSQL 16 (core §14.3 initial default), one cluster for this instance, with `wal_level=replica`, synchronous commit on, data checksums on | Proposed; installation needs the owner's approval (P-1) |
````

Now:

````text
| Canonical records, E0 and E2 | PostgreSQL 16 (core §14.3 initial default), one cluster for this instance, with `wal_level=replica`, synchronous commit on, data checksums on | Proposed; installation authorized (D-130); rootless conda-forge build 16.15 exercised by P-1 |
````

### P.8.14 Similarity index (P-7)

Was:

````text
| A similarity index | A local multilingual sentence-embedding model run on the host, with an exact (flat) nearest-neighbour index per segment; a local processor, so no content leaves the host | Proposed; the model's download needs the owner's approval (P-7) |
````

Now:

````text
| A similarity index | A local multilingual sentence-embedding model run on the host, with an exact (flat) nearest-neighbour index per segment; a local processor, so no content leaves the host | Proposed; downloaded under D-130 at revision `614241f622f53c4eeff9890bdc4f31cfecc418b3` (`onnx/model.onnx` SHA-256 `ca456c06…a6bc8665`); deterministic and within latency in P-7 |
````

### P.8.15 Capacity (D-127)

Was:

````text
| Allocated capacity | **OWNER**; proposed 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced as a quota or a dedicated volume. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; probe P-1 measures it) | Proposed |
````

Now:

````text
| Allocated capacity | **Decided (D-127):** 64 GiB for the UPMS data directory (canonical store, payloads, indexes and local backups), giving a disk-admission reserve of 12.8 GiB, enforced as a quota or a dedicated volume. The corpus envelope of §14.2 is 10 GiB of protected payloads; indexes, the write-ahead log and one local backup generation are estimated to fit within the rest at the pilot size by D2 §11 (an estimate; P-1 measured 2.0 bytes of table per payload byte for small rows, which does not yet include indexes) | Decided; not yet provisioned |
````

### P.8.16 Secondary node (D-125)

Was:

````text
| Secondary node and services | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It hosts two **separate services with separate endpoints**: the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy**; plus a copy of the **KMS state** (D4 §15) and the encrypted backups. The owner states whether the two services share a failure domain (one machine and one network path do). Only an outage of the log copy alone keeps captures and recall going (core §12.4); an outage of the data replica, or of both, withholds acknowledgement and release (core §13; D4 §14.3). Placing the log copy on a third location, such as an object store with conditional writes, removes the shared failure domain. Identities, locations and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
````

Now:

````text
| Secondary node and services | **Decided in direction (D-125)**, with the recovery-log copy on a third location if practical: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It hosts two **separate services with separate endpoints**: the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy**; plus a copy of the **KMS state** (D4 §15) and the encrypted backups. The owner states whether the two services share a failure domain (one machine and one network path do). Only an outage of the log copy alone keeps captures and recall going (core §12.4); an outage of the data replica, or of both, withholds acknowledgement and release (core §13; D4 §14.3). Placing the log copy on a third location, such as an object store with conditional writes, removes the shared failure domain. Identities, locations and retention are recorded; credentials are entered by the owner and never stored in the repository | **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10 |
````

### P.8.17 KMS (D-126)

Was:

````text
| KMS | **OWNER**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. The author proposes (a). Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | Owner choice; blocks Gate 0 |
````

Now:

````text
| KMS | **Decided (D-126): option (a)**, from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **OWNER** names where the unseal material and recovery credentials are kept; blocks Gate 0 and P-8 |
````

### P.8.18 Lifecycle workload (D-128)

Was:

````text
Purge feasibility (P-9) and the aggregate purge case (T168) need a bound lifecycle workload and maintenance concurrency (annex R11 item 2); D2 §13's values are for a larger profile and do not bind the pilot. **OWNER** sets them; the author proposes, scaled to the pilot envelope:
````

Now:

````text
Purge feasibility (P-9) and the aggregate purge case (T168) need a bound lifecycle workload and maintenance concurrency (annex R11 item 2); D2 §13's values are for a larger profile and do not bind the pilot. **Decided (D-128)** as the author proposed, scaled to the pilot envelope:
````

### P.8.19 Lifecycle table header

Was:

````text
| Item | Proposed pilot value |
````

Now:

````text
| Item | Pilot value (D-128) |
````

### P.8.20 §6 status

Was:

````text
Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. **None has been run.** Every probe below installs or downloads software or contacts another machine, which needs the owner's approval; none touches the owner's existing data.
````

Now:

````text
Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of MCP principal, session and capture-path feasibility for the bound Codex build. The owner authorized all ten probes (D-130). **P-1, P-4, P-5, P-6, P-7 and P-9 ran on 6 November 2026** on synthetic data (results in `UPMS_Gate0_Probe_Results_2026-11-06.md`): P-1, P-5 and P-7 met their conditions (P-1 without D4 migrations, which do not yet exist); P-4 met them for start, resume, fork and separate sessions, with compaction and `_meta` protection open; P-9 met them on a proxy segment; **P-6 did not**, which SC-P6-01 routes to D3. **P-2, P-3, P-8 and P-10 have not run**: they need the secondary node and the KMS made concrete (D-125, D-126). No probe touches the owner's memory content; P-5 reads the structure, not the content, of Codex's session records.
````

### P.8.21 P-1 procedure

Was:

````text
| P-1 Storage | PostgreSQL 16 installs and runs within the allocation, with checksums and synchronous commit | Install from the distribution's PostgreSQL repository;
````

Now:

````text
| P-1 Storage | PostgreSQL 16 installs and runs within the allocation, with checksums and synchronous commit | Install PostgreSQL 16 without root from the pinned conda-forge environment;
````

### P.8.22 §7 open questions

Was:

````text
## 7. Questions this text leaves open

1. Whether "capacity" in core §14.2's disk-admission row may be read as the allocated capacity (§2). If not, the row needs a D3 clarification, since the host volume cannot satisfy it.
2. The **OWNER** rows: disk encryption, capture path, the secondary node, the KMS **with its state recovery and the credentials needed to recover the recovery-log key**, capacity allocation, the agent-session grant and the pilot lifecycle workload.
3. Approval to install PostgreSQL 16 and to download the pinned local processors, Python runtime and libraries named in the D4 specification, for probes P-1 to P-10.
4. The proposed decision D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`), on three inspection surfaces this slice uses.
5. If probe P-6 shows that Codex cannot report remaining input or reserve one allocation per model input, **every agent-facing read** is unavailable with Codex: whether to accept that, or to ask D2 and D3 for a different context rule under the memory-service profile.


````

Now:

````text
## 7. Questions this text leaves open

1. Whether "capacity" in core §14.2's disk-admission row may be read as the allocated capacity (§2). If not, the row needs a D3 clarification, since the host volume cannot satisfy it.
2. **Owner actions and names still needed:** the secondary machine, its site, endpoints and failure domains (D-125); where the KMS unseal material and recovery credentials are kept (D-126); the encrypted 64 GiB UPMS volume (D-127); and the capture option (D-129).
3. **SC-P6-01** (P-6): the context-allocation rule of core §10.4 and §14.2 cannot be realized with Codex 0.166.0; D3, with D2, must revise it before any agent-facing read is available.
4. The P-4 residuals: whether compaction keeps the session key, and whether the agent's code cell can set `_meta`.


````

### P.8.23 Appendix A observed facts

Was:

````text
- **Observed facts:** the host figures of §3.1 and the Codex build number, from read-only commands on 6 November 2026. No software was installed, no probe was run, and no realized result was produced.
````

Now:

````text
- **Observed facts:** the host figures of §3.1 and the Codex build number, from read-only commands on 6 November 2026; the probe results of §6, from the probes run that day on synthetic data, as recorded in `UPMS_Gate0_Probe_Results_2026-11-06.md`.
````
