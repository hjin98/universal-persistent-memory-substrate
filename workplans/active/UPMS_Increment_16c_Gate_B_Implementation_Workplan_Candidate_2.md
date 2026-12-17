---
kind: implementation-workplan
workplan_id: upms-16c-gate-b-2
protocol_version: 7.2.1
status: proposed
---

# UPMS increment 16c, Gate B (durable encrypted custody): D3 → D4 implementation workplan, candidate 2

17 December 2026 · Claude (Anthropic, AI, Opus 5.5) · **Proposed, pending cross-family review.**

This workplan assigns implementation work. It does not accept any implementation, qualify a profile or admit a deployment, and it changes no D1, D2, D3 or D4 meaning. It replaces candidate 1 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_1.md`, SHA-256 `91a38b9a485dc3fcb061dfcb58facf12344746fbce2a2ed1385290b35cf81395`). Sol's review of candidate 1 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_1_Sol_Review.md`) found it NO-PASS.

## Change map from candidate 1

| Sol finding | Candidate 2 answer |
|---|---|
| SC-1: revision 7 of the owner tool cannot produce the owner records that enrollment, re-registration, disposition and close/reopen need. The parser rejects enrollment rows. The readiness context couples the lock to readiness. | New stage **B-0** freezes an owner-side producer contract before any adapter code. For each owner record it names the writer command, unprivileged reader, lock and loss detector, and maps each to the model's owner operations. The owner-side implementation (tool revision 8 and the parser) is an explicit deliverable (O0b). Lock holding is separated from readiness proof (§3 item 7). A gap that changes a modelled transition, observation or authority stops for a D4/model round. |
| SC-2: "exactly one write" does not fit round 9. The policy-sample interface is missing. `initial_owner_selected_state` used for restart would manufacture facts. | §3 item 2 and O1: a per-operation contract table, frozen in B-0, giving actor, preconditions, store or host effect, transient receipt, external dependency, refusal and the producer of each observation. Fresh `apply` comes before every mutation, and what happened is observed independently. `sample_supervisor_policy_violation` is named. Restart state is built from actual stores only. Negative controls are listed. |
| SC-3: `may_serve` in front of supervised commands strands a settled `prepared` attempt; other ordinary owners are exposed. | §3 item 1 and O9: an entry-point matrix, frozen in B-0, separating ordinary admission, supervised transitions and inherited rules. It covers worker, restore, backup, service-worker entry and the copy, deletion and key owners, each exercised at its real entry. |
| SC-4: OD-5 is guarded at the wrong boundary. | §3 item 9 and O11: the guard sits at physical removal of sealed, `.partial` and working copies, over a protected inventory. Scratch cleanup is confined to the exact bound generation. Tests show no downstream disposition, seal, release or credential. Later modelled phases are fixture-only. |
| SC-5: OD-7 can confer authority the owner withheld. | O3: both routes, full capture equality, fresh preflight, pinning and fresh syncs. Then each independent proof is removed one at a time with its hold required. The OD-6 residual is kept explicit, and §B9.1 and §B9.7 are kept as live obligations. |
| Other high findings (tail and serials; consumers and device change; sinks and handshakes; capacity; retirement prefixes and readiness-absent projection; 0.15 row at the wrong boundary) | O2, O4, O5, O6, O7, O8, O10 rewritten with the named cases. The clause-to-witness table becomes a B-0 deliverable and the input to staging. Test cleanup uses exact run-owned paths. |
| Answers on minimality and owner dependencies | §3 rewritten. The owner dependencies of each stage are listed in §8. |

## Background and terminology

- **Gate B** is the second of four gates for increment 16c, covering durable encrypted custody. Gate A (profile and source cut) and Gate C (migrations, exchange and publication) are separate.
- **Supervisor**: the unprivileged UPMS process that owns attempt decisions.
- **Owner tool**: `ops-draft/upms-luks.sh`, run by the owner as root from a root-owned copy. It owns the LUKS containers, the manifest, the lifecycle lock and the readiness marker. Revision 7 is bound by 0.28 as operational, not authority.
- **Allocation roles**: `live`, `stage` and `custody` on `instance`; `scratch:verify`, `scratch:decompress` and `scratch:diag` on their own `plain-ephemeral` mappings.
- **`aid-1`**: durable allocation identity, made of the filesystem UUID, protection identity, inode number, exact nonce bytes and the required ext4 inode generation.
- **Protocol model**: `src/upms/gateb_protocol.py`, normative for 0.28 §B6.3. Its entry points are `begin`, `reconcile`, `may_serve` and `apply`, plus `sample_supervisor_policy_violation`. Owner-actor operations are those in `_OWNER_OPERATIONS`.
- **Adapter**: new supervisor code that obtains observations from named producers, calls the model, validates by `apply`, performs the supervisor's effect and then observes the result independently.
- **Producer**: the named source of one observation or attestation: a supervisor measurement, an owner-tool record, a host check, or Gate C. Each is typed by origin and scope.
- **Witness**: a test or run that discriminates a 0.28 requirement at its real owner boundary.

