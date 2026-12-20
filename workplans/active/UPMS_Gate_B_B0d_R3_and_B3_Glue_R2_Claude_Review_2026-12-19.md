# UPMS Gate B: joint review of B-0d r3 and the B-3 glue amendment r2

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. W is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `ac2bc3c`. All subject bytes are uncommitted in W. I edited nothing in W and made no git writes.

## Verdicts

| Part | Verdict |
|---|---|
| B-0d r3 | **PASS with repairs.** The two reopened defects are fixed and tested. Repair F-R-05 (Medium) before ratification. The Low items can be carried. |
| B-3 glue amendment r2 (with staging manifest r2 and report r2) | **NO-PASS.** Not ready for ratification as the B-3 glue amendment. F-R-01 (High) and SC-R-1 block it. The mechanism parts are sound and much improved over r1. |

Findings by severity: 1 High, 4 Medium, 5 Low. One SERIOUS CHALLENGE (SC-R-1). I also give my judgment on Codex's own SERIOUS CHALLENGE under question a.

## SERIOUS CHALLENGE

### SC-R-1 · The no-spill point 3 qualification has no owner stage and no bound

**Route to:** the product owner (the no-spill decision record) and the owner of pilot profile 0.60 (§3.4).

The no-spill decision says, under Effect: "The B-3 glue amendment r2 implements this, with fixture tests for points 1, 2 and 4 and the point 3 qualification at the admitted bound". Point 3 needs a full capture at the profile's admitted §B5.3 instance object-count bound.

Three bound records disagree with that or make it impossible:

- Producer contracts r8 §1.1 puts the full §B5 bound at READER in "B-5b and L3". It says "The pre-launch input does not qualify that larger envelope."
- Successor C2 puts full capture at B-5b (F-capture) and L3. It puts the W26 bounds witness at "B-3/B-5b, L3". Its B-3 row says "prove the profile envelope, per-role blocks/inodes".
- Pilot profile 0.60 §3.4 states only a 64 GiB data-directory allocation. It states no instance byte bound for Gate B admission, no object-count bound and no failure amplification. 0.42 §B5.3 requires "independent admission bounds on instance bytes and instance object count".

So the decision assigns point 3 to a revision that cannot meet it, and no stage can meet it until the profile states the bound. Codex reported the missing bound (report finding 2) but did not raise the stage conflict.

**What is needed.** The owner moves the point 3 qualification to B-5b (F-capture) and L3, in line with r8. The profile owner adds the §B5.3 bounds (bytes, object count, failure amplification) to the profile. Until then the B-3 stage exit (W26 B-3 leg) and B-5b READER are blocked. This challenge does not block B-0d r3.

## Findings

### F-R-01 · High · B-3 r2 still does not bind the enrolled E24 caller, its sinks or its key-free producer

**Where.** `src/upms/upgrade.py:280-345` (`launch` through `subprocess.Popen`, `connect`). `src/upms/upgrade_capture.py:238-295`. `src/upms/gateb_entry.py:318-337` (`reader_handoff` always refuses). `src/upms/gateb_b3_workload.py:67-69` (socket names). Amendment rule 8 and change map row F-2.

**Failure scenario.** Successor C2's row for this amendment says: "Bind the exact attempt-cgroup creation and native creation backend, workload executable, sibling first-access producer, lock callers and namespace, and complete last-use producer." r2 binds the mechanism, the packet and the O/H/S lock selection. But if r2 is ratified and re-staged, B-3 still cannot run F-launch:

- The E24 route still starts the source with `subprocess.Popen` and the legacy argument list. `DraftSupervisor.start_postgres` has no enrolled caller. No caller holds the launch supervisor through capture.
- The socket directories `source-socket` and `verify-socket` sit in verification scratch. They are outside the R13 inventory forms. `gateb_recovery._classify` would hold on them after the first launch.
- `upgrade_capture.py:238-242` loads the log and signing secrets from KMS in the same process just before `server.launch()`. The key-free producer at creation is not bound. Which keys must be absent is not stated.
- The legacy client check that the peer PID is the child (F14, `upgrade.py:343-346`) has no replacement for generated clients. `requirepeer` binds the account only.

