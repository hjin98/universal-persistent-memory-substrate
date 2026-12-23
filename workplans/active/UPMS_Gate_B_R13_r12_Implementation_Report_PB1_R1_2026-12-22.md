# UPMS Gate B R13 r12 · PB1 R1 repair

22–23 December 2026 · SSDP 7.2.1 · D4 fixture candidate for Claude recheck

Reviewed PB1 `a7e889b`, export `ad3ebde`. The r12 text matched the owner's SHA-256 `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. I checked all six findings in the [Claude review](UPMS_Gate_B_R13_r12_PB1_Claude_Review_2026-12-22.md) against the export and applied the [PB1 disposition](UPMS_Gate_B_R13_r12_PB1_Review_Disposition_2026-12-22.md). The PB1 socket Serious Challenge is withdrawn. The lock uses PostgreSQL's 1,023-byte pathname limit.

## Repairs and witnesses

| Finding | Repair and evidence |
|---|---|
| F-PB1-01 | The full socket name has a 107-byte cap and the lock has its own 1,023-byte cap. `test_socket_and_lock_path_limits_apply_before_creation_and_connect` reaches creation, server argv, the in-process connect and child-client argv for source, anchor and verifier. Each admits 107 and holds at 108 before the effect. The native attempt ran all three PostgreSQL postmasters and libpq at 107 bytes with 112-byte lock names. |
| F-PB1-02 | The anchor sampler uses the supervisor's tracked postmaster PID and that postmaster's kernel child list. It reads the open descriptors, pins any matching unlinked WAL file with `O_PATH` and charges each device and inode once alongside named WAL. An unreadable live member holds before publishing a charge. `test_anchor_wal_counts_open_deleted_inodes_and_holds_if_unreadable` covers an inheritance duplicate, a child-only deleted file, an unrelated deleted file, a denied and hidden live PID, and a child that exits during the read. The inventory test covers 384/385 inodes, a hard link and unexpected status entry types. |
| F-PB1-03 | The fixture helper runs both initializers again. The trust-walk test receives the named refusal over the helper channel, keeps the launch hold and drains. `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` uses the scope layout and verified selection descriptor. It covers both scratch postmasters, source and scratch clients, connected anchor restores, selection reads, verifier stage creation and stopped control readback. |
| F-PB1-04 | Launch tests cover all seven scope parents, the permitted children and the held spool, diag and invalid verifier names. Endpoint and helper tests cover the child-client listener, returned service UID, temp before connect, at write entry and drain, HBA operands, WAL charge, and selection descriptor changes. The single-edit runs below bind the guards to the controls. |
| F-PB1-05 | T6 is partly met. The physical PREPARE cases in `test_T4_prepare_requires_current_v2_on_the_actual_entry` go through entry. `test_T6_scope_root_charge_is_a_deduction` models the scope fit. PB2 owns the actual per-scope block and inode fit before each writer under §9.4. |
| F-PB1-06 | Both the anchor checkpoint and verifier stage check the socket chain and peer before libpq cancellation. `test_anchor_checkpoint_privilege_error_and_join` and `test_verifier_stage_client_deadline_cancels_pending_create` prove the check order, skipped cancellation on a failed check and the original timeout hold. |

## Initializer observation

The trace followed the source control in `live/pg`, `anchor-init` in `scope-anchor/anchor-data` and `verify-init` in `scope-verifier/<stem>.verify`. Each row below started in its initializer's own data directory. PostgreSQL's only observed directory changes led to that same directory.

| Programs started per initializer | First observed file access |
|---|---|
| Five `/bin/sh` invocations for `postgres -V`, two `--check` calls, `--boot` and `--single` | Each probed `/etc/ld.so.preload` and then opened `/etc/ld.so.cache`. |
| Each of the five corresponding PostgreSQL invocations | The runtime read `/proc/self/exe`, probed the preload file, and opened the fixture package's `libm.so.6` after its library search. Both `--check` calls, `--boot` and `--single` first opened the cluster's `postgresql.conf` for cluster data access. |
| One further `/bin/sh` for `locale -a` | The same preload and cache accesses preceded the failed lookup of `locale` in the empty fixture PATH. No locale executable started. |

