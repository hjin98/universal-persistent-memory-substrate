# UPMS increment 16c staged capture third repair evidence

16 December 2026 · GPT-6.2 Sol (OpenAI, AI), as assigned · SSDP 7.2.1 · Staged D4 evidence for Claude Opus 5.5 review.

## Subject and authority

The executable baseline is `b5406ea787ae7b504c6c2662e0111d73768fb6a7`. The worktree began clean on `upms-increment-16c-merged` at `8a0ee9ce8fb48a571ecf9e4cae013443f94c485b`. The intervening commit records the prior review and disposition and updates the workplan index. The full-index executable and test diff over the baseline has SHA-256 `778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d`. Claude owns integration, the commit and the fresh independent review.

This run covers N1–N5 only. The public upgrade refusal precedes the first migration write. Existing owner gates govern attempts, deployment and exchange. An unrelated untracked Gate B proposal appeared during the run and is outside this subject.

| Role | Bound artifact | SHA-256 |
|---|---|---|
| D-208 owner ratification | `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| D-208 D4 0.77 | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| D3 0.3 owner ratification | `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Ratified D3 0.3 | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| Ratified interpretations N3-01 and N3-02 | `UPMS_Increment_16c_Recovery_Image_D3_0_3_Review_Disposition.md` | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| Reviewed D4 proposal 0.15 | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| D4 0.15 review | `UPMS_Migration_Contract_0_15_Claude_Opus_5_5_Review.md` | `63106e6ecc89d139dc70fc995e1da964735fc0ca4d4a984a3fe12a0090fbc801` |
| D4 0.15 review disposition | `UPMS_Migration_Contract_0_15_Review_Disposition.md` | `32b225c28720cc44780e9df11d153fca9889db0b50ae33b5573ff355f233939e` |
| N1–N5 independent review | `UPMS_Increment_16c_Capture_Second_Repairs_Claude_Opus_5_5_Review_2026-12-16.md` | `84328ab4369e548d239d085d4005b9cf4d1cf1295fe270647321ea5642ac93c0` |
| N1–N5 disposition | `UPMS_Increment_16c_Capture_Second_Repairs_Disposition_2026-12-16.md` | `75a11ad3f74540553d7852edc9af911aeea424423b6a31e35df7da161a2c38e3` |
| Prior staged evidence | `UPMS_Increment_16c_Capture_Second_Repairs_Evidence_2026-12-16.md` | `a101a1dac378a7f9fbe92c4426d92c0b0fc1381312fa70ba01c93bec3fcecc3e` |
| Prior tool-free packet | `.dev/runs/claude-16cm32/bundle.md` | `ec17b8885b8a8c60f08e495a8c2a5ae08a00436b77b1edc179692220d344eb97` |

## Repairs and proposed readings

| Finding | Staged repair and witness |
|---|---|
| **N1** | Before opening the image into scratch, require the stage's effective `SHOW listen_addresses` to be empty. A nonempty value refuses with `image_verification_target`. The negative substitutes `*` only for this SQL result on a real Unix-socket stage and checks empty scratch, absent key file, empty payload inventory, absent canonical schema and an unchanged launch record. The real positive uses an empty setting. The proposed operator procedure requires anchor and stage command-line overrides for their own network, authentication and path settings. |
| **N2** | Capture and verification compare the supplied anchor's actual PostgreSQL system identifier with the bound source identifier and refuse at `image_anchor_cluster` on equality. Each test opens a real copy of the stopped source's disposable data directory, starts it on a separate Unix socket, and restores the ordinary archive into a new database in that clone. Capture refuses before source launch and either image name. Verification refuses with no scratch, key, payload or schema writes. Both preserve the launch record. C1 still needs an independently sourced anchor. |
| **N3** | The focused local-cluster test writes `max_connections = 101` to the auto configuration without restarting, observes a different effective value, and computes a digest different from the baseline through the parser branch with no source directory descriptor. The case also retains the prior folding and error checks. |
| **N4** | Both tests read the current archive-restored configuration through `backup.current_config` and change only one leaf on the selected target. The foreign-path negative changes `locator.path` while retaining the normalized row shape and authenticated ID. It launches the source and refuses at `archive_projection`, leaving a clean stopped source, intact record and no image. The verify-side negative changes only `target_id`, retains the locator, and refuses at `image_verification_binding` before any import. |
| **N5** | Three single-clause diagnostics discriminate dropping unapplied rows, dropping the context check and dropping the exact message check. The context test uses a real backend rejection of `default_text_search_config = 'pg_catalog.upms_fixture_missing'`, which the startup parser accepts. The message test supplies a specific error on the real pending-restart row while leaving the parser's local file input valid. The event-trigger negative and its capture positive both give the source and anchor the same no-op trigger function. The positive removes the trigger from the disposable source before capture and seals an image. |

