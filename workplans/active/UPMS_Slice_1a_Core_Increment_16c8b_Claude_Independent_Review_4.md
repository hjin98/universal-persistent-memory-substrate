# Review of increment 16c-8b, round four

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review of the author. I am the same family as the integrator and as the closure audits, so it is not independent of either.
- **Subject:** branch `upms-increment-16c8b` at `31531f4`, the diff against `9875d40` (my round-three record). The diff touches 7 paths: `src/upms/{e2,index,index_jobs,lexical}.py` and `tests/{review_mutants,test_increment16c8b,test_increment16c8b_db}.py`.
- **Test copy:** tests ran in the extracted copy `.dev/rev8b4`. Every file under `src/` and `tests/` there equals the commit's blob, except `_hostcheck_tool.py`, which git stores as a symlink.
- **Scope:** the round-two repairs (F-R2-01 to -06) and BK-11's new controls. Round-three findings (F-R3-*) are not raised again.
- **Protocol:** SSDP 7.2.1. Falsification only. I changed no candidate code and committed nothing.
- **Verdict: PASS with recorded limits.** All six round-two findings are repaired. Each has a test that fails at `80796a4` (Sol's `r4-before.log`) and a mutant, and I killed nine of those mutants here. My round-two E2 `issue:` probe now agrees. The key checkout costs one KMS unwrap at the expiry edge and none otherwise. It does not touch 16c-8a's worker path. One narrow window remains in E2 (F-R4-01, Low).

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `.dev/runs/s16c8b4/brief.md` | `59791d8902c4e0262a0e75e282851dc92ab5e552a7f6f8d74260966577142133` |
| `.dev/runs/s16c8b4/report.md` | `59bcb95b409f5ea8b59287e9576a6e902011090ab15426ec7e146c4854cdafad` |
| `.dev/wt8b/.dev/wip/s8b/r4-REPORT.md` | `f1afb40535c64563ed9834cd8d670134fff1003c2083886a7cfa1d84b140648a` |
| `.dev/wt8b/.dev/wip/s8b/r4-before.log` | `69b0ae658aa0a3e0cb75332b5ec18e209ddeb916247b5656b5cfdf0113a33a20` |
| Round-three record (`..._Review_3.md`) | `c5d3fedab0f1c6aed8a7c719a68356d31f1649a27cd1bf65c2210d629b52a7de` |
| `src/upms/e2.py` at `31531f4` | `c5ed13f5cd40747714f758d6e9a8ebfa0f1c951febbc78cceec7ea067db7a781` |
| `src/upms/index.py` at `31531f4` | `0f8fda99874041797b2072c1da7184973b0c8861e9a55fe68a583f2e9e263e9a` |
| `src/upms/index_jobs.py` at `31531f4` | `a176aae5e13da5c1abd4710900e4b8f356b505b6bff93130b41e236b3576f8e8` |
| `src/upms/lexical.py` at `31531f4` | `88aa545595ffce4322fdd94b7c953da6ca589bf137d0fb61d185b10df39c5c26` |
| `tests/test_increment16c8b_db.py` at `31531f4` | `106113a0d881c82bd5821bcce00eb8b2634b722408386653ffe8d20b971a0e9e` |
| `tests/test_increment16c8b.py` at `31531f4` | `6b71341bd7913a250cbcfe8c9cc566d1ed224a6ab67c1acb35814972b7124f65` |
| `tests/review_mutants.py` at `31531f4` | `2d88e6ad69aa57071ca29cd113d8134fdf9b13fd00de958ae4848a3c1b047bad` |
| `src/upms/worker.py` at `e97d2a3` (16c-8a; same blob as at `41a0b3d`) | `f48f91ddd6998eacb939e0b8480a6f7a2259ccdada93e6982ca1f0f0e8bae3e9` |

## Question 1: round-two findings

| Finding | Repair | Fails at `80796a4` (Sol's log) | Mutant killed here |
|---|---|---|---|
| F-R2-01 E2 near-expiry | `IndexJobs.index_key` re-unwraps fresh when a cached lease has under 1 ms of SQL time. E2's lookup re-checks `current`, fetches the body under `body_with_renewal`, and retries once with fresh authorization on `key_deadline` or `key_statement_timeout` | `test_T145_e2_issue_agrees_with_a_nearly_expired_index_lease` (2 phases) | `c16c8b_r4_index_checkout_keeps_unusable_key`, `_e2_reuses_short_retained_lease`, `_e2_no_retry_at_statement_gate` |
| F-R2-02 retry work bound; reason strings | E1 retries an expired lease reported as `key` or `index_key`. Its decode and candidate loop now raise `index_key` again (via the new `Lease.use(reason=)`). Both retries check `stop()` first | `test_T145_expired_e1_read_checks_work_bound_and_preserves_key_reason` | `c16c8b_r4_e1_retry_ignores_work_bound`, `_e2_retry_ignores_work_bound`, `_e1_raw_key_reason` |
| F-R2-03 X27 triggers | The cadence test now runs the worker's real lane pass (`worker._serve_lane`, ordinary, then sweep after back-dating) instead of a manual `run_scheduled` | — | `c16c8b_r4_x27_daemon_drops_e1_work` |
| F-R2-04 BK-5 hidden version | Replaced by a real newer provider copy that reconciliation finds untracked; unknown retention is kept as a residual. Not run here (Unix-socket guard) | — | not run (socket-bound) |
| F-R2-05 BK-10 mutant | Re-registered. Same mutated source as round two, but it now fails on `UpmsError not raised`, the claim's assertion | — | `c16c8b_r4_bk10_recovers_conflicting_resolution` |
| F-R2-06 skip guard | `ArchiveCases` is guarded again, with a unit test that inspects the guards. In my run the five archive tests skipped instead of erroring | `test_round_two_archive_cases_skip_without_unix_sockets` | `c16c8b_r4_archive_cases_without_socket_guard` |

**My round-two probe, rerun** (`r4-run1-probe.log`): with 0.5 ms left on the cached key, E2 `issue:#4711` gives `agreement`, 1 match, part `evaluated`. At `561d142` it gave `mismatch`, `(unevaluated, key_deadline)`. E1 also agrees.

## Question 2: the shared key checkout

**Leases.** Every key use still goes through `Lease.use`, which refuses after the deadline. Only the error reason became a parameter. The fresh lease comes from `KeyCache.get_with_time(fresh=True)`, which drops and replaces the cache entry. Nothing holds a key past its own lease.

**Work bound.** E1 (`with_key_renewal`) and E2 (`body_with_renewal`) both call `stop()` before the one retry, and two mutants show it (above). A retried statement is bounded by the new lease's deadline, so the retry is no wider than the original read.

**KMS calls.** Reviewer probe `probe8b4_db` (`r4-run2-probe.log`) counts unwraps per `verify_against_reference` call, the reference read's unit keys included:

| Lease state | Unwraps | Outcome |
|---|---|---|
| Far from expiry (30 s left) | 3 | agreement (E1 and E2) |
| At the edge (0.5 ms left) | 4: exactly one extra fresh unwrap | agreement (E1 and E2) |

There is no single-flight: concurrent readers that hit the same edge each unwrap once. That is bounded by concurrency, not a storm.

**Keys far from expiry.** No change: the new branch fires only when `statement_milliseconds < 1`.

**16c-8a (`e97d2a3`).** 16c-8a touches none of `e2.py`, `index.py`, `index_jobs.py` or `lexical.py`, and its `worker.py` is the same blob as at `41a0b3d`.
- Worker keys come from `op_index_key` → `IndexJobs.lease`, which already asks `index_key(..., fresh=True)`. The new `not fresh` checkout branch never runs for them.
- The worker's 15 s `LEASE_RENEWAL_MARGIN` acts on the leases it receives. `Lease.use(clock)` keeps its signature (`reason` is keyword-only with the old default).

So I expect no textual conflict and no double renewal after the merge. I did not perform the merge.

### F-R4-01 (Low): E2 still loses a segment when its lease expires after the body fetch

- **Where:** `src/upms/e2.py` `lookup`. Renewal covers only `protected_body`, the SQL fetch. After it, decoding, the canonical matches and the final `lease.use` / `current.use` raise `payload_unavailable{reason: key}` if the lease runs out, and the segment is reported `unevaluated`. E1 retries this case (expired `key`/`index_key` across the whole `select_candidates`).
- **Evidence (`r4-run2-probe.log`):** the probe gives the cached key 5 ms, which passes the 1 ms checkout, then advances the clock 10 ms inside the POSTINGS decode.

  | Read | Outcome | Part | Unwraps |
  |---|---|---|---|
  | E1 `Term` | `agreement` (retried) | evaluated | 4 |
  | E2 `issue:` | `incomplete`, 0 matches | `(unevaluated, key)` | 2 |

  Sol's E2 test advances the clock only between segments, or to 0.5 ms with a frozen clock, so it never crosses expiry inside one segment.
- **Effect:** honest incompleteness, no wrong match or false absence. It is the same transient class as T145's original failure, in a window as wide as one segment's decode and match. The 1 ms margin also lets a key with a few milliseconds left start a statement that PostgreSQL then cancels. That case is recovered by the retry but costs a cancelled statement.
- **Repair:** retry an expired lease across the whole E2 segment evaluation as E1 does, or check out keys with a margin that covers one segment's work. Add the in-segment expiry case to the E2 test, with a mutant.

## Question 3: BK-11's new controls

The six new tests drive real owners at process level:
- `upms` archive and restore commands with failpoints (`restore.mid_load`, `restore.mid_credential_rename`, `log.after_local_append`, `restore.hold_startup_rename`);
- a launched `upmsd` held at start-up, with socket connection attempts that must fail until renames complete;
- credential files read and compared byte for byte;
- `restore_acknowledge`, resolve and review through the daemon;
- a byte scan of live storage, the launch environment, logs and the decrypted archive for rotated secrets.

They assert outcomes, not proxies. I could not run them: they need Unix sockets, which my sandbox refuses. Their seven mutants are therefore unverified here. Sol lists the branches still due (the CLI's real mid-rename stop, C1/C2 across serving processes, the second restore in C4, remaining custody surfaces).

## Question 4: mutants

I ran 9 of the 17 `c16c8b_r4_` mutants, each in a fresh copy against its intended test (controls: run3). **All 9 were killed**, each on its claim's assertion:
- `index_checkout_keeps_unusable_key`, `e2_reuses_short_retained_lease`: `key_deadline` recorded;
- `e2_no_retry_at_statement_gate`;
- `e1_retry_ignores_work_bound`;
- `e2_retry_ignores_work_bound`: "E2 renewed the lease after the work bound was reached";
- `e1_raw_key_reason`: `key` != `index_key`;
- `x27_daemon_drops_e1_work`: the delta not covered;
- `bk10_recovers_conflicting_resolution`: `UpmsError not raised`;
- `archive_cases_without_socket_guard`.

The other 8 (`bk5_provider_listing_*` and seven `bk11_*`) need Unix sockets.

## Question 5: `worker_saturated` during an A rebuild against X27: not a textual conflict; a stated limit for the owner

X27's oracle is "the old set serves until the new set covers the population", and its failure mode is "switching to a partial new set". That is about which published set serves. The X27 rebuild test (round two) shows the A catalog is unchanged until the swap, so that oracle holds.

The similarity route is unavailable during an A rebuild for another reason: the query cannot be embedded while the rebuild holds the ordinary model lane. D4 R-28 lists "a saturated worker" among a vector-less window's allowed reasons. D4 §16 puts embedding last in the processing queue and lets saturation defer nonessential work. No D4 text says a query embedding must wait for an A rebuild.

So the behavior is a resource consequence of this build (one model lane shared by rebuild and query embedding), reported honestly and never stating absence. It is not a D4/evidence conflict. Its effect is that no similarity proposal is served for the whole A rebuild. The owner should accept that as a stated limit or ask for query embedding to keep a lane during rebuilds. Sol's routing to the owner is right; the framing should be "stated limit", not "R-28 vs X27".

## What I ran

All runs were `nice -n 19`, one process at a time, in `.dev/rev8b4`. PostgreSQL ran over TCP because my sandbox refuses Unix sockets. Logs are in `.dev/logs/r16c8b/`.

| Run | Result |
|---|---|
| `r4-run1-probe.log`: round-two probe `review_probe2.probe8b2_db` | E1 and E2 agree near expiry |
| `r4-run2-probe.log`: reviewer probe `review_probe4.probe8b4_db` | unwrap counts as above; E2 in-segment expiry `incomplete` (F-R4-01) |
| `r4-run3-modules-tcp.log`: `tests.test_increment16c8b tests.test_increment16c8b_db tests.test_index tests.test_index_e2` | 154 ran in 370.8 s, **OK**: 1 expected failure (CH-1), 17 skipped (Unix sockets or standby: BK-11 ×6, `ArchiveCases` ×5, BK-5 ×2, T13 ×2, X18, `S1_live_worker`) |
| `r4-mutants.log`: `probe5/run_mutants8b4.py` | 9 of 9 killed. A first launch detached with `nohup` was killed with its shell before running any mutant; I reran it in the foreground |

| File (`.dev/logs/r16c8b/`) | SHA-256 |
|---|---|
| `r4-run1-probe.log` | `2468af23fca38acea4f09198d93304b2348637d326bdcbe6c91fffa9fe1a2f7f` |
| `r4-run2-probe.log` | `503b8a7ec312f0f9e65490b2aa4e71fd8a6fdda4e9343902472b5014a88996ba` |
| `r4-run3-modules-tcp.log` | `52947c05de44be7d689accafd99d27e423e5523947c2ea4f7d938ca815d74ad7` |
| `r4-mutants.log` | `3ee937b8ac5b2e7ced69f3c4bd2448e995413527c3b4e2ca7eb377a237546f07` |
| `probe4/review_probe4/probe8b4_db.py` | `eceb5ad7761c10d68dc47aa0fcc0d9f4133cc0ae538330699ad3525b520a0a93` |
| `probe5/run_mutants8b4.py` | `2e9b11f6108ca56865d9addd6acdaa440747cb2a6b48e09457d61a599e3cb3b1` |
| `probe2/review_probe2/probe8b2_db.py` (unchanged since round two) | `292be972269d2028217d76d5285b2d1e412349a10ffb684a3708faa388fdd2de` |

**Not run:**
- the whole suite;
- the socket-bound BK-11, BK-5 and archive tests and their 8 mutants;
- Sol's shared T145 replay;
- a merge with 16c-8a.

## Answers

- **Material findings:**
  - F-R4-01 (Low): E2 in-segment lease expiry leaves the segment `incomplete`.
  - Every round-two finding is repaired.
  - The A-rebuild `worker_saturated` behavior is a stated limit for the owner, not a conflict.
  - I launched no agents.
- **Realized results:** development checks on synthetic fixtures.
  - Examined: the round-four diff, four modules over TCP, 9 mutant runs, two probes.
  - Not examined: the whole suite, socket-bound tests (BK-11, BK-5, archive), F-ENV at scale, timing envelopes, gate evidence.
- **Variants:** one probe with three lease states per tier. The mutant run was relaunched after the detached launch was killed before it ran anything. No selection and no held-out data.
- **D1/D2 authority:** none relied on, none searched. My judgments rest on D4 0.77 and evidence 1.79.
