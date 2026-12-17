# Disposition of Sol's review of proposal 0.38

18 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.38. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_38_Gate_B_Sol_Review_2026-12-18.md` (NO-PASS, two possible SERIOUS CHALLENGES).

Sol accepts the split (OD-10) in principle:
- requirements 1 to 3 are feasible on this host class;
- round 11i and the OD-8 rebind have no new defect;
- §B3.5, §B6.2–3, §B7.3, §B9 and OD-8 have no further material defect;
- all 97 file/digest pairs match.

Both challenges concern scope, not mechanism. All findings are accepted; the answers below are in 0.39.

## SC-1: what last use protects (0.39 §B3.2 requirements 3, 4 and 6)

- **Protected effects.** Requirement 4 names the effects that need quiescence:
  - removing a scratch path or generation root;
  - closing a scratch mapping;
  - unmounting, replacing or renaming a directory that a child can still reach.

  Ordinary workload writes by children are not protected effects. Neither is the Gate C move, which is separately authorized.
- **No repopulation.** The rule stays global, so the empty observation must stay valid from the observation through the protected effect, sync and readback. The acting process holds an exclusion that every launch must take, and launches hold it shared, so no launch can repopulate the parent.
- **No standing authority.** Requirement 6 applies only while a child can reach the directory. It grants the owner tool no other authority and changes nothing in §B1.3.

## SC-2: B-0d as a pre-effect gate (0.39 §B3.2)

Until B-0d is ratified, the adapter, the supervisor and the owner tool refuse any transaction that would reach a dependent effect, before its first effect. This covers:
- launching an allocation-using child;
- starting scratch retirement (§B4.2 path removal and request publication);
- recording a close intent, or withdrawing readiness as a close step;
- unmounting, mapper close and close completion;
- closing an incomplete or stray mapping (§B7.4);
- a successor that depends on a close;
- enrolled teardown.

The gate holds through boot, interrupted-open recovery and teardown. Some actions stay allowed:
- recording a `restart` retirement on verified absence after a real reboot. It observes, initiates no close, and keeps the explicit disposition requirement.
- withdrawing readiness where another rule requires it (§B0.5).

Where the B-0 disposition cleared revision 8 and retirement work after OD-8, it is superseded for these effects. B-1 and B-2 stay eligible where they need none of them.

## Other findings

- **Which design choices OD-8 binds.** 0.39 states them:
  - the fixed cgroup v2 parent `upms-alloc`, with child cgroups per attempt and boot;
  - `cgroup.events` as the observation, with exact parent identity, and refusal on a missing or ambiguous observation;
  - `fchdir` from held pins.

  Quiescence may come from kill-and-wait, natural drain or refusal; B-0d chooses. The lock kind is open. Lock-specific conditions apply only if B-0d chooses POSIX record locks. The B-0d obligations also carry forward:
  - exclusion against repopulation;
  - the release of the actor's own mount pins before a non-lazy unmount, while exclusion is kept (the 0.32 finding);
  - witnesses in both actor orders.
- **Requirement 5: the interim hold.** It takes precedence over retry and interrupted-open cleanup, even when the role is intact and usable. It preserves the exact close intent, request, generation and boot. Continuation is permitted only under B-0d's reviewed helper-fencing and attribution rule.
- **§B7.4 roll-forward.** It is scoped to the exact current-boot open intent. A reservation from an earlier boot is never rolled forward on the §B7.1 checks alone. It retires as `restart` only on verified absence; anything else holds. Closing an incomplete or stray mapping is subject to the B-0d gate.
- **Change map.** The 0.38 rows are added.