This is R1's F-2 ("Ratifying r1 would bind bytes that B-3 cannot use") carried, not closed. Codex reports every item honestly. Honesty does not close the C2 obligation.

**Repair.** Either finish the binding in a B-3 r3: route E24's source and verify starts through `start_postgres` and keep the supervisor through capture; add the socket lifecycle to the R13 sink plan (R13 owner); bind the key-free producer for this caller and name the keys; restore a PID-level check or argue equivalence from the private socket directory and the held exclusion. Or ask the owner to split the amendment into a mechanism part and a caller part, which changes C2's stage graph and needs an owner decision.

### F-R-02 · Medium · No-spill point 1 holds only for packet clients; catalog settings can raise the limit

**Where.** `src/upms/upgrade.py:336-341` (`connect` options lack `temp_file_limit=0`). `src/upms/upgrade_capture.py:246` (snapshot session), `:292-295` and `:104` (`pg_dump` with `source.info.dsn`). `src/upms/gateb_b3_workload.py:86-90`. Tests `test_socket_and_peer_are_derived_without_ambient_host_or_options`, `check_source_workload`.

**Failure scenario.** In PostgreSQL, per-database and per-role settings (`ALTER DATABASE ... SET`, `ALTER ROLE ... SET`) take precedence over command-line values. Only client startup options and later `SET` outrank them. Operator error is inside the §B0.2 fault model. Say an operator once ran `ALTER ROLE <bootstrap> SET temp_file_limit = -1` for tuning. The packet's own clients still get zero, because they send `-c temp_file_limit=0` as a client option. But the E24 snapshot session in `upgrade_capture.py` connects through `upgrade.py`'s `connect`, which sends no such option. Its digest and catalog queries would then spill into the source `base/pgsql_tmp`. A function with a `SET temp_file_limit` clause is a second such path. No test sets a role or database value. No test fails if an actual source path raises the limit. The typed-argument `TypeError` test covers packet arguments only.

**Repair.** Route every source session through the packet's options. At session start and before each phase, read back `temp_file_limit = 0` and an empty `temp_tablespaces`. At source admission, refuse when `pg_db_role_setting` or `pg_proc.proconfig` names either setting. Add a fixture test with `ALTER ROLE` and `ALTER DATABASE` set to `-1`. Add a test that lists the source SQL paths and fails on an unlisted one.

### F-R-03 · Medium · The source packet leaves `work_mem` to instance configuration

**Where.** `src/upms/gateb_b3_workload.py:104-118` and `:87`.

**Failure scenario.** The source command line fixes `temp_file_limit=0` but no memory setting. `work_mem` and `hash_mem_multiplier` then come from the instance's `postgresql.conf`, `postgresql.auto.conf`, or role and database settings. Codex showed that at 64 kB even `pg_dump`'s startup `pg_settings` query needs a temporary file and refuses. So whether a capture is possible depends on bytes in the live data directory, not on the reviewed packet. A point 3 qualification on fixtures would not carry over to the instance. Under option A the memory setting is now the real capacity term.

**Repair.** Fix `work_mem` and `hash_mem_multiplier` on the source command line and in the client options. Choose the value from the point 3 qualification. Bind it in the profile (route to the pilot profile owner) together with its memory cost. Keep parallel workers off for the source, or state their per-worker memory.

### F-R-04 · Medium · The last-use producer is unlikely to get a clean sample on a real host

**Where.** `src/upms/gateb_b3_glue.py:343` (mount namespace), `:345-358` (proc links of service tasks), `:378` and `:386` (whole-host equality). `src/upms/process.py:7-16` (`disable_dumps`).

**Failure scenario.** Two separate ways:

