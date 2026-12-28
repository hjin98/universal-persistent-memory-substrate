# UPMS increment 16c · Boost P45

26 December 2026 · SSDP 7.2.1 · Codex implementation for Claude review

P45 implements the code-only F-A19-58 repair. It adds a clearance check for service-owned backup and restore work before startup and deletion completion. It retains the existing deletion states, schema, published-copy exit bases, provider holds and D-163. Authority is D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13. The base and directly relevant D-216 and D-219 hashes matched the owner records. Gate B adapters remain paused.

## Findings and repair

- Baseline PostgreSQL fixtures recorded completion while a live payload repair, abandoned archive builds, both physical-build areas or a former local-target partial held bytes. Startup left an abandoned build. An isolated restore download survived purge, a symlink escaped the restore census, and the archive writer removed an unrelated file based on the enclosing directory. The original equality control passed. A strict-cut mutation lost that custody.
- `backup_work.py` enumerates current and recorded former roots, archive builds, restore and fallback verification jobs, payload repair, physical bundles, WAL work and local-target temporary names. It checks directory components, mount and inode identity, member layout and service ownership. Inode-bound producer marks and verified legacy target claims supply provenance. The sweep removes walked members and verifies durable absence. Unknown files remain and the existing reason identifies their work area. Recorded publication and retained-instance authority keep their disposition rules.
- Producers and child processes hold shared custody. Children also keep the producer-specific locks that exclude a successor’s cleanup. The purge observes the work outside the canonical commit lock, then holds exclusion through the state and key commits. It rechecks the configuration generation before using that observation. Status exposes current uncertainty through the existing reason and surface fields. The exact creation cut remains inclusive.
- At the completion sweep, a waiting purge bars new producers in that work area. An already admitted restore can finish its authenticated guard archive while retaining the same work exclusion. Transfer control has a 3,600-second inactivity timeout and aborts the worker process group on timeout. An unconfirmed exit can still hold custody. Isolated test-restore cleanup can stop a proven orphan on the supported Linux host. A working PostgreSQL process holds the area until its job or the proven orphan cleanup releases it. Physical publication retries retain existing staged bytes while their inventory still calls for those exact bytes.
- The recovery run exposed integration faults in the first build. The first restore sweep rejected a legitimate host-check bookkeeping member, actual orphan cleanup needed a Linux process handle, and cleanup could mask the original wrong-credential refusal. Later checks target those paths. A comparison on the unchanged source reproduced the replica archive-rotation failure. No agents contributed.

## Owner decisions still open

- Historical aliases outside the recorded local locations or current proved bindings stay pending. A current binding cannot locate an earlier incarnation. A configured area that cannot be inspected, including an unresolved alias, keeps the deletion pending.
- The sweep surfaces recognizable paused Gate B image or journal custody as `backup_work_upgrade`. Arbitrary Gate B work allocations require the paused adapters and their binding records. This report does not certify clearance of those allocations.
- **SERIOUS CHALLENGE · D4 and evidence owners.** The ratified words still leave “written” for unpublished material, restore gaps with lost evidence, and a failure whose required record cannot be sealed open. An unconfirmed child or blocked local I/O remains pending. Clearing an owned work path establishes no exit for a published or externally held copy.
- **D1/D2 search.** Checked D1 1.22 P2, F-3b, F-9a, F-46 eligibility and the D-65 historical-view loss disclosure against the ratification, Astra review and semantic history. Found no recorded tension with temporary clearance while retaining withdrawal, objections and restore-loss disclosure. Searched available D-208 references for D2 1.18 conflicts on deletion, eligibility and recovery coverage. The bound D2 package and its branch history were unavailable in this copy.

## Evidence and limits

Produced, ran and reviewed realized results using disposable PostgreSQL, synthetic payloads and filesystem fixtures. No real owner, host or provider operation, power-loss or physical-erasure test, 24-hour qualification, full BK-2 stalled upload, or Gate B adapter qualification is in this envelope. The timed V-16 fixture exercised three short trajectories with its full observation window disabled.

Runs used `python -m tests` at `nice -n 19` with at most two runners. Shortened fixture paths enabled Unix PostgreSQL sockets. No test was skipped for socket permissions. The upgrade predecessor replay fixture skipped because `UPMS_PREDECESSOR_TREE` was unset. Gate B adapter qualification was excluded by owner direction.

| Evidence | Result |
| --- | --- |
| `p45-baseline.log`, `p45-controls.log` | Seven baseline witnesses, nine expected assertion failures including subtests. Both controls passed. |
| `p45-suite-core.log` | Initial broad run of backup, archive operations, deletion and work custody. 247 tests with 10 failures and 7 errors. Subsequent runs below cover the work-custody and archive-operation repairs. |
| `p45-final-focused.log` | 88 passed across work custody, archive operations, keys, and the deletion publication and replay classes. |
| `p45-suite-recovery.log` | 298 restore, restore assembly, replica and upgrade tests. 18 failures, 6 errors, 1 skip. This run spanned repairs. Several upgrade serving cases refused the configured startup disk margin. |
| `p45-final-boundaries.log` | 5 passed, including backup and restore crash fixture repairs, unclaimed attempt custody, and scope-key destruction. |
| `p45-built-core.log` | 278 backup, archive operations, deletion, key and work tests. Two failures and two errors. Later runs covered both crash fixtures and the disable-marker mock. Preview pagination remains unresolved. |
| `p45-built-restore.log` | 14 restore assembly and physical publication checks. 12 passed. The two redaction restores returned `archive_failed`. |
| `p45-delivered-witnesses.log` | 21 of 22 passed on the delivered source. Every P45 witness, the disable-marker fixture and the retained-revision restore passed. X12 still returned `archive_failed`. |
| `p45-final-physical.log` | 4 passed on the delivered tree, covering physical capture and rotation, WAL publication and residue, and local aliases. |
| `p45-built-upgrade.log`, `p45-upgrade-baseline.log` | 7 upgrade retests. Two tests passed and eight serving subcases refused at `disk_reserve/startup_margin`. The unchanged baseline reproduced the refusal on the contradictory-log path. |
| `p45-mutants-final.log`, `p45-mutants-extra.log`, `p45-mutants-aliases.log`, `p45-mutant-retained.log`, `p45-mutants-walk.log`, `p45-mutants-boundaries.log`, `p45-mutants-runtime.log` | All 22 registered P45 mutations killed across the runs. The durability mutation was also rerun after the directory walk changed. |
| `p45-anchors-final.log` | 3,251 definitions, 0 invalid anchors. Five earlier anchors were re-bound. |

