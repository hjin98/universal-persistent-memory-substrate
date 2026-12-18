# UPMS Gate B B-5a implementation evidence

18 December 2026 · SSDP 7.2.1 · D4  
Branch `upms-increment-16c-merged` at `ecbe8f5b075b0dfe5a4e57743b17f7d61ca2444f`. Paths below are relative to `R/.dev/wt16m`.

The upgrade route runs the permitted pre-launch transactions through the B-1 adapter. It stops before READER authorization. The installed owner tool stayed closed. Positive live no-write ABANDON stays held for Gate A and L5a. The readiness-absent case with verifiable current mounts passed in the supplied-owner-record fixture. Unavailable scratch is an open composition issue for L4, described below.

## Authority and file identity

Candidate 14 §§1–5 and the §3 B-5a row govern the scope. The upgrade clauses used were M2 and M8, M3 items 1 and 5, the M4 and M7 phase table, and the **B · durable encrypted custody** row in **D4 work and evidence amendments** of the 0.15 migration contract. The reviewed B-0c D4 witness rows govern credit. Round 11i supplies the decision oracles.

| Bound input | SHA-256 |
|---|---|
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r4_2026-12-18.md` | `acc5789b50b054d86c2eb289920c301d5f69f487c16d989d6c94b123bf3e7512` |

| B-5a file | SHA-256 |
|---|---|
| `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `src/upms/upgrade.py` | `491c721ab2429ef4006f8536f82e920f86fbedbf2bc290cc41d204bb1655761e` |
| `src/upms/gateb_entry.py` | `cf04cf8e75dc00792b3afda585b8bd19e97f3c5eb2100fffbfc4cf4741fdab4f` |
| `tests/test_gateb_upgrade.py` | `eb391abd1efdc9fd07bd3499b08255e9df343156634cabc502351a6b6fac9520` |

The earlier capture, image and custody implementations used for the regression and wire tests are `upgrade_capture.py` at `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c`, `upgrade_image.py` at `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826`, and `upgrade_custody.py` at `856617442918d37612764e55ca1ca303d0d145c8dc4eabf2950d125d6105d148`. B-1 adapter and B-2 recovery hashes are `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` and `7d66b1d1bc0d64768fc912169863ab6ad000bd87358fd4edd2e888e56e2dff5f`. The protected-module diff against HEAD was empty.

## Transactions and first effects

| Transaction | First effect | Gate and observation | Pinning test |
|---|---|---|---|
| E23 ENROLL | Exact external enrolled-row append | Existing pending FIRST route under B-4 and B-1. Both endpoint exclusions follow shared lifecycle admission. | Routing `test_W10_supervisor_enroll_checks_installed_switch_then_exact_pending_line` and direct busy-lock controls. |
| E23 PREPARE | External `prepared` append | B-1 `plan/execute` under held pins. The live observation includes the measured stopped PostgreSQL system identifier. Current PREPARE proof, clean policy and nonces are still mandatory. The positive fixture supplies the preflight attestation. | `test_E23_prepare_kill_then_exact_projections_and_early_launch_hold`. |
| E23 reconcile PREPARE | J, A, stage fence and settled append, one effect per invocation | B-1 plan and apply/readback. The next invocation reopens the exact peers and completes only the next effect. | Same E23 test. Kills after ledger rename and J rename, then verifies the three remaining effects and one prepared-settled row. |
| E24 prepared nonce and copy inventory | B-2 nonce registration first, then an INVENTORY append | The producer feeds measured positive absence to the adapter. The B-5a inventory case supplies the completed registrations and corresponding nonce files. The real upgrade entry plans and appends one INVENTORY. | `test_E24_inventory_from_supplied_registration_stops_before_reader`. |
| E24 READER retry, capture and ordinary image use | Reader authorization would be the first capture-prefix effect. Ordinary intake validates framing before import. | The frozen B-1 gate refuses READER. The existing capture entry checks LAUNCH before capture. Wire guards independently validate domain, cut, signer, recipient, seal and manifest at the fixture verifier. | E24 inventory retry, E23 direct capture refusal, and W41–W43 tests. |
| E25 RESCIND or ABANDON | Rescission append before the capture barrier, or no-write selection intent at a prepared settled phase | Select the action from the observed attempt. The adapter requires the exact Gate A proof and its applicable positive absence. Tests exercise the pending-intent and raw-append rechecks independently. | `test_FW02_unknown_holds_actions_with_otherwise_current_proofs`, `test_E25_ABANDON_withdrawal_and_start_barrier`, E23 installed-entry refusal. |
| E26 START and WRITE | A holds the exact START intent before its ledger append. WRITE would append authorization after settled START. | START and WRITE remain proof-scoped fixture controls. The actual B-1 publisher tests kill after synced START intent and after synced START append. The latter retry holds on unknown physical first-write state. Copy removal, exchange, credentials and release remain at their successor gates. | `test_F97_start_intent_and_raw_append_process_kills`, `test_FW01_F97_peers_across_start_and_write_cuts`, `test_F97_after_exact_disposition_distinguishes_write_authority_from_trace`. |
| §B7.2 exact owner disposition | One S append to the external ledger | Verified absent marker, observed pin topology, clean policy and active line, model scope and settled fences. B-1 validates and executes only the exact disposition step on this route. | `test_B72_exact_disposition_without_readiness_and_retry`, `test_B72_wrong_disposition_scope_holds_before_append`, `test_B72_missing_current_mount_keeps_allocation_observation_held`. |

