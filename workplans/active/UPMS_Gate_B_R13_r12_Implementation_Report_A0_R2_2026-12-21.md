# UPMS Gate B R13 r12 · Round A0 second repairs (A0-R2)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** The recheck behind it was also Claude's, and disposition r6 is unreviewed across model families. That review, of the disposition and of the code, is owed before anything here is bound.

Subject: `4fe6184`, as rechecked in `UPMS_Gate_B_R13_r12_Round_A0_R1_Claude_Recheck_2026-12-21.md`. The rule is disposition r6 §2, E-2a, E-3 and §5. The change is uncommitted, on `908215d`.

## 1. Outcome per point

I agree with every point. There is no SERIOUS CHALLENGE.

| Point | What changed | Witness |
|---|---|---|
| N-1 | A remote that is only read, as a restore's archive source or for marker reading, refuses only where it resolves to scratch. A written remote still refuses when unproved. A local target that is read keeps both refusals. | `test_U0_remote_that_resolves_to_scratch…`: a wrapper, a relative local path and a loop, each read and written, with scratch mounted and with the working directory on and off scratch. `test_U0_disable_marker_on_scratch…` now has a wrapper remote. |
| N-2 | Two leading slashes count as one in the given-path test. | `test_U0_given_path_with_two_leading_slashes_is_the_same_path` |
| N-3 | Not changed. Stated limit, §3. | None |
| N-4 | The refusal stays. The daemon's stop now logs `fenced reason=⟨reason⟩`. `refusal` admits only lower-case names there, so no path or secret can appear. A lost session still logs `fenced` alone. | `test_U0_serving_stop_logs_the_refusal_reason_and_no_path` |
| N-5 | Four cases added, no product change. | `test_U0_unproved_targets_alone_are_recorded_without_a_build`, `test_U0_entry_that_vanishes_during_the_scan…`, `test_U0_unreadable_scratch_mapping_is_not_an_absent_one`, `test_U0_a_remote_over_scratch_is_refused_before_the_build` |
| Check after the build | It uses the path as configured, links kept, so it sees a link re-pointed during the build. `scratch_refusal(t, dump)` itself would need the remote configuration passed through the build. | `test_U0_a_target_repointed_during_the_build_fails_alone`, now also with a link |

## 2. One more defect, found here and repaired

**F-A0R2-01 (Low).** Before a backup, a target's place was classified only after its links were resolved. X-1 also requires the given path to be outside every slot. A remote over the local disk, named through a link below a slot that leads outside, was therefore accepted and written. A local target of that kind was refused only after a full build. The classifier now gets the path as configured and resolves it itself. X-2c, an empty slot, would also have closed the consequence. Witness: the second path in `test_U0_a_remote_over_scratch_is_refused_before_the_build`.

## 3. Limits and open findings

| Item | Statement | Route |
|---|---|---|
| N-3, limit | If the device-mapper directory cannot be searched, every unenrolled admission refuses, even with no slot. The normal mode allows the search. | Accepted |
| N-4, limit | Beside a mounted scratch allocation, a looping link at the first level of a scanned directory stops the service. An ordinary dangling link does not. | Accepted; the log now says why |
| F-A0R2-02, Low | The enrolled classifier compares given paths without reducing leading slashes, so N-2 exists there too. | Part B, with F-A0-02 |
| F-A0R1-01 | Closed for unproved remotes by N-1. For places that resolve to scratch, the recheck agrees with the refusal on enrolled hosts. | Closed |

F-A0-01, F-A0-02, F-A0R1-02 and the limits in the A0-R1 report stand.

## 4. Checks

In a sandbox that blocks Unix sockets. Database modules used the harness's TCP mode (`UPMS_PG_TCP=1`). One test process ran at a time.

| Module | Tests | Result |
|---|---:|---|
| `test_gateb_routing` | 66 | Pass |
| `test_archive_ops` | 32 | Pass |
| `test_backup` | 114 | Pass |
| `test_restore` | 41 | Pass |
| `test_restore_assembly` | 44 | Pass, 25 skipped (sockets) |
| `test_daemon` | 34 | Pass, 4 skipped |

No other module was run on this change. The lead's full suite outside the sandbox is still needed. It should include the review mutant `c16cm4_watchdog_never_stops`, whose anchor moved.

**Mutants.** The 75 of A0-R1 were replayed, with six anchors updated, and 18 are new. Between them they hold all seven mutants of the recheck. All 93 are killed, and the unmutated control passes. The four that survived the recheck are now killed by the cases added for N-5. The table is in the round's `findings.md`.

One old expectation changed: a restore from a wrapper remote used to be refused beside scratch, and now passes (N-1). One anchor in `tests/review_mutants.py` moved with the log line. 36 other anchors there do not apply, as before.

## 5. Evidence and lineage

This round prepared source-level fixture evidence for rows U0 and A5 (C1). It produced no gate result. It ran no real mount or mapping, no real `crypt` remote, no enrolled or installed host, and nothing of the owner tool.

There is one design, derived from `4fe6184`. Nothing was changed after a test or mutant result: the tests passed on their first run, and no mutant survived. The criterion was the recheck's failing cases, disposition r6 and unchanged results elsewhere.

## 6. File hashes (SHA-256)

"Before" is `908215d`.

| File | Before | After |
|---|---|---|
| `src/upms/backup.py` | `c0682af6751006e5e78c0956b69f9d48b4586ae9070def8c5e01023955ab24a3` | `7d550b08f7dc8ffb49d551ebf81ac8b96766e1ff3705bc9acc547067cee4bdf1` |
| `src/upms/daemon.py` | `de1db34be5e78821d0b6def92954a59135aef377e52aed6030aee062007ed5d2` | `15dfcfc58aad742a18f24109341a5c7edd84adb17f2d9275f8d2c81d68e5eb43` |
| `src/upms/gateb_entry.py` | `c9e44467708de657997f7e84c67a4b525bec9e0c21b71482e016c49694ed919a` | `53fb65f01ca52329f0f128bff42bad4362617aa6cf75317ee07dd289a5c3469a` |
| `src/upms/restore_command.py` | `d9758786d26e92ac85ba75ebeaf97f59cf6f64b9a0cbea5576b848bf12c2ef5c` | `768c3a04a2c0db22c1455bf7f34edbccb2181889d9893ba348a67a30678ac13e` |
| `tests/review_mutants.py` | `777ce5283369a89f2ab6f6b1e36d579b4b1f2abc9030a2fc0723537ecabc2be7` | `ac226920321c1b3e63387d824ac582682f89e228dcebc0ddd6cc82c4a59334f2` |
| `tests/test_archive_ops.py` | `b8f521dc26216cede3484d543046d67ef578d131f47643864076b1ec514fa1ef` | `d3cdcf8eca9f482af5682f8166a0ebaad21a8221fb169b925f84f6f810dd60d6` |
| `tests/test_backup.py` | `c208a59d677420cfb4479090f96fafe19571e0208edabb03ed67d809e4586883` | `20978de733e8a69854a4f0e0c1df9ef6a1609470e5543fda6fad1138cddcf662` |
| `tests/test_gateb_routing.py` | `2c76985c5d35c4693b4dca550a69d8a6118d5fe141dfd72e1e1832ca15869639` | `6257ab308080d8caf326a57c6b55469fd9a3fe7a115d47cf4ef75b0ad5c69bf1` |
| `workplans/README.md` | `6633c87e1511bae587967bdee16f573d2a0377c6af2f69bbf8c1c13f9f9001f9` | `51a74d9f64011b717ed2a24b234f97c0462f9e271d25b771f2057711f99e9662` |