## 1. Outcome and authority

- **Protected outcome.** An enrolled archives-only instance never loses custody of live data, image, copies or keys across crashes, restarts, operator error and sync faults. Each such event ends in refusal, a held fence or a defined continuation, never a release on stale facts (0.28 §B0.2).
- **Governing authority.**
  - D3 0.3 with N3-01/N3-02.
  - D4 0.77 (D-208).
  - D4 0.15 M2–M4/M7 and its Gate B row.
  - **0.28, ratified 17 December 2026 (OD-3)**: `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md`, binding 0.28 `25520f52…`, model `73ba11a5…`, its tests, table and evidence.
  - Owner decisions: LUKS files, swap off, option A, OD-4, OD-6, OD-7 (both routes).
- **Profile.** The owner-selected profile. `initial_owner_selected_state` constructs only the **initial**, independently provisioned observation (unenrolled instance, empty ledger slot). It is never used to reconstruct a restarted state.
- **Non-goals.**
  - Gate C: exchange, publication, credentials, real selection and the accounting mirror.
  - Physical removal of recovery bytes after selection (OD-5 pending).
  - Clearance of any terminal or evidence-loss hold (§B9.3).
  - Teardown of an enrolled setup (§B9.4).
  - Re-enrollment after de-enrollment.
  - Container replacement after a recorded restore (§B0.5).
  - Admission of a plaintext instance. Plaintext copies inside the admitted LUKS envelope (N3-01) are in scope.
  - Production admission.
- **Upstream exclusion.** No scientific result or numerical method is produced. Any need to change the model, a record, a transition, an observation or an authority is a reopen trigger (§9).

## 1a. Scientific inspectability

None material: Gate B produces no scientific results. Its realized records are custody evidence: ledger, manifest, requests and witness logs. They are retained under §5 for reviewers and the owner. No product inspectability surface is added.

## 2. Importance and attention allocation

### Highest-value outcomes
- Real producers, not fixtures, supply every observation the model consumes.
- Every supervisor mutation is preceded by fresh `apply` validation and followed by independent observation.
- Every entry point routes by the frozen matrix.
- Recovery bytes are protected at the physical boundary.

### Mandatory acceptance floors
- Model and model tests unchanged by hash.
- No public enabling path, configuration bypass or enabling double in an entry point.
- Legacy refusals intact.
- Every row of the clause-to-witness table executed or carried as a named blocker. Gate B closure requires every row; a blocked row may support only a scoped checkpoint.

### Critical uncertainties
- Whether the owner records the model needs can be produced by an owner tool without changing the model (B-0).
- Physical durability of directory entries.
- Real-topology §B2.2 chain and generation.
- Post-`exec` dump suppression.
- Capacity at real writers.

### Rigor plan
- **DEEP:** B-0 contracts; adapter validation and observation; ledger tail and serials; entry-point routing; OD-5 and OD-7 boundaries; owner-side producers.
- **STANDARD:** `aid-1` consumers; capacity; retirement prefixes; sinks.
- **LIGHT:** evidence formatting.
- **DEFER:** Gate C, OD-5 effects, §B9.2–§B9.5 resolution.

### Stop triggers
- B-0 finds an owner record, observation or transition the model or 0.28 does not define.
- A model behaviour cannot be realized on a real host.
- A witness needs a privileged step outside the owner tool.
- A finding that the model is wrong.

Each stops work and returns to me for routing (D4 proposal, model round, or D3 SERIOUS CHALLENGE). None is worked around.

## 3. Cycle decisions and delegated D4 space

