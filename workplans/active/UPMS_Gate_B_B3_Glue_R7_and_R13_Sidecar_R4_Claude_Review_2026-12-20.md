# UPMS Gate B: review of the B-3 glue amendment r7 and the R13 socket-sidecar amendment draft r4

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. W is `R/.dev/wt16m` on branch `upms-increment-16c-merged`. S is `R/.dev/wip/i16c/snap-b3r7`, an export of commit `718fc47`.
- **S against the commit.** I compared all 2,011 tracked files of `718fc47` with S using `git hash-object`. All match. (`src/upms/_hostcheck_tool.py` is a symlink in Git and in S, with the same target text.) S also holds `__pycache__` files and a `upms-host-*` directory left by the integrating session's suite run. Neither is tracked.
- **Staging manifest r7.** All 52 rows match. Repository files were checked relative to S and `.dev` files relative to R. The B-0d r4 ratification's 15 rows also match S.
- **Codex's delivery snapshot.** `R/.dev/logs/s16cb3j/candidate-delivery` equals S in `src` and `tests`, except for an empty sandbox residue folder, `src/upms/.claude/.cc-writes`, in Codex's copy.
- **Writes.** I changed nothing in S or W and made no git writes. My only written file in R is this review. Test copies, mutant copies and the reviewer harness were under `$TMPDIR` only and are deleted. The appendix lists every edit so the work can be rebuilt.

## Verdicts

| Part | Verdict |
|---|---|
| B-3 glue r7 (amendment draft r7, staging manifest r7, report r7, code diff `b5842f8..718fc47` in `src` and `tests`) | **PASS with repairs.** All eight F-R7 findings close in the code. I rebuilt the 35 review mutants on S. 28 are killed by tests I ran. The other 7 need PostgreSQL. Codex's PostgreSQL witness logs on the same source show each of them killed at the targeted assertion. The verifier restore hold is real at both the helper and the caller. It refuses before custody, stage keys or payloads. The stage `CREATE DATABASE` has a client deadline and a server deadline. The frozen fingerprint manifest pins the shell, loader and libc, and the tests read it rather than recompute it. I found no wrong-result, containment, lock-ownership or key-custody defect. One Medium remains: most guards that r7 itself adds have no test that fails when the guard is removed (F-R8-01). This is the same pattern as F-R7-01. Five Low items follow. |
| R13 socket-sidecar amendment draft r4 | **PASS.** It only rebinds. It carries r3 by hash, binds B-3 r7, the r6 review and capacity r6 by their exact hashes, and keeps the option (a) rows held. |

**Readiness for owner ratification.** B-3 r7 plus R13 r4 is ready for owner ratification **only together with the owner's SC-R4-1 decision**, and only if that decision is option (a). The ratification record must also:
- keep SC-R5-INIT as an open hold on every installed anchor and verifier start;
- state that the verifier restore route stays held. Ratifying r7 gives no path that produces a verified recovery image. That path needs a successor revision with per-operation restore boundaries, as capacity r6 asks;
- state that the 30-second stage deadline, the 32 MiB template ceiling and the 2,412-second anchor window are provisional fixture sizing;
- carry F-R8-01 to F-R8-06 to the next revision.

If the owner chooses option (b), r7 is not ready.

**Counts.**
- Serious Challenges: two, both carried. SC-R4-1 is still waiting for the owner. SC-R5-INIT is carried, with its wording now accurate.
- New findings: 0 High, 1 Medium, 5 Low (F-R8-01 to F-R8-06).
- Prior findings: all eight F-R7 findings close.
- Mutants: 62 single-edit mutants in all.
  - The 35 review mutants: 28 killed here, 7 killed in Codex's PostgreSQL logs.
  - 27 fresh mutants: 8 killed here. By my reading, 6 more would be killed by the PostgreSQL tests. 13 survive every test.

## SERIOUS CHALLENGES

### SC-R4-1 · Anchor cluster and selection workdir. Carried, held for the owner

**Route to:** the product owner, as owner of 0.42 §B3 and of the E24 key-free launch decision.

Unchanged from r6. `_OPTION_A_OWNER_DECISION_SHA256 = None` (S `src/upms/gateb_recovery.py:140`). The installed inventory refuses `anchor-data`, `archive-selection` and `anchor-socket`. R13 r4 keeps the row held. **Owner decision still needed** (Q-1). My recommendation is unchanged: option (a).

### SC-R5-INIT · An installed `initdb` starts unattested host programs. Carried

**Route to:** the product owner as owner of 0.42 §B3.2 (children and workload attestation), and the D4 E24 owner.

