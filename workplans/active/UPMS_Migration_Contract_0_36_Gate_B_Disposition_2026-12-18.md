# Disposition of Sol's review of proposal 0.36

18 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.36. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_36_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, two possible SERIOUS CHALLENGES).

Sol confirms several points:
- The stale-token and launcher-cycle trajectories are gone.
- Refusing launch without `clone3` is acceptable.
- A child that is already contained can safely survive the supervisor's death.
- The OD-8 language is right.
- All 91 file/digest pairs match.

## SC-1: what a child holds at birth (accepted; 0.37 §B3.2)

0.37 fixes this through the kind of lock used, not through descriptor cleanup. The lifecycle lock, the use locks and the endpoint lease are **process-associated POSIX record locks** (`fcntl` `F_SETLK`). A child created by `clone3` never holds them, whatever descriptors it inherits. They are released when the holding process dies.

The owner tool uses the same lock kind. On Linux, `flock` and `fcntl` locks do not exclude each other, so both actors must use one kind. Revision 8 must also never close another descriptor of a locked file while it holds that file's lock.

The child's descriptors are fixed at three points:
- **At birth.** The child is created inside its attempt cgroup by one `clone3` call with `CLONE_INTO_CGROUP`. It either exists inside the cgroup or does not exist; there is no in-flight state. It inherits the supervisor's descriptors, all of them close-on-exec except the authorized pipes. These include the cgroup descriptor and the pins, but no lock or lease, because those are process-associated.
- **Before `exec`.** The child runs only fixed setup code: `fchdir` to its pin, then `exec`.
- **At `exec`.** Every descriptor except the authorized pipes closes.

If the supervisor dies while a child is paused before `exec`, the child is contained and holds no lock. The owner acquires the locks, kills the parent and closes. A successor refuses entry while the parent is populated.

**Witnesses:**
- a child paused before its first userspace instruction, with the supervisor and wrapper killed, in both owner-close and successor-entry orders;
- a failed `clone3`.

## SC-2: what the deadline guarantees (accepted; 0.37 §B3.2 and §B7.2)

The deadline is narrowed to **acquisition and quiescence**.

1. Owner close takes its locks without waiting, in a fixed order, within the deadline. If any lock is unavailable, it releases any partial acquisitions at once and reports `owner_close_busy`, writing nothing.
2. It then issues `cgroup.kill` and polls `cgroup.events` until `populated 0` or the deadline. A kill write that returns after the deadline counts as a timeout. On timeout, it reports first, records `owner_close_last_use_unproved` if it can, and releases its locks. It never changes the allocation.
3. Once quiescence is proven, the mutation phase runs under exclusion with no deadline: the scan, release of the tool's own pins, non-lazy unmount, mapping close, sync and readback. An interruption there is attributed at restart by the §B7.4 ordered rule. A successor waits behind that phase as it does behind any owner lifecycle operation.

The change map is updated to match.

## Producer and stage-L items

These items go to implementation workplan candidate 5 as acceptance tests:
- `clone3` access and destination permissions under the deployed policy;
- POSIX lock behaviour across `clone3`;
- the birth and close fault cuts;
- the delayed first and second opens;
- live producers.
