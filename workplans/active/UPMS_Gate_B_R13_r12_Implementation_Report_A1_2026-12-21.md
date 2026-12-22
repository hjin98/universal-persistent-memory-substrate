# UPMS Gate B R13 r12 implementation report · A1

21 December 2026 · SSDP 7.2.1 · GPT-6.2 Sol · D4 implementation stopped before code changes

## SERIOUS CHALLENGE SC-R13A1-1 · The owner's table cannot prove one mount view

Disposition r7 §3 D-0a tells the owner to read its mount table before `mount_intent`, follow peer and slave links, and hold `scratch_slot_second_view` if another mount reached by propagation covers the slot. It says that a step in another mount namespace shows as `propagate_from`. Section 4 U9 requires a passing case with a peer whose root does not cover the slot. The owner's table cannot distinguish that passing case from the same case with an additional covering peer in another namespace. The challenge concerns the specified observation at D4. The endorsed one-view condition in r7 §2 remains the authority. The existing SC-R13A-1 disposition stands.

### The two cases

The rows below are schematic. The root column describes a location within the same filesystem. All other prerequisites for a fresh fixture setup are assumed satisfied. There is no scratch mount yet.

| View | Filesystem root | Mount point | Propagation |
|---|---|---|---|
| Owner's containing mount | `/` | `/mnt/upms` | `shared:71` |
| Owner's other mount | `/unrelated` | `/other-view` | `shared:71` |

