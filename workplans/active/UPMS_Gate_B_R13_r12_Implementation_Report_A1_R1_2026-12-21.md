# UPMS Gate B R13 r12 · Round A1 repairs R1

21 December 2026 · SSDP 7.2.1 · D4 implementation by Codex

## Bound inputs

The owner accepted all seven findings for repair in this disposable A1 export. The review identifies its input as `0e336929f8fd83c8e8d01979c0ee67344737b274`. The exported source and evidence files used here were identified by SHA-256. This report is fixture evidence for review. Installed `setup` and `open` remain held, scratch writers remain held, and round A2 has yet to begin.

| Input | SHA-256 |
|---|---|
| A1 Claude review | `5b6053c1e1c77d63bd56f0a0244605a85e9c9da714236f352b8d29bca03114af` |
| A1 r2 implementation report | `0f4799fd7eb0099bcd961b7fef32c3342680139e72fec73d50c6d7bee9a9f373` |
| Disposition r7 | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| Erratum 1 | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| Owner endorsement of r7 | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| r12, especially §§7.2, 8, 17 and 20 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Owner ratification of r12 | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| Supplied reviewer tests, input only | `5deab095ba724cc48f297f7c20dd2a24f3fb84dc67d8e76f122e9fe2c1814c97` |

## Repairs and witnesses

| Finding | Change and check |
|---|---|
| F-A1-01 | `enroll` binds the scratch modules on both routes. Each unsealed `first_scope` call proves exclusive O, the work parent and the same scratch census as adoption, including root and mount namespace, before the checker runs. `test_R13_unsealed_enrollment_checks_last_use` checks both actual commands with a live reference, a different root, a foreign mount namespace and a populated parent, then drains and observes pending and active enrollment. `test_R13_unsealed_enrollment_rechecks_last_use_during_validation` introduces a reference after planning and checks the hold before publication. |
| F-A1-02 | Every teardown entry checks last use and rechecks O before teardown can withdraw readiness, unmount, close a mapper or delete a backing. A latched retry can omit a deleted scratch backing from the census only after the mapper namespace, devnode and mount checks establish absence. A mapped but unmounted generation still contributes its device. The owner releases the pins before the first unmount. The cut matrix below exercises the action and the retry. `test_R13_teardown_retry_rejects_mapper_left_without_backing` checks a kernel mapper row with a missing backing and devnode. `test_W40a_never_enrolled_teardown_resumes_only_in_setup_boot` preserves the setup-boot limit. |
| F-A1-03 | Enablement W24a and integration W24 now remove scratch rows by their projected target. The instance and containing rows survive regardless of order. Integration W11 already edits the row by its instance identity. I searched owner and integration fixture consumers, including storage and routing. The remaining indexed row uses in routing are host-only fixtures with their own row definitions. |
| F-A1-04 | The STUB can identify a directory's modeled mount from the descriptor's device and inode. The X4 test places the root and slots on different modeled mounts. The X13 test models two mount IDs for the same root inode on the same device. Sealed enrollment supplies an independent witness for a root reference, since that census can reach the root-reference check without the legacy lookup-root comparison holding first. The mutation table records the remaining guard witnesses. |
| F-A1-05 | The legacy guard holds in the installed branch while the delegated cgroup-v2 location of `upms-alloc` is unbound. An installed permit must bind that anchor and the trusted parent from which absence is proved. It also requires H-1, including the service stop, common root and mount namespace, and private containing mount preparation. `test_R13_legacy_guard_requires_installed_cgroup_anchor` flips only the branch decision on a fixture and keeps the cgroup and census inputs in the fixture. |
| F-A1-06 | `check_mount_slot` owns both checks. The early call runs before the instance header or reopening intent and before each scratch open intent. The second call is immediately before mount intent and mount. The early refusal leaves the affected target unmapped with no scratch open intent to retire. `test_R13_slot_refusals_can_be_repaired_and_retried` fixes shared or nonempty slots and gets to current readiness on the same `setup` or later-boot `open` command. It also covers a nonempty instance slot. `test_R13_slot_is_checked_again_after_mapping_open` adds an entry between the two checks and observes the late hold before mount intent. |
| F-A1-07 | The staging comment names the five additional pinned modules. The owner tool loads the pinned bytes, and `test_R13_refuses_changed_owner_extensions_before_execution` checks refusal before a modified module can execute. |

