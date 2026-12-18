# Gate B B-1 implementation report

18 December 2026 UTC · Implementation by Codex, OpenAI · SSDP 7.2.1  
Base `440f0f9`, including the revision 4 B-0b diff. Candidate 14 SHA-256 `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4`. The normatively bound model and model tests still hash to `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` and `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`.

## Possible SERIOUS CHALLENGE — supervisor-first policy logging

1. **Unproved readiness has no legal model observation.** D2 r2 and D1 r3 say to record a sampled supervisor violation before readiness, enrollment and clean-policy checks. Ratified 0.42 §B3.3 requires the witness before any other action. R13 r3 reserves `None` for verified absence and accepts a boot/generation tuple only after positive verification. A surviving marker that fails physical verification establishes neither. The adapter denies ordinary service and holds `readiness_unproved`, including when a positive sample was supplied. The verified-absence branch records its four-field witness. Route the unproved case to the model owner and D4/R13 for an explicit readiness-independent safety observation and entry contract, then rebind and review. [0.42 §B3](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L168) [R13 r3](UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md#L113) [D2 r2](UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md)
2. **A broken migration chain and intact policy chain are treated differently by the model and the store contract.** With a real failed sample and a valid policy chain, 11i plans `record_policy_witness` before `_loss_or_restore`. Under the original model codec, the supplied broken migration tail does not prevent that step. R13 requires both chains to validate before a serialized whole-document append. The adapter test constructs this cut and observes `ledger_missing_or_chain_broken` with the whole document unchanged. Route to D4 and the model owner to decide the durable policy behavior for that cut. Changing the store to publish a corrupt chain would exceed B-1 authority. [Model at the policy branch](../../src/upms/gateb_protocol.py#L1660) [R13 store contract](UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md#L103)

These branches remain open. The supplied-state classification and the isolated store tests can be reviewed independently of their resolution.

## Files and design

| Repository path | SHA-256 |
|---|---|
| `src/upms/gateb_adapter.py` | `3aa018c62b105692f37d43c738322c3ad4b92a020d0b722af4030f798ca183f1` |
| `src/upms/gateb_ledger.py` | `3358bc989661bea99b8bbbc390bc8c071e05128a0d5706e4d3f143e698eef386` |
| `src/upms/gateb_owner_records.py` | `c3215e721076dc571a6425a1a788b503f3b2d57bd82e56586d18f8cc195e6834` |
| `tests/test_gateb_adapter.py` | `6fd8c75e72deb7eff79ba46ce23cfad0827f40c9f854514b1fc4654730c4a558` |
| `tests/test_gateb_classifiers.py` | `ca5b359db30af747a84c91d346cd9904a4162cb181f685418dcbcad223c130c1` |
| `tests/test_gateb_ledger.py` | `af1beef4ed442bb511f385eaecdea607ba9c804c4db578e622118cad9176cf8d` |

- `gateb_ledger.py` reads the provisioned slot with exactly `ledger`, `ledger_expected_tail`, `policy` and `policy_expected_tail`. Records use the 11i codec. The ledger locator comes from the independently owner-configured slot. Both expected tails compare under the existing revision 7 exclusive `.lease` on that single locator plus the shared S lifecycle acquisition. Both chains publish together via file sync, atomic rename, parent sync and readback. An O-exclusive lifecycle acquisition excludes every S writer. The existing revision 7 lock kind covers both acquisitions.
- A, J and the stage marker use separate pinned file slots. A contains the current phase digest, retained-intent observation and exact pending 11i record. The adapter re-syncs a surviving intent file and parent before an exact append, and re-observes proofs before effects. Projection replaces the matching intent and authority together. Durable peers are confirmed again on retry because a surviving rename or unlink may have preceded parent sync. Publication effects are read back from actual files.
- `gateb_owner_records.py` reuses the revision 8 manifest and request parsers, validates stable owner configuration and independent serials, and translates the wire facts to 11i. It holds on an unresolved owner-publication journal, malformed or missing required records, unproved readiness or a receipt without the exact witness. The separately measured target and directory sessions come from the named producer seam. The adapter enforces filesystem separation. Its fixture supplies that observation because the files are on a single filesystem.
- `gateb_adapter.py` maps `ordinary` to `reconcile` and `may_serve`, `plan` to the S branch of `begin`, `reconcile_one` to one current attributed step, `validate` to fresh gate/actor/identity/descriptor/tail/proof checks and `apply`, and `custody_view` to a read-only producer result or unknown. `execute` serializes one S store effect and re-reads. An O step is returned for an independent owner entry. B-2 owns physical nonce effects and copy discovery. B-4 owns entry routing and the mapping from each caller to its precise transaction and pin. B-5 owns the applicable measured proof producers. Existing-entry routing is assigned to B-4.

## D4 allocation and evidence credit

“Store fixture” means real file operations and process kills in an isolated root. “Classifier” means supplied observations or histories. No enrolled fixture, positive proof reproduction, actual child launch, selected data mutation or protected owner effect earns credit here. W04 fault publishers use both sides of rename/unlink, file and parent sync, and fresh reads followed by the applicable retry or hold.

| D4 rows | Test names or test families | Credit and residual |
|---|---|---|
| W02, P01–P03 | `W02_P03_*`, `W02_R13_*`, `W02_mutated_plan_*`, `R9_W02_P01_P03_*`, `P02_earlier_attempt_*`, `P03_after_intent_sync_*` | Real helper identities and before-effect refusals. Supplied proof, role/scope and historical identity classifier. |
| W03a | `W03a_W03c_competing_*`, `W03a_competing_same_tail_*`, `W03a_wrong_lease_*`, `W03a_W03c_RB01_corrupt_*` | Store fixture. |
| W03b | `W03b_W08_owner_serial_*`, `W08_W13_model_catalog_*` | Owner-wire fixture plus body/field-loss classifier. |
| W03c | `W03a_W03c_RB01_corrupt_*`, `whole_document_codec_*`, `W24b_RB02_receipt_*` | Store fixture and supplied owner receipt. |
| W04a | `W04a_RB01_each_modeled_append_kind_*`, `W04a_W24_policy_rename_*`, `W04a_returned_file_and_parent_sync_errors` | Whole-document publish and restart, both chains. Later appends use supplied precursors. |
| W04b | `W04bcd_projection_kills_*`, `I01_next_run_resyncs_*`, `I01_I02_exact_intent_*`, `P05_P07_written_intent_*` | Authority and atomic intent publication at store level. START and selection qualification remains held. |
| W04c | `W04bcd_projection_kills_*`, `W04f_W10a_first_enrollment_*`, `W05_W06_W12_*` | Journal publish and unlink fixture with supplied later phase histories. |
| W04d | `W04bcd_projection_kills_*`, `W04f_W10a_first_enrollment_*`, `W07_P08_release_*` | Stage-marker publish and unlink fixture with supplied later closure. |
| W04f, W10a | `W04f_W10a_first_enrollment_*`, `W03b_W08_owner_serial_*`, `R9_W02_P01_P03_*` | Pending, first append, owner handoff and active input classifier. Owner publication is B-0b evidence. |
| W04h, W23a, W24a–b | `W23_W24a_*`, `W24a_catalogues_*`, `W24b_RB02_receipt_*`, `W04a_W24_*`, `test_gateb_host.MemoryPolicy` | Named policy scopes and both origin encodings. Separate chain-validation and unproved-readiness gaps above. |
| W04k, W34b | `RB02_policy_receipts_completion_and_disposition_peers`, `W34b_W35_disposition_scope_*` | Exact O disposition, lost context, clean/unclean and readiness-absent retry classifier. |
| W04m, W30b, G03e–f | `G03e_G03f_supplied_requests_*`, `RB02_policy_receipts_completion_and_disposition_peers` | Exact supplied request and completion prefix refusals. Real request publication, unlink and removal remain gated. |
| W05a–b, W06 | `W05_W06_W12_prepared_*`, `RB01_rescission_nonce_and_replacement_peers`, `I01_I02_exact_intent_*` | Prepared prefix, exact forward reconciliation, missing J and rescission continuation classifier. |
| W07a–h | `W07_P08_release_*`, `W10b_P08ab_P09_terminal_*` | Exact projected A/J/fence checks, individual lost pre-settle fences, both cleanup steps, and settled ordinary proof classifier. |
| W08 | `W08_W13_model_catalog_*`, `W03b_W08_owner_serial_*`, `RB01_reloading_earlier_whole_versions_*`, `RB02_policy_receipts_completion_and_disposition_peers` | Store reads and isolated supplied single-loss or stale-prefix classifier. |
| W10b | `W10b_P08ab_P09_terminal_*` | Terminal manifest and same-instance re-enrollment refusal classifier. |
| W12/E01–E09, E11–E22, E27–E34 | `W12_allocated_entry_branches_share_model_fences`, `W05_W06_W12_prepared_*`, `G02_W12_every_explicit_gate_*` | The B-1 model-level scope. Caller-specific routing and installed entry effects remain in their allocated later stages. |
| W13 | `W08_W13_model_catalog_compatible_faults_and_terminal_causes` | Exact catalogue and compatible causes. Includes prepared restart, STARTed pre-WRITE disposition and the separate disabled-continuation comparator. |
| W35 | `W34b_W35_disposition_scope_two_boots_and_all_scratch` | Supplied incomplete disposition refuses terminal seal. |
| P05, P07 | `P05_P07_written_intent_*`, `R9_P01_P10_recorded_proof_substitution_sweep` | IMAGE, written-selection result, retained original, exact exchange and forensic guard checks at their modeled consumers. |
| P08, P08a, P08b | `W07_P08_release_*`, `W10b_P08ab_P09_terminal_*` | RELEASE after append through cleanup and settled ordinary, renewed PREPARE and DEENROLL. Supplied proof only. |
| P09, P10 | `W10b_P08ab_P09_terminal_*`, `G03e_G03f_supplied_requests_*`, `RB01_rescission_nonce_and_replacement_peers`, `R9_P01_P10_recorded_proof_substitution_sweep`, `P01_P09_exact_digest_rejects_wrong_recorded_scope_or_request` | Distinguish checks from later record consumers. Genuine re-registration remains SC-5-held. |
| I01, I02 | `I01_next_run_resyncs_*`, `I01_I02_exact_intent_*`, `I02_each_exact_intent_replayed_*`, `P03_after_intent_sync_*`, `W04bcd_projection_kills_*` | Physical write order and readback plus supplied intent, raw surviving append, and exact rollback replay cases. All selection intent proof variants exercised at model boundary. |
| RB01 | `W04a_RB01_each_modeled_append_kind_*`, `RB01_reloading_earlier_whole_versions_*`, `RB01_physical_capture_footprints_*`, `RB01_rescission_nonce_and_replacement_peers`, `RB02_policy_receipts_completion_and_disposition_peers` | Physical whole-document rollback and supplied peers/trace cases. Ledgers use actual decoded bytes. No physical first-write, removal or release qualification. |
| RB02 | `W24b_RB02_receipt_*`, `RB02_policy_receipts_completion_and_disposition_peers`, `W03b_W08_owner_serial_*`, `W34b_W35_disposition_scope_*` | Both directions at the owner receipt, serial, completion and disposition classifier. |
| G02 | `G02_W12_every_explicit_gate_*`, `R12_closed_switch_blocks_active_ordinary_planned_and_automatic_effects`, `G02_allowed_owner_exception_controls_are_handoffs`, `G03e_G03f_supplied_requests_*`, B-0b owner fixture | Supervisor refusals precede effect. Boot restart accounting has an attributed O control. OD-4 withdrawal and never-enrolled §B7.5 teardown are exercised at their actual O boundaries in B-0b. |

[D4 r3 witness allocation](UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md)

## Scratch mutants and tests

`nice -n 19 python -m tests tests.test_gateb_adapter tests.test_gateb_ledger tests.test_gateb_classifiers tests.test_gateb_lock tests.test_gateb_host` passed **108 tests in 28.497 s**. The classifiers exercised 243 principal observations and separately bound compatible causes for five terminal and 55 evidence-loss reasons. The store process-kill suite covers 33 modeled migration append forms and both policy-witness forms at four file/rename/parent cuts per form. R9 and the intent tests use supplied candidates for later proofs. B-1 exercised nine working implementation configurations through successive fixture and guard checks, including the initial fixture setup failure. Final evidence binds the files above.

All **31 scratch mutants** were killed. Each scratch copy carried one changed guard. The focused witness checks the named refusal or exact resumed effect at the discriminating boundary, including store readback.

| Guard removed or bypassed | Result |
|---|---|
| `transaction-gate` | Killed |
| `action-gate` | Killed |
| `automatic-gate` | Killed |
| `outer-switch` | Killed |
| `actor-before-apply` | Killed |
| `session-before-apply` | Killed |
| `descriptor` | Killed |
| `evidence-freshness` | Killed |
| `preflight-identity` | Killed |
| `earlier-attempt` | Killed |
| `intent-resync` | Killed |
| `target-instance` | Killed |
| `target-allocation` | Killed |
| `plain-admission` | Killed |
| `separate-filesystem` | Killed |
| `compare-tails` | Killed |
| `lease-target` | Killed |
| `append-predecessor` | Killed |
| `append-chain` | Killed |
| `canonical-envelope` | Killed |
| `expected-chain` | Killed |
| `intent-target` | Killed |
| `prior-bytes` | Killed |
| `serial-grammar` | Killed |
| `receipt-origin` | Killed |
| `switch-active-instance` | Killed |
| `canonical-ledger-locator` | Killed |
| `admission-session` | Killed |
| `unproved-readiness` | Killed |
| `policy-observation-size` | Killed |
| `unknown-transaction` | Killed |

## Evidence envelope and remaining routes

Read and exercised the lifecycle/descriptor boundaries, R13 owner inputs and ledger/peer persistence, faulted appends, proof-scope checks, and the allocated fixture classifications. Examined the bound D1–D6 contracts, producer contracts, B-0c review bindings, 0.28 and 0.42, and the normative 11i code and fixture helpers. Evidence is from isolated fixtures, with separate-filesystem topology, enrollment and later producers supplied at their seams. Genuine host topology, live enrollment and credentials, actual allocation mutations, real power loss, Model Suite exploration as a standalone run, and integrated B-2/B-4/B-5 and M/E behavior remain outside this envelope. All runs were local, without subagents, and left the worktree uncommitted.

Candidate 14 §5 routes the two policy cases above to the model and D4 owners. B-2 retains nonce/recovery-copy production, B-4 entry routing and actual wire integration, B-5a the first-write producer, and B-0d the closed protected transactions. Positive RELEASE, OD-5/SC-5 clearance and cross-family acceptance remain with their named owners and stages.
