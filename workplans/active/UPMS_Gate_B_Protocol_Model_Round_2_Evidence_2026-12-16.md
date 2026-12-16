# Gate B protocol model round 2 evidence

16 December 2026 · GPT-6.2 Sol (OpenAI family, AI) · SSDP 7.2.1 · D4 executable proposal for the UPMS product owner. Claude Opus 5.5 owns integration and arranges independent falsification. This record binds model evidence for the next amendment. OD-3, OD-5, the provisioning and adapter work, and Gate B qualification remain open.

## Possible SERIOUS CHALLENGES

- **0.20 §B1.4 and D3 0.3 “Failure during capture or verification” — abandonment after loss of object continuity.** Registering begins after the prepared projections and fence settle. Replace the as-yet-unregistered live directory with a directory whose inode and witness collide. With qualification withdrawn, the model holds before nonce replay. Pre-barrier rescission cannot clear a settled prepared attempt. §B1.4 envisages orderly no-write abandonment, but it does not identify the authority that can establish original admissibility and account for the displaced allocation when the old binding can no longer be proved. The executable transition remains a hold in that case. The D4 owner should bind the exact recovery procedure or narrow §B1.4 to the hold for this profile. D3 still requires preservation of uncertain custody.
- **0.20 §B3.3 and D3 0.3 “Retire and account” — interruption before the first persistent invalidation.** A crash after the detector sees a policy violation but before any fail-closed indication could otherwise reproduce a clean observation. The modeled handoff starts with an externally detectable guard and the exact affected generations. The subsequent ordered writes, their losses and restart are exercised. The real detector must establish that initial handoff or cause an independently detectable continuity failure. A clean later sample is insufficient to qualify the intervening interval. If the real host/tool cannot supply this boundary, return the proposed policy regime to review.
- **OD-5 and D3 0.3 rows “Exchange, uncertainty or restart” and “Retire and account.”** The model implements settled selection as revocation of image recovery before removal, followed by a terminal seal after verified disposition. If the owner means a single seal at both boundaries, the ordering requires D3 resolution.

## Bound inputs

Worktree `.dev/wt16m`, branch `upms-increment-16c-merged`, base `e7078afdfe4b0009db6f4c37bee69e6fac816e26`. The owner brief authorizes model, tests and two new evidence artifacts. Ratified D3 0.3 and interpretations N3-01/N3-02 supply lifecycle authority. Proposal 0.20, 0.15/F15-01, the reviews and disposition supply the D4 inputs. OD-4 fixes `restore_via_tool`. The model changes are local and uncommitted.

