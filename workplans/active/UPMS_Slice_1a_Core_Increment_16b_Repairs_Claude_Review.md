# UPMS Slice 1a-core Increment 16b Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). The author is GPT-6.2 Sol (OpenAI), so this review is from outside the author's family.
- **Harness:** Claude Code (Agent SDK), as a subagent.
- **Date:** 24 November 2026.
- **Protocol:** SSDP 7.2.1.
- **Method:** read-only. I used file reads, grep, `sha256sum` and read-only `git` (`log`, `diff`, `show --stat`, `status`). I ran no tests, compilers, PostgreSQL or mutants, and launched no agents. I read Astra's round-one review, as the package permits, and no round-two Astra record.
- **Subject:** `.dev/wt16b`, `1b2b91a..93ab241`. `1b2b91a` adds only the round-one result records: the ea7fa9b whole suite OK with 1 skip, and the 42 `c16b_` kills.

## 2. Files and hashes checked

The round-two request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b_Repairs.md`, has SHA-256 `4ae28d34423c8a17de0cd04c874a7f2f42f6168b16d0202e6e99d9e2c44fef60`, which matches. All 37 files in its §3 table match:

- `AGENTS.md` `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744`
- `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67`
- `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056`
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8`
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3`
- `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`
- `.dev/runs/s16br1/brief.md` `d05e060e8fc500128afe98ea2e31879ccf9d52268fdbe0b912b8b34870919a17`
- `.dev/runs/s16br1/report.md` `dd01071d83843a0b23668ed0719e9c33e62b2d9e8044e5476fb24eec6381d9ed`
- `.dev/wip/c16b/inplace.py` `978b381276d18796dbb38393afd786f3d7cfdb07619afa666204821a3126ff16`
- `.dev/wip/c14s/mutdriver.py` `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b`
- `.dev/wt16b/src/upms/README.md` `cedc5308bbe37e3a9154b7710c85472ffcbf6db50fb2b3550f354ab9eb439dbc`
- `.dev/wt16b/src/upms/archive.py` `09b4da3dd133ae7d25f08a31f16d18460d3fa160f1e903d97739327c12f2583c`
- `.dev/wt16b/src/upms/capture.py` `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c`
- `.dev/wt16b/src/upms/coordination.py` `bd31d6690e6a62f5f6ac0ff92cea7cbeb10a8d75b1be9559c598734a20ee0157`
- `.dev/wt16b/src/upms/daemon.py` `5a9075dbeb3429ec50d34356d274c90a5fc7fcfc7ac1532c29900d2264496d07`
- `.dev/wt16b/src/upms/deletion.py` `3e836fa1b2c3c0149bcf0f76eeafeeda872170bb991c786270657f62f52e7afe`
- `.dev/wt16b/src/upms/errors.py` `80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d`
- `.dev/wt16b/src/upms/hostcheck.py` `6d13bf2bffd8f2106bc99885c0dc6b6fd3fe84785f88070eea86912c1bbe1de4`
- `.dev/wt16b/src/upms/index_jobs.py` `5fb2b51d3533b53c05139b9279160908eb3550e67b2d70e8d9d4e2667813567c`
- `.dev/wt16b/src/upms/replica_backup.py` `1730cb7c0d1298e64b6cd8442eb00eff88f84b1203c61a1c4155c5968cd8e871`
- `.dev/wt16b/src/upms/resources.py` `df0c0f9b75875decd6395b0c08499449292bb90d9b6a893cf6cf765477157e53`
- `.dev/wt16b/tests/README.md` `63ed0ba3321c137b56d5797ac83198e6ccabb98267d8a21502d0f23d0075f70f`
- `.dev/wt16b/tests/review_mutants.py` `e9f169511e1bc71c9ca3a61c03fe8d01236f2b868e2d6ff82dc0f6e08ef8d3b8`
- `.dev/wt16b/tests/test_daemon.py` `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1`
- `.dev/wt16b/tests/test_increment16b.py` `ffb5ab426b41b08f4687de639d34c73852c18d3a1514b4ae7e906ae72bd5bec0`
- `.dev/wt16b/tests/test_increment16b_db.py` `040025d63ff82452f4fb6d0f9b6a80b80c107b26ae10cfac423e2297b02e7d8c`
- `.dev/wt16b/tests/test_replica.py` `40935e9bfad8eb604d6894390a09aff20a7689e64bb4727663db25070e64d934`
- `.dev/wt16b/tests/test_restore_assembly.py` `f9026c55351c191d62c6c9d9e8cf1f795b1e2471d37b495cd87c73d02e880d84`
- `.dev/wt16b/tests/test_session_capture.py` `f221e371ca0a50cc483e1ed4c879e8f0223cff044fa857418400f9df92211d54`
- `.dev/wt16b/tools/egress/README.md` `1118b7ce4771ea2c37b9f9d7865d7884386628460781ab3816e6aaec3df3e0d1`
- `.dev/wt16b/tools/egress/guard.c` `e7cec1432e20c5283787860bc41b9dfaf953c87fc8f6fb7df7dadcd68a478417`
- `.dev/wt16b/tools/hostcheck/README.md` `65c3faaafe7fcd5ffa8cb0ac630abc2e0fffc865437ad4ecc9c0d7edb53065fd`
- `.dev/wt16b/src/upms/committer.py` `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276`
- `.dev/wt16b/src/upms/worker.py` `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef`
- `.dev/wt16b/src/upms/recovery_log.py` `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4`
- `.dev/wt16b/tests/base.py` `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a`

**Other facts checked:**
- `git diff --stat 1b2b91a 93ab241` lists exactly the 22 subject files above.
- `tools/hostcheck/upms_hostcheck.py` is unchanged in this round; only its README changed.

## 3. SERIOUS CHALLENGES

**None new.** SC-I16B-01 and SC-I16B-02 stay as both round-one reviews dispositioned them. Neither is a defect in accepted authority; both are implementation limits, with an evidence-measurement clarification for X6.

The repaired records state both truthfully, with nothing claimed beyond them:
- the SC-I16B-01 paragraph names the scheduling unit and the ten-minute accounting owed by 16c;
- the SC-I16B-02 paragraph keeps BULK-1, X5 and T84 open at the corpus envelope and routes the representation to D4.

## 4. Disposition of the round-one findings

### Astra's findings

**F-I16B-A01 (a denied ABI call in a descendant could leave the case successful): repaired.**
- `guard.c:35` now notifies instead of `KILL_PROCESS` for any non-x86-64 architecture, so compat calls (`int 0x80`, `sysenter`) are counted. x32 (bit 30) was already notified.
- No path in the filter kills a process any more. A denial is counted by the supervisor before the call returns `EPERM`, so a parent that reaps its own child can no longer hide it.
- The new test `test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` (`test_increment16b.py`) has the parent consume the child's status and exit 0, as Astra asked.
- Residuals: see N3, and the run caveat in §6 (the compat subtest skips on hosts that mask compat).

**F-I16B-A02 (no startup disk margin): repaired.**
- `resources.py` `require_startup` refuses when `free < max(0, allocation − size) + reserve_for(allocation)`, which is the literal reading of profile §3.4.
- A missing or stale sample, or a failing `statvfs`, is refused with `disk_reserve{reason: measurement_unavailable}`.
- `daemon.py:2068-2069` runs the check after `inst.start()` and before `Daemon`/`bind`, so the daemon refuses before it serves. The `Instance` is closed on refusal; the test asserts `close` and that `Daemon` is never constructed.
- The test covers Astra's interval: host space above the ingestion reserve but below the startup margin, then accepted one byte higher.
- The host check stays advisory.
- See N1 for how this interacts with walk duration.

**F-I16B-A03 (index publication skipped disk admission): repaired.**
- `index_jobs.py` `publish_` calls `disk.require()` after `_check_barrier` and before any segment mutation, and this uses no tree walk.
- A refusal rolls back. The worker's existing failure path removes the staged body.
- `test_X25_publication_rechecks_capacity_after_staging_and_allows_retry` breaks the reserve between staging and publication, checks that `canonical.segment` and `serving.e1_body` hold no row, then retries to `published`.
- Purge does not use `IndexJobs`, so its bypass is intact.

**F-I16B-A04 (the in-place runner had no control or attribution): repaired for its stated purpose.**
- The revised `.dev/wip/c16b/inplace.py` compiles every run, the control included, from a fresh copy named by `UPMS_MUTANT_EGRESS_TOOLS`; the repository's file is never edited.
- It refuses to run mutants if the unchanged control fails.
- It requires each anchor to match exactly once.
- It records each kill's failing intended test and its last exception line.
- **Remaining limit:**
  - **Skips:** a control that passes with skipped tests still counts as a pass. A mutant aimed at a skipped test then shows as "survived". That is reported honestly, but it is not a kill.
  - **Compile failures:** a mutant that fails to compile is counted as a kill. Its attribution line makes this visible.

### My round-one findings

**C01 (a data-directory walk on every admission, including under the commit lock): repaired as stated, with a new consequence (N1).**
- `Disk.refresh` walks off-lock. Only the 1 s monitor and startup call it.
- Live admission (`_status`) uses the cached size plus in-flight and completed charges, and the volume side is a fresh `statvfs`.
- Capture's in-transaction recheck, coordination, index staging and publication now take `Disk.lock` only, with no walk. There is no lock-order cycle: `Disk.lock` never takes `_commit_lock`.
- `test_W18_capture_and_index_admission_do_not_walk_the_tree` asserts that one walk happens and that `_commit_lock` is not held during it.
- Archive and physical-base snapshots sample before their transaction or the commit lock (I-189).
- **Accounting:**
  - Charges complete before the walk starts are retired; later ones stay, so charged writes can only be over-counted.
  - Uncharged writes (PostgreSQL WAL and TOAST, logs, other writers) lag by at most the sample age plus the walk time. I-186 discloses this, and it is small next to a 12.8 GiB reserve.
  - Ingestion fails closed on a stale or absent sample. It does not admit below the reserve except within that disclosed lag.

**C02 (a vanished directory spoiled the walk): repaired.** `archive.py:268-277` ignores `FileNotFoundError` and `NotADirectoryError` and still raises other errors. The test covers both directions.

**C03 = A02: repaired.**

**C04 / SC-I16B-02 (the 1 MiB deletion entry ceiling): recorded as a limit, as decided.**
- `test_BULK1_X5_T84_manifest_above_one_mib_refuses_without_acknowledgement` inflates the units just above 1 MiB through `_fresh`. The digest is unchanged, so it reaches the size check.
- The test asserts the typed refusal, no right, no log advance, and no deletion or tombstone row.
- The README keeps BULK-1, X5 and T84 open at the envelope.

**C05 (the preview did not say how unreached derivatives are treated): repaired.**
- The constant is now "bounded. Unreached derivatives are treated as affected." It is content-free and independent of private state.
- I-187 truthfully says that only the visible projection marks an actual cut.

**C06 (notices repeated after every restart): repaired.**
- Notices are keyed by SHA-256 digests of the attention findings, saved in a 0600 file via `mkstemp` and `os.replace` in the data directory.
- The file is loaded with `O_NOFOLLOW` and owner, mode and regular-file checks.
- The test shows restart suppression and a new finding being announced.

**C07 (the 24 h period stopped during suspend): repaired.** The default clock is `CLOCK_BOOTTIME`. The wait polls at no more than 1 s, so suspend is noticed after resume.

**C08 (the daemon-side supervisor could hang): repaired.**
- Full report and finding validation (`_validate`, reusing `checker.valid_result`) runs inside the `try`.
- The exchange is non-blocking, framed and deadline-bounded, and kills the supervisor on timeout. A fresh supervisor is spawned for the next check.
- `check()` is bounded.
- See N2 for a mis-sized bound.

**C09 (tests weaker than their case names): repaired.**
- New route tests for `set-permissions` and the partial `context` (`retrieval: not_evaluated`).
- At the reserve, a log-writing permission narrowing (log head advances) and a non-bulk deletion barrier (`serving_blocked`, tombstone).
- In X5, an authored descendant citing the source by referent, not tombstoned, with its evidence showing "input deleted".
- Purge at the reserve is still exercised only by earlier suites. Purge is not gated, so this is acceptable.

**C10 (`processing_deferred` missing from D4 §18): repaired as routing.** I-188 proposes the §18 row and leaves the decision with D4.

**C11 (the guard passed inherited descriptors and counted netlink as egress): repaired.**
- Local mode unsets `UPMS_EGRESS_BACKUP_FD` and runs `close_range(3, ~0, CLOEXEC)`.
- Endpoint mode keeps only the declared descriptor, and only after checking it is `AF_UNIX`.
- Native `AF_NETLINK` creation is denied and reported separately as `denied_netlink`, and does not fail the case.
- An older kernel without `close_range` makes the guard exit 125, which fails closed.

**C12 (inspectability of the mutant evidence): partly repaired.**
- The runner is fixed (A04).
- The frozen rerun record's inaccurate control line stays as written, which is acceptable for frozen records.
- There is still no retained run of the checker's 95 mutants. The checker is unchanged since 16b, so the claim rests on Sol's report alone.

**C13 (inventory): repaired.** HC-1(c), the studies and the assembled closure are inventoried for 16c. The 16b/16c split is recorded in the README and the tests README.

## 5. New findings

### N1 · Medium (availability). Introduced by the C01 repair. Stated as a limit, because the walk duration at the envelope is unmeasured.

**Location:**
- `resources.py:27` (`started = self.clock()` before the walk);
- `resources.py:53` (stale when `clock() − started > DISK_MAX_AGE = 3`);
- `daemon.py:1702` (the monitor: walk, then wait 1 s);
- `daemon.py:2068-2069` (one refresh, then `require_startup`).

**Problem:** a sample's age is counted from the start of its walk, so a slow walk produces a sample that is already partly or wholly stale. Let W be the walk duration.
- A sample published at t+W expires at t+3.
- The next sample is published at t+2W+1.
- For any W > 1 s, nonessential ingestion is refused in each cycle with `disk_reserve{measurement_unavailable}`. The refused share of time is (2W − 2)/(W + 1): two-thirds at W = 2 s.
- For W ≥ 3 s, every sample is born stale. All captures, notes, coordination records and indexing are refused permanently, and `require_startup` refuses to start the daemon at all.

**Counterexample:** W at the envelope is plausibly above 1 s, though I did not measure it. The walk covers:
- 100,000 or more payload objects in 256 shards;
- the PostgreSQL cluster;
- during a daily archive build, one staged file per payload unit under `archive-staging`;
- after a reboot, with cold inode and directory caches.

The direct-handler test fixtures pin the clock at 0 (`test_daemon.use_synchronous_disk_sample`), so the suite cannot detect this.

The failure is fail-closed: nothing is admitted below the reserve. But it can block ingestion for the pilot and prevent startup.

**Bounded repair:**
- measure staleness from the walk's completion;
- or allow age up to `DISK_MAX_AGE` plus the in-progress walk's elapsed time, keeping the `completed`-at-start rule, which already covers charged writes during the walk;
- report the last walk duration in `upms status`;
- add a test with a slow walk (for example 2.5 s through an injected walker) that keeps admission and startup available.

Preferably fix this before W-18 closes in 16c. It is a one-line change and could also be made now.

### N2 · Low. Host-check report bounds that are too tight.

**Location:** `hostcheck.py:22` (`REPORT_TIMEOUT = 5 + GRACE + 0.5`), `:84-87`, `:225`.

1. **The on-demand bound ignores a run already in progress.**
   - While a run is in progress, `check()` waits for the following generation (`+2`), which needs up to two runs, but it waits only one `REPORT_TIMEOUT`.
   - **Counterexample:** a scheduled run (for example the startup run) is in progress while one check is stalled on an NFS mount. Each run takes about 5.2 s. The owner runs `upms hostcheck`, which returns all nine checks `UNKNOWN` "supervisor unavailable", although the supervisor is healthy and eight checks finished.
   - HC-1(d)/(e) expect results sent before a stall to be kept and the stalled check alone reported "did not finish". The error is in the safe direction (`UNKNOWN`, never `OK`), but it misreports.
2. **The exchange deadline includes spawn time.**
   - The exchange deadline is set before `_spawn()`. On the first run, or after a respawn, the serve process's interpreter start and the compilation of the checker's source (`-B`, run as a script) come out of the 0.5 s margin. D4 §16.1 puts these outside the deadline.
   - Under load, a stalled check on the first run can then discard a valid partial report.

**Bounded repair:**
- wait `(2 if running else 1) × REPORT_TIMEOUT`;
- start the exchange deadline after the supervisor signals it is ready, or set the daemon-side bound generously, since its job is to catch a wedged supervisor, not to enforce D4's 5 s deadline;
- add a test that requests a report during a stalled in-progress run.

### N3 · Low. A descendant's own seccomp filter can hide an attempt.

**Location:** `guard.c:36-41`. The filter refuses io_uring, ptrace, `pidfd_getfd` and bpf as evasions, but not `seccomp(2)` or `prctl(PR_SET_SECCOMP)`.

**Counterexample:**
- A descendant (`NO_NEW_PRIVS` is already set, so it needs no privilege) installs its own filter that returns `ERRNO` or `KILL_PROCESS` for `socket(AF_INET)`, then tries one.
- Kernel precedence puts `KILL` and `ERRNO` above `USER_NOTIF`, so the guard is never notified.
- With `KILL`, the descendant's parent reaps it and exits 0, which is the A01 pattern again. The case reports success after an attempt.

This needs deliberate self-filtering, and no UPMS component installs filters. It sits in the same class as the evasions the README says the guard refuses.

**Bounded repair:**
- notify on `SYS_seccomp`, and on `SYS_prctl` with `args[0] == PR_SET_SECCOMP` (22);
- or document self-installed filters next to the outer-sandbox masking limit;
- add a descendant test that installs a filter.

### Observation (not a finding)

`replica_backup.py:398-436` writes the whole payloads tar while holding `_commit_lock`. This predates 16b. This round only moved the walk out of the lock. It matters only in replica mode, not the pilot's archive mode, but it bears on the 2 s barrier target when the replica is enabled.

## 6. Regression check

**Archive mode:**
- `_build` samples before the snapshot transaction and charges its own writes. Later steps still walk, but outside any lock or transaction.
- The snapshot's allocation side does not see other writers during the build, but its volume side is fresh. This is disclosed in I-189.

**Capture and coordination:**
- The in-transaction charge is held in an `ExitStack` around `commit(apply)`.
- A charge left by a refused or retried `apply` over-counts until the next sample, which is conservative.
- `disk_reserve` stays non-terminal and stores no void row.

**Daemon:** `index_staging` is closed at publish, abort and connection close.

**Deletion:** only the constant text changed.

**Host check:**
- The daemon's own state file is outside the read-only check process.
- `_failed` no longer reads the checker's source.

**Fixtures:**
- The startup check needs about the unused allocation plus 2 GiB free on the test host, for the 4 GiB allocation the fixtures set.
- Direct-handler fixtures pin the sample (see N1).

**Run caveat:** the compat, netlink and declared-role tests skip on hosts that mask those notifications. On such a host:
- A01/C11's kills for `c16br1_egress_compat_kill_unobserved`, `c16br1_egress_merges_netlink` and `c16br1_egress_closes_declared_role` cannot be obtained, and the in-place runner will show them as survived;
- the x32 subtest fails rather than skips if an outer filter refuses x32 with `ERRNO` first.

The run host must expose these notifications for the mutant condition to hold.

## 7. Decision

**PASS for increment 16b within its stated scope, conditional on the request's conditions:**
- the whole suite passes at `93ab241`;
- every `c16b_` and `c16br1_` mutant is killed by its intended test, on a host that exposes the compat, netlink and role-socket observations. Any of those mutants that cannot be run there should be reported as unverified, not as killed.

**What I checked:**
- the subject diff in full: `guard.c` and its filter jump offsets and precedence, `resources.py`, `archive.py`, `capture.py`, `coordination.py`, `daemon.py`, `index_jobs.py`, `replica_backup.py`, `hostcheck.py`, `deletion.py` and `errors.py`;
- the new and changed tests;
- the 26 `c16br1_` definitions and their intended tests;
- the revised in-place runner;
- readings I-186 to I-189;
- the inventories;
- both round-one reviews, against D4 0.51 §§12.6, 14.1–14.2, 16, 16.1 and 18, profile 0.60 §3.1 and §3.4, and evidence 1.53 HC-1, W-18, X5, X25, X31(w), V-66, BULK-1 and T84.

**Why PASS:** A01, A02 and A03 are repaired with tests that discriminate them. N1 is a Medium availability limit, fail-closed and introduced by the C01 repair; it should be fixed before W-18 closes in 16c, or now. N2 and N3 are Low.

## 8. Closing questions

- **Material findings:** N1 (Medium), N2 and N3 (Low), and the observation in §5. All round-one findings are dispositioned in §4. I launched no tools beyond read-only shell commands and no agents.
- **Realized results:** I produced and ran none. I reviewed the realized records the package names: the ea7fa9b whole-suite result (OK, 1 skip, `.dev/logs/wt16b_unix2.log` tail), the `1b2b91a` commit's result-file list, and Sol's repair report (offline: 43 tests with 4 capability skips, 196 checker tests, and mutant preflight).
  - **Null envelope:** I found nothing material in those records beyond the run caveat in §6.
  - **Not examined:** the `93ab241` suite and mutant runs (still pending); pilot-scale walk timing (N1's trigger); any kernel that exposes compat or netlink notifications; and the checker's 95-mutant run (not retained).
  - I prepared no gate evidence.
- **Variants:** I evaluated none. I selected no analysis, pipeline, model or parameter variant. The package's mutant variants are lineage I reviewed, not variants I ran.
- **Tensions against accepted D1/D2 authority:** the only reliance on D2 (1.11 §8, for SC-I16B-01) is unchanged from round one, where I searched `history/SEMANTIC_EVOLUTION.md`, the workplan, workplan candidate 1's Astra review, Owner Questions 13 and the owner-decision listing, and found no recorded tension.
  - This round I also read Astra's round-one tension report. It lists the increment-9 records SC-I9-01/SC-I9C-01 (delta definitions) and SC-I9-02/SC-I9C-02 (cadence bound against outage or build duration), recorded open, as bearing on whole-prefix scheduling.
  - I did not open those records myself, so I report them as Astra's entries and as unverified by me. X6 stays open, so no conclusion of mine depends on them.
  - I relied on no D1 authority. External trackers and round-two Astra records were outside my reach.
