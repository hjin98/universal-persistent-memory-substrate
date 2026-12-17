# Disposition of Sol's review of proposal 0.37, with a convergence proposal

18 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.37. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_37_Gate_B_Sol_Review_2026-12-18.md` (NO-PASS, three possible SERIOUS CHALLENGES, all in §B3.2 and §B7).

## Findings accepted

All three findings are accepted as real:
1. **The close deadline cannot bound a stalled kernel write or read.** It must be either a cutoff that grants nothing late, or a bounded report while the operation stays fenced.
2. **An interrupted physical close has no attribution rule.** This covers both cuts: unmounted but still mapped, and absent without a receipt. A privileged helper may also survive its lock holder.
3. **Moving to POSIX record locks is a coordinated revision 8 change across every actor.** It covers write-capable descriptors, no mixing with `flock`, one inode and overlapping ranges, and process-wide ownership. Creation must be fork-style, without `CLONE_FILES`, `CLONE_THREAD` or `CLONE_VM`, and no live recovery key may cross the fork.

## Convergence: why the next step is the owner's

Since 0.32, all six reviews have found their serious challenges in one area. That area is §B3.2's child containment and owner close, plus the parts of §B7 they touch. Each repair was sound, and each review then found a new, deeper interleaving: self-placement, the launcher cycle, the launcher's authorization, inheritance at birth, the bound of the deadline, and now the close attribution and the lock migration. These findings concern the concrete mechanism: which kernel calls, which lock kind, which helper processes, what state survives an interrupted unmount. Text alone settles such questions slowly. They are best designed together with the code that realizes them, owner tool revision 8 and the supervisor launcher, and their fault-injection tests.

Everything else in the amendment has converged. Sol's reviews of 0.35 to 0.37 found no further defect in:
- the round 11i model;
- the recorded-proof rules and conflict refusal in §B6.3;
- the challenge against the round 9 binding, and its explicit supersession;
- the fail-closed serving consequence;
- §B6.2, §B7.3, §B7.4 for opens, and §B9.7;
- the bindings.

## Proposal to the owner (OD-10)

Split the amendment.

- **OD-8 (narrowed):** ratify the converged parts. These are the round 11i model, superseding the round 9 binding, and the marked changes outside §B3.2's children, containment and close clauses, together with the §B7 text that depends on them. This lets coding start on the stages that do not launch children or close scratch: the adapter, the one-document ledger and the inventory (B-1 and B-2).
- **§B3.2 and §B7 close mechanics:** leave them open as a named Gate B blocker. Design them in a dedicated stage, B-0d, together with owner tool revision 8 and the supervisor launcher. Review that stage against code and fault-injection tests, with Sol's three findings above as its starting obligations. Stages B-3 and B-4, which launch children and retire or close scratch, stay blocked until it passes.

The alternative is to keep iterating the text of §B3.2 and §B7 before any ratification. At the observed rate of about one review a round, that has no visible end.
