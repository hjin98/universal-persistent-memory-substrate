# Gate B B-0d part 1 and successor workplan candidate 1: independent review

19 December 2026

Reviewer: Claude (Anthropic), Opus 5.5. This is a cross-family review of work by GPT-6.2 Sol (Codex). I am not the author. Governing method: SSDP 7.2.1. This is a D4 implementation and workplan review against accepted D3/D4 authority. The round 11i model and its tests are normative and frozen.

R is the repository root. W is R/.dev/wt16m, branch `upms-increment-16c-merged`, HEAD `866468e`.

## Bound inputs

All ten hashes match the files in W. The 29 bindings in the D4 amendment draft also verify (`sha256sum -c`, 29 OK).

| File (relative to W) | SHA-256 |
|---|---|
| src/upms/gateb_b0d_birth.c | 2b3202c0eb8ce9573df54793332ce90fb0cf8d423bb8c0542b09ebc86ce5b11a |
| src/upms/gateb_b0d_close.py | fb2d6b1e2a825f4af3d0c2c2a841b601397b2a86f314bebdd7227ad216095b29 |
| src/upms/gateb_b0d_cutover.py | d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183 |
| src/upms/gateb_b0d_launch.py | 39852584c412112a5907f35a1868c076ab76a5a88dcc22c43db649c439511fb9 |
| src/upms/gateb_b0d_lock.py | fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f |
| tests/test_gateb_b0d.py | 504123824157a34fdef26fb060b445c058f636d7df7008bcdf6eb0a0bfa992cf |
| workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r1_2026-12-19.md | c4878eaad188c1e777f6599d98dd3b75872ff79a26a56c93df7d216629dcc9cf |
| workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r1_2026-12-19.md | 1456840a2a3a0675863a1a6e069f77d0b63e405794c8a4a1623e509b632763cf |
| workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md | ac0a91aab85ea71ee484b2331b64f65abf1d2e1505ac94497f529394c0a28775 |
| workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_1_2026-12-19.md | a155e964f77ffc31df81c55d599fadcc95c007d458dceb63f9b277dbf5825e9a |

Authority I reconstructed: Candidate 14 (§2 R13/R14, the B-0d row in §3, §7 items 1–8), 0.42 §B3.2 requirements 1–6, §B4.7, §B7.2 and §B7.4, the 0.42 ratification, the owner's §B7.2 and PREPARE-capacity (Q-1) decisions, frozen round 11i (`gateb_protocol.py` 7b1cad41…, its test 5f05ed5e…), the frozen v7 helper (`gateb_lock.py` 94b25b6b…), D4 witness table r7 and Candidate 9 §§2–4.

## SERIOUS CHALLENGE

None. The close executor uses only existing round 11i edges: `withdraw_retirement_readiness`, `begin_owner_close`, `close_requested_mapping` (usable mapping only) and `record_request_completion` with a same-executor `CLOSE_RESULT`. I read those edges in the model. The two §B7.4/§B4.7 physical-close cases stay held, so no transition is needed. I found no contradiction in D3 or 0.42 that would need routing upstream.

## Verdicts

- **Part 1 (mechanism, D4 draft, tests): PASS with repairs.** No safety violation found. Every path I probed fails closed. But F-1 to F-4 must be fixed before owner ratification. F-1 is a disagreement between the code and the D4 text on the §B3.2.5 continuation rule. F-3 shows the tests do not discriminate the central §B3.2.3 launch barrier. A Claude delta check of the repairs is needed.
- **Part 2 (successor workplan candidate 1): PASS with repairs.** All §7 obligations are met and I found no forward dependency. The coverage claims are true. One repair (G-1) is needed: the stage graph must make the B-0d glue amendments and their ratification explicit nodes.

## Findings

### Part 1

