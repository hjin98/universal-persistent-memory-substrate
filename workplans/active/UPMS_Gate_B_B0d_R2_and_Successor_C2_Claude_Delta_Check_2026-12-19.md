# Gate B B-0d r2 and successor candidate 2: Claude delta check

19 December 2026

Checker: Claude (Anthropic), Opus 5.5. This is a cross-family delta check of repairs by GPT-6.2 Sol (Codex). I am not the author of the repairs. I wrote the earlier review that they answer. Governing method: SSDP 7.2.1, Independent Review. The round 11i model and its test are frozen and normative.

R is the repository root. W is R/.dev/wt16m, branch `upms-increment-16c-merged`, HEAD `8a67149`. The subject is the uncommitted delta against `8a67149`.

## Bound inputs

All nine subject hashes match the files in W. The D4 r2 draft has 33 bindings, and all 33 verify (`sha256sum -c`). Candidate 2 has 11 input bindings, and all 11 verify. Round 11i (`gateb_protocol.py`) is still `7b1cad41…`, matching its binding.

| File (relative to W) | SHA-256 |
|---|---|
| src/upms/gateb_b0d_birth.c | 190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb |
| src/upms/gateb_b0d_close.py | 47bdb47760af8a33f316d0c26e87ded67e4dd0c5650880fc7ddc25dac9e095e9 |
| src/upms/gateb_b0d_launch.py | 3dbe6a64825da2ad8c1a40e291d233bd55e9e12ef32a8dda0981f83c4b6d66b6 |
| src/upms/gateb_b0d_cutover.py (unchanged) | d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183 |
| src/upms/gateb_b0d_lock.py (unchanged) | fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f |
| tests/test_gateb_b0d.py | 75e5ae0fb570ef2f6db67e1454179c36e9af5f2e8b6641cc3659a38d3d70e9dc |
| workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md | e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44 |
| workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md | ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7 |
| workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md | 5b038edf07d00bed2599e790550d6dcdd42b45c760ff741374afe7a3d0612569 |
| workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md | ae4183ace2b8bea305d34f872c81e16a5579329ce7fc529a718014145a809c91 |
| Prior review: workplans/active/UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md | 3b2d1aaf77311cda1ba708352bca78ba779d47c9829bd8f0e65929e0515c25ed |

Sol's run report (R/.dev/runs/s16cd3/report.md) was read as claims only. The mutation record Sol names has the SHA-256 Sol states (`58e57721…`).

## SERIOUS CHALLENGE

None. Fence retirement reads only `retirement_completion`, which is an existing read-only round 11i function. It adds no transition and calls no new model edge. The close still uses only `withdraw_retirement_readiness`, `begin_owner_close`, `close_requested_mapping` and `record_request_completion`. I found nothing in D3, 0.42 or round 11i that the repair contradicts.

## Verdicts

- **Part 1 (B-0d r2 mechanism, D4 draft r2, tests): PASS.** F-1 to F-9 are repaired. The F-1 retirement is sound under every cut I tried. All 13 of my earlier mutants are now killed. I found four new Low findings (N-1 to N-4). None of them lets an effect run outside exclusion, mints a completion, or retires a fence while effects are incomplete. Each can be carried as a named item into the B-3 or B-4 glue amendment that Candidate 2 already requires. A quick r3 could also fix them.
- **Part 2 (successor candidate 2): PASS.** G-1 is repaired. The three glue amendment nodes are in the stage graph, the stage table and the effort table. I found no forward dependency.
- **Ready for the owner:** yes. The package can go to the owner for ratification. I recommend that the owner ratify with N-1 to N-4 recorded as carried items (see the questions at the end).

## Disposition of earlier findings

