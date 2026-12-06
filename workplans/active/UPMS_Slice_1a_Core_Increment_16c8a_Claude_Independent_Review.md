# Review of increment 16c-8a

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review of the author; I am the same family as the integrator, so it is not independent of the integration.
- **Subject:** branch `upms-increment-16c8a` at `3112691e4409bb4b5423f47eb31167cc6cbf996c`, the diff against `d623bf424f605244ecbe65a2b372406f1758487a` (12 paths: 7 under `src/upms`, 5 under `tests`).
- **Protocol:** SSDP 7.2.1, independent-review contract of `software-design`. Falsification only; no code was changed.
- **Verdict: NO-PASS.** The S-7 repair makes every E1 or E2 build that outlives its index-key lease kill itself, deterministically (F-16C8A-01). The V-3 repair silently changes which captured turns the overview shows as recent (F-16C8A-02). The other 16c-8a tests I sampled drive real owners and their mutants are killed.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` (main checkout) | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` (main checkout) | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` (main checkout) | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s16c8a/brief.md` | `eec2b122551818c9ef7c27fbccc7efb8720b979ed1d868475bb0ceddcb924010` |
| `.dev/runs/s16c8a/report.md` | `364344a6b220573babcbd4b27b802471c3d1b80678a3cdc429a674ad52421608` |
| `.dev/wt8a/.dev/wip/s8a/REPORT.md` | `44500ebe81abe853726553c023bda2b3f0c4c64b8b7a0348e439ac719ea60f97` |
| `.dev/wt8a/.dev/wip/s8a/INVENTORY.md` | `3f2ebcf122d08594845261ef3e75da683de922811cbdae8b5876dcf88e5cc3cb` |
| `.dev/wt8a/.dev/wip/s8a/touched-modules-final.log` | `6924008f12efaa0ff19f3a1d3897145e233f4ac4f7785963b41c9bfc9382aeba` |
| `.dev/wt8a/.dev/wip/s8a/native-oracles.log` | `2d770639cfa00a508bbec91b82ae7b68f4e2ace20af0429e531a127ffc4fe5da` |
| `.dev/wip/i16c/closure/audit_A.md` | `b51d797989a0ff7441cfaafccacf2f04c09abbc0383da0cd6b672b940db2bfea` |
| `.dev/wip/i16c/closure/audit_D.md` | `690367b11d757b171ff89d4962782dc26044bccc8996d987e49eb4270171c704` |
| `.dev/wip/i16c/closure/LEDGER.md` | `9e2c6df1ce4e2e4752ea7c67f8d1ef6b14a50a2bfeb742c800c85d984116fa7a` |
| `src/upms/capture.py` at `3112691` | `520ae098919207809525620dfd839582beb87eb575b51184d898408af929cdc0` |
| `src/upms/worker.py` at `3112691` | `ecb33e56823624258b56ed59ce1ce82022c7b49a4c4447abc2be4aa639d79f1b` |
| `src/upms/objectstore.py` at `3112691` | `440f2754889b1883d88f4b8a5f72611ad2fb02df6850747a6b34976fdf8d07d6` |
| `src/upms/lifecycle.py` at `3112691` | `99abf96991974feeef6d72a5cd33be01b069a02e2572f24b6c8e5b46884bb86d` |
| `src/upms/db/migrate.py` at `3112691` | `902d6ebc03f2be00a0d5a45184ca487e93ae79b761d97f2d8cf67840365850a6` |
| `src/upms/db/migrations/0041_unknown_observed_time.sql` at `3112691` | `ec5c95af2906dd2e48c2767c8728141b576d8211ea8e690f7eee515fa4aab952` |
| `src/upms/README.md` at `3112691` | `86c65ce31fe428e48367f1db3c1665b226b381e76802d7c8543c2fcf15eafe48` |
| `src/upms/overview.py` at `3112691` (unchanged; read for F-02) | `c2015f241b22d80754866a0c528c3e8e8876c9d91b9c7ac8cc1adcbd733dc32c` |
| `tests/test_increment16c8a.py` at `3112691` | `2ad0ac11fd1950f8837ceb8173306d69ac385fc86084010e20cff1f806ffd310` |
| `tests/test_increment16c8a_db.py` at `3112691` | `d8ea365ae497493dd4f71014a3f512b2d27d314baf32a0f08d2701ec29c875b8` |
| `tests/test_index.py` at `3112691` | `f65e6b13f969df30a4b0fd30e4f4a49e44e27a400500e52fc4ef679bf3560d8c` |
| `tests/test_increment16c_db.py` at `3112691` | `d5a4cc38fba774d423542dcfbc9dccd3953c62687e03fca3f6f1df161ce6641d` |
| `tests/review_mutants.py` at `3112691` | `10c0d283ebe245c63b93a630625d601f8785d8cc3b9369d360703b8cd5a57570` |

