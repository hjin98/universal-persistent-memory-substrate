---
kind: implementation-workplan
workplan_id: upms-16c-gate-b-1
protocol_version: 7.2.1
status: proposed
---

# UPMS increment 16c, Gate B (durable encrypted custody): D3 → D4 implementation workplan, candidate 1

17 December 2026 · Claude (Anthropic, AI, Opus 5.5) · **Proposed, pending cross-family review.** This workplan assigns implementation work. It does not accept any implementation, qualify a profile or admit a deployment, and it changes no D1, D2, D3 or D4 meaning.

## Background and terminology

- **Gate B** is the second of four gates for increment 16c (the archives-only upgrade with an attempt recovery image). It covers durable encrypted custody: allocation identity, protection identity, encrypted scratch, scratch retirement, capacity, the enrollment ledger and restart. Gate A (profile and source cut) and Gate C (actual migrations, exchange and publication) are separate.
- **Supervisor**: the one unprivileged UPMS process that owns attempt decisions. **Owner tool**: `ops-draft/upms-luks.sh` revision 7, run by the owner as root from a root-owned copy; it owns the LUKS containers, the manifest, the lifecycle lock and the readiness marker.
- **Allocation roles**: `live`, `stage`, `custody` on the `instance` filesystem; `scratch:verify`, `scratch:decompress`, `scratch:diag`, each on its own `plain-ephemeral` mapping.
- **`aid-1`**: the durable allocation identity (filesystem UUID, protection identity, inode number, exact nonce bytes, required ext4 inode generation).
- **Protocol model**: `src/upms/gateb_protocol.py`, normative for §B6.3 of 0.28. Its entry points are `begin`, `reconcile`, `may_serve` and `apply`.
- **Adapter**: the new code that executes the model's planned effects against the real stores and feeds the model observations from named producers.
- **Witness**: a test or run that discriminates the required behaviour at the real owner boundary, as listed in 0.28.

## 1. Outcome and authority

- **Protected outcome.** An enrolled archives-only instance never loses custody of its live data, image, copies or keys across crashes, restarts, operator error and sync faults. Every such event ends in refusal, a held fence or a defined continuation, never a release on stale facts (0.28 §B0.2).
- **Governing authority.**
  - The D3 0.3 recovery-image supplement with N3-01/N3-02 (`UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md`).
  - D4 0.77 (D-208).
  - D4 0.15 M2–M4/M7 with its scoped PASS.
  - **Gate B allocations amendment 0.28, ratified 17 December 2026 (OD-3)**: `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md`, which binds 0.28 (`25520f52…`), the round 9 model (`73ba11a5…`) and its tests, table and evidence.
  - Owner decisions: LUKS files, swap off, option A, OD-4 `restore_via_tool`, OD-6, OD-7 (both routes).
- **Profile.** The owner-selected profile only, constructed through `initial_owner_selected_state`.
- **Non-goals.**
  - Gate C, which owns exchange, publication, credentials, selection on a real migration and the accounting mirror.
  - Any removal of the sealed image or its working copy (OD-5 pending).
  - A clearance of any terminal or evidence-loss hold (§B9.3).
  - Teardown of an enrolled setup (§B9.4).
  - Re-enrollment after de-enrollment.
  - Container replacement after a recorded restore (§B0.5).
  - A plaintext instance.
  - Any production admission.
- **Upstream exclusion.** The work produces no scientific results and no numerical method. D1 and D2 are untouched. Any need to change the model, a record, a transition or an authority is a reopen trigger (§9), not an implementation choice.

## 1a. Scientific inspectability

None material: Gate B produces no scientific results. Its realized records are custody evidence: ledger, manifest, requests, witness logs and evidence records. They are retained under §5 and read by reviewers and the owner. No product inspectability surface is added.

## 2. Importance and attention allocation

### Highest-value outcomes
- The adapter executes exactly the model's effects, with real-store observations and no re-derived decisions.
- The ledger and nonce paths are durable and crash-consistent.
- Ordinary entry refuses whenever the model says so.

### Mandatory acceptance floors
- Model and tests unchanged by hash.
- No public enabling path, configuration bypass or enabling test double in an entry point.
- The existing fail-closed refusal stays in force for legacy and ordinary upgrade entry.
- Every 0.28 witness is executed or carried as an explicitly blocked item with its owner.

