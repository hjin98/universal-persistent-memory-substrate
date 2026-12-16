# UPMS increment 16c staged capture second repair evidence

16 December 2026 · GPT-6.2 Sol (OpenAI, AI), as assigned in the implementation brief · SSDP 7.2.1 · staged D4 evidence for Claude Opus 5.5 review.

## Subject and authority

The candidate is the uncommitted executable and test delta from `bb6c9f95dc89947909f8269abcb745cd6b4de11d`. The worktree began clean on `upms-increment-16c-merged` at `b6a897fddf64ee53f3469b6e18a78db7d8442fd4`. That intervening commit records the review and disposition and updates the workplan index. It has no executable or test delta. The full-index executable and test diff has SHA-256 `5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37`. Claude owns integration, the commit and the next independent review.

| Input | SHA-256 |
|---|---|
| D-208 ratification, `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` in the root checkout | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| D4 0.77, `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` in the root checkout | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`, ratified | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| `UPMS_Increment_16c_Recovery_Image_D3_0_3_Review_Disposition.md`, ratified interpretations N3-01 and N3-02 | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md`, staged D4 basis | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `UPMS_Migration_Contract_0_15_Claude_Opus_5_5_Review.md`, scoped PASS | `63106e6ecc89d139dc70fc995e1da964735fc0ca4d4a984a3fe12a0090fbc801` |
| `UPMS_Increment_16c_Capture_Review_Repairs_Claude_Opus_5_5_Review_2026-12-16.md` | `cd27f478c3a8d5d7448e9aba1b62f4008ada6edb66c7d530423ebd1ed9085c63` |
| `UPMS_Increment_16c_Capture_Review_Repairs_Disposition_2026-12-16.md` | `b751b0adfae09efc72cfe9c0f67c11f35cc4878b278198561c5431fc57699c4b` |
| Previous tool-free packet `.dev/runs/claude-16cm31/bundle.md` | `33212ebfdfbc2ff85d1897f523590220b5c570ecfbdfc61773187eb0a9b1a563` |
| `.dev/wip/i16c/HANDOFF-CLAUDE-2026-12-16.md` | `31dddb87828174df2c949bea1c6623e1ff05a1d8988fa5fb906cde08871b5eec` |

## PostgreSQL 16.15 observation

Three disposable Unix-socket probes ran before the first code edit, against the pinned PostgreSQL binary reporting server version number `160015`. All used the cluster harness from the worktree.

| Probe | Observation |
|---|---|
| `pg-file-settings.log` | Current `listen_addresses` was empty from the command line. The file view returned both `LiStEn_AdDrEsSeS='localhost'` (seqno 14) and the later `listen_addresses='*'` (seqno 17) with `applied=false` and `setting could not be applied`. `pg_settings.pending_restart` was false in that sample. Mixed-case `Archive_Mode` kept its spelling. Both case variants of `lock_timeout` appeared as applied. An unknown setting had its own error and PostgreSQL marked the preceding rows unapplied. |
| `pg-file-errors.log` | The generic error also appeared for malformed or out-of-range values of `max_connections`, `wal_level`, `lock_timeout`, `DateStyle` and `work_mem`. Bare unknown names and broken syntax had specific errors. |
| `pg-config-check.log` | `postgres -C data_directory`, run with the main configuration path and without the challenged GUC overrides, accepted valid `listen_addresses='*'` and `max_connections=101`. It rejected invalid effective values of `max_connections` and `lock_timeout`. A malformed earlier `max_connections` followed by valid `101` had no error on the shadowed row and passed the startup parser. A syntactically valid `shared_preload_libraries='missing_library'` also passed the parser, so this validates file values within the parser's scope and leaves library availability and actual restart behavior to qualification. |

## Disposition and proposed readings