My probes and logs are under `.dev/logs/r16c8a/` in the main checkout (outside the candidate tree); the two probe scripts are bound in "What I ran".

## Findings

### F-16C8A-01 (High, blocks): a healthy E1 or E2 build that outlives its index-key lease is killed every time

- **Where:** `src/upms/worker.py`, `_LeaseWatchdog._watch` (grace removed, exit at `remaining <= 0`) together with `Worker._seal`, which renews the index lease only once it has expired: `if self.clock() >= index_lease.deadline: index_lease = self._lease()` in the span loop and again before `builder.seal`.
- **Cause:** before 16c-8a the watchdog fired at deadline + 0.5 s, so a worker that reached its next span boundary within the grace renewed the lease and lived. Now the watchdog fires at the deadline itself, while the worker can only renew after the deadline. The watchdog thread wins the race. The A tier (`_seal_a`, `_embedding_inputs.check`) renews 15 s ahead of the deadline and is not affected.
- **Evidence:** reviewer probe `long_e1.py` drives `Worker._stage` on a real clock with the daemon's lease shape scaled down: index lease 0.4 s, unit lease 30 s, 30 spans at 30 ms each, fake store and client, real analyzer and builder. Candidate `3112691`: exit 124 in 3 of 3 runs. Parent `d623bf4`: exit 0 in 3 of 3 runs, completing with spans 13 and 27 failed `key` (a pre-existing weakness: a span whose analysis straddles the deadline fails `index_lease.use`). Log: `.dev/logs/r16c8a/long-e1-watchdog.log`.
- **Effect at production scale:** a build holds one index lease for its whole batch (`BATCH_SPANS = 256`). Any batch whose analysis takes longer than 60 s after the index-key unwrap now exits 124. The retry stages the same batch and dies the same way, so the scope's E1 or E2 never publishes and stays in the delta. No test covers it: Sol's S-7 test exercises the watchdog alone, and `LongCapture` uses an injected clock against which the watchdog only re-checks on `hold`.
- **Repair required:** renew the index lease ahead of its deadline with a margin, as `_seal_a` does (in the span loop and before `seal`), so no key is held past its deadline and no healthy build is killed. Add a real-clock test with a scaled lease that a build must cross and complete with exit 0 and no `key` failures, and a mutant that renews only at or after the deadline. State the renewal rule in README I-97.

### F-16C8A-02 (Medium, blocks): V-3 changed the overview's recency axis without authority or test