### Critical uncertainties
- The real-topology §B2.2 chain, including `EXT4_IOC_GETFSUUID` and the inode generation via `FS_IOC_GETVERSION` on the descriptor.
- Crash consistency of ledger appends under injected sync failure.
- Descriptor pinning through each OD-7 append.
- Recovery-key absence from all written files.
- The capacity bounds at the real writers.

### Rigor plan
- **DEEP:** the adapter's effect mapping and re-read discipline; ledger durability; nonce registration; policy sampling and incident order; `may_serve` gating of every entry point.
- **STANDARD:** `aid-1` consumers; capacity rechecks; scratch retirement on the supervisor side; child sink confinement.
- **LIGHT:** evidence formatting and log redaction.
- **DEFER:** Gate C items, OD-5 effects, §B9 items.

### Stop triggers
- A model behaviour the adapter cannot realize on a real host.
- A store that cannot be observed by a named producer.
- A witness that needs a privileged operation not covered by the owner tool.
- Any finding that the model is wrong.

Each stops the stage and goes to me; none is worked around.

## 3. Cycle decisions and delegated D4 space

### Frozen for this cycle
1. **One decision owner.** The adapter is the only caller of `begin`, `reconcile`, `may_serve` and `apply`. Every upgrade entry point and ordinary startup goes through it for Gate B state. No other module decides custody, phase or release.
2. **Total effect mapping.** Each model operation that the adapter can receive maps to exactly one write in exactly one actor's store, or to a refusal. An unmapped operation refuses. The adapter performs no owner-tool action; owner-tool records are only observed.
3. **Observation, not prediction.** After each effect the adapter re-reads the stores and builds the next observation from them. `Step.after` may be compared as a check but is never used as the next state.
4. **Durability discipline (M3.1).** Each durable record is written as a reserved same-directory temporary, then file sync, atomic rename and directory sync. A sync or rename failure leaves the fence closed and is reported, never retried silently past an unknown outcome. Ledger appends carry the expected-tail witness.
5. **Ledger location and codec.** The ledger lives on the supervisor state filesystem named by the manifest's enrollment line, never inside `instance`, and uses the model's record codec (`gateb-record-4`) without a second encoding.
6. **Descriptors.** Allocation roots are opened `O_DIRECTORY | O_NOFOLLOW` and held. All nonce I/O is descriptor-relative. The generation is read on the held descriptor. A reacquired descriptor under OD-7 is pinned from the equality check through the intent append and the nonce syncs.
7. **Exclusion.** A shared `flock` on the owner's lifecycle lock is held from each readiness check through its use. Without readiness, only the §B3.3 safety record and the §B7.2 exact owner-disposition projection are written.
8. **Secrets.** Before accepting the recovery key or spawning any child, the supervisor sets `PR_SET_DUMPABLE` 0 and `RLIMIT_CORE` 0/0. The key is held only in process memory and scrubbed at session end.
9. **Image bytes.** The adapter maps every model effect that removes the sealed image or its working copy to a refusal until OD-5 is decided. Scratch path removal under §B4.2 does not remove the sealed image. The reviewer should try to falsify that claim.

### Delegated
Module split, internal APIs, data structures, the shape of the ledger file (one file with framed records, or one file per record), helper names, retry loops that stay before an unknown outcome, test harness structure, and the fake host-store layer used below the host boundary in tests.

### Simplification target
- Replace the ad hoc custody-parent and cluster identities in `upgrade.py` (`Server.cluster_identity`, `checked_intent`) and `upgrade_custody.parent_identity` with `aid-1` comparisons and session-only device observations, keeping the existing refusal for legacy records.
- Remove device numbers from every durable comparison.
- Add no second custody state machine beside the model.

## 4. Material implementation obligations

