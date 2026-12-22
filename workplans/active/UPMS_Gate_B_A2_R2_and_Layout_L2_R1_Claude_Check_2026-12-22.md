# UPMS Gate B · Round A2 repairs R2 and layout L2 R1 · Claude check

22 December 2026 · SSDP 7.2.1 · D4 implementation review of commit `28c078c` against `7a60231`

A Claude review agent (Opus 5.6, `claude-opus-5-6`) wrote this record. Codex (GPT-6.2 Sol) wrote the code, so the review crosses model families for the code. Claude agents wrote the findings that this round answers. This is not an independent opinion of those.

## 1. Verdicts, for fixture binding

| Subject | Verdict |
|---|---|
| **A2 R2** | **PASS** |
| **L2 R1** | **PASS** |

- **Findings:** none. No SERIOUS CHALLENGE.
- **Before binding:** no repair. Two results are still needed from a run outside my sandbox: the unchanged `test_A10_T7_adoption_and_readiness_are_separate`, which opens a Unix socket, and the full suite on the merged commit. Each report ran its own tree before the merge, so neither covers the merged one.
- **Can wait:** nothing new. The limits that the A2 R2 report states stay open: a teardown latched before a reboot stays held, and removing an unrecorded backing needs an owner decision.
- **Installed holds:** none is weakened.

## 2. Answers

### Question 1: is each finding answered?

Yes, all of them in full.

| Finding | Result |
|---|---|
| F-A2R1-01 | Answered. The test latches a teardown, kills it, adds an unrecorded `diag.img`, and requires the exact refusal with nothing changed. The finding asked for one name. |
| F-A2R1-02 | Answered. Root cases for all three roles in adoption, `lost+found` for all three at S6, one wrong name in all seven scopes, a second scope at S3, and `verify` in host readiness. |
| F-A2R1-03 | Answered, including the two rows that could wait for part B. |
| F-A2R1-04 | Answered. See question 3. |
| F-A2R1-05 | Answered. Both limits are in the report. |
| F-R2L2-02 | Answered. Each of the three edits now fails a test. |
| F-R2L2-03 | Answered. Both orders are in the report. I confirmed the owner tool's order by reading. I did not run the `enroll` and reconcile order again. |
| F-R2L2-04 | Answered. One helper holds the rule. |

### Question 2: the one helper

**It changes nothing for either caller.** I loaded the old and the new module and compared them over 25,088 combinations. In each one I compared the exception type, its text and reason, and the order of the device observations. All were identical.

- The combinations cover eight socket paths (outside, in a slot, through a link, relative, missing, in a link loop), an empty and a filled device set, a matching and a different path device, six kinds of exception from each of the two device readers, three owner directories, and five states of the known devices.
- The device readers were replaced by controlled ones. The path checks were real.
- **Empty device set:** the socket check still does not probe the path. The full check still does, so an unreadable path still raises there.
- **Exceptions:** the socket caller still turns `OSError`, `ValueError` and `RuntimeError` into `target_allocation_unproved`. The full check still lets them through to its own callers.

### Question 3: `mount_id`

**Every caller ends in a refusal, and each reason is acceptable.** I made the reply fail at the first call from each distinct call path in `setup`, `open` after a reboot, `open` in the same boot, `status` and `teardown`. That is 24 call paths. I ran each with the old and the new error.

| Call paths | Before | Now |
|---:|---|---|
| 9 | Raw `HostUnknown`, a traceback: adoption (2), provisioning (2), replay (4), teardown layout check (1) | `scratch_adoption_unattributed` in adoption, `scratch_scope_unproved` elsewhere |
| 11 | A refusal | The same refusal, same text |
| 4 | A readiness refusal: `status` (1), and the readiness reads inside `open` and `setup` (3) | Still a refusal. The text now ends in `scratch_scope_unproved`, not in the reader's own detail. |

- No command completed. The saved records compared the same way, and the ready marker had the same state, with the old and the new error.
- For `status`, the old error could not be reproduced in the fixture, because the fixture does not load the host module there. That "before" entry is by reading. On an installed host the UUID check loads the module first.
- **Callers that do not deal with scratch.** The process census compares the root mount of each process, and the pin of the cgroup parent also reads a mount ID. Both already catch either error and give their own reason. For the census the final reason is `scratch_last_use_unproved`, before and now. I ran the census. The cgroup pin is by reading.
- **By reading only:** the slot check of each ancestor (installed branch), the walk of entries below a scope, and first enrollment. The first two sit inside handlers that catch both errors. Enrollment now ends in a plain refusal.
- **One small cost, not a finding.** `status` and the three reads above no longer show what was wrong with the reply. The UUID reader already behaves this way.

### Question 4: do the new tests fail when the guard is removed?

Yes. 14 single edits, each alone in a small private copy, and all 14 were caught. The host-module edit also updated its pin.