- **Where:** `src/upms/overview.py:80`, `:94` and `:300` select and expire "recent events" by `e.observed_at >= now - 7 days`. Unchanged code, but before 16c-8a `observed_at` was always the commit time; now it is the adapter's frame time, or `NULL` (`capture.py:474-478`, `747-748`).
- **Evidence:** reviewer probe `probe8a_db.OverviewRecency` captures five user turns through the real adapter path, with frame time now, `unknown`, omitted, ten days ago and one year ahead, drains the projection and pages L1. Candidate: present `{now: True, unknown: False, omitted: False, ten_days_ago: False, future: True}`, 2 stored hub lines. Parent `d623bf4`, same probe: all five present, 5 stored hub lines. Logs: `run4-verbose-and-probe.log`, `run5-probe-parent.log`.
- **Effect:** a captured turn whose time the adapter cannot observe never appears among recent events; a back-dated turn is hidden; a future-dated time (accepted by `parse_frame`, which checks only for a UTC offset) stays "recent" until a week after that date, since the expiry `DELETE` also keys on `observed_at`. D4 §11.1 lists "recent events with attribution" without defining recency, so the old commit-time behavior was the implementation's reading; 16c-8a changed it as a side effect and its README entry (I-107) does not mention the overview.
- **Repair required:** either keep hub recency on `committed_at` (consistent with the commit-axis filters V-3 itself tests), or record a proposed reading for unknown and out-of-range observation times and route it to D4. Test the unknown, back-dated and future branches either way. Consider bounding adapter time against commit time at capture.

### F-16C8A-03 (Low): the V-3 schema reading departs from D4 §5.2's notation and has no integrity constraint

- **Where:** `0041_unknown_observed_time.sql` makes `canonical.event.observed_at` nullable. D4 §5.2's `event` row lists `observed_at` without the `?` it puts on optional fields (`stated_occurrence_time?`, `session_id?`). §5.1 allows precision `unknown` but does not say what the time column then holds.
- **Gap:** no `CHECK` ties a null time to precision `unknown` (or `exact` to a non-null time); a later writer can store `(NULL, 'exact')`.
- **Repair required:** add the constraint, and send the nullability reading (already marked proposed in I-107) to the D4 owner for the §5.2 notation.

### F-16C8A-04 (Low): production branches with no test or mutant

- `lifecycle.py:488`: correction now writes precision `exact`, and redaction copies the source's precision (including `unknown`). No test reads either.
- `worker.py` `_seal_a` carry branch: the new intermediate `watchdog.hold(prior_key)`. Reviewer mutant `rev_carry_hold_removed` survived its nearest test.
- `objectstore.py:128`: `follow_symlinks=False`, which makes a symlinked store directory fail the owner check. Reviewer mutant `rev_store_follow_symlinks` survived `test_V68_wrong_owner_object_store_rejected_before_chmod`.
- **Repair required:** a test and a killed mutant for each, or a recorded reason none is needed.

### F-16C8A-05 (Low): the S-7 backup-process oracle is a proxy

- **Where:** `test_increment16c8a.Structural.test_S7_backup_process_never_opens_kms_file`.
- **Cause:** the backup worker is started with a nonexistent configuration that names no KMS store, and the audit hook counts opens of one fixture path. Only a mutant hard-coded to that path (`c16c8a_s7_backup_reads_kms`) can fail it; a backup worker that read the KMS store named by a real configuration would pass.
- **Repair required:** start the worker from a real product configuration whose KMS store exists, and count any open under the KMS directory (and any KMS credential in its environment).

### F-16C8A-06 (Low): mutants that do not test their case's claim, and two evidence mutants missing

- `c16c8a_s9_no_purge_checkpoint` removes the `purge.mid_rewrite` failpoint; its test fails because it cannot reach the crash point, which says nothing about plaintext.
- `c16c8a_s8_late_objection_delta` adds one field name that the literal scan looks for (acceptable for an inspection case, but it shows only the name check).
- V-26's evidence mutant "membership overwritten in place" is neither registered nor discriminated: the test reads a single history row for a fork that joins at open.
- The 16c-6c transcription omits the archived `terminal_paste_authored` mutant (paste recorded as `A`); its anchor changed in 6c round four, and `c16c6c_r4_paste_end_restores_class_a` does not mutate the paste-to-`R` claim itself.
- **Repair required:** claim-level mutants for S-9's crash scan and V-26, and re-anchor the paste mutant.

### F-16C8A-07 (Low): evidence kept outside the suite or sanitized past use