**F-1 · High · The execution fence never retires, so a successful close blocks the supervisor permanently.**
Location: `gateb_b0d_lock.require_no_pending_close`, `gateb_b0d_close._fresh_intent` / `close_requested`, `gateb_b0d_launch.Supervisor.__init__`. D4 draft rule 6.
Failure scenario (probe P2, executed): run the positive `close_requested` to exact completion. The `close-execution` file remains. Then `Supervisor(...)` raises `interrupted_close`. A second close on the same root also refuses. So the mechanism can never reach the §B4.3 acknowledgement, ADOPT or request removal after any close, even a fully successful one. D4 rule 6 says a fence "with no genuine exact completion holds". That implies a genuine completion releases it. The code holds whether or not completion exists. 0.42 §B3.2.5 says continuation "is permitted only under B-0d's reviewed helper-fencing and attribution rule". B-0d r1 provides the hold half of that rule but not the continuation half. The design hands fence retirement to the successor. The successor says it will "route it to B-0d" if needed. So the rule that ratification is meant to fix is still open. The failure is safe (it fails closed), but no test exercises the positive path after a close. The D4 text describes behaviour the code does not have.
Required repair: choose one.
(a) Design and implement fence retirement in B-0d r2. Under a fresh O exclusive acquisition, after `retirement_completion` reproduces the exact request, generation and boot bound in the fence, durably retire the fence (rename or unlink, then parent sync and readback). Add tests for S admission after retirement, for refusal on mismatched scope, and for a kill at each retirement cut.
(b) Amend D4 rule 6 and the design to say the r1 fence is terminal per root, and that its retirement rule is a named open B-0d item. That item must be reviewed and ratified before B-4's F-selected close. Make G-1 carry that dependency.
I recommend (a).

**F-2 · Medium · A post-launch mismatch does not latch a hold on later launches.**
Location: `Supervisor.launch`, which raises `b0d_postlaunch_identity_unproved`. D4 draft rule 2 ("On post-launch mismatch hold subsequent effects").
Failure scenario (probe P1, executed): the first launch fails its post-launch check while the parent is populated. The same supervisor then calls `launch` again, and the second creation is admitted and called. Protected effects stay held, but only because the parent is populated, not because of a recorded hold. Drain correctly refuses. The existing test checks only drain and lifecycle retention.
Required repair: set a supervisor-level hold on any exception after `create` returns. While it is set, refuse `launch` and `protected_supervisor_effect` until `drain`. Add a test for a second launch after a mismatch.

**F-3 · Medium · Tests do not discriminate several guards, including the core launch barrier.**
Location: `tests/test_gateb_b0d.py`.
Failure scenario: 12 of my 13 single-edit mutants survive the full B-0d suite (table below). The most important is M5. With the shared `launch-barrier` acquisition removed from `launch`, the suite passes. My probe P5 shows the effect: during an S protected effect on `scratch:verify`, a launch reaching only `live` is refused on the base copy but **admitted** under M5. This is the §B3.2.3 requirement that a protected effect hold "an exclusion that every launch must take". The test `test_S_protected_effect_excludes_even_unrelated_launches_through_readback` launches into the same allocation. So the per-allocation use lock, not the barrier, causes the refusal. The test also runs in one process, so it checks the in-process borrow registry rather than POSIX contention.
Other survivors that touch D4 rules or binding choices:
- M3: no deadline check before unmount. D4 rule 5 says the cutoff applies "again before unmount".
- M6: a missing `populated` key is read as empty. 0.42 binds refusal on a missing observation.
- M1: no recheck of the attempt cgroup before creation.
- M2 and M8: no last-use or exact-mounted recheck after intent and pin release.
- M4: no pin identity check in `last_use`.
- M7: duplicate pipe descriptors admitted.
- M11: S exclusive lifecycle admitted.
- M12: an `fchdir` failure is ignored in the native child.
Sol's 17 killed mutants are real but cover other edits.
Required repair: add discriminating tests. At minimum, kill M5 with a cross-process launch to an unrelated allocation, plus M3, M6, M1, M2, M4, M7, M11 and M12. Then rerun the mutation set and report survivors with reasons.

