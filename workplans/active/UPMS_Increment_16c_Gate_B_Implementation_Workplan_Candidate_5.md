# UPMS increment 16c, Gate B: implementation workplan, candidate 5

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5) · D3→D4 workplan proposal · SSDP 7.2.1 · **Candidate for cross-family review (GPT-6.2 Sol).** It binds the ratified Gate B basis: 0.28 (OD-3) as amended by 0.42 (OD-8, ratified 18 December 2026), with the round 11i model. Claude cannot accept this workplan. It binds after Sol's review is dispositioned; this is a workplan, not D4 authority, so it needs no owner ratification unless it changes an owner-held item.

## Why this candidate

Candidate 4 was B-0 only (contracts) and is complete:
- Its deliverables, their Claude review and the disposition found the ratified model realizable.
- The real gaps it found went to model rounds 10 to 11i and to amendments 0.29 to 0.42.

This candidate plans the implementation itself. For each stage it states what is built, who builds and reviews it, how it exits, and what stays held for the owner.

## Change map from candidate 4

| Candidate 4 item | Candidate 5 |
|---|---|
| B-0 contracts | Done. One text stage remains, B-0c: the D1 corrections and the producer contracts. |
| R4: expected tail and serials from a source outside the ledger | Replaced. The ledger is one atomic document with its tail. A lone rollback of it is classified by the round 11i model through peers and traces (0.42 §B6.2). Generation and restore serials stay with the owner tool. |
| R6: protected inventory | Bound to 0.42 §B3.5 with its measured-presence producer. |
| D6: §B3.2-compatible mechanism | Split by OD-10. The requirements and bound design choices are frozen (R8). The rest of the mechanism is designed in stage B-0d, and the B-0d gate refuses every dependent effect until it is ratified. |
| Owner tool boot close (revision 7) | Legacy under 0.42 §B4.7. Revision 8's boot entry never closes an earlier-boot mapping (R11). |
| §5 routing of gaps | Kept: a gap found while coding goes to its owning domain and is never patched around. |
| Clearance table | Replaced by the per-stage entry conditions below. |

## 1. Authority, scope and non-goals

**Authority.**
- 0.28, ratified 17 December 2026 (OD-3), as amended by 0.42, ratified 18 December 2026 (OD-8):
  - proposal SHA-256 `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86`;
  - record `UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md`.
- The round 11i protocol model, normative for §B6.3:
  - `src/upms/gateb_protocol.py` · `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2`;
  - tests `tests/test_gateb_protocol.py` · `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`.
- D3 0.3 with N3-01/N3-02; D4 0.77; D4 0.15 M2–M4/M7 and its Gate B row.
- Owner decisions OD-4, OD-6, OD-7 (both routes, and re-registration) and OD-10.

**Outcome claim.** Gate B's outcome is 0.28 §B0.2's, qualified by §B0.1's exclusions and the OD-6 and OD-7 residuals.

**Non-goals.**
- Gate C: exchange, publication and credentials.
- OD-5 effects: positive removal or disposition of recovery bytes.
- §B9 clearances.
- Enrolled teardown.
- Deployment.
- Before B-0d is ratified: every effect behind the B-0d gate (R8).

## 2. Frozen rules

R1–R3, R5 and R7 carry over from candidate 4 unchanged:
- **R1:** ownership and routing.
- **R2:** fresh authority before each effect, the three ordering classes, and rebuilt observations.
- **R3:** the policy witness and the disposition projection orders.
- **R5:** identity.
- **R7:** the OD-7 boundary.

Changed or new rules:

- **R4 Durability (0.42 §B6.2).**
  - The ledger and policy chains are one document, replaced only as a whole by the M3.1 sequence, as a serialized compare-and-append under the attempt locks.
  - A sync or rename failure keeps the fence.
  - The owner tool keeps the generation and restore serials, independently of the event bodies.
  - No component re-derives a rollback classification; it calls the model.

