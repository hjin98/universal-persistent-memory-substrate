# UPMS Gate B R13 r12 · Round A0 repairs (A0-R1)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** OpenAI's filter stopped the Codex review of disposition r4, and the check that led to these repairs was also Claude's. A cross-family review of the disposition and of this code is owed before anything here is bound.

Subject: `cc6ec3f`, as checked in `UPMS_Gate_B_R13_r12_Round_A0_Claude_Check_2026-12-21.md` (committed at `9d5af83`). This report adds to the r3 report and corrects its F-A0-03 and F-A0-04. The change is uncommitted.

## 1. Result

I agree with all nine findings of the check, and all nine are repaired. No ratified rule was found wrong, so there is no SERIOUS CHALLENGE. Nothing on the owner side changed, and neither did `_classify`, the daemon's lock order or the W12 witness.

| Finding | What changed | Witness |
|---|---|---|
| F-1 | `scratch_refusal` reads up to three times while the answer is unresolved. An on-scratch or off-scratch answer returns at once. A lasting unresolved relation still refuses. | `test_U0_rename_during_a_reading_is_read_again`: renames the key store between the classifier's open and its check, 0, 1, 2 and 9 times. No clock is involved. |
| F-2 | See §2. | `test_backup.ScratchTargets` (three tests, real database), `test_U0_operands_outside_the_configuration…` |
| F-3 | See §3. | `test_U0_links_and_mounts_inside_the_directories_are_operands` |
| F-4 | The device number of each scratch mapping counts wherever that device is mounted, not only at its slot. | `test_U0_scratch_device_mounted_away_from_its_slot_refuses` |
| F-5 | A disable marker is classified by the place its target resolves to, for local and remote targets, before anything is staged. | `test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets` |
| F-6 | `--archive`, when it names a file, and `--recovery-key` are checked at the start of a restore. The daemon's payload repair checks both and the kit. | `test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read` |
| F-7 | Slots are resolved once per reading and compared as text. | Measured, §4 |
| F-8 | `temporary_parent` makes each candidate absolute first, as `tempfile` does. | `test_U0_implicit_temporary_directories…`, relative case |
| F-9 | Two witnesses added. | `test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root`; `test_U0_implicit_temporary_directories…`, second candidate |

**The F-1 race in the enrolled classifier today: it exists.** `_classify` pins its targets with the same `_path_device` and reads once. A target replaced by rename during that reading refuses `target_allocation_unproved`. Its targets are mostly directories and the socket, which are not replaced in service. It does not list the key store or the local log, so the once-a-second check does not meet the case the check found. The rclone configuration of a backup run and the restore inputs are files on that path. I did not change it.

## 2. One bad backup target fails alone (F-2)

| Loop over targets | Now |
|---|---|
| Backup run, before the build | The preflight classifies the place each target resolves to. A refused target is not opened. |
| Nothing else due | Each attempt is recorded and the run returns without a build. The recorded attempt covers the schedule slot, so maintenance does not repeat it every 15 seconds. |
| Backup run, after the build | The place is classified again before recovery, because a link can be re-pointed during a long build. |
| Publication, policy, deletion | `LocalTarget` now refuses with `archive_failed`, `target_unavailable`, the code these loops already accept. It was `schema_unsupported`. |
| Archive rescan, reconciliation scan | Both use the preflight. The target is recorded as unreachable and the scan goes on. |
| Marker publication | Already caught per target. It now also refuses before the first write. |
| Marker reading for a restore (`_MarkerTarget`) | A refused target is unreachable, like any other that cannot be read. |
| `verify_returns` | Its staging directory belongs to the instance, not to a target, so it still refuses the operation. |

**For the reviewer:** the recorded failure is the r12 reason (`scratch_target_unadmitted` or `target_allocation_unproved`), where the check proposed `target_unavailable`. The column is free text, and the precise reason tells the operator what to change. An unavailable target of any other kind behaves as before.

