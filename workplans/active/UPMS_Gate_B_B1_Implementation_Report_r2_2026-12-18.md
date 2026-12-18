# Gate B B-1 implementation report, revision 2

18 December 2026 · OpenAI implementation · SSDP 7.2.1  
Base `b641fb18cd224612f7673350bf81bcac00ca922a`. R denotes the repository root in artifact paths. The deliverables are uncommitted for Claude integration and delta review. The review verdict was PASS with repairs. This report records the implementation response and fixture evidence. [Claude review](UPMS_Gate_B_B1_Claude_Review_2026-12-18.md)

## Bound files

| Path | SHA-256 |
|---|---|
| `R/src/upms/gateb_adapter.py` | `6c289c3b00acc806e30fb85fd219c5ec2a2fa8de4caefdae9e01b2ded082a272` |
| `R/src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `R/src/upms/gateb_owner_records.py` | `50eb29f564518765ed747402fd981a4de82c475e97ab0c2c230aaa30c86ea8c3` |
| `R/tests/test_gateb_adapter.py` | `74ebdb7fed1e8fb6783b367ca735dc45530fb36f0fa67af43f6fa218e0b4e1a9` |
| `R/tests/test_gateb_ledger.py` | `6b81029c81abdb22b71b6c77246cc10f80e7938081047efe1fac84f5053a48e6` |
| `R/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r4_2026-12-18.md` | `9fce7940e82e7b817bb66fecc6d04142818a6c21f130dbd0ce6d9b0216c425e2` |
| `R/tests/test_gateb_classifiers.py` | `ca5b359db30af747a84c91d346cd9904a4162cb181f685418dcbcad223c130c1` |
| `R/src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `R/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `R/workplans/active/UPMS_Gate_B_B1_Claude_Review_2026-12-18.md` | `ca75d62a63b0d4710a4d90f114c790f5df43061f3d4f0b7f88167d21d0eab4c1` |
| `R/workplans/active/UPMS_Gate_B_B1_Implementation_Report_2026-12-18.md` | `d3a8dfafb8f5f45a2cc7793340b21ee8186f072c40729c9f7c5797b2ff4ce264` |

## SC dispositions

- **SC-1 · Applied as a local D4 repair.** R13 r4 binds its frozen predecessor and aligns the safety-witness handoff with D1 r3, D2 r2 and 0.42 §§B3.3 and B7.2. Under the same S lifecycle acquisition, the witness-only observation uses the trusted manifest scope, a revalidated instance filesystem anchor, both intact chains in the independently bound external slot, and a fresh scoped violation proof. It calls only the 11i supervisor-first branch with readiness unpopulated. Its `None` conveys no verified absence. A fresh, complete observation is required for admission and every other effect. Fixture tests append one four-field row while readiness, topology, generation history, a missing witness peer, or the authority projection is held. With an owner journal in flight, planning and execution hold and all supervisor stores remain unchanged. [R13 r4](UPMS_Gate_B_B0c_R13_Interfaces_r4_2026-12-18.md)
- **SC-2 · Review disposition adopted.** A broken migration chain with an intact policy chain remains the evidence-loss hold `ledger_missing_or_chain_broken`. §B6.2 requires a valid whole-document compare-and-append and 11i has no exit from the hold. A supervisor-sampled violation may be unrecorded while it stands. Any future supervised resolution must treat every generation as policy-uncertain and resample. [Claude SC-2](UPMS_Gate_B_B1_Claude_Review_2026-12-18.md)
- No possible SERIOUS CHALLENGE remains from these two cases.

## Review repairs

| Item | Disposition and witness |
|---|---|
| MJ-1 | **Applied.** `test_W02_replan_rejects_altered_fields_before_writes` changes the after-state, recorded and selection proofs, role, generation and preflight independently. Reconciliation also checks the stored generation against the rebuilt plan. `test_W02_replan_refuses_removed_owner_receipt` removes a prior supervisor witness receipt after the next sample is planned. Every refusal checks the exact ledger and projection bytes and lease presence or identity, timestamps and bytes. Deleting the exact `current == step` guard (R10) lets the forged after-state through and fails the test. |
| MN-1 | **Applied.** `test_G02_relabelled_plan_hits_execute_and_validate_gates` distinguishes both gate refusals. `test_G03_partial_nonce_cleanup_is_held` reaches the real model cleanup step on a supplied prefix and confirms the adapter's no-write refusal. |
| MN-2 | **Applied.** `test_W04_pre_effect_resyncs_visible_ledger_and_projection_peers` observes and faults the ledger file and parent before a dependent projection, then the journal and marker files and parents before a dependent append. The intact plan retries after successful sync. |
| MN-3 | **Applied.** `test_W04_adapter_rejects_inconsistent_post_effect_observation` and `test_W04_document_refuses_inconsistent_post_rename_readback` isolate the two comparisons after the real publication. |
| MN-4 | **Applied.** Authority and journal parents are compared against the held custody pin and marker against the held stage pin, using both device and inode via `samestat`. The tests hold the inode constant and substitute a different device, including a paired authority/journal substitution that still agrees internally. |
| MN-5 | **Applied.** `test_W02_scratch_mapping_filesystem_must_match_owner_generation` changes the producer's filesystem UUID under the same manifest generation. |
| MN-6 | **Applied.** `test_D1_explicit_reconciliation_and_specialized_owner_operation_inventories` lists the explicit, reconciliation, and owner inventories independently, covers intent and close aliases, exercises specialized producers, and checks the gated actions, owner handoff fences and safety exemptions. An unclassified addition fails the enum comparison. |
| MN-7 | **Applied.** `test_W05_W06_W12_prepared_model_entry_prefixes`, `test_W07_P08_release_proof_at_every_cleanup_and_ordinary_cut`, `test_P05_P07_written_intent_current_proofs_and_named_apply_refusals` and all of `test_gateb_classifiers.py` earn model-level classifier credit. `test_W12_allocated_entry_branches_share_model_fences` is one model fence check repeated for 29 labels. The RB01 sweep checks store round-trip fidelity and removes the duplicate outcome comparison. A separate RB01 oracle rolls back a supervisor-first append before owner projection and requires the same serving outcome as the independently constructed crash-before-append state. |
| MN-8 | **Applied.** Restart accounting is exercised through public `reconcile_one` with the switch closed, real fixture files and supplied verified absence. It offers only the owner handoff. The §B0.5 withdrawal and §B7.5 never-enrolled teardown positives live at the B-0b owner boundary in `test_W09a_G04_restore_withdraws_before_event_and_leaves_backing` and `test_W40a_G04_exact_never_enrolled_teardown`, respectively, in `R/tests/test_gateb_owner.py`. |
| MN-9 | **Applied by naming.** B-1 projection writers reserve `.upms-b1-{authority,journal}-<24 lowercase hexadecimal digits>.tmp` at custody and `.upms-b1-marker-<24 lowercase hexadecimal digits>.tmp` at stage. B-2's recovery-copy discovery can omit exactly those role/name pairs using `is_projection_temporary`, without a directory sweep or a new mutation at entry. These names cannot match the R13 recovery-copy or recognized legacy forms. The process-kill test leaves one real temporary at each pre-rename cut tested, verifies the exact scoped exclusion and refuses exclusion at the wrong root or for an extended name or a recovery copy. Normal publication can retry with the stale temporary present. B-2 wiring is a later stage. |

## Mutants

The published tables identify the source changes by guard. The scratch patches were reconstructed from those descriptions against revision 2. The review table lists 13 surviving IDs despite its prose subtotal of 12. Each scratch copy carried one changed guard. Focused cases checked the named boundary on each expected kill. The three equivalence candidates ran the complete adapter and ledger suites (56 tests each on the final baseline). A kill required a collected test to fail at its boundary, with syntax and imports verified. The 31 original labels all killed. Of the 13 review survivors, 10 killed and three survived with effect-equivalence arguments.

| Review ID | Guard changed | Final result |
|---|---|---|
| R03 | Remove the transaction gate in execute | Killed |
| R04 | Remove the operation gate in validate | Killed |
| R06 | Remove the exact intent equality check at append | Equivalent for permitted effects. 11i builds the append from the exact retained intent, and the full re-plan comparison binds that successor before publication. |
| R08 | Remove the first owner-publication check | Equivalent for permitted effects. Valid shared lifecycle exclusion prevents an owner publication during this read, and the surviving check still holds before a model handoff. Earlier parsing can change which refusal is reported for concurrently present bad inputs. |
| R10 | Delete the full-step re-plan equality check | Killed |
| R12 | Remove pre-effect ledger durability confirmation | Killed |
| R13 | Remove pre-effect projection durability confirmation | Killed |
| R14 | Disable the conditional owner open/successor gate | Killed |
| R15 | Remove the single-append shape assertion | Equivalent for permitted effects. For a revalidated 11i step, the model transition and exact re-plan already fix the one-chain, single-record append and unchanged projection. Both tails and the record predecessor are also checked by the store. |
| R16 | Remove scratch filesystem validation | Killed |
| R18 | Drop the supervisor post-effect comparison | Killed |
| R19 | Drop the individual document readback comparison | Killed |
| R20 | Drop the custody session-pin comparison while keeping the two custody parents internally equal | Killed |

| Original guard label | Final result |
|---|---|
| transaction-gate | Killed |
| action-gate | Killed |
| automatic-gate | Killed |
| outer-switch | Killed |
| actor-before-apply | Killed |
| session-before-apply | Killed |
| descriptor | Killed |
| evidence-freshness | Killed |
| preflight-identity | Killed |
| earlier-attempt | Killed |
| intent-resync | Killed |
| target-instance | Killed |
| target-allocation | Killed |
| plain-admission | Killed |
| separate-filesystem | Killed |
| compare-tails | Killed |
| lease-target | Killed |
| append-predecessor | Killed |
| append-chain | Killed |
| canonical-envelope | Killed |
| expected-chain | Killed |
| intent-target | Killed |
| prior-bytes | Killed |
| serial-grammar | Killed |
| receipt-origin | Killed |
| switch-active-instance | Killed |
| canonical-ledger-locator | Killed |
| admission-session | Killed |
| unproved-readiness | Killed |
| policy-observation-size | Killed |
| unknown-transaction | Killed |

## Results and null envelope

```sh
nice -n 19 python -m tests tests.test_gateb_adapter tests.test_gateb_classifiers tests.test_gateb_ledger tests.test_gateb_lock tests.test_gateb_host
```

Final fixture run **122 tests in 28.664 s, OK** (exit 0), using the repository environment with `PYTHONPATH=src` and an isolated temporary root. The realized results and prepared gate evidence cover the adapter, both chains and tails, owner wire inputs, gated handoffs, supplied classifications, and process-kill or returned-error persistence on fixture files. Filesystem separation, physical topology, mapping absence and proof inputs were supplied at their producer boundaries. The standalone protocol and B-0b owner suites, real host operation, physical power-loss durability, B-2/B-4/B-5 wiring and composed M/E qualification remain outside this evidence. No agents were used.

Four working code/test configurations were exercised. An initial 110-test run and focused reproduction exposed a stale reference to the moved restore serial. After correction the 121-test checkpoint passed. A subsequent configuration strengthened the parent-sync and custody-pair tests and ran the 44 mutants. The final configuration narrowed the witness readback and boot inputs and added the RB01 rollback oracle and public restart handoff control. It passed the full run and repeated all 44 single-guard mutations on the bound files, for 88 mutation executions across the two baselines. Named review survivors and the original 31 guard labels fixed the mutation inventory before either campaign.
