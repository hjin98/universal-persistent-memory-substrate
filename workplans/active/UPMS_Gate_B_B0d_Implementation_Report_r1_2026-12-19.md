# UPMS Gate B B-0d implementation report, revision 1

19 December 2026 UTC · SSDP 7.2.1 · Codex · Part 1 at base `866468e9a2ac37bbaff9814576fcbfda05ec1801`

B-0d part 1 is ready for review with the successor workplan. The implementation is isolated in unenrolled fixtures. The mechanism uses POSIX record locks, fork-style placement, natural drain with refusal on population, and a synchronous owner-close executor. The model and its tests match the ratified bytes. No tracked files or installed entries changed. There were no Git writes and no sub-agents. The chosen default close cutoff is 10 monotonic seconds. It is an admission cutoff. Successor lock attempts are nonblocking. [Design](UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md) [D4 bindings](UPMS_Gate_B_B0d_D4_Amendment_Draft_r1_2026-12-19.md)

## Fixture evidence

| Witness | Realized outcome and boundary |
|---|---|
| C37a and C37b | With a successor first, O contended before making a prefix. Fresh O could proceed after handoff. With O first, S refused during a stalled empty observation and during a stall after unmount. The late zero authorized no change. Lock conflict returned without waiting for the owner. A missing reference sample also held. |
| C37c, C37d and W32a | Ten real SIGKILL cuts in the fixture executor covered the execution fence, model intent, both sides of unmount and mapper close, and both persistence steps of the result. Retry held with the exact prefix still present. Absence alone never completed. A failed direct close and an injected result-directory sync error also held. A live first executor blocked S until death. In the positive case, supplied 11i request state plus observed fixture effects led to the exact model completion. A new owner acquisition re-reported it and refused a substituted request. That is fixture mechanism and classifier credit. |
| C37e and C37f | The native clone syscall arguments were captured by a link-time stub. It verified exact flags, cgroup descriptor, fork-style exit signal and one denied call with no fallback. The real native pre-exec routine set cwd and the three pipe descriptors, then closed an intentionally inheritable FD. An actual fixture workload opened two pinned paths on separate handshakes. A descendant outlived its supervisor while supplied parent population held both actors. Key presence, denied or unverifiable placement, pin replacement and failed post-launch verification held. |
| C37g and ACT | The old helper was held before the cutover and a separate already-open old waiter rechecked after handoff. The old helper also refused a new retry after activation. Actual POSIX locks covered release and process death. A second socket with the same supplied instance key contended. A different instance key served as a positive control. Hash or mode mismatch, failed open probe and cutover interruption kept the ordinary permit held. |
| C37h | The fixture unmount required flags zero and verified that all actor pins had closed. Mapper close verified nondeferred operation. Owner exclusion survived across the sync and actual readback steps. On the S side, a foreign cwd held deletion. The launch barrier excluded launch attempts at effect, sync and readback. |
| W32b | Both boot classes crossed all four physical observations in the new producer prefilter. The three existing owner-fixture regressions independently checked immutable filesystem identity, readiness last and the interrupted-close priority. An earlier-boot absence reached accounting only. No physical close was credited on that route. |

The cgroup events and allocation topology in these tests are fixture observations. Actual `clone3` placement into a delegated kernel cgroup, service-account process reference collection, mounted file systems, mapper removal and durable media behavior remain unqualified. The native test runs the real `fchdir`, pipe setup, descriptor closure and exec. It uses a fixture creation seam so it cannot probe the real cgroup hierarchy. The owner fixture controls use its existing stub root. [D4 r7 witness allocations](UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md)

## Tests and sentinel

Used R's existing `.dev/env/bin` Python 3.12 on PATH and `PYTHONPATH=src`. Every test ran through `nice -n 19 python -m tests` with the committed fixture-host binding.