**What r7 does.**
- `Workload.initializer_path` checks three fixed host paths: `/bin/sh`, `/lib64/ld-linux-x86-64.so.2` and `/lib/x86_64-linux-gnu/libc.so.6` (S `src/upms/gateb_b3_workload.py:25-27`, `:457-491`).
- Each file is opened through a trusted root walk and checked for root ownership, no group or other write bit and its SHA-256. After that it is re-stat'ed on the path, with identity and ctime compared.
- The shell's ELF interpreter must name the pinned loader path.
- The check runs inside `launch_inputs`, the last observation before the native create call (`gateb_b3_glue.py:230-240`).
- Installed production still holds, because `initializer_fingerprints` defaults to empty.
- The fixture reads expected hashes from `tests/gateb_b3_initializer_fingerprints.json` (tests `:1019`, `:1889`).

**What I checked.**
- **The three frozen hashes are this host's files.** `/usr/bin/dash` (`4f2912…`), `/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2` (`f2e305…`) and `/usr/lib/x86_64-linux-gnu/libc.so.6` (`fd9f18…`) match the manifest. dash needs only `libc.so.6`, and its interpreter is `/lib64/ld-linux-x86-64.so.2`. No test hashes a host file at test time any more.
- **The `PATH` pin is now tested.** The PostgreSQL witness asserts PostgreSQL's "no usable system locales were found" warning for both initializers (tests `:2091`, `:2094`). It also asserts 5 collations in the verifier (`:2182`). Codex's G01 log on S fails at exactly that assertion.
- **New information for Q-2.** The integrating session's suite log prints the package inventory. The package's own `lib/ld-linux-x86-64.so.2` and `lib/libc.so.6` have the same SHA-256 as the host loader and libc above. So in this fixture, route (i) admits no loader or libc bytes beyond those the package already attests. Only dash is new. Route (i) still trusts the host paths and the host loader's configuration. `/etc/ld.so.cache` and `/etc/ld.so.preload` are not bound (the preload file is absent on this host). The draft names loader configuration as a qualification duty (draft r7 lines 77-79).
- **Descendants.** The question whether containment in the attempt group is enough for `postgres --boot`, `--single` and the shell is still open. r7 states it correctly.
- **Gaps.** The interpreter check and the ctime recheck have no failing test (N09, N10 in F-R8-01). A failure of the trust walk escapes as an unmapped `ValueError` (F-R8-02).

**Owner decision needed:** yes (Q-2). Until the owner decides, every installed anchor and verifier start stays held. r7 keeps it held.

## Findings

### F-R8-01 · Medium · Most guards that r7 adds have no test that fails when they are removed

**Where.** The table below. The appendix gives each edit.

**Evidence.** I made 27 fresh single-edit mutants (N01-N27) of guards that r7 adds. Each ran on a fresh copy of S against `tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`: 140 tests, 7 PostgreSQL cases skipped. The baseline passes. Results:
- **Killed here: 8.** N07, N11, N12, N17, N18, N19, N23, N27.
- **Would be killed by the PostgreSQL tests: 6.** I judged these by reading those tests: N01, N02, N08, N20, N21, N22.
- **Survive every test: 13.**

| Mutant | Guard removed (S path) | Here | PostgreSQL suite |
|---|---|---|---|
| N03 | server `statement_timeout` on the stage session (`gateb_b3_helper.py:617-618`) | survived | No. At 50 ms the client deadline also fires and gives the same reason. |
| N04 | client deadline on the stage wait (`:622`) | survived | No. The server timeout gives SQLSTATE 57014 and the same reason. |
| N05 | refusal of a stage that completes after the deadline (`:623-624`) | survived | No |
| N06 | 32 MiB `template0` size ceiling (`:614-615`) | survived | No |
| N09 | shell interpreter must name the pinned loader (`gateb_b3_workload.py:486-489`) | survived | No |
| N10 | identity and ctime recheck on the path (`:483-485`) | survived | No |
| N13 | payload reread checked against the signed digest, at its call site (`archive.py:1292`) | survived | No |
| N14 | log reread checked against the signed digest (`upgrade_source.py:464`) | survived | No |
| N15 | sample and position errors mapped to a hold in `delivered` (`gateb_b3_capacity.py:182-183`) | survived | No |
| N16 | checkpoint worker errors mapped to a hold in `resume` (`:201-202`) | survived | No. Only the `__enter__` path is tested, and `__enter__` wraps psycopg errors itself. |
| N24 | the drain loop continues while paused (`gateb_b3_helper.py:397`) | survived | No. Near-equivalent: an early child exit refuses either way. |
| N25 | only WAL segment and `xlogtemp.N` names count as regular files in `pg_wal` (`gateb_b3_capacity.py:110-112`) | survived | No |
| N26 | data-dump deadline checked before the final wait (`upgrade_capture.py:430-431`) | survived | No |

**Why this matters.** These guards carry the closure of F-R7-02 (stage deadlines, template ceiling), F-R7-03 (interpreter and identity), F-R7-05 (error mapping) and F-R7-06 (same-byte rereads at their call sites). The `read_part` unit test (N12) proves the helper, not its use. Codex's campaign covered the 35 review guards and the earlier lists. It did not target the guards r7 itself adds. That is the same gap F-R7-01 found in r6.

