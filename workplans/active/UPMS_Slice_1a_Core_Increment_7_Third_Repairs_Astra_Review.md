# UPMS Slice 1a-core Increment 7 Third Repairs and P-8 Probe Review (Astra, Fourth Round)

**Reviewer:** Codex, OpenAI GPT-6 family; requested model designation GPT-6 Astra (`gpt-6-astra`). The supplied invocation identifies that deployment; I have no separate runtime attestation.  
**Harness:** Codex, read-only source and document inspection. No tests, probes or mutants executed; no files changed; no subagents used.  
**Date:** 21 November 2026, America/Chicago.  
**Governing method:** No task-specific `protocol_version`; SSDP 7.2.1 applies. Software-design and software-implementation review skills used.

This is outside-family review of the stated Claude-authored candidate. It is not blind review or independent-family corroboration of the preceding Astra reviews.

## 1. Files and hashes

**Reviewed HEAD:** `b48204272bf2711b81060f1f26546242cd3d9412`  
**Comparison baseline:** `875e176a0793d10c4ee8d088262915bfd8127e86`

**All 35 supplied hashes matched, including on the final recheck.** The tracked working-tree diff remained empty. Unrelated untracked material was untouched.

Below, `active/` means `workplans/active/`. Reading was targeted to governing clauses, changed behavior, prior findings and affected consumers; hashing does not imply exhaustive review of every file.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `active/UPMS_Owner_Decision_P13_Counts_For_Gate0_2026-11-21.md` | `3bbcd25aeb5cf2fce3b432e736c98119da6ec2674cd9476dd9e065ff12fe8f48` |
| `active/UPMS_Slice_1a_Core_Increment_7_And_P8_Probe_Astra_Review.md` | `d036bc0002355f220c28c5779f318be0a974e18af45318c236a89ba02c017283` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_7_And_P8_Probe.md` | `e83fa5f090255e864b1dcef22a6a9d0bb9910fe6949efc13c8c7ccec15226a60` |
| `active/UPMS_Slice_1a_Core_Increment_7_Repairs_Astra_Review.md` | `548cc778e95a84342c4c166cb860a980b991801a78220ee8916c4aba2d982a8d` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_7_Repairs_And_P8_Probe.md` | `58021ad504b23f2aa80ee4e7aece26489611c7d7e2e8706ad10f1d29fd5d98a9` |
| `active/UPMS_Slice_1a_Core_Increment_7_Second_Repairs_Astra_Review.md` | `3e391454771714343d531ba60a305aa4a585460472106bcd2a41b3eed7ea7ecb` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_7_Second_Repairs_And_P8_Probe.md` | `3ee7e3eda13c6d8a32698b273766b574d95dc955e965559be3448d258d4d5925` |
| `src/upms/README.md` | `e6d64b3259a0255c1d97beb0789dbdb74bfc16040d299da2b3a2ff5ea380348d` |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` |
| `src/upms/db/migrations/0005_scope_keys.sql` | `0e26b7f9a2acafbab326e0ed9ed3685a8aa4699a5416690282a8a7e37d753407` |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` |
| `tests/test_keys.py` | `f0c5fddca997795749dc50ff10deff5e2bc9a95d8726d42f17348d5d3a7a8aa0` |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` |
| `tests/README.md` | `3374da86274bb6beb4308a63bd41e906d979b92717b799ef03206e43d699e866` |
| `tests/review_mutants.py` | `bb815a08c4237bf75e6efb27b753fbee82e09fb79e3a296e018badd051dc27cd` |
| `tests/review_mutants_result_increment_7a.md` | `f4dede2c64a3ac648306d80e87be4a6038469fbd95f6e9b825bb565564a6eca5` |
| `tests/review_mutants_result_increment_7b.md` | `6f0fe6ae56c57777d47f5fccc439eda026fbc37b20b5d32d8ae2ef99ce1e28d7` |
| `tests/review_mutants_result_increment_7c.md` | `6742816627bb35d06ba1785112fd1bfff5cd3149d4931c491656cb67458a3085` |
| `probes/gate0/p8_kms.py` | `3847a04693857bfd734bfa07515b5f256b55dc1feda9777081475a086d558c4a` |
| `probes/gate0/test_p8_kms.py` | `98c4428a37477376cc4b1a919d4c36a0f5f7577c813ff4b7770ee2b388b08cba` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/README.md` | `14b40ce0684df69bf03dc2538ac29f981e9e84303e6841f8bb15a4e6c205cffd` |

Additional request, authority and evidence bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_7_Third_Repairs_And_P8_Probe.md` | `4167697842857f2e8833558ef924ee37e85582b1b6f72f8065da216dd4a8aa79` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `active/UPMS_Gate0_Probe_P13_Full_Profile_0_60_2026-11-21.md` | `b0a1f52778243d933a542bb63fb47f78658b3ef79d42ab74c216a800e5b86819` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

