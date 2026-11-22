# UPMS Gate 0 Readiness Assessment, Revision 2, 22 November 2026

22 November 2026 · written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Continue." · **proposal and evidence summary, not authority**: it accepts nothing, waives nothing and passes no gate. Each "proposed" item below is for the owner's decision.

**Revision 2** repairs Astra's NO-PASS of revision 1 (`UPMS_Gate0_Readiness_And_P1_Migration_Probe_Astra_Review.md`, SHA-256 `d4b545cd882f8427a0de2906b0341d5fabfd2c40e5a99aa19d255a3da0020c4a`). Revision 1 (`UPMS_Gate0_Readiness_Assessment_2026-11-22.md`, `ea573a92e36591cda15f91d6b577d86593c61673e8b22e1b3b1498ab9c5d2586`) is kept unchanged. The changes, by finding:

| Finding | Change |
| --- | --- |
| F-G0P1-01 (high) | Annex R18's two Gate 0 obligations, KMS feasibility for per-unit keys and purge-rewrite throughput at the pilot size, are added as row 18, and §3.4 is rewritten around them |
| F-G0P1-02, F-G0P1-03 (probe) | §3.1 states the probe's catalog check as equality of a selected projection, and its interruption count as rounds recovered below version 5; the probe and its README row are repaired to match |
| F-G0P1-04 | §5 discloses the probe's development runs |
| F-G0P1-05 | Row 1 cites core §18.1's named owners and D-138's direction-only acceptance |
| F-G0P1-06 | §4 keeps the open findings as limits of the evidence, not as items unrelated to it |
| Astra's §4 | §3.5 and §3.6 take Astra's distinctions: historical against current evidence for P-13, and a scheduling decision against empirical closure for SC-P6-01 |

**Purpose.** This record checks every Gate 0 closure item against the evidence recorded so far. It names what is met, what remains, and which remaining items need the owner's decision rather than another run.

**Governing text.**
- **Core 6.29 §16**, "Gate 0" row (`UPMS_Architecture_Manual_Review_Candidate_6_29.md`, `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b`).
- **The retrieval-and-scale annex 6.28, R18** (`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md`, `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda`), whose "Key hierarchy and purge" row assigns "Gate 0 feasibility, tests at Gate 1a-core".
- **The probe definitions of the ratified profile 0.60 §6** (`UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`).

The last ratification names what Gate 0 still needed (`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`, `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934`, §3):
- P-8;
- P-13 under profile 0.60, or the owner's decision on the earlier run;
- the residuals of P-1, P-4, P-5 and P-9;
- the operational closure of SC-P6-01.

D-174 and D-175 have since met the first two.

## 1. Gate 0's deliverables

