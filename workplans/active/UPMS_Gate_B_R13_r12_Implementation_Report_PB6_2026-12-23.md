# UPMS Gate B R13 r12 · Part B round 6

23 December 2026 · SSDP 7.2.1 · Codex D4 fixture evidence. I checked PB5 against ratified r12 §§5, 14, 15 and 17, carried r2 §11, capacity r6 lines 155, 238 and 266, and the owner’s source no-spill decision. The r12 and capacity r6 hashes match the owner’s bindings. The disposition’s corrected reading applies. Part B remains unbound. [R13 ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [PB5 review](UPMS_Gate_B_R13_r12_PB5_Claude_Review_2026-12-23.md) · [PB5 disposition](UPMS_Gate_B_R13_r12_PB5_Review_Disposition_2026-12-23.md)

| Finding | Repair and witness |
|---|---|
| F-PB5-01 | An anchor quota hit gets one row on 107 when a live stop-tail sample or the stopped sample exceeds 384 MiB or 512 inodes. An unattributed hit gets one row on 106–108. The restored `test_T14_wal_attribution_uses_the_full_stopped_limit` checks both samples and the exact-limit control through the real helper and enrolled ledger. |
| F-PB5-02 | The scratch post-stop control check returns its scoped refusal to the holder. The restore caller records in order. `test_T14_stopped_control_refuses_without_displacing_the_first_ledger_row` checks the ledger at refusal, the earlier quota row, and a post-stop mismatch as the first fault. |
| F-PB5-03 | I chose 420 seconds for postmaster exit. The full 2,816 MiB verifier envelope at an assumed 8 MiB/s takes 352 seconds. Add 60 seconds for cancellation, checkpoint setup and sync, then round 412 up. This fixture deadline leaves the existing drain and stopped-control checks in place. R12 §5 sets the through-stop charge and requires positive stopped state. The stage, statement and running checkpoint bounds concern separate operations. The stop test accepts a simulated 11-second exit, fails at the deadline or without drain, and skips the request for an unstarted or proved-stopped cluster. |
| F-PB5-04 | Both classification routes ignore the pinned PostgreSQL 16.15 shared-memory fault `53100`, `could not resize shared memory segment …: No space left on device`. The isolated shim probe captured it. The postmaster reader and verifier SQL tests reject it as a scratch-space signal. See `pb6-pg-shared-memory-confirm.log`. |
| F-PB5-05 | A real PostgreSQL 16.15 sort passed before its limit was lowered. It then returned `53400` with `temporary file size exceeds temp_file_limit (8192kB)`. The log test requires both fields. The enrolled test checks line 108 for anchor, 111 for verifier and an unchanged source ledger. The source is excluded by endpoint identity. |
| F-PB5-06 | The existing extraction test checks that `archive.tar.zst` survives injected `ENOSPC`. After `ENOSPC` or `EDQUOT` in extraction, the decrypted archive and `parts`, including any partial member, remain charged through drain and hold. The next selection refuses while the folder exists. The product owner controls disposition. Cleanup must use an authorized path under the existing gates. |
| F-PB5-07 | All twelve review guards have failing edit runs with passing controls. The native quota negative emits its diagnostic on restore stderr alone. The table below maps the edits. |
| F-PB5-08 | The existing reader now accepts framed `WARNING`. Launch pins `%m [%p] %e `, default verbosity, UTC and C messages, with session checks. The postmaster reader and actual launch-argv tests cover the change. The SQLSTATE disambiguates the temp-limit text. |

**T14 and limits.** The fixture covers the four r2 §11 classes, one row per classifiable attempt, the fence, drain and positive stopped control where available. Later recognized faults are notes on the error. A recorded PostgreSQL disk-full error is always a qualification failure. A mismatch while proving room leaves the qualification failure and a note about the failed proof. SQL diagnostics exclude PL/pgSQL-raised text. Matching function text can still appear in a framed server log or first framed restore diagnostic. A torn last line supplies no evidence. PostgreSQL warns with system text when opening the relation-cache init file fails. Its separate write and close failures emit a generic FATAL without a cause. See `pb6-relcache-source.log`. A log on an otherwise successful route or shutdown has no recording trigger. Initializer and postmaster startup faults lack a product recorder. A lost helper or failed ledger append holds the attempt with a recording note.

T15 still owns real quota, cross-scope isolation, busy-disk qualification and crash durability. Quota hits here are imitated. F-PB2-08 still owes the installed geometry join. F-PB3-06 still owes the model attempt number, pending intent and fault-row reconciliation (`phase_intent_prefix_unproved`), and the READER ledger reserve. Held verifier restore owns its WAL sampling cadence. All r12 §20 holds stay, including installed initializers, `verify-restore`, lines 112–113, scratch control and registration, spool and diag, line 115 co-residence, non-discriminating views, markerless same-boot readiness, installed `setup`, `open`, `teardown` and restore, B1 and READER.

**Removed or replaced.** The ten-second wait, repeated stop requests after proved stop, requests to unstarted clusters, and immediate helper append at the two scratch post-stop checks were replaced. Shared-memory recognition was removed. The first-WAL/stop and later-note test was renamed and extended under the restored attribution name. Its cases remain.

## Runs and edits

Runs used `nice -n 19`, the supplied binaries, Unix sockets and the owner fixture STUB. `pb6-module-list.log` names the modules and scratch path choices. Each native run used a 44,005,910-byte tenant dump and checked 84,000 rows in the control. Two standalone native runs and the full glue run passed on the final code.

| Complete run | Ran | Skipped | Result and log |
|---|---:|---:|---|
| B-3 glue | 145 | 0 | OK · `pb6-final-glue.log` |
| B-3 capacity | 9 | 0 | OK · `pb6-final-capacity.log` |
| Native restore, standalone twice | 1 each | 0 | Both OK · `pb6-final-native-1.log`, `pb6-final-native-2.log` |
| Enrolled integration | 52 | 0 | OK · `pb6-final-integration.log` |
| Mutant controls besides native | 12 | 0 | OK · `pb6-mut-controls.log` |
| Gate B upgrade and routing | 124 | 0 | OK · `pb6-final-routing.log` |
| Upgrade image and source | 62 | 0 | OK · `pb6-final-image-source.log` |
| Migration contract and serving exclusion | 60 | 0 | OK · `pb6-final-migration.log` |
| Layout, nonce, recovery and scope A2 | 97 | 0 | One canonical-path recovery startup error · `pb6-final-scope.log` |
| Recovery with short descriptor alias | 30 | 0 | OK · `pb6-final-recovery-retry.log` |
| Scope table and owner pin scan | 1 | 0 | OK · `pb6-final-scope-scan.log` |
| Canonical-path recovery reproduction | 1 | 0 | One fixture startup error at the 107-byte socket limit · `pb6-recovery-canonical-repro.log` |

The scope group began on the first candidate and finished after the source guard repair. Its only error was the individually reproduced socket-path limit. The final recovery run passed the whole module over the short alias. The separate final O11 scan checked the one scope table and the owner pins on the final files.

| Edits | Control and changed condition |
|---|---|
| x05, x20 | A valid framed error reads. A long-line tail or unrecognized primary stays out. |
| x06, x06b, x07 | Only the first restore frame reads, across split and combined deliveries. The real temp-limit SQL diagnostic reads. PL/pgSQL-raised text stays out. |
| x10, x11 | Full write room gives `write_fault`. Zero available scope blocks or an implicit quota cause changes the class. |
| x12, x13, x17, x34, x35 | A timely drained stop passes. Missing drain, expired stop or a stopped-only WAL crossing supplies the required fault evidence. |
| x15, x19 | Quota first, then a mismatch. A second append attempt or loss of the first reason fails. |
| x31, x18 | A correct address and native restore pass. A wrong address refuses. Restore stderr alone gives a quota signal. |
| wal, order, shm-text, shm-code, temp-code, temp-line | The exact WAL line, deferred append, both shared-memory exclusions, and temporary-limit code and line are checked. |
| never-started, proved-stop, short-stop, warning, temp-role, temp-wire, log-prefix | The remaining stop branches, warning, source exclusion, temporary-limit wire line and launch prefix are checked. |

All 29 final single edits were caught, one outer test per edit and zero skips. The 13 distinct controls are the 12-test run and native restore. Exact edits, hashes and selectors are in `pb6-mut-edits.log`. Each has a `pb6-mut-<id>.log`.

## Material findings, null envelope and variants

I checked all eight findings and launched no agents. The surviving source edit on the first PB6 version exposed an oracle error and a code error. The source endpoint exposes the verifier’s `data_scope`. The final guard uses endpoint identity and its test expects no source row independently. The real-server diagnostics and socket-path findings are above. I found no contradiction in the ratified rules.

I produced and reviewed realized fixture results for T14. I examined fault detection and order, ledger rows, stop proof, WAL attribution, residue, launch pins, native restore and affected regressions. Material findings could change a refusal, row, scope, retained effect or guard. Installed routes, actual authority and key custody, kernel quotas and mounts, crash durability, unrelated acceptance rows and independent acceptance remain outside the evidence.

I inspected PB5 and ran two PB6 product versions. The preliminary 21-test glue run had zero skips and one failed outer test from the stopped-sample double’s keyword. I corrected the double, added both stderr deliveries, and used the restore caller for the order witness. The first candidate caught 28 of 29 edits. The surviving source edit led to the final guard and oracle repair. Every edit was reapplied independently to the final code. The shared-memory probe and recovery test also compared canonical and short socket paths. I selected on exact rows, source exclusion, order, native controls and guard-specific failure. No held-out data applies.

## Changed files

All 14 owner-tool pins match. Each file below lies outside the pins. See `pb6-pin-check.log`.

| File | PB5 SHA-256 | PB6 SHA-256 |
|---|---|---|
| `src/upms/gateb_b3_helper.py` | `eea11e2f1da1191b30f40c1fb8a541ef06970dff504897a271cda8ec2f048aa6` | `2f6a08f11a7d56e99770c10eddbf986aeae8e0077b333608042812cfcf6dd175` |
| `src/upms/gateb_b3_workload.py` | `8725b69ce9418ee0d2104fdd054907febb1f5bb07bcaf301bc13237e7af8ee95` | `88eeeccc28a62c7d15862383855fe3fe6be2a69dd23dbc7344da8f89131b846d` |
| `tests/test_gateb_b3_capacity.py` | `9fcfdc29da4b5f00d5ecd0a77fb942962d6dd1c7f65378732f74a85e58672c46` | `fe0e95615f8cec7a7476a290eb3405b72a2e38d761b042ad0eccbf94d8888c7a` |
| `tests/test_gateb_b3_glue.py` | `9af68d45ed617e8d76b516d040ab0fa08a25dda3451b404833087f7fb098a0be` | `aa644b46c9faf9e15c843f37ca1dcd16e61b7d8b6f6b29801dfff0d131c79823` |