The source aggregate, recomputed using the mutant runner’s pathname-and-content algorithm, matches the new report:

`fc52b70153ed75327cd3a92fa6e047aa4ab2ec96113118bb888aecd7f61715d6`

All 24 `c7_` mutants have uniquely matching edit anchors; their edit digests match the report, and each report row names its intended test among the failures. These are static applicability checks, not independent confirmation that the reported executions occurred.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE is established against accepted D1, D2, D3 or D4 authority.**

The repairs preserve the existing ownership model: the staging row represents possible custody until absence is established; destruction and inventory consume that row. The probe’s limits qualify its evidence without changing profile 0.60’s acceptance requirements.

The deferred scientific, integration and operational obligations discussed in §8 remain deferred or open. This review does not close them.

## 3. Dispositions of F-I7S-01 to F-I7S-03

| Finding | Disposition |
| --- | --- |
| **F-I7S-01 — inspection failure read as absence** | **Repaired within the stated managed-path scope.** Both staging-row deletion sites now require `_staging_state()` to establish absence. Inspection errors retain custody. The finalizer’s error handling preserves the run’s existing result or exception. |
| **F-I7S-02 — saved result lacked its limits** | **Repaired.** The result is initialized with all eight limitations before `run()`. They survive successful, failed and caught-error execution into JSON emission. |
| **F-I7S-03 — filename classification is not provenance validation** | **Honestly limited; nonblocking.** `limits.file_classes` explicitly says classification uses pathname syntax, not catalog membership, page structure or log provenance. No stronger classifier is claimed or required for this bounded run clearance. |

### F-I7S-01: custody and outcome checks

I traced the two production deletions of `upms_meta.archive_staging`:

- **Successor cleanup, `backup.py:1300–1309`:** inspection occurs before removal and again afterward. A surviving path refuses; an inspection error raises `archive_failed{incomplete, staging_not_cleared}` before row deletion. The symlink check uses the successful `lstat` result.
- **Current writer, `backup.py:1468–1476`:** inspection failure sets `gone=False`. This branch neither returns nor raises, and does not attempt row deletion. It therefore preserves a successful return, a returned failure outcome, or an exception already propagating from `_build_and_publish()`.

The own-root sweep still uses `os.path.isdir()` to select cleanup candidates, but this does not recreate the finding: every recorded path subsequently passes through the independent record loop. A skipped directory inspection cannot by itself delete its record.

The permission test exercises a real inaccessible parent directory, checks retention and destruction deferral, restores access and checks eventual cleanup. Its staging fixture represents residue with a directory, file and row; it is not an executed process-crash experiment. The final-check test keeps the real publication path and injects the inspection failure, then checks the successful outcome, retained row and next-run cleanup.

The final-check test covers successful publication, not a simultaneously failing build. Preservation of the latter follows from the inspected finalizer’s control flow; it was not empirically demonstrated here.

**No remaining path was found that deletes a valid managed staging record without the new absence check.** This is a statement about the inspected writer lifecycle and stable recorded paths, not identity tracking across external relocation or arbitrary filesystem namespace changes.

### F-I7S-02: result scope

`p8_kms.py:104–125` and `878–895` preserve:

1. The rclone `local` stand-in and absence of provider-retention testing.
2. Provider-held copies being listed but unsearched, and their exclusion from `none_missing_from_the_search`.
3. Exact-substring search rather than page/WAL decoding.
4. The absence of a frozen physical snapshot.
5. Filename-syntax classification.
6. Source-reasoned rather than executed activation/cleanup races.
7. Ordinary staging coverage.
8. F-I7-02’s remaining destruction-liveness limitation.

The existing `level` and `kms` fields retain the library-level and nonqualifying-KMS qualifications. Together these correct the misleading interpretation identified in the third review.

The new test asserts the eight keys, rather than the adequacy of their prose. I reviewed the prose directly. No claim is made that argument-parsing failures or an uncatchable process termination emit a result.

## 4. New finding

### F-I7T-01 — Low, nonblocking: I-68 overstates refusal in the current writer’s finalizer

**Owner:** D4 implementation documentation.  
**Location:** `src/upms/README.md:208`, I-68, “any other failure to inspect it refuses and keeps the row.”  
**Related implementation:** `src/upms/backup.py:1468–1476`.  
**Asserter:** This reviewer, AI, OpenAI family.