| # | Core 6.29 §16 deliverable | Evidence | State |
| --- | --- | --- | --- |
| 1 | The proposal, the D1 formulation, the D2 retrieval method and the core with its retrieval-and-scale annex, reviewed together outside the Claude family and accepted with named owners | D1 1.22 (`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md`, `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5`); D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`, `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6`); core 6.29 with annex 6.28 (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`, `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46`). The proposal is accepted **as a direction record only** (D-138, `UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`, `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61`). **Named owners:** core 6.29 §18.1 names the product owner (Sam) as the architecture, security and infrastructure, evaluation and Codex runtime owner | **Met** |
| 2 | D-1 to D-100 confirmed or changed | D-138, "Confirm as listed". Confirmation closes no technical finding by itself | **Met** |
| 3 | §9.10 deferred | D-39, retained in core §18.1 | **Met** |
| 4 | The core and the anonymous-review annex reviewed together | Annex 6.7 ratified with core 6.29 (item 1's record) | **Met** as review. It does not qualify anonymous operation. The checking annex is due before Gate 3, and the Slice 4 annex before Gate 4 |
| 5 | Pilot languages named | Profile 0.60 §2: English and Simplified Chinese (D-121) | **Met** |
| 6 | A bound profile | Profile 0.60, ratified 20 November 2026 | **Met** |
| 7 | A bounded D4 specification and an executable test specification | D4 0.51 and evidence 1.53, ratified 20 November 2026 | **Met** as documents. This does not mean that every specified case is implemented or has run |

## 2. Gate 0's required closure

| # | Closure item | Evidence | State |
| --- | --- | --- | --- |
| 8 | Independent falsification of these exact texts | Astra's PASS of D4 0.51, evidence 1.53 and profile 0.60 (`UPMS_D4_0_51_Evidence_1_53_Astra_Review.md`), and the earlier reviews bound in each ratification. Repeated Astra reviews share common-mode limits | **Met** |
| 9 | Product acceptance | The owner's act at Gate 0 | **Open**: the decision itself |
| 10 | Evidence of **storage** | P-1 (§3.1) | **Open, runnable** once the repaired probe is found fit |
| 11 | Evidence of the **KMS** | P-8, counted by D-175 | **Met at library level.** It ran on `LocalKeyStore`, not a qualifying KMS, and 420 provider-held copies were listed but not searched |
| 12 | Evidence of **backup and restore with the recovery log, including an archive round trip** | P-13 (counted by D-174), P-14 and P-15 | **Met at library level** for the historical run. Applicability after increment 7 is proposed in §3.5 |
| 13 | **The log's off-site copy**, where the online replica is enabled | The replica is optional and not enabled (D-163) | **Not applicable.** Enabling the replica reopens this item |
| 14 | **MCP principal** feasibility for the bound Codex build | P-4 (§3.2) | **Supported as a feasibility argument**, not as an exercised end-to-end path |
| 15 | **Session** feasibility, "including whether its sessions can be shown not to share model context" (§8.2) | P-4 and profile §3.2 | **Met by P-4's "otherwise" branch, if the owner confirms** (§3.2) |
| 16 | **Capture-path** feasibility | P-5 and D-141 | **Met for the chosen option (a), if the owner confirms** (§3.3) |
| 17 | Evaluation frozen before measurement | Evidence 1.53 §6.5 and §6.6 freeze the study's design. Identities and values are frozen later, in the freeze record before any qualifying measurement (D-122) | **Met for the design and procedure only.** No freeze record or qualification result exists yet |
| 18 | **Annex R18, "Key hierarchy and purge": KMS feasibility for per-unit keys; purge-rewrite throughput at the pilot size** ("Gate 0 feasibility, tests at Gate 1a-core") | Per-unit keys: P-8 (D-175). Purge throughput: P-9's proxy (§3.4) | **Per-unit keys: met at library level**, without a qualifying KMS. **Purge throughput: for the owner's decision** (§3.4) |

The ratification's remaining items are P-9 (§3.4) and the operational closure of SC-P6-01 (§3.6).

## 3. The remaining items

### 3.1 P-1: storage (runnable)

P-1's pass condition is: "Cluster starts; migrations apply; a crash (`kill -9`) after an acknowledged commit loses nothing."

The migration step (`probes/gate0/p1_migrations.py`) last ran on 8 November 2026, when the schema had one migration. That result stays evidence for that schema only. The schema now has five migrations, and the oracle assumed version 1. The revised probe does the following:
- **States after a kill.** An interrupted migration must leave the database at some version *k*, with exactly versions 1 to *k* recorded as applied under their current digests.
- **Catalog check.** The database must match a reference migrated to exactly *k*. The match is on a digest of a **selected catalog projection** and of table row counts:
  - relations, columns and constraints, with relation and column privileges;
  - indexes, functions and their privileges, schemas, default privileges and extensions;
  - named triggers with their enabled state, and internal triggers counted by table, function and enabled state.
- **What equal digests mean.** Equal digests mean equal projections, not equal databases. The following are not compared: roles, effective privileges through role membership, sequence and identity state, row contents, statistics and physical layout. The references are built by the migrator under test.
- **Remigration.** Migrating again must reach version 5 with the clean projection, and the reference projections must be pairwise distinct.
- **Interruption.** The probe counts the rounds recovered below version 5, since only those show that a kill came before the last migration committed. A nonzero exit of the migrating process does not show where the kill landed. Zero such rounds would be a coverage gap, reported as such.

It runs in the owner's terminal, since the author's sandbox cannot create Unix-domain sockets.

**Residuals that stay limits**, not blockers:
- **Power loss and operating-system crash.** P-1's pass condition names `kill -9` only.
- **Populated databases.** Migration of a populated earlier-version database, including migration 5's backfill for existing scopes, is not exercised.
- **The allocation.** It is enforced by `upmsd`'s own disk admission (profile §3.4, D-127, D-143), so no host quota or volume is required.

### 3.2 P-4: session identity and the MCP principal (owner confirmation)

P-4's pass condition reads: "A stable, unforgeable session key is found, and resume and compaction keep it while separate sessions differ; **otherwise the conservative rule of core §8.2 is bound**." Core §8.2 says "Gate 0 establishes which applies to the bound Codex build."

P-4 showed start, resume, fork and separate sessions. It did not show compaction, or that the agent's code cell cannot set `_meta`. Profile §3.2 already binds the conservative rule until both are shown: all of the owner's agent sessions count as one for any guarantee that depends on unshared context.

**Proposed (owner):** Gate 0's session item is met by the bound conservative rule. This uses an existing branch of the pass condition; it is not a waiver. The conservative binding stays until stronger evidence supports a finer one. Case I-1 at Gate 1a-core checks the conservative grouping, and passing it need not establish finer separation. Compaction continuity and `_meta` protection stay unestablished.

**MCP principal (item 14), as a feasibility argument.**
- P-4 observed that Codex starts the configured MCP server as its own child process for each `codex exec`, with the configured command and arguments, over a private stdio pipe.
- The server can therefore read its transmitter credential from a file the owner provisioned (`credentials.provision`, I-54) and authenticate it through the gate (I-59). The principal then comes from that credential, not from anything Codex sends.
- The authentication path is built and tested at library level. The front end that reads the file is not built, so no MCP-to-authenticator path has been exercised.
- Nothing here protects against arbitrary code running with the owner's operating-system privileges.

### 3.3 P-5: capture path (owner confirmation)

P-5's pass condition reads: "The owner can choose §3.2's capture option with a known coverage statement."

The owner chose option (a), MCP-only, at the start (D-141). Its coverage statement is known: it captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap (profile §3.2).

**Proposed (owner):** P-5 is met for Gate 0 by D-141's choice of (a) with its stated coverage. Option (b)'s qualification stays with the later profile revision that would enable it. Case I-4 at Gate 1a-core still owes the measured coverage and the check that reported gaps are truthful.

### 3.4 P-9 and annex R18's purge throughput (owner decision)

**The obligations.**
- **Annex R18** assigns "purge-rewrite throughput at the pilot size" to "Gate 0 feasibility, tests at Gate 1a-core". Its owner is the security and infrastructure owner (the product owner, core §18.1).
- **Profile §6's P-9** asks for "rewrite time and purge debt" of "the largest segment the D4 sizing rule allows", under capture at 1 event/s.
- **D4 §12.7** bounds segment size "so that one rewrite fits the target with margin, as measured by profile probe P-9". It delegates the segment-size rule to D4 implementation within that bound (D4 §23).

**The evidence.**
- **The 6 November proxy run** (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`; `probes/gate0/results/p9.json`) had no D4 segment format to use. A PostgreSQL positional-postings table stood in: 1,000,000 synthetic spans, 11.5 million postings, 1.92 GB, rewritten without 1% of its spans and re-indexed in 21.2 s (about 90 MB/s), while a second connection ingested at one event per second, with a worst insert latency of 380 ms.
- **Not measured:** purge debt; a real segment; the pilot-size index; the aggregate lifecycle workload (T168).
- **Not built:** serving segments and purge (D4 §12; I-66). P-9 as defined cannot run until they are.

**The question for the owner.** Does the proxy suffice for R18's Gate 0 feasibility question, whether purge rewriting is fast enough at the pilot size?

*The author's argument for yes, an extrapolation, not a measurement:*
- The pilot envelope is 10 GiB of protected payloads (profile §3.4).
- Even an index several times that size, rewritten at the proxy's rate, would take minutes against the 24 h live-surface target.
- D4 §12.7 then lets the segment-size rule shrink segments until one rewrite fits with margin.

*Against it:*
- The proxy's format, keying and encryption differ from the real segments.
- Its rate was measured on one host at one size.
- Purge debt was not measured at all.

**Owner decision.** Two options:
- **(A), recommended.** The proxy is accepted as sufficient **only for R18's bounded Gate 0 feasibility question**. P-9's real-segment measurement, purge debt and the aggregate lifecycle workload are due where R18 already puts the tests, at Gate 1a-core, once D4 §12 is built. Profile §6's P-9 row is reconciled in its next revision. This changes no D3 boundary, because R18 itself places the tests at Gate 1a-core. It does change when profile §6's P-9 evidence is due.
- **(B).** Gate 0 waits until D4 §12's segments and purge are built and P-9 runs on them. This holds both R18's feasibility question and P-9 to real-segment evidence.

### 3.5 P-13 after increment 7 (owner decision)

D-174 counts the P-13 run at commit `f6de58c` and is to be revisited if "a change to §14 invalidates the code this run exercised". Since then, increment 7 has changed:
- **staging custody:** the archive writer records each build's staging and deletes the record once the directory is gone (I-68);
- **the archive's key part:** it carries every scope-key version in the archive's interval (I-62);
- **the schema:** migration `0005_scope_keys`, with version-1 rows written by bootstrap and backfilled on restore of an older archive.

The core archive implementation and the committer are unchanged. Three kinds of evidence need to be kept apart:
- the **historical envelope observation** on `f6de58c`: P-13's 20 checks, its sizes and its restore times;
- the **current implementation's smaller regression evidence:**
  - the P-13 probe's six tests (small corpora, local target, rclone `local` remote);
  - the 335-test suite, including the archive-after-rotation restore test;
  - Astra's fourth-round review of increment 7;
- the **current envelope behavior, which is unmeasured**, especially with several key versions.

**Owner decision.** Two options:
- **(A), recommended.** D-174 stands as historical feasibility evidence, and the regression evidence supports continued feasibility. Its measured times are not transferred to increment-7 workloads.
- **(B).** Rerun P-13 at the envelope. That takes about 8.5 hours and uses the owner's Google Drive.

### 3.6 SC-P6-01's operational closure (owner decision)

The ratification of core 6.25 and D2 1.11 says SC-P6-01 "is answered for accepted-current authority… its operational closure needs the D4, evidence and profile revisions (D-136) and, eventually, runtime evidence". The revisions are ratified:
- D4 0.51 §10.10;
- evidence 1.53's cases CM-1 to CM-8 and I-6;
- profile 0.60 §3.2, which binds tool-mediated mode with reuse off.

The runtime evidence needs UPMS's MCP front end, which is not built.

**Owner decision.** Two options:
- **(A), recommended.** An explicit gate-scheduling decision. Gate 0's residual for SC-P6-01 is discharged by this decision. SC-P6-01's operational closure stays pending until I-6 and the applicable CM-1 to CM-8 cases run at Gate 1a-core. The decision record reconciles the 20 November ratification's and profile §6's wording ("operational evidence is still to run") with this schedule. It is not empirical closure: nothing at Gate 0 demonstrates the runtime property.
- **(B).** Gate 0 waits until the MCP front end is built and I-6 and CM-1 to CM-8 run.

## 4. Summary

If the owner takes the recommended options:
- Gate 0 needs one more run, P-1's migration step on the current schema, after review of the repaired probe.
- Then it needs the owner's product acceptance.

If the owner takes (B) anywhere, Gate 0 also waits for one or more of: D4 §12's segments and purge (§3.4), the MCP front end (§3.6), or a P-13 rerun (§3.5).

**Open findings retained as limits of the Gate 0 evidence.** None of these is separately required to close for the proposed Gate 0 decision, and none is closed or risk-accepted by it:
- **F-P13S1-RUN-01 (proposed medium):** P-13's download took 3,323 s against a 3,600 s per-call timeout, about 8% margin, and D-174 retains it.
- **F-I7-02 (medium):** no exit from `provider_held`. It limits the P-8 destruction evidence: versions held in remote archives stay deferred, and provider-held copies were excluded from P-8's search completeness.
- **F-I7-01 (low):** an archive of a multi-tenant database carries only its own tenant's keys. The pilot has one tenant.
- **F-P13F-RUN-01; the language-tagging cost finding; F-D451-01,** carried to the next profile revision.

## 5. Scientific checks

- **Findings:** the author asserts no new finding. Revision 1 omitted R18. Astra found the omission (F-G0P1-01), and §3.4 now puts it to the owner.
- **Realized results:** this record summarizes recorded results and produced none, apart from the probe's development runs below.
- **Variants.** The P-1 probe's development runs are not the run of record. Known lower bound:
  - four invocations of the script in the owner's terminal on 22 November 2026, each with two rounds;
  - the first failed to start PostgreSQL, because the socket directory was relative;
  - the second ran revision 1 of the oracle, without the distinctness check or the interruption count, and passed every verdict;
  - the third ran the script as submitted for review, and passed every verdict;
  - the fourth ran the script repaired for F-G0P1-02 and F-G0P1-03, and passed every verdict. It had distinct references, kills recovered at versions 1 and 0, both rounds below version 5, both children ending with `psycopg.OperationalError`, and 85 and 102 acknowledged commits with none lost.

  Only the fourth run's output is kept, in the author's run directory, not in the repository. The retained candidate followed the changes after the second and third runs, and was not chosen among outcomes.
- **Tensions:** the author relies on no D1 or D2 judgment here. Astra's fresh search (its review, §8) is the search of record.

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this record.
