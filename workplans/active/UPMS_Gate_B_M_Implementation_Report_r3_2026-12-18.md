# UPMS Gate B stage M implementation report, revision 3

18 December 2026 · Codex, OpenAI, AI · SSDP 7.2.1 · D4 implementation candidate and fixture evidence · `R/.dev/wt16m` · branch `upms-increment-16c-merged` · base `cfabe807732533f44a34fc270cc7f35badaef40e`.

Q-1 option (a) is implemented in the enrolled PREPARE producer. The installed upgrade command generates its PREPARE input on verified descriptors, and the enrolled integration tests use that producer. The positive authority endpoint is the durable INVENTORY append with an active PREPARED fence. Later-stage evidence and independent delta review remain open.

## Candidate content and authority

| Candidate path relative to R | SHA-256 |
| --- | --- |
| `R/.dev/wt16m/src/upms/gateb_entry.py` | `4faec6f143dbfa463ff090f637a6e5bfbddc02be14e34ac1d227d2d2f81c86ca` |
| `R/.dev/wt16m/src/upms/upgrade.py` | `895a2f0ed82fa3c0d645ff3039ae72239ada3ff2e121f6aa6ed61e0c1df1d05a` |
| `R/.dev/wt16m/tests/test_gateb_integration.py` | `160b62b82bb651f5a2e840c84d339521b883342c73154411cfccd1810ca2aba5` |
| `R/.dev/wt16m/tests/test_gateb_upgrade.py` | `99c0d25fcf415876b8027beaff9e8d98632b0425969b35aba515cbca1ce851a6` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r6_2026-12-18.md` | `e099c15661b7750b83e89815c91e540a751004fb61ce61a1845496ee6af151a1` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md` | `8b863386ad7099659d3aa35620bdd20b49ccca90aed3f19d11c9b9fc3a033e79` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r5_2026-12-18.md` | `aa0db9ddc740fb8423d9c32c03b101e87f42c382c5d2f7592f3292328b5752a3` |

| Pinned input relative to R | SHA-256 |
| --- | --- |
| `R/.dev/wt16m/AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `R/.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md` | `0e3811d0acebb75d4289170518310a9af5915bebd5e5166d2676512556cc6d73` |
| `R/.dev/wt16m/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `R/.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `R/.dev/wt16m/src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `R/.dev/wt16m/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `R/.dev/wt16m/src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `R/.dev/wt16m/src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `R/.dev/wt16m/src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `R/.dev/wt16m/src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `R/.dev/wt16m/src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `R/.dev/wt16m/src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `R/.dev/wt16m/src/upms/gateb_recovery.py` | `17c01b13c7ea3058911af7d5c42417e2849313028dfafab07b2f0438e0086f37` |
| `R/.dev/wt16m/src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `R/.dev/wt16m/ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `R/.dev/wt16m/tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `R/.dev/wt16m/tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |

The owner decision controls A-1 under ratified 0.42 and frozen 11i. Candidate 14 controls stage allocation. D1 r4, producer contracts r6 and witness table r5 are new proposals for delta review. Each has a predecessor hash and change map. The frozen owner tool, model, B-0b/B-1/B-2 code and tests, and predecessor workplans retain their base bytes. All edits are uncommitted.

## A-1 and repair outcomes

The instance has a single demand across live, stage and custody. For fragment size `u`, each future file of size `s` budgets `ceil(s/u)+1` fragments and one inode. The addition is the chosen namespace allowance. The file set consists of the canonical J/A/stage-marker files and one 32-byte nonce per outstanding persistent role. Each scratch allocation budgets its own outstanding nonce. The external ledger parent budgets one atomic replacement inode and enough space for the current canonical two-chain document plus every remaining pre-launch row through INVENTORY. New row widths follow the record codec, the captured bindings or retained registration, the ordinal and generation tuples, and a 78-digit upper bound on the descriptor-session field. A renewal accounts for intents already appended. Measured orphan storage contributes to prevailing usage.

The same acquisition uses `host.require_capacity` at five independent locations. Those are the instance via custody, verification, decompression, diagnostics and the trusted ledger parent. Plan and apply sample actual counters. The last apply snapshot is under ledger serialization, after confirmation and before publication. First and renewed nonce intent preflights remeasure the remaining scope. The canonical proof commits `[allocation, required_fragments, required_inodes, fragment_bytes]` in that order by allocation across the five checks. Availability counters remain current measurements outside the digest. A short or unreadable sample gives `prepare_capacity_unproved`. Missing or changed stopped identity gives `stopped_source_unproved`. The committed proof scope does not grant READER or allocation-using writes. B-5b and L3 own the full profile-scaled §B5 check at READER before the first allocation-using write. A failed READER check keeps ordinary use fenced pending the Gate A-backed ABANDON path. [Q-1](UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md) [Producer contracts r6](UPMS_Gate_B_B0c_Producer_Contracts_r6_2026-12-18.md) [D1 r4](UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md)