**Concrete counterexample, source-derived:** An archive publishes successfully. The final inspection raises the helper’s `UpmsError`. The finalizer catches it, retains the row and returns the original `current` outcome. Thus the row is kept, but the run is not refused. The new `test_a_writer_that_cannot_inspect_its_own_staging_keeps_its_record` explicitly asserts this intended behavior.

**Bounded repair:** Qualify I-68’s sentence:

> During successor cleanup, an inspection failure refuses the run and retains the row. During the current writer’s final check, it retains the row without replacing the run’s outcome; a later run must establish absence or clear the directory.

No implementation change or additional test is needed for this wording repair. The surrounding repair account at `README.md:109` already explains the distinction correctly.

**Significance:** This is an inaccurate summary of a deliberately safe behavior, not a custody failure or reason to withhold the scoped PASS. Carry it into the next documentation revision; do not alter frozen review inputs in place.

## 5. Disposition of revised I-68

**Supported as bounded D4 concretization, with the nonblocking wording correction F-I7T-01.**

The revised reading now correctly distinguishes absence from inspection failure and accepts reduced availability when access must be restored. It does not erase the record to make progress.

The record continues to cover the interval from before build through publication and staging cleanup. Unknown cuts remain conservative holds; known cuts feed the existing interval checks. The table remains local transient ownership state, excluded from the archive’s database part.

The custody limitation is appropriate: a recorded pathname is not a content identity. Copies made outside the writer’s custody are not discovered or cleared by this mechanism. This does not waive the broader archive/deletion rules concerning hand-made copies and owner attestation, and does not establish deletion completion or cryptographic erasure.

I-68 should not be read as a guarantee of outcome preservation for every possible finalization failure. The repaired guarantee concerns staging **inspection** failure; it does not establish fault immunity for unrelated database or process failures.

## 6. Decisions

### Increment 7: **PASS within its stated scope**

The third review’s blocking counterexample is repaired. No new blocking implementation counterexample survived this inspection.

I checked:

- Every staging-row deletion against confirmed absence.
- Pre-removal and post-removal inspection errors, surviving paths and symlink handling.
- The current writer’s retained-row behavior and preservation of its existing outcome.
- Cross-root cleanup, staging-to-publication coverage, destruction deferral and inventory consumers.
- The two new tests and three affected mutant definitions.
- The preceding candidate-state, expired-cache and archive-holder repairs against the unchanged code and this round’s diff.
- The governing D4 §§5.2, 14.5 and 15 and retrieval annex R11.

This is a source-review PASS with author-reported runtime evidence, not a new runtime qualification. F-I7T-01 is nonblocking. Existing limits remain: one-tenant pilot, F-I7-02, no per-unit erasure claim, no purge/derived-key destruction, no rotation command or schedule, and no daemon startup wiring of `complete_destructions`.

### P-8 probe: **Fit for one bounded library-level run**

The saved result now carries the limitations that prevented clearance in the third round. The earlier independent expected-holder population and filename-classification repairs remain intact.

A successful run can establish the exercised library checks under its saved limits. It cannot establish:

- Google Drive retention, trash or version behavior.
- Physical search of provider-held copies.
- Exhaustive forensic recovery of every historical representation.
- Executed concurrency or crashed-staging qualification.
- KMS qualification, per-unit erasure, daemon integration or Gate 0 passage.

**Fitness to run is not a P-8 pass.** Whether the resulting bounded evidence satisfies Gate 0 remains a separate assessment. D-174 binds the identified P-13 run and supplies no P-8 waiver.

## 7. Regression and evidence applicability

Against `875e176`, production implementation changes are confined to staging inspection and its finalizer handling. Schema, rotation, destruction, capture, bootstrap, restore, archive construction and release code are unchanged this round. The P-8 executable change adds result metadata; its search and comparison are unchanged.

The inspected interactions preserve:

- Intent before staging and conservative unknown-cut holds.
- The archive pin and subsequent staging/backup ownership sequence.
- Capture’s current-wrapper recheck.
- Candidate abandonment and completion behavior.
- Expired-cache inventory entries.
- Earlier-schema scope-version backfill.
- Existing restore and credential-replacement boundaries.

No additional regression against increments 1–6a was established in these affected paths. This was not a fresh exhaustive review of every earlier increment.

**Author-reported evidence reviewed:** 335 tests, including 24 key tests; 22 P-8 tests; six P-13 tests; 24 intended mutant kills. The retained mutant report matches the current source aggregate and definitions. I did not rerun or independently observe these executions.