**F-4 · Medium · The native pre-exec contract does not bind the executable.**
Location: `gateb_b0d_birth.c` (`upms_b0d_exec`), the `Birth` contract in `gateb_b0d_launch.py`, D4 draft rule 2.
Failure scenario: `execve` runs after `fchdir` into the class scratch allocation. A relative executable path therefore resolves inside a writable scratch directory, which earlier workloads may have written. Sol's own trace hit this case (s16cd1 findings). The test now passes an absolute path, but neither the C routine, `Birth`, nor the D4 rules require an absolute path or a verified executable descriptor. The real creation backend is successor glue, and it could reintroduce the problem.
Required repair: require `execveat(fd, "", argv, envp, AT_EMPTY_PATH)` on a held, verified executable descriptor, or at least refuse a non-absolute path in the native routine. State this in D4 rule 2 and test it.

**F-5 · Low · Signal state in the child is not controlled between `clone3` and `execve`.**
Location: `gateb_b0d_birth.c`.
Failure scenario: the child inherits the Python parent's handlers and mask. A signal that arrives before `close_range` can run CPython's C-level handler in the child. That handler may write to the parent's wakeup descriptor, which the child still shares. Signals that Python ignores (SIGPIPE, SIGXFSZ) stay ignored across exec, so workloads start with non-default dispositions. There is no safety-relevant leak (`close_range` still runs), but `posix_spawn` and `subprocess` both reset these.
Required repair: block all signals around `clone3` in the caller. In the child, reset ignored or handled signals to default and restore the mask before `execve`. Alternatively, state these as caller obligations in D4.

**F-6 · Low · Sibling allocations are reached through `..` and an unpinned name.**
Location: `Supervisor.launch` (`paths = os.path.relpath(...)`).
Failure scenario (probe P3): `Birth.paths` is `('.', '../live')`. The child resolves `../live` through the unpinned `alloc` directory by name. 0.42 says the child "receives only paths relative to pinned directories". That is met only syntactically. Continuity for the sibling rests on requirement 6 exclusion plus the post-launch check, not on the pin. `Birth.paths` also drops the role-to-path mapping.
Required repair: state the dependency in D4 rule 2. Pass role-keyed paths. The real launcher must verify sibling first access in its post-launch check.

**F-7 · Low · The 10-second cutoff has no recorded origin or basis in the D4 rule.**
Location: D4 draft rule 5 ("The default interval is 10 seconds"). `close_requested` default `clock() + 10`.
The design calls it a "draft default" and the successor calls it "proposed", but the rule text does not mark it. It is an agent-chosen D4 default, chosen by Sol, with no derivation. The draft as a whole is pending ratification, so it is not ratified. The mechanism is sound on the stall question: the cutoff only bars new effects, contention never waits, and a stalled kernel call is not interrupted. This is disclosed correctly.
Required repair: mark the rule as a "proposed, agent-chosen default (Sol), pending owner ratification" with a one-line basis.

**F-8 · Low · Use-lock names are keyed by role, not by allocation identity.**
Location: `gateb_b0d_lock.allocation` gives `use-instance` and `use-scratch:verify` host-wide.
On a multi-instance host, unrelated instances share use locks. This over-excludes, which is safe but costs liveness. The fixture has only one instance.
Required repair: M2 binds lock names to the verified allocation identity, or D4 explicitly accepts host-wide role locks.

**F-9 · Low · Placement glue is outside B-0d's bindings.**
Location: `Parent.attempt` pins an existing `upms-alloc/<boot>:<attempt>`. Nothing creates it. No backend calls `upms_b0d_clone_exec` outside tests.
The successor's B-3 provisions the delegated cgroup, but the D4 reopen list does not name attempt-group creation or the creation backend as glue that needs binding.
Required repair: name both in the D4 reopen conditions.

### Part 2