| Review repair | Disposition |
|---|---|
| F-10 | Met. The policy dispatch oracle receives a non-POLICY CONTINUE plan, observes no execute call and compares store bytes. M4 fails. |
| F-11 | Met. The real wrapped attestation rejects separately a distinct acquisition object with copied identity and a state with a different descriptor session. C9–C11 fail. |
| F-12 / A-1 | Met in the tested fixture scope. Short blocks and short inodes are exercised independently at all five locations. Late block or inode loss during apply, unavailable statvfs, and invalid fragment size refuse before publication. The last check after durability confirmation also refuses before the first writer cut. |
| F-13 / A-5 | See the per-subrow ledger and proposed r5 allocation below. W14a restores fresh stopped source, field isolation, the scratch negative and the conditional L4 reboot control at classifier scope. |
| F-14 | Met. The held boot-3 open advances only W04i boot intent and instance reopening/current state, including the state publication ID and operation. The test checks manifest bytes apart from the boot-state row, private state apart from those named changes, identical serial bytes, absent journal/readiness, and unmounted scratch. The disposition record remains the SC-1 supplied record. |
| A-6 | Met. Contracts §3 attributes the restricted reading to `gateb_entry._scratch_unmapped`, using B-0b mapper, sysfs and mountinfo primitives. |
| S-1 | Held at L4. The successor list records its two prerequisites. |

## Candidate 14 M exit

“Met” below refers to the recorded fixture evidence and its allocated authority boundary. Held remainder uses [D4 witness table r5](UPMS_Gate_B_B0c_D4_Witness_Table_r5_2026-12-18.md). An independent delta review is required for the M exit decision.

| Exit obligation | Status | Evidence or named holder |
| --- | --- | --- |
| One connected enrolled fixture, current helper and installed-path producers | Met | Actual owner authorization, S ENROLL, owner activation, fresh process, installed supervisor CLI and stopped PG16 fixture control bytes. L1 owns actual installation and mount qualification. |
| Both applicable actor orders, lock through sync/readback, fresh handoff observations | Met | W04f owner/S lock probes through readback and W04h owner-first and supervisor-first projections. Later protected actors remain B-0d/M2 and L3. |
| Mixed protocol | Met | Independent wrong-helper-version refusal with equal stores. L-act/M2 own stale installed actors at cutover. |
| Invalid owner plan once proof is withdrawn, stale or conflicting | Met | W10/P01/P03 on actual FIRST activation including both conflict orders. R14 later consumers remain M2/L3/L5/L6. |
| Same-digest proof where current producer and consumer both exist | Met | FIRST reconstructed through activation process/session change. POLICY and §B7.2 consume exact durable records. PREPARE checks current proof and demand. B-5b/L3, L4, L5a, L5b, L6 and Gate C own other proof producers. |
| W17 composed separate omissions | Met for available M decisions | Actual stale nonce receipt at reacquisition and supplied classifier controls. Gate A/L5a owns original and independent no-write, L4/L5b/L6 own every-copy/key provenance and L6 owns actual RELEASE. |
| B-2 plus B-5a composed rollback | Met | Real PREPARE and surviving J/A/stage fences, external ledger rollback, and independent scan of a discovered copy. B-5b/M2, L3 and Gate C own later trace. |
| §B6.7 W05/W06/W07/W33 and missing enrollment | Met at assigned scope | W05a/b, W06, W07a–h and W33 supplied-state classifiers. Missing owner line tested against surviving ledger. B-4 retirement/M2/L5b own genuine W33 and Gate A/L5a/L6 own later real cases. |
| Receipt durability, both authorization back-checks, serials without bodies | Met | Actual POLICY in both actor orders with exact receipt timetables. Wrong affected set and absent witness body refuse. RB02 verifies a surviving owner serial with a missing body. |
| W14/W16/W18 enrolled prepared route | Met | Actual fresh intent and renewal around nonce I/O, per-role and recreated-object generation controls, stale receipts and endpoint hold. Mixed topology, signed-device verifier and literal full equal-witness controls retain the boundaries below. |
| Enrolled instance negatives per D3 for early branches | Met | Enrolled actual early consumers, exact E23/E24/E25 and owner controls. W12 ledger lists the finer E2, B-5b/M2 and live successor boundaries. |
| E23 PREPARE through settled, ordinary held | Met | Installed CLI production preflight and append, J/A/stage projection and settlement. Ordinary use held after each. Supplied capacity predicate removed. |
| W12 settled-prepared positive through INVENTORY | Met | Actual pre-START absence and registration, then the public CLI appends INVENTORY under fresh exclusion from the durable prefix. Ordinary use remains held. |
| Endpoint after INVENTORY before READER | Met | Actual next command refuses before reader authorization or launch. READER/IMAGE/START supplied classifiers remain separate. B-5b/L3 own the positives. |
| W04 composed | Met | See each replacement/unlink/sync line below. True protected unlink/cleanup, later journals, requests and close readiness remain allocated to B-0d/M2 and L5/L6. |
| W10 composed | Met | Fresh first enrollment and valid ordinary entry after owner activation, plus lock, slot and exact FIRST back-checks. L6a owns terminal retention. |
| Independent adjudication of this candidate | Held | Cross-family delta review of the exact uncommitted r3 package, then integrator/owner disposition. |