| Artifact | SHA-256 |
|---|---|
| Round 1 disposition | `d2905cbb1501466c323f8d903dddc54a28f30887270ff379b0307eb778eb148e` |
| Sol review of 0.20 | `bd6413815162137b00a673c6345831923a8a83d2af085760b88089984265f440` |
| Claude review of the model and host checks | `ace154c8c0fba83332b6e8baef1e7f1d4df7e763791c429587930e16c2246b86` |
| Gate B owner decisions | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| Gate B proposal 0.20 | `35740762bfcdb05a79e783aa5e11dfc23889841ce380a809e15f8eb9d42e51fc` |
| Proposal 0.15 | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| F15-01 in the 0.15 review disposition | `32b225c28720cc44780e9df11d153fca9889db0b50ae33b5573ff355f233939e` |
| D3 0.3 | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| D3 0.3 N3-01 and N3-02 | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| Owner ratification of D3 0.3 | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Round 1 model and tests | `a5a1b5876590e9e10b5ff621689454e4f583403e1c67ffcbb754e342bdcbb251`, `76539af1d12fa5d35239f774f53a49dedc5fa9791d4098e8059f0cb7d838c509` |
| Round 1 evidence and table | `ff489141324c5757b9341c2a600e9efcee49e4819fce3fc51ca7ff1237d220d`, `b9726225ae6e7b4781fbb637397bebb8fc3bdba9ce9cb10782c2c684f4c5ed0d` |
| Staged `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| Round 2 `src/upms/gateb_protocol.py` | `6a2cfb8423dcb769eacabd3913695a6e3f26fb77291a307bc0995915ea6783d1` |
| Round 2 `tests/test_gateb_protocol.py` | `2fdd0ff4c11361559b391e2b3c1fd2034b968edd4dc6ee96e4c6a98ab3b8e46f` |
| [Round 2 generated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_2_2026-12-16.md) | `5d9623ccad8cf2b0038ba7aad4c5e20d3951c5a42cf2f120cc2c3d2f4ce44888` |

## Interface for the implementation

- `begin(state, action, evidence, actor=…, role=…, generation=…)` checks an explicit command attributed to the supervisor or owner tool. Role-scoped commands identify the exact scratch role. The unbound disposition command names the generation as well. The model checks authority, current state and required attestations before emitting one `Step`.
- `reconcile(state, evidence)` returns `hold`, `proceed`, or `continue` with one step. The step carries an `Operation` enum, `Actor`, and role when applicable. The adapter reads under the required supervisor leases and owner lifecycle exclusion, dispatches the effect to its named actor, checks success, and re-reads before any next effect. Evidence is bound to the observation. Discard all in-flight plans and evidence on crash or lease change, even if the next durable observation compares equal. In-memory comparison does not authenticate a caller, supply a lease or perform I/O.
- `may_serve(state, evidence)` gates ordinary admission at the current live slot. `proceed` permits supervised commands. The settled prepared witness returns `proceed` and `may_serve == False`.
- `State` includes observed manifest, projections, ledger, topology and readiness. Request IDs, nonce bytes, authorization/proof digests, boot identities, and actual directory observations come from the adapter. Generation numbers are role-local reservation ordinals. `OPEN_MAPPING` has no predicted directory. After opening the reserved generation the owner supplies its observed directory and the model validates its role, protection, qualified witness and independent filesystem before publication. Closed mapping absence requires the separate, fresh same-boot request-attribution proof before the owner records completion.
- `encode_record` and `decode_record` define the canonical JSON `gateb-record-2` envelope for a modeled ledger record. The codec restores nested tuples and `aid-1` bindings and verifies the digest. Reads of whole ledgers still check the expected tail and chain. The external manifest, restore-event files, journal and authority storage formats, authentication and atomic publication remain adapter obligations. Previous experimental records are outside this format.
- During nonce registration, the adapter keeps successful sync facts only for the exact open descriptor, binding and publication phase. A lost session drops them. A synced durable `registered` row plus qualified current object and exact nonce bytes proves completed registration on reread. Without it, visible exact bytes require fresh file and directory syncs. `apply` drives and validates model effects against their checked observation. It does not persist an entire `State`.

## Findings and invariants

| Finding | Disposition and invariant |
|---|---|
| Claude H1 | The detector supplies the active-generation set and a fail-closed guard. The supervisor first appends an independent taint witness to a chained policy log with an expected tail, outside the allocation and owner manifest. The owner tool then records taint for each affected generation. Only when all match may the supervisor clear the guard and then finish the handoff. The sampler leaves readiness intact. Lost `tainted`, `close_request`, `retired_by` or `number` fields, missing records, independent log loss and lost guard pieces are explored. A lost taint after guard clearance holds. Before guard clearance, a surviving exact witness and affected set can re-project a missing taint under renewed proof while admission stays fenced. |
| Claude H2 and Sol H1 | Configurable scratch role set with independently mapped and numbered generations, paths, requests and completions. One enrolled instance and effective phase. Independent role bindings in `prepared`. Exact all-role disposition plus request cleanup before seal and release. Attributed API, observed identities, canonical JSON and session-only sync handling as above. |
| Sol H2 | `L+J_before_A_exact_reconciliation` permits that authority projection or explicit rescission with positive no-write proof before A and before the barrier. `J_missing_after_A` holds. Both block reader authorization, destination inventory registration, first write, serving, and copy/deletion closure. Selection stays irrevocable. A separate discovered regression now requires exact settled-selected fences before retirement reconciliation, including request publication. |
| Sol H3 and Claude M-H1 | A directory observation carries the provider ID and a non-aliasing qualification for the filesystem and fault model. The equal-inode, equal-witness replacement case withdraws that qualification and holds. Equal numeric values alone supply no continuity. The physical provider and adapter qualification remain open. |
| Claude M1 and M2 | Each attestation is withheld separately for each distinct continued observation in the explored schedule. Required ones hold and unrelated omissions preserve the decision. Incident endpoints probe commands, including exact owner disposition and re-registration where eligible. Two restart and repeated process-crash witnesses are specified below. The four prior survivors now have discriminating oracles. |
| Claude M3(a) and L1 | A retired tainted generation outside the bound attempt can receive an exact positive owner disposition. The record accounts for key and every copy and preserves the original taint. Same-filesystem re-registration requires `_same_object` for reuse, or an independently attested replacement after full release with a new nonce. Loss of a registered nonce on the same object remains held. |
| Claude M3(b) | A released attempt with cleared fences and no retained original can journal owner-attested replacements, then register their new bindings before admission. For Gate C, after the retained-original intent and plan settle, the observed live/stage move remains held until attested against both prebound objects and parent sync. The abstract move keeps the original at the retained slot and selects only the authorized corrected allocation. |
| Claude M3(c), Sol SC and OD-4 | Default `restore_via_tool`. The owner tool writes a durable event with independent serial before replacing the container. The event and loss of its body with the serial intact hold even for matching container bytes. Gate B has no clearance. `untracked` is analyzed only to show the matching-record rollback limit. |

### Why the all-role safety test composes

Each prepared record binds one reference per configured role. A completion for one role cannot discharge another because request, removal, completion and acknowledgement join on enrollment, attempt, role and exact generation. A successful role operation updates only its own role observation or appends its own role fact. The shared guards for phase settlement, custody fences, outstanding policy observations and host readiness still apply. Seal and release quantify over the entire prepared role set each time and independently require image disposition. Therefore adding a role or changing the order in which roles settle cannot turn missing role disposition into permission to seal or release. Shared restart, taint, readiness and ledger ordering make some orderings non-equivalent for recovery and liveness. The counts below describe the three-role schedules actually traversed. The unrestricted Cartesian product was not run and no complete reachability or liveness claim is made for it.

## Explored schedule for 0.21

> Per restore setting, the numbered table enumerates the bounded principal schedule for one instance and one lifetime enrollment, three persistent directories and three independently mapped scratch roles. At most one non-rescinded attempt and at most one prior pre-barrier rescission are traversed in the principal schedule. The explorer follows one reconciler effect at a time, tries explicit commands, completes the role chains in verify/decompress/diag order, and defers image retirement until all three scratch dispositions are recorded. It admits forward, no-write and corrected-selection trajectories and terminal de-enrollment. The corrected trajectory supplies an observed slot move as an external Gate C input. From every principal observation it independently injects the applicable single loss, removal or inode-reusing replacement, nonce-publication outcome, request-identity mismatch, sampled-policy incident, and container restore. Restore snapshots are bootstrap, the nearest different non-bootstrap container along the recorded predecessor chain when available, and matching released bytes where ordinary admission is possible. A first host restart is also explored at settled or explicitly awaiting-command selected checkpoints. Each incident is followed through one effect at a time to a classification boundary. At each distinct endpoint that proceeds or has a selected actionable hold, the explorer tries one layer of explicit commands and checks every accepted edge. It does not recursively pursue those command children in the table. Where a sync observation is live it injects a process crash that actually discards that knowledge. Focused witnesses add mixed role order, two successive non-rescinded releases, two rescissions, close/adoption after restart, policy-field loss, 14 second-restart placements spanning a complete first-boot bookkeeping trajectory, and two process crashes at each of 18 nonce-sync positions. A wider schedule over the same transition definitions is additional evidence. A new observation field, supported effect or actor authority requires a reviewed model change.

A command accepted at a numbered state is subject to the stated bounds before its child enters the table. Incident command probes include proceed endpoints and the named bound/unbound taint, directory-continuity and F15-01 hold boundaries. The incident table groups identical recovery paths and lists commands on the first probe of each endpoint. It records visit counts, which include repeated observations, separately from deduplicated numbered states and endpoints. The labeled field-level taint losses and second boot placements are focused tests outside the numbered table. All three roles participate in each principal attempt and in the mixed-order and two-release witnesses.

| Count per setting | `restore_via_tool` | `untracked` |
|---|---:|---:|
| Principal states | 747 | 747 |
| Incident traces | 56,466 | 53,490 |
| Incident recovery visits | 69,136 | 67,734 |
| Distinct incident endpoints probed with commands | 5,288 | 5,306 |
| Incident commands admitted and checked | 1,521 | 1,535 |
| Command probes including principal | 202,727 | 203,357 |
| Required command attestations withheld singly | 1,415 | 1,429 |
| Continuation attestations withheld singly | 172,200 | 172,200 |
| Incident process crashes that lose local sync knowledge | 36 | 36 |

The focused policy trace covered seven observations, 12 single taint-field deletions and 14 second-host-restart placements. The focused nonce trace crashed twice at each of 18 sync positions, exercised all four release rechecks and round-tripped 26 ledger rows through canonical JSON. The corrected path, two-release mixed schedule and restore/re-registration witnesses add evidence beyond these counts.

## Counterfactuals

Each deliberate mutant modifies one rule in memory. The harness runs its unmodified scenario first, then requires an assertion on the changed module. Exact mutant source digests and failure messages are in each final run log.

| Set | Mutations and discriminators |
|---|---|
| All 14 round 1 mutants | Unclassified hold; omit first enrollment proof; omit new attempt proof; omit no-write selection proof; select twice; acknowledge the wrong request; adopt a retired generation; omit release proof; clear a fence before released authority; compare inode without witness; replay a lost registered nonce; ignore a missing ledger; ignore a recorded restore; return a nonadvancing continuation. The oracles check classification, positive command proofs, the exact selected/released fences and request binding, non-replay, loss detection and progress. |
| Four prior survivors | Substituting the image check at both release recheck sites fails the singly withheld image/release matrix. Ignoring bound taint fails the retirement predicate on a reachable tainted role. Ignoring taint in host readiness fails while every mapping and marker still matches. Adopting a tainted successor fails the local successor predicate on a reachable, intentionally tainted candidate. Higher-level guards can independently mask those predicate defects, so the last three are also evaluated at the owning predicate. |
| Twelve round 2 mutants | Skip positive owner resolution, exchange-sync or replacement proof; attribute owner close to the supervisor; admit ordinary serving at prepared; seal after one role; preserve session sync on process crash; ignore missing taint; admit an unqualified continuity provider; publish retirement with a missing selected journal; clear the guard before the taint witness; or select the prior registration by filesystem alone. The logs identify each separately. |

## Proposed readings for 0.21

1. **Interface and attribution.** Bind `begin` for explicit actions, `reconcile` for one attributed effect followed by fresh observation, and `may_serve` for ordinary admission. Bind the ordered configured roles and exact generation and request joins. Treat the table as derivative evidence of the quoted schedule.
2. **Expected prefixes and both F15-01 placements.** Under §B6.3, the journal-first `L+J` prefix before A grants exact projection or witnessed pre-barrier rescission. It grants no reader launch, destination registration, ordinary admission, migration write or copy/key closure. Loss of J once A names this preparation holds. §B6.5 applies to unexpected absence or ambiguity. Run the two placements through the real callers and persistence barriers.
3. **Taint ordering and continuity.** Bind the independently durable observed-taint witness before clearing invalidation. The supervisor submits the observation, the owner tool projects taint to the owner manifest, and readiness remains the owner's record. A post-release re-registration requires positive authority, continuity of the admitted live state and accounted old custody. It supplies no clearance for OD-4. Object replay requires a provider ID and a qualified non-aliasing property. The profile should state what each filesystem qualification covers.
4. **Seals and release.** Subject to OD-5, use settled selection to revoke image recovery before byte removal, and record a distinct terminal seal after all role, image and key disposition. Preserve the N3-02 terminal accounting mirror or no-write read-only projection, then require a selected-state recheck and complete credentials before release. Clear the active journal and stage marker only after released settlement. The retained-original intent survives.
5. **Restore and exchange.** OD-4 supports replacement only through the owner tool with an external event before backing change and no Gate B clearance. Keep the D3 hold on ambiguous provenance. The model's attested Gate C slot move requires both original bindings, exact exchanged placement and durable parent sync. Actual exchange and credential activation stay in Gate C.
6. **Existing unlock boundary.** The candidate uses an already admitted LUKS2 instance and its existing host-managed unlock authority. Expanding the profile to move a live instance into new protection or boot authority goes to D3.

## Execution and lineage

From the worktree, run only the model module. Use a temporary table path and publish the table after a successful run.

```bash
env PYTHONHASHSEED=37 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. \
    UPMS_GATEB_PROTOCOL_TABLE="$table_path" \
    nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol
