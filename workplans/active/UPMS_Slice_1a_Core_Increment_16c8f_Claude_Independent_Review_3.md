# UPMS Slice 1a-core increment 16c-8f, round three: Claude independent review

**Reviewer:** Claude (Opus 5.5, Anthropic family), independent of the author Sol (GPT-6.2, OpenAI family). SSDP 7.2.1.

**Candidate:** `d9a3916` on `upms-increment-16c8f`. Its parent `ed5268e` holds my round-two record. The change is tests only: `git diff --stat ed5268e HEAD -- src` is empty. It answers Astra F-A16C8R-03 and -04, and my R2-01.

**Verdict: PASS with recorded limits.**
- Every new witness uses a real product owner.
- The F-MULTI fixture changes no production constraint.
- BK-2's injected time reaches the owners of maintenance cadence. No product clock bounds capture acknowledgement, so it is rightly measured on real time.
- The BK-3(viii) command gap is real and small. It is still open, and Sol records it as open.
- Of 44 mutant cases: 42 fail on their intended assertion, one T04 case did not in the sweep (re-earned in a rerun), and X31(d) is skipped.
- Limits R3-01 to R3-05 are below. None blocks.

## Inputs (SHA-256)

| Input | SHA-256 |
| --- | --- |
| `git diff ed5268e d9a3916` (text) | `1fda9de98d65cc0f67c4ee442fbb634b4cf7a675774be0aed6c7561d0f91d165` |
| `tests/test_increment16c8e_db.py` @d9a3916 (= `.dev/rev8f3`) | `50633b4db1c194787b64127a621f956a7cf2405dbd7247117d36882590eaf6a5` |
| `tests/test_increment16c8f_db.py` @d9a3916 (= `.dev/rev8f3`) | `6e49002e29a4b840b88d33a2484d4ce70079d8e6e193a59957dd9ecadb96cca4` |
| `tests/review_mutants.py` @d9a3916 (= `.dev/rev8f3`) | `67e047d7e34cf3c7673dec7777d70c8149e69821d85129727c018213e8e041c7` |
| `src/upms/restore_command.py` / `restore.py` / `daemon.py` / `archive_ops.py` @d9a3916 (unchanged) | `a7f0089b9965a15bd53e5173d6c6ee3314f2ad273187f310e9b9238e028fd0a2` / `b9450eafa2db77107163e55cb85259ff4ff9135a684fba1f71c63a2c5461cecd` / `f690c8156ef993dfe1186cca07789114de1f72480e167e5c5dceb4a9a9593f3d` / `c76f77811ada9ca1536daadc545c93a4e33fdc13485e3fee05e1113ffa370237` |
| D4 0.77 / Evidence 1.79 | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` / `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| Astra review `.dev/wt16m/.../UPMS_Slice_1a_Core_Increment_16c8c_8d_Repairs_8e_Astra_Review.md` | `9eba399c76e5c69c785ebc5c1c990dc175cf393b4d556d683b64a0dabcc71a13` |
| Brief / report `.dev/runs/s16c8f3/` | `984852b3c10bd42442ef2b0e5c4bbe5a93c3b2f975c9c2c5004747982480e449` / `35e3f52f6c23f3421c9049fbbb392ad42ed94ef3b0a8b41c97e7a3da7163bd8f` |
| `r3-REPORT.md` / `r3-mutants.log` / `r3-mutants.py` / `r3-t04-mutants.log` / `r3-final-controls.log` | `f0773aa2a66a2fe6725d7043be5940093982fc08741e4062352ac6013ab3b6f3` / `6b47c7c30a75c6c1d3efb4696e26d178f584ab214d59c6c41f10e79221a7218c` / `3404f5891916398a361a6fca939287bbc038b04ffbfc7801bac97d0c798bcf1f` / `a305822edef065775ee2ae12b040cf225a6e2fcf2d3ffd162b09989ded2443e6` / `220a3cb952fc908fa341c6fff1b26abf2db9d704d42a8414d6834a1e6d8d4d6d` |
| Round-two record | `900853792e3968e94bb0a2cc829c04609190f7b021987d7c61c280587baf0175` |
| Integrator `.dev/runs/m8f3/tests.test_increment16c8e_db.log` (Ran 12, OK; 8f still running when this was written) | `79eeeb723e9709c81ee85f6046094fb5ad451279a42e7bbbdf4a134b46021061` |
| Reviewer runs `.dev/logs/r16c8f3/controls-tcp.log` / `mutants-tcp.log` | `6978378816a8ce4960f5ab7ab9e847771a11e74e5795bbc8ae8ad6915f2698dd` / `407d11abcdd74b7934260e19341b97181cb35f38f6d719fd568effebac0fff0d` |