The baseline replica archive-rotation failure also appears in the integrated run. Deletion preview pagination T153 passed on the baseline comparison and failed on repeated integrated runs. The X12 pre-redaction restore passed on isolated diagnostic reruns of the integrated and baseline sources and failed again in the delivered witness run. The diagnostic overlay added refusal details. The final diagnostic overlay passed both redaction cases in `p45-restore-refusal-diagnostic.log`. The exact delivered source then passed X12 in isolation in `p45-x12-repeat.log`. The suite-only refusal remains unclassified. The checksums for the report, suite changes and retained evidence are in `p45-sha256.txt`.

Evaluated two principal source variants from the disposable tree, the merged baseline and the P45 implementation. The integration logs include intermediate builds of the same design. Evaluated one strict-cut mutant of the baseline and 22 registered single-fault variants of the implementation. The pre-redaction diagnostic also ran one instrumented copy of each principal variant. These account for 27 identified source, diagnostic and mutant variants.

## Changed files

491 net source lines excluding blank lines and comments, 551 net physical source lines. Historical alias resolution was left pending. The descriptor-relative walk and the restore continuation fence account for the increase beyond the initial estimate.

| File | SHA-256 |
| --- | --- |
| `src/upms/archive.py` | `7080f785586c32b5b99e33d6549190439a8148fae6dc48ae76370712887c0c2f` |
| `src/upms/archive_ops.py` | `abef5a805988c851c88589f79e444369ea9fb0b91376c7847179f97be4a523e7` |
| `src/upms/backup.py` | `025754c9e43e9daa2dd6e286e69ac1fec95d797c9c24548a4a42f87e210571ea` |
| `src/upms/backup_work.py` | `e0ac8b62334a136a80776c630112e2857882bad4aa03e79e7ba528d7e557bb14` |
| `src/upms/backup_worker.py` | `241a2d869c35c69f1ed905ddc7dd99fbbd9f66bb610cf0f37eaf40057e8c8c13` |
| `src/upms/daemon.py` | `015056a094c43b4a9a51bc0aa35bc1354994ed874282d159818647670f3d2dca` |
| `src/upms/deletion.py` | `b4180cf378114d57f07b1ed2a74ac19b32bf25fba982e48ab7ee9c6eb2de5fc9` |
| `src/upms/keys.py` | `43394f89f1b3b084951ba2b62eee0e314a8199ffa4ebc8b7931ecc52097e9780` |
| `src/upms/purge.py` | `a05675b725b07df2e56c89d480a01a960ee0658f091397ce22b7cfdbb99f5304` |
| `src/upms/reconcile.py` | `5189b96c2b9a7484446860ba61fc887c22ba8fa285d0fd375b9bd458ef975150` |
| `src/upms/replica_backup.py` | `84074dfeb6e0940cf363471156645eb86e5bc1a25078f4aa439276a42d88b1ef` |
| `src/upms/restore.py` | `aabe6b2f142a60f390da298f5067269fdc3c0b4cbcf0ae7c79e4b53eb7b28e85` |
| `src/upms/restore_command.py` | `8b73647c89b602092b617fba6edb387e13af31660f3bfb2dccd806a66ebed0c2` |
| `tests/review_mutants.py` | `28c3592091295e2305eafbfd816364a843a44417363f7f8d73c54f4956442cdf` |
| `tests/test_archive_ops.py` | `3585c3529c8fe5f5fbfbbfca2d2b152fe2b6f165413fd92627714e056cc25dbe` |
| `tests/test_backup.py` | `027b5c843485a6364ff93853b6f14d303e4d93a34be9481c36752c8f0ac93beb` |
| `tests/test_backup_work.py` | `a70fc40623494cc44c030075541aef3ff54c2df38346653a061caadc1f2a6add` |
| `tests/test_deletion.py` | `4742225d91adcf8d16f86ce9a7e49f81317f6f526fb0a5d61d1c1628b9600cec` |
| `tests/test_keys.py` | `0fd66cef618c5f0cd386c4e975bace3a2161ea0a039b8b399fe0559708ac957c` |
| `tests/test_replica.py` | `32c4e5ec0c7c4c2fc927967ad2a5a07341c8aca412d772d80daa114844322ea3` |
| `tests/test_restore_assembly.py` | `64ade1b3257b943d3c98e360aa81083f39c57a2dd2632b10ca57bab3a1cc4e1a` |
