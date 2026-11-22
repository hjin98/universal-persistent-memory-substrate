# UPMS Gate 0 Readiness Assessment and P-1 Migration Probe Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family; requested deployment GPT-6 Astra (`gpt-6-astra`), as identified by the supplied invocation. I have no separate runtime attestation.  
**Harness:** Codex; read-only inspection, hash calculation and source comparison. No tests, probes, mutants or subagents run. No files changed.  
**Date:** 22 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design review skill applied.

This is outside-family review of Claude-authored work. It is not blind review or independent-family corroboration of earlier Astra reviews. Earlier reviews are evidence records, not findings independently reproduced here.

## 1. Files and hashes

Inspected HEAD: `64e3eece94da3ca816c2ac9d81d62e0a32b689e6`.

**All 33 supplied hashes matched.** The assessment, probe and probe README also matched on the final recheck. The tracked working-tree diff remained empty; unrelated untracked material was untouched.

Below, `active/` means `workplans/active/`. Hash verification establishes identity, not exhaustive examination of every line.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` |
| `active/UPMS_Gate0_Readiness_Assessment_2026-11-22.md` | `ea573a92e36591cda15f91d6b577d86593c61673e8b22e1b3b1498ab9c5d2586` |
| `probes/gate0/p1_migrations.py` | `9a57d5bc5e7d026c67bc1ccb2c1c90974be1a5683689dce2d4025fbcc7f6bb8d` |
| `probes/gate0/README.md` | `97f58fa8892a80ccfa01147cc67bf66dc2d14ebb12e10a4003d4f0cf61e83cc4` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |
| `active/UPMS_D4_0_51_Evidence_1_53_Astra_Review.md` | `b9b6491e94b4015998013ac289308219326ecb959429efc79263f6cdecd91aaa` |
| `active/UPMS_Owner_Decision_P13_Counts_For_Gate0_2026-11-21.md` | `3bbcd25aeb5cf2fce3b432e736c98119da6ec2674cd9476dd9e065ff12fe8f48` |
| `active/UPMS_Owner_Decision_P8_Counts_For_Gate0_2026-11-21.md` | `c1758c1a1871e38b27730ed58334309ce32d3715fc411bf7a22b6c0c81c23ab6` |
| `active/UPMS_Gate0_Probe_P8_KMS_2026-11-21.md` | `726524944f334d8242f16c645cfee32b4bf12f79b918aaa7b319198727f73888` |
| `active/UPMS_Gate0_Probe_P13_Full_Profile_0_60_2026-11-21.md` | `b0a1f52778243d933a542bb63fb47f78658b3ef79d42ab74c216a800e5b86819` |
| `active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `active/UPMS_Gate0_Probe_P15_Refresh_Token_2026-11-19.md` | `25cc0dc9c56ace017225cf6c9babb64a29526fa8253936031c6313d7f478c064` |
| `active/UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` | `594c0631bf32a5ab06ebce8882c34743d01f8fc0a8732e887a25810e1a112805` |
| `active/UPMS_Slice_1a_Core_Increment_7_Third_Repairs_Astra_Review.md` | `cac6b8d75a5f04dcf8b24e4acda380d4cfdf69de2e20736b4b941e8e94856996` |
| `probes/gate0/results/p1_migrations.json` | `47698e8b4355ef4fbaf484624cc2d3b1d38254749c71b56fd191027ab4940525` |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` |
| `src/upms/db/migrations/0003_restore.sql` | `87bc314d6fc4ab2469ec143c30d8848778d2fb6c8a2489a461901b7b56de2693` |
| `src/upms/db/migrations/0004_credentials.sql` | `d67bc5a04c7d7a8601462625348e86e7b984a70794bbcfd80e1c1a2a9553fe17` |
| `src/upms/db/migrations/0005_scope_keys.sql` | `0e26b7f9a2acafbab326e0ed9ed3685a8aa4699a5416690282a8a7e37d753407` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` |
| `src/upms/README.md` | `41b886570fe7cca7c72f99c3d1e7d13f910c0cbe231e6e2c9665a510f9bd839a` |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` |

Additional material bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md` | `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` |
| `probes/gate0/results/p8.json` | `971c11d3d3ef8dc7bf447eaa1e3d1d60b4e2e67f4bde81819d0196731edb60a0` |
| `probes/gate0/results/p13_full_0_60.json` | `7f87a98e39fa13f44c15bbb3ac93f26fb80a70d483b3efae1b1915be739d4d69` |
| `probes/gate0/results/p14.json` | `ebab4c1b145014250d1b19d2a57326bb7f3ce5e7e18c7908f3b87afbc1cd745e` |
| `probes/gate0/results/p15.json` | `c293af9d242746ae09447051ce1647a6faf28fc1be0b96e869643041dc963ea2` |
| `probes/gate0/results/p4_mcp_observations.json` | `63ec7e5ec82f41e64137b86410392333846fa11ec31d9101289f4e13ed7967c3` |
| `b475ea4:probes/gate0/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE against accepted D1–D4 authority is established.**

The assessment omits a relevant D3 obligation when framing P-9’s deferral: retrieval annex 6.28 R18 explicitly assigns purge-rewrite throughput at the pilot size to **Gate 0 feasibility**. Finding F-G0P1-01 routes that proposed scheduling change to D3. This is an incomplete assessment of governing authority, not evidence that the accepted purge contract is contradictory or unrealizable.

**SC-P6-01 remains answered at the authority level and open for operational evidence.** Deferring that evidence does not demonstrate the runtime property.

The probe findings below concern oracle discrimination and reporting. They do not establish an actual PostgreSQL atomicity or durability failure.

## 3. Disposition of every assessment row

### Assessment §1: deliverables

| Row | Disposition |
| --- | --- |
| **1 — Joint review, acceptance, named owners** | **Substantively supported; rationale needs correction.** The ratification chain establishes the accepted texts. D-138 accepts the proposal **as a direction record only**, not its original contracts. Core §18.1 explicitly names Sam as architecture, security/infrastructure, evaluation and Codex runtime owner; ownership need not be inferred from ratification. Preserve the proposal’s restricted acceptance. |
| **2 — D-1 to D-100** | **Supported.** D-138 confirms the identified confirmation record and its resolutions. It expressly closes no technical finding merely by confirmation. |
| **3 — §9.10 deferred** | **Supported.** D-39 and current core §18.1 retain that deferral. |
| **4 — Core and anonymous-review annex** | **Supported by the recorded review/ratification chain.** Annex 6.7 remains bound with core 6.29. This does not qualify anonymous operation or accept the deferred checking and Slice 4 packages. |
| **5 — Pilot languages** | **Supported.** English and Simplified Chinese are bound in profile 0.60 under D-121. |
| **6 — Bound profile** | **Supported.** The 20 November ratification binds profile 0.60 at the supplied hash. Frozen “PROPOSED” metadata does not override that record. |
| **7 — D4 and executable evidence specification** | **Supported as documentary deliverables.** D4 0.51 and evidence 1.53 are ratified; this does not mean every specified case is implemented or executed. |

### Assessment §2: required closure

| Row | Disposition |
| --- | --- |
| **8 — Independent falsification** | **Supported as recorded documentary review.** The current package and predecessor changes have outside-Claude-family review records. Repeated Astra reviews retain common-mode limitations; this review does not independently reproduce every historical review. |
| **9 — Product acceptance** | **Correctly open.** Neither this review nor the assessment supplies it. |
| **10 — Storage** | **Correctly open; “runnable” is premature for the exact probe’s claimed evidence.** The old output identifies schema version 1. The revised script needs the bounded corrections in F-G0P1-02 and F-G0P1-03 before its run of record. |
| **11 — KMS** | **Supported within D-175’s explicit scope.** The retained result contains 13 successful checks. This is `LocalKeyStore`, not qualifying-KMS evidence. The 420 listed provider-held copies were unsearchable and excluded from search completeness. |
| **12 — Backup and restore** | **Supported historically under D-174, with current applicability proposed rather than settled.** The retained P-13 result has 20 successful checks under profile 0.60. Increment-7 regression evidence supports continued feasibility; it does not supply new envelope timings or runtime integration. See §4 below. |
| **13 — Off-site log copy** | **Supported as not applicable to the disabled optional replica.** Enabling it reopens its evidence obligations. |
| **14 — MCP principal feasibility** | **Supported as a feasibility argument, not a demonstrated end-to-end path.** A configured server process can obtain a provisioned transmitter credential and use the library authenticator without trusting a principal asserted in tool arguments. The missing front end remains explicit. |
| **15 — Session feasibility** | **Supported by the conservative branch.** Core §8.2 and profile §3.2 already permit and bind it. Neither compaction continuity nor `_meta` protection is established. I-1 can check conservative grouping; passing it need not establish finer session separation. |
| **16 — Capture feasibility** | **Supported for MCP-only option (a).** D-141 chooses it, and the older probe record expressly supports that option with its gap. Adapter completeness and measured integration coverage remain outstanding. |
| **17 — Evaluation freeze** | **Supported for the design/procedure freeze only.** Evidence §§6.5–6.6 explicitly distinguish that from the later identity/value freeze before qualifying measurement. No qualification freeze record or qualification result is established here. |

**Completeness check:** The tables reproduce core §16’s main Gate 0 row, but they are not a complete account of the accepted package’s Gate 0 obligations: **annex R18’s purge feasibility requirement is missing from the governing analysis**.

For profile §6, P-2/P-3/P-10 remain conditional on the optional replica; P-7 has bounded component evidence; P-6 is addressed through the mode change with operational evidence outstanding; P-9 remains open. P-14 includes the later recorded owner web-view check. P-15 supports only its observed build/account/date and is not itself a new universal Gate 0 requirement.

## 4. Disposition of each §3 proposal

| Proposal | Disposition |
| --- | --- |
| **§3.1 — Run revised P-1** | **Not fit at the submitted hash as the stated migration evidence.** The prefix/version checks are useful, but catalog equivalence and interruption attribution are overstated. Small claim/reporting corrections can suffice; exhaustive catalog validation is unnecessary for the narrow P-1 pass condition. |
| **§3.2 — P-4 conservative branch** | **Support.** This is a faithful use of an existing pass branch, not a waiver. Keep the conservative binding until stronger evidence supports a finer one. |
| **§3.2 — MCP principal reading** | **Support at feasibility level.** It is a reasoned composition of observed process transport and implemented credential authentication. It must not be described as an exercised MCP-to-authenticator integration or as protection against arbitrary code running with the owner’s operating-system privileges. |
| **§3.3 — P-5 met by MCP-only choice** | **Support.** The profile’s pass condition concerns an informed choice with known coverage. I-4 still owes measured coverage and truthful gap reporting through the assembled integration. |
| **§3.4 — P-9 option A** | **Return for revision.** It correctly identifies a change to profile timing, but omits annex R18’s D3 Gate 0 obligation. The owner must be shown that obligation and either adjudicate the proxy’s sufficiency for it or explicitly defer it too. Option B remains available. |
| **§3.5 — Let D-174 stand** | **Support as a bounded owner decision.** The source changes and recorded regressions provide a reasonable basis for preserving the historical feasibility result. No concrete regression invalidating the previously exercised round trip survived this inspection. Current-code envelope performance remains unmeasured. |
| **§3.6 — Place runtime evidence at Gate 1a-core** | **Support as an explicit gate-scheduling decision, not empirical closure.** Say that Gate 0’s residual is discharged by that decision while operational closure remains pending I-6 **and the applicable CM-1–CM-8 evidence**. The 20 November ratification and profile’s open-item wording must be reconciled in that decision. |

For §3.5, I compared the current implementation with `f6de58c`. The change includes staging custody, scope-key version export, migration 5, bootstrap version rows and older-archive backfill on restore. The core archive implementation and committer are unchanged. The increment-7 review records six P-13 regressions, 335 suite tests and archive-after-rotation restore coverage; I did not rerun them.

The owner should retain the distinction between:

- the **historical envelope observation** on `f6de58c`;
- the **current implementation’s smaller regression evidence**;
- **unmeasured current envelope behavior**, especially with multiple key versions.

A new 8.5-hour envelope run is not compelled merely because code changed. Conversely, preserving D-174 does not transfer its measured times to every increment-7 workload.

## 5. New findings

All findings below are asserted by this reviewer, an OpenAI-family AI. Counterexamples are source-derived unless explicitly identified as reported observations.

### F-G0P1-01 — High, blocking assessment: P-9’s proposed deferral omits an accepted D3 Gate 0 obligation

**Location:** Assessment §3.4, lines 93–97, and §4, lines 127–129. Governing counter-location: retrieval annex 6.28 **R18, line 276**, “Key hierarchy and purge.”

R18 requires:

> KMS feasibility for per-unit keys; purge-rewrite throughput at the pilot size

Its boundary is:

> Security and infrastructure owner; Gate 0 feasibility, tests at Gate 1a-core

**Concrete counterexample:** The owner approves option A as presented, and a successor profile moves P-9’s real-segment measurement to Gate 1a-core. The assessment then concludes that only P-1 and product acceptance remain. R18 still assigns purge-throughput feasibility to Gate 0, and the assessment has neither established that its proxy satisfies this obligation nor proposed changing that D3 boundary.

The absence of “purge” from core §16’s abbreviated evidence list does not remove the accepted annex’s explicit requirement.

**Bounded repair:** Add R18 to the assessment and the owner decision. Either:

1. justify and ask the owner to accept the proxy as sufficient **only for R18’s bounded feasibility question**, preserving real-segment P-9 and aggregate purge evidence for their stated later boundary; or
2. explicitly propose deferring R18’s purge feasibility obligation together with P-9, through the D3 acceptance route and corresponding profile reconciliation.

Do not imply that a profile-only change has resolved the entire accepted-package obligation. No implementation or probe run is needed to prepare this correction.

### F-G0P1-02 — Medium, blocking probe claim: equal digests do not establish the claimed catalog equivalence

**Location:** `p1_migrations.py:90–115`, `119–131`, `244–248`, and `limits.catalog`; assessment §3.1, lines 62–63; README’s revised P-1 row.

**Concrete counterexample on the current schema:** Starting with an otherwise correct migrated database, revoke the worker’s column grant:

```sql
REVOKE SELECT (payload_ref) ON canonical.event FROM upms_worker;
```

Migration 1 explicitly grants this privilege. The probe hashes table ACLs, but does not inspect column ACLs. Its column query contains no privilege information and runs as the bootstrap user. Versions, recorded migration digests, row counts and every selected catalog field can therefore remain identical while the worker’s permitted reads differ. PostgreSQL stores these privileges in `pg_attribute.attacl`. [PostgreSQL 16: pg_attribute](https://www.postgresql.org/docs/16/catalog-pg-attribute.html)

A second counterexample is disabling internal foreign-key triggers on an existing canonical table. The trigger query explicitly excludes internal triggers and does not inspect `tgenabled`; unchanged constraint definitions do not establish that their enforcement triggers remain enabled. [PostgreSQL 16: pg_trigger](https://www.postgresql.org/docs/16/catalog-pg-trigger.html)

These are **oracle counterexamples**, not claims that the inspected transaction code or a postmaster kill actually produces those states.

**Why distinct references do not close this:** Pairwise distinct digests distinguish the seven chosen references. They do not show that every materially wrong state differs from its reference.

**Bounded repair:** Prefer the requested claim-scoping approach:

- describe equality as equality of the **selected catalog projection and table counts**;
- explicitly exclude unexamined effective privileges, trigger enablement/internal enforcement, identity/sequence semantics and row contents from that equality claim;
- retain the same-migrator reference limitation;
- propagate those qualifications into the saved result, assessment and README.

Alternatively, add targeted checks for the current schema’s column ACLs and enforcement state. Neither approach warrants a claim of complete semantic catalog equivalence.

The ordinary `column_default` expressions and table row counts are checked. Equal row counts do not prove equal contents, and an empty-database run does not test migration 5’s populated-scope backfill. The existing empty-database limit correctly excludes that latter claim.

### F-G0P1-03 — Medium, blocking probe reporting: nonzero child exit is not proof of an interrupted migration

**Location:** `p1_migrations.py:233–238`, `340–341`; `src/upms/db/migrate.py:130–184`.

**Concrete counterexample A:** All five migration transactions commit. Before `migrate()` completes its final version query or advisory unlock, the postmaster is killed. The child exits nonzero and the probe increments `kills_before_migration_finished`, although recovery finds the complete version-5 schema. No migration transaction was interrupted.

**Concrete counterexample B:** The child fails before applying any migration—for example during import or connection startup. Its stderr is discarded. The empty database matches a version-0 reference, parent-process remigration succeeds, and this round can satisfy every migration verdict while also being counted as a kill before migration finished.

**Bounded repair:** Rename the count to what was observed, such as `migration_children_nonzero_exit`, and save a limit explaining that it does not identify the failure cause or prove a kill inside a migration transaction. Retain per-round return codes and recovered versions. If stronger interruption evidence is wanted, observe migration entry/completion and classify failures rather than inferring them from exit status.

A version-5 recovery must not be presented as demonstrated transaction interruption merely because the child exited nonzero. Zero demonstrated interruptions should be reported as a coverage gap, not hidden by an all-true consistency aggregate.

**No requirement to hit every migration is introduced.** Profile P-1’s stated pass condition can be served by a bounded run whose interruption coverage is reported honestly.

### F-G0P1-04 — Medium, reporting correction: “Variants: none” contradicts the disclosed development history

**Location:** Assessment §4, lines 143–144.

**Concrete counterexample:** The supplied review request describes two completed two-round smoke runs of different probe revisions: the first lacked distinctness checking and the interruption count; the second included them. It also describes a failed startup using a relative socket directory.

Calling these development checks does not make the variants or observed results disappear.

**Bounded repair:** Record the known lower bound: two completed smoke runs, two probe revisions, two rounds each, plus the failed startup attempt. State which checks changed, that the retained candidate followed those changes, and that these runs are not the run of record. Identify unavailable raw outputs and any unknown earlier history. No rerun is required.

### F-G0P1-05 — Low, nonblocking: ownership is explicitly assigned, not merely inferred

**Location:** Assessment §1, row 1, line 21.

**Concrete counterexample:** Core 6.29 §18.1, line 1738, explicitly assigns Sam the architecture, security/infrastructure, evaluation and Codex runtime owner roles. The assessment instead bases its reading on ratification as ownership.

**Bounded repair:** Cite that assignment directly and separately cite D-138 for the proposal’s direction-only acceptance. A different owner for every text is not required.

### F-G0P1-06 — Low, nonblocking: “do not bear on Gate 0’s items” overstates the disposition of known limitations

**Location:** Assessment §4, lines 133–139.

**Concrete counterexample:** F-P13S1-RUN-01 concerns the download used in the P-13 evidence: 3,323 seconds against a 3,600-second per-call timeout, leaving about 8% margin. D-174 explicitly retains this finding. F-I7-02 likewise limits the P-8 destruction evidence.

These findings bear on Gate 0 evidence even when they are not separate closure blockers.

**Bounded repair:** Use “open findings retained as limitations, not separately required to close for this proposed Gate 0 decision.” Preserve the P-13 timeout margin and P-8 provider-held-copy exclusion in the owner-facing summary. Do not close or risk-accept them by implication.

## 6. Probe assessment and decisions

### What the revised probe gets right

I checked the reference construction, version validation, comparison predicate, remigration, writer acknowledgement boundary and final verdict construction against the migration implementation.

The revision materially improves the old oracle:

- `current_version()` checks recorded versions against current migration definitions.
- `recorded_versions()` plus the prefix comparison rejects missing intermediate applied versions and unfinished records.
- References include both allowed version-0 forms and each prefix through version 5.
- The digest distinguishes the selected reference states and detects many missing or altered schema objects.
- Every recovered database is remigrated and compared with the clean projection.
- The committed-writer half is unchanged from `b475ea4`; it checks retained acknowledgements against result identity, position, decrypted result and event existence.
- Writer rounds require progress and a server-loss exit classification.
- Existing limits correctly exclude power loss, populated-database migration, allocation enforcement and exhaustive kill-point coverage.

The 8 November result remains evidence for its one-migration schema: five version-0 recoveries and 502 retained acknowledged commits. It does not establish current-schema migration behavior.

### Assessment: **NO-PASS as a record fit to put to the owner at this hash**

The decisive counterexample is **F-G0P1-01**: accepting the recommended profile deferral can leave the accepted annex’s Gate 0 obligation undisposed while the summary says only P-1 and product acceptance remain.

The assessment also inherits the excessive catalog-equivalence claim in F-G0P1-02. Correct the variant account and the bounded wording findings in the successor record.

This decision does **not** reject P-4’s conservative branch, MCP-only capture, preserving bounded P-13 evidence, or explicitly scheduling runtime context evidence at Gate 1a-core.

### P-1 probe: **Not fit for the proposed run of record at this hash**

F-G0P1-02 and F-G0P1-03 prevent approval of the evidence claims emitted by this exact script.

The necessary repair can be small: narrow the catalog claim and correct interruption reporting, with those limits saved in the output. A general PostgreSQL catalog verifier, exhaustive migration interruption campaign or populated-database qualification is not required for this bounded P-1 run.

Fitness to run would still not constitute a successful P-1 result, Gate 0 passage, implementation acceptance or deployment authorization.

## 7. Findings, realized results, variants and null envelope

**Material findings:** F-G0P1-01 identifies incomplete governing-authority coverage. F-G0P1-02 and F-G0P1-03 identify nondiscriminating or overstated probe evidence. F-G0P1-04 corrects development-history disclosure. F-G0P1-05 and F-G0P1-06 are nonblocking record corrections. No actual storage corruption, lost acknowledged commit or new scientific/numerical defect was demonstrated.

**Realized results:** I produced and ran no tests, probes or experimental results. I reviewed retained historical results and author-reported regressions, and prepared gate-relevant review evidence. Hashing, JSON inspection and source comparisons were read-only verification activities.

**Examined envelope:** Accepted gate and profile obligations; ratification scope; relevant D1/D2 limits; migration transaction boundaries; version/prefix checks; catalog projection; acknowledgement checking; historical P-1 output; P-8/P-13 result checks and limitations; P-14/P-15 records; and increment-7 changes affecting P-13 applicability.

**Material areas not examined empirically:** Actual crashes, PostgreSQL recovery, catalog mutants, permission enforcement, concurrent migration/rotation/archive operations, current envelope performance, cloud behavior, MCP front-end authentication, compaction, capture coverage and I-6. I did not inspect retained raw outputs for the two new P-1 smoke runs; their outcomes remain supplied reports. I did not rederive the full D1 formulation or D2 mathematics, or repeat every earlier implementation review.

Materiality was judged against core §16 and §18.1, annex R18, profile §6, D4 §5.4 and the cited owner decisions. The catalog and exit-status counterexamples limit the oracle’s claims; they are not realized fault observations.

**Variants:** I statically compared two P-1 script versions, the submitted candidate and `b475ea4`, and compared the current affected backup/restore implementation with `f6de58c`. I considered multiple analytical failure trajectories; none was executed. No empirical survivor was selected and no held-out data was used. The supplied P-1 development history establishes at least two completed smoke variants and one failed startup attempt; the complete author experimentation history is unavailable.

**Retention:** No product retention or projection behavior changed. This review’s authorized persistence home is the final Markdown record named in the request.

## 8. Fresh search for recorded D1/D2 tensions

Beyond reading the previous reviews, I freshly searched:

- all 933 Markdown files under `workplans/active/` by current/predecessor D1 and D2 identities and selected finding anchors;
- `workplans/archive/`, which contained no Markdown files;
- semantic history and relevant implementation/test documentation;
- current ratifications, D1 §15 and F-39/F-45/F-49/F-53, D2 §§10.7 and 14, the core-6.25 findings ledger, R-19/R-20 item record and retrieval-annex open items.

Search terms included D1 1.22/1.20, D2 1.11/1.7, their filename identities, SC-P6-01, TE-R11, TE-R17, V4-12, V4-15, F621-01 and SC64-01–03. The broad identity search returned 598 matching files; I followed relevant governing and disposition records, not every match.

| Subject | Recorded status, binding and asserter |
| --- | --- |
| **TE-R11, TE-R17, V4-12, V4-15** | Astra’s core-6.25 ledger records open D1/integration obligations. The Claude-recorded owner decisions D-148/D-149 explicitly defer their identified scope. D1 1.22 and current core retain the bounded semantics. They are not closed here. |
| **SC64-01–03** | The Astra ledger records SC64-01 and SC64-03 closed through later operative rules; SC64-02 is owner-decided with the appointment-inference residual retained. These entries supersede neither the original observations nor their stated scope. |
| **R-19** | The earlier Astra ledger records whole-finding closure unestablished; the later Astra item record records 12 subitems closed and one owner-decided under D-39. |
| **R-20 and F621-01** | Earlier Astra records retain residuals; the later owner ratification and current core/annex record the simplification dispositions and qualified T148. I relied on the later bindings without erasing the earlier records. |
| **F-D122-01 and F625-01** | Current D1/D2 ratifications retain editorial-debt dispositions. These are Claude-recorded owner decisions, not fresh empirical findings. |
| **SC-P6-01** | The core-6.25/D2-1.11 ratification records an authority-level answer and continuing operational evidence. The assessment’s scheduling proposal cannot establish that evidence. |
| **Purge feasibility** | Annex 6.28 R18 retains a Gate 0 feasibility boundary. F-G0P1-01 identifies its omission from this assessment; it does not establish that D2’s footprint or throughput estimates are false. |
| **Language-tagging cost** | Claude’s recorded synthetic timings remain an open D4/capture-latency finding. They limit extrapolation from P-7’s short-text component measurements and explain P-13’s bulk-corpus substitution. |
| **P-13 timeout and timing-record limitations** | Claude’s P-13 record retains F-P13S1-RUN-01 and F-P13F-RUN-01; D-174 does not close them. |

Asserters and human-decision attributions above come from record contents; a recording account alone does not authenticate the human act.

No GitHub/issue connector was available among the discovered tools, and no external issue tracker was queried. I did not exhaustively reconcile all historical findings or unavailable smoke artifacts. These are coverage limits, not assertions that no other tension exists.

Historical memory supplied review-checklist guidance only; current authority and finding dispositions used here were checked against repository records.