- S-9's independent write tap (`.dev/wip/s8a/write_tap.py`) is a one-off script, not a repeatable test or bound record.
- The intermediate HC-1(c) failure log keeps only `AssertionError`: the fixture's `self.fail(diagnostic)` reason was stripped, so the failure cannot be classified (see "HC-1(c)" below).
- **Repair required:** keep the tap as a skip-guarded test or a hashed evidence record, and keep content-free reason codes in sanitized logs.

## Weakened tests (question 2)

None found.
- `tests/test_index.py`: the stalled-read test keeps `proc.wait(timeout=1) == 124` with a 0.25 s lease, which is tighter than the old 0.35 s lease-plus-grace. The cleanup test keeps its 0.6 s sleep against a 0.4 s lease; only comments and the removed `watchdog_grace=` arguments changed.
- `tests/test_increment16c_db.py`: `LongCapture` lost `builder.watchdog_grace = 5`, an attribute that no longer exists. Its A-tier path renews 15 s ahead of each deadline against 4 s clock steps, so no assertion was loosened. (It also cannot reveal F-01, see above.)
- `tests/review_mutants.py`: `c9_watchdog_disabled` was re-anchored to the new line and still kills. `main` now checks anchors only for the selected prefix; an unprefixed run still checks all. The registry holds 15 stale anchors outside 16c-8a's prefixes (I confirmed 1,469 definitions, 15 invalid).

## Test strength (question 3), sampled

