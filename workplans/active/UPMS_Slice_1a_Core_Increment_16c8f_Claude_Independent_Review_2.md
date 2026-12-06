# UPMS Slice 1a-core increment 16c-8f, round two: Claude independent review

**Reviewer:** Claude (Opus 5.5, Anthropic family), independent of the author Sol (GPT-6.2, OpenAI family). SSDP 7.2.1. **Candidate:** `96bffcd` on `upms-increment-16c8f`, parent `ac4338f`, which holds the round-one record (NO-PASS at `337bd83`). The change is tests only: `git diff --stat ac4338f HEAD -- src` is empty.

**Verdict: PASS with recorded limits.** All ten round-one findings are repaired or honestly re-dispositioned. The High one, F-16C8F-01, is repaired: BK-7 now reaches the product's real bounded wait and its `transfer.abort()`, through a clock the product reads. Each of the 16 executed mutants dies on the assertion its claim names. The new log records the assertion line, and I checked each line against the test text. No finding below blocks. The limits are listed as R2-01 to R2-08.

## Inputs (SHA-256)

| Input | SHA-256 |
| --- | --- |
| `git diff ac4338f 96bffcd` (text) | `78eae914ebb432bbe18f2f4dbe98fa2627043952abd641d9304006d925462b79` |
| `tests/test_increment16c8f_db.py` @96bffcd | `202df20897be84d6edd08192c2198cf78923663854f40ee3fde72db9819b297b` |
| `tests/test_increment16c8e_db.py` @96bffcd | `7e5a285790104aa830e2b9de2bfb4effbe64f8785fabfc8b0091a7e3bf3c36a5` |
| `tests/review_mutants.py` @96bffcd | `bf57584d34fba31d3dcd76e01abef724017b3e8306149d38481748ecb8da07a6` |
| `tests/key_cache_build.py` @96bffcd | `251fb23dc3b47d0ea5588a7be57c66de4376b175304d51d0f2d2cbd60a6e74e7` |
| `src/upms/archive_ops.py` / `capture.py` / `credentials.py` / `backup.py` @96bffcd (unchanged) | `c76f77811ada9ca1536daadc545c93a4e33fdc13485e3fee05e1113ffa370237` / `f9fbb9dfa7eab543959039834d41093b6767f8ba01216d15992fbc99cb050fbf` / `0814d46a4570ef640cf7769a7e02503f92d67860c8fe7a37ea623c2abd980f53` / `dc28c7c290bbf30b9e4a596d6fe91c52568ed7450ba066b253cd7cce1500041e` |
| D4 0.77 / Evidence 1.79 / Workplan Candidate 4 | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` / `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` / `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| Brief `.dev/runs/s16c8f2/brief.md` | `74265d46ccf7dd3d0225c2fe5065c2f524b3a7d709b17332dc674fd45a9cadd5` |
| Report `.dev/runs/s16c8f2/report.md` | `e7150743f192944d93848cf67efca593ee18029498046ef2490e63be07065518` |
| Report `.dev/wt8f/.dev/wip/s8f/r2-REPORT.md` | `feef363dec6cd7a6cce131f53d9c8d1dec4818ed5d501872c4d896351cee87fb` |
| `r2-final-mutants.log` / `r2-final-controls.log` / `r2-mutants.py` | `bf00c899f8c27e2552736705ca7c5a28a38d40b75a6c4edf9ab97cd55238ee0a` / `cc7735b48d1e91bbf62443247d6cb75d947846eaa80cf625b52b96a00a2e4043` / `ecc6e64caefc876c5c652b88c8c027322d1bad57351b5cec0618008f4d52c4ec` |
| `r2-bk1-capture-stop.log` / `r2-bk1-bulk-stop.log` | `ecb01fd80e16dd79b7d9109a8a1df91521f53d325e17284a1b7d55132eba905d` / `492b8e4c7b217c565d385e78a67f42538ca70760a871924b289e630a73bd9d31` |
| Round-one record (this directory) | `d6e962fce3c965558dbfcb9c05737c5954c9b65b197a9e4e862a0fc98b2e6aa1` |
| Integrator `.dev/runs/m8f2/tests.test_increment16c8e_db.log` | `4adc6b71e1ee4e70f731de8044611142963c64c379f3fa008cdfeafabf910f34` |
| Reviewer runs `.dev/logs/r16c8f2/bk1-compact-tcp.log` / `bk1-mutant-tcp.log` | `29829ce2dbeafb1ecedf7e242bb65bb4c968571ebf9383ec3dec63d752493a74` / `b4ad5e0113694a965003e3037b106a3ba44af61acd6e64e1e34ede031de28a9b` |

