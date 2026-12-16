# UPMS increment 16c staged capture review repairs

16 December 2026 · Codex (OpenAI family), implementing under the brief's GPT-6.2 Sol assignment · SSDP 7.2.1 · staged D4 evidence for independent review.

## Subject and authority

The worktree began clean on branch `upms-increment-16c-merged` at `e38f6b464d2d9d867b3f0db25a9c311036148586`, over `0bf56cc`. The executable files in `src/` and `tests/` matched the reviewed `1da942f30a4c242e631e864f9ddd395e8bdb99b3`. The subject is the uncommitted executable delta from that baseline and the file hashes below. Claude owns integration and the next independent review.

| Input | SHA-256 |
|---|---|
| D-208 owner ratification, `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` in the root checkout | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| D4 0.77, `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` in the root checkout | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`, ratified | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| `UPMS_Increment_16c_Recovery_Image_D3_0_3_Review_Disposition.md`, ratified interpretations N3-01/N3-02 | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md`, staged D4 basis | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `UPMS_Migration_Contract_0_15_Claude_Opus_5_5_Review.md`, scoped PASS | `63106e6ecc89d139dc70fc995e1da964735fc0ca4d4a984a3fe12a0090fbc801` |
| `UPMS_Increment_16c_Encrypted_Capture_Claude_Opus_5_5_Final_Delta_Review_2026-12-16.md` | `38f58fe352ff8ffe6eef3edc596977ed85450c1b04f6b09e5c033355426e562d` |
| `UPMS_Increment_16c_Encrypted_Capture_Final_Delta_Review_Disposition_2026-12-16.md` | `1a6cbf78806ed54ffeda9a404945c408c021ebf56dc0a9149894742ebc2e35f7` |
| `.dev/wip/i16c/HANDOFF-CLAUDE-2026-12-16.md` | `31dddb87828174df2c949bea1c6623e1ff05a1d8988fa5fb906cde08871b5eec` |

## Finding dispositions and proposed readings

- **C1.** The staged path detects drift between the source and a caller-supplied anchor cluster. The anchor's DDL provenance and its global role state are caller obligations. Gate A owes construction from manifest-pinned migrations in the capture owner and a code-held reference for qualified schema-44 role and database provisioning. An anchor provisioned from drifted source globals or unrestricted source DDL can reproduce that drift.
- **C2.** Proposed reading of D3 0.3's ordinary-archive custody clause and D4 0.15 M3.2. The applicable directory is the canonical local backup target's locator, the location used by the ordinary writer. The selected absolute path must exactly match that locator joined to the archive basename. The source proof checks the target ID against the authenticated publication suffix and current inventory row, and compares source backup configuration against the anchor. The signed image binding carries the target ID, basename and digest. Verification rederives the configured target and remeasures the path before protected import. A separately validated byte-identical copy elsewhere refuses before launch. An additional source-cut control checks an independently supplied wrong target ID. The row lacks historical filesystem inode data. The captured device and inode are those measured at validation and checked under the configured path.
- **C3.** `_catalog_digest` hashes the pinned database-wide `pg_dump --schema-only` output plus extension names and versions. It supplies neither `--no-owner` nor `--no-privileges`. In separate pre-archive fixtures the existing function, a table grant, a table owner change and an additional schema each differ from the data-only anchor and refuse at `image_catalog` before either image name appears. This adds evidence of existing behavior, consistent with the review's N2 correction. The observation covers PostgreSQL's dump output, with extension-member definitions suppressed by PostgreSQL and other classes outside that output excluded from the catalog claim.
- **C4.** The pre-launch negative mutates the inventoried entry and asserts `Server._launch_attempted` stays false. The post-launch injection runs via `hit` with PostgreSQL's PID file present. The post-stop check refuses publication and retains only the registered partial, with the original stopped and the prepared fence present. The post-capture negative requires zero scratch bytes, key imports, payload imports and canonical schemas on the destination. The stage-role test changes a real cluster role immediately after the real restore, before the final snapshot, and observes `image_oracle` after load.
- **C5.** The projection observes only `rolpassword IS NOT NULL` from `pg_authid` for passwords. It hashes applied assignments from `pg_file_settings`, excluding the keys in `_MAINTENANCE_SETTINGS`. Proposed reading. Compare file assignments independently of runtime overrides, using the file's setting representation. Equivalent spellings can refuse. The image holds only the projection digest, with no projected password values, file paths or raw settings. Separate negatives set a password on `upms_worker` and write `ALTER SYSTEM SET lock_timeout = '500ms'`. The projection excludes `pg_hba.conf`, shared comments, shared security labels and tablespace definitions, ownership, ACLs and options. The database's default tablespace name remains a database field. The file view is an observation under the caller-held fence. Historical file contents and settings from non-file sources are outside that part of the observation. The private oracle and projection identifiers advance to v3 and v2 because the signed binding and compared fields changed.
- **C6.** The checks see the markers before launch and after stop under the required writer exclusion. A same-UID breach can plant a `backup_label` between the check and launch. PostgreSQL can consume it and leave `backup_label.old`. A checkpoint witness remains outstanding if that actor comes into scope.
- **C7.** Capture refuses a real `upms_meta.lifecycle_stage` row at `image_key_transition`. The probe remains unscoped within the single-tenant profile. In the paired destroyed-version controls the canonical row stays destroyed. Capture refuses with its KMS secret present and succeeds after the fixture creates and removes the secret.