## 3. Links inside the directories are operands (F-3)

I used a rule instead of a list of names. Before enrollment, `route` scans the first level of the data directory, the owner and service directories, PGDATA and `pg_tblspc`. Every entry that is a link, or that lies on another device than its directory, is an operand. This covers the four names in the check, and also archive staging, the object store, the key directory, the tokenizer directory and any other PostgreSQL directory an operator links or mounts elsewhere. A directory that cannot be listed is unresolved, and so refuses only beside a mounted scratch allocation.

One consequence is stricter than the text of I-1: any first-level link to scratch refuses every operation, also when that operation would not follow it.

**Outside, and why:**

- Links deeper than one level, such as below `base`. Neither PostgreSQL nor UPMS creates them.
- Paths named in the PostgreSQL configuration, such as a log directory. UPMS writes that configuration and names none.
- A layered file system whose upper directory is on scratch. It reports its own device. Disposition r4 should list this limit.
- Links re-pointed during an operation, and later administrator mounts, as r4 §5 says.

## 4. Cost (F-7)

Median of 300 admissions of a fixture instance with 24 PostgreSQL directories, on a busy machine. The "after" figures include the F-3 scan.

| Host | `cc6ec3f` | Now |
|---|---:|---:|
| Scratch mounted | 4.5 ms | 3.3 ms |
| No slots, no mappings | 2.1 ms | 0.9 ms |

At one admission a second this is about 0.3 % of one processor.

## 5. Corrections to the r3 report

- **F-A0-03** sent `pg_wal` and tablespace links to part B. That was wrong before enrollment, where only A0 enforces I-1. They are operands now, with the two links the report did not name. Part B still owes the enrolled side.
- **F-A0-04** called an rclone destination opaque. That was wrong: `physical_place` and `storage_dir` resolve a remote over the local disk. Backup runs, markers, continuity reading and a restore's remote archive now classify it. A wrapper remote that cannot be resolved is unproved, and refuses beside a mounted scratch allocation. Real provider storage is unaffected.
- **F-RB1E-02** left two re-anchored mutants open. The lead ran them outside the sandbox: `c16c8b_archive_config_persisted_in_data` and `c16c8f_r2_bk7_private_config_in_data` are both killed, and their controls pass.

## 6. Checks

Each module ran on its own, except that one group of four mutants ran beside the owner module. All ran in a sandbox that blocks Unix sockets. Database modules used the harness's TCP mode (`UPMS_PG_TCP=1`).

| Module | Tests | Result |
|---|---:|---|
| `test_gateb_routing` | 62 | Pass, W12 witness unchanged |
| `test_gateb_integration` | 33 | Pass |
| `test_gateb_enablement` | 13 | Pass |
| `test_gateb_ledger` | 19 | Pass |
| `test_gateb_storage` | 48 | Pass |
| `test_gateb_owner` | 72 | Pass |
| `test_archive_ops` | 32 | Pass |
| `test_backup` | 112 | Pass |
| `test_restore` | 41 | Pass |
| `test_restore_assembly` | 44 | Pass, 25 skipped (sockets) |
| `test_daemon` | 34 | Pass, 4 skipped |
| `test_replica` | 62 | Pass, 33 skipped (sockets) |

No other module was run, so the lead's full suite outside the sandbox is still needed.

**Mutants.** 75 single-edit mutants on copies of the tree: the 40 of round A0, re-anchored where the code moved, and 35 new ones. All 75 are killed, and the unmutated control passes. Every repair with a behaviour has at least one. F-7 has none, because it changes only cost. The table is in the round's `findings.md`.

**Review mutants.** 36 anchors in `tests/review_mutants.py` do not apply, the same 36 as at `cc6ec3f`.

**Changed expectations in existing tests.** Two. `test_U0_operands_outside_the_configuration…` now expects the new code from `LocalTarget` (§2). `test_U0_host_without_slots_needs_no_mount_table` also removes the scratch mappings, because a mapping without a slot now needs the mount table (F-4).