| Finding | Disposition | Basis |
|---|---|---|
| F-1 High, fence never retires | Repaired | `retire_close_fence` under a fresh exclusive O. It checks fence bytes, mode, owner and link count. It re-observes the store, requires the same boot and an exact `retirement_completion`, rechecks the fence inode before unlink, then syncs the directory and reads back absence. A successful close now admits S and a later close on the same root. A genuinely interrupted close still refuses (`test_C37b_C37d…`, `test_W32a_C37c…`). Details below. |
| F-2 Medium, no hold after post-launch mismatch | Repaired (residual N-1) | `_launch_held` is set once `create` returns. It is cleared only after the check passes and cleanup succeeds. `launch` and `protected_supervisor_effect` both refuse while it is set. Tests cover a false check, an observer exception and a cleanup exception. Mutants N10 to N12 are killed. |
| F-3 Medium, tests don't discriminate guards | Repaired | M1 to M13 are all killed on fresh scratch copies (table below). M5 is now killed by a test that launches in a separate process to an unrelated allocation. |
| F-4 Medium, executable not bound | Repaired (wording residual N-4) | Both native entry points refuse a non-absolute path: `upms_b0d_exec` exits 126, and `upms_b0d_clone_exec` returns EINVAL before clone. Tests cover both. It is not descriptor-verified (`execveat`). Verification is left to the caller. I accepted that minimum earlier. |
| F-5 Low, signal state | Repaired | The caller blocks all signals around `clone3` and restores its mask. The child is blocked from birth. It resets every handled or ignored disposition to default, except SIGKILL, SIGSTOP and glibc's private signals. It clears its mask after `close_range` and just before `execve`. Every call on that path is async-signal-safe. Error paths `_exit(126)`. Mutants N15 to N18 are killed. |
| F-6 Low, sibling paths | Repaired | `Birth.paths` maps role to path, and the test asserts `{scratch: ".", live: "../live"}`. D4 rule 2 and the design both require the real launcher to check sibling first access in its post-launch check. |
| F-7 Low, 10 s basis | Repaired | D4 rule 5 marks the value as Sol's proposed default, awaiting owner ratification. It gives a one-line basis and says there is no measured derivation. Code names it `PROPOSED_CLOSE_SECONDS`. |
| F-8 Low, role-named locks | Repaired by explicit acceptance in D4 (code unchanged) | `gateb_b0d_lock.py` is byte-identical. D4 rule 3 and the design now say use locks are host-wide per role and may contend across instances. A new cross-process test checks that live, stage and custody share one lock, separate from scratch. This only over-excludes. Under-exclusion would need one physical allocation reachable under two role lock names, and 0.42 gives each scratch role its own allocation. So it is acceptable for isolated B-0d. M2 still binds the instance lock to the verified identity. |
| F-9 Low, placement glue | Repaired | The D4 reopen clause names attempt-cgroup creation, the real creation backend, the native launcher and fence retirement. Candidate 2's B-3 glue amendment binds them. |
| G-1 Medium, glue not in graph | Repaired | Candidate 2 §3 adds three nodes, each with review, owner ratification and re-staging: B-3 glue before B-3 and F-launch; B-4 close glue before F-selected and B-4 retirement; L-act glue before M2, E2 and L-act. Matching rows are in the stage table and §8 has an effort row for each. |
| G-2 Low, ABANDON not re-derived | Not touched (coverage limit, carried) | The Candidate 2 change map says so correctly. §5 is unchanged. |

## F-1 in detail

What I checked:

- **The lock.** Retirement holds O exclusive lifecycle. A new close, a supervisor and S effects all need lifecycle (exclusive or shared), so none can run at the same time. Fence retirement needs no use lock because it authorizes no physical effect.
- **Exact completion.** A completion exists only after `record_request_completion` with this executor's same-acquisition `CLOSE_RESULT`. That record is published and read back before the original locks are released. A request that has completed has `current = None`, so a new close of the same request cannot start (`_observe` needs `current == generation`). The fence is a single name per root, and a new close refuses while it exists. So the fence's bytes always belong to the one episode that wrote it, and retirement for scope X needs X's own completion.
- **Kill at every cut.** I read the five retirement cuts and the test that kills the process at each one. Up to `before_fence_unlink` the fence holds. After the unlink the fence is gone, but the completion was already durable. If the unlink is lost (no directory sync before a crash), the fence comes back and needs the same proof again. No cut leaves a retired fence with incomplete effects, because completion comes strictly before any unlink.
- **Genuine interruption.** A kill before completion leaves no completion. `retire_close_fence` then raises `interrupted_close` (tested after `after_unmount`). The supervisor and a new close also refuse. Mutant N1 (accept without completion) is killed by that test and by the mismatch test.
- **Attacks that failed.** Wrong request identity, generation, mapping or boot. A stale observation session. A completion whose boot differs. A fence recreated after the directory sync. All of these hold.