**Reviewer execution.** Run over TCP in `.dev/rev8f3`, niced, one process at a time.
- **Controls:** BK-3(viii) library and BK-4 F-MULTI both pass (2 tests, 18.65 s).
- **Mutants:** `c16c8f_r3_bk3_copy_proves_latestness` is killed at 8e:122. `c16c8f_r3_bk4_review_clears_every_scope` is killed at 8e:337. Both variant digests equal Sol's.
- **Not run:** everything socket-bound, which I reviewed by reading only.

## Case judgments

**BK-3(viii), library: closed.**
- **Stimulus.** `restore(path, surviving=copied, in_place=False)` receives an authentic copied log whose head is ahead of the cut.
- **Before acknowledgment.** The restore stays unproven, with `log_source = surviving_copy` at the copy's head, and the copied restriction is not applied.
- **After acknowledgment.** The restriction is applied, `log_position_applied` equals the head, and `restore_coverage.gap_lines` names the restore id and both interval bounds.
- **Conformance.** This is D4 §14.4 step 2 ("not a witness") followed by step 3 ("runs with the latest available log"). It matches Evidence (viii).
- **Mutant.** Forcing `Proof(True, …)` fails at the unproven assertion.
- **Command tests.** Sol splits them into two:
  - a cutover-safety test, killed at 8e:179;
  - an archive-only gap test, killed at 8e:219.

  Both are honestly labelled, so Astra F-A16C8R-03 is answered as she asked.

**BK-3(viii), command: the gap is real.** I read `restore_command.py`:
- `_stage_archive` (437–438) reads the local log only `if in_place`. On the archive-only path it gathers no local log.
- `_run_archive` (745–747) sets `replacing = Path(cfg.data_dir).exists()`. Since the local log lives at `<data_dir>/log/local.log`, any directory holding only a log goes through `_guard_stopped`. That guard (681–688) refuses with `live_instance_unreadable` when no instance can be opened.
- `add_arguments` (771–783) has no copied-log input.
- So a copied log can reach `restore.begin` only with in-place provenance. In practice the command can never present it as a copy. See R3-01 for how small the fix is.

**BK-4, F-MULTI: closed for scope isolation. The fixture changes no production constraint.**
- **Fixture.** `DROP INDEX canonical.principal_one_human` runs only in the staged, restored fixture database. The second human, the personal scope, the scope key, permissions, config and epoch rows go "through the canonical tables" via `restore.instance(...).internal`, which is exactly Evidence §2 F-MULTI. No source file or migration changes.
- **Product owners exercised.** Acknowledgment, capture, session open, `expand` visibility and `restore.review` are all product code.
- **Outcomes.** Both scopes are contained after acknowledgment. The second human gets `not_found_or_unauthorized` on the primary scope's record, so containment does not leak existence. Review reopens only the reviewed scope, and the other scope stays `scope_contained`.
- **Mutant.** Clearing containment on every scope fails at 8e:337, as I reproduced.
- **Caveat.** See R3-04 on the `"z"*26` ordering.

**BK-6 consumers: closed for the requested consumers.**
- **Path.** The daemon runs with rclone's local backend behind `off_machine_stand_in`. The first copy is corrupted after upload, so it fails verification, and the second passes.
- **Injected time.** `backup._now` and `overview.datetime` are the clocks `backup.protection` and L0 read. The test brackets the twice-period threshold to the second.
- **Consumers checked.** The real `upms status` command (warnings and `l0_line`). Paged L0 counted with the pinned reference tokenizer against 1,200 tokens, where the counted size must equal the declared `content_ref` size. And `expand` staying available.
- **Mutants.** Four, each fails at its own assertion: 8e:651, 662, 674 and 676.
- **Remainder.** See R3-03.

**BK-2 stall: closed for the archive-maintenance schedule.** I checked whether the injected time is read where it matters.
- **Product clocks advanced.** The virtual clock advances `backup._now` and `archive_ops.monotonic`. Within the maintainer thread only, it also replaces the real `self._stop.wait`, honouring the product's own period argument, so `daemon._maintenance`'s `wait(15)` is respected. The driver advances one virtual second per byte and blocks until maintenance re-parks.
- **What is checked.** At each of the 600 virtual seconds the test checks `maintenance == second // 15`, and the capture is issued at 1 per virtual second. Capture acknowledgement has no product clock bounding it, so real wall-time latency against 2 s is the right measure. All 600 captures are committed, no copy becomes `current` while the worker is held, and the copy becomes `current` after release.
- **Mutants.** The period 15→30 and the tick removal fail at the cadence predicate (8f:1085 in the sweep manifest, 1108–1109 at HEAD). The capture-refusal mutant fails at the capture `fail`.
- **Limit.** See R3-02.

**T04 attribution: repaired.**
- The tombstone count now runs at the real daemon's `restore.after_replay` failpoint, before purge.
- `r3-t04-mutants.log` shows `c16c8f_t04_replay_misses_rendering` failing at 8f:705 (`replayed_barriers`). It shows `c16c8f_r2_t04_a_catalogues_purged_ranges` failing at 8f:716.