**Binding.** The digests that `r2-final-controls.log` and `r2-final-mutants.log` print for the three changed test files and for `key_cache_build.py` equal the blobs at `96bffcd`. `.dev/rev8f2` holds the same three test files. Sol's final controls: 25 tests, OK, 1 skipped (X31(d)), 312.386 s. Integrator: `tests.test_increment16c8e_db` Ran 8 OK. The 8f module was still running when this was written and is not used here.

**Reviewer execution, over TCP in `.dev/rev8f2`, niced, one process.**
- BK-1 compact passed: 24 F-ENV events, 12,288 bytes, 5.9 s.
- `c16c8f_r2_bk1_archive_load_drops_tags` was killed at `test_increment16c8f_db.py:1375 (check_cut)`. The variant digest `eef90bca…` equals Sol's.
- Everything else needs Unix sockets and was read only.

## Round-one findings

| Finding | Repair | Judgment |
| --- | --- | --- |
| F-01 High, BK-7 | The real backup-worker process is `SIGSTOP`ped and never released. The fixture's clock is installed as `archive_ops.monotonic`, the function line 415 reads to size `finished.wait`. On the waiter thread's second read it advances 120 s after captures. The test requires exit within 12 s and the worker dead (`/proc/<pid>/stat` start time). | **Repaired.** The wait and the post-wait `abort()` are the only exits. `bk7_wait_unbounded` (8f:967) and `bk7_skip_transfer_abort` (8f:969) both die. Limit: the fixture counts clock reads on the waiter thread (R2-07). |
| F-02 Medium, BK-2 | The test is renamed to "held upload". Sol adds a unit test of `RcloneTarget._rc` passing `timeout=3600` to `copyto`, with `subprocess.run` mocked. | **Honestly relabelled. BK-2's stated stall is still not witnessed.** See R2-01. |
| F-03 Medium, BK-11(d) | A probe inside the restored `upmsd`, run before `serve_forever` and after the renames, scans `os.environb` for raw, hex and base64 encodings of the server key and every current credential. It emits only clean or leak. | **Repaired for the daemon's own environment.** `bk11_key_in_running_environment` dies at 8e:317. See R2-06 for the remainder. |
| F-04 Medium, BK-3(viii) | `expand` must now name `rid` and the interval: `bk3_expand_unnamed_gap` dies at 8e:173. The owner question is recorded. | **Repaired.** The owner question is mis-framed and one added step is a tautology (R2-02). |
| F-05 Medium, T04 | On the instance restored from the pre-redaction cut: purge is driven, the real worker rebuilds A (published ranges are exactly the companion), `expand` refuses the original and the derived rendering, and search for the removed text and the rendering needle returns neither. | **Repaired.** `t04_a_catalogues_purged_ranges` dies at 8f:693. |
| F-06 Low, Q4-1(c) | Sol traced the product: `op_set_session_grant` runs under `_operation_lock`, which is held by the pending append, and start-up resolves pending entries before accepting connections. No product path exists. Sent to the owner. | **Accepted.** I confirm the serialization by reading `logged.py` and `authz.grant_selection`. |
| F-07 Low, Q4-2 | The purge is driven to `purged_live`/complete. The live `wrapped_key` is empty. Three later archives are validated and do not hold the unit key. The oldest is then restored in a clone. | **Repaired.** The post-load row now has to come from the archive. `q42_live_wrapper_retained` dies at 8f:769. Sol's reading on ordering (no terminal `destroyed` while the oldest copy is retained) agrees with Evidence Q4-2 "after they leave". |
| F-08 Low, mutant log and ENC-1(l) | The runner prints `assertion=<file>:<line> (<method>)`. The byte scan now runs before the schema check. The new mutant hides key hex inside `key_id`. | **Repaired.** `enc1_value_contains_key` dies at 8f:431, the byte scan. I checked all 16 recorded lines against the test text, and each is the claimed assertion. |
| F-09 Low, X31(d) | A real test with `setpriv`, a valid credential greeting, and the `refused_peer` trace. It skips with a named reason. | **Repaired as an artifact.** The mutant is registered but cannot run here (R2-05). |
| F-10 Low, BK-7 scans | Recursive scan of the remote, the data directory and the local archive target, plus export and logs. | **Repaired.** `bk7_private_config_in_data` dies at 8f:987. |

