# Disposition of Sol's review of proposal 0.35

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.35. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_35_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, two possible SERIOUS CHALLENGES, both in §B3.2).

Sol confirms the following:
- the 0.34 lock cycle closes;
- the round 9 challenge and the explicit rebind in OD-8 are right;
- round 11i closes the ABANDON scope;
- all 88 file/digest pairs match.

## Simplification: atomic creation only (0.36 §B3.2)

Three successive reviews found concurrency defects in the placed-launcher fallback: late self-placement, a lock cycle, and now a granted lock held without bound and an authorization not tied to the lifecycle acquisition. Each defect was real, and each patch added mechanism. Under SSDP's simplification rule, 0.36 removes the fallback and keeps one mechanism.

- **Atomic creation is the only placement mechanism.** Every child is created inside its attempt cgroup by `clone3` with `CLONE_INTO_CGROUP`. The supervisor issues it while it holds its lifecycle acquisition and the verified pins. If the mechanism or the destination permission is unavailable, launch is refused.
  - No launcher process, bootstrap, launch token or self-placement exists.
  - Children inherit only the authorized pipes across the workload `exec`. They hold no lease, lock or pin descriptor.
  - Only the supervisor's own open file descriptions carry locks.
- **SC-2 lapses.** It concerned the placed launcher's authorization. With no launcher, no authorization can outlive the lifecycle acquisition, because creation happens under it.

## SC-1: close deadline before lock acquisition (accepted; 0.36 §B3.2 and §B7.2)

Owner close starts its deadline before it takes any lock. It acquires the lifecycle and use locks without waiting (`LOCK_NB`), retrying within the deadline.

- **Locks still unavailable at the deadline.** This includes the case of a live supervisor holding them. The close fails closed: it changes nothing and reports `owner_close_busy` on its own output. It writes no owner-store record, because it never held exclusive access.
- **Locks acquired.** The close kills the parent and waits for `populated 0` within the same deadline. If the parent is still populated at the deadline, it records `owner_close_last_use_unproved`, changes nothing on the allocation, releases its locks and reports.
- **Before any change.** Last use is always established under exclusion before the allocation changes.
- **After a supervisor death.** With atomic creation, children hold no lock descriptor. A supervisor death therefore releases every shared lock, and the owner can proceed to the kill.

**Witnesses:**
- a live supervisor holding the locks: owner close returns `owner_close_busy` at the deadline;
- the supervisor and wrapper killed while children live: the owner acquires the locks, kills the parent and closes;
- a child surviving to open its second allocation, in both orders;
- a delayed first open across a requested path change.

## Change map and producer items

The change map is updated so that the bounded-close claim covers lock acquisition. These go to implementation workplan candidate 5 as acceptance tests:
- `clone3` and destination permission under the deployed identity;
- descriptor and lock lifetimes;
- the witnesses above, run on the real host;
- invalidation at the real effect boundary;
- positive attempt-scoped first-write absence;
- stable proof identity after restart.