**The one case not on its intended assertion.** In the full sweep, `c16c8f_t04_replay_misses_rendering` failed at `test_restore_assembly.py:384 await_line fail`. That was a purge-checkpoint timeout inside the fixture helper, not the tombstone assertion. The runner nonetheless printed `result=assertion-killed` (R3-05). Sol withheld credit and re-earned it with the rerun described above.

I checked each of the other recorded sites against the test text. The 8e file is unchanged since the sweep. The 8f sites below about line 700 carry the T04 edit's +23 line shift. Every site is the intended assertion or `fail`. X31(d) is skipped and has never executed.

## Findings

### F-16C8F-R3-01 (Medium, owner of the command): BK-3(viii) through `upms restore` is still open, and the fix is small

**The gap.** D4 §14.4 step 2 says to gather "every available recovery-log copy: the off-site copy, the surviving local log and the archive's log". A log that is not in place should be gathered with copy provenance, not refused and not ignored. The command does neither, because of the three code paths above.

**Smallest change within D4, with no new flag.** About 10–20 lines in `restore_command.py`:
- treat a data directory without a database cluster (no `pg/`) as machine loss: `replacing` true only when an instance is present;
- in `_stage_archive`, read `cfg.local_log` whenever it exists and pass `surviving_log_in_place=in_place` (`restore.begin` already accepts a copy, as the library test shows);
- at cutover, set the log-only directory aside (retain it, as `_retired` does) rather than collide with it.

Add a command test with the mutant inverted. Note that this inversion is `c16c8e_log_only_dir_taken_as_machine_loss`'s edit, so that mutant must be retired or rewritten.

**Alternative.** A `--local-log <file>` copy input is 2–3 lines. But it adds to the §20 command contract, so the D4 owner must decide it.

**Unchanged by either.** A whole-volume rollback, with the log and `pg/` together, stays "in place" under D4's trusted-operator clause. That is outside (viii).

**Disposition.** The row stays open in 16c, as recorded. This is not a Serious Challenge, because D4 and the evidence agree.

### F-16C8F-R3-02 (Low, recorded limit): BK-2 accelerates only the archive-maintenance thread

The daemon's other periodic owners keep real `_stop.wait` timers, unaffected by the virtual clock: `_rotate_keys` (60 s), `_replica_backups` (15 s), purge, staging expiry, segment refresh, and the disk and processing monitors. So do the daemon `KeyCache` 60 s deadlines. They run for the test's real duration only, not ten minutes. `archives.tick` and `publish_disable_markers` return at once while `busy` is held. The 40 "completed ticks" therefore show that the loop keeps cycling, not that archive work runs, and that is the product's actual behaviour during a stall. Sol states "only the archive maintenance clock is accelerated".

**Disposition.** Accept as accelerated schedule evidence. Optionally, one real-time 10-minute integration run would cover the remaining timers.

### F-16C8F-R3-03 (Low): BK-6 consumer test omits "never blocks a capture" and the negative control

The test asserts that a read stays available under the warning. It does not capture while a warning is active. Evidence BK-6 says the warning "never blocks a capture or a read". The `replica`-healthy negative control and "latest attempt failing after a success" are not in this consumer test. Sol's "closed for the requested consumer cases" is accurate. The row as a whole still depends on 16c-8e and earlier tests for those configurations.

**Repair.** Add one capture under each warning state.

### F-16C8F-R3-04 (Low): F-MULTI fixture depends on scope-id ordering

The second scope's id is forced to `"z"*26` to "preserve the product's deterministic tenant-owner ordering". So some product query picks the owner by scope-id order, a one-human assumption. That is legitimate under F-MULTI ("fixture-only"). Record it so that a future multi-user slice does not inherit the assumption unnoticed.

### F-16C8F-R3-05 (Low): the runner credits any assertion inside the intended test method

`r3-mutants.py` (lines 99–105) counts a kill when the last `AssertionError` frame lies in any `tests/` frame of an intended method. That includes fixture helpers such as `await_line`. This is how the T04 sweep case was printed `assertion-killed`. Attribution currently depends on a human reading the `assertion=` line. Also, the 42 sweep kills bind to manifest `6f2c62344f92`, while the final tests are manifest `e679a48cb663`. Only the T04 region differs, and Sol's report says so.

**Repair.** Require the attributed frame to be the intended method's own frame, or match the expected line, before printing `assertion-killed`.

## Null envelope

- **Examined:** the full round-three diff; the 8 new mutant definitions; the attribution lines of all 44 cases; and the product paths the new tests claim (`restore_command` staging, guard and arguments; `restore` proof and review; the daemon's maintenance and periodic threads; archive tick; backup and overview clocks). Also Astra's F-A16C8R-03 and -04, and D4 §14.4 and §20.
- **Executed:** the 2 controls and 2 mutants listed above.
- **Not examined:** socket execution by me; the integrator's 8f run; full-size BK-1; X31(d) on a second-UID host; the rest of the suite.
