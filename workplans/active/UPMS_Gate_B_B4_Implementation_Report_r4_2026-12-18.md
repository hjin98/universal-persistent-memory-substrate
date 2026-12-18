# UPMS Gate B B-4 routing repairs, revision 4

18 December 2026 · SSDP 7.2.1 · D4 implementation evidence  
Branch `upms-increment-16c-merged` at `ecbe8f5b075b0dfe5a4e57743b17f7d61ca2444f`. Paths in the tables are relative to `R/.dev/wt16m`.

## Findings and evidence

| Review item | Repair and witness |
|---|---|
| F-1 | The enrolled E05/E07/E20 test records the startup acquisitions and still checks borrowed-token identity at use. The legacy lifecycle test also records startup acquisitions. Both require `.cutover` then `.lease`. A scratch C11 with the actual two lines in `daemon.main` swapped failed both tests with the reversed list (2 failures, 15.643 s). The first scratch attempt omitted `tools`, which is needed by the host-checker source symlink. That import failure earns no mutant credit. |
| F-2 | `_gate_b_upgrade` translates endpoint `instance_running` to `unsupported_in_slice/instance_busy`. The two routing contexts check the typed upgrade result. Restore and init still exercise `instance_running`. |
| F-3 | The test launcher installs the repository fixture site before loading test modules. It creates one scratch root per run and checks the persistent sentinel log on exit. `ProcessFixture.child_env` forwards the site directory, which embeds the root location by layout and survives the transfer child's environment stripping. The isolated init and migration CLI children load that same site explicitly. The site supplies the Gate B host paths, the retirement-request home and the checker subprocess's `--root` argument. No production path binding or global `Popen` replacement was needed. |
| FailedStart | The first bound run reproduced the prior failure at `require_no_launch_record`: the fixture lacked its configured data directory and hit `maintenance` before the mock start. Creating the fixture directory allows the intended failed start and stop oracle to run. Its rerun passed with the sentinel active and no real host-root probe recorded. |

The sentinel guards Python stat, lstat, open, access and readlink calls, including descriptor-relative calls through the guarded OS APIs, and Python audited open events. Its isolated child test exercises all three prohibited prefixes with a stripped environment. Twelve requested probes were blocked before I/O, and recorded in a separate disposable negative-control log. The launcher fails for a recorded attempt even if a caller catches the guard's exception. The host checker is an isolated interpreter given its scratch root explicitly. This is evidence at those checked seams, not a syscall tracer for arbitrary native programs.

## Runs

All commands used `nice -n 19 python -m tests` and the repository fixture site, with local Python and `UPMS_PG_BIN` from `R/.dev/env/bin`. The corrected asset runs used `UPMS_TOKENIZER_DIR=R/.dev/downloads/tokdir` and `UPMS_E5_DIR=R/.dev/downloads/multilingual-e5-small-614241f/onnx`, with absolute normalized values at runtime.

| Selection | Result |
|---|---|
| `tests.test_fixture_host tests.test_daemon.FailedStart tests.test_gateb_routing` | 38 passed in 45.849 s, including both C11 controls and the real-host sentinel. |
| `tests.test_upgrade_matrix_db` | 5 passed in 40.097 s with normalized local E5 and tokenizer paths. |
| `tests.test_daemon tests.test_archive_ops tests.test_upgrade_matrix_db tests.test_increment16b.CliAndResources` | 81 executed cases passed in 85.641 s, with four additional E5 class setups rejected for a non-normalized environment path. The separate corrected matrix run above executed those four classes successfully. |
| `tests.test_restore_assembly` | 44 passed in 486.198 s, including both reference-tokenizer cases. |

The earlier aggregate, without the asset variables and with the initial FailedStart fixture, ran 129 tests in 513.500 s with six asset-dependent skips and the known FailedStart failure. The corrected selections above replace that run for exit evidence. No unexpected sentinel entries were recorded in any selection.

## Bound files

The upgrade source hash in this report refers to the B-4-only state, before any B-5a edits.

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B4_R3_Claude_Delta_Review_2026-12-18.md` | `3c5f3ebbee1a1d0083fe2ddea07d4a950041875eab4cfddf4a77d385dbafe6c4` |
| `src/upms/upgrade.py` | `0d2b8afbe7873c4c87a8f0a045c6204da0223bc57f4e26619be9cf0250762ab4` |
| `tests/__main__.py` | `241901877481c01dea3662acafb0e4fcc4aee9fa9ccf5025e9cd788e33d5889a` |
| `tests/fixture_host.py` | `b19fc5297374103f0a5c31b56ea97907310d2e4a9151497e1b36d9be3fcbeca2` |
| `tests/gateb_site/sitecustomize.py` | `df2ffc565c791a8d3e94cdb2157cc69555b9038ea674634779f3c759a7662078` |
| `tests/test_fixture_host.py` | `1534ec4b40401010c178af3b86cf96859eb870b680b005e06fbfd6da6b3a9503` |
| `tests/test_gateb_routing.py` | `a553dd03e4a2e7b5b6ea0ab4b051221cea8d5577a949e7ced380ffddbb9cb58c` |
| `tests/test_daemon.py` | `2d7ad590e190f2c0de2e418ebe6dd4fd8ab1e3cc8e80e35f1ac9048eec8370c8` |
| `tests/test_restore_assembly.py` | `e2251b5cc412c2c32913b49ba5fa193de081c99082ba11646565b662a7e2c328` |
| `tests/test_migration_contract.py` | `90ec496ad04f9fc1accf655db0e74e7cf119b86e044efdb8915aaa270690d3c6` |

## Null envelope

Examined the F-1–F-3 paths, lock order, content-free busy refusal, fixture root propagation and the named real PostgreSQL regression selections. Live enrollment, the installed owner tool, kernel mount and cryptsetup behavior, the protocol suite and uncontrolled process interleavings are outside this evidence. No sub-agents ran.
