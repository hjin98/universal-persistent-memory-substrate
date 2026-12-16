# UPMS Gate B round 6 implementation evidence

16 December 2026 · Codex (OpenAI, AI, GPT-6.2 Sol) · SSDP 7.2.1 · D4 candidate for independent review. Base `c132781`. Candidate files are identified by digest. The product owner retains OD-2, OD-5, OD-6 and OD-3. OD-4 selects `restore_via_tool`.

## Possible SERIOUS CHALLENGES

- **OD-6, D3 0.3 rows 72 and 76.** A replacement that reproduces the filesystem and protection identity, inode number, exact nonce bytes, ext4 inode generation and applicable cluster system identifier is indistinguishable in the registered-object predicate. The model admits that tuple and tests the acceptance explicitly. The proposed residual risk is about 1 in 4,294,967,296 *conditional on inode reuse and an independent uniform 32-bit generation*. Neither assumption nor an overall restore probability was measured. The owner can admit nonce-preserving accidental file-level restores and accept the residual, or explicitly exclude those restores from the profile fault model and retain the same strict generation rule as defense in depth. These alternatives change the fault boundary and the interpretation of a passing match. The implementation is identical. Holding every registered directory after restart would instead require a new rule and remove clean-restart continuation from this profile. [OD-6](UPMS_Gate_B_0_22_and_Round_5_Disposition_2026-12-16.md#owner-decision-proposed-od-6) · [D3 0.3](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md)
- **H-1 crash target, 0.22 §B1.4(b), disposition H-1 and D3 rows 72 and 76.** A clean interruption after durable nonce intent and before a persistent directory reaches `registered` loses the held descriptor. An absent temporary or final nonce cannot distinguish “no write happened” from an interrupted or lost publication. A surviving equal nonce cannot prove uninterrupted registration. The requested no-terminal target for fault-free interruptions has this explicit exception in addition to the started window. The implementation continues exact projection, permitted rescission and registration whose intent has not been recorded, and preserves the hold after intent. The D3 owner would need to authorize a different continuity or custody proof to admit recovery at that prefix. [0.22 §B1.4](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_22_Gate_B_Allocations.md#b1-allocation-identity) · [Disposition](UPMS_Gate_B_0_22_and_Round_5_Disposition_2026-12-16.md)

## Input bindings

| File | SHA-256 |
|---|---|
| [Round 6 disposition](UPMS_Gate_B_0_22_and_Round_5_Disposition_2026-12-16.md) | `22782ed3ed01de0cbe297c8dc9e19ed50efd9764db6fc0228f6cc1912e9e8d1d` |
| [0.22 Sol review](UPMS_Migration_Contract_0_22_Gate_B_Sol_Review_2026-12-16.md) | `c1844d982316de60738699375f0e6cfec0341f2fc2094085f291585a8d7dafa4` |
| [Round 5 Claude review](UPMS_Gate_B_Round_5_Claude_Review_2026-12-16.md) | `c3ce75065059a0c044631da67e4d41ad1b767c1b7796fce9d54f8003c7941732` |
| [Proposal 0.22](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_22_Gate_B_Allocations.md) | `e339cd5d085d12acbeab614730ed664e1782511902ff70f53fe8fcca4b621557` |
| [Proposal 0.15](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| [Ratified D3 supplement 0.3](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| [Ratification and N3-01/N3-02](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| [Gate B owner decisions](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |

## Disposition and proposed readings for 0.23

| Finding | Implemented behavior and proposed wording |
|---|---|
| Sol SC, OD-6 and §B1.4 | For registered objects, compare the bounded ext4 generation as a required `aid-1` field. Zero is a valid observed generation. Missing, unqualified or unequal generations hold. The owner tool measures `metadata_csum` on the identified mapper, checks the UUID in the feature output and publishes the result with that current generation. The supervisor checks the root-owned manifest, readiness digest, live topology and UUID. It reads generation on the directory descriptor. Revisions 3–6 remain diagnostic inputs. Revision 7 uses `owner-v7.json` and `format\t7`. Older private state requires explicit owner disposition. |
| Sol High, §B6.3 and §B9.1 | Selection fixes the prepared role and its `aid-1`. RELEASE proof carries that identity and the release ledger record stores it. Check it at release, each authority/fence projection, and ordinary admission. A replacement in the live slot produces `selected_live_allocation_unproved` and is ineligible for owner re-registration. After a fully settled eligible release, authorization can replace custody or a non-selected stage, with displaced copies accounted in the owner proof. Corrected release still preserves the retained original and its separate custody restriction. |
| H-1, §§B1.4(a–b), B4.4, B6.5 | The prepared plan records the descriptor session, protection identity and generation. Once preparation is settled, append a nonce intent naming the current role and held descriptor before any nonce I/O. An unstarted role needs exact location and an empty nonce state. A replacement descriptor acquisition on a prepared attempt requires a fresh stopped-source/locks/capacity proof. After intent, only that descriptor session may write, accept and sync the nonce. After durable registration, use `aid-1`. An exact L or L+J prefix can project or use the positively attested pre-barrier RESCIND. With the authority or stage fence in place, continue projection. A durable rescission can clear its exact journal and finish after interruption. An unavailable scratch generation still needs positive disposition. |
| M-1, §§B6.3 and B7.3 | A restart that loses bound scratch after settled `migration_started` and before the first migration write gives `started_before_first_write_restart_requires_disposition`. Explicit disposal accounts for each old generation. It leaves `started_recovery_path_unproved`, with WRITE, ABANDON and unproved migration results fenced. A physical restart witness intended to complete must identify a phase with a supported continuation. Rebinding new scratch for the started attempt would need D3 authority. |
| M-2, L-1 and §B7.5 | Under the owner lock, validate the surviving manifest and republish an eligible lagging projection from durable owner state before comparing. Preserve custody markers and the pending permit digest. The shortcut positively checks every exposed root on its bound mapper for an empty, owner-controlled `lost+found` as its only entry. An unavailable previously exposed root, retired generation history or extra content requires the permit path. Nonce files at any path require an extra root entry or a nonempty `lost+found`. A missing manifest is held. |
| L-3 and §B7.2 | The tool usage header names the supervisor's own projection for a supervisor-first incident. The safety witness in §B3.3 may be appended under exclusion without readiness. Other supervisor writes still require the applicable readiness and allocation proof. |
| L-2, L-4 and §§B1.4, B4.4 | Between new incidents, count unresolved tainted generations across the recorded histories. Each exact owner resolution removes one generation from that set. New incidents may add generations. This measure describes progress under supplied proofs and unavailable-mapping dispositions in the tested schedules. State the registered identity and in-session descriptor fields explicitly. |
| Sol §B9.3–4 | Terminal reasons require their own cause and evidence-loss exemptions require a compatible injection plus no bounded witness. Preserve this distinction in 0.23. Enrolled teardown requires a live measurement of exact disposable scope, retained copies and binding history, under exclusion through permit use. The revision 7 stubs cover only the permit handshake. |

The record wire envelope remains `gateb-record-4`, including the existing policy witness shape. The nonce intent row and RELEASE payload belong to the round 6 model grammar. This model does not create a production reader or migration for historical fixture records. The public upgrade guard still checks the pinned source in a read-only transaction and returns `recovery_profile_unavailable` for a pending migration before any migration write. [Public guard](../../src/upms/upgrade.py)

**OD-5 remains conditional.** This candidate uses settled selection as the phase seal that revokes image recovery and a distinct terminal seal after verified disposition. A single-record owner decision requires a D3 ordering decision before rebinding the affected transition. [Owner decisions](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) · [D3 rows 76–77](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md)

## Discriminating checks and retained records

| Rule | Positive and counterfactual witnesses |
|---|---|
| Registered-object continuity | A registered original can continue with a changed session descriptor and exact durable facts. The protocol mutants allowing missing or unequal generation admit the wrong case. The synthetic restore preserves inode, nonce, UUID, protection and system identifier while changing only generation and observed object. A separate equal-tuple fixture reproduces the residual. Host tests cover a missing ioctl, absent owner feature, ext4 zero generation, changed mount/device numbers, and a second mount. The owner stub removes `metadata_csum` or returns a different measured UUID and both block readiness. Format 6 diagnostics cannot grant readiness. |
| Selected release and replacement | For no-write, forward and corrected selection, wrong or omitted `aid-1` holds initial release, each unfinished release prefix and ordinary admission. Replacing physical live holds for each selection and a late owner command cannot authorize it. Owner-authorized custody and non-selected stage replacements can complete without changing the selected release record. Mutants remove the selected-live reason or ignore the allocation on a RELEASE attestation. The old image-proof substitution is also rejected. |
| Registration, rescission and exit cause | The four pre-settlement prefixes are checked after process crash and host restart. Only L and L+J admit RESCIND, which survives its own interruption. Untouched roles can acquire a new descriptor with fresh preflight. A missing preflight or unexplained nonce before intent holds. Every role is tested immediately before versus after intent. Mutants require the old descriptor too early, disregard a pre-intent nonce, omit fresh preflight or ignore session after intent. The exit oracle accepts the demonstrated interrupted-registration terminal on a compatible process-crash trace and rejects the same endpoint attributed to ledger loss alone. |
| Started restart | A clean first-write route remains available before restart. After restart the distinct reason precedes exact old-generation dispositions and the terminal fence. The generic-reason mutant fails the focused test. The old no-write abandonment mutant and omitted-disposition proof are also exercised. |
| Owner teardown, projection and incident | With otherwise clean owner state and manifest, stray nonce, payload and nonempty `lost+found` require a permit and preserve the backing. A kill after durable current state with lagging manifest can resume teardown without issuing a permit. A kill after mount intent with no verifiable mount requires a permit, while the earlier unopened setup can tear down. Enrolled, bound, unknown and restore manifest cases remain fenced at the applicable boundary. The supervisor-first protocol fixture holds after its durable witness until owner projection. The usage header now names that dependency. |
| Taint progress and state counts | Five independent incident sequences each begin with 9 unresolved generations and each exact resolution removes precisely the named generation. A prior bound of 8 could not cover these 9-edge witnesses. Tables retain observed path counts, automatic recovery groups, endpoint reasons, witnessed exit targets, and clean-interruption placements separately. |

The model and stub runs retain classified holds and failures in the logs and the state/transition table. The model projects only content-free identities, typed proof scopes and lifecycle/custody state. The tool records owner lifecycle history and current measurements. Real PostgreSQL payloads, owner keys and device contents are outside this evidence.

## Method and null envelope

The materiality test was whether a trajectory could change permission to register an allocation, write, dispose of a copy or release either fence. I examined the bound D4 design and accepted D3 rows, the protocol, assertion and reachability oracles, the ext4 chain and owner record interfaces, and disposable owner-tool stubs with process kills. The explored system is finite and supplied with synthetic attestation producers. Unexamined areas include actual ext4 inode-generation distribution and persistence, unprivileged ioctl behavior on the target kernel, real LUKS/loop mounts and changed device numbers after reboot, real directory and journal sync durability, continuous key policy, key remanence, actual signer and owner-kit behavior, the live attempt/seal/release writers, retained-copy disposition, and the Gate C exchange, credentials and mirror. The public upgrade refusal was checked by source inspection. Owner operations ran only against stubs. No agents were launched. No consequential judgment relied on accepted D1/D2, so D1/D2 tension records were outside this search.

The principal model schedule allows first enrollment, one pre-barrier rescission, one non-rescinded attempt, no-write/forward/corrected selections and 24 scratch/image orders. It includes a host restart from every principal state. The canonical retirement order also receives record, directory, inode/nonce, process crash, policy, wrong-request and restore perturbations, with an advancing first-command suffix tested from reconciled incident endpoints. Exit search uses ten explicit command/environment edges and up to 64 automatic effects per segment, at most 714 effects in total. It can use at most one additional restart and the exact awaited Gate C move. `PROCEED` gives supervised command eligibility. Ordinary service uses its separate rule. Exit-target totals count witnessed visits including cache hits. Hold exemptions and clean direct outcomes count their stated populations. A qualifying terminal target needs a compatible cause and surviving facts. An evidence-loss exemption requires a matching injected loss and no bounded witness. This measures bounded path existence with supplied observations.

## Protocol results

The [generated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_6_2026-12-16.md) gives the predecessor and edge for each principal state, the observed decision and ordinary-serving flag, and grouped incident paths and endpoint commands. Both settings passed all outcome checks. The owner rule fenced a recorded matching restore. The counterfactual untracked setting allowed ordinary entry after a matching post-release restore.

| Metric | restore_via_tool | untracked |
|---|---:|---:|
| command probes | 2,761,542 | 2,848,334 |
| command attestation omissions | 25,030 | 25,458 |
| endpoints with bounded exit | 33,878 | 34,134 |
| longest exit in explicit/environment edges | 6 | 6 |
| depth-1 endpoints | 21,358 | 21,540 |
| incident commands admitted | 29,991 | 30,545 |
| incident traces | 153,135 | 147,965 |
| depth-2 endpoints | 130,350 | 126,146 |
| incident recovery visits | 394,829 | 391,901 |
| first-command suffix traces | 10,219 | 10,401 |
| continuation attestation omissions | 4,980 | 4,980 |
| principal restart placements | 11,791 | 11,791 |
| other process crash placements | 58 | 58 |
| process crashes losing sync knowledge | 36 | 36 |
| principal states | 11,791 | 11,791 |
| role orders with image placement | 24 | 24 |
| endpoint/depth/cause tuples including principal | 151,708 | 147,686 |
| distinct endpoint/cause pairs including principal | 149,413 | 145,391 |
| sweep duration (s) | 312.807 | 335.011 |

### Exit targets by reason

| Reason | restore_via_tool witness visits | untracked witness visits |
|---|---:|---:|
| awaiting_explicit_first_enrollment | 35 | 35 |
| awaiting_explicit_owner_close | 2,352 | 2,352 |
| awaiting_explicit_successor_adoption | 11,292 | 11,292 |
| enrollment_terminal | 2,600 | 2,720 |
| interrupted_registration_descriptor_lost | 618 | 662 |
| owner_restore_pending_provenance | 5,352 | 0 |
| restore_history_missing | 2,676 | 0 |
| settled_protocol_state | 31,019 | 31,493 |
| started_recovery_path_unproved | 146 | 146 |

### Terminal outcomes and targets from fault-free interruptions

The counts below apply separately to each restore setting. A direct outcome is the result of automatic reconciliation immediately after the interruption. A target may follow explicit commands. The de-enrollment terminal is the ordinary completed lifecycle. The started-window terminal occurs as a target after disposal, which is why counting only direct outcomes misses it.

| Interruption | Reason | Direct outcomes | Exit-target visits |
|---|---|---:|---:|
| host_restart_every_principal_state | enrollment_terminal | 480 | 720 |
| host_restart_every_principal_state | interrupted_registration_descriptor_lost | 36 | 36 |
| host_restart_every_principal_state | started_recovery_path_unproved | 0 | 14 |
| process_crash_local_sync_lost | interrupted_registration_descriptor_lost | 36 | 36 |
| process_crash_registration_prefix | interrupted_registration_descriptor_lost | 36 | 36 |

The table lists all realized hold exemptions by cause class and reason. There were zero unexplained exits. The source test caught all 49 deliberately altered protocol variants. Other focused observations include 18 two-process-crash nonce placements, four release rechecks, 32 JSON codec rows, 770 overlap states, 796 overlap edges, 234 edges reaching overlapping retirement requests, 12 taint field deletions and 17 second-restart placements.

## Candidate bindings

| File | SHA-256 |
|---|---|
| [src/upms/gateb_protocol.py](../../src/upms/gateb_protocol.py) | `cd49d025af92841b10e325b9c848cf45d4bd81c6bc22784b463fba6ad2d05d13` |
| [tests/test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `84907183a127debf11f841bc3993d1dab6b48e5a93f81033db64e3e19a957b40` |
| [src/upms/gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [tests/test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [ops-draft/upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [workplans/active/UPMS_Gate_B_Protocol_Model_Reachable_States_Round_6_2026-12-16.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_6_2026-12-16.md) | `e1cedd7a9ef764f72ee629d08f18409ec17320c5daec071a07acd93220637f22` |

## Runs and selection history

The two owned modules ran serially. The owner-tool tests live in the host module. The successful invocation used the local environment at `R/.dev/env` and a disposable output path for the protocol table.

```bash
PYTHONPATH=src:. UPMS_GATEB_PROTOCOL_TABLE=/tmp/upms-gateb-round6/reachable-attempt.md \
    timeout 900s nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol -f
bash -n ops-draft/upms-luks.sh
PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_host
```

All logs are in `R/.dev/wip/i16c/r28/`. Each starts with the HEAD, dirty-path count and SHA-256 bindings. The final host run exercised 70 boot, 32 retirement and 98 setup kill placements. Both final suite processes returned exit 0. I checked both numbered state ranges and predecessor order, and matched all six candidate hashes after table publication.

| Log | Result | SHA-256 |
|---|---|---|
| `protocol-3.log` | 23 tests passed in 651.542 s. Both restore sweeps completed. | `7346736dcf77d0b03321b4467ff6223a7463bf959ce2c1eb7f1a6a6fee2dc9f6` |
| `host-final.log` | Shell syntax check passed. 69 host/helper and owner-tool stub tests passed in 539.971 s. | `74b6ee0938514bc357ff64a93fca6a2b9daf38c6e770f6a1daea0e3cf7b079b7` |
| `host-initial.log` | Fixture source syntax error before runner discovery. Fixed string escaping in the synthetic manifest and command output. | `fb8f87de635bb195c8826d03b5a01431b7399729675efba3d89d2f0311d8b26c` |
| `host-retry.log` | 68 tests in 490.588 s, 16 failures. One stale format mutation, 14 reboot and recovery failures from the mock `lost+found` surviving a simulated reboot, and one teardown refusal at an unopened setup. Fixed the fixtures and added a durable owner mount intent before permitting teardown from a positively unexposed prefix. | `7ecb99b29c657fc9d1549653ebd4e8745c2edd04aa11b6134b7bec8092b2781c` |
| `protocol-1.log` | Fail-fast after 3 tests in 0.840 s, one failure. A nested subtest trapped the deliberate mutation failure before the outer mutation oracle could detect it. Corrected the oracle plumbing. | `2f6cf94105ec8ec68a25b9c12614a40bd696c5460d4c18372f836a666652eef5` |
| `protocol-2.log` | Fail-fast after 3 tests in 0.878 s, one error. The pre-barrier mutant returned a hold and the probe dereferenced its absent step. The probe now asserts that a continuation exists before checking the operation. | `2ca1c29326672e94c1ab25ea8a7ca382d5827e7bb3234605ff8c9b9239917476` |

The three protocol invocations used the same model source. After observing the two early results I corrected the two test-oracle defects and reran the complete suite. The two executable host runs used successive revision 7 tool sources. I required proof of a mount-free prefix and preserved refusal after mount intent, while fixing fixture behavior to represent unmount on reboot. The first host invocation reached no tests. The two complete restore settings inherit the round 5 schedule and OD-4. `restore_via_tool` was fixed by the owner before execution. `untracked` and 49 single-source mutations were counterfactuals. The reruns reused the deterministic fixtures and had no held-out evaluation.

The handoff remains at the D4 candidate boundary. Claude owns proposal 0.23, integration and independent cross-family review. The product owner retains the open decisions and exact-package ratification. Real Gate B adapter and host qualification, and Gate C binding and publication, remain outstanding.