**Proposed C1 reading of D3 0.3 cut rule 2 and D4 0.15 M2/M3.** The caller supplies an isolated anchor from known migrations and the verified archive's data-only restore, with independent DDL, role and file-setting provenance and the pre-launch locator. For a restart-pending postmaster assignment, the anchor and stage must be local to the supervisor with readable data and configuration paths. The source uses its held descriptor. The anchor and stage parser re-resolves the observed paths, so the caller must keep them stable throughout both reads. System-identifier inequality establishes a distinct identifier. Independent provenance remains a separate caller responsibility.

**Proposed C5 reading of D3 0.3 cut rule 2 and D4 0.15 M2/M3.3.** Within the pinned PostgreSQL 16 staged profile, compare the last effective file assignment per case-folded name after the maintenance exclusion. Compare network, authentication and path file values while each anchor and stage uses its own explicit PostgreSQL command-line overrides for effective isolation. Verification requires an empty TCP listener setting. Authentication policy and effective path isolation are operator obligations. The credential-free digest covers values with parse-level validation. Gate A still owes profile-level validation of effective isolation, required runtime and configuration behavior, and approval of the role and catalog coverage.

**Proposed Gate A parser and catalog limits.** `postgres -C` reaches parse checks. Later cross-parameter startup checks, such as `wal_level=minimal` with `max_wal_senders>0`, and actual library load are outside that parser evidence. A valid configuration in another context may be refused if the current backend cannot resolve a database-local setting. The join with `pg_settings` can return no context for canonical mixed-case names such as `DateStyle`, `IntervalStyle` and `TimeZone`. An error in such a row fails closed. `SET LOCAL lc_messages` depends on an active transaction; without one, localized generic messages may fail closed. The view and parser read the files separately, under the required stable configuration and path envelope. The earlier standalone parser probe omitted `-c data_directory=…`; the focused digest test and mutations exercise the product command, which includes that option. The catalog oracle still owes a positive coverage and exclusion policy for `pg_catalog` objects, extension members and the scope of `upgrade_source._snapshot`. File provenance, runtime-only settings, HBA file contents, shared comments and labels, and tablespace definitions remain outside C5.

## Changed files and executions

| File | SHA-256 |
|---|---|
| `src/upms/upgrade_capture.py` | `d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f` |
| `tests/test_upgrade_image.py` | `d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2` |
| `workplans/active/UPMS_Increment_16c_Staged_Capture_D4_Operator_Procedure_Proposal_2026-12-16.md` | `4d85f189932e51fe79dd04251c3d28752207450bb7bd8db43f212df5942f6f9f` |

This evidence and the next tool-free packet at `.dev/runs/claude-16cm33/bundle.md` complete the handoff. The packet embeds this record and its digest. All log names below resolve under `.dev/wip/i16c/r20/` in the repository root.

The pinned environment reports Python 3.12.16 and PostgreSQL 16.15. All databases were disposable and used Unix sockets. The image suite ran first, followed by the affected regression and then the isolated counterfactuals. All tests used `nice -n 19` and executed serially. Each log starts with the short HEAD, dirty-path count and relevant test/source digests. The count rose after the procedure draft and the appearance of the unrelated proposal. The executable/test digests identify the same candidate in both control logs.