### Teardown cuts

`test_R13_teardown_reproves_last_use_at_every_retry_cut` kills the STUB owner at 35 boundaries. It checks all 34 unfinished retries with a foreign service mount namespace, and 21 of them with a descriptor into a surviving scratch device. After a hold it compares records and backing identities and checks that the unmount and close command log is empty. The same prefix then finishes after a drain.

- Before the latch, the checker has run and readiness may be present or withdrawn. The next entry reruns the checker after the new proof. The intent write has cuts before and after file sync, after rename, after parent sync, and at readback and intent completion. A visible latch selects the retry route.
- Once latched, each of the four allocations can remain mounted, remain mapped and unmounted, have its mapping closed with its backing present, or have its backing removed. The test cuts after unmount, close and removal for each allocation in order. It tests a descriptor into a surviving scratch device wherever one remains.
- After the last scratch mapper is gone, there is no surviving scratch device for that descriptor case. A foreign service mount namespace still holds at every unfinished cut, including stop, disable and unit removal, unit reload, and each metadata cleanup boundary. Every such prefix has a clean retry.
- Removing the private state last completes teardown. A cut at `teardown-complete` leaves the final files absent. A further invocation reports `held: owner history missing` and runs no close. The cut tests exercise a killed process and the visible filesystem state. Power-loss durability and interrupted kernel operations are outside this fixture.

Skipping proof after the latch caused 27 cut subtests to fail, starting at the visible latch rename. This includes cuts after the last scratch mapper disappeared, where the foreign-namespace check still matters.

## Findings and evidence envelope

The seven review findings agree with the governing clauses and the code examined. During repair, I found that placing the early slot check after scratch open intent would cause a repaired retry to account an interrupted generation. I chose the pre-intent edge so a routine refusal leaves the reservation reusable. I also found that simply skipping a missing backing on retry could skip a still-visible kernel mapper. The retry now requires the same namespace and mount observations used for a backing that remains. The containing mount in the test is selected by descriptor, and the policy fixtures identify their rows by mount target. These are D4 choices under r12 §§7.2, 8 and 17, disposition r7 and Erratum 1. No new D1–D3 judgment or serious challenge was needed. No other agent was launched.

The first complete owner run had 105 passes and two errors. An in-process owner test left its pinned `upms` package in the runner's module table. A later classifier imported that copy while the owner test module retained the repository copy, so the protocol rejected the mixed enum types as `unknown_action_or_actor`. `Owner.run` now restores the module table after each owner test. A focused run that put an in-process owner call before the two classifiers passed all three methods. The consumer modules create `Owner` as a fixture and invoke its setup and command helpers directly. The wrapper applies to `unittest` execution of `Owner` methods.

I produced and reviewed realized test results and prepared fixture-level Gate B evidence. Material effects were readiness and enrollment publication, the first mapping, the first unmount or close, backing deletion, and the surviving records and lock fence. The checks covered those effects on the named entry paths, including subprocess kills, fixture locks, the real census and mount-table parsers over modeled rows, and PostgreSQL 16 regression fixtures. The test only models foreign process roots, namespaces, mount propagation, and filesystem identity. The X6 ownership and X11 filesystem tests project one fact at a time over fixture directories. X8 changes the fixture lifecycle-lock mode after readiness and after measurement. X9 changes a held fixture use-lock mode after the checker during enrollment validation. Those tests exercise the token checks using file-identity and mode observations. They do not establish installed lock custody.