- **R6 Recovery bytes (0.42 §B3.5).**
  - Presence is measured, or positive absence shown, at the attempt-derived names under exclusion.
  - Discovery enumerates the allocations independently of the ledger.
  - Unreadable or ambiguous observations hold.
  - Nothing is removed from the inventory before OD-5.
  - `.partial` is removed only by the exact-alias rule.

- **R8 Children, containment and the B-0d gate (0.42 §B3.2, OD-10).**
  - **Frozen now:**
    - the six requirements (placement, nothing that outlives authority, exclusion, last use before a protected effect, owner close fails closed, path continuity);
    - the single definition of protected effects;
    - the bound design choices: the fixed cgroup v2 parent `upms-alloc` with one child cgroup per attempt and boot; the exact-parent `cgroup.events` `populated` observation, refusing on missing or ambiguous; `fchdir` from held pins.
  - **Delegated to B-0d:** the creation primitive, the lock kind and its coordinated change, drain or kill or refuse, the close deadline, helper fencing and attribution, and the B-0d starting obligations.
  - **The B-0d gate.** Until B-0d is ratified, the adapter, the supervisor and the owner tool refuse, before the first effect and at every enrolled entry point (including the installed boot entry), any transaction that would:
    - reach a protected effect on an enrolled allocation; or
    - launch an allocation-using child.

    The gate covers every step that leads there. The only allowed actions are the three §B3.2 lists:
    - never-enrolled teardown under §B7.5's positive proof;
    - recording a `restart` retirement on verified absence after a real reboot;
    - withdrawing readiness where §B0.5 requires it.
  - The gate is code that later stages build and test (B-0b, B-1). It is not a convention.

- **R9 Decisions and proofs (0.42 §B6.3).**
  - START and selection go through the model's write-ahead intent.
  - The first-write observation is tri-state, and an empty observation is passed only on positive absence.
  - **Recorded-proof rule.** Wherever a durable row records a proof digest, every later use requires that digest; presence alone never suffices.
  - **One unambiguous proof per check, origin and scope.** Conflicting digests hold or refuse whatever their order, and a recorded row whose scope fields differ refuses.
  - **Stale plans.** The adapter invalidates a plan whose proof became stale, withdrawn or ambiguous before the effect.
  - **Proof identity.** A proof that cannot be reproduced holds as `selection_revalidation_required`. This includes ordinary re-entry after a settled release; no path rebinds a proof identity.

- **R10 Safety of the real system.**
  - No stage runs `sudo`, `cryptsetup`, `losetup`, `mount`, `systemctl` or the owner tool against the real system.
  - Owner-tool tests run against fixture roots.
  - Only the owner runs privileged commands, at stage L.

- **R11 Boot and interrupted opens (0.42 §B4.4, §B4.7, §B7.4).**
  - `restart` means accounting after verified absence, never a close performed by boot.
  - Boot never closes an earlier-boot mapping. Revision 7's boot close and `test_boot_kill_and_resume_at_every_checkpoint` are legacy and are not carried into revision 8.
  - §B7.4 splits by boot first:
    - **Current boot:** a usable mapping rolls forward; an incomplete or stray one holds (`unpublished_mapping_unverified`); absence is recorded `abandoned-open`; ambiguity holds.
    - **Earlier boot:** absence is recorded `restart`; anything else holds.

## 3. Stages

Codex (GPT-6.2 Sol) implements every stage. Each stage then gets:
- a cross-family Claude review (a read-only subagent);
- Claude's own re-run of the affected suites;
- repair rounds until PASS.

A stage's exit is that PASS. Owner acceptance of the increment comes after stage L.

Stages run in order, with two exceptions:
- B-0b and B-1 may overlap, because their files are disjoint.
- B-0d may run alongside B-1 and B-2, because it touches the close path, the launcher and the lock helpers only.