```

Logs are in `R/.dev/wip/i16c/r23/`. Each begins with the short HEAD, dirty-path count and SHA-256 of both files under test.

| Log | Test runner result |
|---|---|
| `gateb-protocol-round2-00.log` | 7 focused tests, 0.497 s, failed with 34 errors including mutation subtests. The evidence constructor initially lacked the request IDs input. |
| `gateb-protocol-round2-01.log` | 8 tests, 0.937 s, failed with 18 failures and one error. The mutation harness swallowed expected assertion failures in nested subtests and the generation-number deletion helper did not actually replace the field. |
| `gateb-protocol-round2-02.log` | 8 tests, 2.041 s, one failure. Retirement could publish a request after loss of a settled selected journal. |
| `gateb-protocol-round2-03.log` | 8 tests, 15.431 s, OK. Fixed retirement ordering and completed the first three-role schedule. |
| `gateb-protocol-round2-04.log` | 8 tests, 35.465 s, OK. Added selected restart checkpoints, sample incidents, previous-container snapshots, held-endpoint commands and expanded observation checks. |
| `gateb-protocol-round2-05.log` | 9 tests, 35.512 s, OK (seed 37). Profile sweeps took 17.028 s and 17.170 s. Detected 30 mutants with release proof substitution at the first site. |
| `gateb-protocol-round2-06.log` | 9 tests, 35.927 s, OK (seed 71). Profile sweeps took 17.101 s and 17.501 s. Reproduced run 05. |
| `gateb-protocol-round2-07.log` | 9 tests, 35.935 s, OK (seed 37). Profile sweeps took 17.149 s and 17.466 s. Detected all 30 final mutants, including release proof substitution at both sites. |
| `gateb-protocol-round2-08.log` | 9 tests, 36.654 s, OK (seed 71). Profile sweeps took 17.476 s and 17.793 s. Reproduced run 07. |

Both final runs generated byte-identical tables. The final log digests are `489b3cda43b2a0880cf7d440f49b9a5422f5b42df3574543a9f5a595a82eac24` (07) and `e115ffc3120437b71d3ae02422e4f6b7a4e58926ed6ca39d7d61cca332fb78be` (08). Nine launches span seven exact source pairs and five model source revisions, including failures. The finished model was selected to match the owner brief and bound custody rules and to fix the observed discrepancies in guards and test instrumentation. The two restore settings are task-specified parameters. The 30 deliberate source variants in the final suite are single-rule counterfactuals. Across the two final-model test harnesses there are 31 distinct deliberate source variants: the release proof substitution at one site and at both sites are distinct variants of the same rule. Across the full development logs, 115 unique mutant source digests have recorded detections. This is a lower bound on attempted source variants because early setup and harness failures did not emit all mutant digests. The focused and principal fixtures were reused across development and final runs. There was no held-out sample set. Round 1 and the independent reviewer have their own prior evidence and are outside these local execution counts.

## Null envelope and remaining authority

This work prepared D4 model evidence. It examined command and recovery authority, modeled durable custody, observable omissions and collisions, projected phases and the associated fault/recovery classifications. The material findings are the review dispositions, the selected-journal regression and the authority gaps above. The test module and read-only repository tools were the only execution sources. No agents were launched.

The evidence does not exercise live LUKS/mapper operation, real locks or credential publication, actual stage or reader launch, fsync and block-device durability, host reboot or signal behavior, physical key and path disposition, PostgreSQL, writer exhaustion, host policy providers, the D3 cut/image/forensic oracles or real Gate C exchange. It does not enumerate unrestricted role interleavings, multiple independent faults per principal incident, full-ledger coherent rollback, all restart placements or an unrestricted second-attempt product. No PostgreSQL clusters were started. Scope materiality is whether a claim could change custody, permit a forbidden action, or strand recovery.

No consequential judgment used accepted D1 or D2 authority. I searched the bound Gate B reviews, owner decisions, disposition, F15-01 and D3 0.3 lifecycle/retirement records for D3/D4 tensions. The exact unsettled items are recorded above. I did not search D1/D2 tension records or external issue trackers.

Owed are integration, independent review of the exact candidate, owner interpretation where marked, the actual implementation adapter and provisioning tool, and qualification at the real boundaries. The delivered module has no product callers. The staged and public migration code remains at the pre-write refusal boundary.
