# UPMS Gate 0 Readiness Assessment, 22 November 2026

22 November 2026 · written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Continue." · **proposal and evidence summary, not authority**: it accepts nothing, waives nothing and passes no gate. Each "proposed" item below is for the owner's decision.

**Purpose.** This record checks every closure item of Gate 0 against the evidence recorded so far. It names what is met, what remains, and which remaining items need the owner's decision rather than another run.

**Governing text.** Gate 0 is defined by core 6.29 §16, "Gate 0" row (`UPMS_Architecture_Manual_Review_Candidate_6_29.md`, SHA-256 `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b`), and by the probe definitions of the ratified profile 0.60 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`).

The last ratification names what Gate 0 still needed (`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`, `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934`, §3):
- P-8;
- P-13 under profile 0.60, or the owner's decision on the earlier run;
- the residuals of P-1, P-4, P-5 and P-9;
- the operational closure of SC-P6-01.

D-174 and D-175 have since met the first two.

## 1. Gate 0's deliverables

| # | Core 6.29 §16 deliverable | Evidence | State |
| --- | --- | --- | --- |
| 1 | The proposal, the D1 formulation, the D2 retrieval method and the core with its retrieval-and-scale annex, reviewed together outside the Claude family and accepted with named owners | D1 1.22 (`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md`, `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5`); D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`, `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6`); core 6.29 with annex 6.28 (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`, `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46`). Each was ratified by the product owner after OpenAI-family review | **Met.** *Reading:* the author takes the product owner's ratification as the "named owner" of each text. No record names a separate owner per text |
| 2 | D-1 to D-100 confirmed or changed | D-138, "Confirm as listed" (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`) | **Met** |
| 3 | §9.10 deferred | D-39 | **Met** |
| 4 | The core and the anonymous-review annex reviewed together | Annex 6.7 ratified with core 6.29 (item 1's record) | **Met.** The checking annex is due before Gate 3, and the Slice 4 annex before Gate 4 |
| 5 | Pilot languages named | Profile 0.60 §2: English and Simplified Chinese (D-121) | **Met** |
| 6 | A bound profile | Profile 0.60, ratified 20 November 2026 | **Met** |
| 7 | A bounded D4 specification and an executable test specification | D4 0.51 and evidence 1.53, ratified 20 November 2026 | **Met** |

## 2. Gate 0's required closure

| # | Core 6.29 §16 closure | Evidence | State |
| --- | --- | --- | --- |
| 8 | Independent falsification of these exact texts | Astra's PASS of D4 0.51, evidence 1.53 and profile 0.60 (`UPMS_D4_0_51_Evidence_1_53_Astra_Review.md`), and the earlier reviews bound in each ratification | **Met** |
| 9 | Product acceptance | The owner's act at Gate 0 | **Open**: the decision itself |
| 10 | Evidence of **storage** | P-1 (§3.1) | **Open, runnable:** the migration step must run on the current schema |
| 11 | Evidence of the **KMS** | P-8, counted by D-175 | **Met at library level**, with the run's limits attached |
| 12 | Evidence of **backup and restore with the recovery log, including an archive round trip** | P-13 (counted by D-174), P-14 and P-15 | **Met at library level.** D-174's revisit condition is open for increment 7 (§3.5) |
| 13 | **The log's off-site copy**, where the online replica is enabled | The replica is optional and not enabled (D-163) | **Not applicable** |
| 14 | **MCP principal** feasibility for the bound Codex build | P-4 (§3.2) | **Supported**, on the author's reading below |
| 15 | **Session** feasibility, "including whether its sessions can be shown not to share model context" (§8.2) | P-4 and profile §3.2 | **Met by P-4's "otherwise" branch, if the owner confirms** (§3.2) |
| 16 | **Capture-path** feasibility | P-5 and D-141 | **Met for the chosen option (a), if the owner confirms** (§3.3) |
| 17 | Evaluation frozen before measurement | Evidence 1.53 §6.5 and §6.6 freeze the study's design. The values are recorded in the freeze record after calibration (D-122) | **Met** for the design that Gate 0 freezes |

The ratification's two remaining items fall outside the table: P-9 (§3.4) and the operational closure of SC-P6-01 (§3.6).

## 3. The remaining items

### 3.1 P-1: storage (runnable)

P-1's pass condition is: "Cluster starts; migrations apply; a crash (`kill -9`) after an acknowledged commit loses nothing."

The migration step (`probes/gate0/p1_migrations.py`) last ran on 8 November 2026, when the schema had one migration. It now has five:
- `0001_canonical`;
- `0002_backup`;
- `0003_restore`;
- `0004_credentials`;
- `0005_scope_keys`.

That script's oracle assumed version 1. The author has revised it:
- an interrupted migration must leave the database at some version *k*;
- exactly versions 1 to *k* must be recorded as applied under their current digests;
- the catalog must equal that of a reference database migrated to exactly *k*;
- migrating again must reach version 5 with the catalog of a clean migration.

The revision is submitted for review with this assessment. It runs in the owner's terminal, since the author's sandbox cannot create Unix-domain sockets.

**Residuals that stay limits**, not blockers:
- **Power loss and operating-system crash.** P-1's pass condition names `kill -9` only.
- **The allocation.** It is enforced by `upmsd`'s own disk admission (profile §3.4, D-127, D-143), so no host quota or volume is required.

### 3.2 P-4: session identity (owner confirmation)

P-4's pass condition reads: "A stable, unforgeable session key is found, and resume and compaction keep it while separate sessions differ; **otherwise the conservative rule of core §8.2 is bound**." Core §8.2 says "Gate 0 establishes which applies to the bound Codex build."

P-4 showed start, resume, fork and separate sessions. It did not show compaction, or that the agent's code cell cannot set `_meta`. Profile §3.2 already binds the conservative rule until both are shown: all of the owner's agent sessions count as one for any guarantee that depends on unshared context.

**Proposed (owner):** Gate 0's session item is met by the bound conservative rule. Compaction and `_meta` protection are then evidence for case I-1 at Gate 1a-core (evidence 1.53 §5), which checks the conservative binding wherever the finer one is not shown. Nothing claimed at Gate 0 depends on sessions being separate.

**MCP principal (item 14), the author's reading.** P-4 observed that Codex starts the configured MCP server as its own child process for each `codex exec`, with the configured command and arguments, over a private stdio pipe. The server can therefore read its transmitter credential from a file the owner provisioned (`credentials.provision`, I-54) and authenticate it through the gate (I-59). The principal comes from that credential, not from anything Codex sends. The authentication path is built and tested at library level. The front end that reads the file is not built. Whether this reading suffices for "MCP principal feasibility" is for the reviewer and the owner.

### 3.3 P-5: capture path (owner confirmation)

P-5's pass condition reads: "The owner can choose §3.2's capture option with a known coverage statement."

The owner chose option (a), MCP-only, at the start (D-141). Its coverage statement is known: it captures what the agent saves through its tools and what the owner enters directly, and reports everything else as a capture gap (profile §3.2). Option (b)'s coverage is what P-5 left unestablished, and profile §3.2 says (b) "is enabled only by a later profile revision once its coverage is shown".

**Proposed (owner):** P-5 is met for Gate 0 by D-141's choice of (a) with its stated coverage. (b)'s qualification stays with the later profile revision, and case I-4 measures capture coverage under the bound option at Gate 1a-core.

### 3.4 P-9: single-segment purge (owner decision)

P-9 asks for the rewrite time and purge debt of the largest segment that the D4 sizing rule allows. The 6 November run measured a PostgreSQL proxy only, because no D4 segment format existed. None exists yet: increments 1 to 7 built no serving segments and no purge (D4 0.51 §12; I-66 records purge as not built). P-9 therefore cannot run until §12's segments and purge are implemented.

Core 6.29 §16's Gate 0 evidence list does not include purge: it names storage, KMS, backup and restore, the replica's log copy, and MCP feasibility. Purge appears in Slice 1a-core's closure ("purge and restore evidence"). Profile §6, however, lists P-9 among the Gate 0 probes, and the ratification lists its residual.

**Owner decision.** Two options:
- **(A), recommended.** P-9's real-segment measurement moves to Slice 1a-core's purge evidence, measured when D4 §12 is built. The 6 November proxy result stays a feasibility indication only. This changes where a ratified probe's evidence is due, so the next profile revision would record it.
- **(B).** Gate 0 waits until §12's segments and purge are built and P-9 runs on them.

### 3.5 P-13 after increment 7 (owner decision)

D-174 counts the P-13 run at commit `f6de58c` and is to be revisited if "a change to §14 invalidates the code this run exercised". Since then, increment 7 has changed three things:
- the archive writer, which now writes a staging record before each build and deletes it once the directory is gone (I-68);
- the archive's key part, which now carries every scope-key version in the archive's interval (I-62);
- the schema, through migration `0005_scope_keys`.

The P-13 probe's six tests (small corpora, local target and rclone `local` remote) passed on the increment-7 code. The 335-test suite also passed, including the increment's archive-after-rotation restore test. The envelope run itself was not repeated.

**Owner decision.** Two options:
- **(A), recommended.** The changes do not invalidate what P-13 showed: the round trip, discovery, both restores and credential replacement. The six P-13 tests and the increment-7 restore tests stand as regression evidence, and D-174 stands.
- **(B).** Rerun P-13 at the envelope. That takes about 8.5 hours and uses the owner's Google Drive.

### 3.6 SC-P6-01's operational closure (owner decision)

The ratification of core 6.25 and D2 1.11 says SC-P6-01 "is answered for accepted-current authority… its operational closure needs the D4, evidence and profile revisions (D-136) and, eventually, runtime evidence". The revisions D-136 asked for are ratified:
- D4 0.51 §10.10 bounds content, the control envelope and the task allowance;
- evidence 1.53 adds cases CM-1 to CM-8 and the integration case I-6;
- profile 0.60 §3.2 binds tool-mediated mode with reuse off.

The runtime evidence is case I-6, which runs through the real Codex build and needs UPMS's MCP front end. That front end is not built.

**Owner decision.** Two options:
- **(A), recommended.** For Gate 0, SC-P6-01's operational closure is the ratified revisions. Its runtime evidence is I-6, at Gate 1a-core, where the evidence specification places it.
- **(B).** Gate 0 waits until the MCP front end is built and I-6 runs.

## 4. Summary

If the owner takes the recommended options:
- Gate 0 needs one more run, P-1's migration step on the current schema, after review of the revised script.
- Then it needs the owner's product acceptance.

If the owner takes (B) anywhere, Gate 0 also waits for one or more of: D4 §12's segments and purge (P-9), the MCP front end (I-6), or a P-13 rerun.

**Open findings that do not bear on Gate 0's items.** None of these is a Gate 0 closure item:
- F-I7-02 (medium): no exit from `provider_held`;
- F-I7-01 (low);
- F-P13S1-RUN-01 (proposed medium): the transfer timeout margin;
- F-P13F-RUN-01;
- the language-tagging cost finding;
- F-D451-01, carried to the next profile revision.

**Scientific checks.**
- **Findings:** the author asserts none new. §3.4 records that the profile's Gate 0 probe list goes beyond core §16's evidence list for purge. That is the author's reading, offered for review, not a SERIOUS CHALLENGE: the owner can resolve it by either option.
- **Realized results:** this record summarizes recorded results. It produced none, except the P-1 smoke runs of the revised script, which are development checks, not evidence.
- **Variants:** none.
- **Tensions:** the author searched for recorded tensions with D1 and D2 only through Astra's fourth-round review of increment 7 (its §8). For this assessment the author relies on no D1 or D2 judgment.

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this record.