## F-13 subrow ledger

Selector names in this section refer to `tests.test_gateb_integration.EnrolledHost` unless qualified. Fault injection occurs at the named fixture writer boundary. A process kill establishes the observed visible state and the next checked guard. It does not establish power-loss durability.

### W04 publication cuts

| Subrow | Publisher | Cut | Status | Selector or holder |
| --- | --- | --- | --- | --- |
| W04a | ledger PREPARED and settlement, policy | Before file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | After file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | After rename | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | After parent sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | File sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | Parent sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` and `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (ledger) |
| W04a | ledger PREPARED and settlement, policy | Before unlink | Held | L6a terminal chain retention. Append-only ledger has no authorized unlink. |
| W04a | ledger PREPARED and settlement, policy | After unlink | Held | L6a terminal chain retention. Append-only ledger has no authorized unlink. |
| W04a | ledger PREPARED and settlement, policy | After unlink parent sync | Held | L6a terminal chain retention. Append-only ledger has no authorized unlink. |
| W04a | ledger PREPARED and settlement, policy | Unlink parent sync fault | Held | L6a terminal chain retention. Append-only ledger has no authorized unlink. |
| W04b | A | Before file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | After file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | After rename | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | After parent sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | File sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | Parent sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (authority) |
| W04b | A | Before unlink | Held | B-5b/M2 and L6 authority projection retains its atomic replacement shape. Later qualification checks retention of the A file. |
| W04b | A | After unlink | Held | B-5b/M2 and L6 authority projection retains its atomic replacement shape. Later qualification checks retention of the A file. |
| W04b | A | After unlink parent sync | Held | B-5b/M2 and L6 authority projection retains its atomic replacement shape. Later qualification checks retention of the A file. |
| W04b | A | Unlink parent sync fault | Held | B-5b/M2 and L6 authority projection retains its atomic replacement shape. Later qualification checks retention of the A file. |
| W04c | J | Before file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | After file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | After rename | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | After parent sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | File sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | Parent sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (journal) |
| W04c | J | Before unlink | Held | L5a exact RESCIND/cleanup with Gate A and L6a/L6b release cleanup. |
| W04c | J | After unlink | Held | L5a exact RESCIND/cleanup with Gate A and L6a/L6b release cleanup. |
| W04c | J | After unlink parent sync | Held | L5a exact RESCIND/cleanup with Gate A and L6a/L6b release cleanup. |
| W04c | J | Unlink parent sync fault | Held | L5a exact RESCIND/cleanup with Gate A and L6a/L6b release cleanup. |
| W04d | stage marker | Before file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | After file sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | After rename | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | After parent sync | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | File sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | Parent sync fault | Met | `test_W04a_d_prelaunch_replacement_kills_and_sync_faults` (marker) |
| W04d | stage marker | Before unlink | Held | L6a/L6b actual closure and marker removal. |
| W04d | stage marker | After unlink | Held | L6a/L6b actual closure and marker removal. |
| W04d | stage marker | After unlink parent sync | Held | L6a/L6b actual closure and marker removal. |
| W04d | stage marker | Unlink parent sync fault | Held | L6a/L6b actual closure and marker removal. |
| W04e | nonce | Before file sync | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · `nonce-written` plus the zero-length `nonce-before-write` cut |
| W04e | nonce | After file sync | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · `nonce-temporary-synced` and `nonce-final-synced` |
| W04e | nonce | After rename | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · `nonce-renamed` |
| W04e | nonce | After parent sync | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · `nonce-parent-synced` |
| W04e | nonce | File sync fault | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · temp and final file `fsync` |
| W04e | nonce | Parent sync fault | Met | `test_W04e_enrolled_nonce_file_rename_and_parent_cuts` (nonce) · nonce directory `fsync` |
| W04e | nonce | Before unlink | Held | B-0d actual partial nonce cleanup. W16.3 refuses unlink at M. |
| W04e | nonce | After unlink | Held | B-0d actual partial nonce cleanup. W16.3 refuses unlink at M. |
| W04e | nonce | After unlink parent sync | Held | B-0d actual partial nonce cleanup. W16.3 refuses unlink at M. |
| W04e | nonce | Unlink parent sync fault | Held | B-0d actual partial nonce cleanup. W16.3 refuses unlink at M. |
| W04f | enrollment pending/active manifest | Before file sync | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | After file sync | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | After rename | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | After parent sync | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | File sync fault | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | Parent sync fault | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) |
| W04f | enrollment pending/active manifest | Before unlink | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) · `publication-…` journal clear |
| W04f | enrollment pending/active manifest | After unlink | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) · `publication-…` journal clear |
| W04f | enrollment pending/active manifest | After unlink parent sync | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) · `publication-…` journal clear |
| W04f | enrollment pending/active manifest | Unlink parent sync fault | Met | `test_W04f_pending_and_active_owner_manifest_and_unlink_cuts` (authorize/activate) · `publication-…` journal clear |
| W04h | readiness withdrawal and policy manifest | Before file sync | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | After file sync | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | After rename | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | After parent sync | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | File sync fault | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | Parent sync fault | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders |
| W04h | readiness withdrawal and policy manifest | Before unlink | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders · readiness withdrawal |
| W04h | readiness withdrawal and policy manifest | After unlink | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders · readiness withdrawal |
| W04h | readiness withdrawal and policy manifest | After unlink parent sync | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders · readiness withdrawal |
| W04h | readiness withdrawal and policy manifest | Unlink parent sync fault | Met | `test_W04h_enrolled_policy_withdrawal_and_publication_cuts` (owner-first and supervisor-first) and both `test_W04h_RB02_…` receipt orders · readiness withdrawal |
| W04j | boot readiness marker | Before file sync | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | After file sync | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | After rename | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | After parent sync | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | File sync fault | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | Parent sync fault | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) |
| W04j | boot readiness marker | Before unlink | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) · `ready-publication-failed-…` |
| W04j | boot readiness marker | After unlink | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) · `ready-publication-failed-…` |
| W04j | boot readiness marker | After unlink parent sync | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) · `ready-publication-failed-…` |
| W04j | boot readiness marker | Unlink parent sync fault | Met | `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` (ready) · `ready-publication-failed-…` |