The stopped reader supports the local little-endian Linux x86-64 PostgreSQL 16 layout. It checks the major version, control and catalog versions, CRC32C, nonzero identifier, unchanged directory and file observations, and PID absence on both sides. A scratch C offset probe against `R/.dev/env/include/server/catalog/pg_control.h` reported a 296-byte `ControlFileData`, CRC at offset 288 and system, version, catalog and state offsets 0, 8, 12 and 16. The file reader bounds the physical record to 8192 bytes. The fixture checks the standard CRC32C test vector. The durable absence path binds the first active PREPARE, exact settled A/J/stage peers, fresh target identity and the independent filesystem domains. When a matching START intent exists, the existing projection API confirms its durability. The observation and its adapter evidence recheck both stores and the same acquisition. A lone ledger rollback with surviving START authority yields the actual producer's `migration_write_observation_unknown` hold. With supplied positive absence, the same rollback surfaces `settled_prepared_projection_missing_or_stale`.

## Witness credit

| D4 witness | Test and realized credit |
|---|---|
| FW01 | `test_FW01_real_absence_and_supplied_presence` measures absence from the fixture's held target and independent store inputs. Control bytes, enrollment, topology and distinct-filesystem facts come from fixtures. A separately read fixture trace supplies presence at the model boundary and refuses `migration_write_without_authorization`. The control/peer, changed-target and capture-residue tests exercise real unknown production. |
| FW02 | Unknown holds START, ABANDON, WRITE, RESCIND, prepared-route registration, INVENTORY, IMAGE and ordinary admission where the otherwise-current proofs and bindings are supplied. The READER negative is a model control because the adapter's independent B-0d gate comes first. The owner boot and policy tests exercise independent model decisions and proof omission. Owner operations earn classifier credit. |
| F97a | Exact synced intent-only can admit the exact START append with supplied IMAGE. A parent-sync failure and an unknown target hold PREPARED. Process kill and reacquisition continue at the saved row. Supplied positive absence and exact dispositions reach `started_recovery_path_unproved`. |
| F97b | Raw and settled START with unknown physical observation hold at STARTED. Missing intent after raw append reaches the separate `phase_intent_missing_after_append` oracle. Raw append kill is followed by a fresh observed hold. |
| F97c | Durable WRITE authorization alone produces unknown physical first-write evidence. With the full exact scratch dispositions the supplied absence and unknown controls both settle the modeled prefix while ordinary admission remains held. |
| W12 E23/E24 and RB01 | Supplied enrollment and PREPARE prove real caller routing, append and projection/readback, typed holds on peer loss and an INVENTORY append with supplied registered inputs. M owns actual enrollment, capacity-qualified preflight, registration and composed rollback credit. |
| W12 E25 and W17 ABANDON/RESCIND | Explicit and revalidation refusals with supplied evidence. The saved intent append returns `phase_intent_revalidation_required`. The raw-selection authority projection returns `selection_revalidation_required`. Durable START with supplied current proof returns `no_write_abandonment_unproved`. Independent original-admissibility and no-write producer omissions and the lawful positive remain Gate A/L5a obligations. |
| W41b | `test_W41b_ordinary_test_and_physical_intakes_refuse_attempt_bytes` supplies a valid synthetic attempt envelope to ordinary and test archive intake plus the physical bundle input. Each refuses at framing or encrypted-copy validation before import. |
| W42a | `test_W42a_b_domain_and_purpose` signs with the archive-domain label using otherwise matching wire inputs. The attempt verifier refuses. |
| W42b | Same test, with the wrong signed/encrypted purpose and a valid signature. Manifest validation refuses. |
| W42c | `test_W42c_e_cut_recipient_and_signer` changes the expected exact cut. The signature check holds before decryption. |
| W42d | Same test, with an independently valid alternative signer on the same binding and recipient. The original signer's verifier refuses before decryption. |
| W42e | Same test, with an independently valid image for a different recipient, otherwise matching inputs. The original kit refuses before decryption. |
| W42f | `test_W42f_W43a_second_image_and_ciphertext_refuse_before_decrypt` validates a second image against its own seal, then refuses it against the one admitted seal. |
| W43a | Same test, with independent ciphertext corruption. The image binding refuses and the plaintext scratch remains empty. |
| W43b | `test_W43b_checked_manifest_digest_is_independent_of_ciphertext_digest` presents authenticated ciphertext with its valid envelope signature over a substituted manifest digest. The inner bytes fail the independently verified manifest digest before import. |
| §B7.2 E.b predecessor | Actual route and B-1 append with a supplied exact owner disposition and verified fixture mounts despite absent readiness. The interrupted file-sync attempt resumes once. Retry and ordinary admission stay held. Wrong scope and unavailable mount controls preserve the ledger. E.b owns the installed supplied-record witness. |

