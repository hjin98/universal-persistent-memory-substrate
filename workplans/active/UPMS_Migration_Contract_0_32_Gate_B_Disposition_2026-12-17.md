# Disposition of Sol's review of proposal 0.32

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.32. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_32_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, three possible SERIOUS CHALLENGES).

Sol confirms several points:
- the attempt-wide cgroup fixes the two-allocation error;
- round 11d's absence rules and all 24 owner operations hold within the modeled scope;
- the intent sync, the §B7.4 rule and the schedule references are answered.

## SC-2a: crash-safe discovery of the cgroups that can reach an allocation (accepted; 0.33 §B3.2)

0.33 removes the dependence on records by containing everything **under one fixed parent**:
- **One parent.** Every allocation-using child of every attempt and boot runs in a child cgroup of one fixed parent, `upms-alloc`, in the service account's delegated subtree.
- **Last use.** Last use of **any** allocation is that parent's `populated 0`. It is found by reading the kernel's state, not the supervisor's records, so a lost or rolled-back binding cannot omit a group. The rule is conservative: any live child of any attempt holds every mutation and close.
- **Diagnostic records only.** Per-attempt identity records remain, for diagnosis and kill scope only.
- **Placement before any child code.** The forked child joins its attempt cgroup before `exec` (`clone3` with `CLONE_INTO_CGROUP`, or a write of its own PID to `cgroup.procs`). If placement fails, it exits without `exec`. Launcher death therefore leaves either a placed child or none.
- **Locks for mutations.** A mutation or close takes the exclusive use lock of every allocation it affects, in a fixed order, and holds them through mutation, sync and readback.

## SC-2b: first access and owner close (accepted; 0.33 §B3.2)

- **Path continuity.**
  - The supervisor holds the lifecycle lock shared from pre-launch verification until the parent cgroup is empty. Only the owner tool, under the exclusive lifecycle lock, changes allocation mounts or the directories configuration names.
  - The supervisor never renames or replaces a path a live child was given.
  - If the supervisor dies, its lock drops. The owner then reaches the exclusive lock only to find the parent populated, and must kill and wait before changing anything. A configuration path therefore resolves to the verified object through the child's actual opens.
  - The pre- and post-launch comparisons remain as checks.
- **Owner close.**
  - Under the exclusive lifecycle lock, the owner tool:
    1. kills the parent cgroup (`cgroup.kill`) or waits for `populated 0`;
    2. scans the service account's processes, holding on unreadable or ambiguous descriptor, cwd or mapping evidence;
    3. releases its own directory pins on the mount;
    4. unmounts without lazy unmount;
    5. closes the mapping;
    6. syncs, and reads back independently.
  - It holds the lock throughout.
- **Witnesses.** In each of the owner-close and supervisor-re-entry orders:
  - a surviving descendant poised to open its second allocation;
  - an interrupted placement;
  - a missing or rolled-back attempt record;
  - a path change before a delayed first open, where the wrong object is never accessed.

## SC-3: proof binding at the authority projection of a written selection (accepted; model round 11e)

Once the raw FORWARD or CORRECTED row exists, the projection that supersedes the intent accepts a different, correctly typed digest, and `apply` does not re-check the proof that was planned. Round 11e will:
- require, at the append and at the authority projection alike, the proof that binds the same authorized result, the exact attempt, the WRITE record and the pinned allocation;
- re-check it in `apply`;
- for CORRECTED, also keep the exchange, retained-original and forensic-guard proofs.

0.33 §B6.3 states the rule. B-0c and dependent coding stay held as before.

## Other items (accepted; 0.33 text)

| Item | 0.33 |
|---|---|
| §B9.7 | Heading starts at the durable START intent. Two outcomes: unknown holds at PREPARED (`migration_write_observation_unknown`); positive absence with current IMAGE proof completes START and, after scratch disposition, reaches `started_recovery_path_unproved` |
| Host test digest | One binding for `tests/test_gateb_host.py` at its current digest; the old one labelled with commit `5cf9575` |
| Change map | The 0.30 SC-2 row says attempt-wide |
| OD-2 | Still open: `core_pattern` still pipes to Apport |

## Convergence note

This is the fourth review of a Gate B amendment, and the findings are narrowing: from design errors to crash-recovery and proof-binding edges. Sol's remaining open obligations are producer facts: the live first-write and result producers, placement from the real launcher, and physical durability. The workplan already assigns these to B-0c and stage L tests. 0.33 states them there, not as further contract text. If Sol's review of 0.33 finds only producer-level obligations, Claude will propose to the owner that they move to the workplan's acceptance tests, so that the contract can be ratified.