### Frozen for this cycle
1. **Actor and store ownership, and admission routing.**
   - The adapter is the only supervisor caller of the model.
   - The owner tool is the only writer of owner records and the only caller of owner operations.
   - Neither writes the other's stores.
   - Every UPMS entry point is classified in the B-0 entry-point matrix:
     - **ordinary admission**, gated by `may_serve`;
     - **supervised transition**, gated by `begin` for the explicit action with its own authorization, so a settled `prepared` attempt admits its supervised commands while ordinary entry refuses;
     - **inherited rule outside the profile**, which keeps its existing refusal.
   - Copy, deletion and key owners consult the ledger-derived custody view and keep present or uncertain obligations. They never infer absence from missing local projections.
2. **Per-operation contract.** For every model operation the adapter or owner tool can receive (`Action`, reconcile operations, owner operations, `sample_supervisor_policy_violation`), B-0 records:
   - actor;
   - preconditions;
   - store or host effect, which may be none (for example `ADMIT`), a supervisor store write, a descriptor-scoped transient receipt, or an owner effect the supervisor only observes;
   - external dependency;
   - refusal;
   - producer and scope of every observation and attestation it consumes.

   An operation outside the table refuses.
3. **Validate, act, observe.**
   - Before each supervisor mutation the adapter calls `apply` on a fresh observation, under the lock mode the model requires.
   - After the mutation it rebuilds the observation from the actual stores and producers.
   - `Step.after` may be compared but never becomes state.
   - Restart state is built only from actual stores.
4. **Durable ordering and tail.**
   - M3.1 publication: reserved same-directory temporary, file sync, atomic rename, directory sync.
   - The expected tail and the generation and restore serials come from a source outside the ledger's own surviving rows and outside `instance`, named in B-0 from the model's records.
   - The tail is never derived from what survives.
   - Appends are a serialized compare-and-append under the attempt locks.
   - A sync or rename failure keeps the fence and is reported.
5. **Codec.** The model's `gateb-record-4` record codec is the only encoding of model records.
6. **`aid-1` and descriptor continuity.**
   - Allocation roots are opened `O_DIRECTORY | O_NOFOLLOW` and held.
   - Capture, nonce I/O and every identity read are descriptor-relative.
   - The generation is read on the held descriptor.
   - An OD-7 reacquired descriptor is pinned from the equality check through the intent append and the nonce syncs.
   - Device numbers are session observations only.
   - Signed historical observations are preserved as data.
7. **Lock versus readiness.**
   - Holding the shared lifecycle lock and proving readiness are separate steps.
   - Without readiness, under the shared lock with a clean policy sample and a verified matching active enrollment line, the adapter may write only the §B3.3 safety record and the §B7.2 exact owner-disposition projection.
   - Neither write grants readiness.
   - `gateb_host.lifecycle_readiness` is split accordingly (O0b).
8. **Secrets.**
   - Before the recovery key is accepted and before any spawn: `RLIMIT_CORE` 0/0, `PR_SET_DUMPABLE` 0, and a sampled regular-file `core_pattern`.
   - Children rely on the inherited zero limit, because `exec` resets dumpability.
   - The key stays in process memory and is scrubbed on success and on failure.
9. **Recovery bytes (OD-5).**
   - The guard is at physical removal. No code path removes the sealed image, its `.partial` publication name or its working copy after settled selection, or at any point where they may be the only recoverable copy.
   - A protected inventory binds those paths and inodes.
   - The model's image-disposition, terminal-seal and release effects, and any dependent credential publication, are not executed while recovery bytes are present or uncertain. Phases after them are fixture-only.
   - Scratch cleanup is admitted only for the exact bound scratch generation, after children are reaped, with parent syncs, and with a scope proof that it does not touch the inventory.
10. **OD-7 boundary.** Registration continuity confers no proof of original admissibility, no-write, displaced-copy custody or release. The adapter never derives `Check.ABANDON` or any other proof from registration.

### Delegated
- Module split and internal APIs.
- Ledger file layout: one framed file, or one file per record.
- The atomic-publication mechanism where 0.28 permits a choice, keeping M3.1's sequence for the records it governs.
- Retry loops that stay before an unknown outcome.
- Test harness and fault-injection seams.

The proof and witness requirements for each delegated mechanism stay frozen.

### Simplification target
- Replace the durable device-number comparisons in `upgrade.py` (`Server.cluster_identity`, `checked_intent`) and `upgrade_custody.parent_identity` with `aid-1`, keeping the legacy refusal.
- Remove the path-based open of the custody parent.
- Add no second custody state machine beside the model.

## 4. Material implementation obligations