| Stage | Builds | Main files | Exit evidence |
|---|---|---|---|
| **B-0c (text)** | (1) D1 revision: ABANDON needs reconcile PROCEED; the `record_owner_restore` readiness step comes from §B0.5; a per-operation lone-rollback column taken from the round 11i table. (2) Producer contracts: the first-write target observation (present, positively absent or unknown, including interrupted and ambiguous writes, bound to the pinned target and write boundary; an unknown observation after a WRITE record cannot reveal a write by another attempt); the recovery-copy presence observation with ledger-independent discovery; the write-ahead intent's publication in the authority document; attestation binding to attempt and cut for IMAGE, READER, WRITE, IMAGE_GONE, ACCOUNT, TERMINAL and the selections; canonical content identity of the result, exchange and retained-original digests across reboot, restart and reacquisition. | `workplans/active/` only | Sol writes; Claude reviews. **Coding of the first-write path and of every proof producer waits for this exit.** |
| **B-0b** | Owner tool revision 8 (successor of `ops-draft/upms-luks.sh`), all except the close parts. It installs the model hash-pinned and loads it under isolated Python. It plans and validates each owner operation with the model inside one exclusive acquisition. It adds PROJECT_POLICY, AUTHORIZE_REREGISTER, witness-digest receipts, completion and disposition back-checks, and generation and restore serials. Interrupted-open handling follows R11 with no close. The B-0d gate covers every entry, including the installed boot entry. Also the host reader's split of lock and readiness (`gateb_host.py`). | `ops-draft/`, `src/upms/gateb_host.py`, tests | Fixture-root tests of the plan, apply and observe order of every owner operation. A refusal for a missing or mismatched model. The D1 owner rows covered one-to-one. R11 tests: each §B7.4 branch for both boots, and no boot path that closes or removes. B-0d gate tests: each gated step refuses before its first effect at each entry point, and the three allowed actions proceed. |
| **B-0d (mechanism, OD-10)** | The mechanism for requirements 1–6 of 0.42 §B3.2, designed with its code: the placement call and descriptor ownership at birth; one lock protocol across revision 8, the supervisor, the host reader and the endpoint entry paths; the meaning of the owner-close deadline and §B7.2's successor bound; attribution of an interrupted close and fencing of privileged helpers; any physical close for §B7.4 or §B4.7 cases, with a model round if a transition is added; release of the actor's own mount-pinning descriptors before a non-lazy unmount; revision 8's close of a requested mapping. Ends in its own D4 amendment. | revision 8 close path, a launcher module, lock helpers, tests | Fault-injection tests of the 0.37-review witnesses, in both owner-close and successor-entry orders. Cross-family review against the code and tests, then owner ratification of the amendment. **B-3, scratch retirement in B-4, and lifting the B-0d gate wait for that ratification.** |
| **B-1** | Supervisor adapter, the only supervisor caller of `begin`, `reconcile`, `may_serve` and `apply`. It builds: the one-document ledger store with compare-and-append; the policy-witness writer; parsers for the owner's published records; first enrollment, prepared and later projections; the R9 proof checks and plan invalidation; and the adapter side of the B-0d gate. | new `src/upms/gateb_adapter.py` (name delegated), tests | D1's implementation coverage check: explicit, automatic and owner rows equal to the model's operation sets. Real-boundary checks that a stale plan cannot write through the adapter. A crash on each side of each durable append. Rollback of the document against the round 11i classification. Conflicting same-scope digests hold in either order. A substituted digest refuses at every recorded-proof use. A non-reproducible proof after a settled release holds ordinary entry. |
| **B-2** | `aid-1` consumers and nonce progression at the real callers. `rename_nonce` publishes the synchronized temporary. Partial-temporary cleanup is gated, so a partial nonce holds in the model's state until B-0d. Also: the recovery-copy inventory producer, the `.partial` alias rule, and the residue observation fed to the model. | `upgrade_custody.py`, `upgrade_image.py`, `upgrade_roles.py`, adapter | Rename, cross-filesystem and substitution negatives. Residue with and without authorization, and residue for an attempt the ledger does not know. The alias negative where the final name is a different object. A sync failure leaves a partial nonce that holds. |
| **B-3 (after B-0d)** | Secrets, sinks and launcher under the ratified B-0d mechanism: pinned launch, placement in the attempt cgroup, last-use proof before every protected effect, and capacity rechecks at the real writers. | `upgrade.py`, `upgrade_capture.py`, the B-0d launcher module | Child-inheritance negatives (no non-pipe descriptor). A wrong-directory race negative. A surviving descendant is contained and blocks last use. Concurrent owner close and supervisor re-entry. Byte and inode exhaustion. |
| **B-4** | Enrollment and entry routing of every real entry point in the B-0 D3 matrix through `may_serve` or `begin`, including the test-restore admission fix. Scratch retirement, the supervisor part (§B4.2), only after B-0d. Recording a `restart` retirement on verified absence is allowed before B-0d. | `daemon.py`, `worker.py`, `cli.py`, `restore_command.py`, backup, copy, deletion and key owners | Every D3-matrix entry refuses or admits as classified, with an enrolled-instance negative for each. Before B-0d: retirement start refuses before its first effect. After B-0d: the §B4.6 witnesses. |
| **B-5** | 0.15's Gate B row through the adapter, and the first-write observation producer (after B-0c). | `upgrade.py`, adapter | The row's witnesses in fixtures. ABANDON negative paths. **The positive live no-write ABANDON stays held** until the Gate A profile and its no-write proof producer exist. |
| **L (live)** | Witnesses on a disposable host, run by the owner with privileged commands, supported by scripts the agents prepare: installing revision 8 and enrolling; unlocks; sync and crash faults at owner-approved boundaries; a real restart with the device-number witness (§B7.3); the B-0d witnesses on the real host. | owner actions | Each D4 witness row is run or recorded as held, with the reason. Held rows: OD-5 rows, Gate C rows, enrolled teardown (§B9.4), and any row that needs an undecided OD-2. |