The [trace extract](../../scratch/logs/initializer-first-access.log) identifies each execution and its first access. The traced run finished initialization and later exceeded a postmaster readiness deadline. The complete native run used no tracing. The sandbox maps root to its overflow UID, so the native test translates those ownership observations for the three runtime pins while checking their actual bytes, modes, interpreter and file identity. The trace covers file syscalls visible after exec, including runtime loading. This fixture observation lifts no hold.

## Acceptance

| Row | Result |
|---|---|
| T4 | **Partly met.** Fixture entry and PREPARE carry current v2. Installed writer admission and the v2 join remain open. |
| T5 | **Partly met.** Fixture entry traces the pinned reads and quota-status operation. The complete supervisor and installed observation trace remains open. |
| T6 | **Partly met.** Physical PREPARE has fixture controls. The product per-scope writer fit is PB2 work. |
| T10 | **Partly met.** The option (a) and selection-descriptor cases ran. The native fixture exercised selection streaming and connected anchor restore. Installed READER qualification remains open. |
| T11 | **Partly met.** Packet tests and the native attempt cover the named operations. Complete post-birth and installed qualification remain open. |
| T12 | **Met.** The generated fixture routes exercise both boundaries on all three clusters. |
| T13 | **Partly met.** Empty and populated verifier scopes discriminate in the fixture. Fresh installed verifier admission remains held. |

## Tests and single edits

The 46 complete final module runs recorded **1,559 tests, 1,556 passes, 2 skips, 1 expected failure and zero failures or errors**. The B-3, scope and integration modules passed 117, 31 and 49 tests, respectively, with zero skips. The skips were the compat ABI subcase in the egress guard and `test_X31_d_second_kernel_uid_is_refused_before_authentication` in the single-UID namespace. The expected failure is the existing SC-16C8C-01 witness. The required native Unix socket tests ran. Each complete run reported zero real-host probes. [Per-module counts](../../scratch/logs/module-counts.log) · [Test logs](../../scratch/logs/)

Routing needed a canonical scratch path and a test-only config adjustment before its full rerun. A scratch launcher edit also produced a trailing exit 127 for deletion, increment 10b DB, enablement and scope A2. Each of those Python runs had already printed its complete passing summary and fixture sentinel.

The 14 smaller guards each have a wrong-value case.

| Guard | Case |
|---|---|
| Pin mount | Scope pin stamped on a different modeled mount. |
| Pin owner and mode | Stable scope pins present a foreign UID and mode 0750 in separate cases. |
| Owner in pin stamp | UID and GID change separately on the same inode. |
| Intermediate walk | The reopened scratch root has a different modeled mount. |
| Birth folder | A sibling directory and a different modeled mount each substitute for the birth descriptor. |
| Leaf identity | Configuration inode changes between stat and open. |
| Leaf mount | Opened configuration file is on a different modeled mount. |
| HBA link count | An extra hard link reaches the HBA check directly. |
| Second selection prepare | A second call holds before a request goes out. |
| WAL device | A named WAL file reports a different device. |
| WAL mount | WAL and its two status directories each report a different mount. |
| Sampler anchor tag | Anchor data has a different project ID. |
| Required launch pins | A separately opened socket pin substitutes for the required pin. |
| Joined-child tag | The received selection descriptor names the right inode with the wrong project ID. |

All 38 single edits were caught against 14 passing controls with zero skips. The WAL dedup edit caused a typed peak hold at the passing 384-inode hard-link control. Each row of the [mutant matrix](../../scratch/logs/mutant-matrix.log) names its passing control and log with the exact edit and both hashes. [Control run](../../scratch/logs/mutant-controls.log)

The lock-cap-only deletion is equivalent for generated names because the suffix adds five bytes to a socket already capped at 107. The review's seven other redundant or equivalent edits are outside the requested survivor repairs.

## Evidence and handoff