Two retirement guards are not tested: the observation-boot check (mutant N3 survived) and the inode recheck at unlink (N4 survived). Both are conservative. Removing either does not let a fence be retired without exact completion. See N-3.

## New findings

**N-1 · Low · An exception raised by `create` itself does not set the launch hold.**
Location: `Supervisor.launch` in `gateb_b0d_launch.py` (the hold is set only after `create` returns). D4 r2 rule 2 ("On any post-creation failure, keep that hold").
Failure scenario (probe Q1, executed): a fixture `create` places a child (parent populated) and then raises. With `RuntimeError` the exception propagates. With `OSError` it becomes `b0d_placement_unproved`. In both cases the same supervisor then admits a second creation, and `_launch_held` is False. Protected S effects and drain still refuse, but only because the parent is populated, as in my earlier P1. The native C backend returns -1 only before birth, so this needs successor glue that can fail after `clone3` succeeds (for example a pid readback or ctypes wrapping).
Repair: either set the hold before calling `create` and clear it only on proven pre-birth refusal or on a passed check, or bind in the B-3 glue amendment (and in D4 rule 2) that the backend never raises after birth. Add a test for an exception raised after birth.

**N-2 · Low · A retirement lock conflict after a durable completion looks like a failed close.**
Location: `close_requested`, which releases its locks and then calls `retire_close_fence`.
Failure scenario (probe Q2, executed): an S shared lifecycle holder appears between the release and the fresh O. A supervisor start does this, because `Supervisor.__init__` takes shared lifecycle before it checks the fence. `close_requested` then raises `Held("b0d_lock_busy")`, although completion is durable. The fence stays, so the supervisor and a re-close both refuse with `interrupted_close`. An explicit `retire_close_fence` recovers. This is safe, but the caller cannot tell "closed, fence not yet retired" from "close failed". An automatically restarting supervisor makes this race realistic.
Repair: report a distinct outcome, for example a `close_completed_fence_retained` reason. State in D4 rule 6 that the recovery step is `retire_close_fence`, not a new close. Add a test.

**N-3 · Low · Retiring a fence across a boot is not specified, and two retirement guards are untested.**
Location: `retire_close_fence` (the `evidence.state.boot != scope.boot` check), the design's fence-retirement paragraph, and Candidate 2's B-4 close glue amendment.
Failure scenario (probe Q3, executed): kill after completion, then observe a later boot. Retirement refuses (`close_intent_binding_mismatch`) and the fence stays. If the installed fence store survives reboot, a crash between completion and unlink followed by a reboot leaves that root held, with no rule that retires it. Earlier-boot accounting covers absence without completion, not this case. If the store is volatile, the reboot clears the fence, and only the model's persistent close intent protects the root. Neither choice is stated. Mutants N3 and N4 survive the suite.
Repair: in the B-4 close glue amendment, choose the fence store's persistence. Then state the cross-boot rule: either keep the hold and add an owner-authorized retirement for a completion from an earlier boot, or retire on an exact earlier-boot completion. Add tests that kill N3 and N4.

**N-4 · Low · Wording: D4 rule 2 says more than the native routine does, and the report names a machine path.**
Location: D4 r2 rule 2 ("a verified absolute executable path in the native routine"), the `Birth` docstring, and implementation report r2 (it names a `/tmp/…` mutation directory).
Problem: the native routine checks only that the path is absolute. The caller does the verification, and `execve` re-resolves the path by name. A verified binary can therefore be swapped before exec unless the backend holds it by descriptor (`execveat`) or the path is in a directory no workload can write. Separately, AGENTS.md forbids committing machine-specific paths.
Repair: in rule 2, say the native routine refuses non-absolute paths, and make the B-3 glue amendment bind the executable by descriptor or by a write-protected path. Replace the `/tmp` path in the report with a relative or symbolic name.

## Other delta checks