- **S1 / C5.** Project the last name/value pair by `pg_file_settings.seqno` after case-folding names under `C`. Validate errors before excluding `_MAINTENANCE_SETTINGS` by folded name. Only the generic error on a postmaster-context row can qualify for the restart exception. In that case the pinned `postgres -C` parser must accept the main and auto configuration files for the observed local cluster. The private source reuses the held directory descriptor, which also resolves its configuration paths. Other file-view errors and parser failures refuse. The negative with source-only `listen_addresses='*'` reaches `image_role_database` before either image name appears. The positive sets the same `max_logical_replication_workers=4` file assignment on source, anchor and stage while the source runs at 0 and the stage at 4. The focused file test exercises mixed-case exclusion, last-assignment precedence and four error cases. The private signed oracle label advances to v4 and the role/database digest rule to v3. **Proposed reading of D3 0.3 cut rule 2 and D4 0.15 M2/M3.3.** This is a value comparison within a caller-fenced, pinned local PostgreSQL profile. It excludes file provenance, raw file content, historical configuration, runtime-only values, `pg_hba.conf`, shared comments and labels, and tablespace definitions. A changed textual value can refuse even when PostgreSQL would normalize it to the same setting. The projection persists only its digest. Password presence is included as a boolean. Parser success leaves broader server-start feasibility and loaded library semantics open.
- **S2 / C1 and C2.** The anchor's DDL provenance, global roles, server configuration files and pre-launch archive locator are caller obligations. A separately validated byte-identical copy at a foreign path with the honest anchor refuses before launch and preserves the launch record. When the fixture forges the anchor locator to that path but keeps the authenticated target ID, capture launches, then the exact source/anchor `backup_config` comparison refuses at `archive_projection`. The source stops cleanly with the launch record intact and both image names absent. The pre-launch claim relies on the supplied locator. Matching a source and caller reference still allows shared drift, including copied file assignments. Gate A owes a code-held anchor derived from pinned migrations and an independently specified role/database and configuration reference. The configured absolute path is compared lexically and follows configured parent symlinks. A byte-identical replacement at the configured path before validation remains a residual because the authenticated target binds content and the file proof measures current file identity.
- **S3 / C2.** The starting-cut verifier requires the keyword `archive_target` and compares it unconditionally with the authenticated suffix. On image verification a real edit to the anchor target ID retains the locator and changes the rederived ID. Verification refuses with `image_verification_binding` while scratch stays at zero bytes and the key store, payload store and canonical schema stay untouched. Removing the early comparison lets the import begin before later refusal.
- **S4.** Verification reads the stage and anchor PostgreSQL system identifiers. Sharing the anchor's cluster now refuses at `image_verification_target` before scratch or import writes. The successful round trip uses a fresh initdb stage and provisions schema-44 global roles via migrations in a provisioning database. Its load database is independently created and empty, and its system identifier differs from the anchor's. The stage and anchor use the same deliberately provisioned bootstrap role and fixture locale.
- **S5 / C3.** The two pre-archive negatives refuse with `image_catalog` and leave both image names absent. One adds a default table privilege. The other gives source and anchor the same no-op trigger function and adds the event trigger alone to the source. **Proposed Gate A coverage limit.** The staged catalog comparison directly observes the pinned schema-only dump and extension names and versions. PostgreSQL omissions include objects in `pg_catalog` and extension member definitions. Gate A owes a positive coverage and exclusion policy for both, including the `pg_catalog` resolution path in `upgrade_source._snapshot`. The fixture does not test custom objects in that namespace.
- **Lows.** The foreign-copy launch-record assertion is restored. The affected log is included with its full digest header. The six requested guard diagnostics plus the restart-value parser and anchor system-ID guard are bound to the exact candidate and control tree below. The previous round's affected log SHA-256 is `a13a8e4dc2f713c73c1b22357a542dc96482d2c827c9f1092b6a6d9eee829c6a`. Its omitted header is supplied in the review packet. The previous round's eight older mutants retain their recorded applicability limit.

## Changed executable files and tests