| Case | Drives the real owner and the case's outcome? | Note |
|---|---|---|
| V-3 | Yes: adapter turns through `capture_turn`, exact, `unknown` and omitted; commit-axis search filter | Overview reader not covered (F-02) |
| S-7 | Watchdog in isolation only | F-01, F-05 |
| S-6 | Yes: frame names and MD5/SHA-1/SHA-256 in tombstone, ancestry, release, processing and both log copies | Mirror variant not run here (sandbox) |
| DENY-1 | Yes: row-level security hides `canonical.principal` from the core role; corrupt entry; seven operations plus capture | |
| T111 | Yes: satisfiable patched tag, E2 rows exist, structural route serves the privileged reader only; note written after the read keeps `[]` | Hub-line and rendering branches stay with the earlier 6c test |
| V-56 | Yes: as the evidence row states | |
| FRAME-1 | Yes: sealed MCP note frame opened | |
| V-2 | Yes: node-loss path with trace (the audit's gap) | Skipped in my sandbox |
| V-9 | Yes: all four kinds, wrong-wrapper refusal, raw/hex/base64 scan of every table | |
| V-26 | Join position and cutoff yes | Missing evidence mutant (F-06) |
| V-51 | Yes: logical ID compared | |
| V-61 | Yes: corrupts the loaded receipt and observes containment | |
| V-68 | Yes for both owners | Symlink branch untested (F-04) |
| T10 | (e) real second daemon, lease expiry forced by SQL; (f) search reports the failed span | (e) skipped in my sandbox |
| S-9 | Relations, files, WAL, stderr | Write tap outside the suite (F-07) |

No case marked closed was missing a branch the audit listed, except as noted.

## Mutants (question 4)

- All 38 `c16c8a_` definitions and all 82 `c16c6c_` definitions have valid anchors, and every intended test exists exactly once. The `c16c6c_` set matches the 36 archived round-one definitions (one omitted, F-06) plus later rounds.
- I ran 18 of the 38 `c16c8a_` mutants (weighted to V-3, S-7, V-68 and the data/authority cases) and 3 `c16c6c_`: all killed by their intended test. Details in "What I ran".

## Authority questions (question 5)

- **V-10: not a D4–evidence conflict; a fixture defect for the evidence owner.** Evidence V-10: "F-MIX "我们用 Kubernetes 部署服务" → assert byte ranges [zh-Hans][en][zh-Hans]. Mutant: one span per message". D4 §8.3: "below 0.8 the tag is `und`". I reproduced the pinned detector: ranges 0–10, 10–21, 21–33; the Latin run is `und`/`Latn` at 0.095265. The case's oracle (byte ranges) and mutant are already realized by `test_increment16c6b_db...test_V10_V42_capture_offsets_and_confidence_threshold`. Only the `[en]` label presumes a detector result D4's threshold does not give. Ask the evidence owner to pick a run the detector tags confidently or drop the label. Not a SERIOUS CHALLENGE.
- **W-23: a real tension under the natural reading.** Evidence W-23 (added in 1.3): "mixed "部署 deployment" query matches zh-only and en-only spans". D4 §10.3 item 10 (D-205 B20): "The words of `query_text`, and of each alternative, must all occur in one span." Evidence 1.79's own Q4-4 says "Only the one-span record matches". Read as spans holding text of one language, W-23 contradicts both. A reconciling reading exists: spans tagged only `zh` and only `en`, each holding both words; that still discriminates "first language only", because the `en` rule (UAX #29) and the `zh` dictionary tokenize 部署 differently. Route to the evidence owner to reword W-23; it is testable now under the reconciling reading. Not a defect of D4.
- **V-16: not a conflict.** Evidence: "WAL gaps ≤ 60 s" over 8 simulated days. D4 §14.3: "write-ahead-log archiving (`archive_timeout = 60 s`)". The first is the observable consequence of the second. The real difficulty is test design: PostgreSQL's timer runs on real time, so simulated days cannot drive it, and with no WAL activity no segment is switched, so raw inter-arrival gaps exceed 60 s legitimately. The evidence owner should state the oracle as "under continuous writes, no committed WAL stays unarchived longer than 60 s plus archive latency, measured in real time", and the simulated-day branches stay as they are.
- The existing V-13 and V-64 questions are the ledger's and I did not re-judge them.

## HC-1(c) intermediate failure (question 6)

- The failing test, `test_increment16c_db.HostEntryPoint.test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec`, dates from 16c-2 (`071b85c`). Neither it nor `hostcheck.py` / `_hostcheck_tool.py` changed in 16c-8a.
- It failed in `client.call("hostcheck")`, after both readiness markers (`upmsd: serving` and the startup host check): the daemon closed the connection and the fixture raised `self.fail(diagnostic)`. The only 16c-8a change on daemon startup, the object-store owner check, runs before `serving` and passed in that run.
- So it is most likely an inherited flake in the ptrace-confined on-demand host check under load (another Sol run shared the host). I cannot prove it: the sanitized log dropped the reason (F-07), and I could not rerun the test, since it needs Unix sockets my sandbox refuses.

## What held

- **Object-store owner check:** `lstat` per directory, refusing non-directories and other owners before `chmod`. It cannot be bypassed by a symlinked directory (the check does not follow links, and the later opens use `O_NOFOLLOW`). A same-user race between `stat` and `chmod` remains, outside D4 §3.2's threat model.
- **Downstream readers of observed time:** search time filters use the commit axis only (`search.py:174-191`); restore replays logged operations, not captures, so stored observations come back from the base backup unchanged; the replica and archives copy the column; lifecycle copies it on redaction. Only the overview reads it (F-02).
- **S-7 deadline origin:** worker deadlines come from `IndexJobs._lease`, `unwrapped_at + 60 s` on the daemon's monotonic clock, with fresh unwraps for unit, index and segment keys, so the watchdog now bounds the hold at 60 s from unwrap (subject to F-01 and to thread scheduling, which I-97 records).

## What I ran

All runs `nice -n 19`, one process at a time, from `.dev/wt8a` at `3112691` with a clean tree. My sandbox refuses Unix-domain sockets, so PostgreSQL ran over TCP (`UPMS_PG_TCP=1`), and tests that need Unix sockets for daemon, replica-log or standby endpoints skipped or errored on the socket call. Logs are in `.dev/logs/r16c8a/`.

| Run | Result |
|---|---|
| `tests.test_increment16c8a tests.test_increment16c8a_db`, Unix sockets (`run1`) | 9 class set-ups failed: `could not create Unix socket` (sandbox) |
| `tests.test_increment16c8a -v` (`run2`) | 6 passed in 1.475 s |
| `tests.test_increment16c8a tests.test_increment16c8a_db`, TCP (`run3`) | 31 ran: 27 passed, 3 skipped (T10(e), S-9 crash, V-2: Unix-socket endpoints), 1 error (S-6 mirror: replica log server socket refused by sandbox) |
| `tests.test_increment16c8a_db` + reviewer probe, TCP, verbose (`run4`) | 26 ran: 22 passed, same 3 skipped and 1 sandbox error; probe output as in F-02 |
| reviewer probe on parent `d623bf4` source (`run5`) | 1 passed; all five turns recent (F-02) |
| `tests.test_index tests.test_increment16c_db tests.test_capture tests.test_lifecycle tests.test_increment16c8a`, TCP (`run6`) | 117 passed, 4 skipped, in 197.9 s |
| `long_e1.py` on candidate and parent (`long-e1-watchdog.log`) | candidate exit 124 ×3; parent exit 0 ×3 (F-01) |
| `lang.tag` on the V-10 fixture (`v10-native.log`) | 0–10 zh/Hans 1.0; 10–21 und/Latn 0.095265; 21–33 zh/Hans 1.0 |
| anchor check, whole registry and both prefixes | 1,469 definitions, 15 invalid (none `c16c8a_`/`c16c6c_`); 38 and 82 valid |
| unit-level mutants (`mutants-unit.log`): each in a copied tree, its intended test against an unmutated control | 13 runs: 6 `c16c8a_` (S-7 grace, S-7 backup KMS, V-68 store, V-68 socket, S-8, W-1), `c9_watchdog_disabled`, 3 `c16c6c_` (directory owner, S-7 cache expiry, MCP unknown tool) all killed by their intended test; reviewer probes `rev_watchdog_grace_5` killed, `rev_carry_hold_removed` and `rev_store_follow_symlinks` survived (F-04) |
| DB mutants, TCP (`mutants-db.log`) | 12 `c16c8a_` mutants, all killed by their intended test: V-3 ×2, DENY-1 ×2, V-56 first, T111 note tags, V-9 hub key, V-61, V-51, FRAME-1, T10(f), S-6 frame |

Reviewer scripts (outside the candidate tree): the overview probe is `.dev/logs/r16c8a/probe/review_probe/probe8a_db.py` (SHA-256 `a49d037c24b2fd62df3531c32e84bf06c2864098e9ff52b2b36d2243232ba3ff`); `long_e1.py` `674997c8041c55189ec75d0240b8403f1a943ae17eeae718516b58170985c747` and `run_unit_mutants.py` `6f07333ddc4e2271f1ca469ac2ec839fedafd23de1707c16e1fbf484784303db`, copied to `.dev/logs/r16c8a/probe/`.

Not run: the whole suite; the 3 Unix-socket tests and the S-6 mirror test of the new module; HC-1(c); the S-9 write tap; the remaining 20 `c16c8a_` and 79 `c16c6c_` mutants. Mutant runs here execute only the intended test against an unmutated control, not the whole suite.

## Limits and declarations

- **Realized results:** I ran development checks and probes on synthetic fixtures. Null envelope: the candidate's two new modules (except the four socket-bound tests), the touched modules, 13 unit-level and 12 DB mutant runs (18 of 38 `c16c8a_`, 3 of 82 `c16c6c_`), two reviewer probes, the pinned language detector. Not examined: whole-suite behavior, process-level daemon/replica tests, pilot-scale timing (F-01's 60 s scale is inferred from the scaled probe and the code), the write tap, Sol's T148/T167 timings beyond one rerun, W-18 beyond one rerun.
- **Variants:** one candidate commit, compared with its parent for F-01 and F-02. The probes are stimuli, not variants. No result changed a probe after it was seen, apart from fixing the first `long_e1.py` call (it built a watchdog with the candidate's signature, which the parent rejects; switched both sides to `_stage`).
- **D1/D2 authority:** no judgment here relies on D1 or D2. The authority questions rest on D4 0.77 and evidence 1.79; I searched evidence 1.79 and its change history for W-23 and B20, and found Q4-4 as the only other text bearing on W-23.