1. `_scan` requires the whole `/proc` PID set and every task tuple of every account to be equal across two full scans. On a normal host any process start or exit anywhere, such as a cron job or shell, makes the sample hold. A process that exits mid-scan raises `OSError`, which also holds. The 10-second close cutoff allows no retry.
2. UPMS service processes call `disable_dumps()` (D4 §9.6), so they are non-dumpable. For a non-dumpable task the kernel makes `fd`, `maps`, `cwd`, `root`, `exe` and `ns` unreadable to an unprivileged process of the same UID. An unprivileged supervisor doing the S-side last use (0.42 §B3.2.4: "The supervisor does this before recording a scratch removal") will always hold while any other service process lives. Root (O) is not affected.

Both fail closed. They are liveness defects, not safety defects. The synthetic proc tree cannot show either one.

**Repair.** Compare only service-UID tasks and the observer between samples. Detect a task whose UIDs change. State which actor reads `/proc` for S effects, and when no other service process may run. Measure both on real `/proc` at B-3. **Reopen trigger:** if B-3 shows that S effects must run while `upmsd` or its workers are alive, raise a SERIOUS CHALLENGE to the 0.42 §B3.2.4 owner.

### F-R-05 · Medium · B-0d r3 neither carries nor amends r2 rule 1

**Where.** `UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` rules 1-4 (it amends rules 2-4 and carries 5-8). Callers that now import `gateb_b0d_lock`: `gateb_entry.py`, `gateb_host.py`, `daemon.py`, `gateb_ledger.py`, `gateb_recovery.py`, `ops-draft/upms-luks.sh`.

**Failure scenario.** Ratified r2 rule 1 says: "No enabled enrolled entry imports this mechanism. Installed units and owner tooling keep their current paths." The joint package makes the installed entries and the owner tool import and select the B-0d lock once the legacy inode is sealed. r3 is silent on rule 1. After ratification the ratified text and the bound code would disagree, and a later reviewer could not tell which governs.

**Repair.** Add an explicit rule 1 amendment to r3. It should say that enrolled entries and the owner tool import the helper but select it only after the exact seal. It should say that the switch, the selector and the inner gate keep every protected path closed. It should say that after the seal, owner actions other than `status`, `authorize` and `activate` stay held.

### F-R-06 · Low · r3 adds B-3 helpers to a B-0d-bound file without naming them

**Where.** `src/upms/gateb_b0d_lock.py:323-368` (`endpoint_key`, `endpoint_matches`, `observe_readiness`, `_ReadinessScope`) and the `verifier` parameter of `acquire`.

**Failure scenario.** These are not needed by the two reopened defects. r3's change map says only that the callers "are in the B-3 report". Someone reading the r3 change map would not learn that the bound B-0d file gained endpoint and readiness surfaces.

**Repair.** List them in r3's change map as B-3-driven additions with their callers.

### F-R-07 · Low · Several guards have no test that fails when they are removed

**Where and evidence.** I ran five single-edit mutants against `tests.test_gateb_b3_glue tests.test_gateb_b0d` (69 tests each):

| Mutant | Guard removed | Result |
|---|---|---|
| MX1 | `cwd_role` check in `launch_inputs` (`gateb_b3_workload.py:96`), no-spill point 2 | survived |
| MX2 | `-C` setting allow-list (`:123`) | survived |
| MX3 | seal recheck in `Acquisition.check` (`gateb_b0d_lock.py:212`) | survived |
| MX4 | actor UID check in `acquire` (`gateb_b0d_lock.py:248`) | survived |
| MX5 | client-option zero in `conninfo` (`gateb_b3_workload.py:90`) | killed |

Also untested: the snapshot format refusal, the `pg_restore` live-role refusal, and that `pg_dump` and `pg_restore` packets carry no absolute path other than the socket host (socket point 1). MX4 cannot be killed while the fixture maps owner and service to one UID. Codex states that limit.

**Repair.** Add negative tests for MX1-MX3 and the packet refusals. Cover MX4 with a cross-UID check at B-3.

### F-R-08 · Low · The new packet drops the legacy maintenance overrides