B-0b's independent journal/private-state matrices also ran. Pending and active use `Owner.test_W04f_W02_owner_enrollment_cuts_and_independent_readback` and `Owner.test_W04f_active_manifest_and_private_state_publication_cuts`. Policy private-state, journal and finish use `Owner.test_W04h_owner_first_sampling_and_incident_publication_cuts` and `Owner.test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts`. Readiness uses `Owner.test_W04j_ready_file_and_parent_sync_kill_cuts` and `Owner.test_W04j_ready_rename_crash_visibility_and_observed_sync_failure`. W04g/OD-4 continues after E at L2. W04k remains E.b supplied with S-1 and genuine L4 disposition outstanding. W04l–o remain with B-0d/M2/L5b/L6 under r5.

### W12 early entry pairs

| Subrow | Pair | Status | Oracle or holder |
| --- | --- | --- | --- |
| W12/E01 | Startup PG absent | Met | Actual daemon command refuses launch before fallback or the first effect. |
| W12/E02 | Startup attach path | Met | The running detector fixture reaches the attach guard before either a DB connection or a start. |
| W12/E03 | Retired/staging startup sweep | Met | Direct stage sweep, settled and separately faulted prepared prefixes. |
| W12/E04 | Startup test-job sweep | Met | Actual scope gate, settled and separately faulted prefixes. |
| W12/E05 | Reconnect and serving dispatch | Met | Actual restore-opened and RPC. B-4 routing covers queued/watchdog checks. |
| W12/E06 | Standalone worker once and continuous | Met | Actual worker entry and guard/dispatch first-effect sentinel. |
| W12/E07 | Existing ordinary/sweep lane | Met | Both actual lanes under endpoint locks. B-4 covers the queued guard. |
| W12/E08 | In-place archive restore, stopped path | Met | Launch refuses in the common restore-work entry before sweep. |
| W12/E09 | In-place archive restore, running path | Met | Same common refusal before runtime branch. B-4 covers the busy-target gate. |
| W12/E10 | Distinct target | Met | Overlapping target refuses. Actual distinct success with source fenced is held at L3. |
| W12/E11 | Test/scratch restore | Met | No test-job work root, sweep or launch. |
| W12/E12 | Internal test sweeps | Met | Direct sweep and the B-4 retained final cleanup control. |
| W12/E13 | Physical corruption restore | Met | Actual physical restore and common work-root guard. Writer branch is held at L3. |
| W12/E14 | Physical standby restore | Met | Common launch gate before subtype dispatch. Actual standby path remains at L3 if in profile. |
| W12/E15 | Ordinary/image intake | Met | Actual in-process working-directory guard. The `ImageRefusals` class in `tests.test_gateb_upgrade` covers image intake independently. |
| W12/E16 | Restore repair/retired cleanup | Met | Retired cleanup and restore repair RPC, before copy or DB effects. |
| W12/E17 | Explicit archive and retry | Met | Archive run and reconcile separately. |
| W12/E18 | Archive scheduling and inventory | Met | Tick, inventory and real dispatch. |
| W12/E19 | Backup transfer and replica | Met | Replica tick, transfer parent and direct child, before spawn or transfer. |
| W12/E20 | Daemon maintenance workers | Met | Actual start-workers gate. B-4 has watchdog and mid-use controls. |
| W12/E21 | Delete and purge | Met | Deletion finish and purge tick, plus delete/cancel RPC. |
| W12/E22 | Key operations | Met | Rotate, destroy, wrapper reclaim and due rotation each refuse before key effects. |
| W12/E23 | Upgrade PREPARE | Met | Real PREPARE followed by projections, receipts and INVENTORY. Separate stopped-source and capacity failures hold. |
| W12/E24 | Prepared retry and capture | Met | Actual capture/verify refusal plus W44b pre-launch prefix. B-5b/M2/L3 own actual reader/image/start. |
| W12/E25 | Abandon entry | Met | Actual current-proof refusal on prepared prefix. Gate A/L5a owns the real RESCIND/ABANDON proof and effect. |
| W12/E26 | STARTED/selection/release/scratch | Held | B-5b/M2 & L3, L5b, L6 and Gate C. Real writer, selected release, and protected commands lack a lawful M prefix. |
| W12/E27 | Restore acknowledgement | Met | Actual RPC dispatch guard, before handler or credentials. |
| W12/E28 | Continuity attestation | Met | Separate actual RPC dispatch guard. |
| W12/E29 | Restore resolve/review | Met | Separate actual RPC dispatch guards. |
| W12/E30 | Repair and prepare-live | Met | Both actual RPCs and physical restore refusal before handoff. |
| W12/E31 | Backup status/inventory | Met | Actual RPCs and direct inventory. |
| W12/E32 | Backup config and disable | Met | Actual RPCs and direct disable publication guard. |
| W12/E33 | Direct copy recovery/return | Met | Actual copy recovery guard. |
| W12/E34 | Restore subprocess | Met | CLI restore-job refuses before spawn. Direct test-job entrance refuses separately. |
| W12/E35 | Owner entries and resumed starts | Met for early M | Actual W04f/h/j and SC-1, with B-0b/B-4 controls. E.b fresh installed gates, E2 protected resumed histories, L2 actual OD-4, L4 boot/DISPOSE and L5b close remain held. |