## New rows

**BK-1 compact.** The round trip reuses the reviewed 16c-6c BK-1 V2 trajectory and its real owners: archive, wipe, restore with the kit, and post-cut correction, redaction, deletion, purge and rotation. A synthetic F-ENV cut is seeded by bulk `COPY` through `committer.internal`, with sealed payloads and wrapped keys. F-TAG goes through real capture, note and restriction-tag owners. The restore removes the object store and the KMS, and checks count, bytes and tags at the real `restore.after_load` checkpoint and after replay. The mutant dies before replay, and I reproduced that over TCP. The scope statement is honest: the full 100,000-event, 10 GiB run is **open in 16c**, and the stop logs show it never reached archive creation. See R2-03 and R2-04.

**ENC-1 remainder.**
- **Physical copies.** The test rotates the index key so versions {1, 2} are live, checks that standby and primary agree, and checks the logical cut. It decrypts the physical `keys.age` sidecar and requires every wrapped key that existed before the cut. It scans base pages for them. It requires every WAL file holding a wrapped key to appear in `backup_inventory`. These are real owners. `enc1_physical_key_sidecar_omits_versions` dies at 8f:550. Limit: the comparison only runs from inventory to copies (R2-08).
- **Live-worker sequence (E1, E2, A).** One fixture clock, read by the daemon's `KeyCache(clock=)` and the worker's `Worker(clock=)`, drives the sequence: use at 0, reuse at 30, refusal at 61, KMS denial on refresh (`LocalKeyStore.unwrap` patched to raise), renewal with a later deadline once allowed, then publication held across a `set_permissions` barrier. The worker must be refused on both re-lease and publication (`e1_barrier`, exit 86), and no lease may survive the stage. `enc1_refresh_uses_stale_cache` (8f:382) and `enc1_worker_publishes_across_barrier` (8f:395) die. The scope statement is honest: hub keys are daemon-owned (daemon barrier removal is covered by 16c-7), and KMS-provider behaviour is out of scope. See R2-08.

## Findings (round two)

### F-16C8F-R2-01 (Medium, recorded limit): BK-2's ten-minute stall is still not witnessed, and the copy-timeout test is a different property

Evidence BK-2: "Stall an upload for 10 min while capturing at 1 event/s" → "During the stalled upload, captures are acknowledged within their latency target."
- The new test checks that `copyto` is given a 3,600 s subprocess bound, with `subprocess.run` mocked. That is a unit property of the transfer owner. A 3,600 s bound cannot fire inside a 10-minute stall, so it neither witnesses nor bounds BK-2's outcome.
- The held-upload test runs 600 back-to-back captures in seconds of wall time with `_maintenance` disabled. The scheduled archive tick, purge and other maintenance that would run during a real ten-minute stall are absent.
- Sol's report states the cadence and duration limits honestly.

**Disposition.** BK-2's stall branch is partial, not closed. **Repair.** Run one real-time 10-minute integration branch with maintenance enabled, captures at 1/s, and the upload held at the transfer boundary. Or ask the owner to accept "held upload with maintenance running" as the realization.

### F-16C8F-R2-02 (Low): F-04's owner question is mis-framed, and the preserved volume log is never used

D4 §14.4 step 2 ("A log restored from a copy of the volume is not a witness ... If nothing proves it, the instance stays closed ... `restore_unproven`") and Evidence (viii) ("unproven") **agree**. There is no D4-versus-evidence conflict.

The actual question is narrower. The command refuses a log-only data directory at cutover (`live_instance_unreadable`), a gate D4 does not define, so (viii)'s "unproven" outcome is reachable only after the operator clears the directory. Is that refusal an acceptable realization of (viii)? A related point: a whole-volume rollback (log and `pg/` together) would be taken as "in place" and could prove. D4 explicitly accepts that under the trusted-operator boundary, so (viii) should be read as not covering it.

