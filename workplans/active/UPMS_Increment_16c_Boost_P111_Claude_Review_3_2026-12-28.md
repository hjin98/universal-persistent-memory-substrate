# Review 3 of P111: writes on a slow or hanging mirror · 28 December 2026

Reviewer: Claude. Author: Codex. **Verdict: NO-PASS**, for F-RP111-12 alone. No lost, doubled or falsely removed copy found.

## Findings

**F-RP111-12, must. A healthy mirror refuses checkpoints as soon as others save.** Publications and transaction stages share one lane. A publication keeps the lane while it waits for the commit lock. A checkpoint, correction or redaction holds that lock and waits for the lane. After 0.5 s it gets `replica_unavailable`, which is untrue.
- *Seen* (real committer, database and capture code; no standby), checkpoints refused of tried:

| Mirror and other savers | Delivered | Repaired |
|---|---:|---:|
| Fast, 1 | 1 of 91 | 0 of 81 |
| Fast, 4 | 18 of 74 | 0 of 77 |
| 1 s per sync, 1 | 33 of 37 | 2 of 9 |
| 1 s per sync, 3 | 58 of 59 | 0 of 3 |

- *Why must:* one likely cause gives an untrue answer, and at 1 s per sync a repeat hardly helps.
- *Repair:* a lane of its own for transaction stages, `repair-12.diff` (+6/−3). `test_parked.py` is red before and green after. Tests that use the staging lane must name the new one.

**F-RP111-13, limit. A distant mirror never takes a checkpoint.** The grant follows the longest single call. With 50 ms for every call, 25 of 25 were refused. *Repair:* measure the whole stage, `repair-13.diff` (+11/−23, on top of 12). `staging_step` goes. Then 6 of 7 committed.

**F-RP111-14, limit. A mirror with 5 s per sync gets the long grant every time and never finishes.** Each attempt held the lock for 8 s. *Repair:* no grant if two such steps cannot fit: `0 < work.stage_step < STAGE_WAIT / 2`.

**F-RP111-15, wish.** No test reaches `repository_binding_changed`: without that check, the tests that run here stay green.

**F-RP111-16, limit, older than this piece.** An unmounted repository leaves an empty folder of the same name. The tick creates the root there, and rotation can record `verified_removal` for files on the absent disk. By reading. Settle it before the first live repository.

## The questions

1. **Grant.** A step that never returns earns nothing. One that returns within 15 s does, for any caller, and again (F-RP111-14). A save that starts while a removal waits gives way. A removal waits for one begun write: at most 8 s for its mirror stage, plus its other steps. A pending earlier correction adds its own stage, up to 8 s, or a refusal that leaves the removal pending.
   **The SERIOUS CHALLENGE does not hold.** By §13.2 the 2 s from the confirmed request are a *target* that is reported; the 2 s *deadline* runs from the barrier commit. §16 lets a removal wait for one begun write. The slow calls miss a target and break no sentence.
2. **Writes,** by reading: the worker deletes a refused stage. A repeat finds the stored result first. A checkpoint is sealed anew for its position. A correction resolves from its one entry. A crash leaves only a stage that expires.
3. **Locks.** Work lease, then commit, then spool. The outside check differs but never waits. No deadlock found; the one inversion is F-RP111-12.
4. **Locator.** Identity is the resolved path. A changed alias makes the repository unreachable, not another target. Another disk at the same path counts as the same target, as before.
5. **Names.** An undone name had no acknowledged copy. If undoing fails, the next attempt or purge finds the name. A row can outlive its file until rotation.
6. **Tests.** The changed older tests keep their rules. My faults: clock floor ignored, killed; binding check removed, survived; failed listing taken as complete, survived here, but a database test should see it.
7. **Simpler:** repair 13.

## Closing statements

- **Material findings:** F-RP111-12.
- **Realized results:** the runs above and the unit tests. Slowness was simulated. Not examined: tests with Unix sockets, a standby, live mounts, power loss.
- **Variants:** two repairs, together in the table and distance runs; `test_p111_round3` passes with adapted tests. A first model overstated the refusals and was replaced. Two more faults were set aside.
- **Recorded tensions:** no judgment rests on D1 or D2; none searched.
