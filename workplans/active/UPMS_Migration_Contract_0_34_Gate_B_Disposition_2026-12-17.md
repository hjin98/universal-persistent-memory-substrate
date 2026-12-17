# Disposition of Sol's review of proposal 0.34

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.34. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_34_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS).

Sol confirms the following:
- 0.33's SC-1 access race closes with both placement mechanisms.
- 0.33's SC-2 closes on the relevant paths.
- The plan-invalidation, canonical-identity and OD-8 text is complete.
- §B9.7 matches the model.
- All 84 file/digest pairs match.

## SC-1: the placed launcher can strand owner close (accepted; 0.35 §B3.2)

A launcher that joins late can block on the owner's exclusive lock while the owner waits for the parent cgroup to empty. Neither then proceeds. 0.35 makes three changes:

- **No waiting.** The placed launcher takes its shared locks without waiting (`LOCK_NB`). If any lock is unavailable, it exits at once without forking. It never blocks while inside the parent.
- **Bounded owner close.** Under the exclusive lifecycle lock, the owner tool runs `cgroup.kill` on the parent and waits for `populated 0` with a stated bound, repeating the kill within that bound. If the parent is still populated at the bound, the close fails closed:
  1. it records `owner_close_last_use_unproved`;
  2. it changes nothing on the allocation;
  3. it releases its locks;
  4. it reports, so that it can be retried.
- **Bootstrap.** The launcher before placement runs without `exec` and without allocation access. Its token belongs to the exact lease acquisition and launch scope, so a successor's lease cannot validate it. Only authorized pipes cross a workload `exec`. The placed child's pre-`exec` `fchdir` uses a pin the launcher opened after placement.

A witness resumes the launcher during the owner's last-use wait, in addition to the existing witness after the last-use decision.

## SC-2: the ratified round 9 binding is order-dependent (accepted; OD-8)

No new repair is needed. 0.35 keeps the possible SERIOUS CHALLENGE against ratified 0.28 §B6.3 in its owner-decision section. The owner's OD-8 then explicitly supersedes the round 9 binding with round 11i.

## Latent ABANDON scope (accepted; model round 11i)

After attempt 2 rescinds and before cleanup, the private ABANDON lookup accepts attempt 1's selected digest in attempt 2's scope. Round 11i will look up the recorded row by attempt before comparing digests, with a regression test that uses distinct digests per attempt.

## Producer and stage-L items

These go to implementation workplan candidate 5 as acceptance tests:
- `clone3` availability and destination permissions under the service identity;
- both paused-placement orders;
- the delayed first and second opens;
- close after the final descendant;
- invalidation at the real effect boundary;
- stable proof identity after restart;
- attempt-scoped first-write absence.
