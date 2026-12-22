# UPMS Gate B · Repairs A1 R2 and layout L2 · Review by Claude

22 December 2026 · SSDP 7.2.1 · D4 implementation review of commit `a8d00bd` against `4b9ca08`

A Claude agent (Opus 5.6, `claude-opus-5-6`) wrote this record. Codex wrote the code, so the review crosses model families for the code. Claude agents drafted disposition r7, Erratum 1 and the layout text, and wrote the findings that this round repairs. Nothing here is an independent opinion of those.

## Verdicts, for fixture binding

| Subject | Verdict |
|---|---|
| **A1 R2** | **PASS.** F-A1R1-01 to -04 are repaired in full. |
| **L2** | **PASS.** F-L1c-01 to -04 are repaired in full. |

- **Before binding:** nothing has to be repaired.
- **Can wait:** F-R2L2-01 to -04. F-R2L2-01 must be repaired before any installed `teardown` is permitted. I recommend taking it in the next round, because the repair is one check.
- **Installed holds:** none is weakened.
- **The report's SERIOUS CHALLENGE:** the facts are right. It is not a contradiction in ratified text. It is a code defect in teardown that can be repaired inside that text (F-R2L2-01).

## 1. Findings

### F-R2L2-01 · Medium, older than this round · Teardown deletes good backings before it meets one it cannot prove

**Where:** `ops-draft/upms-luks.sh`, `check_setup_layout` 2510–2513 and the teardown loop from 2632.

**Case, run on the fixture for all four names.** `setup` is killed at `backing-created-<name>`. The named file exists, and its identity is not recorded.
- `check_setup_layout` skips a name with no recorded identity. It looks for a mapper and a mount, not for the file.
- Teardown therefore writes its latch and deletes the earlier backings. Then it stops at `backing identity differs: <name>`.
- Before that teardown the state could be recovered after a reboot. After it, it cannot (section 2).

**Smallest repair:** in the branch for a name with no recorded identity, refuse if the backing file exists:

```python
require(not os.path.lexists(self.backing(name)),
        f"held: backing without a recorded identity: {name}")
```

**Trial, in a private copy.** Teardown then refused before the latch for all four names, and every file survived. After the one file was removed by hand, teardown finished. The 15 teardown tests of the owner and A2 modules passed. This is a trial, not final code. It needs its own test at the four cuts, on the first run and on a retry.

### F-R2L2-02 · Low · No selected test notices when three guards of the socket check are weakened

The delivered code is right in each case. I ran P1 and P3 against the endpoint tests I selected, not against the whole integration module.

| Edit in `src/upms/gateb_entry.py` | Tests that still pass | What I ran to check the delivered code |
|---|---|---|
| P1: the device comparison (441–445) covers only the `instance` slot | The selected endpoint tests, 7 of 7 | The alias test, changed to use the `verify` device. Delivered code: refused, no lock file. With P1: the policy incident was recorded, so the endpoint locks were taken on the scratch device. |
| P3: the device of the socket itself is read, not of its parent (444) | The same 7 | The alias test with a socket name that links outside. Delivered code: refused. With P3: the endpoint locks were attempted. |
| P4: the check also runs on a host that is not enrolled (1021) | The same 7, and all 67 routing tests | A probe on an unenrolled host with the socket parent on the instance slot. Delivered code: admitted, as disposition r7 E-1 keeps today's result there. With P4: refused. |

**Smallest repair:** run the alias test for one scratch device and with an outward socket link. Add one start on an unenrolled host with the socket parent on the instance slot.

### F-R2L2-03 · Low, report · Two changed refusal orders are not listed

- **`enroll` and `--reconcile-gate-b` for an unmanaged instance on an enrolled host.** They answered `no_owner_authorization`. With a misplaced socket parent they now answer `target_allocation_unproved`. I ran both, with the socket outside as control. The report lists upgrade, abandon and direct restore for this case, not these two.
- **The owner tool.** A bad scratch slot now wins over backing allocation, preallocation, key and instance-slot refusals. The report describes the new check but not this order.

Neither conflicts with a ratified order or a bound test. **Repair:** add both to the binding record.

### F-R2L2-04 · Low · One rule is written twice

`require_external_socket_parent` (436–447) and `_Entry.require_external_endpoints` (818–832) both build the slot table and compare devices. A later change to one can miss the other. **Repair, when either is next touched:** one helper that takes the targets and, optionally, the known devices.