T15 real devices, ext4 lookup and propagation, real second mount namespaces and kernel-backed census, crash durability, and actual cgroup delegation remain outside the run. H-1 also needs the service account's process set to be stable enough for the two census samples. The repair-and-retry cases cover defects present at preflight. A new failure after mapping open still holds before mount intent, with the mapping subject to the existing interrupted-prefix rules. Round A2 owns the scope table, fresh generation rules, replay, storage version 2, replacement checker and adoption walk. The Git-backed closed staging command requires its named history and branch and was outside this history-free export. Installed qualification and owner acceptance are outside this report.

## Complete module runs

Each module ran in full with `nice -n 19 python -m tests -v`, `PYTHONPATH=src:.`, and the supplied `../../../env/bin` on `PATH` and in `UPMS_PG_BIN`. A private mount namespace gave the fixture a short scratch path. Unix sockets worked there. At most three test invocations ran at once. The fixture sentinel reported zero real-host probes.

| Module | Ran | Passed | Skipped | Failed or errored |
|---|---:|---:|---:|---:|
| `tests.test_gateb_owner` | 107 | 107 | 0 | 0 |
| `tests.test_gateb_storage` | 48 | 48 | 0 | 0 |
| `tests.test_gateb_host` | 56 | 56 | 0 | 0 |
| `tests.test_gateb_integration` | 46 | 46 | 0 | 0 |
| `tests.test_gateb_enablement` | 14 | 14 | 0 | 0 |
| `tests.test_gateb_routing` | 66 | 66 | 0 | 0 |
| `tests.test_gateb_b3_glue` | 107 | 101 | 6 | 0 |
| `tests.test_gateb_b0d` | 48 | 48 | 0 | 0 |
| `tests.test_gateb_l0_kit` | 11 | 11 | 0 | 0 |
| `tests.test_gateb_recovery` | 26 | 26 | 0 | 0 |
| `tests.test_gateb_layout` | 4 | 4 | 0 | 0 |
| `tests.test_gateb_b3_capacity` | 4 | 4 | 0 | 0 |
| **Total** | **537** | **531** | **6** | **0** |

The supplied server was PostgreSQL 16.15. The six B-3 glue skips are the optional `WorkloadFixture` methods that require the relocatable E24 PostgreSQL build and patchelf. B-3 capacity ran all four methods with the supplied PostgreSQL.

## Mutants

Each mutant ran alone against one final owner test method. Each paired unmutated control passed. Every invocation ran one method with zero skips. The original X8b trial revealed a witness that invalidated O during the policy snapshot. The two X8 rows give the reruns after the witness was corrected.