W41a and W42g–h follow B-5b/M2 and L3. The B-5a wire cases exercise the real pre-import guards on supplied specimens. Full capture, durable image pedigree, independently qualified restart import, unlock and key scrubbing remain separate successor evidence. B-5a tests trap process exec and the PostgreSQL launch helpers. The crash witnesses use fork and SIGKILL against only the fixture writer, then assert the next invocation's exact append or hold.

## Scratch mutant campaign

Each change was applied alone outside the repository. The unmutated controls passed. Thirty distinct B-5a mutants were killed.

| ID | Removed or substituted check | Oracle |
|---|---|---|
| M01 | CRC32C equality | Invalid control checksum refused. |
| M02 | `PG_VERSION` major | Wrong major produces unknown. |
| M03 | Control version | Wrong control version refused. |
| M04 | Catalog version | Wrong catalog version refused. |
| M05 | Stopped state | Running and recovery states refused. |
| M06 | Nonzero identifier | Zero identifier refused. |
| M07 | PID absence | Stale PID residue produces unknown. |
| M08 | Active enrollment status | Pending line produces unknown. |
| M09 | Exact target instance | Other-instance target produces unknown. |
| M10 | Restore serial/history exclusion | Surviving restore serial produces unknown. |
| M11 | External ledger filesystem | Same-filesystem report produces unknown. |
| M12 | Exact A | Stale authority produces unknown. |
| M13 | Exact J | Stale journal produces unknown. |
| M14 | Exact stage fence | Wrong attempt marker produces unknown. |
| M15 | No retained intent | Unexpected retained intent produces unknown. |
| M16 | START intent predecessor | Wrong predecessor produces unknown. |
| M17 | Intent durability confirmation | Failed sync produces unknown. |
| M18 | Signature domain | Wrong domain refused, also killed on the cleanup-corrected test rerun. |
| M19 | Signed manifest purpose | Wrong purpose refused, also killed on the cleanup-corrected test rerun. |
| M20 | Capture binding in signature | Wrong cut refuses before decrypt. |
| M21 | Signature verification | Invalid signature refuses before decrypt. |
| M22 | Recipient binding in signature | Alternate recipient refuses before decrypt. |
| M23 | Admitted ciphertext digest | Second image or corruption refuses at `image_binding`. |
| M24 | Inner manifest byte digest | Substituted digest refuses after authentication and before import. |
| M25 | Readiness-absent projection route | Exact disposition can reach its file-sync cut and can complete on retry. |
| M26 | INVENTORY action on a prepared retry | Expected INVENTORY append disappears and the real entry fails. |
| M27 | Target reread before handoff | Changed PostgreSQL system identifier produces unknown. |
| M28 | Ledger recheck at consumer | Superseded positive observation refuses at the next snapshot. |
| M29 | Residue attempt must match | Foreign attempt produces unknown even with READER recorded. |
| M30 | READER must authorize residue | Same-attempt unexplained residue produces unknown. |

## Regression and remaining obligations