| Log | Result | SHA-256 |
|---|---|---|
| `image-final.log` | 42 in 162.891 s. OK. Exit 0. | `94992c17ab3ae4b1d0433a1ceb33f71c1bd1be72bc931c61f62ab466b2f5de7e` |
| `affected-final.log` | 117 in 241.509 s. OK. Exit 0. | `db3c6cd2688dfc492f10f2d9fed4de965fcd3f11b0610194c0c52e07affa4a9d` |

The affected selection is `test_upgrade_source`, `test_committer`, `test_objectstore`, `test_migration_contract`, `test_serving_exclusion_db` and the four ordinary restore cases named in the log. The public pending-predecessor check asserts that migration 45's registry row and worker grant are still absent after refusal. The executable diff passed `git diff --check`.

## Counterfactuals

Each mutation starts from an archive of the exact worktree base with the final two executable/test overlays, in a disposable directory. The runner verifies a single changed file before each test, then restores the full control manifest. The manifest includes file bytes and symlink targets. The test must fail at the intended assertion without a fixture or execution error.

| Log | Single change | Intended assertion | Test result | SHA-256 |
|---|---|---|---|---|
| `mutant-stage-listener.log` | Remove the effective listener comparison in `src/upms/upgrade_capture.py`. | `UpmsError not raised` | 1 in 13.282 s. FAILED (failures=1). Exit 1. | `dca0506516c74e79f89259a4b6ccb99c7d43ecd62b02a05984d99ff30ae13b50` |
| `mutant-capture-anchor-id.log` | Remove the capture source/anchor identifier check in `src/upms/upgrade_capture.py`. | `UpmsError not raised` | 1 in 11.136 s. FAILED (failures=1). Exit 1. | `4226331769baee27dc44c89588acc6aa50ae13b2f2e7461fddb05861c425ab0a` |
| `mutant-verify-anchor-id.log` | Remove the verification source/anchor identifier check in `src/upms/upgrade_capture.py`. | `UpmsError not raised` | 1 in 15.427 s. FAILED (failures=1). Exit 1. | `effaa0b543e87e45b89dd8a7127bf634e2a08e54ebf6bcea630efef526f7a9e7` |
| `mutant-file-applied-filter.log` | Add exactly the former applied-row filter to the file view in `src/upms/upgrade_roles.py`. | `UpmsError not raised` | 1 in 8.953 s. FAILED (failures=1). Exit 1. | `b22d2ece19e46db97481a63b70813663187f8867e7090c69e62ce0c87b0247bd` |
| `mutant-file-error-context.log` | Remove only the postmaster context clause in `src/upms/upgrade_roles.py`. | `ValueError not raised` | 1 in 0.984 s. FAILED (failures=1). Exit 1. | `cabe0028e9aee65e5e0772f1d79ae95e72bd286c531259455f1de6a30338b411` |
| `mutant-file-error-message.log` | Remove only the exact error-message clause in `src/upms/upgrade_roles.py`. | `ValueError not raised` | 1 in 0.992 s. FAILED (failures=1). Exit 1. | `b75deeed6ea3dfdbfd1c9380530c039fa1d63d4e7fd867b05612634a0e67bf60` |

| Retained execution artifact | SHA-256 |
|---|---|
| `run-tests.sh` | `0a100be3177eb469fd2baa15375a2be8f7c28940016ed81ef983aee42f84a50e` |
| `run-mutants.py` | `ba28a880a32126ef6a8e3d58c4b183c62416e76a9b6162d3238ee7397f1b1f39` |
| `mutant-control-tree.sha256` | `9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b` |

## Material findings, coverage and selection

The findings are the successful rejection of the effective-listener witness and both source-clone anchor placements, the successful local pending-restart digest, the single-leaf target refusals, the diagnostic difference between backend check and startup parser, and the trigger function/trigger pair. The context diagnostic uses the real database behavior. The nonempty effective listener and specific error use deliberate single-observation substitutions at the connection boundary. PostgreSQL stays on Unix sockets and the startup parser reads its real files.

