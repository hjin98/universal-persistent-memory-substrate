# UPMS increment 16c · P109 checkpoint span marks

28 December 2026 · SSDP 7.2.1 · D-250 point 3 · Core §5.1, D4 §5.2, W-115.
Amendment 8 draft 3 matched `e964f2baab29b98d554094ff4e226d1f0fe7849e1c736f9a5ff522c2874aa5c2`.
Its parent texts and amendments matched their named hashes.

**SERIOUS CHALLENGE SC-P109-01, D4 owner.** D4 §5.4 points 2 and 4 bar a change to any existing canonical column during `upms upgrade`. Moving the old marks requires clearing `span.notation`. The step is undeclared for in-place upgrade. The plan refuses at step 51 before touching rows and names archive restore. The D4 owner must resolve in-place migration. The schema admission table still admits a complete 50 registry to planning and restore.

**Storage and reads.** Capture and replacement write `checkpoint_part` as `retained` or `reference_list` with empty `notation`. Step 51 moves only the two exact old marks on events with channel `task_checkpoint`. It preserves real notation and even a marker-shaped value on another channel. Restore loads an older archive using its recorded schema and applies step 51 to those rows before replay. Schema 44 remains the private source-stage format. Its build pin is 51 because source-stage replay targets stored span numbers and has no checkpoint-part dependency.

**Retrieval and replay.** The span view gives both core and worker one eligibility rule, and the worker loses its old notation grant and separate omission predicate. E1, E2, A, search, discover and deferred language use this rule. Language correction and history map retained ordinals. Expansion, evidence and context use the whole-checkpoint projection. Rendering and redaction refuse checkpoint sources. Ordinary redaction keeps notation. T145's independent seeded reference reads ordinary event and rendering spans and has no notation or checkpoint inputs.

Capture has no checkpoint-mark log entry. A language correction logs the stored span number and keeps the requested ordinal for reissue when they differ. Replay uses the stored number. Replacement marks come from the checkpoint fields when publishing a replacement or from its archived rows. They cannot be recovered from a replacement log entry by itself.

**Index identity.** This field move requires no rebuild of a D-249-compliant index. The retained bytes, gaps, span numbers, analysis generations and E1, E2 and A versions keep their identities. Archive restore still follows its serving-data recovery rules. F-RP103-04 remains open for checkpoints older than the marks. F-RP103-10 remains open for orientation where readable lists displace the objective.

**Changes in `src`.** 73 lines added, 36 removed in 12 files, including the generated schema. Step 51 has digest `bcdd96c7ddd8ab9879d5dce586e7f8705a6852166b16f542d1c20f0db1c5f8f8`.

**Changed evidence.** `test_p100_discover_counts_only_checkpoint_retrieval_spans` and
`test_RP103_01_restored_pending_correction_reissues_the_same_passage` now use the dedicated field (§5.2).
`test_every_row_and_column` admits schema 50 to planning and restore. `test_the_declared_steps_have_the_digests_of_the_steps`
checks the declarations through 50. `test_every_admitted_fixture_registry_reaches_the_schema_of_a_new_instance`
checks generic transaction stages with a mark-free corpus and a test-only declaration.
`test_a_pending_checkpoint_part_migration_refuses_before_the_recovery_key` checks D4 §5.4 point 2 on the real plan.

The faults `t3_t145_barrier_waits_for_the_purge` and `a7_merge_keeps_a_deleted_record` now perturb the common span population.
`c16cm5_startup_reason_hidden` follows the renamed test. `c16cm13_apply_without_recovery_profile` uses
`test_the_recovery_key_must_open_the_archive` because D4 §5.4 point 2 now refuses first on the real plan.

**Checks.** Whole `test_p103` (13), `test_p91` (24), and `test_migrate`, `test_upgrade_source` and `test_t145_db` together (40) passed. W-115 exercised delta, rebuilt tiers, projection and the new marks on capture and replacement. The archive test verified migration, preservation of notation and replay at the archived passage. [P103](../../scratch/logs/p103.txt) · [P91](../../scratch/logs/p91.txt) · [Schema, private source and T145](../../scratch/logs/schema-source-t145.txt)

The whole one-transaction upgrade module passed all 36 tests, including schema parity and the command's refusal on the real schema-50 plan. [One-transaction upgrade](../../scratch/logs/upgrade-one-transaction.txt)

The 11 private-stage and redaction checks passed. They exercised replay at 44, migration of the private stage through 51, and preservation of notation on retained bytes. [Private stage and notation](../../scratch/logs/private-stage-notation.txt)

The whole migration-contract rerun passed all 46 tests. The first run saw `disk_reserve` in setup for
`test_a_loss_after_begin_send_lets_the_result_out_and_leaves_the_right_sending`. The rerun used the same reserve.
Tests used the available environment at `../../../../env/bin` and Unix sockets. No socket test was skipped.
[First run](../../scratch/logs/migration-contract.txt) · [Rerun](../../scratch/logs/migration-contract-rerun.txt)

**Faults.** Four new single changes killed at the intended assertions. Capture and correction each wrote a mark into notation, migration touched an ordinary row, and index selection admitted an unmarked checkpoint span. All 5,073 mutant definitions matched their anchors. [Outcomes](../../scratch/logs/mutant-results.txt) · [Assertions](../../scratch/logs/mutant-assertions.txt) · [Anchors](../../scratch/logs/anchors.txt)

The four older faults named above also died in their intended tests. One candidate derives from the supplied merged tree, with eight single-fault derivatives. The mark-free upgrade fixture admits step 51 only inside the generic transaction tests. [T145 faults](../../scratch/logs/mutants-older-t145.txt) · [Startup fault](../../scratch/logs/mutants-older-startup.txt) · [Recovery-key fault](../../scratch/logs/mutants-older-key.txt) · [Assertions](../../scratch/logs/mutants-older-assertions.txt)

**Findings and limits.** The old archive fixture copied the outbox rows without their sequence. The replay showed a duplicate outbox position. The repaired fixture carries the cut's sequence. It is separate from the test that deliberately leaves a correction pending. No agents ran. The results are local synthetic PostgreSQL, archive, recovery-log, index and reply evidence. Live deployment, upgrade performance, pre-mark backfill, the full suite and full-size T145 lie outside that envelope.

**Recorded tensions.** Searched D-249, D-250, D4 §5.4, the P103 review and repair record, and semantic history. Found F-RP103-04, -06 and -10 and recorded SC-P109-01 above. W-115 exercises the repair for F-RP103-06 and remains open for owner disposition. The other Amendment 8 work, including F-B79-01 and F-B81-06, was outside this change. No D1 or D2 method change was needed.