## 4. Owner dependencies

| Needed for | Owner item |
|---|---|
| Coding of B-0b, B-1, B-2, B-4 (routing and enrollment) and B-5 | OD-8, ratified 18 December 2026 (no longer pending). |
| B-3, scratch retirement in B-4, revision 8's close parts, and lifting the B-0d gate | Ratification of the B-0d amendment. |
| Stage L | OD-2: crash dumps (apport) and hibernation off, and the key-lifetime policy. Also: swap off; installing revision 8; the ledger slot; enrollment authorization; unlocks; restart authorization. |
| Removal and disposition rows | OD-5: the two-seal reading. |
| Positive no-write ABANDON | The Gate A profile and its proof producer. |

## 5. Routing of gaps found while coding

As in candidate 4 §5:
- A missing model operation, observation or host fact goes to a model round. A model change rebinds the model and needs cross-family review and owner ratification.
- A silent or loose D4 rule goes to a D4 amendment.
- A D3 tension goes to the owner.
- No stage patches around a gap, and no stage implements an effect behind the B-0d gate.

## 6. Estimated effort (planning aid, not a commitment)

| Stage | Rough effort |
|---|---|
| B-0c | about half a day |
| B-0b, B-1 | 2–3 days each, including review rounds |
| B-0d | 3–5 days, including fault-injection tests and the amendment's review |
| B-2 to B-5 | 1–2 days each |
| L | depends on the owner's availability: at least one session for installation and one for the restart |

## Questions for the reviewer

1. Is any obligation of 0.42 without a stage, or any stage without an exit witness?
2. Does any stage before B-0d's ratification reach an effect behind the B-0d gate, including through boot or interrupted-open recovery?
3. Are the B-0b/B-1 overlap and the B-0d/B-1/B-2 overlap safe, given their files?
4. Does any held item in stage L hide a dependency that should block an earlier stage?
