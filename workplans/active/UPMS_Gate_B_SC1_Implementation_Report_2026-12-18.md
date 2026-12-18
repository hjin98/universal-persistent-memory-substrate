# UPMS Gate B SC-1 implementation report

18 December 2026 · SSDP 7.2.1 · D4 amendment and fixture evidence for cross-family review · `upms-increment-16c-merged` · base `97d7a05c39223b0ca3f2b9ec860f0a2cb6203e7e`. Source paths in this report are under `R/.dev/wt16m`.

**The SC-1 supervisor path is exercised from a supplied durable owner disposition.** The enrolled test opens boot 2 using the frozen owner tool, tests its DISPOSE refusal, and supplies an exact disposition cut from the model. At boot 3 the owner opens the instance and stops before opening scratch. With readiness absent and the scratch slots positively unmapped, the CLI projects exactly one row. A repeat refuses with the ledger unchanged. The owner resumes, opens and verifies the scratch slots, and publishes readiness for boot 3. This is fixture evidence for composition from the disposition record onward. [SC-1 review](UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md) [Owner §B7.2 reading](UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md)

## Restricted observation and its consumer

Under the live shared S lifecycle acquisition and configured endpoint cutover/runtime exclusions, the B-2 disposition observer verifies the live, stage and custody pins and enumerates the three roots. It feeds the discovered custody residue to `Container.capture_residue`. The host observations combine the mapper node directory, sysfs device-mapper name records and mountinfo, including mounts below the scratch slot. They reuse B-0b host-reader primitives since the frozen Python reader has only a mapped-chain API. Each scratch slot must be positively unmapped before it contributes `mapping=None, directory=None, capture_staging=()`. The observation repeats the absence check around the scan and again in adapter validation. A present mapping or unmeasurable source routes to the original full observation, where the incomplete or earlier-boot cut holds. Existing verified same-boot mounted controls continue to use the full observation.

