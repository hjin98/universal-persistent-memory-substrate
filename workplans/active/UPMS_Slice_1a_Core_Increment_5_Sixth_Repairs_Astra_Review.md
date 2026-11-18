# UPMS Slice 1a-core Increment 5 Sixth Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI GPT-6 family; GPT-6 Astra as identified by the supplied invocation. The backend model identifier is not independently exposed to this review.  
**Harness:** Codex CLI, read-only tools.  
**Date:** 17 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied.

This review is outside the stated Claude/Anthropic author family. It is not blind: repair explanations and earlier reviews were available. Successive OpenAI-family reviews retain common-mode and anchoring risks. No subagents were used.

No files were created, edited, renamed or deleted. No tests, mutants, backup operations or provider probes were run. This response is the review record for the caller to save.

## 1. Files, hashes and authority

**All 34 supplied SHA-256 values match.** The implementation, repair documentation, backup tests and mutant files were checked again at completion and remained unchanged.

Paths are repository-relative. `W/` means `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `W/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `W/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` |
| `W/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `W/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` |
| `W/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md` | `8d213de331e29a6bad144a8e71c17aae744bfb22fedcd224b901f6ed0e286697` |
| `W/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` |
| `W/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` | `fb7f1463ad58911513094fb7db4c6680cfd01adc885a2575585bc25ec34ac8f8` |
| `W/UPMS_Slice_1a_Core_Increment_5_Fifth_Repairs_Astra_Review.md` | `afbee624c8afc80426e20ad28f92657b05a57b3377a10b7dc8ae585d9229fb06` |
| `src/upms/README.md` | `4f8d527a31048b4129b1a9616e29898392dc884242c3b5227a9db49f4eebb2ce` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `6f606768ba86fd621608b05514aac0275f02560010c347f8d10046fb56c1020b` |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `0c89dea434b8dc7ebcfe7073bf03cbc96022fcc24a71664ab4275bcfef3a4224` |
| `tests/review_mutants.py` | `4afb91d91f0f622f634cd281e5178a0459bf7777de94d765f7ee40d31d1fffe3` |
| `tests/review_mutants_result_increment_5.md` | `73824007d945ea443936435c9536696377623cb62665adcc115eea90aaa6693d` |
| `tests/README.md` | `13f0e19f0c080b821dda43d1b23f96bcba3c7ba0119b464a1f259c221600416a` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

Additional authority and tension records inspected:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `W/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |

D4 0.48 governs the implementation, with core 6.29 §12.7 and evidence 1.50. Profile 0.55 remains proposed. Reading was concentrated on the repaired mechanisms, their immediate consumers and applicable contracts; hashing does not imply exhaustive review.

## 2. SERIOUS CHALLENGE

**None newly established against accepted D1, D2 or D3 authority.**

The findings below are D4 implementation defects under existing requirements for truthful protection and recoverable archive attempts. They do not require changing the scientific formulation, retrieval method or backup architecture.

## 3. Findings

Both counterexamples are **source-derived trajectories, not executed experiments**.

### F-I5W-01 — High, blocking: the recorded location classification is not bound to the configuration used by the transfer

**Owner:** D4 implementation.  
**Locations:** `src/upms/backup.py:1192–1224` (preflight), `1267–1286` (build after preflight), `1055–1087` (publication metadata and admission), `768–798`, `819–839` (rclone configuration path and subprocesses), `1415–1442` (protection); README I-37.

The repair correctly freezes the classification of an existing inventory row. It does not freeze the configuration that determines where the new copy is actually written.

Preflight reads a configuration dump and stores `tgt.off_machine` and `tgt.storage_dir`. The target adapter retains only the configuration **pathname**. Subsequent listing, upload and verification processes receive that pathname again. Neither the file lock nor the database lock prevents its owner from changing the rclone configuration during the archive build.

**Concrete counterexample:**

1. Configure one remote target T through alias `via`, initially resolving to Google Drive. Use `can_move=False` to keep the trajectory to direct publication. There are no previous copies.
2. Preflight resolves T to the provider, records `tgt.off_machine=True` and `tgt.storage_dir=None`, and successfully checks its empty folder.
3. While the archive is being built, the owner changes `via` in the same mode-0600 configuration file to an alias of an absolute local directory. The directory exists, is empty and is exclusive to this instance. Leave this configuration in place.
4. Publication lists that local directory and writes and verifies the archive there through rclone.
5. `publish()` nevertheless records the preflight value `off_machine=True`. Its local publication admission is also skipped because the preflight value of `storage_dir` remains `None`.
6. The row becomes `current`. `protection()` selects it as the newest verified off-machine archive and returns the corresponding loss boundary.

