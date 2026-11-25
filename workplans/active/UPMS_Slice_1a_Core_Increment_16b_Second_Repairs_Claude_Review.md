# UPMS Slice 1a-core Increment 16b Second Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). The author is GPT-6.2 Sol (OpenAI), so this review comes from outside the author's model family.
- **Harness:** Claude Code (Agent SDK), as a subagent.
- **Date:** 24 November 2026. **Protocol:** SSDP 7.2.1.
- **Method:** read-only. I used file reads, grep, `sha256sum` and read-only `git` (`log`, `diff`, `status`). I ran no tests, compilers, PostgreSQL or mutants, and launched no agents.
- **Astra records:** I read Astra's round-two review, as the package permits. I read no round-three Astra record.
- **Subject:** `.dev/wt16b2`, branch `upms-increment-16b2`, `93ab241..5dcf8ef`. The worktree is clean, and the 15 changed files match the subject list.

## 2. Files and hashes checked

The request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b_Second_Repairs.md`, hashes to `c41b2b0129b108e5be1742c27d106ff2a334f0477bd557014dc95b986c626c86`, which matches. All 33 files in its §3 table match:

- `AGENTS.md` `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744`
- `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056`
- `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b_Repairs.md` `4ae28d34423c8a17de0cd04c874a7f2f42f6168b16d0202e6e99d9e2c44fef60`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Repairs_Claude_Review.md` `a74b584c9d37a1f565c186ad5ed766ead23962c9d3677fcd5ec48f98ded33a7d`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Repairs_Astra_Review.md` `59434e12625c042469e9261686d71012374efa9446972a7458b561b043ffdcb6`
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8`
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3`
- `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`
- `.dev/runs/s16br2/brief.md` `7ee733e443bfcdb4ffe48828992d9a90f743b6df15bbc1ffa585e84eb4ffbc40`
- `.dev/runs/s16br2/report.md` `2e2e82de99e12f5d3befc1f15406500a64909fbfb4ccc7a68ef2eba97eb78523`
- `.dev/wip/c16b/inplace.py` `acae88ea51b073deea71bd25f85afa2d9fc4ef30a43b93e6b9d6223430cf32c7`
- `.dev/wip/c14s/mutdriver.py` `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b`
- `.dev/wt16b2/src/upms/README.md` `5a2ab9ea149ff5f18e8b6a46985382c38c62caf3f7943e81b381a86ebf7ff5a8`
- `.dev/wt16b2/src/upms/archive.py` `71a4c2eee6120bca99ca740a04d50451bb59095e53f758d3c847cf1044609067`
- `.dev/wt16b2/src/upms/backup.py` `35e938460443dc542be2bbca05ea453680c8e2530a2e7524a988e2c4b5f87b3a`
- `.dev/wt16b2/src/upms/hostcheck.py` `2702e18cd58b332bb6431167b8a17d4a92678baef555083143d5ec1a48147966`
- `.dev/wt16b2/src/upms/replica_backup.py` `e3ac42c0471f033a3f3d8c93f06cb11e58459979dea37d6c03d463b06364b167`
- `.dev/wt16b2/src/upms/resources.py` `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5`
- `.dev/wt16b2/src/upms/restore_command.py` `ece4116daa4fba62bd292bf366e0ed0eb2f7b239c151974764bcf0d58ebae0c5`
- `.dev/wt16b2/tests/README.md` `218005a7c885787b93657a9c188f91a9cf4324f5aed4930634b3c2710395e13c`
- `.dev/wt16b2/tests/review_mutants.py` `3f34dcd9367255b060f0af2328e6d223c75c2a4a9253b09e663029d0979e9aba`
- `.dev/wt16b2/tests/test_increment16b.py` `9b4704e13aa05d3e8c1f28d326a0daf72652388961663e37d2d786cd0e6216d5`
- `.dev/wt16b2/tests/test_increment16b_db.py` `7ccaf99949796321e2a3bb27aa83d484092ee7c321fed1c1617effc89f5d0ebc`
- `.dev/wt16b2/tools/egress/README.md` `6e618e6bbfd2cba169ef91bbd3d2290ad71339376c69c8ab87359090b0d73310`
- `.dev/wt16b2/tools/egress/guard.c` `6733497b89888104941e6b94d607c95a128b7101d1ef9244254291e691cbb795`
- `.dev/wt16b2/tools/hostcheck/README.md` `e161e65201d3c4486f7c33b7fc30dec23d9a7ab40d0e4123d1cfa8b3a25adc52`
- `.dev/wt16b2/tools/hostcheck/upms_hostcheck.py` `efea55a61ead7821ec57c959d47816205445de2198b5dcbb2bfe6a561e42d6e2`
- `.dev/wt16b2/src/upms/committer.py` `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276`
- `.dev/wt16b2/src/upms/worker.py` `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef`
- `.dev/wt16b2/src/upms/recovery_log.py` `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4`
- `.dev/wt16b2/tests/base.py` `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a`

## 3. SERIOUS CHALLENGES

There is none new. SC-I16B-01 (X6, the age-sweep share) and SC-I16B-02 (the 1 MiB deletion manifest bound) remain implementation limits, as all earlier reviews dispositioned them. The readings still state both truthfully.

## 4. Disposition of the round-two findings

### N1 (Medium, fail-closed: sample age counted from the walk's start): repaired, with a narrow residual (R1)

- `resources.py:38-40` now stamps the sample at walk completion (`finished`).
- Startup refreshes and checks immediately (`daemon.py:2068-2069`), so a slow walk can no longer refuse startup.
- No walk duration now makes every sample stale on arrival, so permanent refusal is gone.
- `walk_seconds` is reported in `upms status`, and `test_W18_slow_walk_has_fresh_age_and_reports_duration` covers a 2.5 s walk.
- **Can a sample now be too old?** It can predate publication by up to its walk time, so uncharged writes can lag by up to W + 3 s. Writes charged after the walk began are still retained, because the `completed` counter is captured at walk start, so they are not under-counted. I-186 states this rule truthfully.
- **Residual:** see R1.

### N2 (Low: host-check report bounds): repaired, with a narrow residual (R2)

- The exchange deadline now starts after the supervisor's `ready` line. Readiness has its own 10 s bound (`hostcheck.py:241-246`).
- On-demand requests made during a run wait two intervals (`hostcheck.py:86-90`).
- The new tests cover both: `exchange_deadline_begins_after_supervisor_ready`, and `request_during_stalled_run_keeps_completed_findings`, which keeps eight completed checks and marks only the stalled one.
- A wedged supervisor is not hidden: it still yields "supervisor unavailable".
- **Residual:** see R2.

### N3 (Low: a descendant's own seccomp filter could hide an attempt): repaired

- `guard.c` now reports `SYS_seccomp` and `prctl` with `args[0] == PR_SET_SECCOMP`; all other `prctl` calls are allowed. I checked the jump arithmetic: a non-`prctl` call skips four instructions and lands on the `getppid` probe, with the accumulator still holding the syscall number.
- The guard's own `seccomp` and `prctl` calls run before the filter exists, and its supervisor is unfiltered.
- The new test installs a filter through both APIs in a descendant that its parent reaps, and expects exit 126 with `denied_syscalls=1`.
- What remains is disclosed in the guard's README: masking by an outer sandbox, and Unix-socket proxies.

### F-I16BR-A01 (Astra, Medium: archive snapshot admission kept a private, stale sample): repaired

- `Admission.sampled(writes_dir, disk)` (`archive.py:291-338`) now reads the shared `Disk`: its current sample, outstanding charges and a fresh `statvfs`.
- A stale or unavailable sample is refused as `archive_failed{disk_reserve}`.
- Each staged write charges its actual bytes through `Disk.staging(..., inside=)`.
- Callers wire in the shared disk:
  - `backup.Writer` passes `committer.disk`;
  - `replica_backup` passes the shared disk, with no walk under the commit lock;
  - `restore_command._guard_stopped` runs a sampler for the job, which has no daemon.
- I checked that the orderly-shutdown archive runs before `shutdown()` sets `_stop`, so the monitor is still sampling during it.
- `test_W18_archive_next_payload_refuses_after_shared_sample_observes_other_writer` reproduces Astra's trajectory and refuses before the payload write. `refuses_unavailable_and_stale_samples` covers expiry.
- **Observation:** see O1 in §5.

### F-I16BR-A02 (Astra, Medium: timeout recovery destroyed pending-child collection): repaired

- On failure the daemon no longer kills the supervisor. `_collect` closes the pipes and reaps the supervisor in a thread.
- The checker's new `serve()` (`upms_hostcheck.py:844`) handles a closed channel without dropping its duty:
  - It exits its loop on EOF or `BrokenPipeError`; Python ignores SIGPIPE, so the write raises rather than killing the process.
  - Its non-daemon reaper threads keep it alive while they wait.
  - Its `finally` block does a blocking `waitpid` on every `UNCOLLECTED` process.
- `_unavailable()` carries the pending-child disclosure forward when the previous report had one.
- `test_HC1_retired_supervisor_reaps_its_real_pending_child` uses a real forked child: it retires the channel, verifies that the replacement serves, then verifies that the retired supervisor collects the child and exits 0.
- **Limit:** a pending child that arises in the very run whose report is lost cannot be disclosed, because the daemon never learns of it. This is inherent.

### F-I16BR-A03 (Astra, Medium evidence limit: the runner could record unittest's summary line): repaired

- `attribution()` now cuts each block at unittest's run summary and takes the failing intended test's exception line from that block.
- A row whose intended failures are only compiler or setup errors (`CalledProcessError`, missing `cc`) is classed "setup failure (not a kill)".
- The record binds the unmutated `guard.c` and `test_increment16b.py` hashes, and states that skips count as survival.
- **Residual (Low, documented choice):** a `TimeoutExpired` in an intended test is classed as a kill. Its line is recorded, so it can be checked. For a native guard mutant, a hang is a behavioral change, so I accept this.

## 5. New findings

### R1 · Low: refusal windows remain when a walk takes more than 2 s

- **Location:** `daemon.py:1702-1707` (refresh, then wait `DISK_INTERVAL`) with `resources.py:72` (age over 3 s is stale).
- **Counterexample:**
  1. A sample is published at time f. It is valid until f+3.
  2. The next walk starts at f+1 and publishes at f+1+W.
  3. For any W > 2 s, nonessential ingestion is refused for W−2 s of every W+1 s cycle: for example, 1 s in 4 at W = 3 s.
  4. W stays unmeasured at the envelope. Archive staging doubles the file count, and a cold page cache slows each walk.
- This is fail-closed and now visible through `walk_seconds`.
- **Bounded repair:** while a refresh is in progress, extend the previous sample's validity by that walk's elapsed time. This keeps the lag at or below 3 s + W, the same as now. Add a test of two consecutive slow walks.

### R2 · Low: the on-demand wait omits readiness when a respawn is due

- **Location:** `hostcheck.py:86-90` against `:241-246`. `check()` cannot see that `_serve`'s local `process` is `None` after a retirement, so it waits only `runs × REPORT_TIMEOUT` (5.7 s).
- **Counterexample:**
  1. After any retirement, the next run must spawn a supervisor, wait for its readiness, then run the checks.
  2. If one check stalls, the checker reports at about 5.2 s after readiness.
  3. An owner request that triggers this run therefore gets all checks `UNKNOWN`, "supervisor unavailable", whenever spawn plus readiness exceeds about 0.5 s. That is plausible under load: interpreter start plus compiling the checker under `-B`.
  4. Meanwhile the supervisor is healthy and eight checks completed.
- This is safe (UNKNOWN, never OK).
- **Bounded repair:** keep a flag for a pending respawn and add `READY_TIMEOUT` to the wait when it is set.

### O1 · Observation, not a finding: post-snapshot archive writes are not charged to the shared sampler

- **Location:** `archive.py:597-642`.
- After the snapshot transaction, archive steps 3 onward (keys, log, config, manifest, stream, cipher) still use the plain walking `Admission`, outside any lock or transaction. Their writes are not charged to the shared `Disk`.
- **Consequence:** ingestion admitted during the next sampling lag cannot see bytes the archive has just admitted. The overrun is bounded by the ingestion volume within that lag, and the "other writers" clause of I-186 covers it.
- **Possible repair:** charging the stream and cipher writes through `Admission.staging` with the shared disk would close it.

### O2 · Evidence note: the host checker's 95 mutants need a rerun

- `tools/hostcheck/upms_hostcheck.py` changed this round (`serve()`, the readiness line, the write loop, and the `finally` collection).
- None of the 95 mutant anchors in `mutants.py` touch these regions, and the checker's unit tests and mutant harness are unchanged.
- HC-1 binds the mutant run to the checker's bytes. Sol reports the 196 checker unit tests passing but did not run the 95-mutant campaign, and no retained run exists.
- **Recommendation:** rerun `tools/hostcheck/mutants.py` at `5dcf8ef` and retain it. This also closes the residual of round one's C12.

## 6. Regression check

**Lock order and walks:**
- `Disk.lock` is never held while acquiring `_commit_lock`.
- Capture, index publication and replica snapshot staging take `Disk.lock` under the commit lock without walking.
- The monitor's walk takes no lock.

**`Admission.staging`:**
- It requires the headroom twice: once in `Admission`, once in `Disk._require`. This is harmless.
- Writes outside the allocation are also gated by the allocation side. This is conservative, and correct for nonessential archives.

**Retired supervisors:**
- They exit after their current run, or when their reapers finish.
- The daemon reaps each one in a thread.

**Fixtures and mutants:**
- Direct-handler fixtures still pin the disk clock, as round two noted, so they cannot show sampling cadence.
- The inventory now holds 78 mutants: 42 `c16b_`, 26 `c16br1_` and 10 `c16br2_`, split 69 class-scoped and 9 `guard.c`. This matches the request.

**Host masking:** the compat, netlink, declared-role and filter-installation tests skip on hosts that mask those calls. Their mutants then stay unverified, not killed. The request now says so.

## 7. Decision

**PASS for increment 16b within its stated scope, conditional on the request's conditions:**
- the whole suite passes at `5dcf8ef`;
- every mutant is killed by its intended test, with skipped-test mutants reported as unverified.

**Recommended before W-18 and HC-1 evidence:** rerun and retain the host checker's 95 mutants at `5dcf8ef` (O2).

**What I checked:**
- the full subject diff: `resources.py`, `archive.py`, `backup.py`, `replica_backup.py`, `restore_command.py`, `hostcheck.py`, `upms_hostcheck.py` and `guard.c`, including the filter's jump arithmetic;
- the new and changed tests, the 10 `c16br2_` definitions and the revised runner;
- readings I-186, I-187, I-189 and I-190, and the inventories;
- every round-two finding from both reviews, against D4 0.51 §§14.5, 16 and 16.1, profile 0.60 §3.1 and §3.4, and evidence HC-1 and W-18.

**Why PASS:** Astra's A01 and A02 each had a concrete trajectory, and both now have discriminating tests. N1, N2 and N3 are repaired. The remaining items, R1 and R2, are Low and fail-closed; they are stated as limits with bounded repairs.

## 8. Closing questions

- **Material findings:** R1 and R2 (Low), observation O1 and evidence note O2. Every round-two finding is dispositioned in §4. I launched no agents.
- **Realized results:** I produced and ran none. I reviewed Sol's report as author-reported evidence. It records a focused offline suite of 50 tests with 4 capability skips, 196 checker tests, the 10 new and 5 prior mutants failing at their intended assertions, and 820 mutant anchors passing preflight.
  - **Null envelope:** I found no anomaly in that report.
  - **Not examined:** the `5dcf8ef` suite and mutant runs, which are pending; walk durations at the pilot envelope; kernels that expose the masked notifications; and the checker's 95-mutant campaign.
  - I prepared no gate evidence.
- **Variants:** I evaluated none. I selected no analysis, model or parameter variant. The package's mutant variants are reviewed lineage, not runs of mine.
- **Tensions against accepted D1/D2 authority:** none of this round's judgments relies on D1 or D2. They rest on D4 and the profile. My earlier reliance on D2 1.11 §8 for SC-I16B-01 is unchanged.
  - **Round one:** I searched the semantic history, the workplan, workplan candidate 1's Astra review, Owner Questions 13 and the owner-decision listing, and found no recorded tension.
  - **Astra's report:** her round-two review lists further entries, which I report as her claims, not checked by me:
    - the open increment-9 delta and cadence challenges;
    - the open language-tagging cost finding;
    - editorial debts F-D122-01 and F625-01.
  - **Reach:** external trackers and round-three Astra records were outside my reach.
