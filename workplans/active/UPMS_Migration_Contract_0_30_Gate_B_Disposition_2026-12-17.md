# Disposition of Sol's review of proposal 0.30

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.30. A proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_30_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, three possible SERIOUS CHALLENGES).

## 1. Irrevocability at an unwitnessed append (OD-9): withdrawn; fixed in the model, no D3 change

Sol's counterexample holds:
- START is synced to the ledger, then only the ledger is restored to the preceding document before any peer projection.
- Round 10b sees a crash before START, and with the independent proofs it can admit ABANDON.
- 0.15 M4/M7 requires proof that the attempt never durably entered `migration_started`.
- Ratified 0.28 fixes the choice at the first synced selection record.

OD-9 would have moved that boundary, which is D3's to decide. Instead of asking for a D3 decision, the contract keeps the ratified boundary and makes it rollback-surviving.

**Write-ahead intent (model round 11).** Before the START or a selection record is appended, the supervisor syncs an exact intent for it to a peer outside the ledger document. Then:
- **Intent present, record lost.** The intent fixes the decision. Reconciliation may only complete the same record. ABANDON as "never entered" is refused while any such intent survives.
- **Intent present, record never written.** A crash between the intent and the append looks the same, so it is treated the same: complete forward, or hold where completion is not provable.
- **Record present, intent lost.** A record without its intent is the existing peer-detected case.

This is stricter than D3 0.3 and 0.28, not different from them: a decision becomes fixed no later than its ledger record. OD-9 is withdrawn, and the R9 reporting rule is no longer needed for safety.

## 2. Last use after supervisor and wrapper death: containment by a delegated cgroup

Sol is right that locks and a scan cannot prove last use once both supervisor and wrapper are dead and a descendant survives. The host has cgroup v2 delegated to the service account (`user@<uid>.service`, with `memory`, `pids` and `cgroup.kill`). 0.31 §B3.2 will use it:
- **Use cgroup.** Every allocation-using child starts inside a per-allocation use cgroup in that delegated subtree, created before launch. A child cannot leave it by forking, and it outlives the supervisor and the wrapper.
- **Last use.** The proof of last use is the cgroup's `populated 0` (from `cgroup.events`), read under the exclusive use lock. That excludes new wrapped launches. The proof allows only the enumerated cleanup descriptors of the supervisor.
- **Owner side.** Revision 8 reads the same `populated 0` before closing a scratch generation, and may freeze or kill the cgroup first under its lifecycle lock.
- **Moving between cgroups.** A same-UID process could move itself out of the cgroup. That is deliberate behaviour by our own children, outside the fault model (§B0.1), and is stated as such.
- **What else 0.31 resolves:** the source postmaster's working directory, scratch `TMPDIR`, allocations reached through configuration paths, and the concurrent owner-close and supervisor re-entry witness with a surviving descendant.
- **Unverified host fact.** Whether unprivileged user namespaces are available was not checked (this check runs inside a sandbox). The cgroup route does not need them. Stage L verifies the delegation on the real host.

## 3. First write: positive absence, then the producer

Accepted. Under 0.31 an empty target-write observation is passed to the model only when the producer shows positive absence; otherwise the observation is unknown, and unknown holds. The producer contract (attempt, pinned target, write boundary, lifetime, interrupted and ambiguous outcomes) is B-0c work, and dependent coding stays held until it is reviewed. Gate A's separate proof of no write is kept.

## 4. Other items (accepted; 0.31 text or round 11)

| Item | Where it goes |
|---|---|
| Residue discovery independent of the rolled-back document, distinguishing verified absence from an unavailable allocation; alias unlink grants no exception to OD-5 | 0.31 §B3.5 |
| Receipt durable at or before each policy projection or guard clearance becomes visible | 0.31 §B6.2 |
| Both expected tails specified; serial observations and two-way completion and disposition checks | 0.31 §B6.2 |
| One precedence rule for interrupted open: verified usable mapping rolls forward; identified incomplete mapping is closed under exclusion before retirement; ambiguous identity holds | 0.31 §B7.4 |
| Change map distinguishes round 10 from 10b; the two open Low harness items carried | Round 11 harness and 0.31 change map |
| §B9.3 cites round 9 and 38 reasons; the catalog has 50 | 0.31 §B9.3, updated to round 11 |
| Clearance table supersedes the B-0 disposition's routing, with dependencies attached per effect | Implementation workplan candidate 5 |