The realized evidence covers the staged schema-44 fixture, all named capture and pre-import state checks, the public migration-45 refusal, and the named affected modules. The materiality criterion is whether a missing check can change capture or load eligibility, the source cut or the refusal boundary. This round did not execute the exact historical predecessor checkout, complete catalog or parameter coverage, actual nonempty TCP binding, production peer or authentication checks, storage protection and restart qualification, enrollment, durable custody, capacity, corrected migration, exchange, or the full repository suite. No scientific dataset or gate-qualification claim is involved. The branch is uncommitted. No delegates ran.

There was one product candidate relative to `b5406ea` and six one-change diagnostic variants, each branching independently from the final candidate. The selection criterion was the requested refusal point and untouched-state trajectory, plus the intended assertion failure for each removed check or restored filter. The diagnostics reuse their corresponding image-suite tests and fixtures. The focused parser and event-trigger cases are positive/negative values or conditions within those tests. The affected suite also reports its existing serial, eight-thread and two-RPC timing cases. Timings carried no selection threshold. No held-out data, scientific pipeline selection or earlier variant count is claimed. Earlier candidate and mutant lineages are recorded in the previous evidence.

No decision here depends on accepted D1/D2 authority. I therefore made no D1/D2 tension search. The local D3/D4 authority chain and recorded review findings supplied the staged contract. External issue systems and production records were outside the offline execution.

## Remaining work and possible Serious Challenge

Claude owes integration and fresh tool-free cross-family review of this candidate. Gate A still owes code-held anchor provenance, the approved positive coverage and exclusion policy, effective isolation and role/reader qualification. Gate B and subsequent gates retain their existing work.

**Possible SERIOUS CHALLENGE carried forward to D4.** Migration contract 0.15 M3.4 and review F15-02 leave the independently bound writer witness open for a future profile admitting post-archive direct capture. The 0.15 review disposition gives the two admissible evidence classes and excludes unlogged effects from the first profile. The staged candidate requires the authenticated archive-publication suffix. An expanded profile still needs an explicit witness and acceptance criterion for each newly admitted effect. No new possible Serious Challenge to ratified D3 0.3 surfaced.

## Log identity headers

### `image-final.log`

`````text
8a0ee9c
Dirty paths: 2
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f  src/upms/upgrade_capture.py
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
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests tests.test_upgrade_image
`````

### `affected-final.log`

`````text
8a0ee9c
Dirty paths: 4
d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b  src/upms/archive.py
dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e  src/upms/backup.py
fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4  src/upms/crypto.py
46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b  src/upms/daemon.py
35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21  src/upms/restore.py
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f  src/upms/upgrade_capture.py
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
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Python 3.12.16
postgres (PostgreSQL) 16.15
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_source tests.test_committer tests.test_objectstore tests.test_migration_contract tests.test_serving_exclusion_db tests.test_restore_assembly.RestoreLogic.test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping tests.test_restore_assembly.RestoreLogic.test_archive_test_restore_does_not_sweep_or_require_a_clear_live_journal tests.test_restore_assembly.ArchiveRestoreCommands.test_BK1_BK11e_T156_live_archive_is_first_and_new_credentials_gate_reading tests.test_restore_assembly.ArchiveRestoreCommands.test_BK1_BK11e_stopped_instance_requires_live_owner_and_verified_archive
`````