## 2. The SERIOUS CHALLENGE

**Facts, confirmed by running.** All four rows of the report's table are right. In each cut the file is empty (size 0, no blocks), has mode 0600 and one link, and the saved state names it as `allocating`.

**Is ratified text contradictory? No.**
- 0.42 §B7.5 admits teardown only on positive proof, with device and inode anchors rechecked before each path-based operation. For this file there is no anchor, so refusing is what the text asks.
- The text does not promise that the tool can finish every interrupted setup. The `setup` side of the same cut is already a reviewed and tested hold: `unadmitted backing after allocation intent`.
- What is wrong is the order. The tool finds the missing proof only after it has consumed other backings. That is D4 code, and F-R2L2-01 repairs it.

**What the report leaves out: the way out today.** It says there is no authorized automatic completion, which is right. It does not say that an administrator can leave this state by hand.

| State, each run on the fixture | Remove the one named file by hand, then |
|---|---|
| Killed setup, no teardown yet, same boot | `setup` finishes, and `teardown` finishes |
| The same, after a reboot | `setup` finishes. `teardown` refuses, because it needs the setup boot. |
| Teardown already latched, same boot | `teardown` finishes, and a new `setup` works |
| Teardown already latched, after a reboot | **Neither works.** `teardown` refuses `held: later-boot teardown` and `setup` refuses `B-0d: resumed teardown`. |

- For the last row the only way out is to remove the owner state, manifest, serials, key and backings by hand. An earlier review records the same exit for another never-enrolled hold (`UPMS_Gate_B_B0b_R2_Claude_Delta_Review_2026-12-18.md`). No enrolled data is involved.
- Before removing the file, the administrator should check that its name equals `allocating` in the owner state, that no identity is recorded for it, and that it is an empty root-owned file. This procedure is my proposal. It is not ratified, and the owner should confirm it.
- On a real host this version cannot reach the state. Installed `setup` stops at the formatter binding before it allocates anything (`pin_formatter`, 1032).

**Smallest correct answer:** the pre-latch refusal of F-R2L2-01, plus the manual exit written into the operator procedure. Letting the tool delete the file by itself would change what §B7.5 accepts as proof. That belongs to the owner of 0.42, and I see no need for it. Recording the identity before the name becomes visible is possible later, but it adds a new crash cut (identity saved, name absent) that `setup` and `teardown` would both have to handle.

## 3. Answers

**1. Does each repair do what its finding asks?** Yes.

| Finding | Repair, as checked |
|---|---|
| F-A1R1-01 | The shared fixture lowers both core limits for command children. My shell had hard limit unlimited, which is the failing condition, and the whole owner module passed. |
| F-A1R1-02 | All absent scratch slots are checked before the first backing. The two later checks remain, as r7 D-0d requires. |
| F-A1R1-03 | N5 to N9 have tests. I read them, and they cover what the finding named. |
| F-A1R1-04 | The hold has its own reason, and the report names the commands. |
| F-L1c-01, -02 | Device check added, and the check sits in one place after classification. |
| F-L1c-03 | Scratch slots, the unmanaged start and the inventory rows are covered. `instance_layout.py` is unchanged. |
| F-L1c-04 | Corrected. The committed recheck has the hash that the report gives. |

**2. Socket parent.** Every caller that takes endpoint locks is covered before a lock file is made:

| Caller | Covered by |
|---|---|
| Service start | `endpoint_route`, before `.cutover` |
| `upgrade`, `enroll`, abandon, reconcile | `endpoint_route` in `_gate_b_upgrade` |
| `admit_direct`: init, restore job, restore | `endpoint_route` |
| `_restore_work`, both `.cutover` locks | The `admit_direct` around them |
| `restore_lease`, fallback | Its own `endpoint_route` |
| The blocking lease after a live stop (`restore_command.py` 766) | The `admit_direct` around it |

- **Lawful configuration refused:** I found none. A socket parent in an allocation is never lawful under layout r5 §4.6.
- **Unlawful one passed:** I found none in reach. By reading, if the mapper's name in `/dev/mapper` is gone and its slot is unmounted while a second mount of the device remains, the device is not seen. That needs outside action by root.
- **Not enrolled:** the new check is not run. One thing changes: the fallback restore lease now classifies its paths once more (3 calls became 4 in my probe) and, where a lifecycle lock exists, takes it shared a second time inside the outer hold. By reading, this can only add a refusal the outer check would also give.
- **Orders:** see F-R2L2-03. Classification and the enablement switch still come first.