`test_W12_enrolled_entry_refusals_precede_effects` runs the settled-prepared matrix with no launch. `test_W12_early_entries_hold_at_each_prepared_projection_cut` crosses raw ledger, J, A, marker, missing/stale settled J and changed stage generation on the named early consumers. The installed D3 per-entry fault cross-product and any deeper guard masked by a legitimate early refusal stay at E2 or the named later consumer. `tests.test_gateb_routing.ProductionRouting` independently reruns B-4 direct, busy distinct target, watchdog and queued lanes.

### W14, W16 and W18

| Subrow | Status | Selector or holder |
| --- | --- | --- |
| W14a | Met at B-2 classifier | Fresh stopped source/scope crosses via `DecisionBoundaries.test_W14_W15_W17_registration_preflight_at_first_reacquired_and_renewed_intents`. E23 closes its acquisition before any intent. The conditional reboot control belongs to L4 per r5. |
| W14b | Met | `test_W14_W16_W17_W18_nonce_effects_and_inventory_under_one_reacquired_pin`: actual first acquired intent, one measured generation difference, capacity absent at plan and apply, new receipt. B-2 independently crosses inode, generation, FS, protection and PG system ID fields. |
| W14c | Met | `test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt`: exact renewal rejects saved stale session and lost capacity at apply, then redoes both syncs with current proof. B-2 independently crosses all five location fields on renewed intent. |
| W16.1 | Met | Main nonce selector, empty paths at BEGIN and before WRITE. |
| W16.2 | Met | Nonce kill selector, `nonce-written` and `nonce-temporary-synced`, exact complete temporary. |
| W16.3 | Met | Main nonce selector, recognized partial refuses before unlink, exact 9-byte survivor. Actual unlink held at B-0d. |
| W16.4 | Met | Nonce kill at `nonce-renamed`. Main nonce and W14c selectors verify later file and directory sync. |
| W16.5 | Met | Main nonce selector, unexpected final only. |
| W16.6 | Met | Main nonce selector, unexpected temporary only. |
| W16.7 | Met | Main nonce selector, simultaneous final and temporary. |
| W16.8 | Met | Main nonce selector, registered nonce deleted. |
| W16.9 | Met | Main nonce selector, registered nonce changed. |
| W16.10 | Met | Main nonce selector, extra temporary after registration. |
| W16.11 | Met at B-2 classifier and for the enrolled recreation negative | W14c and main nonce selectors recreate with same shim generation plus different inode, and with changed generation. Exact full tuple at `test_W16_W18_scratch_descriptor_loss_and_equal_witness_controls`. L1/L4 own real ext4 recreation. |
| W16.12 | Met | Main nonce selector, release and reacquire before first scratch intent, then positively register all scratch roles. |
| W16.13 | Met | Main nonce selector, restore the actually captured scratch-intent cut, see descriptor-loss hold and equal bytes under fresh acquisition. L4 owns actual reboot/disposition. |
| W18.1 | Met | W14c actual same-filesystem move and same inode upon return. Successful fresh renewal uses the original. |
| W18.2 | Held | L1 actual cross-filesystem rename. M fixture mappings share the underlying filesystem and cannot produce genuine cross-device rename semantics. |
| W18.3 | Met at fixture scope | Main nonce selector copies exact registered bytes into the wrong logical filesystem and sees a refusal. L1 owns actual cross-filesystem copy. |
| W18.4 | Met | Main nonce selector, registered live guard refuses the stage fd and accepts the exact live fd. Wrong scratch slot nonce also refuses. |
| W18.5 | Met | SC-1 boot-2 real owner fixture open publishes a higher current generation/changed filesystem. S observes the binding to old generation and holds `bound_scratch_requires_explicit_disposition` before the supplied record. L4 owns true reboot. |
| W18.6 | Met | W14c and main nonce selectors verify a recreated live directory has a genuinely different inode and holds. |
| W18.7 | Met | Main nonce selector refuses changed registered nonce on same directory. |
| W18.8 | Met | Main nonce selector uses generations 201–206 across all six roles, then crosses only live inode generation on the surviving pinned directory and compares protocol stores. |
| W18.9 | Met for measured negative, met at B-2 for full equality | W14c actually recreates during intent with equal and changed generation shim. Both cuts have a different real inode. Full tuple comparison uses the B-2 classifier. Kernel recreation remains L1/L4. |
| W18.10 | Met for measured negative, met at B-2 for full equality | Main nonce selector copies actual final bytes after registration, varies generation of a recreated inode and checks refusal. Full tuple comparison uses the B-2 classifier. Residual aliases remain possible under OD-6/7. |
| W18.11 | Met | W14c changes visible path while old descriptor is held, verifies its session rejects the replacement, then reacquires after returning the original. |
| W18.12 | Held | B-5b actual signed verifier and L4 device-number inequality. Qualified signed-history comparison is outside the pre-reader fixture endpoint. |

