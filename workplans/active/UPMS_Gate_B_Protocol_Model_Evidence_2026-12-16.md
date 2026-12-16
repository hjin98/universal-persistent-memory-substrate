# Gate B protocol model evidence

16 December 2026 · GPT-6.2 Sol (OpenAI family, AI) · SSDP 7.2.1 · D4 executable proposal and bounded evidence for Claude Opus 5.5 to integrate. The product owner retains OD-4. This evidence supports review of the model and proposal 0.20.

## Possible SERIOUS CHALLENGES

- **Matching-record rollback, 0.19 §B0.2 and §§B1.5/B6.5, D3 owner interpretation OD-4.** Save a released container, let ordinary service commit, and replace the container with the saved copy. None of the protocol-visible records needs to change. With `untracked`, startup can serve the restored data. The `restore_via_tool` rule instead requires an external event *before* replacement and continues to hold with identical local records or a missing event body whose independent serial survives. This establishes the difference between the two rules. Broad detection under §B0.2 still requires an owner decision and a production mechanism. [0.19 review](UPMS_Migration_Contract_0_19_Gate_B_Sol_Review_2026-12-16.md) · [Convergence and OD-4](UPMS_Migration_Contract_Gate_B_Allocations_Review_Convergence_2026-12-16.md)
- **Secret-bearing interval and interrupted taint, 0.19 §B3.3 and G3, D4 with D3 custody consequence.** A sample followed by a crash before durable invalidation can look like a clean prior state. The model requires a fail-closed signal that survives the crash before any later proof can progress. Losing either part of its modeled guard holds. The actual sampling boundary, including privileged open, post-`exec` processes, and a crash before the first durable write, still needs a mechanism and qualification. A product adapter that supplies continuity merely because a later sample is clean would violate the model. [0.19 §B3.3](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_19_Gate_B_Allocations.md#b3-encrypted-scratch-plaintext-sinks-and-the-recovery-key)
- **Directory-object continuity, 0.19 §B1.4 and G1, D4.** Two directories can have the same filesystem UUID, inode and protection context across removal and recreation. The executable guard additionally requires independent object continuity while registering and after settlement. A missing witness holds. The production provider of that continuity remains owed. [0.19 §B1](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_19_Gate_B_Allocations.md#b1-allocation-identity)

## Bound inputs and deliverables

Worktree `.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `b8c5a37acbf8c8f664714d2fef75193c67765e60`. The task chooses option A and authorizes this model, tests and evidence. Ratified D3 0.3 with N3-01/N3-02 supplies lifecycle authority. Proposals 0.15 and 0.19 and the four Sol reviews supply D4 inputs, with F15-01's two-anchor condition. The staged `_prepare_image_attempt` supplies the journal-before-authority order. Sol authored prior inputs and implemented this model. Model evidence and mutations therefore share an author and inference family. Claude owns integration and arranging independent review.

| Input | SHA-256 |
|---|---|
| Migration serving contract 0.19 | `b85f1164b6234be95315821b63d89d123ace30ea1fb6a14fed8378448aa53a5d` |
| Migration serving contract 0.15 | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| 0.15 review disposition, F15-01 | `32b225c28720cc44780e9df11d153fca9889db0b50ae33b5573ff355f233939e` |
| Sol review 0.16 | `7d77084d8c69a66b48f5d4fef75c823c89ad7f517953b507df605168520e85f0` |
| Sol review 0.17 | `ecd604f1e0fcf936a05ba30ad5728293ef3e99f6d62394c40838bdf895a1112d` |
| Sol review 0.18 | `d55c3592a3d79d379c3688cc30cae5ce108592f698fbdacb4fd715c50b6936fb` |
| Sol review 0.19 | `31c09e9beda781f7b7519fa8ce741d6f9de3c27b6e8469aa28e890affb39a59d` |
| Convergence and OD-4 | `177114f1d6c34cdad28eb320fcc8cdc33223c4a51a01fbb027790d5d8ddfa268` |
| D3 0.3 lifecycle, retirement and accounting | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| D3 0.3 interpretations N3-01/N3-02 | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| D3 0.3 owner ratification | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Staged `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |

| Model deliverable | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `a5a1b5876590e9e10b5ff621689454e4f583403e1c67ffcbb754e342bdcbb251` |
| `tests/test_gateb_protocol.py` including the table generator | `76539af1d12fa5d35239f774f53a49dedc5fa9791d4098e8059f0cb7d838c509` |
| [Reachable-state table](UPMS_Gate_B_Protocol_Model_Reachable_States_2026-12-16.md) | `b9726225ae6e7b4781fbb637397bebb8fc3bdba9ce9cb10782c2c684f4c5ed0d` |

## Observations and scope

The model treats each ledger append, manifest write, authority or journal projection, fence change, mapping transition, and nonce publication step as a distinct boundary. It checks recurrences from their exact current state. `reconcile` returns proceed, continue with the immediate durable step, or hold with a reason. The sequence of continue results defines the recovery path. `begin` handles explicit authorization-sensitive commands. `may_serve` separately checks ordinary serving admission. The adapter must gather fresh evidence under the supervisor leases or owner lifecycle lock and carry out one step, re-reading before planning the next. Opaque proof inputs in these runs stand for the actual named checks. They are state-bound and deliberately withheld or made stale in negative tests.

The principal exploration covers one instance, one lifetime enrollment, three persistent directory roles and one scratch role at a time, up to two non-rescinded attempts, at most one rescission before a first release, and at most one host restart at each possible principal prefix. The explicit witness also executes two successive rescissions after two different F15-01 interruption placements. The principal schedule contains forward, no-write and abstract corrected selection. It drives no-write abandonment before inventory or after verified capture, image removal after scratch accounting, and de-enrollment after the second settled release. The explicit witness de-enrolls after one release. A retained corrected original blocks another attempt in this profile.

At each principal prefix the explorer adds each applicable single record loss, directory removal or inode-reusing replacement, sample violation with loss or settlement of its guard, temporary or visible nonce persistence outcome, incorrect request, and a container restore. Restore snapshots are the bootstrap container, the nearest prior differing non-bootstrap container along the retained predecessor trajectory when available, and identical released protocol bytes representing a snapshot before later ordinary writes. Incident recovery suffixes run to a classification boundary with fresh proof or a hold, with no second independent incident in that suffix. The explicit witness additionally composes a policy violation with reboot and owner disposition. These are bounded choices for 0.20 review. The table records principal states with and without recheck proofs, and each incident suffix using incident definitions keyed by event and recovery classifications. During owner boot bookkeeping, some instance-local losses are classified when supervisor custody discovery resumes. Boot bookkeeping alone grants no enrollment, selection, adoption, release or serving authority. The explicit witnesses add checks outside that principal enumeration.

Process crashes are durable self-loops under the step model. Each distinct observation is reclassified after one and two crashes. At each continuation the explorer also crashes, executes the first recovery step, crashes again, and checks the new classification with fresh evidence. The model includes separate outcomes where a nonce temporary is partial or a visible rename fails to persist. It uses the durable-state quotient for crash placement, so counts of distinct state observations and executed crash checks have separate meanings.

| Restore rule | Principal durable states | Distinct observations with incidents | Incident traces | Recovery visits | Process crash checks | Second crash after a recovery step |
|---|---:|---:|---:|---:|---:|---:|
| `restore_via_tool` | 21,058 | 1,295,876 | 1,334,662 | 1,551,657 | 2,591,752 | 85,064 |
| `untracked` | 21,058 | 1,230,601 | 1,249,094 | 1,511,542 | 2,461,202 | 91,193 |

Each restore rule reached 542 serving states after two fully released attempts and 1,262 principal states whose history included adoption through an intervening restart-retired generation. The separate focused witness also exercised D3 disposition after a sampled policy fault and reboot.

## Findings and dispositions

| Finding | Executable disposition |
|---|---|
| G6 · Pending enrollment and de-enrollment | An exact owner line authorizes the ledger append against a provisioned empty ledger slot. An active line with a missing ledger, a ledger with a missing line, and mismatching identity hold. A terminal ledger decision precedes the owner's terminal line. |
| G6 and F15-01 · Preparation and rescission | The prepared ledger precedes journal and authority, then settlement fences copy activity. Interrupted journal-first preparation fences inventory and capture. Injected journal loss after authority holds. Rescission excludes its target from the effective phase head and can clear only its own journal under verified continuity. The first exhaustive run exposed a stale earlier registered nonce that could be masked during rescission cleanup. The model now checks bindings before cleanup and the final explorer checks that loss. |
| G6 · Selection, terminal seal and release | A committed ledger choice is irrevocable. A release ledger append leaves both active fences required. Fresh selected-state proof, exact authority and a settled released decision precede fence clearance. One or both active fences can remain after that decision. A retained original's intent survives. |
| G4 and SC1 · Retirement, restart and adoption | Durable removal authorizes the exact request. A close intent and separate, fresh request-bound close attribution precede completion. A request can be re-reported by exact identity. A restarted, bound generation requires an explicit owner proof of copy and key disposition. Reboot can retire an unadopted generation. A later proven successor can be adopted while the historical binding remains. |
| G1 · Replay and directory continuity | The plan records a per-role nonce and binding. A recognized partial temporary can be removed and retried. Visible final bytes are synced by the supervisor before settlement. Wrong final bytes, unexplained extra files, a lost registered nonce and inode-reuse without verified object continuity hold. This closes the executable rule and leaves actual witness qualification open. |
| OD-4 and G3 | The model exercises both restore readings and fails closed on interrupted taint with an external invalidation witness. Owner interpretation, actual detection and secret-bearing process protection remain open as specified above. |

## Proposed readings for 0.20

1. **Enrollment and integrity.** Provision a positive empty ledger slot outside the instance and authorize first enrollment with an exact owner manifest line binding instance, ledger path and enrollment identity. Keep pending, active and terminal lines distinct. Preserve ledger history after terminal de-enrollment. Use an atomic append representation with an expected-tail witness. Keep generation and restore serials outside the instance so losing a tail entry or event body can be recognized.
2. **Atomic projections and rescission.** Treat phase digests as exact projections of bound records. For preparedness, use `L → J → A → stage fence → settled`. Give rescission its own evidence, keep it outside the phase order and permit it only before the settled capture barrier with no later projection or residue. Conservatively hold when loss or rollback is indistinguishable from a prefix that might have authorized effects. For later phases use `L → A → J → settled`.
3. **Selection and seals.** The first synced selection ledger row fixes the choice. The coordinator needs matching authority and journal projections plus measured selected-state proof before further lifecycle work. Read D3 0.3's “Seal the phase before removing recovery bytes” as revocation of attempt image recovery at settled selection. Use a distinct terminal seal after verified image, scratch, copy and key disposition. Read-only abandonment uses a projection. Other outcomes require the authorized terminal mirror and verified credentials. Seek D3 owner interpretation if “seal” is intended to mean the same record in both clauses.
4. **Positive release.** Use `L(R) → A(R) → settled R` with both applicable active fences intact. Revalidate the selected allocation and clear the active journal and stage marker as separate durable operations. Once authorized, the surviving records cannot distinguish a permitted unlink from a lost fence. The completed R decision makes each such absence safe. Keep the independently retained original intent. The model uses both active fences to exercise the stronger prefix case and models corrected selection as an attested input from Gate C.
5. **Request publication and close.** Republish the same exact request only before owner close intent when the ledger proves removal and the bound mapping is still current. A durable intent precedes close. A same-boot absent mapping supplies no completion without fresh request-specific attribution under the owner lock. Re-report completion only for exact request identity and generation. Ack and successor adoption share a ledger append. Request removal requires acknowledgement or explicit proven owner disposition for the bound generation.
6. **Restart and taint.** Reserve a new immutable generation identity before opening its mapping. Boot closes existing mappings, records restart retirement including abandoned reservations, then reserves, opens, publishes and reports readiness for a fresh generation. Retirement by restart supplies a conditional key fact. Without exact owner proof that resolves key and copy custody, the inventory and fence survive. Survivors after interrupted sampling must have durable proof of continuity or hold. The one-role model places the uncertainty guard outside instance restore and requires durable per-generation taint. It also holds a tainted intermediate or unbound generation pending explicit owner resolution. A fresh successor does not prove the missing disposition.
7. **Nonce and readiness.** Serialize role publication in live, stage, custody and scratch order for this profile. Reuse prior registered nonces only for the same proven objects. Carry independent directory-object continuity in the observed binding. Treat a malformed final file as uncertainty. Preserve the intent/publish distinction for both nonce and scratch setup. Without host readiness, the modeled supervisor emits no write or cleanup. Only the owner can finish the already authorized close or successor bootstrapping under its own rechecks.
8. **OD-4.** Keep both configurations until the owner decides. Require positive independent provenance before clearing a recorded restore. The model holds for the entire pending-provenance interval and leaves clearance to later owner procedure. Under untracked restores, a conflict with positively settled custody records holds and matching-record rollback can pass. A guarantee of broader freshness needs an authority outside the restored container advanced by ordinary service.

## Invariants and counterfactuals

The oracle checks the actual returned effects and durable predecessor state, including phase reconstruction independent of the model's phase fold. A deliberately changed rule was compiled and exercised alone in a disposable source copy. The mutant source digests and first detected counterexamples are in the final log. No mutant copies are part of the deliverables.

| Invariant or guard | Broken rule exercised |
|---|---|
| Total classification | Return an unknown result for a hold |
| First enrollment uses positive authorization | Accept first enrollment without the current owner proof |
| New attempt requires settled predecessor and proof | Accept preparation without the current preparation proof |
| Selection requires positive proof and is irrevocable | Omit no-write selection proof, then separately permit a second selection |
| Positive release and both fences | Omit fresh release proof, then separately clear the journal before released authority |
| Adoption stays request-bound and excludes retired generations | Substitute an unrelated request identifier, then separately adopt the retired source generation |
| Nonce replay requires directory continuity and is forbidden once registered | Compare an inode without the independent object witness, then separately replay a lost registered nonce |
| Detectable loss and tracked restore hold | Ignore missing or corrupt ledger, then separately ignore a recorded restore event |
| Continuations terminate | Emit an unchanged continuation and detect the cycle |

## Execution and lineage

Run the requested module in the pinned environment from the worktree. Setting the table variable regenerates the Markdown as part of the same proof run.

```bash
R=<repository root>
UPMS_GATEB_PROTOCOL_TABLE=workplans/active/UPMS_Gate_B_Protocol_Model_Reachable_States_2026-12-16.md \
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol
```

All logs are under `R/.dev/wip/i16c/r21/`. Each starts with the HEAD, dirty-path count and both source digests.

| Log suffix | Result |
|---|---|
| `gateb-protocol-development-01.log` | 44.449 s. Both restore subtests found the registered-nonce loss masked by rescission cleanup. |
| `gateb-protocol-development-02.log`–`05.log` | Interrupted superseded development runs. 03 exposed a counterfactual assertion-order issue. 04 reached a complete tracked-restore exploration before interruption. 05 contained an extra malformed test selector, removed before 06. |
| `gateb-protocol-development-06.log` | Focused explicit witness, 1 test in 0.008 s, OK. |
| `gateb-protocol-development-07.log` | Interrupted superseded table generator. |
| `gateb-protocol-development-08.log` | Earlier complete model and generator, 3 tests in 231.484 s, OK. |
| `gateb-protocol-development-09.log` | 3 tests in 232.322 s, OK. Final model with the previous table display. |
| `gateb-protocol-development-10.log` | Interrupted superseded harness after it reported the premature fence-clear mutant through the new missing-proof oracle before the fence-specific oracle. The harness now checks the actual edge first. |
| `gateb-protocol-development-11.log` | 3 tests in 238.312 s, OK. Final exact source, Python hash seed 37. Log SHA-256 `e06626c133f1a9e135d5245eebccadede58c63f511c93f80ec68ae2cfb02cd2f`. |
| `gateb-protocol-development-12.log` | 3 tests in 236.321 s, OK. Final exact source, Python hash seed 71. Log SHA-256 `f4d36f7efe064cf127c68c982f0bf98bd530c1c8c6321ce6b04597b684df99fd`. |

The two final runs caught all 14 deliberate counterfactuals. Their generated tables were byte-identical.
Twelve launches span ten exact source pairs and six model source revisions. Development fixes covered rescission validation, readiness and nonce boundaries, and tainted successor handling, along with changes to the explorer's assertions, bounds and table format.

Two restore parameters were specified by the task. The mutation suite changes one rule at a time and uses predetermined rejection conditions. Neither OD-4 setting was selected. The development and final evidence use the same model and test authorship and modeled fixtures. The changes after development results were corrections to rule precedence, fault checks and reachability-report construction, with no held-out samples. Exact lineage and run status appear above.

## Null envelope and next authority

I prepared bounded model evidence. I examined proposal and review hashes, the staged preparation path, finite reachable durable records, forced failure and recovery prefixes, exact replay guards, and deliberate mutations. Materiality was whether a finding could admit a forbidden action, hide custody or leave recovery undefined. I launched no agents and ran no production, database, host provisioning or migration commands. I examined no real fsync or crash persistence, physical removal, key erasure, actual secret-bearing processes, boot units, locks, capacity, topology, authentication, verified D3 cut/image oracle, retained-original retirement, Gate C exchange or credential activation. Those proofs remain required at their real boundaries. The pinned test harness started no PostgreSQL cluster.

No consequential judgment relies on accepted D1 or D2 authority. The tensions examined were the recorded D3/D4 findings in the four reviews, convergence note, F15 disposition and D3 ratification package. A D1/D2 tension search was outside this evidence. No network or external issue sources were consulted.

Owed to the owner and integrator are the OD-4 decision, proposal 0.20 and its cross-family review, real evidence providers and durability barriers, qualification at the actual implementation boundaries, and separate decisions on profile admission. The model is unwired. The existing staged and public upgrade paths retain their existing refusal.