| # | Obligation (0.28 locus) | Acceptance evidence | Real boundary; allowed doubles | Shortcut that would look green |
|---|---|---|---|---|
| O1 | Adapter over the model (§B6.3) | Differential run: for every principal state and step of a sampled round 9 schedule, the adapter's re-read observation after executing the planned effect on the fake store equals the model's `after` projection. Every operation is in the mapping table, and a test asserts the table is total over `Action` and the reconcile operations. | Fake stores in temporary directories below the host boundary; real files, syncs and renames | Using `Step.after` as state; mapping only the operations the schedule reached |
| O2 | Ledger durability (§B6.2, M3.1) | Kill at every durable point (after temp write, after file sync, after rename, before directory sync), then restart. `reconcile` result equals the model's for the same prefix. Injected `fsync` or `rename` failure keeps the fence. A torn tail is evidence loss, not truncation. | Real filesystem; failure injection through a narrow I/O seam, test-only | Catching sync errors and continuing; truncating a bad tail |
| O3 | Nonce protocol (§B1.4) | Every nonce witness of §B1.4. OD-7 first and renewed intent on a reacquired descriptor, with the pin held through the append. A different or absent object within one session holds. Registered: missing, different or extra file is uncertainty, never replayed. | Real ext4 for the generation (live stage); a temporary-directory filesystem for logic, with the generation producer marked as a double | Reading the generation by path; reopening by path between check and append |
| O4 | `aid-1` in consumers (§B1.6) | Each consumer (`cluster_identity`, custody parent, enrollment, verifier exact-record comparison, `checked_intent`) compares `aid-1` fields. A remount with a changed device number passes; a changed inode, nonce or generation holds. Legacy entry points still refuse. Existing staged fixture records stay held. | Real consumers; fixture data | Keeping `st_dev` in a durable comparison |
| O5 | Protection chain (§B2.2) | `gateb_host` chain on the real topology, each step `UNKNOWN` → refuse. `EXT4_IOC_GETFSUUID` is qualified on the real device before admission. | Real sysfs, mountinfo and ioctl (live stage) | Accepting `/dev/disk/by-uuid` without its qualification |
| O6 | Secrets and sinks (§B3) | Dump controls in force before key acceptance and spawn, inherited by children. `TMPDIR`, working directory and spill confined to the class's scratch, and `gettempdir` checked. Policy sampled at each listed point. A supervisor-sampled violation is ledgered before any other action. Owner-first incidents produce `policy_taint_observed`. The recovery key is absent from every file written in a full capture and verification run. | Real child processes and PostgreSQL; policy producer reading real `/proc` and `/sys` | Testing only the launcher, not post-`exec` children |
| O7 | Capacity (§B5) | Blocks and inodes measured on fixtures. Bounds stated in the profile. Recheck before each allocation and write phase. Exhaustion at the real writers (`pg_restore`, stage build, image seal) refuses with unrelated copies preserved. Injected `ENOSPC` is reported as a write fault, distinct from a bound failure. | Real writers on small real filesystems (live stage, or loop-free size-limited test directories where the writer honours them) | Checking free space only once |
| O8 | Scratch retirement, supervisor side (§B4.2, §B4.4, §B4.7) | Measured removal, then a ledger record, then a durable request. The acknowledgement and successor adoption are one append, and the request is deleted only after it. After a restart the generation is held until the owner's disposition (`mapping-unavailable`). Kill after each step, with a retry by request identifier. | Owner tool for completion (live stage); its manifest records parsed by `gateb_host` | Treating an absent mapping as completion |
| O9 | Enrollment, discovery and restart (§B6.1, §B6.5, §B7.2) | Ledger discovered from the manifest by stable instance identity. Missing ledger or missing line is uncertainty. First enrollment needs owner authorization and an empty slot. Without readiness, only the two permitted writes are made. `may_serve` gates ordinary startup and every upgrade entry point. | Real daemon startup path and real upgrade command | Gating only the new command |
| O10 | 0.15 Gate B row (§B8) | Map the existing 16c evidence (image domain, purpose and cut, key non-persistence, corruption, second image, partial stage copies, sync faults, rotation blocked under the fence, recipient mismatch on restart, reused, rolled-back and missing enrollment, unknown allocation) to the new adapter. Rerun what the adapter changes and add the missing witnesses. | Real signer and owner kit on the disposable fixture | Citing pre-adapter evidence as current |

## 5. Evidence and dependencies

- Each stage writes one evidence record in `workplans/active/` (Codex), binding by SHA-256 the changed sources and tests, the model and its tests, the command lines and the log digests. Logs go in `.dev/logs/`. Machine paths are written relative to `R` or redacted.
- **Runs.**
  - Test modules run with `python -m tests <modules>` under the pinned Python 3.12.16 / PostgreSQL 16.15 environment.
  - After killed runs, clean `/tmp/upmspg*`.
  - Check load before heavy runs, and use `nice`.