No archive bytes reached Google Drive. Losing the machine loses this archive too.

A subsequent run can detect the mismatch and refuse T, but that does not correct the already recorded classification. `protection()` continues to use it.

This requires neither a process kill nor a foreign writer in the archive folder. I-37’s provider-folder/account limitation does not cover an **off-machine to on-machine change during one run**. No inspected reading establishes configuration stability throughout the run.

**Bounded repair:** Bind resolution and every target operation to the same stable configuration meaning for the run. For example, use one protected operation-specific configuration snapshot outside the data directory, archives and logs, or enforce exclusion between configuration changes and the entire target-operation lifetime. Preserve credential confidentiality and distinguish token refresh from location changes. An additional unlocked check immediately before upload merely moves the window.

The same binding must govern alias checks, local-space admission, cleanup, publication and recorded classification. Add a controlled configuration change after preflight and before publication; verify either refusal before target mutation or use of the original bound destination.

### F-I5W-02 — Medium, blocking: an interrupted empty failed-attempt record permanently blocks an unchanged provider target

**Owner:** D4 implementation.  
**Locations:** `src/upms/backup.py:1151–1159` (`_failed_attempt`), `1194–1210` (`live` and rebind check), `1287–1296` (build-failure recording), `1300–1312` (recovery bypass); `src/upms/logged.py:136–170`; `src/upms/recovery_log.py:397–409`.

`_failed_attempt()` uses `off_machine=False` for every target, including known provider targets, because no target bytes were written. Normally its two operations produce a terminal `failed`, `may_exist=False` row, which the new `live` filter excludes.

The intermediate `staged`, `may_exist=False` row is different: `live` includes it solely because `staged` is not a closed state. The rebind check then treats its placeholder classification as evidence of an existing local copy.

**Concrete counterexample:**

1. T resolves to a provider backend. Its configuration remains unchanged throughout.
2. An archive build fails before publication—for example, a referenced payload is temporarily unavailable.
3. `_failed_attempt()` commits its first operation:  
   `state="staged", may_exist=False, claimed=[], off_machine=False`.
4. The second operation encounters a transient local-log append error **before its operation entry is written**. The first operation remains committed; there is no pending second entry for log recovery to finish. The exception unwinds the run normally.
5. The payload and log become available. A later run reads the empty staged row into `live`.
6. T resolves off-machine, so `False != True` produces `target_rebound`.
7. Because preflight returned no target adapter, `_run()` skips `recover()` for T and records another failed attempt. The original staged row remains. Every later run repeats this refusal.

This is permanent refusal after transient failures, despite no changed target and no bytes at the alleged old location. It does not depend on the unclaimed process-kill envelope.

**Bounded repair:** Do not use a definitely empty attempt’s placeholder `off_machine` value as evidence of a prior storage location. Preserve conservative checks for every copy that may retain bytes, including closed states with `may_exist=True`, while allowing empty interrupted attempts to be finalized or recovered.

The simplest repair should distinguish these existing semantics rather than add another recovery registry. Exercise the failure between the two `_failed_attempt()` records and show that, after the transient fault clears, the unchanged provider target can publish successfully.

## 4. Disposition of F-I5V-01 through F-I5V-04

| Prior finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5V-01** | **Closed for the identified resolver defect** | `_dotted()` rejects dot components before local filesystem resolution. Remote-prefixed alias roots are checked on recursion; direct-local alias roots are checked after joining. The earlier symlink/parent-component counterexample is refused. |
| **F-I5V-02** | **Original between-run promotion counterexample closed; repair family remains open** | Existing copies retain their recorded classification, and the opposite classification refuses reuse in either direction. F-I5W-01 permits an incorrect initial classification; F-I5W-02 exposes a new recovery obstruction. |
| **F-I5V-03** | **Claim correction closed; lifecycle obligation remains deferred** | README I-36 and `Writer.run` explicitly disclose that the child can outlive the writer and lock. Process-kill safety is not claimed and must be addressed by the separate process integration. |
| **F-I5V-04** | **Closed as an evidence-wording repair** | The mutant comment now claims only that a pin lost during key export prevents the key-part write. It expressly disclaims observing the configuration read or isolating either check. |

Additional checks of the repaired mechanisms:

