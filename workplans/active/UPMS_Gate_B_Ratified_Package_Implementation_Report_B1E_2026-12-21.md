# UPMS Gate B round B1-E fixture implementation report

21 December 2026 · SSDP 7.2.1 · D4 · Branch `upms-increment-16c-merged`, base `1c58960022a36745c75e3ed988abdfe53b239753`.

The owner bound B1 at `2bc377a49efae95e3778e0bbfd7a648b67aa4af2` for fixtures and carried F-RB1R5-01 through -05. The exact layout r5 text, SHA-256 `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10`, specifies the E19 subject and independently gated parent and child in §§4.1, 4.6 and 7. This round supplies author evidence for review. [B1 owner binding](UPMS_Owner_Binding_Gate_B_Round_B1_2026-12-21.md) · [B1 r5 delta check](UPMS_Gate_B_Ratified_Package_Round_B1_r5_Claude_Delta_Check_2026-12-20.md) · [Layout r5 ratification](UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md) · [Layout r5](UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md)

## Product and witnesses

- **F-RB1R5-01 / F-LAY5-05.** Archive and restore pass the configured instance directory to E19. Parent and child independently classify it and derive PGDATA through the existing `gateb_entry` route and `config.pg_data_path`. The private backup directory is an additional operand. The parent sends the path and the observed device and inode of each directory. The child compares its own observations to that pair after admission. A legacy prospective path binds the nearest existing directory and exact missing suffix, while the enrolled path-only route requires an existing PGDATA directory. Missing arguments, relative or unresolvable paths, and mismatched observations refuse. The restore-reader lock opens only after parent admission. [Transfer worker](../../src/upms/backup_worker.py) · [Archive caller](../../src/upms/archive_ops.py) · [Restore caller](../../src/upms/restore_command.py)
- **E19 evidence.** Integration G01 and W12 exercise the actual archive and restore transfer callers and direct child on an off-allocation `OWNER_DIR/backup` with `data_dir=live` and a real directory at `live/pg`. E17 and restore work admission are exercised separately. Both switches hold E19 before `_start` and `_run`, and neither restore-reader lock name appears. Routing exercises data-directory-only protection by device, both directly and by alias, and the prospective, unresolved, relative and missing cases. A separate control uses the actual launch argument list. An agreeing alias reaches the child effect double, while a different instance directory or replaced PGDATA refuses. The routing fixture retains the archive-ID work-directory residue. The restore assembly validates a published archive separately and rechecks its bytes after remote intake. [Integration](../../tests/test_gateb_integration.py) · [Routing](../../tests/test_gateb_routing.py) · [Restore assembly](../../tests/test_restore_assembly.py)
- **F-RB1R5-02 through -04.** Routing adds P4 with an unmanaged PGDATA, directly and through a data-directory alias. The pin test retargets the alias at the `O_PATH` open. W12 uses the real writer factory and the production committer, transaction and local-target operands. It tests `keys.complete_destructions`, `keys.destroy_retired`, `backup.Writer._remove_claimed` and `backup.Writer.run` with either switch state and observes each first effect. [Routing](../../tests/test_gateb_routing.py)
- **F-RB1R5-05.** Recomputed using `git show HEAD:workplans/README.md | sha256sum`. The end-state committed README SHA-256 is `40f2f82e59cd90d251f726b570ac49ee0184344ff4e2d55cbd6d4bf0aef417d5`. The working README with the B1-E row hashes to `ad3f8c1c1788c425427441b60a6c1abbeb3fb4be746f1355521cb6493064f940`. The candidate is an uncommitted diff.

## Mutation replay

The five selected routing tests passed on the unmodified candidate. Ten isolated edits each failed at the intended assertion. The four W12 site mutants reached their first-effect sentinels in both switch states.