**Where.** `src/upms/gateb_b3_workload.py:104-118` compared with `src/upms/upgrade.py:57-61` and `:295-298`.

**Failure scenario.** The legacy command line fixes `restore_command`, `archive_cleanup_command`, `recovery_end_command`, `archive_command` and `archive_library` to empty. The new packet keeps only `archive_mode=off`. Today the legacy admission (`require_maintenance_profile`, `require_clean_image_source`) refuses signal files and non-empty values. But it does so by path name, not under the new pins. If a later caller drops that admission, a stray `standby.signal` would make the postmaster run `restore_command` from instance configuration.

**Repair.** Carry the legacy override set into the packet, or bind the admission check under the same pins as part of the caller.

### F-R-09 · Low · Runtime library loading can leave the checked package

**Where.** Amendment rule 3 ("The interpreter, libraries and share files are in the same checked package"). `WorkloadFixture.install_postgres` leaves libc unpatched.

**Failure scenario.** Peer authentication in the server and `requirepeer` in libpq look up account names. The unpatched libc loads NSS modules by the host's `nsswitch.conf` from default paths. This host lists `passwd: files systemd`. The loader also honors `/etc/ld.so.preload`. The test checks static dependencies with `--list` only. These files are root-owned, so this is inside the §B0.3 trust model, but the rule claims more than was shown.

**Repair.** Narrow the rule to static dependencies, or bind the NSS configuration and the absence of a preload file in the host policy. Check `/proc/<pid>/maps` of the fixture postmaster after a peer connection.

### F-R-10 · Low · Service identity is read from directory ownership

**Where.** `src/upms/gateb_b0d_lock.py:78-96` and `:293-296`.

**Failure scenario.** `Namespace.observe` takes the service UID from the owner of `b0d/service` and the group from `b0d`. It does not compare them with a configured account. Locks that S creates get S's primary group. If that group differs from the `b0d` group, the new file fails `_valid`, stays on disk and holds every later acquisition. r3 says production needs an independently verified UID and group, so this is carried, not hidden.

**Repair.** At L-act, compare both with the configured account. Make `b0d/service` setgid, or check the primary group during provisioning.

## Answers to the questions

### a. Codex's SERIOUS CHALLENGE on no-spill scope

**The reading is sound as an interpretation.** §B0.3 trusts supervisor-UID processes not to act against custody, and §B0.1 excludes hostile same-UID interference. A superuser source role is required by 0.4 M1. An engine-level ban would conflict with that, and the owner did not ask for one. So "may not raise it" can be read as a duty on the supervisor and workload code, met by binding and testing the code paths. Two caveats:

- The reading narrows the owner's words. The owner should confirm it at ratification. A D-147 regular decision should not be the last word on what an owner decision means.
- Operator error is inside the fault model (§B0.2). So the reading must also cover settings that operators can leave in the catalog (role, database and function settings). These raise the limit without any workload code issuing `SET`. See F-R-02.

**The code and tests do not meet the reading yet.** Not every source SQL path is listed. The E24 snapshot session and both `pg_dump` calls in `upgrade_capture.py` still run outside the packet. No test fails if an actual path raises the limit. The challenge should stay open until F-R-01 and F-R-02 are repaired.

**`work_mem`.** The source packet does not fix it. It is left to instance configuration or the 4 MiB default. See F-R-03.

### b. The missing §B5.3 bound

It does not by itself block ratifying the B-3 glue amendment's mechanism text, because the amendment binds mechanisms, not stage evidence. It does block the stated owner Effect, which assigns point 3 to B-3 r2 (SC-R-1). The bound is needed:

- first at the **B-3 stage exit**: the W26 B-3 leg and C2's "prove the profile envelope, per-role blocks/inodes";
- then at **B-5b**: the READER full-demand check (r8 §1.1) and the point 3 full-capture qualification (F-capture);
- then at **L3**: the live capture.

r8 and C2 correctly put full demand at B-5b and L3. The owner decision's Effect line needs to be brought into line with them.

