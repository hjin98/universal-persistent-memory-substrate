# Disposition of Sol's review of proposal 0.31

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.31. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_31_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, two possible SERIOUS CHALLENGES).

Sol confirms that SC-1 is closed by the write-ahead intent, with no D3 change needed, and that OD-9 stays withdrawn. The storage and accounting items of the 0.30 review are answered, and the host has the cgroup prerequisites.

## SC-2: a child using several allocations (accepted; 0.32 §B3.2)

A process belongs to one cgroup, so a per-allocation cgroup cannot contain a postmaster that uses both `instance` and `scratch:verify`. 0.32 replaces it with **one use cgroup per attempt and boot**:
- **Placement.** Every child the supervisor starts for an attempt is placed in that cgroup before `exec`: readers, decompressor, verification cluster, diagnostic and status tools, and the source postmaster.
- **Identity.** The cgroup's identity (name, the inode recorded at creation, the boot identifier and the attempt) is bound in the supervisor's records. A missing or unverified cgroup holds.
- **Last use.** Last use of **any** allocation the attempt can reach is the attempt cgroup's `populated 0`, read under the exclusive use lock of every allocation in the attempt's verified set. The scan then allows only the enumerated cleanup descriptors, and only then come the mutation, sync and readback.
  - The supervisor's cleanup descriptors are the held pins of the allocation roots it is cleaning.
  - The owner tool checks the same cgroup, and scans the service account's processes (the only non-root UID that uses the allocations).
- **Children of other attempts.** Children of other attempts or boots are in other cgroups. Each of those must also show `populated 0` before an allocation they could reach is mutated or closed.
- **Paths from configuration.** The socket, log and scratch paths a child's configuration names are verified against their held pins before launch and again after launch (the child's working directory and open files against the pins). A mismatch stops the child before anything relies on it.
- **Witnesses.** A surviving descendant that opens its second allocation after the scan, in both owner-close and supervisor-re-entry orders.

## SC-3: owner effects under an unknown first-write observation (accepted; model round 11d)

The unknown-observation hold sits in `_loss_or_restore`, before command dispatch and before reconcile's policy and boot branches. So it blocks owner effects that need no proof about target writes, such as projecting a supervisor-first policy incident and enrolled boot reconciliation. Round 11d will:
- keep the hold only on decisions that depend on absence;
- let the owner operations and reconcile branches that need no target-write proof proceed while the migration fence stays closed;
- list each with its justification, and test them.

B-0c and dependent coding stay held until the real producer binds the attempt, pinned target, write boundary and observation lifetime across interrupted writes. An unchanged registry is never positive absence.

## Other items (accepted; 0.32 text)

| Item | 0.32 |
|---|---|
| File and parent-directory sync of the intent before the ledger append | §B6.3, explicit |
| §B9.7 restart window | It starts at the durable START intent |
| §B7.4 two instructions | One ordered rule replaces the revision 4 lead sentence: verified usable mapping, identified incomplete or stray mapping, verified absence, ambiguous identity; same-boot `abandoned-open`, earlier-boot `restart` |
| Host test digest | `tests/test_gateb_host.py` bound at its current digest, with the historical one marked |
| Round naming | Round 11d (final model) named consistently in purpose, status and OD-8 |
| §B6.3 schedule reference | Round 11d evidence and its bounds replace round 9 |