**3. The early slot check.** The condition is right.

| State | What happens |
|---|---|
| First `setup`, or backings incomplete | Nothing is observed yet, and no scratch can be mounted, because all backings come first. All three slots are checked. |
| Reboot `open` | All are absent, so all are checked, before the boot row changes. |
| Same-boot retry | Mounted roles are skipped and absent ones are checked. Incomplete or ambiguous ones have already refused. |
| Ready in this boot | Adoption returns earlier, so the check is not reached. |

**4. The challenge:** section 2.

**5. Do the tests discriminate?** For the owner tool, yes. All five of my edits that weaken or move the early check are caught. For the socket check, three edits are not (F-R2L2-02).

**6. The report's claims.** Right, with the gaps in F-R2L2-03 and section 2.
- The module table has 55 rows and adds up to 1924 tests, 8 skips and 1 expected failure. All 14 pins match. All delivered file hashes match.
- The list of commands stopped by the renamed hold is right by reading. Installed `setup` and `open` stop earlier, at the formatter binding. `authorize` and `activate` stop at the A5 binding. An otherwise eligible `teardown` stops at the new reason. The other five commands named do not call the guard.
- I did not repeat its mutant runs or the modules that I do not list below.

**7. Needless code.** None apart from F-R2L2-04. The rename to `_mounted_devices` fits its wider use. `endpoint_route` replaces two separate checks.

## 4. Edits I ran

One edit each, in small private copies. "Survived" means that all selected tests passed.

| Edit | Tests | Result |
|---|---:|---|
| Control, owner selection | 11 | Passed |
| O1: skip the early check when nothing was observed | 11 | Killed |
| O2: early check in `setup` only | 11 | Killed |
| O3: early check in `open` only | 11 | Killed |
| O4: early check for `verify` only | 11 | Killed |
| O5: installed hold before the lock check | 11 | Survived. Both orders refuse, so only the reason differs. |
| O6: early check after backing allocation | 11 | Killed |
| Control, socket selection | 7 | Passed |
| P1: device rule for `instance` only | 7 | **Survived** |
| P2: managed instance not checked | 7 | Killed |
| P3: device of the socket, not its parent | 7 | **Survived** |
| P4: check also when not enrolled | 7, then 67 | **Survived** both |
| P5: check before classification | 7, then 67 | Survived the 7, killed by the routing module |
| P6: extra paths dropped from the route | 7, then 67 | Survived the 7, killed by the routing module |
| Control, layout module | 7 | Passed |
| L1: hard link on `pg.log` | 7 | Killed |
| L2: mode of `kms.json` | 7 | Killed |
| L3: entries in `archive-staging` | 7 | Survived here. The owner and integration modules have a row for it. |
| L4: owner read bit in `lookup` | 7 | Survived. Opening such a file already fails with the same reason. |
| L5: mode of a live child | 7 | Killed |

## 5. Tests run

All runs used TCP and the unmodified export.

| Tests | Ran | Result |
|---|---:|---|
| `test_gateb_owner`, whole module | 110 | Passed |
| `test_gateb_layout` and `test_gateb_routing` | 74 | 73 passed, 1 error (below) |
| `test_gateb_enablement` | 14 | Passed |
| `test_gateb_integration` | 47 | Passed |
| `test_restore_assembly` | 44 | Passed |
| `test_gateb_upgrade`, layout tests only | 3 | Passed |

- **The one error** was `test_W12_E12_cleanup_refuses_and_retains_the_job`. My first temporary folder made a socket path too long. With the default temporary folder it passed.
- A first run of selected owner tests was stopped by my time limit after 20 tests without a failure. The whole module replaced it. A first run of the endpoint edits failed for the same path reason, control included, and I discarded it.
- **Blocked Unix socket:** `test_A10_T7_adoption_and_readiness_are_separate` in `test_gateb_scope_a2` binds one, so it cannot run here.
- I stopped the rest of `test_gateb_scope_a2` after 5 of its other 20 tests had passed, because it was slow under the host's load. Its teardown tests ran only in the trial-repair copy.
- My own probes: one for the challenge, three for refusal order, unenrolled restore and the unenrolled parent, and two changed copies of the alias test. In the unenrolled probe the case with a lifecycle lock file did not get past admission, because of how I built it. That case is by reading only.