**Repair.**
- Test each stage deadline half alone: patch the client deadline long to get a server-only expiry, and patch out `set_config` to get a client-only expiry. Add an oversize-template case.
- Make the trust root of `_verify_initializer_file` injectable. Then test a wrong interpreter and a replaced file.
- Swap a payload and the log between validation and use at their real call sites.
- Raise a psycopg error from `_positions` during `delivered`, and fail a checkpoint during `resume`, inside `child_output`.
- Add a stray regular file to a fake `pg_wal`.
- Expire the data-dump deadline before the final wait.
- Make the removal of each guard the author adds part of the author's own mutation campaign.

### F-R8-02 · Low · A failed trust walk in the initializer check escapes as an unmapped `ValueError`

**Where.** S `src/upms/gateb_b3_workload.py:474-491` catches only `(OSError, Held)`. `trusted_directory` raises `LockUnavailable`, a subclass of `ValueError` (`src/upms/gateb_lock.py:22`, `:36`, `:46`). The empty-path walk (`gateb_b3_workload.py:464-466`) is outside any mapping too, as it was in r6.

**Evidence.** My sandbox shows the host root as uid 65534. There, the unmodified test `test_initializer_refuses_unpinned_runtime_and_nonempty_path` errors with `upms.gateb_lock.LockUnavailable: untrusted lifecycle lock directory`, raised from `_verify_initializer_file`, instead of `b3_initializer_*_unproved`. In the helper, this exception reaches `except Exception` and ends service. The holder sees `b3_helper_lost`. That is fail-closed, but the named refusal is lost.

**Repair.** Map `LockUnavailable` to the component's reason. Add a negative with an untrusted parent directory.

### F-R8-03 · Low · The 2,412-second anchor window is safe but not derived from its stated inputs

**Where.** `stream_timeout` (S `src/upms/gateb_b3_helper.py:71-80`), draft r7 lines 166-170, report r7 line 39.

**Evidence.**
- **The byte count.** The formula is `120 + 576/8 + (72 + 2) × 30 = 2,412 s`. The 576 MiB is the 384 MiB committed-payload ceiling plus the 192 MiB ceiling for both ordinary dumps (capacity r6 lines 131 and 138). Only the dump bytes pass through the anchor restore pipe. Yet each of the two restores, tenant and canonical, gets the whole window.
- **The endpoints.** The two endpoint checkpoints that the "+2" counts run outside the stream deadline. The baseline runs in `AnchorPace.__enter__` before the child starts. The end boundary runs after the child exits (`archive.py:1231-1241`). So "74 windows for the slice schedule and endpoints" overstates what the window covers.
- **No per-part cap.** Code does not cap the per-part input. Capacity r6's per-component caps are carried code obligations. Today the stream deadline is the effective bound.
- **Consistency with capacity r6.** There is no conflict. Capacity r6 sets no wall-clock limit on the anchor. Its one-hour windows bound the source reader and the verifier. It asks for checkpoint-confirmed pacing and a hold on any checkpoint timeout, and the code does both. The anchor phase can take about 82 minutes: 2 × 2,412 s plus the endpoint checkpoints.

**Repair.** Either derive each part's window from the 192 MiB dump ceiling once intake enforces it, or call 576 MiB a deliberate margin. Correct "and endpoints". If the owner wants a bound on the anchor phase, put it in the capacity amendment.

### F-R8-04 · Low · The verifier inventory proves that no objects were added, not that the cluster is unchanged

**Where.** `verifier_inventory_empty` (S `src/upms/gateb_b3_workload.py:152-194`); draft r7 lines 148-157.

**What it checks.**
- In the connected database and the shared catalogs:
  - every OID of 16384 or above;
  - dependencies;
  - security labels;
  - role and database settings;
  - the database rows;
  - the extension list.
- All large objects, checked explicitly.

**What it does not see.**
- Changes to existing bootstrap rows:
  - ACL columns after `GRANT` or `REVOKE` on built-in objects;
  - `COMMENT ON` built-in objects;
  - `pg_init_privs`.
- Objects in `template1`, which is not connected.
- The contents of `template0`. The stage probe copies `template0`, but only its row and size are checked.
- Unpinned settings that `ALTER SYSTEM` writes to `postgresql.auto.conf`.

**Why it stays Low.** Exclusive initialization, the empty held directory, the stopped control readback and the peer checks mitigate this, and the restore is held. The draft's wording ("objects added after bootstrap") is accurate. It says that the exact installed template is still open.

**Repair.** Before lifting the restore hold, compare a schema and ACL digest of all three databases, plus `postgresql.auto.conf`, with the pinned fresh `initdb` output, or bind the template by digest.

### F-R8-05 · Low · The stranded-child fixtures pass only when the runner resets SIGINT