1. **U9 control.** There are only these two members of group 71. The slot is `/mnt/upms/verify`, which is `/verify` within the filesystem. The peer rooted at `/unrelated` does not cover `/verify`. U9 expects `setup` to reach the mount.
2. **One changed condition.** A mount in another namespace is also a peer in group 71 and is rooted at `/`. It covers `/verify`. It can be the copy of the shared containing mount in a namespace cloned before the owner operation. The owner and every UPMS service process can keep the same root and namespace in both cases. The second namespace can be kept by a process outside the service account. The owner reads the same rows before the mount, but the new scratch mount would also appear in the other namespace. D-0a requires a hold before `mount_intent` and before the mount. [Linux 6.18 shared subtrees, namespace clone example](https://docs.kernel.org/6.18/filesystems/sharedsubtree.html#use-cases)

The kernel opens `mountinfo` on the selected task's mount namespace and root. It emits `propagate_from` on a visible slave row when the dominant group it can find differs from the immediate master. The tag supplies information about a visible receiver's upstream chain. In this case the extra peer is outside the owner's table and both visible rows are shared peers with no master. The tag cannot expose the extra peer, even with a complete, readable table and a traversal that follows every visible edge. A census restricted by X-3 cannot distinguish the two cases either. [Linux 6.18 procfs implementation, `mounts_open_common` and `show_mountinfo`](https://github.com/torvalds/linux/blob/v6.18/fs/proc_namespace.c)

In the export, `Tool.make_mapping` saves `mount-intent-<name>` and then calls `mount`. `mount_rows` uses the owner's `findmnt --kernel` view, and the subsequent `mount_state` check through `mapping_observation` sees that same namespace. In the second case an owner-table-only pass could reach both effects and the later check could still see one mount. These are inferred effects in the two cases, with no execution behind them. [Owner mount site](../../ops-draft/upms-luks.sh#L1321) · [Existing mount check](../../ops-draft/upms-luks.sh#L1252)

The D4 owner needs to settle either the admissible observation that proves complete recipient coverage, or the required refusal and U9 control when the source mount is shared and that coverage is unproved. If a fix changes which mounts count under X-2a, that change reaches the endorsed rule and needs product-owner disposition. I stopped at D-0a as directed. No alternate guard or additional premise was selected. The same namespace boundary matters when specifying the reach of the existing X-2d `mount_state` check.

## Input and work status

The base identity is the supplied `b1c53da` export. The export has no Git history for checking that identity. The following bytes were verified locally.

| File | SHA-256 |
|---|---|
| `UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md` | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| `UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md` | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| `UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| `UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| `UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_and_Round_A0_Gemini_Review_2026-12-21.md` | `b3b44c05a3514613e71ecd6cae7a0b02723673fcd0b32a680b1da6c1da767e52` |

| Item | Status |
|---|---|
| D-0a | Stopped on SC-R13A1-1 before the first edit. |
| D-0b | Pending. The supported kernel filesystems and the positive lookup proof still need to be tied to the implementation. |
| D-0c | Pending. The current `ProcView` has the namespace comparison. The owner root comparison remains to be added. |
| D-0d | Pending. `make_mapping` checks slot ownership and mode and rejects a nonempty slot. The check of ancestors at the mount boundary, operator message and witnesses remain. |
| D-0e | Pending. The current `mount_state` checks for other visible mounts of the device. The witnesses remain. |
| D-1 | Pending. `ProcView` lives in `gateb_b3_glue.py`. `Reference` is defined in `gateb_b0d_close.py`. No leaf or hash rebinding was made. |
| D-2 | Pending. `Tool.locked` distinguishes the legacy and B-0d routes. The guard wiring remains. |
| D-3 | Pending. The order, exact pins and post-check acquisition recheck remain to be implemented at the current adoption route and `check_setup_roots`. |
| D-4 | Pending. The last-use refusal behavior remains unwitnessed. |
| D-5 | Pending. No synthetic process rows or devices were added. U9's two cases are a source-based argument. |

### Acceptance rows

| Row | Evidence in this round |
|---|---|
| U0 | Supplied by A0. No rerun. |
| U1 | Pending on the present `open` adoption route with a positively absent or a present empty work parent. A2 repeats the row through the new adoption walk. |
| U2 | Pending. No legacy shared-lock wait and release witnessed. |
| U3 | Pending. No reference-kind controls or drain retry witnessed. |
| U4 | Pending. No work-parent refusal cases run. |
| U5 | Pending. No unnamed owner-descriptor case run. |
| U6 | Pending. No sealed `open` refusal or sealed enrollment cases run. A2 replaces the checker and repeats the guard ordering at the replacement boundary. |
| U7 | Pending. No teardown refusal before `withdraw` witnessed. A2 replaces the checker. |
| U8 | Pending. No cross-route refusal or legacy lock isolation witnessed. |
| U9 | Blocked on the observation rule above. No fixture control, refusal or surviving-record assertions run. |
| U10 | Pending. No lookup control or alternate-spelling cases run. |
| U11 | Pending. No modeled root or namespace cases run. |
| U12 | Pending. No empty-slot, writable-path or hidden-link cases run. |
| U13 | Pending. No pre- or post-mount extra-device-view cases run. |

All these A1 rows use the current paths where applicable. A2 remains pending for the fixed scope table, fresh generation, replay, storage record v2, checker and adoption walk. Real mapping and process census evidence belongs with T15. All ratified holds continue to apply, including installed `setup` and `open` and the hold on scratch writers.

### Tests, mutants and changed files

Executed tests **0**. Runtime skips **0**. The stop occurred before invoking `tests.test_gateb_owner`, `tests.test_gateb_storage`, `tests.test_gateb_host`, `tests.test_gateb_integration`, `tests.test_gateb_b3_glue`, `tests.test_gateb_b0d` or `tests.test_gateb_l0_kit`. No mutant, equivalent mutant or unmutated mutant control was executed. No test process, scratch tree or temporary PostgreSQL cluster was created by this round.

This report is the sole added file, so it has no old SHA-256. Its new SHA-256 accompanies delivery. No code file was changed. For reference, the owner tool bytes are `199c65c9efb6742e015112e3c7bd676791673131d04a50efa723a3a77bc88166` and `instance_layout.py` is `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c`.

## Inspectability answers

- **Material findings.** SC-R13A1-1 is the material finding from source inspection and the Linux source lookup. The supplied Gemini report records A0 findings and limits. This round inherited A0 and did not independently test or dispose of those findings. No agents were launched.
- **Realized results and gate evidence.** This report preserves source-based challenge evidence. The review examined the bound r7 and r12 clauses, the owner records, the supplied A0 review, and the existing owner mount, acquisition, checker and adoption paths and process census. It compared the D-0a proof input against Linux's procfs and shared-mount semantics. Materiality was whether the mandated pre-mount observation can distinguish a required pass from a required hold. No product or gate qualification result was produced. The envelope excludes installed behavior, real propagation or mapping, case-insensitive directory lookup, actual process and parent observations, lock contention, PostgreSQL, readiness and teardown effects, and the A2 scope data and replay. No real-host owner operation or fixture owner operation ran.
- **Variants and lineage.** One source baseline from the export and zero implementation variants or mutant runs. The two reasoning cases compare kernel states, with one extra covering mount as the sole difference. No code or evidence was selected on the basis of a test result. The A0 variant history predates this round.