## 6. Inputs

| File | SHA-256 |
|---|---|
| `review-evidence/product.diff` | `76dc32c45da81a27d6be1bee1c5d9015eb099727e143ecd59c20b76d7fe51222` |
| `review-evidence/tests.diff` | `3cba568d94dd0c08f9562551d2939367f3ddf115480e9efa8f3c651645f81a54` |
| `ops-draft/upms-luks.sh` | `1be3ab391a7b63c49303914a98d78d5ab97c654a15712d544dcbf737bf5e5894` |
| `src/upms/gateb_entry.py` | `309e4e91fb3dfd444a53883378bf9986b334975dc4b9dc4653084f50cb3ae49c` |
| `src/upms/daemon.py` | `ed5791ee26fc34f2d5335855868789d9acd5aecede3c29644649255264a47935` |
| `src/upms/upgrade.py` | `18d6b0ace5beb264f6f2a7321d82abc0506a7af886a51b4cf9ef324ea6292540` |
| `src/upms/restore_command.py` | `d7bbe8e5f1e5125384634135a9a553014e12bcf74b391d7aa73c5a10d938db55` |
| `tests/test_gateb_owner.py` | `1db20fbe0a9331e914b1ef1ae4ff62d42f016573a46be2528eae9e3d8171d8ae` |
| `tests/test_gateb_routing.py` | `4397411fb5f6488ddf0fe920223451f00084c37050d0dd9d79cadb487d2dc897` |
| `tests/test_gateb_layout.py` | `44329ea552a6a724197a77b7ce1e7db50a871fd093721818159f10ff758058d8` |
| `tests/test_gateb_integration.py` | `49322ab544d17be6cf3be374063e0ae609c1f1d0acf97f575f5c05aac9fd13fd` |
| Implementation report | `69a8cc3e8b5b6f5caac97862b5dcd344041940d560c36333d8db2473b0a61a05` |
| A1 R1 recheck | `45036eda3a087773668a67299113a2db341b4661a7c4e7a78a85fc1fc3d8cc7e` |
| L1 R2 recheck | `0756bccb2d24607311afb35b8229ecfec3f2611fbe511221db41cfa6189c4e52` |
| Disposition r7 | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| Erratum 1 | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| Layout r5 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| R13 amendment r12 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| 0.42 allocations contract | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## 7. Not examined

- Any real mount, mapping, LUKS volume, quota, process census, crash or installed run.
- The full suite, most of `test_gateb_scope_a2`, and the report's modules that section 5 does not list.
- The report's own 32 mutation runs, which I did not repeat.
- The successor (B-0d) lock case, which I only read.
- The A2 implementation, except where a test ran it.
- Codex's logs, which were not in the folder.

## 8. Closing questions

- **Material findings:** F-R2L2-01 (Medium) and F-R2L2-02 to -04 (Low). I launched no agents and no other models.
- **Realized results and gate evidence:** yes. I produced fixture test, probe and edit results, and reviewed the implementer's report as evidence for fixture binding. I examined the diff, its callers, the teardown path and the clauses named above. Section 7 lists what I did not examine. No scientific results were involved.
- **Variants:** yes.
  - One product version was reviewed.
  - Seventeen single edits were chosen from the diff, five of them in the unchanged inventory code. P4 to P6 ran a second time, with the whole routing module, after they survived the smaller selection.
  - P1 and P3 were each followed by a changed alias test, and P4 by a probe, after they survived.
  - One trial repair was made after the challenge was reproduced. Nothing was tuned to a result.
- **Recorded tensions:** I searched the active workplans and history for the backing refusals, allocation intent, endpoint locks, manual teardown exits and mutant obligations.
  - Found: the `setup` hold for this cut was already reviewed in the B0b records. The earlier L1 R2 recheck records that a misplaced socket stops an incident record, as layout r5 §4.6 requires. That still holds and is now earlier in the command.
  - I found no recorded tension that contradicts the clauses I relied on.
  - Not reached: archived workplans (the archive folder is empty in the export), owner conversations and any other record outside the export.