**Where.**
- The fixture's stand-in postmaster is a forked Python process in a `signal.pause()` loop (S `tests/test_gateb_b3_glue.py:1521-1528`).
- The helper stops postmasters with SIGINT (`src/upms/gateb_b3_helper.py:323`).
- The runner fix is `env --default-signal=INT,QUIT` (`R/.dev/logs/s16cb3j/campaign.py:110`).

**Evidence.**
- **What failed.** `final-quick/BASE.log` fails exactly the five HelperDeath stop fixtures with "child remained alive" (lines 27-45).
- **Why.** A background job of a non-interactive shell starts with SIGINT and SIGQUIT ignored. Python keeps an inherited ignored SIGINT, and the forked stand-in ignores the helper's fast-shutdown signal.
- **The rerun.** With the runner fix, `signal-baseline` (5 tests) and `normalized-quick` (142 tests) pass on the unchanged delivery snapshot.
- **Conclusion.** The author's explanation is consistent with the logs.

**Product dependence: none for real children.**
- PostgreSQL's postmaster installs its own SIGINT handler and sets its own signal mask.
- The helper stops non-postmaster children with SIGKILL (`gateb_b3_helper.py:323`).
- The legacy path resets SIGINT before exec (`src/upms/upgrade.py:315-316`).

The suite itself does depend on how it is launched.

**Repair.**
- Set SIGINT to default in the fixture child before `signal.pause()`, so the suite passes from any shell.
- As hardening, the native birth path could normalize dispositions and the signal mask before exec.

### F-R8-06 · Low · The report's evidence table mixes snapshots without saying so

**Where.** Report r7 lines 100-136, with the explanations at lines 72 and 96.

**Evidence.**
- **Where the cells come from.** For 34 of the 35 review guards, the "Review replay KILLED (142)" cells come from `quick` on the first snapshot, whose tests differ from S. new-H03 survived there and in `final-witness`. Its KILLED (142) comes from `normalized-quick` on the delivery snapshot.
- **What exists on S.** Each of the 35 has a single-test focused witness (`normalized-witness`), and there is a passing 142-test baseline.
- **Impact.** The prose says this, but the table does not. My reruns on S (28 direct) and the 7 PostgreSQL logs support the claim, so no wrong conclusion follows.

**Repair.** Label each column with its snapshot.

## Attack points the coordinator asked about

**Does each F-R7 finding close in code?** Yes. See the closure table. For F-R7-01, I rebuilt all 35 review mutants on S, not just a sample:
- **Killed here: 28.** C01-C12, H01-H08, W05-W07 and A01-A05, each by the new named test.
- **Killed in Codex's PostgreSQL logs: 7.** W01, W02, W03, W04, G01, P01 and S01 survive here because their witnesses need PostgreSQL. Codex's `normalized-witness` logs on S fail each one at the targeted assertion:
  - the capacity witness says "Held not raised" for W01-W04;
  - the locale warning is missing for G01;
  - the held reason appears instead of `image_verification_target` for P01;
  - the hashed SubPlan is not refused for S01.
- **The sample asked for** includes G01, C05 (anchor WAL limit), C11 (checkpoint deadline), C04 and W01 (checksum), H06 and H07 (selection descriptor), and W03 and W04 (capacity override). All are covered.

The 27 fresh mutants are in F-R8-01.

**F-R7-02.**
- **The verifier restore hold is real.**
  - *At the helper.* The wire operation refuses `verify-restore` first (`gateb_b3_helper.py:206-207`), before any slot use. The reason is in `_REFUSALS`, so the channel survives.
  - *At the caller.* `_restore_database` refuses whenever a launcher is present (`upgrade_capture.py:476-477`). `verify_prepared` refuses at `:549-550`. That is after the binding, anchor, target and inventory checks, and before the role-database read, `upgrade_custody._parent`, `open_verified`, key import, payload publication and restore.
  - *Before the body.* The `@guarded` decorator only admits the call.
  - *The witness.* The PostgreSQL witness calls the real function with `stage_keys=None` and a namespace `cfg`. It gets the held reason, and `store.publish` is not called. Any later step would raise a different error, so the witness pins the order.
- **The stage `CREATE DATABASE` deadline is enforced on both sides.**
  - The server side is the session `statement_timeout` (`:617-618`).
  - The client side is `conn.wait(..., timeout=...)` (`:622`). In psycopg 3.3.8 it raises `_WaitTimeout`, a subclass of `psycopg.OperationalError`. That error is caught, a cancel is sent and the reason becomes `b3_verifier_stage_deadline_unproved`.
  - The test cannot tell the two sides apart (N03, N04).
  - The checks before the deadline (inventory and template size) run under no deadline of their own.
- **The 2,412-second window is not in conflict with capacity r6.** It is mislabeled (F-R8-03).

**F-R7-03.** The frozen manifest pins the shell, loader and libc, and the tests read it from the file. Nothing is recomputed from the host. The wording in the draft, the report and the owner question now matches what is bound. One gap: the loader's own configuration is unbound, and the draft states this as a qualification duty. See SC-R5-INIT.