| Executable or test file | SHA-256 |
| --- | --- |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `src/upms/upgrade_capture.py` | `7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `tests/test_upgrade_image.py` | `93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0` |
| `tests/test_upgrade_source.py` | `53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96` |

The full staged diff is in `.dev/runs/claude-16cm32/bundle.md`. Neither existing review or ratification text nor the repository instructions were edited. The worktree and requested review evidence are left for Claude to integrate.

## Executions

The run root is `R/.dev/wip/i16c/r19/`. Python 3.12.16 and PostgreSQL 16.15 ran under `nice -n 19` with Unix sockets, disposable state and one test or probe runner at a time. Each raw log begins with HEAD, the dirty-path count and SHA-256 digests of files under test. Counterfactual logs also bind the one-change count against their control. The review packet reproduces the complete headers and selected outputs.

| Log | Result | SHA-256 |
| --- | --- | --- |
| `pg-file-settings.log` | Exit 0. | `1f4a74f5abb6a1aae5062556f1e1bcdfd59b77894212b75908739db57d414acd` |
| `pg-file-errors.log` | Exit 0. | `a05ca901a6c7559a0aeb6799d9ce0833f9cb6956d111315797a4f5d80768fc33` |
| `pg-config-check.log` | Exit 0. | `3e3ac235c20aba961bb96b903ca0c82245989af4cc819144d30535ecfbcbf037` |
| `image-first.log` | Ran 36 tests in 132.825s. FAILED (failures=1, errors=1). Exit 1. | `8144810e856fac8a0526e8b0aa886fc136d7ed82778e05d2010f20ba63f6a194` |
| `image-descriptor.log` | Ran 36 tests in 137.641s. FAILED (failures=1). Exit 1. | `4f72d314f95173eea6cbba61968cde21a409aa8b0039c613c5b130a5cb7bfe51` |
| `image-final.log` | Ran 36 tests in 137.346s. OK. Exit 0. | `3757a3742d44ff7e2458f461b795653b8abd97b3606e880600d64adfd0445715` |
| `affected-final.log` | Ran 117 tests in 241.725s. OK. Exit 0. | `5cbe44c5eff75e0846112ce143397f07abeea6d0516b634bca744ed8ea0b7299` |

The affected selection includes the starting-cut, committer, object-store, migration-contract and serving-exclusion modules plus the four ordinary restore cases named in the log. The public pending-upgrade test directly checks that the refused path left migration 45's registry row and worker grant absent. The executable delta also passed `git diff --check`. Tests used disposable clusters.

## Counterfactuals

The disposable control tree is a `git archive` of `b6a897fddf64ee53f3469b6e18a78db7d8442fd4` with the six executable/test overlays from this candidate. The full file and symlink-target manifest is `mutant-control-tree.sha256` with SHA-256 `3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c`. Each diagnostic verifies that exactly one file differs before execution and that the original manifest is restored afterwards. Its log records the exact replacement and SHA-256 of the changed tree manifest. The affected and image runs supply the matching controls. The discrimination criterion was the intended assertion failure without a setup or execution error.

| Log | Intended assertion | Result | SHA-256 |
| --- | --- | --- | --- |
| `mutant-locator-path.log` | Foreign identical archive no longer raises a refusal. | Ran 1 test in 9.019s. FAILED (failures=1). Exit 1. | `34ee6a1a47473e3b1620b007c140210f022463407132839af121a5c5805aec2c` |
| `mutant-suffix-target.log` | Wrong configured target no longer raises at the source cut. | Ran 1 test in 5.069s. FAILED (failures=1). Exit 1. | `510ebef21823d6a8562d8bbef0b0f3c23943d0ec933b5610804fce7077c2c8a9` |
| `mutant-verify-target.log` | The changed-target test finds 268,500 scratch bytes before the late refusal. | Ran 1 test in 13.217s. FAILED (failures=1). Exit 1. | `6023b58a5e0600def6ca20d138e6c60e4abdfd9bef8896489f12f3053ae9f91d` |
| `mutant-file-settings.log` | The source-only overridden listener assignment no longer raises. | Ran 1 test in 9.083s. FAILED (failures=1). Exit 1. | `75ce62db763031d4bedb522f682a68814110084d3f2676f238771ccade4d3632` |
| `mutant-password-presence.log` | The password presence negative no longer raises. | Ran 1 test in 9.087s. FAILED (failures=1). Exit 1. | `0cf596cfc4151252a9f2e6b74168b1f5ef831f34261eba0862ee4ff983f12262` |
| `mutant-lifecycle-stage.log` | The open lifecycle row no longer raises. | Ran 1 test in 9.123s. FAILED (failures=1). Exit 1. | `25209fef9f99cd91defe49b7d4b5bc194fe603ed9961e59fe1c27cccd5d6e19d` |
| `mutant-configuration-validation.log` | The invalid postmaster value no longer raises. | Ran 1 test in 1.040s. FAILED (failures=1). Exit 1. | `5efdd7b37d80ae0eccb9ddc7da53d1645cfe5ec96fbf6ae1f5d8f4679211e070` |
| `mutant-anchor-system-id.log` | The load into another database of the anchor cluster no longer raises. | Ran 1 test in 11.089s. FAILED (failures=1). Exit 1. | `7d39a9028546ba39c7995c2ed2deec2e38e3951a6e7e7f7a547bc2daba9158de` |

The retained probe and runner sources are digest-bound below. The control manifest includes the Git archive's regular-file bytes and symlink target strings. Its archive base and overlays fix executable modes through the Git tree and content-only substitutions.

| Artifact | SHA-256 |
| --- | --- |
| `pg-config-check.py` | `48c2f5c92bd0b7beb55cac9d71feb9c303ace7fca35c908fd23c76679a15f5c3` |
| `pg-file-errors.py` | `8fe88be65b6e1a921fdb7eedc4ac0a2577d29da0cf848cf75fc10ff381c0b22c` |
| `pg-file-settings.py` | `a75ead15ae7b51462959622051b7e2489b5eea1d5708746a9b1bb07fe33d19fb` |
| `run-tests.sh` | `0a100be3177eb469fd2baa15375a2be8f7c28940016ed81ef983aee42f84a50e` |
| `run-mutants.py` | `4ec989d1fe0c1a75e2755dc377b64814fa2586c8a06c004c1a10d838eed38a8c` |

## Material findings, envelope and variants

The material results are the observed PostgreSQL file-view ambiguity, the parser discriminator, the proven post-launch source/anchor configuration comparison, pre-import verification counterexamples and the independent three-cluster load. The remaining catalog limits come from the dump-based oracle and its resolution path. No delegate or second model ran in this implementation session.

The realized results and review evidence cover the disposable schema-44 capture and data-only archive anchor, archive path and suffix bindings, file and role drift, selected PostgreSQL catalog changes, scratch, key and payload effects, and the named affected regression checks. Material exclusions are the exact older predecessor build, complete suite and catalog enumeration, arbitrary PostgreSQL builds or extension GUCs, historical secret values and erased data, protected at-rest stage and scratch, complete live writer and restricted-reader/peer qualification, host restart, capacity enforcement, older binaries' handling of the v4 oracle, and corrected recovery and exchange. No deployed resource or scientific dataset was used. Only the code and artifact digests, scripts and disposable test/probe output are retained here.

This turn ran three candidate variants over `bb6c9f9`. The first added the last-assignment projection and parser discriminator but tried to reopen the private source's `/proc/self/fd` directory with `O_NOFOLLOW`. It produced the two documented failures. The second passed the supervisor's original source descriptor to the parser. The round trip then passed, and the same-cluster negative exposed a key-store path reused by the earlier positive in the same class. The third gives every verification fixture its own key and payload paths so the negative measures fresh state. The selection criteria were valid masked settings compare, invalid or changed settings refuse, and the independent pre-import controls measure only their own destinations. All three image runs reused the same test families. Three probes supplied 19 observations across 15 distinct configuration inputs. The two layered-file cases exposed view behavior, 11 individual assignments separated generic and specific errors, and the six startup-parser observations reused four of those assignments and added two. The intended discriminator was parser acceptance of valid pending-restart assignments and refusal of invalid effective settings. Eight one-guard variants branched independently from the repaired candidate and were discarded as diagnostic changes. The existing serving-exclusion run exercises serial and eight-thread check costs and two RPC shapes as part of the named regression. The timings carry no selection threshold. No held-out data, scientific model selection or performance claim is involved. The previous review/evidence records own the earlier rounds and overlap in their fixtures.

No consequential judgment relies on accepted D1/D2 authority. The D1/D2 tension search therefore has no triggered subject. The local D3/D4 authority chain, prior review, disposition and handoff were read. External issue systems and production records were outside this offline run.

## Authority and remaining work

**Possible SERIOUS CHALLENGE carried forward.** D4 0.15 M3.4 and its independent review F15-02 leave the criterion for independently bound writer evidence undefined for future post-archive direct capture. This staged profile requires the authenticated archive-publication suffix. Gate A owes the criterion before expanding it. No new possible Serious Challenge to ratified D3 0.3 surfaced in this bounded repair.

Claude's exact cross-family review is pending. Gates A–D still owe the independently derived reference and positive catalog coverage, exact build and restricted-reader qualification, protected allocations and capacity, restart custody, corrected recovery and exchange, and acceptance. The private oracle's rule-source digest remains owed. Public upgrades continue to refuse before the first migration write.

## Log identity headers

The identity prefixes below retain HEAD, dirty-path counts and file digests. Probe script paths are relative to the retained run directory. The raw logs and review packet retain the complete headers, including commands.

### `pg-file-settings.log`

`````text
b6a897f
Dirty paths: 0
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
ba67fb657033527b745860664a9c80544ec2ecbb124f2bd74d2715808bc3905e  src/upms/upgrade.py
f983ab2c565898482ec2f92dbcb71004261111a621bf0e66c7b314e0cf7a7c1c  src/upms/upgrade_roles.py
a75ead15ae7b51462959622051b7e2489b5eea1d5708746a9b1bb07fe33d19fb  pg-file-settings.py
`````

### `pg-file-errors.log`

`````text
b6a897f
Dirty paths: 0
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
ba67fb657033527b745860664a9c80544ec2ecbb124f2bd74d2715808bc3905e  src/upms/upgrade.py
f983ab2c565898482ec2f92dbcb71004261111a621bf0e66c7b314e0cf7a7c1c  src/upms/upgrade_roles.py
8fe88be65b6e1a921fdb7eedc4ac0a2577d29da0cf848cf75fc10ff381c0b22c  pg-file-errors.py
`````

### `pg-config-check.log`

`````text
b6a897f
Dirty paths: 0
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
ba67fb657033527b745860664a9c80544ec2ecbb124f2bd74d2715808bc3905e  src/upms/upgrade.py
f983ab2c565898482ec2f92dbcb71004261111a621bf0e66c7b314e0cf7a7c1c  src/upms/upgrade_roles.py
48c2f5c92bd0b7beb55cac9d71feb9c303ace7fca35c908fd23c76679a15f5c3  pg-config-check.py
`````

### `image-first.log`

`````text
b6a897f
Dirty paths: 6
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
56afc277f772e87ad170a3e30930c654effcbbdc931b1e0c436957ca90cf9487  src/upms/upgrade_capture.py
18bb53d5e326cd636a6d012d7a32d17e9b6758aa9dce49ebcc5e5ccdc55c7e86  src/upms/upgrade_custody.py
7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826  src/upms/upgrade_image.py
71bea91a5410c56f13b8e8537ccf25f9dfce0af1a7907d117849e4c532b6b99f  src/upms/upgrade_log.py
a5b0da3b9918dfe4a9a8b506f2500f195202687c31d74e60b0637a9a692d3036  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7  tests/test_committer.py
0cdb3d28fb12a2457d23b37ee6f39da340508185b47fd0e2fa8c9e7a0a086452  tests/test_migration_contract.py
b19eab90da2591e7fd3280ac411ff39e1c4813092c41db6d8575e24abaf4777f  tests/test_objectstore.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
eef80bf77b81e72b7af89f01eb89d50cdc03185b022fdb1ff069344cfc591586  tests/test_restore_assembly.py
8083119cb76fa89481aca224d9d32bc37cce45d932d4d613af99a153f869df8a  tests/test_serving_exclusion_db.py
de7d02121dacff8e68433c1200b7f66055ca5de4218202bb287de6790d9f3669  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
`````

### `image-descriptor.log`

`````text
b6a897f
Dirty paths: 6
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
18bb53d5e326cd636a6d012d7a32d17e9b6758aa9dce49ebcc5e5ccdc55c7e86  src/upms/upgrade_custody.py
7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826  src/upms/upgrade_image.py
71bea91a5410c56f13b8e8537ccf25f9dfce0af1a7907d117849e4c532b6b99f  src/upms/upgrade_log.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7  tests/test_committer.py
0cdb3d28fb12a2457d23b37ee6f39da340508185b47fd0e2fa8c9e7a0a086452  tests/test_migration_contract.py
b19eab90da2591e7fd3280ac411ff39e1c4813092c41db6d8575e24abaf4777f  tests/test_objectstore.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
eef80bf77b81e72b7af89f01eb89d50cdc03185b022fdb1ff069344cfc591586  tests/test_restore_assembly.py
8083119cb76fa89481aca224d9d32bc37cce45d932d4d613af99a153f869df8a  tests/test_serving_exclusion_db.py
de7d02121dacff8e68433c1200b7f66055ca5de4218202bb287de6790d9f3669  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
`````

### `image-final.log`

`````text
b6a897f
Dirty paths: 6
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
18bb53d5e326cd636a6d012d7a32d17e9b6758aa9dce49ebcc5e5ccdc55c7e86  src/upms/upgrade_custody.py
7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826  src/upms/upgrade_image.py
71bea91a5410c56f13b8e8537ccf25f9dfce0af1a7907d117849e4c532b6b99f  src/upms/upgrade_log.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7  tests/test_committer.py
0cdb3d28fb12a2457d23b37ee6f39da340508185b47fd0e2fa8c9e7a0a086452  tests/test_migration_contract.py
b19eab90da2591e7fd3280ac411ff39e1c4813092c41db6d8575e24abaf4777f  tests/test_objectstore.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
eef80bf77b81e72b7af89f01eb89d50cdc03185b022fdb1ff069344cfc591586  tests/test_restore_assembly.py
8083119cb76fa89481aca224d9d32bc37cce45d932d4d613af99a153f869df8a  tests/test_serving_exclusion_db.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
`````

### `affected-final.log`

`````text
b6a897f
Dirty paths: 6
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
18bb53d5e326cd636a6d012d7a32d17e9b6758aa9dce49ebcc5e5ccdc55c7e86  src/upms/upgrade_custody.py
7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826  src/upms/upgrade_image.py
71bea91a5410c56f13b8e8537ccf25f9dfce0af1a7907d117849e4c532b6b99f  src/upms/upgrade_log.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7  tests/test_committer.py
0cdb3d28fb12a2457d23b37ee6f39da340508185b47fd0e2fa8c9e7a0a086452  tests/test_migration_contract.py
b19eab90da2591e7fd3280ac411ff39e1c4813092c41db6d8575e24abaf4777f  tests/test_objectstore.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
eef80bf77b81e72b7af89f01eb89d50cdc03185b022fdb1ff069344cfc591586  tests/test_restore_assembly.py
8083119cb76fa89481aca224d9d32bc37cce45d932d4d613af99a153f869df8a  tests/test_serving_exclusion_db.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
`````

### `mutant-locator-path.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
e2e6798e2b16d48cfe3e40dadaf1a99298b5ed2d0873973446bf2237ab25b41b  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: a3a3dae7f07188457e83fdb10e44d7ae30940139675acbeb27e3330a6b880ff9
Change: src/upms/upgrade_capture.py
Before: 'if target["class"] == "local" and selected.path == os.path.join(target["locator"]["path"], name)'
After: 'if target["class"] == "local"'
`````

### `mutant-suffix-target.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
0bee915d627ab0a2977ce595767fe89118bdcac5a18954c31267d008c8d2c7c7  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: ee5224043f94bf39b7c50702c6c5e3788131783aee42d9b883be9ff3b7e0ef0d
Change: src/upms/upgrade_source.py
Before: ' or target_id != archive_target'
After: ''
`````

### `mutant-verify-target.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
c0d89dc5dccd30d4c842d93fb541cdce34e471193a2c39e6cb86395d0d5f3cdd  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: 80b14fbd22bd096598a156abdbd77d23e4a7aa773705deb212ad91be711ab3f9
Change: src/upms/upgrade_capture.py
Before: '        if archive_target != binding["ordinary_archive_target"]:\n            raise _refuse("image_verification_binding")\n'
After: ''
`````

### `mutant-file-settings.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
7b898fc1e14a2e91571647049cfd68efa65a5493af89fcead1e7b480abbdd0fa  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: 37cedc1368f412b68574c56a5f55db43fda0f5a92436a8385f707269a65304bf
Change: src/upms/upgrade_roles.py
Before: '"file_settings": file_settings'
After: '"file_settings": {}'
`````

### `mutant-password-presence.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
7360c9b531768ebb8ba981277f0aadf48683d426e072d6e7d11252df7608d139  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: 75d9fedbb0d101c7e6ef181e933c321828c59b88bc4f05f0055d01cd98c84eba
Change: src/upms/upgrade_roles.py
Before: 'rolpassword IS NOT NULL'
After: 'FALSE'
`````

### `mutant-lifecycle-stage.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7d92018ea9fd54656e319098a3ee2b70f68861dfb2ad98b2e04cecbba824f730  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: ae08ce42459c88376bd1f1ef8d4f869a38b1a83893016d09aad0e4200ab2ca61
Change: src/upms/upgrade_capture.py
Before: ' OR EXISTS (SELECT FROM upms_meta.lifecycle_stage)'
After: ''
`````

### `mutant-configuration-validation.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
7c7443c16c063497b50af852e9e5cd6a81513d67eeadedb07fd8cfb6ecd2a275  src/upms/upgrade_capture.py
40673c010787dcb3d80b6604cf8e4b51a2620dfc43dd1496d223998d318786bd  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: 2b6b231dc3bc93a56cc993123577fbb89e011a5419f4870136d0afbcc5a0b892
Change: src/upms/upgrade_roles.py
Before: '                upgrade.config_value(cfg, data, "data_directory", data_fd=data_fd, config_file=config_file)'
After: '                pass'
`````

### `mutant-anchor-system-id.log`

`````text
b6a897f
Parent dirty paths: 6
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
8174f7231d940e2364872d2062c335e973c8d2efa4d2dc595c11f3f5e4889c1f  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952  src/upms/upgrade_source.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
93ca875accb23a26c42d65ea97a9c25646751d0a31774b1e796fbe1f972f56d0  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: b6a897fddf64ee53f3469b6e18a78db7d8442fd4
Parent executable diff SHA-256: 5decccb604cd8cd44da9c789282b6ec7bf2d91a3ab73e83413f9bfa190769e37
Full control archive+overlay manifest SHA-256: 3144820dc44cdb726bcd7c4fa9e6dcff79c6b00b7fa1013098e7b105892e9b7c
Full mutated tree manifest SHA-256: c86a7b5113ac271ae33be5184e1a973e83aaafbd5dc70b6f4382146d580faa15
Change: src/upms/upgrade_capture.py
Before: ' or system_id == anchor_id'
After: ''
`````

