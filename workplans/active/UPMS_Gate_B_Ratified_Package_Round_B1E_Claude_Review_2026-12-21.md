# UPMS Gate B ratified package, round B1-E: Claude review

**Date** 21 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `a25a22883150fdb4159d193c280efab66fc86f4b` (round B1-E) on `upms-increment-16c-merged`, over `1c58960`. The code is by GPT-6.2 Sol (Codex).

**Independence.** Cross-family for the code. The integrating session is also Claude and made the commit. I wrote the B1 r5 delta check whose findings this round answers, so I am not independent of those findings. I rebuilt each check from the code and the ratified text. My mutants and probes are my own edits. I did not run Sol's replay script or reuse its verdicts.

**Inputs verified.** I extracted `a25a228` with `git archive` into a private copy under `R/.dev/wip/i16c/rvB1E/tree`. `git diff --stat 1c58960 a25a228` shows nine files and nothing else. I made no writes in W and no Git writes.

| Path at `a25a228` | SHA-256 (recomputed) | Matches Sol's "after" |
|---|---|---|
| `src/upms/archive_ops.py` | `7c8e83676a2f9e33f9d4965ad486b1d7b2d2c70da3a730c613052e07f6e889c2` | yes |
| `src/upms/backup_worker.py` | `3e0c58cf121519e878d33df7c0debe4c1fd510e948b5c399ee67459679ef5e6a` | yes |
| `src/upms/restore_command.py` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` | yes |
| `tests/test_archive_ops.py` | `e696be0ba5fc4fc0f74b81bb636fd672df28a2ad561057fbeff4e8847e298f16` | yes |
| `tests/test_gateb_integration.py` | `e205808e5decf0387ed4122e99719dc4194546e2301d075d7afdb6de299efa23` | yes |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` | yes |
| `tests/test_restore_assembly.py` | `5452a1432b53422d6c8b0d66cff952de995bed6338e63c3bfd325d053bf89c60` | yes |
| `workplans/README.md` | `ad3f8c1c1788c425427441b60a6c1abbeb3fb4be746f1355521cb6493064f940` | yes ("working README") |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1E_2026-12-21.md` | `84cdc699468f539b1fdfedff4c65e43444c5b66f166ebd7fc019c68c91517024` | yes |

Sol's "before" values match the Git objects at `1c58960`. The authority files I read hash as Sol lists them: owner binding B1 `d9493eaa…`, B1 r5 delta check `40113b09…`, layout r5 ratification `11fc739d…`, layout r5 `16d9e8b1…`, Sol layout r5 review `f8c9c1d4…`. I also read entry matrix r4 (`UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md`) line 82 and row E19 (line 106).

## Serious Challenge

None. I found no ratified rule that the change breaks, and no rule that makes the E19 repair unrealizable. F-RB1E-01 is a lawful outcome under layout r5 §4.6 that is not yet recorded.

## Verdict

**PASS with repairs** for a fixture-only owner binding of round B1-E. The repairs are a record line and a test-tool anchor update. No product change is needed before a binding.

- **F-RB1R5-01 / F-LAY5-05 closed.** The parent (`backup_worker.start`) and the direct child (`backup_worker.main`) each run their own `gateb_entry.admit` with `data_dir=` before their first effect. The route derives PGDATA by `config.pg_data_path` and classifies both. The child does not trust the parent's verdict. It re-admits, then compares its own subject with the parent's. Both production callers pass `cfg.data_dir`. My probe C and the committed routing control confirm the parent's real argument list.
- **The restore-reader lock reorder is correct.** The lock file is now created after parent admission. That matches entry matrix r4 (refusal precedes any earlier prefix). It loses no guard and adds no deadlock. One liveness note (F-RB1E-06).
- **E19 rows now use production operands.** Layout A, `data_dir` = the live role directory, a real `live/pg`, and an off-allocation `OWNER_DIR/backup`. The rows call the inner callers (`ArchiveOperations._transfer`, `restore_command._transfer`) and the child directly, so the refusal is E19's own, separate from E17 and restore admission.
- **F-RB1R5-02, -03, -04 closed.** My own K6b and K3 are killed. Each of the four W12 sites is killed at its own row in both switch states.
- **F-RB1R5-05 closed in substance.** The value is recomputed and correct. The label is not (F-RB1E-05).
- **Tests were strengthened, not weakened.** No skip condition changed.
- **No scope creep.**

## Findings

**F-RB1E-01 · Low · E19 now refuses a fresh, off-allocation data directory on an enrolled host · `src/upms/backup_worker.py:119–127`, `src/upms/gateb_entry.py:750–753`; callers `src/upms/restore_command.py:343,456`, `src/upms/physical_restore.py:289,401`.**

*Evidence.*
- On an enrolled host, the route resolves PGDATA strictly. A data directory that does not exist yet has no PGDATA, so E19 refuses with `target_allocation_unproved`.
- Probe A (routing fixture, `data_dir` = a missing directory off every allocation): the outer cfg-classified admission admits, in both switch states. E19 `start` and the restore reader both refuse `target_allocation_unproved`, in both switch states.
- On base `1c58960` the same restore-reader call reaches its first effect.
- Restore admits a missing data directory as a distinct target (`restore_command.py:887`). Node-loss physical restore runs with a missing data directory (`physical_restore.py:289`). So a remote-sourced archive restore, or a remote-marker or node-loss restore, into a fresh unmanaged data directory now refuses at E19, late, after its work directory exists.
- The report states the rule in one clause ("the enrolled path-only route requires an existing PGDATA directory"). It does not state the restore consequence, and no test witnesses it.

*Consequence.* Fail-closed. Not a safety defect. Layout r5 §4.6 keeps both the prospective-target rule and the strict PGDATA guard for path-only entries, and E19 is now a path-only entry. So the outcome is lawful. It is an availability change that the binding should name. Installed restore is held anyway, and physical restore is outside the archives-only profile.

*Repair.* Record in the binding: "On an enrolled host, E19 refuses a fresh, off-allocation data directory; restores into such a directory that need the transfer worker refuse." Add a witness. If the owner wants such restores to run on enrolled hosts, a later D4 round can classify a wholly prospective data directory by its existing ancestor, as the prospective-target rule allows.

**F-RB1E-02 · Low · three committed hand mutants go invalid · `tests/review_mutants.py:6842,7083,8007` against `src/upms/archive_ops.py:119`.**

*Evidence.* The anchor `with backup_worker.start(location, cfg.tenant, lock_fd) as session:` occurs once at base and zero times at `a25a228`. It is used by:
- `c16c8a_r2_backup_passes_kms_path` (S-7);
- `c16c8b_archive_config_persisted_in_data` (BK-7);
- `c16c8f_r2_bk7_private_config_in_data` (F-10).

The harness marks such mutants "invalid", so three BK-7/S-7 discriminations would drop out of the next full mutant run. Two other anchors in the same files (`c16a_r1_restore_start_leaves_staging`, `c16c8f_r2_bk7_skip_transfer_abort`) were already invalid at base; they are not this round's.

*Repair.* Update the three anchors to the new call text, `nullcontext(lock_fd), data_dir=cfg.data_dir`, keeping each mutant's meaning. Do it in the next round that touches tests.

**F-RB1E-03 · Info · three defence-in-depth guards have no committed witness · `src/upms/backup_worker.py:116,120,134`.**
- The parent's post-admission subject recheck (line 134). My R2 survives the routing module and my probes.
- The `..` refusal (line 120). R10 survives.
- The missing-suffix part of the subject (line 116). R9 survives.

Each is redundant today. The child re-derives and compares the subject. Config rejects paths that are not absolute and normalized (`config.py:166`), and the route resolves. The suffix only matters for a prospective subject on a host that is not enrolled. No repair needed. Witnesses are optional.

**F-RB1E-04 · Info · the K3 witness covers the pair, not each guard · `tests/test_gateb_routing.py:391–411`.** My R13 (drop both checks) is killed. R14 (drop the re-resolve only) and R15 (drop `samestat` only) each survive, because each check alone catches an alias swap. A schedule that replaces the directory at the resolved path (rename, then `mkdir`) would witness `samestat` alone. The double patches the global `os.open`. The test asserts exactly one call, so the patch is contained. Optional.

**F-RB1E-05 · Info · README hash labels in the B1-E report · report, "F-RB1R5-05" bullet.**
- The report calls `40f2f82e…` the "end-state committed README". That is the README at base `1c58960`.
- The README at `a25a228` hashes to `ad3f8c1c1788c425427441b60a6c1abbeb3fb4be746f1355521cb6493064f940`. The report gives this value as the "working README".
- "The candidate is an uncommitted diff" was true when Sol wrote it, before the integrating session committed.

The values are correct; the labels are now wrong. *Repair:* the binding cites `ad3f8c1c…` for `a25a228`. The report is frozen; do not edit it.

**F-RB1E-06 · Info · a queued restore reader now holds the shared lifecycle acquisition while it waits · `src/upms/restore_command.py:313–330`, `src/upms/backup_worker.py:132–136`.**
- Before, a second reader queued on the reader `flock` with no Gate B acquisition. Now it queues while it holds the shared lifecycle acquisition that `route` keeps.
- There is no deadlock. Both lock protocols take the service hold as shared (`gateb_lock.acquire`: `LOCK_SH`; `gateb_b0d_lock._take`: `lockf` `LOCK_SH|LOCK_NB`). The child's own admission takes another shared hold.
- An owner exclusive acquisition sees "busy" (successor protocol) or waits (legacy protocol) for longer.

This is the price of the correct order. Record only.

## Checks

**1. E19 in parent and child.**
- *Parent* (`start`, lines 130–140). It first computes the subject (`lstat`/`stat` only, no effect), then admits with `data_dir=` plus the config-directory extra. It rechecks the subject, enters the lock, and only then calls `_start` (socketpair, spawn).
- *Child* (`main`, lines 268–287). `--data-dir` and `--subject` are required. It runs its own `admit(data_dir=args.data_dir, …)`, then compares `_subject(args.data_dir)` with `--subject`. Only then does it call `_run` (dump disable, role join, sweep).
- *Fail-closed.* Missing (`None`, or no argument: argparse exit 2), relative, `..`, dangling, looping, or a regular file all refuse. A disagreeing data directory or replaced PGDATA refuses in the child (committed routing test; my R5 and R7 are killed).
- *Production derivation.* `archive_ops.py:119` and `restore_command.py:314` pass `cfg.data_dir`. Location stays `OWNER_DIR/backup/rclone.conf`.
- *Probe C.* The parent's real argument list, replayed against layout A, refuses in the child before `_run` (`gate_b_enablement_closed`).

**2. Restore-reader lock reorder.**
- `_transfer_lock` is now a context manager. `start` enters it inside admission, after the subject recheck.
- The fallback (`work/transfer.lock`), the `O_NOFOLLOW` open, the blocking `LOCK_EX` and the descriptor handed to the child are unchanged.
- `archive_ops` passes `nullcontext(lock_fd)` for its writer lock. That lock was already taken under E17, as before.
- *Probe B.* With layout A, either switch state, E19 refuses and no lock name appears in `OWNER_DIR/backup` or in the work directory. On base `1c58960` the same probe reaches the effect.
- My R3 (lock entered before admission, the old order) survives the routing module. It is killed by integration G01 and W12 (line 1139, the lock-absence assertion) and by probe B.

**3. E19 rows and operands.**
- *Integration* (`test_gateb_integration.py:1010–1018, 1124–1147`): `transfer_cfg` = layout A with a real `live/pg`, and an off-allocation `OWNER_DIR/backup` (asserted). The rows are "E19 transfer" through `ArchiveOperations._transfer` and "E19 restore reader" through `restore_command._transfer`. Both expect `gate_b_enablement_closed` when closed and `protected_transaction_held_by_b0d` when open. `_start` and `_run` are first-effect sentinels.
- *Direct child row.* Its argument list is built in the test, including `_subject(...)`. The real argument list is witnessed by the routing control and by my probe C, so this is acceptable.
- *Routing W12* "E19 transfer parent" uses the production caller with layout A, in both switch states.
- *Routing E19 test* (lines 1127–1188): direct and aliased data directories where only the data directory's device proves protection (the PGDATA name and target are off-allocation), plus prospective, unresolved, relative and missing cases, for parent and child. The builder residue is kept untouched.
- *Hand-fed operands.* None remain in the E19 rows.

**4. F-RB1R5-02 to -05.**
- *-02.* P4 is added to `test_path_only_entry_classifies_the_configured_pgdata` (direct and aliased). My K6b (R12) is killed by the alias subtest, and also by the E19 test.
- *-03.* My K3 (R13) is killed by `test_path_device_refuses_alias_retargeted_during_open` (see F-RB1E-04).
- *-04.* The four sites are enrolled in routing W12 with the r4-layout production operands: the real writer factory, a committer with `data_dir`, a transaction double with `_committer`, and `backup.LocalTarget`. Each runs with the switch disabled and enabled. My R16–R19 are each killed at exactly their own row, in both states, by the first-effect sentinel.
- *-05.* See F-RB1E-05.

**5. Test changes.**
- `test_archive_ops`: the config moves to a 0700 `owner/backup`, and `data_dir` gets a real `pg`. The residue glob follows the config directory, where the snapshot is made, so this is equivalent. The test still spawns a real child. It passed in my run.
- `test_restore_assembly`: adds a digest check that the published archive input is unchanged after remote intake. This is a strengthening.
- The two tokenizer-dependent tests were skipped in Sol's module run and passed in its supplemental run with the pinned tokenizer supplied. No skip condition or test body changed for them. I could not rerun either (no PostgreSQL sockets).

**6. Scope.**
- Product: `backup_worker`, and the two E19 callers.
- No change to `gateb_entry`, `config`, the layout r5 inventories, R13 r12, B2, HP-1 to HP-7, or any installed effect.
- OI-10 is untouched; the builder residue is kept, not swept.

## Mutants

All my own single edits, each applied to a hard-linked copy with the edited file unlinked first. "Routing" means the whole `tests.test_gateb_routing` module (40 tests).

| ID | Edit | Result | Killing test |
|---|---|---|---|
| R1 | parent `admit` drops `data_dir=` | KILLED | routing E19 direct/alias (all three in-allocation cases), W12 E19 row both states; integration G01 and W12 (E19 transfer, E19 restore reader) |
| R2 | parent post-admission subject recheck removed | survived | none (F-RB1E-03) |
| R3 | restore lock entered before admission (old order) | KILLED | integration G01 and W12 (lock absence, line 1139); my probe B. Survives routing. |
| R4 | child `admit` drops `data_dir=` | KILLED | routing E19 direct/alias; integration G01 and W12 (child row, line 1143) |
| R5 | child ignores subject disagreement | KILLED | routing `test_E19_child_rechecks_the_parent_subject_from_its_arguments` |
| R6 | child skips its own admission | KILLED | routing E19 direct/alias; `test_W12_E19_direct_transfer_refuses_unclassifiable_private_directory` |
| R7 | subject omits PGDATA | KILLED | routing child-recheck (replaced PGDATA) |
| R8 | subject uses `lstat` (alias not followed) | KILLED | routing child-recheck (agreeing alias); E19 direct/alias |
| R9 | subject drops the missing suffix | survived | none (F-RB1E-03) |
| R10 | subject admits `..` | survived | none (F-RB1E-03) |
| R11 | archive caller passes `OWNER_DIR/backup` as `data_dir` | KILLED | routing W12 E19 row, both states (reason) |
| R12 | K6b: route uses the PGDATA name in place of the data directory | KILLED | routing P4 alias subtest; E19 direct/alias |
| R13 | K3: drop re-resolve and `samestat` | KILLED | routing `test_path_device_refuses_alias_retargeted_during_open` |
| R14 | drop re-resolve only | survived | none (F-RB1E-04) |
| R15 | drop `samestat` only | survived | none (F-RB1E-04) |
| R16 | `keys.complete_destructions` back to `paths=(data_dir,)` | KILLED | routing W12 "E22 complete destructions", both states |
| R17 | `keys.destroy_retired` back to `paths=(data_dir,)` | KILLED | routing W12 "E22 destroy retired", both states |
| R18 | `backup.Writer._remove_claimed` drops `data_dir=` | KILLED | routing W12 "E33 remove claimed", both states |
| R19 | `backup.Writer.run` drops `data_dir=` | KILLED | routing W12 "E17 writer run", both states |

Every killed mutant failed only at its intended rows, by a first-effect sentinel, a refusal-reason oracle or a child exit status. R8 also raised an error in the E19 test's setup.

## Tests run

Every run used `nice -n 19`, `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1`, `UPMS_PG_BIN=R/.dev/env/bin`, the interpreter `R/.dev/env/bin/python`, and `python -m tests <selectors>`, on the private copy of `a25a228`. Load was 2.6–4.7 on 32 cores.

| Run | Tests | Result | Seconds |
|---|---:|---|---:|
| `tests.test_gateb_routing` (whole module) | 40 | OK | 48.4 |
| integration `EnrolledHost.test_G01_closed_switch_refuses_enrolled_entry_matrix` + `test_W12_enrolled_entry_refusals_precede_effects` | 2 | OK | 151.7 |
| `tests.test_archive_ops` + `test_restore_assembly…test_BK5_BK1_verified_remote_return_and_remote_scratch_read` | 11 | 7 OK, including both `TransferProcess` real-child tests. 3 `setUpClass` errors and 1 skip: the PostgreSQL clusters cannot create Unix sockets in this sandbox. | 7.3 |
| probes A, B, C on `a25a228` | 3 | OK | 0.2 |
| probes A, B on base `1c58960` | 2 | A records the base admitting; B fails in both switch states (base reaches the effect) | 0.1 |
| R1–R19 against routing | 40 each | see table | about 50 each |
| R1, R3, R4 against integration G01 + W12 | 2 each | all KILLED | about 150 each |
| R2, R3, R9, R10 against my probes | 3 each | R3 KILLED; the others survived | < 1 each |

*Could not run.* Anything that needs a PostgreSQL socket: the full integration module (33), owner (72), storage (48), enablement (13), `test_backup`, `test_restore`, `test_restore_assembly`, `test_keys`, the PostgreSQL classes of `test_archive_ops`, and the two tokenizer tests. For those I rely on Sol's counts on the same bytes, which I did not re-derive. I did not read Sol's per-test transcripts or replay logs.

*Cleanup.* No `upmspg*` folder was left under the system or sandbox temporary roots. The mutant copies were removed after each run. The private trees are deleted at the end.

**Evidence kept** in `R/.dev/wip/i16c/rvB1E/`:
- `mutate.py` (SHA-256 `4e51b32f249421d7844ac680677379395dea7f7c772aad2d540404e1602eda02`): the edits R1–R19.
- `test_probe_b1e.py` (`d07c2fa4ded15b3c508f36040e8df95585672bb1aa390c42b783da837fe63c1c`): probes A–C.
- `anchors.py` (`5e9594475772cdafa5f46c29a26d9b5118260042bfbca0afecf0857716713d80`): the review-mutant anchor check.
- `logs/`: every transcript and result table.

## Readiness for an owner binding

Ready for a fixture-only binding of B1-E at `a25a228`, on these conditions:
- Bind the nine hashes above, with the README as `ad3f8c1c…` (F-RB1E-05).
- Close F-RB1R5-01 to -05 and the E19 part of F-LAY5-05.
- Record F-RB1E-01 as a known E19 limit on enrolled hosts.
- Carry F-RB1E-02 (three stale anchors) to the next round that touches tests.
- F-RB1E-03, -04 and -06 are information only.
- All holds of the B1 binding and the layout r5 ratification stay. This grants no installed authority.

## Closing questions

**Material findings.** F-RB1E-01 (Low): E19 now refuses a fresh, off-allocation data directory on an enrolled host. This is lawful but unrecorded, and it affects restores that need the transfer worker. F-RB1E-02 (Low): three committed hand mutants lose their anchor. F-RB1E-03 to -06 are information only. I launched no agents. My tools were my own scripts and probes listed above.

**Realized results and gate evidence.** Yes. I ran fixture tests, probes and mutants, and this review is evidence for an owner binding.
- *Examined:*
  - the full `1c58960..a25a228` diff;
  - `backup_worker` `start`, `_start`, `main`, `_run`, `_subject`, `_directory_subject`;
  - `gateb_entry` `route`, `admit`, `_classify`, `_path_device`;
  - the lock protocols' shared modes;
  - the E19 callers in `archive_ops`, `restore_command` and `physical_restore`, and the restore work admission;
  - `config.pg_data_path` and path validation;
  - every changed test, and the `review_mutants` anchors for the changed files;
  - the authority texts listed above;
  - the runs in "Tests run".
- *Not examined:* the PostgreSQL-backed modules in my own runs; Sol's transcripts and replay; installed paths, real devices, mounts, kernel, LUKS or quota; credentials (not read); concurrent rename schedules beyond the committed alias swap; the archive-ID wrapper contract (OI-10); R13 r12, B2 and the rest of layout r5.

**More than one variant.** Yes.
- *Mutants:* 19 single-edit mutants (R1–R19). Each was fixed before any run, and none was changed after seeing results.
- *Probes:* three, A–C. Probe A was designed after I read that the route is strict on PGDATA and that restore admits a missing data directory. Probe B was designed to give a routing-level witness for R3. Probe C replays the parent's real argument list. I ran A and B on base `1c58960` as a comparison.
- *Runs:* I ran R1, R3 and R4 against integration after seeing their routing results: R3 because it survived routing, R1 and R4 to confirm the integration rows. I ran R2, R3, R9 and R10 against my probes after they survived routing.
- *Script fix:* my first mutant dry run failed because I had not created the mutants folder. I created it. No edit changed.
- *Data:* no held-out data. Selection was by the ratified oracle: refusal before the first effect, with the stated reason.