**New defects.**
- *Wrong results.* None found. The v5 oracle and the anchor comparison are unchanged.
- *Containment and stranded children.* The checkpoint worker is no longer a daemon thread. It is cancelled and joined before its session closes, including when `__enter__` fails (tested by N17-N19). After a failed cancel the join waits for the 30-second server timeout of the running statement. That is acceptable.
- *Lock ownership.* The stage probe runs inside the holder's `write_phase("scratch:verify")`. A deadline refusal releases those shared locks and keeps the stage residue. The scratch removal still needs the attempt drain. That matches the draft.
- *Deadline handling.* The dump deadline now runs through child exit (`upgrade_capture.py:127-140`, `:418-433`).
- *Key-free intake.* No new descriptor and no new environment flow. The only defect found is F-R8-02.

**The SIGINT explanation.** It is consistent, and the product does not depend on inherited signal dispositions for real children (F-R8-05).

**R13 r4.** It only rebinds. It carries r3 (`1bbe4b0a…`) and binds B-3 r7 (`b4227eba…`), the r6 review (`de46357d…`) and capacity r6 (`185dffbd…`). All four hashes match S. It keeps the option (a) row held and repeats r3's inventory scope, which still matches `gateb_recovery.py`. It changes nothing else.

## Closure of prior items

### The r6 review (`…B3_Glue_R6_and_R13_Sidecar_R3_Claude_Review_2026-12-20.md`)

| Item | State | Evidence |
|---|---|---|
| SC-R4-1 | **Held for the owner** | `gateb_recovery.py:140`; R13 r4. |
| SC-R5-INIT | **Held; wording now accurate** | Shell, loader and libc pinned by the frozen manifest; PATH pin tested. Residuals: N09, N10, F-R8-02. |
| F-R7-01 untested r6 guards | **Closed** | 35 of 35: 28 rerun here, 7 by Codex's PostgreSQL logs on S. New r7 guards: F-R8-01. |
| F-R7-02 capacity r6 duties | **Closed** | Capacity r6 bound. Verifier restore held at the wire and the caller. Separate stage deadline on both sides. `pg_checkpoint` or superuser check (`gateb_b3_capacity.py:61-65`), tested without PostgreSQL (N07) and with it (`SET ROLE`, `tests/test_gateb_b3_capacity.py:77`). Window derivation: F-R8-03. |
| F-R7-03 runtime wording | **Closed** | See SC-R5-INIT. |
| F-R7-04 dump statement timeout | **Closed** | Draft lines 85-89. The dump deadline runs through the final wait. |
| F-R7-05 `AnchorPace` handling | **Closed, with residual** | Errors mapped; worker cancelled and joined; 1 MiB sampling (N27 killed); decode mapped (N23 killed). Mapping in `delivered` and `resume` untested (N15, N16). |
| F-R7-06 rereads without a digest | **Closed in code** | `read_part` (`archive.py:749-755`) is used for keys, payloads and log (`:743`, `:1292`, `:1324`, `upgrade_source.py:464`). The call sites are untested (N13, N14). |
| F-R7-07 verifier emptiness | **Closed for the fixture** | `verifier_inventory_empty`; PostgreSQL negatives for six object kinds. Scope residual: F-R8-04. |
| F-R7-08 README row | **Closed** | The README is excluded. All 52 rows match. |
| Q-3 (which capacity draft governs) | **Answered for B-3** | The integrating session chose capacity r6, and r7 holds what it cannot meet. Ratifying capacity r6 is its own owner matter. |

## What the next revision must do

1. Add the negatives in F-R8-01, and include each guard the author adds in the author's own mutation campaign.
2. Map `LockUnavailable` in the initializer checks (F-R8-02).
3. Correct the anchor window's derivation or its wording (F-R8-03).
4. Before lifting the verifier restore hold, close F-R8-04 and capacity r6's per-operation duties.
5. Make the stop fixtures independent of the runner's signal state (F-R8-05). Label the snapshots in the evidence table (F-R8-06).

## Questions for the product owner

**Q-1 · SC-R4-1. May the comparison database and the unpacked archive live in verification scratch?**
- (a) Yes. The helper creates and runs them there, under the same locks as the verifier. The capacity amendment counts all three at once.
- (b) No. Redesign how the capture proves that the starting data matches the archive.

*My recommendation: (a).* If you choose (a), ratify B-3 r7 and R13 r4 with it, and bind the hash of your decision record into the inventory constant.

**Q-2 · SC-R5-INIT. How may an empty database cluster be created for the comparison database and the verifier?** The PostgreSQL setup program starts the system shell. The shell loads the system's program loader and C library.
- (i) Allow the host shell, loader and C library, pinned by fingerprint. The setup program's helper processes are contained in the job's group rather than inspected one by one. The loader's own configuration files stay unpinned until installed qualification.
- (i′) As (i), but run the shell on the package's own loader and C library.
- (ii) Build two empty clusters ahead of time by a separate, checked process, and copy them in.