Each obligation names its real boundary. Doubles are allowed only below the host boundary in tests, are labelled as doubles in the evidence, and are always paired with a live witness in stage L.

- **O0a: Contracts (B-0), the deliverable before code.** Four documents:
  1. The per-operation contract table (§3 item 2).
  2. The owner-side producer contract. For each owner record (enrollment authorization and activation, terminal enrollment, re-registration authorization, exact disposition of unavailable or unbound scratch, close intent and result, request completion, restart and abandoned-open retirements, restore event and serial, policy incident, taint and guard), it names the writer command, record format, unprivileged reader, lock, loss detector and the model operation it realizes.
  3. The entry-point matrix (§3 item 1).
  4. The clause-to-witness table. Every 0.28 witness and the 0.15 Gate B row get a positive or negative oracle, the actor and producer exercised, and a stage or a named blocker.

  It also reconciles the policy-witness handoff: revision 7 consumes a three-field owner-first witness, while the model's supervisor-first row has a fourth origin field. Any mismatch with the model or 0.28 stops the work for routing.
- **O0b: Owner-side producers.**
  - Owner tool revision 8 implements the producer contract.
  - `gateb_host` parses every owner record it names (including enrollment rows) and splits lock from readiness.
  - The owner tool has an authorized close-and-reopen procedure that demonstrably changes device numbers.
  - Codex writes it; Claude reviews it; the owner installs it with `setup --expect-sha256`.
  - Its unprivileged tests use the tool's existing test mode; no agent runs it as root.
- **O1: Adapter.**
  - Acceptance:
    - each operation is executed through the contract table;
    - a test asserts the table is total over `Action`, reconcile operations and owner operations;
    - restart observations are rebuilt from stores in a fresh process.
  - Negative controls:
    - a stale plan applied after a state change;
    - a lifecycle lock released and reacquired between planning and application;
    - a policy change between planning and application;
    - wrong actor;
    - wrong scope of an attestation;
    - a forged or out-of-scope proof;
    - loss of descriptor sync receipts.

    Each must refuse at `apply` or at observation.
  - The first supervisor-sampled violation goes through `sample_supervisor_policy_violation` and then `reconcile`.
- **O2: Ledger, tail and serials.**
  - Faults on both sides of each publication and each parent sync.
  - A shorter valid chain, a lost restore body under a surviving serial, and a lost generation are each detected as evidence loss, not accepted.
  - Named cases:
    - both F15-01 placements, with their different outcomes;
    - interrupted rescission after its append;
    - each single-record loss;
    - same-attempt replay;
    - every release-fence combination;
    - a matching-local-record restore with the ledger ahead.
  - The oracle is observed restart state.
  - Directory-entry durability is tested with a crash-simulation seam that discards unsynced renames and creates, not only with process kills. It is confirmed by the live restart in stage L.
  - Lost-body and rollback fixtures are kept distinct from the live OD-4 recording, which withdraws readiness and replaces nothing.
- **O3: Nonce protocol and OD-7.**
  - First intent, OD-7 first intent and OD-7 renewed intent, on the prepared route **and** the owner-authorized re-registration route, each with:
    - full capture equality;
    - fresh preflight at planning and application;
    - pinning through the append;
    - fresh file and directory syncs.
  - All §B1.4 nonce witnesses in both registration states.
  - Downstream negatives: after an OD-7 continuation onto a replacement with equal captured fields and empty paths, remove independent original admissibility, no-write proof, displaced-copy proof and release proof one at a time; each removal must hold.
  - The OD-6 alias residual is stated in the evidence.
  - The §B9.7 restart between `migration_started` and the first write is its own terminal case after scratch disposition.
  - §B9.1's live original-admissibility and displaced-copy obligations are carried to stage L.
- **O4: `aid-1` in consumers.**
  - Every consumer is tested on the same surviving allocation after a **measured** device-number change: `cluster_identity`, the custody parent (opened by descriptor), enrollment, verifier exact-record comparison and `checked_intent`.
  - Each holds on a changed inode, nonce or generation.
  - Cases:
    - rename within a filesystem;
    - rename across filesystems;
    - wrong-slot placement;
    - cross-filesystem copy;
    - new scratch generation;
    - equal-witness recreation.
  - Legacy entry points refuse.
  - Signed historical observations are preserved.
  - Same-session pin checks are enforced.