**G-1 · Medium · B-0d glue amendments are a rule, not nodes in the stage graph.**
Location: successor §1 ("A change to bound code or new mechanism-bearing glue needs a B-0d amendment and a new exact binding before its first enabled use"), the §3 graph and the §8 effort table.
Failure scenario: B-3 needs the real creation backend, attempt-cgroup creation and the last-use producer. B-4 retirement needs the direct close backend and fence retirement (F-1). L-act needs the persistent boot fence and installed permit. Each is mechanism-bearing under the D4 reopen conditions, and Candidate 14 R13 says changes to bound code reopen B-0d, which ends in cross-family review and owner ratification. The graph runs `Fixture enablement -> B-3`, `B-3 + S-1 + Gate A -> B-4 retirement` and `E2 + L1 -> L-act` with no B-0d re-ratification predecessor. The effort table has no time for these rounds. Staging comes before M2, yet M2 reviews the persistent fence and cutover script. A fence designed at M2 would therefore need re-staging.
Required repair: add explicit "B-0d glue amendment (review and owner ratification) -> re-staging" nodes before B-3, before B-4's F-selected close (including F-1's retirement rule) and before L-act. Account for them in §8.

**G-2 · Low · The ABANDON consumer clause relies on r7 rather than a fresh derivation.**
The §5 ABANDON row claims the same-digest recheck "before append and before A projection and through apply". It matches r7 and the recorded-proof machinery I read (`_RECORDED_PROOF_FIELDS[Check.ABANDON]`, `_checked_proof`). I did not re-derive every consumer edge. This is a coverage limit, not a defect.

What I checked and found met in Part 2:
- §7 item 1: stages planned, including W25.
- Item 2: fixture predecessors in the §4 path matrix, with M2/E2 restriction scoped to live admission.
- Item 3: F-selected with a Gate A-backed trajectory, no seeded SELECTED, and an explicit hold rule.
- Item 4: ABANDON cuts named; L5b REQUEST binding the removal row and digest; L6b append and nonce consumers; reproduction only at re-invoked checks.
- Item 5: §3a failure path with separate configurations and stale-actor refusal including stale retry.
- Items 6–8: see the spot checks below.
- Stage exits depend only on earlier exits.
- Owner-held items stay owner-held: OD-2 before L0, SC-5 before L6b, the §B3.5 erratum, SC-8/W28 at Gate C, and live fault authorizations.
- Part 1 residuals are all placed:
  - persistent boot fence and external W01: §3a, L-act;
  - installed-set review: Staging, M2, L-act;
  - S-1 before genuine DISPOSE and L4, and again at `_released` before L6b;
  - READER full demand: B-5b and L3;
  - reboot witnesses: L4, E2 F-open and W33 at B-4/M2/L5b.

## Evidence

**Executed by me:**
1. Hash checks: 10 subject files and 29 amendment bindings, all match.
2. `git diff --stat 866468e` on tracked files: empty. I grepped for `gateb_b0d` and `b0d` across src, ops-draft and units. Nothing outside the five modules and their test imports them. daemon.py, gateb_entry.py, upgrade.py, the owner tool and the units are untouched. The owner tool reaches the v7 lock only through the pinned `gateb_lock`, which rechecks the mode, so the seal is effective for it within one boot.
3. In W: `nice -n 19 python -m tests tests.test_gateb_b0d tests.test_gateb_lock`. 32 tests, OK, 1.3 s. No violations, so the sentinel recorded zero real-host probes.
4. In W: 54 `TestGateBProtocol` selectors (all except `test_z_exploration`) plus the three named `test_gateb_owner.Owner` selectors. 57 tests, OK, 49.6 s, sentinel clean.
5. On a scratch copy in `$TMPDIR`: probes P1–P5. P1 showed a second launch admitted after a mismatch. P2 showed the fence persists and S refuses after a successful close. P3 showed the sibling path `../live`. P4 showed unmount is issued in the normal case. P5 showed an unrelated launch refused on the base copy and admitted under M5. The probe runs also re-ran the inherited suite: 36 OK, sentinel clean.
6. Mutation: 13 single-edit mutants, each on a fresh scratch copy. 1 killed, 12 survived (table below). No real-host violation was recorded.
7. Coverage scripts over D4 r7 and the candidate:
   - r7 has 228 rows. 220 have a non-empty successor cell. All 220 are keyed in the candidate's allocation, with 0 missing.
   - I compared 22 sampled rows against r7 (W17a/d, W15a, C37a/d, W39b, W24a, P04, P05, W46c, W47b, W10b, W40c, G03d, W28c, F97c, W42f, W16.7, W31a, W32a/b, W34a/b). All were faithful, with only harmless restatement.
   - Candidate 14 §7.8 has 17 named entries. The candidate has 17 rows, and they match one for one. Unnamed Candidate 9 criteria (B-3, L3, L5b, M2) are carried by the blanket clause, and the ones I spot-checked are present.