*New fact:* in this fixture the package's loader and C library are byte-identical to the host's. So route (i) admits only one new file, the shell.

*My recommendation: (i)* for the fixture and pilot, with the loader configuration added to installed qualification. Route (i′) needs a way to make the system shell use another loader, and PostgreSQL starts `/bin/sh` by a fixed path. Until you decide, the installed path stays held.

## Evidence

**Executed by me.**
1. A blob comparison of all 2,011 tracked files of `718fc47` with S. All match.
2. Hash checks:
   - all 52 rows of staging manifest r7;
   - the 15 rows of the B-0d r4 ratification;
   - the four R13 r4 inputs;
   - all 261 rows of `reported-logs.sha256`;
   - `candidate-delivery` against S.

   All match. The only difference is the residue folder noted above.
3. A full read of the diff `b5842f8..718fc47` in `src` and `tests`. Reads of `gateb_b3_capacity.py` in full, the changed parts of `gateb_b3_helper.py`, `verify_prepared`, `_test_restore`, `check_test_restore`, `capture_prepared` up to the data dump, `trusted_directory` and the capacity r6 verifier, anchor and image sections.
4. The psycopg 3.3.8 `Connection.wait` signature and source, and the class hierarchy of `_WaitTimeout`.
5. `sha256sum`, `readelf -d` and `readelf -l` of the host shell, loader and libc.
6. `nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire` on a copy of S, run twice:
   - Unmodified: 140 run, 1 error (F-R8-02, an artifact of the sandbox's uid 65534 root), 7 skipped.
   - Through the reviewer harness (appendix): 140 run, OK, 7 skipped.
7. 62 single-edit mutants through the same harness, four at a time.
8. Reads of Codex's `reported-results.tsv`, `mutants.json`, `new-guard-witnesses.json` and `campaign.py`. Reads of the `final-quick`, `signal-baseline` and `normalized-quick` baselines and of the `normalized-witness` logs for W01-W04, G01, P01 and S01.

**Reused, not rerun.**
- **The integrating session's run on S.** `R/.dev/logs/b3r7-snap-suite.log` records 537 run, OK, 4 skipped, zero real-host probes; `.DONE` says `exit=0`. It includes:
  - checksum readback `{'source': 'on', 'anchor': 'off', 'verify': 'off'}`;
  - 3 pauses per anchor restore at 32 MiB sampled WAL;
  - both 5,248-tag lock fixtures;
  - the source sort refusal;
  - the 14,049,280-byte ordered anchor digest;
  - the package inventory.
- **Codex's PostgreSQL mutant results on S**, as listed above.

**Missing.**
- Any PostgreSQL run of my own. The sandbox cannot create Unix sockets. My "PostgreSQL suite" column is a judgement from reading the tests.
- An installed E24 path, real cgroup and cross-UID behaviour, the native birth library, the owner tool, and anything at the admitted size.
- A whole-affected-suite mutant replay on S. Codex's report records it as missing.

## Bound inputs

| File (relative to S unless marked R) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r7_2026-12-20.md` | `b4227eba70ec41b3d16be2fd0049b1acc99011ae5fa297c16db48438934121b6` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r7_2026-12-20.md` | `e30c869762e4ee2a3ec726e35ff7e042a0b5403ce3206da36f483af8047919e5` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r7_2026-12-20.md` | `f679dcecf098ca7b514b147714149e7be13493eb28f05df9b66eb922692158f2` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r4_2026-12-20.md` | `ec09059e2329f80f041621062b7929cf13cf002bfba3c3e6a3859a570e85e8d2` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R6_and_R13_Sidecar_R3_Claude_Review_2026-12-20.md` | `de46357da2b3bc052a4762e0018d0ac69bc6400a9f3806b1d8659b1d55a3414f` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `src/upms/gateb_b3_capacity.py` | `bf9ca0e5bfbfdab0258c290f99b4befd44b5452432e6699393eb493abc7651ee` |
| `src/upms/gateb_b3_helper.py` | `c451546edb19edab3d93d830bde95ea2c777dc2a50fb4edfed65a0b849b78cd5` |
| `src/upms/gateb_b3_workload.py` | `064aeac4189addb8cd8040e9c3967e28fc93e7bce89fc2e01756a29a98a970fe` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/archive.py` | `ebd83c02ab4edf3c6889dd857e3d837fae01278b6cc82e484abcdefff2fe69a8` |
| `src/upms/upgrade_capture.py` | `a0c11123dad85cb3483bd29c3a5d23c9a7bde2502288d5ea433227cd4fa10c81` |
| `src/upms/upgrade_source.py` | `bb9bea3051c536f688325c21c74cb64f1aefdbd528493c8e55440aae3093ff78` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `tests/test_gateb_b3_glue.py` | `93834dfb7953fcb9ad4d83c4230e9debd8df41ebb797c6ac624ef3b9971ca9cb` |
| `tests/test_gateb_b3_capacity.py` | `6634f03557d9323a2da947980578d035e326e1751a8e77986cc4a8fe35c6982b` |
| `tests/gateb_b3_initializer_fingerprints.json` | `2817864474f68bb082d540aea38c974d4d8a68c65f0da2b4394648d9024d01fc` |
| R: `.dev/logs/b3r7-snap-suite.log` | `f3eaf6a6cc074a69d932484f9692b6b07281cbf338a34460d422c5cd8f0d4691` |
| R: `.dev/logs/s16cb3j/reported-results.tsv` | `fccf0432ea641c7b854e8e246308577369e9af5d14cc6883c099c76036b7371d` |
| R: `.dev/logs/s16cb3j/mutants.json` | `8c50966cb67f754ed708b0ac3792a6db6020524de4f9d072c825d7295fc9e8c9` |
| R: `.dev/logs/s16cb3j/campaign.py` | `f47267ffd78a09e98d924582dc89023411979eb9cbe60033159c15a9311836af` |
| R: `.dev/logs/s16cb3j/final-quick/BASE.log` | `fa856ede7d8154ca58897449071b5fa1ad98231087af3b86922ab92ff70aa9ed` |
| R: `.dev/logs/s16cb3j/signal-baseline/BASE.log` | `25e20290be1663f634966c5421f9dc9646e8458d8411696af73e5b5c6a520912` |
| R: `.dev/logs/s16cb3j/normalized-quick/BASE.log` | `6fa25c0c318723dd1dd86d76dd9485bc1f021116d81b6afc282fe5849cc5b559` |

## Required disclosures

**1. Material findings.** SC-R4-1 and SC-R5-INIT are carried and held for the owner, plus F-R8-01 to F-R8-06. I launched no agents. The tools I ran produced the evidence above. There are no scientific findings: the subject is launch, custody, exclusion, capacity and comparison machinery. The v5 oracle is unchanged in meaning.

**2. Realized results and gate evidence.** I ran and reviewed engineering fixture results:
- two baseline runs;
- 62 mutant runs;
- reads of the integrating session's suite log and of Codex's logs.

This review informs an owner ratification decision. I prepared no gate evidence and recorded no acceptance.

Null envelope:
- **Examined:**
  - the verifier restore hold at the wire and the caller;
  - the stage `CREATE DATABASE` probe and its deadlines;
  - the `pg_checkpoint` check;
  - `AnchorPace` lifecycle, sampling and error mapping;
  - the anchor window against capacity r6;
  - the initializer fingerprint binding and its frozen manifest;
  - the verifier inventory predicate;
  - the same-byte part rereads;
  - the dump deadlines;
  - the SIGINT failure and the product's signal handling;
  - all hash bindings;
  - R13 r4.
- **Not examined:**
  - any PostgreSQL run of my own;
  - real cgroup, procfs or cross-UID behaviour;
  - the native birth library;
  - the owner tool;
  - capture or restore at the admitted size;
  - modules outside the four I ran (I used the integrating session's 537-test log for those).

The materiality basis is a change to launch authority, key inheritance, exclusion, descendant accounting, a protected sink, a capacity bound or the capture oracle, under 0.42 §B3, the E24 decision, the B-0d r4 ratification and the proposed capacity r6.

**3. Variants.** I evaluated 62 single-edit mutants and one unmutated baseline in two runs.
- **The baseline runs.** The first, unmodified run failed only F-R8-02's test, because of the sandbox's uid 65534 root. I then ran everything through a reviewer harness. The harness wraps `trusted_directory` for the root `/` with owner 0, and `os.fstat` inside `gateb_b3_workload` only, so that uid 65534 reads as 0. Nothing else in the subject changes.
- **Count and kind.**
  - 35 review mutants (C01-C12, H01-H08, W01-W07, G01, A01-A05, P01, S01), the r6 review's edits adapted to r7 text;
  - 27 fresh mutants (N01-N27) of guards r7 adds.
- **Selection.** I chose all edits from the r6 appendix and the r7 diff before any run.
  - One edit (N24) first named the wrong file. My anchor check caught that before any run, and I corrected it.
  - Seven review mutants that need PostgreSQL were not rerun by me. I relied on Codex's logs, whose edits match mine (Codex's P01 is `if False and …`; mine is `if False:`).
- **Criterion.** Whether the existing suite fails.
- **Scope.** No held-out data. No selection among variants.

## Appendix: mutant edits and harness

**Harness.** Each mutant replaces exactly one unique text span in a fresh copy of S under `$TMPDIR`. The driver asserts that the span occurs once. Each copy runs `PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python <harness> tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`, four at a time. The harness:
1. imports `upms.gateb_b3_workload`;
2. replaces its `trusted_directory` with a wrapper that adds owner 65534 when the root is `/` and owner 0 is required;
3. replaces its `os` with a copy whose `fstat` reports uid 65534 as 0;
4. runs `tests` as `__main__`.

All paths below are under `src/upms/`.

**Review mutants** (the r6 review's edits, adapted to the r7 text where noted):
- C01-C12, H01, H03, H05-H08, W01-W07, G01, A01, A04, A05 and S01: the same text as the r6 appendix. W05 now targets `or file_digest(stream, "sha256").hexdigest() != expected` → `or False`.
- C02: the segment-size line is deleted, and its condition closes after the block-size test (`…!= str(16 * MIB)):` → `):`).
- C03: `\n            or not 0 < int(identifier) < 1 << 64):` becomes `):`, which keeps the new length test.
- H02: the `control` line is deleted, and the condition closes after the producer test.
- H04: the shared-identifier line is deleted, and the condition closes.
- A02: the two-line `(st_dev, st_uid, mode) != (root dev, root uid, 0o700)` test becomes `if False:`.
- A03: `checked.require_digest()` before `if child.wait(timeout=10) == 0:` is deleted (the `_copy_column` site).
- P01: `if launcher is not None and not verifier_inventory_empty(stage, stage_endpoint.account):` becomes `if False:`.

**Fresh mutants:**
- **`gateb_b3_workload.py`:**
  - N01: the dynamic catalog scan's `return conn.execute(...) == (True,)` becomes `return True`.
  - N02: delete `AND NOT EXISTS (SELECT FROM pg_catalog.pg_largeobject_metadata)`.
  - N09: `if _interpreter(stream) != os.fsencode(_INIT_LOADER) + b"\0":` becomes `if False:`.
  - N10: `if not os.path.samestat(info, current) or info.st_ctime_ns != current.st_ctime_ns:` becomes `if False:`.
  - N11: the loop over shell, loader and libc covers the shell only.
- **`gateb_b3_helper.py`:**
  - N03: the stage `set_config('statement_timeout', …)` call becomes `pass`.
  - N04: `timeout=max(0.001, deadline - time.monotonic()))` becomes `timeout=None)`.
  - N05: the post-wait `if time.monotonic() > deadline: raise …` becomes `pass`.
  - N06: delete the `pg_database_size('template0') <= %s` condition.
  - N20: the `verify-restore` wire hold becomes `pass`.
  - N24: `while streams or supply is not None or paused:` loses `or paused`.
- **`gateb_b3_capacity.py`:**
  - N07: the privilege refusal condition gains `and False`.
  - N08: `rolsuper OR pg_catalog.pg_has_role(current_user, 'pg_checkpoint', 'USAGE')` becomes `true`.
  - N15: `delivered`'s `except (OSError, psycopg.Error)` becomes `except ZeroDivisionError`.
  - N16: `resume`'s `except Exception` becomes `except ZeroDivisionError`.
  - N17: `self.conn.cancel_safe(timeout=2)` becomes `pass`.
  - N18: `finally: self.worker.join()` becomes `finally: pass`.
  - N19: the `_join_checkpoint()` call in `__enter__`'s failure path becomes `pass`.
  - N23: `except UnicodeDecodeError` becomes `except ZeroDivisionError`.
  - N25: the `pg_wal` name filter becomes `if stat.S_ISREG(info.st_mode):`.
  - N27: `if self.remaining and self.sample_remaining > 0: return False` becomes `pass`.
- **`archive.py`:**
  - N12: `and hashlib.sha256(data).hexdigest() != self.manifest["parts"][name]):` becomes `and False):`.
  - N13: `v.read_part(f"payloads/{unit}")` becomes `v.open_part(f"payloads/{unit}").read()`.
- **`upgrade_source.py`:**
  - N14: `prefix = selected.read_part("log/log.bin")` becomes `prefix = selected.open_part("log/log.bin").read()`.
- **`upgrade_capture.py`:**
  - N21: the `verify_prepared` hold (`raise _refuse(VERIFIER_RESTORE_HELD)` before `with stage.transaction():`) becomes `pass`.
  - N22: delete the launcher hold at the top of `_restore_database`.
  - N26: the data-dump `if deadline is not None and time.monotonic() >= deadline: raise _refuse("image_dump")` becomes `pass`.

**Results.**
- **Killed here.** C01-C12, H01-H08, W05-W07, A01-A05, N07, N11, N12, N17, N18, N19, N23, N27.
- **Survived here.** W01-W04, G01, P01 and S01 survived here. Codex's `normalized-witness` logs on S kill all seven. Of the fresh mutants, N01, N02, N08, N20, N21 and N22 survived here. By my reading they would be killed by the PostgreSQL tests: the publication case, `lo_create(42)`, `SET ROLE b3_negative`, the `start_restore` expectation, and the held reason expected at both caller sites.
- **No test kills these.** N03, N04, N05, N06, N09, N10, N13, N14, N15, N16, N24, N25, N26.
