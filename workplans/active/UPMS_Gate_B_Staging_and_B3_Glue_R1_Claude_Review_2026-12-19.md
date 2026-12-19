# UPMS Gate B: review of staging r1, fixture enablement and the B-3 glue amendment draft r1

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic), Opus 5.5. This is a cross-family review. I am not the author. The author is GPT-6.2 Sol (Codex). · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. W is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `bb3bc6a`.

## Bound inputs

The subject is uncommitted in W. I checked every hash before review.

| File | SHA-256 | Checked |
|---|---|---|
| `src/upms/gateb_b3_birth.c` | `428c323ef2d4427f9807825b583843806c4c3942d39ce27d4b352fd7d66fa22b` | match |
| `src/upms/gateb_b3_glue.py` | `a62c0560c494f91f0c712807d2e5a0828da03e4bd8b7d584bcdc195b563343ab` | match |
| `tests/gateb_staging.py` | `85ea90dbd2c5ccfeda69bb230e8c35268a1bf6785ddba174f1767c64a560fbe4` | match |
| `tests/test_gateb_b3_glue.py` | `56b59b89e1633ff76cb42b7dfb4739f80098eb58cae771341fc41cceb8552a1c` | match |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r1_2026-12-19.md` | `d573ead1d929a21102b625e807a59fcb0e78b6122639e75f84849dfe75cf1c4b` | match |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md` | `d4d62c67990a739bd872c4cd809ee817b359a392117945a9c75cf71189663c36` | match |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r1_2026-12-19.md` | `d4e0c7e7a6d032bd232606b114b11b183ce535a3da0b35ce459598a6c2d36011` | match |
| Staging inventory `R/.dev/runs/s16cs1/staging.json` | `652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748` | match |

Authority read: successor workplan candidate 2 (`4f7b7507…`), §1 change map, §2 rules, §3 rows Staging, Fixture enablement, B-3 glue amendment and re-staging, and B-3, and §4. The owner ratification of B-0d r2 and candidate 2. The N-1 and N-4 wording in the delta check (`d627781b…`). B-0d D4 amendment r2 (`ab734c5d…`) and its bound files. The B-0d mechanism design r2 on last use and birth. 0.42 §B3.2 requirements 4 and 6. Sol's run brief and report in `R/.dev/runs/s16cs1/`.

I did not review the L0 kit files that another run is writing (`ops-draft/upms-l0-qualify.py`, `tests/test_gateb_l0_kit.py`, the L0 and W25 workplans). I did not run them.

## Serious challenge

None. The defects below are D4 defects in the draft. The ratified N-4 condition allows a write-protected path, so the problem in F-1 has a lawful repair. Nothing here shows that a 0.42 or round 11i guard cannot be kept.

## Verdicts

| Part | Verdict |
|---|---|
| Staging | **PASS with repairs** (F-11, Low). |
| Fixture enablement | **PASS with repairs** (F-10, Low). E24 still stopping at the frozen launch gate is the correct state now. |
| B-3 glue amendment draft r1 | **NO-PASS.** It is **not ready for owner ratification.** It must be finished first (F-1, F-2 High; F-3 Medium). |

### Why staging passes

- The script checks that the ratification record equals its committed bytes at `19177be`. It checks the D4 r2 hash against the record. It merges the D4 r2 table and refuses any conflict. It then checks all 37 distinct pairs against the working files. I confirmed that every D4 r2 row has the two-column form the script's pattern reads. No row is skipped.
- Only Git blobs from the ratification commit were staged under `src/upms`. The new glue files are untracked, so they were not staged. That is correct before ratification.
- I re-ran the staging script into a scratch inventory. All 178 entries and all other keys equal Sol's inventory exactly. The sentinel reported zero real-host probes.
- I rebuilt the ratified native source with the recorded flags in two different directories. Both builds hash to `be91cd6e…`, the manifest value. The build is reproducible, so a later re-stage can recheck it.
- The rebind table names F-launch, F-selected, F-capture, M2/E2 and L-act, and every re-stage.
- The staged tree was disposable. Staging was in fixture roots only.

### Why fixture enablement passes

- The selector names only F-launch (B-3 launcher and sinks), F-selected (B-4 retirement) and F-capture (B-5b capture). Its enabled list is empty.
- The installed owner refused `authorize` with the closed switch, and its store did not change. That is an independent closed control.
- The supervisor-side refusals reuse the E matrices. Their files are unchanged since the E exit.
- The open configuration cannot run yet, because no re-staged set exists. So the installed E24 must still stop at the frozen launch gate. Sol's report of that state is correct.

### Why the B-3 glue draft does not pass

Candidate 2's B-3 glue row says: "Bind the exact attempt-cgroup creation and native creation backend, workload executable, sibling first-access producer, lock callers and namespace, and complete last-use producer." The draft binds isolated stand-ins for most of these. The callers, workload and producers that B-3 will actually run are not bound (F-2). The N-4 mechanism it chose cannot run the pinned PostgreSQL (F-1). The only composed entry, `DraftSupervisor.start`, has no test (F-3). Ratifying r1 would bind bytes that B-3 cannot use. B-3 would then need a second amendment anyway.

N-1 itself is done correctly in code and is tested (mutants M1 and M2 killed). The descriptor-exec and sibling-receipt core of N-4 is also tested (M3, M8, M10 killed).

## Findings

### F-1 · High · The N-4 mechanism cannot run the pinned E24 workload

**Location.** Draft rule 3. `upms_b3_seal_workload` and the `execveat(AT_EMPTY_PATH)` path in `gateb_b3_birth.c`. `workload_descriptor` in `gateb_b3_glue.py`.

**Failure scenario (executed probe).** The draft copies the verified ELF into a memfd and executes the memfd. I ran the same pattern on the pinned PostgreSQL in R/.dev/env, outside W, with a plain memfd and fork:
- `postgres` (16.15) has `RPATH $ORIGIN/../lib`. Run from a memfd, `$ORIGIN` no longer points at the install. It exits 127: "error while loading shared libraries: libxml2.so.16".
- `pg_config` run from a memfd with a bare `argv[0]` fails with "could not find own program executable". With a full-path `argv[0]` it works, but it then finds its share directory by that path name.

So the descriptor binds only the main image. The loader, the shared libraries and PostgreSQL's own share and library lookups still resolve by name. E24 also starts more than one program by path: `postgres -D`, `postgres -C`, `pg_controldata`, `pg_dump` and `pg_restore` (`upgrade.py`, `upgrade_capture.py`). The draft binds one workload. The draft says the program, loader and dependencies "still need exact binding". The trouble is larger: the chosen mechanism does not work for this binary.

The failure is closed (exit 127, readback fails, hold stays). It is not a safety defect. It does make the draft unrealizable as written.

**Required repair.** Choose the N-4 form against the actual installed workload set. A likely choice is the write-protected path form: verify a root-owned chain that no workload or service account can write, for the binaries, the loader, the library directories and the share directory, at launch. Bind every E24 executable, not one. If a descriptor form is kept, show that it also covers the dependencies, and test it with the real binary. Record the choice and its evidence in r2.

### F-2 · High · The required B-3 bindings are not made

**Location.** The draft's "Conditions before re-staging" and rules 5 and 6. `ProcView`, `host_reader`, `owner_exclusion` and `DraftSupervisor` in `gateb_b3_glue.py`. Implementation report findings 1 to 3.

**Failure scenario.** Every glue entry starts with `_fixture`, which refuses anything outside the committed fixture host. That gives good isolation. But it also means:
- `ProcView` reads `F/proc`, a fixture tree made of ordinary symlinks. On a real `/proc`, its link check would refuse every magic link. A cwd or exe target lies outside the fixture root. A pipe or socket target ("pipe:[…]") does not exist as a path. Every sample would hold. So this is not the "complete last-use producer" that B-3 will run.
- `child_matches` compares the child's cgroup line with a fixture-relative path. A real cgroup namespace path differs.
- The O, H and S lock callers are draft wrappers. The installed callers (`gateb_entry.py`, `gateb_host`, the owner tool) still use the v7 helper. The E24 launcher in `upgrade.py` still spawns through `subprocess.Popen`.
- The sinks, the key-free domain, the full-demand READER handoff and the exact workload are not bound.

Sol's brief forbade changes to the B-0b to E modules and the owner tool. So the real caller changes were out of reach. Sol was right to stop and report this. But the candidate 2 row still requires these bindings in this amendment, before re-staging. They cannot be reviewed or ratified while they do not exist.

**Required repair.** Produce r2 with the real bindings as reviewable candidate bytes. Do not install them. That means:
- proposed changes to the E24 launcher, the O/H/S lock callers and their provisioning;
- a real process and mount producer for the service account under 0.42 §B3.2.4, reading the real `/proc` through magic links, with namespace and device mapping;
- a cgroup readback that uses the real delegated path;
- the exact workload set and sinks.

The coordinator must give the r2 author permission to propose those protected-file changes. The other option is an owner decision to split the amendment into two parts in the stage graph. See owner question 1.

### F-3 · Medium · The composed producer entry is untested

**Location.** `DraftSupervisor.start`, its `create` and `check` closures, `NativeBirth.create` beyond the cgroup filesystem refusal, and `ProcView.child_matches`.

**Failure scenario.** No test calls `start`. These mutants of real guards survive both suites:
- M11: drop the workload digest check;
- M12: drop the authority recheck inside `create`;
- M13: skip the post-launch readback;
- M20: ignore the exe identity;
- M23: ignore the cgroup line;
- M24: drop the 0555 mode check.

Any of them lets a launch clear the hold without the evidence the draft claims.

**Required repair.** Add end-to-end tests of `start` with a fixture backend and a fixture proc tree. Use the native harness where you can. Cover these refusals: wrong digest, authority withdrawn between admission and creation, no receipt, and a cgroup, cwd or exe mismatch at readback. Each must leave the hold set.

### F-4 · Low · The new native routine's child setup is untested

**Location.** `child_exec` in `gateb_b3_birth.c`, and the fixture workload in the test.

**Failure scenario.** These survive:
- M5: no `close_range`;
- M6: dispositions queried, not reset;
- M7: mask not cleared before exec;
- M4: the executable's `dup3` without `O_CLOEXEC`.

M4 survives because the memfd happens to be descriptor 3 in the test, so the `dup3` branch never runs. The ratified B-0d routine has tests for these properties. This new routine does not.

**Required repair.** Make the fixture workload check three things: no descriptor at or above 3, default dispositions, and an empty mask. Force the executable descriptor away from 3 in one case.

### F-5 · Low · The N-1 text and code differ

**Location.** Draft rule 2 ("sets the frozen hold … immediately before invoking the backend"). `DraftSupervisor.launch` (`guarded`).

**Failure scenario.** The latch is set before the whole callback. That includes `group.check()`, the group identity comparison and the authority recheck. A certain pre-birth refusal at one of these latches the hold. Recovery then needs a full drain and a new supervisor. This is safe, but it holds more than the text says.

**Required repair.** Do one of two things. Move the latch inside `start`'s `create` to just before `backend.create`, keeping the wrapper for other callers. Or change the text to say that every refusal after admission latches the hold.

### F-6 · Low · Last-use producer checks are under-tested and its scope is implicit

**Location.** `ProcView._task_refs` and `_scan`.

**Failure scenario.** M15 (no second descriptor listing) and M17 (no closing start-time check per task) survive. A descriptor or task that changes during one sample would then go unseen by those checks. The double sample partly covers this.

Only tasks with the service UID, plus the reader itself, are examined for references. That matches 0.42 §B3.2.4 ("of the service account"), but the draft does not say so.

**Required repair.** Add tests for a descriptor list that changes and a task that restarts within one sample. State the service-account scope in the rule, with its 0.42 source.

### F-7 · Low · Attempt-group creation has a check-then-create window and leaves stray groups

**Location.** `_attempt_group`.

**Failure scenario.** M18 (no parent pin check before `mkdir`) survives. If the parent is replaced, `mkdir` through the pinned descriptor creates the group in the old parent. The next pin check refuses, but the stray group stays. A failed `start` never removes its attempt group. The `mkdir` also runs before the launch barrier is taken. A reused name raises a bare `FileExistsError`, not a hold reason.

**Required repair.** Test parent replacement between the check and the `mkdir`. Say whether empty failed attempt groups are removed under exclusion or retained, and with which reason. Map `FileExistsError` to a hold reason.

### F-8 · Low · The native library is loaded by path after its hash check

**Location.** `NativeBirth.__init__`. It hashes the file, then calls `ctypes.CDLL(str(path))`.

**Failure scenario.** This is the same class as N-4. A swap between the check and the load would run code that was never checked. The private fixture tree makes this hard in the fixture. The installed form needs a rule.

**Required repair.** Load from the verified descriptor, or require a write-protected path. Say which in the rule.

### F-9 · Low · The memfd is created without `MFD_EXEC`

**Location.** `upms_b3_seal_workload`.

**Failure scenario.** On kernels from 6.3, `vm.memfd_noexec` = 2 refuses execution of such a memfd. The host reads 0 today. A later hardening step could set it, for example under OD-2. Launch would then fail closed. This only matters if the memfd form survives F-1.

**Required repair.** Pass `MFD_EXEC` where it is defined. Bind the sysctl value in the host policy record.

### F-10 · Low · The enablement selector has no consumer

**Location.** `etc/upms-gateb-successor.json` in the staged tree.

**Failure scenario.** No code reads the selector. "Enabled in principle" is a label, not a mechanism. Closure today comes from the legacy switch and the inner gate, which is correct.

Candidate 2's Fixture enablement row also lists "Run the open configuration on the approved re-staged set". That set only exists after a later glue amendment. This is a wording point in the workplan, not a defect of this run.

**Required repair.** Say in the manifest that the selector is documentary until a reviewed consumer is bound. Bind that consumer in each glue amendment. Record that the open-configuration leg runs at each re-stage.

### F-11 · Low · The staging inventory is not durable in the repository

**Location.** The manifest binds `staging.json` by hash, but the file lives only in the local run directory.

**Failure scenario.** A later re-stage must compare with the reviewed inventory. If the run directory is cleaned, only the hash remains. I showed the inventory can be reproduced exactly, which reduces the risk.

**Required repair.** Commit the inventory next to the manifest, or record the exact reproduction command and the baseline as the comparison method.

### F-12 · Low · The draft does not bind its companion records by hash

**Location.** The draft's "Exact artifacts" table.

**Failure scenario.** The staging manifest and the implementation report are linked but not hash-bound. A later edit would not be detected.

**Required repair.** Add both rows with their SHA-256.

## Isolation

- `git diff bb3bc6a` on tracked files is empty. No frozen or ratified file changed.
- The ratified B-0d files, `tests/test_gateb_b0d.py` and `gateb_protocol.py` (`7b1cad41…`) match their bound hashes.
- Nothing outside the new glue test imports `gateb_b3_glue` or the B-3 library. The staging script only names the selector file.
- Every glue entry refuses outside the fixture host.
- New files contain no machine home or temporary-directory paths (my pattern search returned zero in all seven).
- The sentinel reported zero real-host probes in my runs.

## Evidence

**Executed by me:**
1. Hash check of all seven subject files and the inventory.
2. `git diff` against `bb3bc6a`, an import search, and hash checks of the ratified files.
3. `tests.test_gateb_b3_glue tests.test_gateb_b0d` through `python -m tests` at `nice 19`: 52 tests, OK. The printed workload and witness hashes match the draft.
4. The staging script into a scratch inventory: identical to Sol's in all keys and all 178 entries. Zero real-host probes.
5. Reproducible builds: the B-0d library (`be91cd6e…`, two directories) and the B-3 library (`6b68c736…`, two invocations).
6. The memfd execution probe on the pinned `postgres` and `pg_config` (F-1).
7. 24 mutants on scratch copies (below).
8. A partial rerun of the closed refusal selectors: `tests.test_gateb_enablement tests.test_gateb_routing`. 48 tests, OK, exit 0, so the sentinel was clear. The other two of Sol's 50 tests, from the closed enrolled and inner-gate matrices, were reused.
9. Code reading: all of the new C and Python, the staging script and the new tests; the frozen `Supervisor.launch`, `last_use` and `protected_supervisor_effect`; the ratified B-0d C routine; the E24 spawn sites.

**Reused, not re-run:** the two matrix tests of Sol's 50-test refusal run that are outside the modules in item 8. The M and E exits. The round 11i suites. Their bytes are unchanged, and nothing they import changed.

**Missing:** any real cgroup placement, a real `/proc` census, the real E24 launch, the installed callers, physical close, and reboot. All of these belong to B-3 and later stages, after a ratified glue amendment.

## Null envelope

This review covered staging metadata and reproducibility, the closed controls, and the isolated glue mechanism with its tests. I found findings, so this is not a null result for the glue draft.

I did not materially examine:
- kernel `CLONE_INTO_CGROUP` behavior under real delegation;
- real `/proc` race bounds;
- PostgreSQL first access to PGDATA, the socket and the sinks;
- installed provisioning, ownership and units;
- the L0 kit;
- Gate C;
- live keys and capacity.

The materiality basis is candidate 2 §3 and §4, the owner's carried N-1 and N-4 items, and 0.42 §B3.2. No scientific results were produced or reviewed.

## My variants

I ran 26 mutant runs, which gave 24 final mutants. Two first versions (M3, M6) failed to compile under `-Werror`. I replaced them with versions that only change behavior and re-ran them. The compile failures do not count as kills. Each mutant ran on its own scratch copy against both suites.

| Result | Mutants |
|---|---|
| Killed (10) | M1 no N-1 latch; M2 latch only after `create` returns; M3 no sibling check; M8 receipt before checks; M9 no cgroup2 check; M10 no seals; M14 single sample; M16 no namespace check; M19 owner without use locks; M21 service-UID filter removed |
| Survived (14) | M4 executable `dup3` not close-on-exec; M5 no `close_range`; M6 no signal reset; M7 mask not cleared; M11 no digest check; M12 no authority recheck; M13 no readback; M15 no descriptor relist; M17 no task start recheck; M18 no parent check before `mkdir`; M20 exe ignored at readback; M22 no ELF magic check; M23 cgroup ignored at readback; M24 no mode check |

I chose the mutants beforehand, one per guard named in the draft. There was no selection on held-out data. One probe was not a mutant: the memfd execution of the pinned PostgreSQL tools.

## Owner questions

1. To finish the B-3 glue amendment, r2 must propose changes to protected files: the E24 launcher, the O/H/S lock callers and the owner tool. Do you authorize the r2 author to propose them as reviewable bytes, without installing them? The other option is a two-part amendment: part 1 for the isolated mechanism and part 2 for the real callers and workload. That changes candidate 2's stage graph and needs your decision. I recommend one complete r2, because F-1 shows that the mechanism choice depends on the real workload.
2. For N-4, do you prefer the write-protected path form, meaning a verified root-owned chain for the PostgreSQL binaries, loader, libraries and share files? F-1 shows that the descriptor form, as drafted, cannot run the pinned PostgreSQL.