Separately, the new `preserved` copy outside the data directory is only asserted to equal itself (8e:144). The command never sees it, so that step proves nothing.

**Repair.** Reword the owner question as above. Drop or use the preserved copy.

### F-16C8F-R2-03 (Medium, route to performance owner): capture's quota check sums the whole scope on every write

Sol abandoned per-record F-ENV seeding: 3,741 objects in 400 s. The stated reason is that "the capture owner sums the entire scope quota on a write". `capture._quota` (`capture.py` 178–192) runs `sum(e.payload_bytes)` over every event of the scope, plus the coordination, key-registry and stage reservations, on every capture. That is O(scope) per write and O(n²) to fill F-ENV's 100,000 events.

This is a product scaling observation bearing on capture latency at F-ENV size (I-5, W-27/N-27 qualification at 20, profile P-10). Sol reported it only as a fixture reason, and nobody has measured it. I have not either.

**Route** to the D4 resources/performance owner (§16) for measurement at F-ENV size. Persist it with the 16c records so increment 20 does not rediscover it.

### F-16C8F-R2-04 (Low): BK-1's seed bypasses the capture owner, and the full-size run is not planned

The seeded cut inserts `record`, `event`, `span` and `key_inventory` rows by `COPY`, one `und` span per payload. It writes no idempotency rows, processing records or analysis. The round trip still covers dump and load fidelity for those rows. But "the database part equals the dump at the cut record for record" is checked by count and bytes here, not row by row.

The bulk path itself published about 20 objects/s (20,000 in 1,029 s), which puts a full-size run over an hour on this host.

**Repair.** Plan BK-1 full size as a long integration run. Add a row-level digest comparison at `after_load` for the seeded tables.

### F-16C8F-R2-05 (Low): X31(d) needs CAP_SETUID, so "integration can run it" needs a privileged runner

`setpriv --reuid` needs CAP_SETUID. An unprivileged integrator outside the sandbox will also skip. The row stays open in 16c (workplan §4.1 gives no exception) until it runs on a host where the runner can switch UID, for example a root container. The mutant has never executed.

### F-16C8F-R2-06 (Low): BK-11 environment witness, remainder

- The probe is a single snapshot before serving.
- Children's environments are covered by reading the code, not by a test: `backup_worker.start`, rclone and `pg_*` are given explicit PATH-only dictionaries (`backup_worker.py` 107 and 170, `backup.py` 307 and 952–1004).
- 16c-8b's `daemon launch environment` scan (`test_increment16c8b_db.py:2778`) still carries the misleading label.

**Repair.** Relabel the 8b scan as "fixture launch environment" in the next 8b-touching change. Optionally add a child-exec shim.

### F-16C8F-R2-07 (Low): BK-7 fixture depends on the number of clock reads

The fixture blocks inside the second `archive_ops.monotonic()` call on the waiter thread. If the product adds another read on that thread before line 415, the test will stall or advance at the wrong point. It would fail loudly, not pass falsely. This is acceptable, but should be noted in the test's comment.

### F-16C8F-R2-08 (Low): ENC-1 remainder scope

- **(g)** checks that inventory entries are found in their copies. It does not check the converse: that every key version referenced by stores (`segment.key_version`, hub lines) is in the inventory.
- **(i)**'s worker sequence uses an **authorization** barrier (`set_permissions`). The evidence names "a barrier on a unit of their scope", meaning a correction, deletion or redaction (compare X31(a)). It also has no shutdown step.

Record ENC-1 as partial for these branches, or add a unit-barrier variant and the converse enumeration.

## Null envelope

- **Examined:** the full round-two diff. All 16 executed mutant definitions against anchors, intent and recorded assertion lines. The product paths each claim uses: archive shutdown, the transfer subprocess, the credential start-up, key cache and lease, grant serialization, capture quota, restore cutover, and D4 §14.4 step 2.
- **Executed:** BK-1 compact and its mutant over TCP.
- **Not examined:** socket-test execution by me, the integrator's 8f run, the full-size BK-1, the 16c-8d branch, and the rest of the suite.
- **Inferred by reading:** the R2-03 cost is inferred from the SQL, and the 9/s figure is Sol's measurement.