- **O5: Protection chain.**
  - Real topology, with stale and wrong-chain controls.
  - The descriptor UUID via `EXT4_IOC_GETFSUUID`, owner-measured `metadata_csum` and the inode generation are qualified on the exact device before admission.
- **O6: Secrets, sinks and policy.**
  - The existing launch path is changed so that no child output goes to `pg.log` outside scratch, and inherited descriptors are closed except pipes.
  - Verification destinations (scratch, key store, payload store) are bound to the attempt's scratch generation, not accepted from callers.
  - Witnesses:
    - a forced PostgreSQL sort spill;
    - an actual failing `pg_restore`;
    - placement of the whole verification cluster and its stores in `scratch:verify`;
    - private key input, and scrub on success and on failure;
    - post-`exec` core-limit audit of real children;
    - regular-file `core_pattern` sampled.
  - The supervisor-first and owner-first handshakes are tested separately, including a crash before the supervisor's record.
  - OD-2 continuity is an owner qualification from before the first generation opens.
- **O7: Capacity.**
  - Measure and bind:
    - independent byte and object-count admission bounds;
    - per-allocation block and inode peaks;
    - failure and retained-copy amplification;
    - preallocation and ext4 overhead;
    - reserve for the remaining ledger records and publication temporaries.
  - Recheck before each allocation and write phase.
  - At `pg_restore`, stage build and image seal, distinguish real block exhaustion, real inode exhaustion and an injected writer fault.
  - An oversized object count is refused at admission.
  - Unrelated copies are verified intact after each refusal.
- **O8: Scratch retirement.**
  - Every prefix is explicit and kill-tested, with retries by request identifier:
    1. measured removal;
    2. its ledger fact;
    3. retirement authorization;
    4. request publication;
    5. owner close intent and close (owner tool);
    6. completion;
    7. acknowledgement with successor adoption;
    8. request deletion.
  - Request deletion is also admitted after an exact projected owner disposition.
  - Cases:
    - overlapping owner operations;
    - wrong, successor and unknown requests;
    - an absent mapping with no fresh close attribution (not a completion);
    - reboot before adoption;
    - `mapping-unavailable`.
- **O9: Enrollment, discovery, readiness and entry routing.**
  - Every entry in the matrix is exercised at its real entry: daemon startup, worker launch, restore, backup, service-worker entry, the upgrade command's supervised transitions, and the copy, deletion and key owners.
  - Conditions:
    - ledger-only custody;
    - stale or missing local projections;
    - a changed allocation;
    - a positive supervised action in a settled `prepared` attempt while every ordinary path refuses.
  - Discovery is from the manifest by stable identity.
  - First enrollment needs owner authorization and an empty slot.
  - The readiness-absent projection is tested with and without a prior reboot, with negatives for unclean policy, a missing or inactive enrollment line, and wrong scope. A check confirms the append grants no readiness.
  - Missed, late, partial and wrong mounts are tested through real ordinary entry.
- **O10: The 0.15 Gate B row through the adapter.**
  - Fresh-process restart through the adapter, using the **durably bound** signer, recipient, cut and admitted seal.
  - Controls:
    - credential and key-scope exclusion;
    - ciphertext corruption, and manifest corruption separately;
    - a second valid image for the same attempt;
    - key rotation through the actual owner path while fenced;
    - partial-stage copy visibility to its real owners;
    - file and parent sync faults;
    - enrollment reused, rolled back and missing as distinct cases;
    - an unknown allocation.
  - Component tests that call the verifier directly do not count.
- **O11: Recovery-byte guard (OD-5).** With recovery bytes present or uncertain and OD-5 pending:
  - cleanup preserves the sealed, `.partial` and working copies and their inventory at each crash prefix of the sealer;
  - no image disposition, terminal seal, release or dependent credential publication follows;
  - scratch cleanup outside the bound generation refuses.

## 5. Evidence and dependencies

- **Evidence records.**
  - Each stage writes one evidence record in `workplans/active/` (Codex). It binds by SHA-256 the changed sources and tests, the model and its tests, command lines and log digests.
  - Logs go in `.dev/logs/`.
  - Machine paths are written relative to `R` or redacted.
  - Every double used is labelled, together with the live witness that replaces it.
- **Runs.**
  - `python -m tests <modules>` under the pinned Python 3.12.16 / PostgreSQL 16.15.
  - Each run creates and cleans only its own exact paths, recorded in its log. There is no wildcard cleanup.
  - Check load before heavy runs, and use `nice`.