Material findings are the six dispositions above and the fixture issues found during the runs. The socket cap and fixture initializer hold came from the PB1 brief. The native witness needed the scratch child paths, a verified selection descriptor and a scoped descriptor allowlist. The deep checkout required short descriptor paths for real test sockets. The enrolled STUB kept its canonical, unused service endpoint after the legacy lock join correctly rejected an alias. Only the enrolled STUB and disabled-entry cleanup test allow a longer string for that unused endpoint. No agents ran.

I produced and reviewed fixture gate evidence. The envelope covers the files in the manifest, syscall observations for the named fixture initializers, actual fixture PostgreSQL 16.15, owner STUB, modeled storage and mount edges, and the counted tests and single edits. It excludes installed admission, real LUKS and quota enforcement, crash and reboot durability, continuous WAL peak observation, and verifier full-bound qualification. The sampled WAL result has the time resolution of the sampler. A missing initial postmaster child list holds because cluster membership is then unproved.

I ran two product snapshots derived from the PB1 export. The second tightened the live-process read failure after the first WAL trial. I exercised nine successive fixture and runner setups. These covered the first native run, overflow-UID handling, scope allowlist repair, guard and boundary coverage, and the deep-path fixture retries. The last used canonical scratch paths for the routing fixture and a local config allowance for its unused endpoint. A separate traced run observed first access. I selected fixes by the ratified boundaries, the named refusals and reaching the intended fixture entry points. The 38 discarded edits each derive from that final product snapshot.

PB2 owns per-scope writer fit (§9.4), the installed v2 writer-admission join, nonce publisher, recovery and conflict routing, and the remaining §§13–16, A5, A6, A9, T9 and T14 work from the PB1 handoff. The transient peak observer and verifier WAL qualification are open under §5 and T15. The installed initializers, `verify-restore`, spool and diag writers, lines 112–113, installed setup, open, teardown and restore remain held.

## Changed-file SHA-256

| File | PB1 export | PB1 R1 |
|---|---|---|
| `src/upms/archive.py` | `717e699df433d4a8687db6f4d72868e83e74b61b09cf04173653d185d8be170d` | `42e98e4bf1f647e372918832dde32bc064bda132f81224885661e68b4b606414` |
| `src/upms/gateb_b3_capacity.py` | `955a94d827c8f04f2e805ef200556235db987fde613dee346c13eae8649da98a` | `16ca88f843d1098a1dbff147c17547cc639830bcc90cfd1e0616ab9d643f07b8` |
| `src/upms/gateb_b3_helper.py` | `4ffc50214bd198c580dd75ebf6a43ba3f555f86bf2858eba5c10b3e9aae93f2a` | `823e23334a8be6bb1755865221685db2c8b8387a52f36e73d1ce0ced7567bb9a` |
| `src/upms/gateb_b3_workload.py` | `a8e25ba7e19bee575f38a62790bb13ccb72e1401f96a71dbd77525c94b994718` | `d071541cae8696b1d56f72a2efe5b65ec5882fefae653ae39355340726e76508` |
| `tests/test_gateb_b3_glue.py` | `37d05b99b0260b2ac04f0840e6f46d88ed5549c2b2641fe60c05b740feaf574b` | `246c4a9172bd2b91b985dfb6eec77797b65ef88579d38238d2eb1e098873feea` |
| `tests/test_gateb_integration.py` | `67741eb2669e2ffdff124015530728c165281ec70d7d1a053036b67b62ceb87c` | `b29deca9f86f34cf40735f90dfa421fac825a523daed9be55102a2e0173971b6` |
| `tests/test_gateb_routing.py` | `75bc53b667cb4b339ceed89e26be1c29e1efe0a99a8730e02970bcdb025561d6` | `a438e0b029ebacca660e0986a9497fb903528746a518ef7802b7145d34485d94` |
| `tests/test_gateb_scope_a2.py` | `c8bc47242aa1b5d464f558c1465cbd152bd1d3b57e56c00c6707be7e6d3dd5c7` | `40de70984def159f231e2ede9b73f214f821844e2083b4359a4408626dba9ff0` |

All 14 owner-module pins matched. None of the changed files is named by an owner-module pin. [Pin check](../../scratch/logs/owner-pins.log)