- **Paths:** Source tracing covered dot components in target paths, prefixed and unprefixed alias roots, composed paths and recursive chains. `_join()` does not remove an existing dot component before the relevant check. Ordinary dot-free absolute local paths still resolve, including through an empty alias root. Relative local destinations remain unresolved. Remote target paths containing `..` are already rejected during configuration validation; if encountered by the resolver, they are unresolved.
- **Shared identity:** For a stable configuration, `physical_place()` and `storage_dir()` use the same resolver. An unresolved due target is refused; an unresolved relevant holder blocks other due targets.
- **Inventory:** The SQL archive-fields constraint requires non-null `off_machine`; operation validation requires a Boolean. It belongs to `IMMUTABLE`, is checked during preparation and live application, is inserted with the row and is not updated by later transitions. `_transition()` repeats it.
- **Creation paths:** Publication and publication refusals carry the adapter’s classification. Build/preflight/recovery failures recorded through `_failed_attempt()` use `False` with no claimed names and `may_exist=False`. The completed empty row is harmless to protection; its interrupted intermediate state causes F-I5W-02.
- **Retained copies:** The `live` predicate includes closed rows with `may_exist=True` and includes `provider_held`. The opposite-classification guard therefore covers these retained copies, not only `current` rows.
- **Protection:** Only current rows recorded off-machine enter the verified bucket. Local-backed remotes do not enter either off-machine bucket; declared targets remain declared only. Historical successes, cut time, closure, last-attempt warnings and canonical class/locator rebinding checks remain present.

Removing rclone configuration from `protection()` is appropriate for historical write classification. The statement is derived from configuration and inventory under D4 §14.5; it does not owe a fresh provider reachability probe on every status read. Its remaining dependence is that the recorded classification must truthfully describe the verified write—F-I5W-01.

## 5. Stated limits and remaining evidence

| Reading | Assessment |
| --- | --- |
| **I-20 — checkpoint enforcement** | Agree it is a claim limit for this scoped review. It does not qualify strict wall-clock cancellation or future purge/key-destruction integration. |
| **I-21 — exclusive target folders** | The restriction and observational limitation are disclosed. Profile 0.55 remains proposed. Neither new counterexample requires another writer in a target folder. |
| **I-22 — header-based ownership** | The header-imitation and replacement limitations remain disclosed. No new counterexample within that envelope was established here. |
| **I-31 — observed space, not reservation** | Agree it is a disclosed limit put to the owner. F-I5W-01 concerns using the wrong destination classification, not another writer consuming space after an otherwise correct observation. |
| **I-33 — restricted resolution and alias model** | The dotted-path restriction removes the prior ambiguity. Unresolved holders and one remote identity per provider type remain conservative restrictions. The model is still an observation of the configuration read at preflight. |
| **I-36 — process lifetime** | Corrected honestly. Child survival remains an explicit obligation before process-crash claims; it is not independently a NO-PASS here. |
| **I-37 — on/off classification only** | Agree that same-classification destination changes, including provider-folder/account changes, are a declared claim limit rather than independently a NO-PASS. The Boolean cannot establish full historical location identity; it also cannot detect local-to-local relocation. The provider-on-localhost assumption remains disclosed. Neither limit covers F-I5W-01 or F-I5W-02. |

The committed mutant record reports **260 passing control tests, 76 intended kills, one incidental kill and no survivors**. Static inspection confirmed:

- 99 backup test methods;
- 77 increment-5 mutant definitions;
- every corresponding mutation anchor occurs exactly once;
- every reported edit digest matches its definition;
- the source-tree digest matches the record:  
  `e7d415347dd2bb86f258954a5c637ec3ca030f2780541210ced2b1eebaf0b82f`.

These checks establish record consistency, not reproduction of the outcomes. `r5_11` remains incidentally killed.

The new dotted-alias test checks resolution for both alias forms, but executes `Writer.run()` only for `dotted`; the unprefixed form’s run refusal follows from source tracing, not a second executed run in that test. The immutable-field negative assertion is in the suite; its successful unchanged-value counterpart is reported as a manual check, not independently reproduced here. Neither new blocking trajectory is covered by the supplied repair tests.

Still open within the disclosed qualification boundary:

- process-kill and power-loss behavior;
- the real provider’s partial-upload/server-side-move sequence;
- full restore equality and live-cut completeness;
- BK-8’s whole-instance scan and configuration authorization;
- P-1 applicability to this revised schema version 2;
- deferred restore, deletion-copy, trigger and separate-process integration.