| Mutant | Edit | Owner test after `test_R13_` | Observed failure | Mutated file SHA-256 |
|---|---|---|---|---|
| X1 | Keep only the verify use token | `U6_sealed_routes_borrow_use_and_prove_last_use` | Enrollment passed with decompress busy | `717e78e4ce42b83ac1d8353293d8b56df6159872cf1265c9c1b0df1ddcf552f4` |
| X2 | Skip setup adoption proof | `setup_adoption_checks_last_use` | Setup adopted with a live cwd | `16dbdd71e75dab92e7d16818fe2ac7fba624fe19ad89e125aa377b5b225feb0c` |
| X3 | Skip X-3 on later-boot open | `later_boot_open_checks_root_and_namespace` | Open proceeded with a different root | `8f838530622c7c11b27db7ad7c37181aad03c492a60a5b2f9ebc4ad35be30772` |
| X4 | Use root mount ID for the slot | `containing_mount_id_is_read_from_slot` | Private-slot control held and shared-slot case mounted | `4f46867b871cfd6e5ccddbcaa5362928a254d9d86fb20b4d76207cb2c91d9dbd` |
| X5 | Keep scratch pins open | `teardown_drops_scratch_pins_before_unmount` | Scratch pin was open at the first unmount | `82bda42da7de833386c4ebc74536672b24e26e4a882fc5de325b1090021bc135` |
| X6 | Ignore ancestor owner | `slot_checks_ancestor_owner_and_installed_filesystem` | Foreign owner passed | `644759dfe5d373a5ca42ebc0e2db646a8f11ad73c15e9cdd4f8c3d80b26c865c` |
| X7 | Skip SHA checks for new modules | `refuses_changed_owner_extensions_before_execution` | Modified modules passed setup | `5c946f5780aaa517a2888ff4ea473e01ecdd376e0a787ecc60054711bafe5d91` |
| X8a | Omit O recheck after readiness | `adoption_rechecks_O_after_readiness_and_measurement` | Measurement began after invalidation | `8e3d825ccdbf536ed7431c160a30d5dcaee6a4eb84ca4feba3b131c5cf31ac3c` |
| X8b | Omit O recheck after measurement | `adoption_rechecks_O_after_readiness_and_measurement` | Adoption returned with invalid O | `62fc0229450e2e89cb1ae7f9e0b73229ab02ef6bc3d4c8706ac296e58f0789ba` |
| X9 | Omit use-token recheck after checker | `enrollment_rechecks_use_tokens_after_checker` | Enrollment returned with an invalid use token | `3e64ded0fd4dbab574a28fb88bf8a179b464865dc8f1357cf2a3afb2b918668d` |
| X10 | Omit root as a census reference | `U6_sealed_routes_borrow_use_and_prove_last_use` | Root-reference refusal was lost | `06546f5db6d27cbcff0c94486131aa4dab8f3eae9d4d1a253a7609f6b4737b33` |
| X11 | Omit ext4 and ASCII requirements | `slot_checks_ancestor_owner_and_installed_filesystem` | Other filesystem and non-ASCII name passed | `4575e9920eed886f1db53412552f7b866eda8533233d914acd678848aa0abd9d` |
| X12 | Write mount intent ahead of the final slot check | `slot_is_checked_again_after_mapping_open` | Mount intent survived the late refusal | `cd45980cdfa1e853c1f45a04ba23a0b3abf8a2ad6c83fa46b3fd1a9f3743a291` |
| X13 | Omit mount ID from lookup-root identity | `root_mount_id_is_part_of_identity` | Same inode on a different mount passed | `958e16fca939f6b80618eefd7873c602e580997ed91af5b4842ac42fed9b9c5d` |
| X14 | Withdraw before teardown proof | `U7_teardown_holds_before_withdraw` | Readiness changed before proof | `e068ccf0c852939b1648c4d6d293ea23afa0a3b30ec9e7fc9669b1e3faac01f6` |
| R1-enroll | Omit the unsealed enrollment proof | `unsealed_enrollment_checks_last_use` | Enrollment passed with a live reference | `090e3d33acb5331f57ac285247cb2fecadd31593251cbc3dbe8737b6624e3120` |
| R1-retry | Skip last use after the latch | `teardown_reproves_last_use_at_every_retry_cut` | A retry passed with an unproved stop | `260d604e9dc6ca936c5ab4d3ae793f272f825a35b2a6710a965cdf7bac54a8d8` |
| R1-anchor | Remove the installed-anchor hold | `legacy_guard_requires_installed_cgroup_anchor` | The installed branch passed with the anchor unbound | `727208de415f35595b9a6d24240268fced71621848a1678a1c9c17ff7ded2e76` |
| R1-preflight | Remove early scratch slot check | `slot_refusals_can_be_repaired_and_retried` | The affected mapper was created before refusal | `1a374007e6d59be5e7b1d99d3ce8345d5996947145ac24034cdd6374d4d72bc5` |
| R1-mount | Remove the late slot check | `slot_is_checked_again_after_mapping_open` | The late entry passed the slot check boundary | `cd24ed8e3848a64457249393d1072e7eaafb7a81ade7bea1228345a7435a3c02` |