- **Change maps match the diffs.** The code diff touches only birth.c, close.py, launch.py and the B-0d test. The r1→r2 text diffs of the design and the D4 draft match their F-1 to F-9 change maps. Candidate 1→2 matches its change map.
  - The unlisted code changes are small and in scope. The receipt is renamed `observed-close-<scope digest>`, which the design states and the two-close test needs. `check_child` must now return exactly `True`. `re_report` was refactored into `_exact_completion`. D4 rule 4's added text describes existing guards that the new tests exercise.
- **Isolation.** These tracked files are unchanged against `8a67149`: `gateb_b0d_lock.py`, `gateb_b0d_cutover.py`, the frozen model, its test, `gateb_lock.py`, daemon, entries, the owner tool and units.
  - Outside B-0d, `gateb_b0d` appears only in the B-0d modules and their test.
  - Elsewhere, `b0d` appears only in the existing `protected_transaction_held_by_b0d` gate strings.
  - The sentinel reported no violations in any run.
- **D4 r2 re-binding.** It binds the current hashes of every mechanism file, plus the test, the runner files, design r2, and the r1 package with its review. The reopen list includes attempt-cgroup creation, the real creation backend, the native launcher, the completion store and fence retirement. It also includes the persistent boot fence, the installed permit and cutover.
- **Candidate 2 ordering.** B-0d ratification → Staging → Fixture enablement → B-3 glue → B-3 re-staging → B-3. Then B-3 + S-1 → B-4 close glue → B-4 re-staging → (with F-selected and Gate A) B-4 retirement. Then B-4 retirement + B-5b + M + E.b → L-act glue → L-act re-staging → M2 → E2 → L-act.
  - Every predecessor exits earlier, so there is no cycle or forward edge.
  - F-launch now depends on B-3 re-staging, F-selected on B-4 re-staging, and F-compose on L-act re-staging.
  - The execution-fence handoff paragraph now follows r2's retirement rule and says that a different rule needs a B-0d amendment.

## Evidence

**Executed by me:**
1. Hash checks: 9 subject files, 33 D4 r2 bindings and 11 Candidate 2 bindings. All match.
2. `git diff --stat 8a67149`, plus untracked files. Only the four B-0d paths and the four new workplans changed. Grep for enrolled imports: none.
3. In W: `nice -n 19 python -m tests tests.test_gateb_b0d tests.test_gateb_lock`. 51 tests, OK, 2.5 s, sentinel clean.
4. Mutation: 31 single-edit mutants, each on a fresh scratch copy of src and tests in `$TMPDIR`. Each ran the 51-test focused suite. 29 were killed and 2 survived. No compile errors and no failed edits. Table below.
5. Probes Q1 to Q3 on a separate unmutated scratch copy, run as an extra test module. Results are in N-1 to N-3.
6. Code reading: the full diff; all of `gateb_b0d_close.py` and `gateb_b0d_lock.py`; the launch module; the C routine's error paths and async-signal safety; `retirement_completion` and `Completion` in the frozen model.
7. Text diffs: design, D4 draft and implementation report r1→r2; Candidate 1→2.

**Reused (not re-run):**
- The 54 round 11i selectors and the three owner selectors. Their files and every module they import are byte-identical to `8a67149`, and nothing imports the B-0d modules, so this delta cannot change them. Sol reports them passing on the final tree.
- Sol's 220-key r7 coverage check. Candidate 2 changed no allocation row.
- Sol's 24 mutant trials (claims; I re-ran the same 12 edits independently).

**Missing (not examined):**
- real `clone3(CLONE_INTO_CGROUP)` placement;
- real mounts, mapper close and process enumeration;
- reboot and power-loss durability of the fence and completion;
- the installed fence store;
- the `test_z_exploration` sweep;
- a fresh re-derivation of R14 consumer edges (G-2).

## Null envelope

I examined realized fixture behaviour of the B-0d r2 mechanism: tests, probes and mutants, focusing on fence retirement, the launch hold and the native pre-exec path. I also examined the r2 and Candidate 2 texts against the code and against my earlier findings. The materiality basis is the same as in my earlier review: could a defect admit an effect outside exclusion, mint or misuse a completion, retire a fence over incomplete effects, let unreviewed glue run, or leave the D4 text untrue to the code?