8. Code reading: all five modules; the C routine for descriptor leaks, error paths, unchecked returns and signal safety; the model edges used; the v7 helper's seal recheck.

**Reused (Sol's claims, not independently re-run):** Sol's 17 killed mutants, the 89-selector count and the nine-snapshot lineage. The suite I ran contains the tests those mutants target. I did not re-run Sol's mutants.

**Missing (not examined):**
- real `clone3(CLONE_INTO_CGROUP)` into a delegated cgroup; the fixture can only capture arguments;
- cross-process barrier contention: no test exists, and my P5 is in-process;
- real mounts, mapper close, process enumeration and durability;
- real reboot and the persistent fence;
- the `test_z_exploration` sweep;
- a full re-derivation of every R14 consumer edge in the model;
- the D3 r4 entry matrix against the §4 paths.

## Null envelope

I examined realized fixture behaviour of the B-0d mechanism (tests, probes and mutants), the frozen model and owner regressions, and the workplan's coverage against r7 and Candidates 9 and 14. I judged materiality by whether a defect could admit an effect outside exclusion, mint an unjustified completion or activation, or leave the D4 text untrue to the code.

Findings exist (above). I did not materially examine:
- kernel cgroup placement;
- physical close and durability;
- installed activation and the real boot fence;
- live key handling;
- capacity qualification;
- Gate C.

No scientific output was produced or reviewed.

## Variants evaluated

I evaluated 13 single-edit mutants and 5 probes, all on scratch copies. W was never modified. I chose all of them before running, to target §B3.2 and D4-rule guards that Sol's list did not cover. There was no selection among variants, no result was picked from them, and no held-out data was used.

| ID | Edit | Result |
|---|---|---|
| M1 | skip attempt-cgroup `group.check()` before creation | survived |
| M2 | drop the post-intent `last_use` recheck | survived |
| M3 | drop the deadline check before unmount | survived |
| M4 | drop `pin.check()` in `last_use` | survived |
| M5 | launch without the shared host-wide barrier | survived (P5 shows the admission) |
| M6 | missing `populated` key read as empty | survived |
| M7 | admit duplicate pipe descriptors | survived |
| M8 | drop the exact-mounted recheck after pin release | survived |
| M9 | drop the O lock recheck before attribution | survived |
| M10 | drop the S lock rechecks after the effect | survived |
| M11 | admit S exclusive lifecycle | survived |
| M12 | ignore `fchdir` failure in the native child | survived |
| M13 | drop the model close-intent precedence | killed |

Lineage: this review is one fresh pass. Nothing was delegated or resumed. Sol's own lineage (nine snapshots, 17 mutants and 15 baseline retries) is recorded in R/.dev/runs/s16cd1/findings.md. I counted it as claims and did not re-check it.

## Questions for the owner

1. F-1: should B-0d r2 include fence retirement before ratification (my recommendation), or do you accept a terminal per-root fence with retirement as a named reopen item before B-4's F-selected close?
2. F-7: do you accept the 10-second close cutoff as a proposed D4 default, or do you want a basis recorded first?