### c. Remaining installed glue

| Item | In B-3 amendment scope under C2? |
|---|---|
| Enrolled caller keeping the launch supervisor through capture | **In scope.** C2 row "lock callers" and "workload executable"; F-launch "B-3 uses the E24 launcher at its real boundary". |
| Socket sidecar names outside R13 | **In scope** before re-staging. F-launch names "B-3 sinks". Recovery would hold otherwise. Needs the R13 owner. |
| Writers (decompression, stage, diagnostic, custody) | **Legitimately later.** B-5b (copy writer, sealer, verifier). Stage build is Gate C (W28). B-3 covers W26-W29 only "within actual writer scope". |
| Key-free domain | **In scope for the launch caller.** B-0d r2 rule 2 requires key-free creation. B-0d design: "B-3 and B-5b supply ... no-live-key". Shared with B-5b. |
| Postmaster PID check at the client boundary | **In scope** as part of the workload binding. It is an existing E24 guarantee that the new packet would drop. |
| Genuine READER / IMAGE / START | **Legitimately later.** B-5b (C2 rows B-5b and F-capture). |

**Honesty.** Yes. The amendment says "E24 remains held before READER and before a child or copy can be created through the installed entry." The report says installed launch and positive READER remain held. The code agrees: `reader_handoff` always refuses, and E24 still uses its legacy route behind the closed gates.

### d. Tests per owner-decision point

| Point | Test that fails if the guard is removed | Mutant |
|---|---|---|
| Socket 1 (only socket absolute) | `test_only_socket_paths_are_absolute`, for the server packet only. Client packets are not checked for other absolute paths. | none targeted |
| Socket 2 (derived from pin) | `test_socket_and_peer_are_derived_without_ambient_host_or_options`, `test_linked_socket_directory_refuses` | none targeted |
| Socket 3 (recheck before child) | `test_socket_pin_recheck_after_inputs_refuses_before_create` (mount and directory drift) | M25 killed |
| Socket 4 (`requirepeer`) | Structural assertion in the peer test. The behavioral wrong-account negative runs only in the PostgreSQL fixture. | M26 killed (structural) |
| Socket 5 (no abstract or TCP) | `listen_addresses` and `hostaddr` assertions. The host string format is fixed by derivation. | M27, M29 killed |
| No-spill 1 | Server value: `test_only_socket_paths_are_absolute`. Client value: peer test (my MX5 killed). Typed arguments: `TypeError` test. No actual-path or catalog-setting test (F-R-02). | M28 killed (structural) |
| No-spill 2 | `TMPDIR` asserted. The `cwd_role` check has no test (MX1 survived). | none |
| No-spill 4 | `check_source_workload`: refusal, zero-size log entries, no `pgsql_tmp` files, scratch unchanged. | M28's copy omitted the PostgreSQL tests. The behavioral leg's kill power is unshown. It also cannot tell the server zero from the client zero, since either alone keeps the sort refusing. |

All 28 of Codex's mutants are accounted for. M1-M3 and M5-M30 were killed, and M4 and M10 are obsolete. M26-M29 were killed by structural packet assertions only.

### e. Frozen and committed files

No change found:

- The frozen model `gateb_protocol.py` (`7b1cad41…`), its tests (`5f05ed5e…`), `gateb_lock.py` (`94b25b6b…`) and the B-0d birth source (`190c7257…`) match their bound hashes.
- `git diff HEAD -- workplans/` is empty. No L0 kit file changed. The test-infrastructure files bound by r2 still match.
- `ops-draft/upms-luks.sh` changes only lock selection, a read-only child set and a fixture-only `provision-b0d`. The allocation layout is unchanged.
- A search for home-directory and temporary-directory machine paths across all 23 changed and new files returned nothing.

## B-0d r3 against ratified r2