Findings exist (N-1 to N-4, all Low). I did not materially examine:
- kernel cgroup placement;
- physical close or durability;
- installed activation and the boot fence;
- live keys;
- capacity;
- Gate C;
- the unchanged frozen-model regressions (reused, as stated above).

No scientific output was produced or reviewed.

## Variants evaluated

I evaluated 31 single-edit mutants and 3 probes (Q1 to Q3), all on scratch copies in `$TMPDIR`. W was never modified.
- M1 to M13 rebuild my earlier mutants against r2 source.
- N1 to N18 are new mutants: N1 to N9 target fence retirement and the close hand-off, N10 to N12 the launch hold, and N13 to N18 the native executable and signal code.

I chose them all before running. There was no selection among variants. No result was picked from them and no held-out data was used.

| ID | Edit | Result |
|---|---|---|
| M1 | skip attempt-group recheck before creation | killed |
| M2 | drop post-intent last-use recheck | killed |
| M3 | drop cutoff check before unmount | killed |
| M4 | drop pin identity check in last use | killed |
| M5 | launch without shared host-wide barrier | killed |
| M6 | missing `populated` read as empty | killed |
| M7 | admit duplicate pipe fds | killed |
| M8 | drop exact-mounted check after pin release | killed |
| M9 | drop O lock recheck before attribution | killed |
| M10 | drop S lock rechecks after effect | killed |
| M11 | admit S exclusive lifecycle | killed |
| M12 | ignore `fchdir` failure (C) | killed |
| M13 | drop model close-intent precedence | killed |
| N1 | retire without `retirement_completion` | killed |
| N2 | skip fence content check | killed |
| N3 | skip observation-boot check in retirement | **survived** (N-3) |
| N4 | skip fence inode recheck at unlink | **survived** (N-3) |
| N5 | skip directory sync after unlink | killed |
| N6 | skip absence readback | killed |
| N7 | skip completion-equals-scope check | killed |
| N8 | `close_requested` does not retire (r1 behaviour) | killed |
| N9 | skip observation-session check | killed |
| N10 | never set the launch hold | killed |
| N11 | protected S effect ignores the hold | killed |
| N12 | clear the hold before cleanup | killed |
| N13 | drop absolute-path check in child exec (C) | killed |
| N14 | drop absolute-path check before clone (C) | killed |
| N15 | caller does not block signals around clone (C) | killed |
| N16 | caller mask not restored (C) | killed |
| N17 | child mask not cleared before exec (C) | killed |
| N18 | child dispositions not reset (C) | killed |

Lineage: this check is one fresh pass. Nothing was delegated or resumed. My earlier review's 13 mutants and 5 probes are its parent. Sol's r2 lineage (three snapshots, 24 trials over 12 edit kinds) is recorded in implementation report r2 and counted here as claims.

## Questions for the owner

1. Do you ratify B-0d r2 with N-1 to N-4 carried as named items: N-1 and N-4 into the B-3 glue amendment, N-2 and N-3 into the B-4 close glue amendment? Or do you want a short r3 first that fixes N-1 and N-2 in code? Either is sound. I recommend carrying them, because none is a safety defect.
2. F-7 is unchanged from my earlier question. Do you accept Sol's proposed 10-second close cutoff as it now reads in D4 rule 5?
3. N-3: should a close fence survive reboot? If it should, which retirement rule do you want after a reboot: an owner-authorized retirement, or automatic retirement on an exact completion from an earlier boot?

## Integrator note (Claude, integrating session, after this check)

N-4 noted a machine path in implementation report r2. Before commit, the integrator replaced that one path with the words "a temporary scratch directory (machine path omitted)". Nothing else changed. Candidate 2 binds the report by hash, so its one binding was updated to match. The new hashes are:

| File | Checked SHA-256 | Committed SHA-256 |
|---|---|---|
| `UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md` | `5b038edf07d00bed2599e790550d6dcdd42b45c760ff741374afe7a3d0612569` | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| `UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `ae4183ace2b8bea305d34f872c81e16a5579329ce7fc529a718014145a809c91` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |

The code, the D4 amendment draft r2 and the design r2 are committed exactly as checked.