B-1's frozen `StoreFixture` also ran W04a for all 33 modeled append kinds, policy scopes, returned ledger sync failures, and the W04b/c/d projection and unlink matrix. These remain lower-boundary controls for later effect shapes.

The W44b witness is `test_E23_W04_W12_RB01_prepared_cli_and_projection_observations` and the main nonce/INVENTORY selector. It observes positive no-write before START, unknown on external ledger rollback or a discovered capture copy, retains that copy, and reaches INVENTORY only at the exact positive enrolled prefix. Physical-write trace evidence belongs to B-5b/L3 and Gate C.

## Mutation runs

Each row is one exact source replacement in a separate disposable copy, with the same committed fixture binding. Each failure was checked against the intended oracle. C11 reproduces Claude's M5. C9 and C10 independently cross its two predicates.

| Variant | Single change | Distinguishing result | Outcome |
| --- | --- | --- | --- |
| C1 | Bypass `host.require_capacity` in the capacity producer | Missing descriptor samples at the PREPARE plan. | Killed |
| C2 | Set demanded inodes to zero | Expected per-location inode demand. | Killed |
| C3 | Set demanded fragments to zero | Ledger byte reserve disagrees. | Killed |
| C4 | Skip instance descriptor | Exact five-descriptor ledger/instance/scratch matrix. | Killed |
| C5 | Skip external ledger parent | Exact five-descriptor matrix. | Killed |
| C6 | Skip decompression scratch descriptor | Exact five-descriptor matrix. | Killed |
| C7 | Report `stopped_source_unproved` for failed capacity | A short allocation must report the capacity reason. | Killed |
| C8 | Omit capacity tuple from canonical PREPARE payload | Independent canonical digest in E23. | Killed |
| C9 | Drop acquisition object identity predicate | Different acquisition with matching identity must be stale. | Killed |
| C10 | Drop descriptor session identity predicate | Same acquisition with changed descriptor session must be stale. | Killed |
| C11 / M5 | Disable the acquisition/session guard | Both independent F-11 selectors refuse. | Killed |
| C12 | Omit settled-PREPARED row from ledger reserve | Actual encoded model INVENTORY cut exceeds reserve. | Killed |
| C13 | Omit INVENTORY row from ledger reserve | Actual encoded model INVENTORY cut exceeds reserve. | Killed |
| C14 | Omit nonce payloads from capacity demand | Actual canonical projections plus three instance and three scratch nonce payloads. | Killed |
| M4 | Policy branch dispatches a non-witness plan | Wrong operation reaches execute and no refusal is raised. | Killed |

