# UPMS Gate B ratified package, round A: Claude cross-family review

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `0faf18c` (parent `96e6b26`) on `upms-increment-16c-merged`, written by GPT-6.2 Sol (Codex)

**Independence.** Cross-family. I did not write any ratified draft or the round A code. I reconstructed each item from the ratified text, not from the implementation report. The integrating session (also Claude) recorded the ratification; this review is therefore independent of the author but not of the recorder.

**Inputs verified.**
- Ratification record `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`: SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` (matches).
- Capacity r6 `185dffbd…`, findings-r8 errata `392a56ae…`, B-0d r8 `2f904b80…`, owner-tool r4 `737f8518…`, B-3 r8 `fb6338c2…`, staging manifest r8 `79b83798…`, R13 r5 `03a9a8ab…`: all match the record.
- Export S (`R/.dev/wip/i16c/snap-impA`): all 13 files changed by `0faf18c` are byte-identical to the commit (SHA-256 compared per file). Apart from caches and local tool state, S and W have the same tree.

## Verdict

**NO-PASS for the round as delivered, with a short repair path.** The product changes conform to the ratified text, and each new guard is sound. But the change breaks an unchanged regression module that guards PREPARE: 11 tests in `tests/test_gateb_upgrade.py` fail on S and pass on the parent in the same environment (F-RA-01). The report's "affected regression passed all 139" did not include that module. After F-RA-01 is repaired and the full fixture suite is rerun green, I expect PASS with the Low items carried.

## Serious Challenges

None. The ratified text is realizable for round A. The missing mounted-geometry producer is a scheduled round B binding, not a defect in authority (see item 1 below).

## Answers to the review questions

**1. Conformance.**
- *Option (a).* `_OPTION_A_OWNER_DECISION_SHA256` (`src/upms/gateb_recovery.py:140`) equals the record hash. `_classify` (`:143-149`) admits the three names only at `scratch:verify` and only when the constant equals that exact lowercase hash. The test reads the committed record bytes and checks the constant against them. `None`, empty, another valid hex digest and the uppercase digest all refuse. The installed side stays held: `reader_handoff` still ends in `reader_full_demand_unproved` (`src/upms/gateb_entry.py:316-335`), and `start_public_helper` still requires the fixture binding. Installed INVENTORY now classifies the three names, which is what owner §1 D1 asks for. Conforms.
- *PREPARE physical capacity.* For the three scratch roles, PREPARE uses the session pins. These are the mount roots `mounts/<name>`, revalidated by the descriptor session. For the instance, PREPARE opens `mounts/instance` itself, not `pins["custody"]` (`gateb_entry.py:469`). `allocation_availability` (`gateb_host.py:951-965`) requires that descriptor to be the same inode as the visible mount target, on the readiness device and mount ID. Readiness proved that mount ID has root `/`, the bound target and no stacked mount. So the descriptor is the mount root. `physical_availability` (`:968-987`) runs `FS_IOC_FSGETXATTR` on that same descriptor. It refuses a set `FS_XFLAG_PROJINHERIT` or a failed read before `statvfs`. Then it requires `(f_blocks, f_files, f_frsize)` to equal the bound geometry and returns `f_bavail`, `f_favail` and `f_frsize`. The ledger parent gets the same inherit-flag check, with no geometry. The ioctl number `0x801C581F` and the 28-byte `struct fsxattr` are correct for x86-64. The descriptors are not `O_PATH`. Conforms to B-0d r8 §3 line 69 and §5, and errata line 228, for the *reading*. See F-RA-03 for the parts of line 228 that round A does not do.
- *Missing geometry.* No producer sets `CurrentGeneration.mounted_geometry`, so outside fixtures PREPARE always holds with `capacity: mounted geometry unbound` → `prepare_capacity_unproved`. This is the right fail-closed behaviour. B-0d r8 line 69 and owner-tool r4 §1 both say "hold on any mismatch, failed read or unproved root". Owner-tool r4 §1 assigns the geometry binding to the owner tool (formatter geometry, "installed geometry manifest"), which the brief puts in round B. The routing is correct. The consequence must be stated plainly: from this commit, no fixture or installed PREPARE succeeds unless it injects geometry. That is what breaks F-RA-01.

**2. Dump ceiling.** `_validate` (`src/upms/archive.py:1126-1130`) adds the header size of `db/canonical.dump` and `db/tenant.dump` only, and only on the Gate B selection path (`launcher is not None`). It refuses at more than 201,326,592 bytes. The check runs after the tar header is read and before `extractfile` or the destination file is created. So the crossing member is never opened. Tar `size` is the decoded member size; for GNU sparse members Python reports the expanded size, which is conservative. A repeated member name is counted twice and refused anyway. `stream_timeout` (`src/upms/gateb_b3_helper.py:74`) uses the same constant, giving 120 + 24 + 24 × 30 = 864 s per restore, as B-3 r8 lines 176-180 require. The anchor restores read only from the validated selection. Conforms. The refusal carries `part=ordinary_dump_ceiling` but not the observed total (F-RA-06).

**3. Installed `provision-b0d`.** The new first line of `main()` (`ops-draft/upms-luks.sh:1991`) refuses when the build is not `STUB` and the operation is `provision-b0d`. In the installed build the operation is exactly `ARGS[0]`. Before `main()`, the script runs only `ulimit` and `exec python3`. The Python module level holds imports, constants and definitions; I found no module-level call with I/O. So the refusal precedes the core-limit check, `prctl`, the root check, helper loading, the lock and any write. Conforms to B-0d r8 §1 and §5. The witness misses one realistic argument shape (F-RA-02). I read the script only; I did not execute it.

**4. `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`.** This is an environment artefact, not a product defect. In a user namespace that maps only the caller's UID, root-owned files show as UID 65534. In my sandbox `/`, `/usr`, `/usr/bin` and `/usr/bin/dash` all show 65534. `Workload._verify_initializer_file` walks the shell's parent with `trusted_directory(Path("/"), …, 0)`, which requires UID 0. That fails with `LockUnavailable('untrusted lifecycle lock directory')`, which maps to `b3_initializer_shell_unproved`. The shell is the first of the three checked files, so the shell label appears first. I reproduced this directly with the correct dash digest. Codex saw the same refusal on the unchanged predecessor, which also fits. The product behaviour is correct: it refuses when root ownership cannot be proved. The full positive witness needs a run outside a UID-remapping sandbox. The integrating session's 18-module suite on S ran outside that sandbox (`R/.dev/logs/impA-snap-suite.log`, `.DONE` present). It had 663 tests, and every failure was in `tests.test_gateb_upgrade` (F-RA-01). The integrating session reports that this test was not among the failures. That fits the artefact explanation.

**5. Mutants.** 18 fresh single edits (17 planned, plus one added to isolate a case; table below). 16 were killed and 2 survived (F-RA-02, F-RA-04).

**6. Bindings.** The report's table is right (all 11 old and new hashes recomputed; see "Binding changes").

## Findings

**F-RA-01 · High · `tests/test_gateb_upgrade.py:504`, `:601`, `:625`, `:1150`, `:1152`, `:1225`; `src/upms/gateb_entry.py:97`, `:463-486`; `src/upms/gateb_host.py:951-998`.**
*Evidence.* I ran `tests.test_gateb_upgrade` (52 tests) in the same sandbox on S and on the parent tree. Parent: OK. S: `FAILED (failures=5, errors=13)` across 11 tests. The integrating session's 18-module suite on S, run outside the sandbox, failed with exactly the same entries (`FAILED (failures=5, errors=13, skipped=4)`, all in this module). There are two causes.
- (a) The signatures of `_require_prepare_capacity` and `host.require_capacity` changed from a descriptor to an `Availability`. The test seams still pass a descriptor: `AttributeError: 'int' object has no attribute 'block_size'`.
- (b) The routing fixture box supplies no mounted geometry and no inherit-flag reply. So every `UpgradeEntry` PREPARE now holds `prepare_capacity_unproved` before the guard each test targets. For example, `test_E23_prepare_rechecks_identifier_after_planning` expects `stopped_source_unproved` and `test_E23_capacity_path_loss…` expects `target_allocation_unproved`. The other symptoms have the same cause:
- In the kill test, the child exits with the refusal status (96) before it reaches the `ledger-after-rename` kill point. Hence `96 != -9`.
- `schema_unsupported` at `upgrade.py:611` is the same PREPARE refusal after the entry refusal mapping, seen in E25 and in the E23 capacity test.

The affected witnesses are E23 ledger reserve arithmetic, W14c intent renewal, the E23 capacity, identifier, kill and path-loss holds, the PREPARE attestation binding, capture retry and E25 rescind. The product stays fail-closed, but these protected behaviours have lost their regression evidence. The report's 139-test regression omitted this module.
*Repair.*
- Give the routing box the same seams as `test_gateb_integration.simulate_kernel`: inject geometry through `_observe_chain` and answer the inherit-flag ioctl.
- Port the descriptor-based capacity seams to the new `Availability` interface, keeping each test's original assertion.
- Rerun `tests.test_gateb_upgrade` and the full 18-module fixture suite.

**F-RA-02 · Low · `tests/test_gateb_owner.py:244`.**
*Evidence.* The early-refusal witness uses `ARGS = ["provision-b0d"]`. The real installed call is `provision-b0d --owner-user NAME`. Mutant R14 changes the guard to `ARGS[-1:] != ["provision-b0d"]`. That mutant would let the real installed call through, yet it survives.
*Repair.* Add the real shape (`["provision-b0d", "--owner-user", "fixture"]`) to the refusal cases.

**F-RA-03 · Low · report, change-map row "B-0d r8 §§3 and 5, capacity r6 §4 erratum 228".**
*Evidence.* Errata line 228 and B-0d r8 line 69 also require more than round A does:
- the inequality against co-resident incremental worst-case demand plus the untouched allocation reserve;
- charging each directly writing exchange tree at its hard limits;
- the separate project-headroom proof;
- the admission re-read of quota features and preallocation.

Round A's PREPARE still compares only its own file demand with the physical reading. That is a reasonable cut for round A. But the report's round B list names only "quota observation tripwire", not the untouched reserve or the co-resident inequality.
*Repair.* In report r2, mark the row as "physical reading only". List the remaining line-228 obligations as round B items.

**F-RA-04 · Low · `src/upms/gateb_entry.py:478-480`.**
*Evidence.* The external-ledger call passes `growing_predecessor=ledger_predecessor`. Mutant R07 sets it to `None`, and it survives the whole `EnrolledHost` class (25 tests). The `PrepareCapacity` tests check the arithmetic by calling `_require_prepare_capacity` directly, not this call site. This wiring existed before round A, but round A rewrote the line and the report says it "preserves" the charge.
*Repair.* Make the integration PREPARE witness assert the external-ledger demand against the predecessor-inclusive value. Alternatively, have the repaired `test_gateb_upgrade` capacity test check it at the call site.

**F-RA-05 · Low · `src/upms/gateb_entry.py:469`; `src/upms/gateb_host.py:955-964`.**
*Evidence.* B-0d r8 §5 asks for "an instance mount-root pin" with a bound "pin producer and revalidation". Round A instead opens `mounts/instance` inside PREPARE. It proves the descriptor against the readiness mount ID and device at sampling time. For the instance, the `samestat` check compares two opens of the same path, so it adds nothing beyond the mount-ID check. The proof is still sufficient, because the readiness mount ID carries root `/` and no stacking. But the descriptor is not in the descriptor session, and the final `session.revalidate` does not cover it.
*Repair.* Optional. Either add an instance mount-root pin in `_bind` with revalidation, or state in the report why the per-sample proof is equivalent. An ext4 root-inode check (`st_ino == 2`) would make the root proof direct.

**F-RA-06 · Low · `src/upms/archive.py:1129-1130`.**
*Evidence.* The ceiling refusal names the counter (`part=ordinary_dump_ceiling`). It does not carry the ceiling or the observed total. Capacity r6 §6 expects refusal surfaces to show which limit refused and the observation.
*Repair.* Add the ceiling and the observed total, both non-secret, to the refusal fields.

**F-RA-07 · Info · `src/upms/gateb_recovery.py:140-149`.** The guard compares the constant with a duplicated literal. In production that is tautological; the binding to the record bytes lives in the test. This is acceptable as written. A future rebind must change both places.

## Mutant table (fresh, single edit each, on a copy of S)

| ID | File | Edit | Witness run | Result |
|---|---|---|---|---|
| R01 | gateb_host.py | inherit bit `0x200` → `0x100` | host Capacity + 2 PREPARE tests | killed |
| R02 | gateb_host.py | `struct fsxattr` buffer 28 → 4 bytes | same | killed |
| R03 | gateb_host.py | ioctl number → `0x401C5820` (FSSETXATTR) | same | killed |
| R04 | gateb_host.py | geometry check → `True or …` | same | killed |
| R05 | gateb_host.py | visible root path → always `mounts/instance` | same | killed |
| R06 | gateb_host.py | drop allocation-unit equality | same | killed |
| R07 | gateb_entry.py | ledger `growing_predecessor` → `None` | integration `EnrolledHost` (25) | **survived** (F-RA-04) |
| R08 | gateb_entry.py | drop `HostUnknown` from the PREPARE refusal mapping | 2 PREPARE tests | killed |
| R09 | archive.py | `dump_bytes += m.size` → `=` (not cumulative) | selection ceiling test | killed |
| R10 | archive.py | ceiling `>` → `> ceiling + 1` | same | killed |
| R11 | gateb_b3_helper.py | window uses half the ceiling | stream window test | killed |
| R12 | gateb_recovery.py | drop `anchor-socket` from option (a) names | option (a) test | killed |
| R13 | gateb_recovery.py | compare `.lower()` of the constant | same | killed (error on `None`) |
| R13b | gateb_recovery.py | compare `str(…).lower()` | same | killed (uppercase digest admitted) |
| R14 | upms-luks.sh | `ARGS[:1]` → `ARGS[-1:]` | OwnerDispatch | **survived** (F-RA-02) |
| R15 | upms-luks.sh | `ARGS[:1]` → `ARGS[1:2]` | OwnerDispatch | killed |
| R16 | gateb_b3_workload.py | empty-path refusal label → shell label | missing empty-path test | killed |
| R17 | gateb_host.py | block comparison allows one extra fragment | host Capacity + 2 PREPARE tests | killed |

The raw logs, the harness and an index are in `R/.dev/logs/impA-claude-review/` (`index.sha256`). Mutant copies were made in scratch space and deleted.

## Binding changes

The report's table is correct. I recomputed each previous hash from `96e6b26` and found it in the ratified file named. I recomputed each new hash from S and found it equal.

| Path | Ratified row | Old | New |
|---|---|---|---|
| `ops-draft/upms-luks.sh` | B-0d r8 §6, owner-tool r4 inputs | `c6365c3c…` | `7697bcc6…` |
| `src/upms/gateb_entry.py` | B-0d r8 §6, owner-tool r4 inputs | `7a15ecae…` | `591ca6ca…` |
| `src/upms/gateb_host.py` | B-0d r8 §6, owner-tool r4 inputs | `df22e205…` | `95da24d8…` |
| `src/upms/gateb_b3_helper.py` | B-0d r8 §6 as rebound by owner §3; staging manifest r8 | `758bdf4a…` | `9134ecd8…` |
| `src/upms/archive.py` | staging manifest r8 | `ebd83c02…` | `4e9fc45b…` |
| `src/upms/gateb_b3_capacity.py` | staging manifest r8 | `bf9ca0e5…` | `71fa923c…` |
| `src/upms/gateb_recovery.py` | staging manifest r8 | `88b2b615…` | `42b42b43…` |
| `tests/test_gateb_b3_glue.py` | staging manifest r8 | `a1abc66b…` | `a02bdb9b…` |
| `tests/test_gateb_host.py`, `test_gateb_integration.py`, `test_gateb_owner.py` | none (new witness rows) | – | as reported |

`tests/test_gateb_upgrade.py` (`4cc8e45f…`) is not bound by any ratified row. The F-RA-01 repair will change it and should add it as a witness row.

**Rule or bytes?** Nothing here changes a ratified rule. Each change realizes a ratified clause.
- Option (a) binds owner §1 D1.
- The dump ceiling closes the B-3 r8 open item "intake enforcement".
- PREPARE's mount-root reading follows B-0d r8 §5.
- The early refusal follows B-0d r8 §1.

The helper change touches only `stream_timeout`, not the §1 caller rows, so the owner §3 rebind condition holds again. Two things the owner should see in the binding record:
- PREPARE is now held everywhere until round B supplies the mounted-geometry producer.
- `CurrentGeneration` and `ChainObservation` gain a `mounted_geometry` field. The owner-record parser (D-OT-3, round B) must populate it.

## Readiness for an owner binding record

**Not ready.** F-RA-01 must be repaired first, and the full 18-module fixture suite must pass on the repaired snapshot outside a UID-remapping sandbox. That run also settles item 4. Then the eight changed ratified rows plus the new witness rows can be bound. F-RA-02 to F-RA-06 can be repaired in the same pass or carried as Low.

## Evidence executed

All runs used `nice -n 19` and `python -m tests` on copies of S and of the parent, in my sandbox (Unix sockets are blocked there). The fixture sentinel reported zero real-host probes on every run.
- `tests.test_gateb_upgrade`: S failed (5 failures, 13 errors); parent OK (52 tests).
- Baseline witnesses on S: host Capacity, OwnerDispatch, the dump, window, option (a) and empty-path tests, and both PREPARE integration tests all passed.
- The initializer trust walk was reproduced directly (item 4).
- The 18 mutants are in the table above.

I also checked the other PREPARE-touching modules on S: adapter, both classifier modules, l0 kit, ledger, nonce, protocol, routing and migration contract. That run had 246 tests. All 38 errors were in `test_migration_contract`, and each was `OSError: Read-only file system` on a fixed path in the system temporary directory, which is a limit of my sandbox. The other eight modules passed. The integrating session's suite (reused, not rerun by me) shows no failure outside `test_gateb_upgrade`.

## Appendix: edits

The 18 single edits, verbatim, are in `R/.dev/logs/impA-claude-review/mutants.py` (list `M`, plus R13b). No edits were made in W or S, and there were no Git writes.