- **Defect 1 (layout).** `role_path` maps roles to `mnt/upms/instance/<role>` and `mnt/upms/<scratch>`, as the r3 table says. Launch and close use the same map. Pins now record and recheck the mount ID on both the held and the visible descriptor. That goes beyond the defect, but it is justified: pins now sit at mount points, where a bind alias can keep device and inode. Tests cover the changed mount ID and the wrong role.
- **Defect 2 (namespace).** The legacy seal is checked as root:root mode 000. The fixed inodes use root:service-group 0640/0660. Endpoint and instance files use service 0600. Shared opens are read-only, exclusive opens read/write, and a missing fixed inode refuses. Tests cover the common inode, the access modes, a missing inode and the seal group.
- **Beyond the defects.** The per-check seal recheck, the actor UID check and the B-3 helpers. The first two follow from defect 2 but are untested (F-R-07). The helpers need naming (F-R-06). Rule 1 is unaddressed (F-R-05).
- **Hash bindings.** All 25 rows in r3 (18 in the amendment, 7 in the report) match the files. All rows in the B-3 amendment (28), the manifest (7) and the report (27) also match.

## R1 findings

| R1 | Status in r2 |
|---|---|
| F-1 High | **Closed** for the fixture. Write-protected path form, relocatable 16.15, interpreter and transitive libraries checked, M30 killed. The production package stays open, as stated. New residual: F-R-09. |
| F-2 High | **Partly closed, carried.** Locks, procfs producer, cgroup readback, packet and selector consumer are done. The enrolled caller, sinks and key-free producer remain. See F-R-01. |
| F-3 Medium | **Closed.** `start` tests. M11-M13, M20, M23 and M24 killed. |
| F-4 Low | **Closed.** M5-M7 killed. M4 obsolete. |
| F-5 Low | **Closed** by text (rule 2). |
| F-6 Low | **Closed.** M15 and M17 killed. Scope stated with its 0.42 source. Real-host realizability is a new issue (F-R-04). |
| F-7 Low | **Closed.** M18 killed. Reuse maps to `b3_attempt_name_in_use`. Cleanup runs under the barrier. |
| F-8 Low | **Closed** under the protected-path form (rule 3). |
| F-9 Low | **Obsolete.** The memfd form was removed. |
| F-10 Low | **Closed** for the closed leg. The consumer reads the selector. The open leg waits for re-stage. |
| F-11 Low | **Closed.** I reproduced the inventory digest `652d568c…` with `--reproduce-r1`. |
| F-12 Low | **Closed.** Both companion records are hash-bound. |

## Evidence

**Executed by me:**

1. `sha256sum` checks of all 87 hash rows in the five candidate records. All match.
2. `git status`, `git diff` and the hash checks on frozen and bound files. The machine-path search.
3. `PYTHONPATH=src nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b0d`. Ran 69, OK, 3 skipped (the PostgreSQL workload cases need the relocatable build). Its printed workload and native hashes match the rerun log.
4. `python -m tests.gateb_staging --reproduce-r1` into a scratch inventory. Digest `652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748`. Zero real-host probes.
5. Five mutants, MX1-MX5, each on a fresh scratch copy (F-R-07).
6. Code reading of every changed file and the new workload module. Also read: the legacy E24 launch, connect and capture; `process.py`; the B-0d launch and close; authority 0.42 §B0, §B3.2 and §B5; r8 §1.1; C2 §1-§3; pilot profile 0.60 §3.4; witness table r7 W26.

**Reused, not re-run by me:**

- The integrating session's rerun of the broad suite: `R/.dev/logs/b3r2-suite.log` (SHA-256 `0d8693fd841bb9f080bbfa5316d68f359e900139b8cbffa7d255c23887bc5529`). It ran 270 tests in 515 s, OK, at HEAD `ac2bc3c` with the same uncommitted file set. Both PostgreSQL legs printed their expected outcomes: forced sort refused with size-0 entries; `pg_dump` refused at 64 kB and passed at 4 MB. The log has no real-host violation text. Codex reported 269 tests; the log does not record its module list, so I cannot explain the extra test.
- Codex's 28-mutant campaign (`mutation-results.json` `6329ab15…`, driver `260f911a…`). I read the driver and the M12 and M24-M30 signatures.
- Claude's earlier spill-zero probe and Codex's fixture build inventory (`e24-fixture-inventory.json` `0e075dc3…`).