Changing unreleased migration 0002 in place does not itself establish a defect under the stated no-deployment premise. Existing databases or archives carrying its older digest are not silently compatible: the migration checks reject changed definitions. No migration qualification is inferred from the reported suite.

## 6. Decision

**NO-PASS for increment 5 within its stated scope.**

Two concrete counterexamples support the decision:

1. **F-I5W-01:** a configuration change during the build causes a local archive to be recorded and reported as verified off-machine.
2. **F-I5W-02:** interruption of an empty failed-attempt record permanently refuses an unchanged provider target before recovery.

The dotted-path repair and the two claim corrections are adequate for their named findings. The decision does not rest on rejecting the declared provider-location, process-kill, exclusive-folder, checkpoint or observe-only reserve limits.

This review does not ratify profile 0.55, accept the implementation, pass Gate 0 or qualify deferred behavior.

## 7. Disclosures for this review

**Material findings:** F-I5W-01 and F-I5W-02 are material D4 findings concerning truthful protection and recovery liveness. No new scientific-formulation or numerical-method defect was established.

**Realized results:** I produced and ran no implementation, test, mutant, backup, restore or provider results. I reviewed the committed mutant summary and P-14’s reported observations and produced this technical review evidence. Tool execution comprised file reads, searches, hashes and static AST/anchor comparisons; implementation and test modules were not imported or executed.

The examined envelope covered resolution, preflight, copy creation and transitions, recovery ordering, publication admission, protection projection, the new column, affected test oracles and governing clauses. Material areas not independently exercised include raw test logs, PostgreSQL execution, actual configuration-change interleavings, log-failure injection, provider operations, process termination and full restore. Materiality was judged by preservation of recoverable evidence, truthful loss statements and continued backup operation after transient failure.

**Variants:** Yes, source-level alternatives were evaluated: dotted/dot-free and relative/absolute paths; prefixed/unprefixed/chained aliases; both directions of between-run rebinding; configuration changes during a run; completed versus interrupted empty attempts; and current versus closed-but-retained copies. One current implementation package was reviewed, six predecessor review records were consulted, and 77 current mutant definitions were structurally checked. I created and ran zero executable variants and performed no held-out evaluation or experimental survivor selection. The author’s complete historical trial and selection lineage was not reconstructed.

**Recorded-tension search beyond the preceding reviews:** I freshly searched local `workplans/` and `history/` by current D1/D2 filenames, predecessor revisions covering D1 1.20–1.21 and D2 1.3/1.7–1.10, F-31/V4-20c, and the identifiers below. I inspected the current ratifications, D1’s restore-incompleteness rule and open challenges, D2’s retrieval-only ownership boundary, relevant closure-ledger entries, the R-19/R-20 item record, the 6.26 review and semantic history. Search hits were discovery results, not an exhaustive rereview of every matching document.

| Binding / tension | Recorded status and asserter |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Codex/Astra records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next revision. |
| **D2 1.11 §2 — F625-01** | Codex/Astra’s review and ledger identify the omitted model-token unit. Owner D-135, recorded by Claude, retains it as editorial debt; the defining equation governs. |
| **D1 propagation/terminal warrants — TE-R11, TE-R17, V4-12** | The ledger and 6.26 review retain open scope. Owner D-148, recorded by Claude, explicitly defers the capabilities and requires D1 reopening before reliance. This is not technical closure. |
| **SSDS exchange — V4-15** | The ledger retains the mapping obligation; owner D-149 defers it to the integrating slice. |
| **R-19 / R-20** | The original Astra ledger records closure gaps. The later Astra item record establishes bounded R-19 closure and retains R-20 residuals. The 6.26 review records documentary disposition of those residuals, followed by owner ratification. |
| **Retrieval evidence — F621-01** | Earlier records retain the T148 defect; the 6.26 review records its candidate-text repair, subsequently ratified. This establishes no runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and 6.25 ratification record an owner-decided design response with operational closure still dependent on implementation and runtime evidence. |

No additional unraised D1/D2 tension changing this backup decision was found in that bounded search. No initialized PEM root or separate local issue/tension home was found. No suitable connected issue-tracker tool was available; external trackers, original owner conversations and external integration repositories were not accessed. Attribution follows each record’s content-stated asserter, not its writing account.

Memory supplied review-discipline guidance only. Current authority, package identity and findings were checked against repository files.