## Runs and sentinel

Run from `R/.dev/wt16m` with `R/.dev/env/bin` first in PATH and `PYTHONPATH=src`. Module and selector rows below use `nice -n 19 python -m tests`. The integration modules import frozen test helpers but did not select the protocol suite.

| Run | Result |
|---|---|
| `tests.test_gateb_integration` (whole module) | 29 passed in 1669.012 s. Exit 0. |
| `tests.test_gateb_upgrade tests.test_gateb_recovery tests.test_fixture_host tests.test_gateb_b2_classifiers tests.test_gateb_routing` | 115 passed in 325.257 s. Exit 0. |
| `tests.test_gateb_upgrade.UpgradeEntry` after adding live/scratch nonce bytes to refusal snapshots | 28 passed in 258.742 s. Exit 0. |
| Final enrolled W04h and W04j selectors, with both projection orders and the double-fault withdrawal | 2 passed in 63.066 s. Exit 0. |
| Final W14/W16/W18/W44b selector with the public CLI making the INVENTORY append | 1 passed in 484.366 s. Exit 0. |
| Fresh-boot/next-enrollment fixture order regression | 2 passed in 30.070 s. Exit 0. |
| W12 projection/binding cut selector | 1 passed in 61.679 s. Exit 0. |
| Four frozen B-1 W04a–d selectors in `tests.test_gateb_ledger.StoreFixture` | 4 passed in 9.304 s. Exit 0. |
| Six frozen B-0b W04f/h/j selectors in `tests.test_gateb_owner.Owner` | 6 passed in 131.127 s. Exit 0. |
| Fifteen scratch source mutations, using the same launcher and fixture binding | 15 killed at the named test oracles. |

The first integration run passed the new readiness selector but left its rebooted mount and boot state in the shared class fixture. Eight subsequent enrollment cases then refused that inconsistent fixture. W04j now runs on its own disposable host, as does SC-1. The full module rerun verifies the corrected isolation and the final public-CLI INVENTORY selector. The five-module regression was followed by a separate UpgradeEntry rerun after strengthening refusal snapshots. Preliminary runs exposed the SC-1 publication ID/operation bookkeeping, the unsupplied E25 ABANDON diagnostic, the initial literal A-encoding-width expectation, and the isolated detachment from ENROLL's existing ledger lease. Those oracles were corrected and rerun. The test changes did not alter the candidate's production code or the frozen inputs.

**Sentinel** reported zero real-host probes on the final fixture runs. No mutant log showed a sentinel violation. The launcher used the committed fixture binding on every run, including when using the frozen owner script in its fixture mode. All scratch mutation copies were removed and no `/tmp/upmspg*` remained.

## Fixture seams still in use