X8 has two single-edit mutants because adoption checks O at two distinct points. X10 and X13 changed `gateb_proc.py`. The others changed the owner script. All 20 distinct mutants were caught by the final witnesses.

## Variants and lineage

I read one A1 baseline and executed one R1 product candidate. I evaluated seven successive owner test snapshots against the R1 product. The first used an incorrect public row expectation for the pre-intent refusal and an incomplete projection of the containing mount. The second corrected those cases and added the fault injected after mapping open. That test needed the run directory that the CLI creates. The third supplied the directory and passed the focused test. The fourth also supplied the CLI's verified script buffer so late-check mutants could run through the setup path. The fifth moved the X8 fault past the policy snapshot after X8b survived its first trial. The sixth corrected the writable-ancestor witness to expect the durable open intent, since the formatter shim makes the ancestor writable after preflight. The seventh restored module isolation after the first full owner run revealed the classifier errors. The table records the complete runs covering the final product and the affected fixture paths.

I tried two test environments. The first used the canonical path and TCP for PostgreSQL. The daemon socket paths exceeded their limit, the capacity module could not start its Unix-socket clusters, and the evidence kit refused its output directory inside the checkout. A routing witness also timed out there. An isolated Python child in that run also wrote bytecode beside the source, which I removed during cleanup. The second environment gave the same scratch directory a short name in a private mount namespace with a read-only checkout. The Unix-socket bind probe and the capacity cases passed there. The evidence directory appears outside the checkout inside that namespace while its data stays under scratch. Both environments used the supplied PostgreSQL bin directory.

The mutations branch independently from R1 and each changes one decision. For X10 and X13 the owner wrapper additionally pins the mutated proc module so the test reaches the census. I executed 20 distinct mutants, with 42 paired trials across the first pass, the two X8 reruns and the final pass after module isolation. I selected the delivered test fixtures by the governing clauses, the exact effect and refusal intended by each finding, and the existing regression outcomes. I reused the same cases across revisions and controls, so this is in-sample evidence. The A1 export and supplied review establish the inherited lineage. The count covers the R1 executions in this export.

## File digests

| File | A1 export SHA-256 | R1 SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `2def9bd17ee92d461a29e71a004553548c58e2209c9a38e9cfdae892b8d430a1` | `87f48a690e1abf5b5d945385f6264c9abacec4ed06135c1bcd35152dceebd19b` |
| `tests/gateb_owner_stub.py` | `a57be98a27aaa01f94e9218aa15609a60743b1145a2af811dca8991208ee24f7` | `77cf3164519553f213b4244a8563130b1c5f46a929f696d4f3b64e25f27fbe4a` |
| `tests/test_gateb_owner.py` | `9e8fb5a6e8fb3de38e44b0a3153a7333cf8eafb739bfc70b54fcbe43daca10db` | `a302245067196b55f4d2e94adb720325254dfef567fbbfcb0d00b4221283f8bb` |
| `tests/test_gateb_enablement.py` | `14d76eda103f69e4b1dee8a044c3e60131ad0d676d663b76f5851b29524fd8af` | `ef62da790106100035234425a8222208bde736f85bc9bec50568c5135919696c` |
| `tests/test_gateb_integration.py` | `e9e2ceb80e03fac545b2dde796b77f27ce268d2f1e073f011b4cf859dbabb6f6` | `1f5fe0e8b4bf3e78d3aecc04548ac7ddfd2ea461ad0a154af62274c4931af74d` |
| This report | New file | SHA-256 supplied with delivery |

`OWNER_STUB_SHA256` is rebound to the new fixture module. `instance_layout.py` and `LAYOUT_SHA256` both verify as `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c`. Shell syntax, embedded Python syntax, syntax of the changed test modules, and all 13 owner pins passed.
