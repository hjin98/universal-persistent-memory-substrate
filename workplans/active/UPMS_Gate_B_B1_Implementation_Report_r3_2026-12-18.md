# UPMS Gate B B-1 implementation report, revision 3

18 December 2026 · OpenAI implementation · SSDP 7.2.1 · R is the repository root.
Baseline HEAD `82a2e40e21ff5bbf04c3661a0a978490c40d7be6`. Candidate evidence for Claude integration and review.

| Path relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_adapter.py` | `31a0beb59cb639893eaa11b24821d0b1e69f3a701a7167eee9f748ca7d66c4c8` |
| `src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `tests/test_gateb_adapter.py` | `3d5cc10be903e6d8ee787f4f3ace9674e35e2a63464de71c1b0158f5cfadb6f8` |
| `tests/test_gateb_ledger.py` | `6b81029c81abdb22b71b6c77246cc10f80e7938081047efe1fac84f5053a48e6` |
| `tests/test_gateb_classifiers.py` | `ca5b359db30af747a84c91d346cd9904a4162cb181f685418dcbcad223c130c1` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r4_2026-12-18.md` | `9fce7940e82e7b817bb66fecc6d04142818a6c21f130dbd0ce6d9b0216c425e2` |
| `workplans/active/UPMS_Gate_B_B1_R2_Claude_Delta_Review_2026-12-18.md` | `bc60675ac16873947d175ee40a01be06f7f53ba30f2d6db1609e7ecfa62fcbb5` |

| Repair | Disposition |
|---|---|
| MJ-A | Fixture tests verify manifest current and open-intent scope despite conflicting producer mappings, plus refusal for an open owner incident, an all-OK sample, weak or same-filesystem anchors, lost non-anchor pins, and receipt binding contradictions. Refusal tests compare the projection, chain and lease snapshots. |
| MN-A | The supervisor sampler refuses identities bound by surviving owner receipts. The lone-rollback test checks the loss hold before and after the refused sample and attempts replay of the earlier plan. |
| N-A | B-0b's descriptor session has no public pin accessor. The existing coupling remains for the next B-0b revision. |
| N-B | The shared-lifecycle exclusion is documented at the serial read. |
| N-C | W24a also covers unproved readiness, topology, serial, receipt-loss and projection holds in `test_W24a_supervisor_witness_precedes_holds`. Update the wording at the next D4 witness-table revision. |
| N-D | A forged witness after-state refuses before the lease. |
| T-1–T-4 | R13 r5 applies the four text repairs and binds the frozen r4 and Claude's delta review. |

| Scratch mutant | Result and discriminator |
|---|---|
| W2a | Killed by the missing intended opening. |
| W2b | Killed by the included unintended opening. |
| W2c | Killed by the forged producer scope. |
| W4b | Killed by admission of the sample during an open owner incident. The mutation clears the projected owner incident at the adapter boundary. |
| W4c | Killed by admission of the all-OK sample. |
| W6 | Killed by removal of the witness external-filesystem check. |
| W7 | Killed by the anchor from the wrong filesystem UUID. |
| W7b | Killed by the anchor with the wrong inode. |
| W8 | Killed by acceptance of a mismatched surviving receipt. |
| MN-A | Killed by acceptance of the replayed receipt identity after lone rollback. |

`nice -n 19 python -m tests tests.test_gateb_adapter tests.test_gateb_ledger tests.test_gateb_classifiers` ran 69 tests in 24.048 s, passing. The scratch campaign used each named fixture method and observed assertion failures for all ten one-change variants. The first scratch harness attempt stopped after W2a because the W2b replacement text had two matches. The narrowed harness retried W2a and ran all ten. No model mutation was needed.

The realized evidence covers local fixture storage, leases and witness scope. It leaves real devices, production durability, enrolled composition and independent review open. No possible serious challenge arose in the Part 0 repair.
