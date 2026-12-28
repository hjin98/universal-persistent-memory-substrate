# Review of pieces P94 and P95 (Claude, 27 December 2026)

**P94: PASS. P95: PASS.** No must. This review accepts nothing.

Subject: the merged copy, against D4 0.86, evidence 1.90 and core 6.35 with Amendments 1 to 4 and 6. **I found no place where a piece stands against Amendments 2, 3, 4 or 6.** The builder of Amendment 6 must add its comparison identity to the greeting.

## Findings

| | Weight | Finding |
| --- | --- | --- |
| F-RP94-01 | limit; D3/D4 | The SERIOUS CHALLENGE holds (question 2) |
| F-RP94-02 | limit | P94 moved the reader's registration to `capture._capture`; its report names no run of `test_readers`. Four cases failed on the merged tree, as the lead found and repaired. The new place is right: registration precedes the first read, and the reader closes before sealed staging. Two of the tests, run with the new name, pass |
| F-RP94-03 | limit | While `add_rendering` has the source open, a removal gets `barrier_deadline_failed` after 2 s. I forced this by holding the language step. For 1 MiB, the inline limit, that step took 0.3 s and a removal 0.43 s |
| F-RP94-04 | wish | A disable during a purge sets all units to pending in one unbounded update, and the batches begin again |
| F-RP95-01 | limit | The greeting does not see an edited file with the same version, another Unicode or stemmer library, or changed limits. D4 §5.4 asks only for the registry |
| F-RP95-02 | limit | `upms status` shows `waiting_without_worker_seconds`, but not that a worker was refused. Only logs and README say so |
| F-RP95-03 | limit | The hints for `recovery_log_unavailable` and `log_too_short` say "Recover", but no command does that. They should name the way back, as `log_contradicts_store` does |
| F-RP95-04 | wish | `sequence_moved` no longer says that the store is as it was. `maintenance_profile` does not say to turn the backup settings on again; the README does. |

## P94

**1. Mirror copies.** I walked 30 random orders of purge step, mirror failure, disable, enabling, resynchronization and restart, with three units and batches of one. A file on the mirror was never reported as removed, no true exit was lost, and all 30 reached `managed_complete` once the replica was on. With the earlier `purge.py`, 12 of these 30 orders reported a removal while the file was there. An owner who leaves the replica off can answer for each copy after `purged_live`; the deletion then ended.

**2. The challenge.** Reproduced with a second mirror directory. In both cases the old file was still there and the state was `managed_complete`.

- Replaced after a disable: the mirror shows `verified_removal`, also for a note deleted only after the change.
- Replaced without a disable: the mirror is not listed at all.

An ordinary owner cannot reach this today: only a test option of `upmsd` binds a secondary. So it is no must, but it has to be settled before a real replica.

The proposed wording is true but not sufficient. It names neither a change without a disable nor notes deleted later, and leaves "secondary identity" open. One rule in D4 §12.6 would do:

> A secondary copy belongs to the standby or mirror that received it. After a change of either, with or without a disable, the former one stays listed for every deletion of a unit that it may have received, until the purge is verified there or the owner attests. Proof from another target counts for that target alone.

**3. `add_rendering`.** 20 races: delete, redact, correct, tag, suppress; on the source or the linked note; bytes sealed or source open. No rendering was stored after an acknowledged removal, and the same request again was refused. All ten changes during sealed staging were acknowledged within 0.3 s. A suppression rightly lets the rendering through.

**4. Protection.** The five rows match the "Lost" column of core §12.7 in the status, after a change, before an archive restore and in the manifest. None is too hopeful. By reading; P94's test passes.

**5. `deletion_status`.** Right: the surface exists only while custody is unknown, and the next sweep removes it. By reading.

## P95

**6. Greeting.** After three refusals the search stayed `unknown` and the waiting time grew; today's worker then gave `1, exact`. By reading: the refused program ends with exit 3 without a loop, though an outside supervisor may start it again. All compared values are fixed in the code, so a fresh start or changed settings refuse no right worker. A new worker beside an `upmsd` from before P95 gets only `unauthenticated`.

**7. Earlier confirmation.** I found no input where the old digest matches and targets, effects, rights or delay differ. By reading.

**8. Hints.** Reasons without a hint get the general line. Apart from F-RP95-03 I found no untrue step, by reading; I carried none out.

**9. Size and tests.** Both changes are small and clear. Four faults, two from each piece, fail at their intended assertions. The changed expectations come from the core's table and the new greeting, and are right.

## Limits

One host, small fixtures, log copy over loopback TCP. Not examined: whole modules, a real second machine, the hints' steps in use, the other 11 faults. Probes and logs: `scratch/rp945-probes`. No judgment relies on D1 or D2 text; I did not search for recorded tensions.