**Smoke evidence:** No new smoke run was reported. The preceding 200+20-unit result remains reported evidence for the unchanged search: 860 expected holders, 420 inaccessible holders, 220 aborted forms and one expired cache copy. I did not inspect a retained raw smoke artifact. It does not empirically verify the newly emitted limits; that addition is supported by source inspection and the reported small-run test.

**Coverage limits:** The new evidence does not execute filesystem crash durability, arbitrary namespace relocation, concurrent activation/cleanup, provider retention or exhaustive physical decoding. The finalizer test injects failure at the helper boundary; the permission test exercises the actual filesystem-error distinction.

D-174’s historical P-13 decision remains intact. It does not retroactively qualify the new staging checks; the reported P-13 test rerun is separate regression evidence.

## 8. Findings, realized results, variants and tension search

**Material findings:** No new material implementation blocker or scientific/numerical defect was established. F-I7T-01 is a low-severity documentation finding. F-I7S-01 and F-I7S-02 are repaired; F-I7S-03 is an explicit method limitation. F-I7-02 and the one-tenant archive limitation remain open within their previously stated dispositions.

**Realized results:** I produced and ran no implementation, test, probe or mutant results. I performed read-only hash, diff and static mutant-applicability calculations. I reviewed author-reported test/mutant/smoke outcomes, the recorded language-tagging observations and relevant P-13 evidence passages. This record prepares gate-relevant review evidence; it is not a realized P-8 run.

The examined envelope was source conformance, failure trajectories, custody, oracle discrimination, reporting fidelity and evidence applicability. Material areas not empirically examined include actual permission failures, crashes, concurrent operations, physical recovery, provider behavior, performance and daemon integration. Materiality was judged against D4 §§5.2, 14.5 and 15, R11 and profile P-8.

**Variants:** I compared two implementation/probe revisions: this candidate and `875e176`. I reviewed the 24-mutant report and statically checked its definitions; I did not apply or execute those mutants. I considered analytical failure trajectories, including the documentation counterexample above. No experimental survivor was selected, and no held-out dataset was used. The author’s complete development and selection history is unavailable; these counts are not a total experimentation count.

**Fresh tension search beyond the previous reviews:** I searched local active workplans, semantic history and implementation/test documentation using current and predecessor D1/D2 identities—D1 1.22/1.20 and D2 1.11/1.7—and F-39, F-45, F-53, TE-R11, TE-R17, V4-12, V4-15, SC-P6-01 and F621-01. I followed relevant hits into the current ratifications, owner passages, core-6.25 closure ledger, R-19/R-20 item record, retained retrieval annex, language-tagging finding and P-13 record. I also inspected this round’s diff for newly introduced tensions.

This was a fresh targeted search and reconciliation, not an exhaustive adjudication of every historical match.

| Subject | Recorded entries, binding and asserter |
| --- | --- |
| **TE-R11, TE-R17, V4-12, V4-15** | The OpenAI/Astra core-6.25 ledger records open D1/integration obligations. The Claude-recorded owner ratification of 7 November explicitly defers them through D-148/D-149. Current core 6.29 carries the bounded semantics and retained open scope. They remain deferred, not closed here. |
| **R-19** | The older Astra ledger records whole-identifier closure unestablished. Astra’s subsequent item record records 12 subitems closed and one owner-decided under D-39. The deferred judgment-on-judgment proposal is not thereby validated. |
| **R-20 and F621-01** | The Astra ledger/item record retains documentary and oracle residuals. Current core 6.29 §18.3 carries the later simplification dispositions; the retained annex incorporates the T148 qualification. These later entries do not erase the earlier records. |
| **F-D122-01 and F625-01** | The D1 1.22 and D2 1.11 ratifications retain editorial-debt dispositions, recorded by Claude from the owner’s decisions. |
| **SC-P6-01** | The core/D2 ratification records an accepted-authority answer while requiring operational closure. This review provides no such operational evidence. |
| **Language-tagging cost** | Claude’s finding remains open against capture behavior and latency qualification. Its single-host synthetic timings were not remeasured. |
| **F-P13S1-RUN-01 and F-P13F-RUN-01** | Claude’s P-13 record retains the download-timeout margin and lost earlier hook-occurrence findings. D-174 does not close them. |

Asserter identities above come from the records’ contents; a recording account alone does not authenticate a human decision.

No GitHub connector was available among the discovered tools. I did not query an external issue tracker or reconcile every archived evidence record. These are coverage limits. Within the searched local material, I found no additional recorded D1/D2 tension that changes the specific key-custody contract relied on here. This is not unqualified reacceptance of D1 or D2.

This record supplies technical review decisions only. It does not ratify implementation, establish cryptographic erasure, pass Gate 0 or authorize deployment.