| Seam | Evidentiary boundary |
|---|---|
| Physical topology | The owner tool runs in fixture mode. Its mapper, boot, mount and generation files are fixtures. S uses fixture source/device stats, mount IDs, UUIDs, inode-generation observations and an external-FS comparison shim. F-13 varies generation independently per role and per recreated inode. Actual fixture file inode, regular-file bytes, namespace, syncs and ledger/projection compares run through the real readers and writers. All fixture directories share underlying storage. |
| Host policy and PostgreSQL | Dumpable/core-limit measurements and proc/sysfs data are fixture facts. Enrolled positives use the supported PG16 stopped control bytes written by local fixture `initdb` and the pinned configured PGDATA alias. Isolated control-file tests use constructed control bytes. No fixture postmaster launched on an M command. |
| Capacity negatives | Actual positive fixture counters come from `fstatvfs`. Negative controls reduce either counter, make the sample unreadable, or force a short result after durability confirmation. No positive PREPARE predicate is supplied. Namespace reserve needs live filesystem qualification at L1. |
| Controlled stops and losses | Owner/ledger/nonce writer kill and sync fault hooks and manual fixture snapshot rollback distinguish visible prefixes. Actual power-loss and real reboot remain at successor qualification. The explicit wrong-plan and stale-session unit controls cross only their named input. |
| Supplied state | SC-1 supplies only the exact owner disposition record at E.b scope. The separate W05–W07/W33, READER/IMAGE/START, ABANDON/RELEASE, nonce replay and full equal-witness controls use supplied prefixes or proofs at classifier scope. Actual producer and later-effect seams have the named stages below. |

## Successors and possible SERIOUS CHALLENGE

- B-5b/M2/L3 own full READER capacity, actual image/reader/capture/START, actual later R14 proof consumers, profile limits and capacity exhaustion at real writers. L1 owns measured real mount/identity, reproduction on the live host and validation of the stated namespace allowance on the target topology. L1 also checks the fixed mount root used by the restricted mountinfo reading (review N-2). PREPARE's counters are a point-in-time measurement. The selected allowance and arithmetic shape are implementation choices for review under Q-1. A physical metadata allocation or concurrent-space failure remains a writer or qualification result.
- B-0d/M2, E/E2, L-act, L0, L1/L2 and L4 own their fixture, reviewed install, owner policy, capacity and live qualification. OD-2, OD-5, swap-off, actual setup, and B-0d ratification are open. OD-4 on an authorized separate L2 instance remains after E. No live invocation was performed.
- S-1 before L4 requires an R13/producer-contracts amendment and the real owner-tool read of authority, journal and stage marker under its exclusive acquisition feeding `model.Container` in `snapshot`. The L4 witness must plan DISPOSE from the owner's own view. Verify the same observed fences for the owner's `_released` consumer at L6b. The separate every-copy/key proof is held under §B9.1/§B4.4 and OD-2. The owner tool and workplan were left frozen.
- Gate A/L5a owns RESCIND/ABANDON and separate original/no-write omissions. L5b owns actual scratch removal/close/overlap, and L6a/L6b own release/terminal/re-registration and cleanup. Gate C owns writable result, selection, and physical write with exact provenance. On the SC-1 route, L4 owns the genuine two-boot owner DISPOSE. The observed scratch boot is simulated. The projection from the supplied disposition record earns E.b credit.

No new SERIOUS CHALLENGE to Q-1 or 0.42 was established. Material review limits are the real filesystem qualification of the namespace allowance and the S-1 D4 gap already assigned to L4. The late-check unit initially revealed that its synthetic active enrollment had never opened the B-1 writer lease. The corrected oracle provisions that existing exclusion state as actual ENROLL already does, then checks zero protocol effects and equal store bytes. The capacity proof is scoped to phase data writes. Creation of exclusion files by the frozen helper remains its independent boundary. The earlier raw E25 control had supplied ABANDON along with PREPARE. Its genuine rerun reaches RESCIND and holds on missing ABANDON proof.

## Material findings, null envelope and variants

Material findings are the distinct capacity refusal, exact plan/apply demand, W04i changes in the held SC-1 boot, and the explicitly carried witness boundaries above. No sub-agents or external reviewers were launched in this turn. This is author evidence for the upcoming cross-family delta review.

I produced, executed and reviewed fixture publisher, admission, classifier and mutation results for the Candidate 14 M row and F-10–F-14. I examined the source and amendment deltas, the actual enrolled CLI/O→S route, reported early-entry and publication cuts, nonce identity controls, policy and rollback guards, and the negative capacity conditions. Material unexamined domains include production mount/device and ext4 metadata behavior, key residency and memory policy on a real host, real READER/full-profile capacity, signed history verification, post-START writes, true reboot and lawful owner DISPOSE, OD-4/OD-5 transitions, power-loss recovery, and later genuine release/adoption. Neither the full repository nor the frozen protocol suite ran.

The campaign used one source implementation baseline and 15 single-change source mutants (14 capacity and attestation variants and the policy dispatch reproduction). Each guard was chosen from the new contract, review findings or canonical size calculation. The ledger lists the fixture input cuts. No statistical fit, analysis selection or held-out dataset was involved. Initial assertion corrections and retests are identified with the affected runs. Scratch mutation worktrees were disposable.