**Missing:**

- Real `/proc` census, real delegated cgroup, cross-UID lock access, privileged boot handoff.
- The real E24 caller.
- Any test of role, database or function settings against the limit.
- Point 3 at any bound.

My sandbox cannot create Unix sockets, so I ran no PostgreSQL case. After F-R-02's test exists, run:
`cd W && PYTHONPATH=src:. UPMS_B3_RELOCATABLE_PG=BUILD_PREFIX UPMS_B3_PATCHELF=PATCHELF_BINARY nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue.WorkloadFixture`

## Bound inputs

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r3_2026-12-19.md` | `ba57ec4dbfc01b6d4401639fa28adb6855e85f8e4c5535d63daa58b59cfc8215` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r2_2026-12-19.md` | `ae3dabe688a0ec8ff5c23e92389e88dc72a8cd5771c1648b243e028b90f46687` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md` | `013504cd5ddc70f0cdebfde6ced69741003055d40ed8452a52c6e479c7872ec2` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md` | `f651a80a6abf48b2439cbb4647f9ad8eb52108edb5951dd244b31c9a355ae2ba` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `3e2f2b1a1a56037657376af10ef34b73b26a096232a10de342c849687fd30194` |
| `src/upms/gateb_b3_workload.py` | `e390a4921d3c0a9d0c229c5c80c13e486c68a7be7ef14c518ad233f555a4ce5e` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_recovery.py` | `9ebf0f96670c83245e870b0e17492bdc393cd3f5e228086533ff8efe2982e50c` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/upgrade.py` | `e4a8fc327959d2be3774aa42db1b24ebd622d137609060c3e74e91bac723b514` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b0d.py` | `c5d4a49eb2b0d272fcbd614405ab241426a322851d390903d575169bf749d450` |
| `tests/test_gateb_b3_glue.py` | `bf368d89a0c5ec6defa59be36ddef0971cac45e6e813205502bf40c996b4c9a5` |
| `src/upms/gateb_protocol.py` (frozen) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/upgrade_capture.py` | `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_R1_Claude_Review_2026-12-19.md` | `c28156c343815df0a6966d9a20807bf3e87a02e9a66133aa05b37644b419bb83` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| Codex run report `R/.dev/runs/s16cb3e/findings.md` (same bytes as report r2) | `f651a80a6abf48b2439cbb4647f9ad8eb52108edb5951dd244b31c9a355ae2ba` |

## Required disclosures

**Material findings.** SC-R-1 and F-R-01 to F-R-10 above. I launched no agents. The tools I ran produced the evidence listed under Evidence.

**Realized results and gate evidence.** I ran and reviewed engineering fixture results that bear on Gate B admission: the 69-test suite, the staging reproduction and five mutants. I also reviewed the reused 270-test rerun and Codex's mutation results. I prepared no gate evidence and recorded no acceptance. There are no scientific results.

Null envelope:

- **Examined:** packet construction, lock namespace, pin and mount checks, the selector consumer, the closed READER handoff, the mutation coverage of the owner-decision points, and the staging reproduction.
- **Not examined:** real procfs, cgroup or cross-UID behavior; any PostgreSQL run of my own; the real E24 caller in operation; capacity at any bound; installed provisioning and boot.

The materiality basis is C2's B-3 rows, 0.42 §B3.2 and §B5, and the two owner decisions.

**Variants.** I evaluated five single-edit mutant variants (MX1-MX5) plus one unmutated baseline run. I chose them before running, one per guard I had found untested by reading the code. The criterion was whether the existing suite fails. There was no selection among them and no held-out data. They are independent of Codex's 28 mutants, which I reused and did not re-run. I made no changes after seeing results.