## Limits and gate status

- File capture measures bytes and device, inode, size and `ctime_ns` of the configured entry. Timestamp resolution depends on the filesystem. The configured path match is absolute and lexical, with configured parent symlinks followed and leaf symlinks refused. A same-UID race within a re-proof and custody across reboot remain outside the evidence. Selection refusals retain the `archive_failed` / `part=selection` shape.
- The archive-copy operation relies on `ArchiveCopy.validate` for typed fields and transition checks. The packet supplies that owner. Coverage of optional `attempt` and other accepted fields is based on inspection of the validator and the existing log/starting-cut controls. There is no new exhaustive validator test campaign. The exact timestamp round-trip can fail closed on alternate historical spellings such as a trailing `Z`. An older binary's handling of a v3 prepared record remains untested in this cycle.
- The oracle carries a version label. Binding a digest of the rule source remains owed. The staged payload/key witness covers the declared schema-44 fixture and its references. Wrapped bytes outside `key_inventory`, every unreferenced live `unit_data` wrapper and erasure of all accepted historical data remain outside this evidence.
- Gate A owes the code-held anchor, production role provisioning, positive catalog coverage, and deployment reader/build/peer and live writer qualification. Gates B through D owe protected stage and scratch allocation, enforced capacity and restart custody, corrected recovery and exchange, and full acceptance evidence. The public pending-upgrade refusal remains effective before migration 45 mutates the registry or installs its worker grants. This staged evidence awaits cross-family review.
- **Possible Serious Challenge.** No new challenge to the ratified authority surfaced. F15-02 in the scoped D4 0.15 review still identifies a possible D4 challenge at M3.4. The criterion for independently bound writer evidence is undefined for future post-archive direct captures. The tested profile admits only the authenticated archive-publication suffix after the cut. Gate A owes the criterion before widening that profile.

## Evidence envelope and lineage

The material findings are the old archive-identity gap, the dump's demonstrated ACL/owner/schema coverage, the re-proof distinctions, the password-presence and file-setting comparisons, and the key/lifecycle witnesses described above. All realized results are disposable software tests. No other agent or model was run.

The examined envelope is the real PostgreSQL capture and archive validation/restore harness, schema-44 migrations with the synthetic cut, role, file and catalog injections, image/table/payload/KMS observations, and the selected affected regression. Material exclusions include rerunning the exact older predecessor, production configurations or secrets, actual host restart, full ingress variants, arbitrary catalog classes, erased historical data and production peer visibility. Earlier predecessor and peer results belong to their previously identified candidate. Retained evidence includes test outcomes, code and log hashes, and the exact guard removals. Disposable fixture images, scratch and credential/key material are outside the retained artifacts.

The local implementation lineage begins at `1da942f`. Two repair variants ran. The first used session-effective `pg_settings` rows classified as configuration file values. It produced five errors, including role/database refusals on unmodified positive paths. Capture formatting and launch overrides can mask the file source there. The second reads applied file assignments directly. It was selected for comparing the file settings without the session overrides and for passing the positive and negative controls. The same fixture families were reused, with no held-out data or scientific analysis/model selection. The eight one-change guard removals were diagnostic variants discarded after measurement, with exact edits retained in the logs. The existing serving-exclusion test also logged timing for two check paths at serial and eight-thread concurrency, plus two RPC shapes. These observations carry no threshold and informed no selection or performance claim.

No consequential judgment here relies on accepted D1/D2 authority, so no D1/D2 tension search was triggered. The local D3/D4 authority, handoff and C1–C7 records were inspected. External review systems and production records lay outside the local evidence run.

## Changed executable files and tests

The full-index Git diff from `1da942f30a4c242e631e864f9ddd395e8bdb99b3` over `src/` and `tests/` has SHA-256 `7bbd435e000db3082018b95c6a628ddbce39b24a71316986fd62d130164e8d65`. The packet at .dev/runs/claude-16cm31/bundle.md contains the exact diff. Logs bind the selected test modules and fixture harness.