- **Applicability.** Evidence binds the exact candidate commit. A rerun after a change is a new realization. Round 9 model evidence stays admissible only while the model and test hashes are unchanged. Model evidence is bounded path existence: it does not establish producer provenance, physical durability or live custody.
- **Independent routes.**
  - A cross-family Claude code review of each stage.
  - My own re-run.
  - Stage L live witnesses for every row that used a double.

## 6. Affected surface and acceptance

- **Affected surface.**
  - Entry points: `src/upms/upgrade*.py`, `worker.py`, `restore*.py`, `backup*.py`, `daemon.py`, and the copy, deletion and key owners named in the matrix.
  - `gateb_host.py` and the owner tool.
  - New adapter and ledger modules.
  - Tests: the 16c harnesses, plus `tests.test_gateb_protocol` (must be unchanged and green) and `tests.test_gateb_host`.
- **Per stage:** focused tests, stage-local affected regression, the evidence record and cross-family review.
- **Final:**
  - re-derive the surface from the assembled candidate;
  - run the complete affected regression (daemon, worker, upgrade, ordinary archive, physical, distinct and scratch restore, key, copy, purge and release);
  - reconcile 0.28 against the clause-to-witness table.
- **Production qualification:** deferred.

## 7. Authority, documentation and history impact

- **D4:** none unless B-0 finds a gap, which then goes to a D4 proposal.
- **Model:** unchanged unless B-0 or a later stage finds it unrealizable. That triggers a model round, cross-family review and the owner's ratification again.
- **D3:** none. §B9 items stay with D3 and Gate C.
- **D1/D2:** none.
- **Owner runbook:** written in `ops-draft/` with O0b, listing each owner command the live witnesses need, separated from supervisor commands, and reviewed with the stage.
- **Semantic evolution:** an entry only if a contract changes.

## 8. Stages

Codex (GPT-6.2 Sol) implements in `W` on `upms-increment-16c-merged` and stops after each stage for cross-family Claude review and my re-run. The owner is asked only for owner operations and decisions.

| Stage | Content | Owner dependency |
|---|---|---|
| B-0 | O0a contracts (four documents, as text). Reviewed before B-1. | None to write it. A gap found goes to routing. |
| B-0b | O0b: owner tool revision 8, parser and lock/readiness split, owner runbook, unprivileged tool tests | The owner installs revision 8 when stage L begins. |
| B-1 | O1, O2 on fixtures and the crash-simulation seam | None. The claims are bounded to fixtures. |
| B-2 | O3 and O4 logic; O11 | None. The claims are bounded to fixtures. |
| B-3 | O6 and O7 logic | None. The claims are bounded. Real sinks and capacity are in stage L. |
| B-4 | O8 and O9 against revision 8's test-mode records | None to write it. Real enrollment, restart and disposition close only in stage L. |
| B-5 | O10 on the disposable fixture through the adapter | The real signer and owner kit with the owner's unlock, for the rows that need them. |
| L | Live witnesses for every table row that used a double, including §B1.7, §B2, §B3.4, §B4.6, §B5.5, §B6.7, §B7.3 and §B9.1. Agents run only unprivileged supervisor commands; each privileged step is an owner command from the runbook. | OD-2 decided; swap off; revision 8 `setup`; the owner's enrollment authorization, unlocks, close/reopen, restore recording and dispositions. The one real host restart needs a separate operational authorization. |

B-0 can start now. B-1 to B-5 can follow without privilege, with their claims bounded to fixtures. Gate B closes only after L.

## 9. Reopen and Challenge triggers

- B-0 or a later stage finds the model unrealizable as bound: an effect without a writer, an observation without a producer, or a host fact not represented. This goes to a model round.
- A 0.28 clause or owner record is ambiguous or missing. This goes to a D4 proposal.
- A witness shows a §B0 trust assumption failing. This goes to D3 as a SERIOUS CHALLENGE.
- OD-5 is decided as one record. The model and O11 are redone.
- OD-2 is not adopted. O6 continuity and stage L stay blocked.

## Questions for the reviewer

1. Does candidate 2 close each finding of the candidate 1 review, and does it contradict, narrow or widen 0.28, the model, D3 0.3 or the owner decisions anywhere?
2. Is B-0's scope sufficient to surface every owner-producer and model-realizability gap before adapter code is written?
3. Is any green-but-wrong route still open in O0–O11?
4. Is any owner-only or privileged action assigned to an agent, or any owner dependency missing from §8?