Inside `gateb_entry._Entry.reconcile`, the verified-readiness-absence branch binds the instance-only session where eligible. The only permitted effect from this observation is `PROJECT_OWNER_DISPOSITION`. The frozen adapter and model bind active enrollment, the exact owner and ledger scope, clean policy, serials, settled fences and readback. Missing owner current records remain a record defect even when a mapper is absent. The observation supplies no new authority for launch, nonce publication, material writes, cleanup or boot. The ordinary and PREPARE callers require full observations. The §B3.3 policy append retains its independent CLI branch. [Producer contracts r5 §3](UPMS_Gate_B_B0c_Producer_Contracts_r5_2026-12-18.md#3-recovery-inventory-and-write-ahead-intent)

## Test evidence

| Cut or guard | Test and oracle |
|---|---|
| Boot 2 real enrollment/prepare prefix and owner DISPOSE hold | `DispositionHost.test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness`. PREPARE uses supplied capacity. The unmodified owner DISPOSE command refuses `current_proof_required` because the every-copy and key observation is unavailable. Owner publication bytes stay equal. |
| Boot 3 before and after exact projection | Same test. It writes the exact public/private fixture cut from model DISPOSE with a supplied proof and the actual durable PREPARE fences. Owner boot without projection holds `owner_disposition_fence_missing_or_stale` after reopening the instance. Scratch stays unmounted. The supervisor appends the exact disposition payload once. Retry holds `boot_owner_proof_required`. Owner boot then publishes readiness, and the verified ledger and policy chain stay equal to their post-projection values. |
| Mapped or unmeasurable scratch | `test_SC1_each_mapping_reader_source_can_independently_prevent_projection`. Device-node only, sysfs name only, mount only, submount, unavailable sysfs detail, malformed mapper name and a cyclic sysfs link each prevent the restricted projection. Stores stay equal. |
| Mapping changes during plan or validation | `test_SC1_rechecks_unmapping_during_observation_and_before_append`. Drop positive absence at scan entry, scan exit and execute remeasurement. Each cut holds and leaves stores equal. |
| Wrong disposition scope and wrong configured target | `test_SC1_unmounted_disposition_wrong_scope_is_held` refuses the generation mismatch. `test_SC1_restricted_observation_requires_configured_live` refuses stage as configured PGDATA. |
| Exact pins and scratch absence shape | `test_SC1_restricted_observation_requires_exact_pins_and_unmapped_slots` discriminates full pins, missing live directory evidence, scratch mapping, scratch directory and scratch capture staging. |
| Complete scan, custody residue and other effects | `test_SC1_instance_scan_keeps_copy_and_blocks_other_effects` holds on a live recovery name at the wrong root, and on real custody residue lacking reader authorization. Copies and stores survive. Upgrade and abandonment refuse without readiness. Removing the canary copy allows the exact disposition projection. |
| Readiness-absent dispatch | `test_B72_readiness_absent_dispatch_refuses_non_disposition_plan` supplies a non-disposition plan and observes zero execute calls. |
| Full-observation regression | Existing B72 tests cover mounted positive and retry, missing mount, pending line and missing record, preallocation/checksum, owner and readiness changes and persistent chain identity. B-2 recovery/classifier modules exercise the unmodified regular-caller contract. |

## Mutants

All variants changed one guard or one producer handoff in an isolated source copy. The committed fixture binding was loaded in each run. The named tests above bind the oracle.

| ID | Single change | Result |
|---|---|---|
| SC01 | Ignore the mapper device directory | Killed by device-node-only mapping. |
| SC02 | Ignore sysfs mapper names | Killed by sysfs-only mapping. |
| SC03 | Ignore the slot's mount table subtree | Killed by mount and submount controls. |
| SC04 | Treat unreadable mapping inputs as absent | Killed by missing sysfs name and the cyclic link. |
| SC05 | Accept malformed mapper names | Killed by malformed-name hold. |
| SC06 | Omit absence recheck before the scan | Killed by the scan-entry cut. |
| SC07 | Omit absence recheck after the scan | Killed by the scan-exit cut. |
| SC08 | Allow a descriptor namespace other than the exact instance pins | Killed by the full-pin control. |
| SC09 | Accept a non-null scratch mapping | Killed by wrong mapping shape. |
| SC10 | Accept a scratch directory | Killed by wrong directory shape. |
| SC11 | Accept scratch capture staging | Killed by wrong staging shape. |
| SC12 | Skip the live root during the scan | Killed by recovery copy at the wrong root. |
| SC13 | Omit the configured-live check from the restricted observer | Killed by the stage target. |
| SC14 | Discard the scan's custody residue instead of projecting it | Killed by unauthorized custody residue. |
| SC15 | Skip the live-directory scope check | Killed by the incomplete instance observation. |

X3 additionally covers the dispatch filter in the M r2 mutant table. The campaign uses guard removals and substitutions, with separate controls for mapper node, sysfs and mount evidence.

## Possible SERIOUS CHALLENGE for the owner DISPOSE successor

The frozen B-0b owner tool deliberately has no positive every-copy/key producer. This is a demonstrated hold on genuine owner DISPOSE and prevents full end-to-end L4 credit. Separately, its `snapshot` builds the model container from persistent directories alone. At boot 3 the tool actually returns `owner_disposition_fence_missing_or_stale` despite the supervisor's verified A/J/stage fence. A classifier with the same omitted fence fields and a supplied valid DISPOSE attestation independently holds `exact_disposition_scope_required`. Thus adding the missing proof alone leaves a second obstacle to lawful owner DISPOSE. Route the owner-side fence observation to the D4 owner DISPOSE successor before L4. The SC-1 supervisor projection and boot after the append run with the owner script frozen. [Owner snapshot](../../ops-draft/upms-luks.sh#L1393) [Owner disposition producer](../../ops-draft/upms-luks.sh#L860) [Round 11i DISPOSE](../../src/upms/gateb_protocol.py#L1999)

## Null envelope

This work produced and reviewed realized fixture gate evidence. Examined the frozen owner-tool refusal, the exact supplied disposition cut, reboot fixture, supervisor append and readback, owner boot publication, and fixture mapping, namespace, policy and role negatives. Evidence stops short of genuine DISPOSE publication, live device renumbering, real host restart and OS topology qualification, every-copy/key provenance, protected cleanup or physical writes, and independent acceptance. The fixture preserves instance contents across stub reopen and supplies kernel facts and inode generation 123. No sub-agents ran. No network or installation was used. The branch remains uncommitted.

## Runs and sentinel

| Launcher run | Result |
|---|---|
| Boot-3 fixture, Gate B upgrade, B-2 recovery/classifiers and fixture-host modules | 75 passed in 228.240 s. |
| Final scan-order selector | 1 passed in 1.758 s after strengthening the pre-scan and post-scan oracles. |
| SC-1 mutation campaign | 15 single-change variants killed in fixture-bound scratch copies. |

All runs used `nice -n 19 python -m tests` with the committed binding. The real-host sentinel reported **zero probes**. The deliberately denied sentinel controls used their own disposable roots. The frozen protocol suite and full suite were outside this run.

## SHA-256

| Candidate or bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/src/upms/gateb_entry.py` | `2c1df8463e6cce9824384f6363c4a0984758cb1f9ee6301fa1e46e05aec88da2` |
| `R/.dev/wt16m/src/upms/gateb_recovery.py` | `17c01b13c7ea3058911af7d5c42417e2849313028dfafab07b2f0438e0086f37` |
| `R/.dev/wt16m/src/upms/upgrade.py` | `f4bb700d1f4927a7ba84e1f56038c3b492754c191dae06349545da213acd8eb3` |
| `R/.dev/wt16m/tests/test_gateb_integration.py` | `23559003c3e0df697cfa507296106f6b544699d3bd27a7c9846d2b5338dbc98a` |
| `R/.dev/wt16m/tests/test_gateb_upgrade.py` | `a0d749d10c5ed64e06a03a0c4c21744aa60717b376d2b894f16b2364043090d4` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r5_2026-12-18.md` | `c774fc000cd373a4a8dc92685fe366e5b92c7040079c7e8e543fa1a036f997d3` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r4_2026-12-18.md` | `52e0cec490694678fd1b103966d7411188d7cf001c98905c5e5b9c9f83a19e1e` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_Implementation_Report_r2_2026-12-18.md` | `216a873093362dc3a2052ce2257ef4c71fe6c8267e6e3c37a902d9cbd68f9221` |
| `R/.dev/wt16m/src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `R/.dev/wt16m/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `R/.dev/wt16m/ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `R/.dev/wt16m/src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `R/.dev/wt16m/src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `R/.dev/wt16m/src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `R/.dev/wt16m/src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `R/.dev/wt16m/src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `R/.dev/wt16m/src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `R/.dev/wt16m/tests/test_gateb_adapter.py` | `3d5cc10be903e6d8ee787f4f3ace9674e35e2a63464de71c1b0158f5cfadb6f8` |
| `R/.dev/wt16m/tests/test_gateb_host.py` | `22dcd7ca19d83b46f51e05f4040b1409f27b30f44c26d5726cef0dce456686e9` |
| `R/.dev/wt16m/tests/test_gateb_owner.py` | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` |
| `R/.dev/wt16m/tests/test_gateb_lock.py` | `d990b124f27b3569ae859914804a5e65a57f0892bffa2041d82b7c5120746c44` |
| `R/.dev/wt16m/tests/test_gateb_ledger.py` | `6b81029c81abdb22b71b6c77246cc10f80e7938081047efe1fac84f5053a48e6` |
| `R/.dev/wt16m/tests/test_gateb_nonce.py` | `0ef2a7cc18456e6b9b5761a15c56afa1d69b025e6bb0911d2a616a76b64afc58` |
| `R/.dev/wt16m/tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `R/.dev/wt16m/tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `R/.dev/wt16m/tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `R/.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md` | `2095ec2eb8a5d6214e1fc338571096a16a6cf9e45fd1996a8299920113f72089` |
| `R/.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `R/.dev/wt16m/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