- **Applicability.** Evidence binds the exact candidate commit. A rerun after a change is a new realization. Round 9 model evidence stays admissible only while the model and test hashes are unchanged.
- **Independent routes.**
  - Each stage gets a cross-family Claude code review.
  - My own re-run of the stage's tests.
  - The live witnesses are a second route for every logic test that used a host double.

## 6. Affected surface and acceptance

- **Affected surface.**
  - `src/upms/upgrade.py`, `upgrade_custody.py`, `upgrade_capture.py`, `upgrade_image.py`, `gateb_host.py` (consumers only).
  - New adapter and ledger modules, and the daemon startup path.
  - The upgrade CLI entry points and their refusal messages.
  - Tests: `tests.test_upgrade_image` and the 16c focused harnesses, `tests.test_gateb_protocol` and `tests.test_gateb_host`, which must stay green and unchanged.
- **Per stage:** focused tests, the stage-local affected regression, the evidence record, and then review.
- **Final:**
  - re-derive the affected surface from the assembled candidate;
  - run the complete affected regression, including daemon, worker, upgrade, ordinary archive, physical restore, key, copy, purge and release paths;
  - reconcile against 0.28 clause by clause, with a table mapping each 0.28 witness to its test or its blocked state.
- **Production qualification:** deferred. Gate B evidence qualifies nothing by itself.

## 7. Authority, documentation and history impact

- **D4:** none; 0.28 is implemented as ratified. A discovered contract gap goes to a new D4 proposal, not code.
- **D3:** none. The §B9 items stay with D3 and Gate C.
- **D1/D2:** none.
- **Operator documentation:** the owner-tool steps the live witnesses need are written as an owner runbook in `ops-draft/`, reviewed with the stage, with the owner's operations separated from the supervisor's.
- **Semantic evolution:** an entry only if the implementation forces a contract change.

## 8. Stages

Codex (GPT-6.2 Sol) implements each stage in `W` on branch `upms-increment-16c-merged`. After each stage it stops for review. Claude reviews the code (cross-family) and re-runs the tests. The owner is asked only for owner operations and decisions.

| Stage | Content | Needs from the owner |
|---|---|---|
| B-1 | O1 and O2: adapter core, ledger, effect mapping, crash and sync-fault injection on fake stores | — |
| B-2 | O3 (logic) and O4: nonce protocol on held descriptors; `aid-1` in all consumers; legacy refusal | — |
| B-3 | O6 and O7 (logic): secrets, sinks, policy sampler and incident order; capacity measurement and rechecks | — |
| B-4 | O8 and O9: scratch retirement on the supervisor side; enrollment, discovery, readiness and `may_serve` gating of every entry point | — |
| B-5 | O10: map and rerun the 0.15 Gate B row through the adapter | — |
| L | Live witnesses on the owner's LUKS setup: §B1.7, §B2 chain and ioctl qualification, §B3.4, §B4.6, §B5.5, §B6.7, §B7.3. Agents run only unprivileged supervisor commands; every privileged step is an owner-tool command the owner runs from the runbook. | OD-2 decided; swap off; owner-tool `setup`; the owner's runs of close, reopen and restore. The one real host restart needs a separate operational authorization. |

B-1 to B-5 need no privilege and can start now. L waits for the owner items.

## 9. Reopen and Challenge triggers

- The model cannot be realized as bound. Examples: an effect whose actor cannot write its store, an observation with no named producer, or a host fact the model does not represent. Route this to a model round (rebinding and cross-family review, then the owner's ratification again), not to an adapter workaround.
- A 0.28 clause is ambiguous for implementation. Route it to a D4 proposal.
- A witness shows a §B0 trust assumption failing, for example same-UID interference observed in practice. Route it to D3 as a SERIOUS CHALLENGE.
- OD-5 is decided as one record. The model changes, and the image-related mapping is redone.
- OD-2 is not adopted. The key-lifetime items in O6 and stage L stay blocked.

## Questions for the reviewer

1. Is the frozen set (§3) the minimum needed, and does anything in it contradict 0.28 or the model?
2. Is item 9 of §3 (image removal mapped to refusal; scratch removal allowed) faithful to OD-5 as recorded in 0.28?
3. Are O1–O10 and their acceptance evidence sufficient to discriminate each 0.28 witness, with no green-but-wrong route left open?
4. Is any owner-only or privileged action assigned to an agent?