## 7. Open findings

| Finding | Severity | Statement | Route |
|---|---|---|---|
| F-A0-01 | Medium | Unchanged. Disposition r4 must name the empty slot as a condition, and that the scratch device is mounted nowhere else before the mount. | Disposition r5 |
| F-A0-02 | Medium | Unchanged. The enrolled classifier tests only the listed targets. It lacks the F-1 repeat, the F-3 links and the F-4 device rule. | Part B |
| F-A0R1-01 | Low | The direct checks run on enrolled hosts too, as in A0. So `--archive`, `--recovery-key`, a remote archive and marker reading on scratch now also refuse there. Before, nothing classified them. The enrolled verdict of `route` is unchanged. | Reviewer to confirm |
| F-A0R1-02 | Low | `--kit` on scratch goes through `route`, so an enrolled host with Gate B enabled can admit it while `--archive` there refuses. | Part B |

F-A0-05 to F-A0-08 stand as in the r3 report.

## 8. Evidence and lineage

This round prepared source-level fixture evidence for rows U0 and A5 (C1). It produced no gate result. It ran no real mount, no owner tool beyond the test stub, no enrollment, no installed service and no real cluster with a link to scratch.

There is one design. Changes made after seeing a result: a type error in the first draft of the device reading; the archive check, which I moved out of the command-line parent so that it sits in one place; the no-build return, moved below the staging cleanup to keep an old mutant's anchor; and corrections to the new test fixtures. The first mutant run left one survivor of 75, a missing test case (a remote archive name with the working directory on scratch). I added the case and changed no product code. The criterion throughout was the check's failing cases and the unchanged results of existing tests.

## 9. File hashes (SHA-256)

"Before" is `9d5af83`.

| File | Before | After |
|---|---|---|
| `src/upms/archive_ops.py` | `7c8e83676a2f9e33f9d4965ad486b1d7b2d2c70da3a730c613052e07f6e889c2` | `f4c721cde2e82345e280349601c4848eddaf64eedef8e18df7b7f64c71ab1bcf` |
| `src/upms/backup.py` | `28929d0a522d99a6dc22c61a0d5948aad367c6af575b3f062a090f8f89eef3f1` | `c0682af6751006e5e78c0956b69f9d48b4586ae9070def8c5e01023955ab24a3` |
| `src/upms/gateb_entry.py` | `de2853de33c000c46115d21624ad45204024203c108db94dfed3c8577b7706dc` | `c9e44467708de657997f7e84c67a4b525bec9e0c21b71482e016c49694ed919a` |
| `src/upms/restore_command.py` | `e415de3564f1bc73f8c89cebedc9a1eba504a6d3391fe8a345b954f4003e29ed` | `d9758786d26e92ac85ba75ebeaf97f59cf6f64b9a0cbea5576b848bf12c2ef5c` |
| `tests/test_archive_ops.py` | `9413ff1c3b4b751e2dcdddb0d9274e7b39609597501d18cd57273a746fd68fbc` | `b8f521dc26216cede3484d543046d67ef578d131f47643864076b1ec514fa1ef` |
| `tests/test_backup.py` | `b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d` | `c208a59d677420cfb4479090f96fafe19571e0208edabb03ed67d809e4586883` |
| `tests/test_gateb_routing.py` | `ea059bc74355a4ab963002932c344a55db7f8dae1e94a70b955759b5a393d4e3` | `2c76985c5d35c4693b4dca550a69d8a6118d5fe141dfd72e1e1832ca15869639` |
| `workplans/README.md` | `c53de68a410ed41afaa6578671d848ac8bd2311a53bbe459f1d6b9cef821bd67` | `a8cc1ac4bba8e81ca91d0c426e3e5a9108c5ac054493bdce40f0dc1ac392a79b` |