| Edit | Test that caught it |
|---|---|
| Adoption ignores the byte charge | A10/T7, without its socket case |
| A latched teardown retry skips the backing check | Teardown test. The refusal came late, as `untrusted backing: diag`. |
| Adoption does not check the root of `diag` | Adoption root test |
| Replay does not check the root of `decompress` | Replay edge test |
| No name rule in `scope-tmp` | Adoption name test |
| No S3 charge comparison for `scope-verifier` | Provisioning test |
| `mount_id` passes `HostUnknown` through | Malformed reply test |
| Host readiness skips the scopes of `verify` | T4 prepare test |
| Socket check sees the instance device only | Scratch alias test |
| Socket check sees the scratch devices only | Instance alias tests (2) |
| Device of the socket, not of its parent | Outward link test |
| Check also on a host that is not enrolled | Unenrolled start test |
| Full check does not probe with an empty device set | Helper test |
| Socket check probes with an empty device set | Helper test |

Seven of these repeat an edit from the reports. The other seven are my own, mostly the same guard at another role or scope.

### Question 5: the reports' claims

I found no wrong claim.

- The tables add up: 9 modules and 410 tests in A2 R2; 81 modules, 2383 tests, 8 skips and 2 expected failures in L2 R1.
- All old and new file digests match. Reversing the product diff gives the two old digests. All 14 owner-tool pins match. `gateb_entry.py` is seven lines shorter.
- The `mount_id` change is the only product change of A2 R2.
- I could not check the logs, the counts themselves, the mount capability mistake that L2 R1 describes, or the runs with Unix sockets.

## 3. What I ran

All runs used TCP, at low priority, with at most two test processes at a time.

| Run | Tests | Result |
|---|---:|---|
| Changed layout and recovery tests, delivered code | 6 | Passed |
| Changed A2 tests, delivered code | 9 | 8 passed. The A10/T7 test had 9 errors, because my sandbox blocks Unix sockets. |
| A10/T7 in a private copy without its socket case | 1 | Passed. This includes the new byte-charge case. |
| 14 single edits | 20 | Every edit caught |
| Mount-ID probe | 1 | Passed: 5 plain runs and 48 runs with a failing reply |
| Old and new helper compared | none | 25,088 combinations, all identical |

One start of the probe ran no test, because my copy lacked three test folders. I completed the copy and ran it again.

## 4. Inputs

| File | SHA-256 |
|---|---|
| `review-evidence/product.diff` | `42844d31f27da52818a3891674a3f0d503968e4441a8afe808001f0566cd22e3` |
| `review-evidence/tests.diff` | `5ca0dac34c49fb712653b5fb11ed7d9ee2eda03083ee9c6fef89bd7fe3f971a3` |
| `ops-draft/upms-luks.sh` | `ab6a2255ae786b9dd0bbe4db4533733838b980479133096592a3273b655cd59b` |
| `src/upms/gateb_entry.py` | `9f094c3e409fc45f8016fbed267f84d2feb13617aaffbed0ade6ce2d676cae07` |
| `src/upms/gateb_host.py` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` |
| `tests/test_gateb_integration.py` | `67741eb2669e2ffdff124015530728c165281ec70d7d1a053036b67b62ceb87c` |
| `tests/test_gateb_recovery.py` | `b0948f5f7508efb9d84451e8168546f057b5bc90132214fcc8f884129d37640c` |
| `tests/test_gateb_routing.py` | `75bc53b667cb4b339ceed89e26be1c29e1efe0a99a8730e02970bcdb025561d6` |
| `tests/test_gateb_scope_a2.py` | `0bba19f59e6aa0cf0cb0595a39bdaebf1b0756337e4690d1a8124039143dac66` |
| Report A2 R2 | `d7e2dce0fb1e57d722b0cf8d2719961c0fe3e5562e9148a55bd75c433c69baca` |
| Report L2 R1 | `3c156640973300555c8ad51e73e02ceebc6672da2a7ad8d148ca75d1cc564b19` |
| A2 R1 review | `5654efb2a0ef15112c4ae0e49754025dee783185718ee9a8fe1ebb86d67610c6` |
| A1 R2 and L2 review | `6863e7c480144ca8e5b15c3a0d08f9e15e6e070461feb7961464a157a97c533c` |
| Layout r5 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |

## 5. Not examined

- Any installed run, real mount, LUKS volume, quota, crash or reboot. The installed branch of the owner tool runs in the fixture only where a test calls the reader directly.
- Whole modules and the full suite, which the brief left to the run on this host.
- The Unix socket case of A10/T7.
- The reports' logs, which were not in the folder.
- r12 and disposition r7 beyond the lines on mount IDs and on hosts that are not enrolled. I did not check r12 again in full.

## 6. Closing questions

- **Material findings:** none. I launched no agents and no other models.
- **Realized results and gate evidence:** yes. I produced fixture results and reviewed the implementer's reports as evidence for fixture binding. I examined the two diffs, both callers of the helper, the callers of `mount_id`, the changed tests, the pins and layout r5 §4.6. Section 5 lists what I did not examine. No scientific results were involved.
- **Variants:** yes. One product version was reviewed, and compared with its predecessor. The 14 single edits are test edits and never candidates. I chose them all before I ran any, one or more for each guard the round names. Nothing was changed after results came in, except that I completed the test copy.
- **Recorded tensions:** I searched the Gate B records on R13, the layout and round A1 in the active workplans for "SERIOUS CHALLENGE", mount-ID rules and rule E-1. Many files contain the first term; I read the passages in the two earlier reviews and the two reports, not all the others. I found no recorded tension that contradicts §4.6 or E-1. Not reached: archived workplans (the folder is empty in the export), owner conversations and records outside the export.