| Run | Result |
|---|---|
| Archived HEAD with the B-4 fixture harness pasted into the scratch test tree. `tests.test_upgrade_source tests.test_upgrade_image tests.test_upgrade_matrix_db tests.test_migration_contract tests.test_gateb_routing` | 142 passed in 551.853 s. HEAD source and original routing expectations. |
| Candidate with the same existing modules, local PostgreSQL, tokenizer and E5 paths | 142 passed in 471.166 s. No difference in test totals or outcomes. The intentional enrolled busy-code change is covered separately by the revised routing assertions. The final copy-residue guard applies only in the enrolled observation path and was exercised in the final focused selection. |
| Final `tests.test_gateb_upgrade tests.test_gateb_routing tests.test_fixture_host` | 58 passed in 140.027 s. The fixture sentinel recorded zero unexpected host-path probes. |

All test selections used `nice -n 19 python -m tests` and the scratch host binding. The model and its test suite were held fixed and the protocol suite was excluded. The archived tree, mutant copies and temporary PostgreSQL clusters were removed.

| Owner stage | Open obligation |
|---|---|
| M | Real PGDATA-to-live identity binding throughout the ordinary, nonce and upgrade consumers, including the production layout. Complete the E23 PREPARE preflight with actual capacity and qualified scope, exact FIRST activation and the same pinned session through the real ordered projections, B-2 registration and INVENTORY. This change supplies the stopped-source measurement and the first-write observation. The fixture supplied PREPARE proof and nonce completion where stated. Repeat composed producer rollback and both actor orders. |
| E.a and E.b | Installed outer enablement and independently gated resumed entries. E.b repeats the exact supplied §B7.2 owner disposition and its refusal on the installed fixture. |
| L1 and L2 | Authorized fixture-to-live handoff for scoped pre-START absence, ready topology and prepared nonce controls on the separately eligible instances. |
| B-5b, M2 and L3 | Genuine READER, full capture and one-seal publication, durable image proof/reproduction, protected sink and custody controls, wrong-key and recipient restart paths, and a separately authorized real START trajectory. B-0d is a prerequisite for allocation-using effects. |
| L4 | Real two-boot §B7.2 and genuine prepared restart outside the §B9.7 cuts, durable proof reconstruction where consumed, and measured device inequality where W39b applies. |
| Gate A and L5a | Positive live no-write ABANDON stays held for Gate A. Independently omit the measured original-admissibility and no-write inputs, and verify the authorized live result through the exact saved consumers. |
| L5b, L6 and Gate C | Request-bound retirement and later disposition/release remain at their named gates. The actual canonical first mutation, physical target witness, and all post-WRITE foreign trace coverage require Gate C. |

### Possible SERIOUS CHALLENGE for L4

Ratified 0.42 §B7.2 allows an exact owner disposition with readiness absent across restart history. The installed fixture proves this with every current root independently verifiable. A second-boot cut with a current scratch mount unavailable instead holds `target_allocation_unproved`, even with exact owner authorization. The frozen `gateb_recovery._checked_namespace` requires all inventory roots, and Producer Contracts §3 requires a hold when coverage is incomplete. Round 11i's early disposition recheck can use unavailable scratch facts after loss and policy checks, but the same model view represents capture residue as a tuple. Supplying an empty tuple on a failed scan would claim absence without a measurement.

The L4 workplan needs to bind a lawful complete observation for its second-boot cut or route a restricted disposition observation through the D4 owner under candidate 14 §5. If the restricted observation needs a new model value or transition, it needs a model round and owner rebind. The missing-mount fixture is a refusal witness. It earns no L4 projection credit.

## Null envelope and variants

Examined scratch-target bytes, protocol decision inputs, B-1 apply/readback, real caller refusals, exact kills and retries, signed fixture-wire controls and named legacy PostgreSQL regressions. Supplied enrollment, mounted-device identities, optional preflight proof, reader and write traces are marked at their respective boundaries. Physical post-START observation, true owner policy/boot effects on a live enrolled host, qualified image capture/import, Gate A proofs, retirement, release and deployment are outside these results. No agents ran.

The campaign covered 30 distinct B-5a single-change mutants, with two reruns after improving test cleanup. Part 0 adds one distinct C11 lock-order mutant, plus one invalid initial C11 setup attempt that earned no credit. The unmutated states were HEAD, the initial and corrected B-4 harness, and four B-5a source states tested while settling the refusal oracles, checking the projection pins, tightening the readiness-absent topology checks and adding the independent capture-residue guard. Tests and reports remain uncommitted.