| Mutant | Result | Killing test |
|---|---|---|
| E19 parent omits the instance operand | Killed | `test_W12_early_admission_keeps_effects_out_of_real_entries` and `test_E19_direct_and_aliased_subjects_refuse_before_both_effects` |
| E19 child omits the instance operand | Killed | `test_E19_direct_and_aliased_subjects_refuse_before_both_effects` |
| E19 child trusts the parent and skips its own admission | Killed | `test_E19_direct_and_aliased_subjects_refuse_before_both_effects` |
| E19 child ignores subject disagreement | Killed | `test_E19_child_rechecks_the_parent_subject_from_its_arguments` |
| K6b substitutes the unresolved PGDATA operand | Killed | `test_path_only_entry_classifies_the_configured_pgdata` on the P4 alias |
| K3 drops the re-resolve and same-stat check | Killed | `test_path_device_refuses_alias_retargeted_during_open` |
| W12 reverts `keys.complete_destructions` to path-only classification | Killed | `test_W12_early_admission_keeps_effects_out_of_real_entries` |
| W12 reverts `keys.destroy_retired` to path-only classification | Killed | `test_W12_early_admission_keeps_effects_out_of_real_entries` |
| W12 drops the instance operand at `backup.Writer._remove_claimed` | Killed | `test_W12_early_admission_keeps_effects_out_of_real_entries` |
| W12 drops the instance operand at `backup.Writer.run` | Killed | `test_W12_early_admission_keeps_effects_out_of_real_entries` |

Exact mutant hashes, commands and exit statuses are in the workspace evidence at `R/.dev/runs/s16cimpB1E/findings.md` with transcripts under `R/.dev/logs/s16cimpB1E/`.

## Evidence scope and lineage

The evidence covers the named authority, source and test call paths, fixture admission and first effects, and the ordinary PostgreSQL and local rclone archive and restore regressions. The coverage excludes installed devices and mounts, kernel-backed geometry and quota, owner and service credential activation, broader concurrent path replacement schedules, R13 r12, B2, HP-1 through HP-7, and the archive-ID wrapper contract in OI-10. The pin-consistency test exercises an alias retarget at the open boundary. The remote restore test uses a signed archive produced with fixture keys.

The initial candidate passed six focused routing tests. The next candidate retains the same product bytes, refines the routing fixture and verifies the digest of the published restore input. The selection criteria are exact fixture refusal reasons, no first effect on refusal, successful agreeing-subject and ordinary archive transfer controls, and failure of each scoped mutation at its intended oracle. Each of the ten single-edit mutants branches independently from the final source and tests. This report contains author-side evidence for the assigned Claude review.

## Fixture regressions

Runs used `nice -n 19 python -m tests -v` with `UPMS_PG_BIN` pointing to the repository fixture PostgreSQL 16.15 binaries. Each module ended with the zero real-host probes sentinel. The whole-module runs counted 455 tests, including two skipped tokenizer cases. Both cases passed in the supplemental run with the verified pinned tokenizer. Both E19 integration matrices passed. The test and replay temporary roots and PostgreSQL cluster directories were cleaned.

| Module | Tests | Skipped | Seconds | Exit |
|---|---:|---:|---:|---:|
| `tests.test_gateb_integration` | 33 | 0 | 2177.875 | 0 |
| `tests.test_gateb_routing` | 40 | 0 | 50.442 | 0 |
| `tests.test_gateb_enablement` | 13 | 0 | 208.966 | 0 |
| `tests.test_gateb_storage` | 48 | 0 | 68.914 | 0 |
| `tests.test_gateb_owner` | 72 | 0 | 1239.531 | 0 |
| `tests.test_backup` | 109 | 0 | 126.133 | 0 |
| `tests.test_archive_ops` | 31 | 0 | 45.055 | 0 |
| `tests.test_restore` | 41 | 0 | 188.285 | 0 |
| `tests.test_restore_assembly` | 44 | 2 | 474.954 | 0 |
| `tests.test_keys` | 24 | 0 | 26.771 | 0 |
| Restore assembly tokenizer rerun | 2 | 0 | 31.718 | 0 |