| File | SHA-256 |
|---|---|
| `src/upms/upgrade_capture.py` | `377be154eb3d44ba1359d0119e4c9fe3504401646b24bbcfa4a858bb5a271add` |
| `src/upms/upgrade_roles.py` | `f983ab2c565898482ec2f92dbcb71004261111a621bf0e66c7b314e0cf7a7c1c` |
| `src/upms/upgrade_source.py` | `c8c16ae764b86fe1afbb27fc313970b40e3c97b43c9df612f7350005e4dd6ff1` |
| `tests/test_upgrade_image.py` | `d8c099fb11650242bf6111862bd00ac1e6d34f58147d2625aac8fa2b04653ba2` |
| `tests/test_upgrade_source.py` | `2536a65eef49da6922f701b52ce385a58c08661f34534b6552d6b533da48bc06` |

## Executions

Paths are relative to the repository root. Python 3.12.16 and PostgreSQL 16.15 ran serially under `nice -n 19`, with Unix sockets and disposable state. Each log begins with HEAD, the dirty-path count, and digests of the investigated sources and tests.

| Log | Result | SHA-256 |
|---|---|---|
| `.dev/wip/i16c/r18/image-initial.log` | Ran 29 tests in 105.103s. FAILED (errors=5). Exit 1. | `5001d775ba9b69bf80c8530271fa94d57c8d4e08477d6fa9a3d7666ea54f8e7a` |
| `.dev/wip/i16c/r18/image-final.log` | Ran 29 tests in 151.276s. OK. Exit 0. | `85a94a294b5ada04c464e9e7509daa387775bb11fc0cdffd397e57abc40572d5` |
| `.dev/wip/i16c/r18/affected-final.log` | Ran 117 tests in 515.078s. OK. Exit 0. | `a13a8e4dc2f713c73c1b22357a542dc96482d2c827c9f1092b6a6d9eee829c6a` |

The affected selection ran the starting-cut, migration-contract, committer, object-store and serving-exclusion modules, plus the four ordinary restore controls named in the log. The public predecessor-upgrade negative checks absence of migration 45's row and worker grants after refusal.

## Counterfactuals

A disposable Git archive of HEAD with the five executable/test overlays supplied the control. Each run removed exactly one check or marker name, then restored the scratch file. The criterion was the intended assertion failure with neither an execution nor a setup error. All counterpart tests passed on the unmodified repaired source in image-final.log. The eight counterfactuals were discarded with the scratch checkout.

| Removed guard | Intended failure observed | Run result and log | SHA-256 |
|---|---|---|---|
| Revision exact-state check | Authenticated permission and configuration shadows no longer raise | Ran 1 test in 11.668s. FAILED (failures=2). Exit 1. `.dev/wip/i16c/r18/mutant-revision-state.log` | `3609394ffe4016dcc120a8a19539e3cb48e3ae6692b02332f32b26c7f540d7de` |
| Archive-copy exact-state check | Authenticated copy shadow no longer raises | Ran 1 test in 10.729s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-copy-state.log` | `11b131686ce974b2e94f0d5c51b60a7d9766ffc47ba9ddbe85b162c0221a361f` |
| Pre-launch `require_current` | Later refusal still occurs, yet `_launch_attempted` is true | Ran 1 test in 20.376s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-pre-launch.log` | `a0db58d0c247c9b38e238b6d52720587d3d539444ca0ffbd965cc5e996b7779c` |
| Stopped-callback `require_current` | Mutation during capture no longer raises | Ran 1 test in 21.915s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-post-stop.log` | `506dbc108ee5ea99a8be780aceae66ebe0e5b7a5f4c65a8d0515312c46100afe` |
| Verification `require_current` | Mutation after capture no longer raises | Ran 1 test in 24.705s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-pre-import.log` | `f1a2a65317e23408ebd6d31f33bc04eed2dace52ce8f4637fb34a0159bd14e95` |
| `backup_label` name | The `backup_label` subtest no longer raises | Ran 1 test in 15.149s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-backup-label.log` | `1490c59f304959deb820dab9450ea914b3a86ecc5ee2f26a8d7df5f2d58a600c` |
| `tablespace_map` name | The `tablespace_map` subtest no longer raises | Ran 1 test in 11.207s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-tablespace-map.log` | `8bcb39ca689b7a5c124d6c7a49d313f4a1eb23762ca9b849a9cebc1649f08033` |
| Post-load role equality | Stage drift no longer raises | Ran 1 test in 16.917s. FAILED (failures=1). Exit 1. `.dev/wip/i16c/r18/mutant-post-load-roles.log` | `8299122e2606434b8cdebe06caecbbc710a7972319fd69e6416779807cf0c517` |