| Run | Result |
|---|---|
| Exact candidate, `tests.test_gateb_b0d`, `tests.test_gateb_lock` and the frozen `test_lifecycle_exclusion_at_readiness_and_use`, `test_selected_fence_loss_and_observed_open` and `test_project_owner_disposition_before_readiness` | **35 passed** in 2.557 s. This includes 24 B-0d selectors, 8 existing helper selectors and 3 model selectors. |
| Frozen `tests.test_gateb_protocol.TestGateBProtocol` with every selector except `test_z_exploration` | **54 passed** in 20.110 s. The inherited model counterfactual selector reported 112 caught labels and 110 distinct changed-source digests. |
| Frozen `tests.test_gateb_owner.Owner` selectors `test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last`, `test_W32b_W39a_G03d_G04_interrupted_open_full_producer_matrix` and `test_W31b_W32a_G03b_close_hold_precedes_open_cleanup_and_retry` | **3 passed** in 31.471 s. The owner tool ran only against its stub fixture roots. |
| B-0d single-edit mutants in fresh scratch source trees | **17 of 17 killed**. All exited 1 at a mechanism oracle. |

The passing runs cover **89 distinct selectors**. The three focused model selectors also ran in the 54-selector regression. The committed sentinel reported **zero real-host probes** in the completed runs and the mutation logs. The longer exploratory model run was stopped during the unchanged `test_z_exploration` sweep. No sweep result is claimed. Every model test outside that sweep was rerun to completion.

## Mutants killed

| ID | Scratch change | Discriminator |
|---|---|---|
| L1 | Replace POSIX record locking with flock. | After S death, the inherited open description kept O from taking the lifecycle lock. |
| L2 | Permit a second open and acquisition of the same inode in the same process. | The nested borrower was unexpectedly admitted. |
| L3 | Key the instance lock by socket. | An alternate socket bypassed the same-instance exclusion. |
| L4 | Drop the old-protocol seal requirement. | V8 admitted while the old actor was still active. |
| B1 | Add `CLONE_FILES` to the native flags. | The wrapped syscall saw a shared descriptor table flag. |
| B2 | Skip native descriptor closure. | The workload reported that it inherited the extra descriptor. |
| B3 | Skip the key-free gate. | The creation seam was called with the supplied live-key state. |
| B4 | Ignore parent population. | An actor proceeded after S death while the descendant survived. |
| S1 | Skip the last-use reference check. | The supervisor effect stopped refusing a foreign cwd. |
| C1 | Ignore a late observation. | O passed the deadline refusal test's late empty sample. |
| C2 | Ignore the surviving execution fence. | S admitted after the interrupted unmount. |
| C3 | Keep actor mount pins until after unmount. | The unmount seam detected a still-open pin. |
| C4 | Permit earlier-boot presence. | Usable, incomplete and ambiguous earlier mappings stopped refusing. |
| C5 | Omit the exact model completion publication. | The expected completion was missing after the close. |
| C6 | Request lazy unmount flags. | The unmount seam required flags zero. |
| C7 | Request deferred mapper removal. | The close seam required synchronous completion. |
| A1 | Accept a failed open probe. | The negative probe stopped holding activation. |

## Part 2 handoff

- Write the successor under Candidate 14 §7 and bind the reviewed artifact set and named fixture paths. Keep every R14 allocation. Enrolled M2 and E2, L-act, L3 through L6b, and W25 remain owner-paced according to that plan.
- Implement and qualify the real launcher and its permission, key, reference, path and capacity producers. Bind the stable instance key on all configured endpoints. Resolve N-4 and N-5 on the actual restore and worker paths. Install the external W01 check and qualify the v7 exclusion across reboot before L-act.
- Bind the direct non-lazy owner backend, actual revision 8 close publications, execution fence and exact completion recovery. Qualify durable readback and device topology. Admit a genuine W32 same-boot completion only through a lawful selected fixture prefix. Test W33 and the other reboot cuts in their assigned rows. Keep §B7.4/B4.7 held physical cases separate from restart accounting.
- Complete S-1 and the named errata. Preserve Q-1's READER full-demand obligation and the owner's §B7.2 exception. The next part needs an exact candidate reviewed as a package before owner ratification. [Candidate 14 §7](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#7-obligations-handed-to-the-successor-workplan) [Residuals](UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md#review-residuals)

## Result scope

The relevant evidence is the realized fixture interaction, the native child boundary, the frozen model classifiers and the scoped regression logs. No scientific output or Gate B live result was produced. Unexamined areas include installed integration, privileged cgroup and device behavior, real restart and mount identity change, power-loss durability, full READER demand, OD-2, OD-5, terminal removal and Gate C. No serious challenge to round 11i was required because both additional physical-close cases remain held. The root report records the trial lineage. [Root report](../../report.md)