### `mutant-stage-listener.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
eb64abeee775e796d49b64e39100343981079263b8f7e8b7e7cc470ce4b2db46  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: 605ffd1a14449c855bd49e040860a8a1137f2168ec438a6c8303b1cb17af28e6
Change: src/upms/upgrade_capture.py
Before: '        if listen_addresses != "":\n            raise _refuse("image_verification_target")\n'
After: ''
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageCaptureCase.test_tcp_listener_refuses_before_import
`````

### `mutant-capture-anchor-id.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
1b430cc76819050e96e98557b05bfe270611ff395b33317856425bc8c954a918  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: 95e116f5d23f1dbb1fb0d434bff6eea4d8e45c28eb87a9f990cf5b5dd9250098
Change: src/upms/upgrade_capture.py
Before: '        anchor_system_id, = anchor.execute(\n            "SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()\n        if str(anchor_system_id % (1 << 64)) == record["cluster"]["system_identifier"]:\n            raise _refuse("image_anchor_cluster")\n'
After: ''
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageCaptureCase.test_source_cluster_anchor_refuses_before_launch
`````

### `mutant-verify-anchor-id.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
597d076c8c60cd098522aeea11c3a9f089e49afc99abb29c6b913e57655e75fb  src/upms/upgrade_capture.py
e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: 5d963d85e4b593b5aa46d96447a79a528918cc1b0edeeb9dfe38a792767ece04
Change: src/upms/upgrade_capture.py
Before: '        if str(anchor_id % (1 << 64)) == record["cluster"]["system_identifier"]:\n            raise _refuse("image_anchor_cluster")\n'
After: ''
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageCaptureCase.test_source_cluster_anchor_refuses_before_import
`````

### `mutant-file-applied-filter.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f  src/upms/upgrade_capture.py
248476eefa83beda1367e689cbec5588c4c252ba4b04dea3d9f3a420af2c3f34  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: d1c2d38863c29ff9c76d8766af49a4a15fbe69156d59a83dcaae2265c1a44162
Change: src/upms/upgrade_roles.py
Before: ' ORDER BY f.seqno'
After: ' WHERE f.applied ORDER BY f.seqno'
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageRoleDatabaseCase.test_source_overridden_postmaster_setting_refuses_before_capture
`````

### `mutant-file-error-context.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f  src/upms/upgrade_capture.py
36f12a8f6d98580672a456ed30e990ae7261d7d8fcea056f793112830f617a38  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: 0f4d8e653410937f0c46e0eb777dc2e734e35fff10aab574cbbbd4a381368051
Change: src/upms/upgrade_roles.py
Before: ' or context != "postmaster"'
After: ''
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageFileSettingsCase.test_non_postmaster_error_refuses_even_if_startup_parser_accepts
`````

### `mutant-file-error-message.log`

`````text
8a0ee9c
Parent dirty paths: 4
Counterfactual dirty paths against control: 1
5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250  src/upms/upgrade.py
d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f  src/upms/upgrade_capture.py
6cb48d1d97a30091e2ddebbcd89385a7cb202eff95c9fe97a5636527a9ce9110  src/upms/upgrade_roles.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
a7505c97824ca39f2277e729e945123799837d68e12849ba5df1cbe935ab6c6e  tests/base.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d  tests/test_backup.py
842b2337d07ed61ba24d22b012473c101a499cda09e2265b61bfac79e50f6a7e  tests/test_restore.py
d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2  tests/test_upgrade_image.py
53c73bbf431253319f27b1c1a0685cb90991653c209bbccf0168e8da68c97a96  tests/test_upgrade_source.py
Full parent HEAD: 8a0ee9ce8fb48a571ecf9e4cae013443f94c485b
Parent executable diff SHA-256: 778fd24d6ad55ead6c36a68976d6120f35e581534b190d70554b2502b130a30d
Full control archive+overlay manifest SHA-256: 9b04ba644758724cd042a2bb3a910f22ff02946d4449b3759fdd0aff22e0823b
Full mutated tree manifest SHA-256: 02a8daee1d8221290979833ee8bfcac9ac9b6bce77879e331bd3853c0bca2bf9
Change: src/upms/upgrade_roles.py
Before: 'error != "setting could not be applied" or '
After: ''
Command: UPMS_PG_BIN=R/.dev/env/bin UPMS_PG_TCP=0 PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests -v tests.test_upgrade_image.ImageFileSettingsCase.test_specific_postmaster_error_refuses_even_if_startup_parser_accepts
`````

