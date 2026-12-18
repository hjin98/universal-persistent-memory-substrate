# UPMS Gate B B-0c · Producer contracts

**Author** Codex, OpenAI, AI
**Status** D4 revision 8 candidate for cross-family review
**Date** 2026-12-18  
**Governing protocol** SSDP 7.2.1

## Revision 8 change map

| Bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md` | `c60e9c2f3cb95982b085abee6dad4d2321baae4c7de8520cd60de21c79e880e5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_E_Claude_Review_and_Exit_2026-12-18.md` | `cfb34d4d600da59e432945a4386171d8feb6a91ebbd0d0bff2b04b4b3894eff6` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md` | `19800baa41a9e6f3d6967b3c6715011ad6381df7d21174b3c9127285aec2571e` |
| `R/.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |

| Item | Location | Change |
|---|---|---|
| F-3 | §3 restricted disposition observation | State the unmeasurable hold for a mapped but unmounted or unverifiable slot and the hold for mixed mapped and positively unmapped scratch with an exact disposition. |
| N-6 | Inherited r7 §1.1 PREPARE capacity (Q-1), opening paragraph | Itemize two r7 wording changes. The envelope covers normal migration writes from PREPARE through INVENTORY (A-8). The per-file formula applies to the instance and each scratch allocation (F-15 gives the external ledger parent its own formula). |

## Revision 7 change map

| Bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r6_2026-12-18.md` | `e099c15661b7750b83e89815c91e540a751004fb61ce61a1845496ee6af151a1` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_R3_Claude_Delta_Review_2026-12-18.md` | `829d58bdd2a48e437a4f40c06b7e6f0b67727972060f78fd1fd9d481d0ed27ed` |

| Item | Location | Change |
|---|---|---|
| F-15 | §1.1 PREPARE capacity | Charge the growth of the visible ledger predecessor and a whole replacement at the same append. Retain one ledger inode and one namespace fragment. |
| F-17 | §1.1 PREPARE capacity | Distinguish the capacity sample from failures in pin and ledger-parent verification. |
| A-8 | §1.1 PREPARE capacity | State the independent POLICY append boundary and its writer failure behavior. |
| N-3 | Revision 6 change map | Itemize the inherited §1.1 stopped-source hold wording and the D1 r4 reference. |

## Revision 6 change map

| Bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r5_2026-12-18.md` | `c774fc000cd373a4a8dc92685fe366e5b92c7040079c7e8e543fa1a036f997d3` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md` | `0e3811d0acebb75d4289170518310a9af5915bebd5e5166d2676512556cc6d73` |
| `R/.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |

| Item | Location | Change |
|---|---|---|
| A-1 | §1.1 | Define the pre-launch file and ledger reserve envelope, measurements, refusals and the B-5b/L3 READER obligation. |
| F-12/A-1 | §1.1 S PREPARE row and citations | Change the hold wording to missing or changed stopped-source observation and update the D1 reference from r3 to r4. |
| A-1 | §4 PREPARE | Bind ordered per-allocation demand tuples in the canonical payload. |
| A-6 | §3 restricted observation | Attribute the unmapped-slot reading to M's actual reader and its B-0b primitives. |

## Revision 5 change map

| Bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md` | `2095ec2eb8a5d6214e1fc338571096a16a6cf9e45fd1996a8299920113f72089` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| `R/.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0b_R5_and_B2_R3_Claude_Review_2026-12-18.md` | `b7ccbd58db950cd74674d7c684acd9ea26e283d4b1768e8e2da1bf667192da12` |

| Item | Location | Change |
|---|---|---|
| A-4 | §§4–5 POLICY | Pin the canonical payload and incident identity. |
| F-2 | §4 PREPARE | Record the stopped-source payload and acquisition envelope. Capacity remains supplied pending A-1. |
| SC-1 | §3 | Add the restricted observation for exact owner disposition. |
| N-1 | §5 FIRST | Require the stopped-source measurement when live is nonempty. |

| Bound source path (repository-relative) | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14_Sol_Review.md` | `95cf496f7c175570d8df5c6e5bb51d8601296cb0af36a3895cb4783899a60bec` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_5.md` | `efb892bb085f1d207df29b5729db445b0e5ab2d75d38f9116f4999dc7482e49c` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md` | `62796b008ac5851847fd8a826eff352282c60047f3fda14860bb1da08f54f2cd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `src/upms/upgrade_image.py` | `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_2026-12-18.md` | `7f34b2dc3275f0f4487f95afb3abb0b269394683126f4976cf6ea12a9918646b` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` | `ebfca6818ed3a1beb9bedececfb7185aae3ed93af4e60af691bdd1b68d9083f1` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |

## Revision 4 change map

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r3_2026-12-18.md` | `bc336abbe9476270a8791cf525078041d8cb339a466ab67a1077a161b35cfc1c` |
| `workplans/active/UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md` | `4d210eb77984a75680b7ff7b553fd19e45d55e1a1c89273631f7cdc19b3ba1e7` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |

| Location | Change |
|---|---|
| §1.1 | Define stopped-source observation in-process and bind it to current pins, acquisition and consumer. |
| §5 FIRST and PREPARE | Require the corresponding §1.1 observation at the existing proof boundary. |
| §7 | Record the B-0d exclusion input and the next R13 erratum. |

## Revision 3 change map

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r2_2026-12-18.md` | `db51dffa1fca936802a5d76a0c049311f1ceb6aad3d2ba75f3f08094b8558d0f` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B2_Claude_Review_2026-12-18.md` | `d38a0152e45667572f96971f3e983eae74128acbbfc1ab221ca0b14fbd90fd10` |

| Repair | Location | Change |
|---|---|---|
| SC-3 | §3, Copy discovery | Bind every prospective copy path before writing via existing INVENTORY fields and the R13 grammar. |

## Revision 2 change map

| Review repair | Disposition and location |
|---|---|
| 1 | Applied in FIRST consumer, following R13 marker. |
| 2 | Applied in §2 B-5a producer and successor acceptance boundaries. |
| 3, 11 | Applied in §3 discovery, R13 names and W44a oracle. |
| 5, 6 | Applied in §§5–6 replacement and displaced-copy boundaries. |
| 15 | Applied in §5 RELEASE consumer and P08 successor allocation. |
| 18 | Applied in the model anchors in §§2–4. |

## 1. Measurement and identity boundary

Producer results are observations under the exact current lock and pinned allocation set. Bind their admissible use to the observed state, instance, active enrollment, attempt, cut and acquisition. Compare them again at the consumer's effect boundary. Digest identity and current admissibility are separate checks. A historical digest or authorization carries identity; the current producer supplies the measurement and scope. Later stages may use supplied values to exercise model classification only. [0.42:117–128, 171–176, 197–230, 257–266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L117) [model:181–194, 382–419, 479–549, 639–769](../../src/upms/gateb_protocol.py#L181) [candidate 14:134–156, 183–193, 281–286](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L134)

### 1.1 In-process stopped-source observation and PREPARE capacity

Use the live data directory held open on the measured instance allocation. Read `PG_VERSION` and `global/pg_control` in-process relative to that pin. Open the components without following symlinks and require stable, readable, expected-type objects on the pinned allocation. Check `postmaster.pid` for positive absence before and after the control-file observation. A present PID file holds, including an apparently stale or malformed one. Do not signal a PID or remove the file.

For PostgreSQL 16, check the major, control and catalog versions and the supported native control-file layout. Verify the CRC32C over the control record, the nonzero PostgreSQL system identifier and state `DB_SHUTDOWNED`. Bind the validated system identifier and stopped state to the pinned allocation identity and current acquisition for the consuming check. An unreadable or missing required file, unsupported version or layout, checksum failure, running or recovery state, PID residue, changed observation, or ambiguous path, type or identity holds. A missing PID file by itself supplies no stopped proof.

| Consumer | Scope and use |
|---|---|
| O AUTHORIZE and ACTIVATE (E35) | Under O's exclusive lifecycle acquisition, verify the setup-time persistent role inodes and current mount pins. Stage and custody are empty. All roots are checked for nonce, projection and recovery-copy residue, with only the checked setup formatter directory in scratch. For nonempty live require the stopped-source proof above. Empty live is separately observed and admitted for FIRST. Repeat the measurement during validation before publishing the pending or active owner line. The existing FIRST authorization and exact external ledger binding supply the record identity. |
| S PREPARE (E23) | Under the held lifecycle acquisition and PREPARE's cutover and runtime exclusions, verify the pinned live allocation and require the stopped PostgreSQL observation. Feed the measured identifier into the existing live directory identity and the stopped state into the current PREPARE proof. Recheck at PREPARE's apply boundary and the existing nonce preflight boundaries. Empty live cannot supply this proof. A missing or changed stopped-source observation holds as `stopped_source_unproved` before the first effect. |

The observation launches no child and uses neither `pg_ctl` nor `pg_controldata`. The source is initialized and stopped before enrollment for the M and L1 prepared trajectories. E23 uses the existing proof fields, authorization and entry ordering. FIRST and PREPARE follow D1 r4 and the entry boundaries in D3 r4. [0.42 §§B2.2, B3.2, B6.1, B6.3](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md) [D1 r4 FIRST and PREPARE](UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md#L99) [D2 r2 stable enrollment line](UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md#L56) [D3 r4 E23 and E35](UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md#L110)


**PREPARE capacity (Q-1).** The envelope covers the normal migration writes from PREPARE through INVENTORY. For the instance and each scratch allocation with fragment size `u` and the multiset of new file payload lengths `F`, require `blocks = sum(ceil(size / u) + 1 for size in F)` and `inodes = len(F)`. Each file has its own rounded payload, one namespace fragment of reserve and one inode. Existing allocations and files are reflected in available fragments and inodes. Temporary-to-final rename carries the same inode and contents. A replacement is budgeted while the predecessor still exists.

- **Instance** budgets the three persistent-role nonce files (32 bytes each, from the nonce encoding), canonical prepared J (JSON digest), A (canonical projection with authority digest, null phase intent and null retained intent) and the stage marker (JSON attempt ordinal). The projection writers write those exact canonical payloads to temporaries and rename them. At the first or renewed registration preflight, credit already verified projections and registrations. Reserve one nonce file for each unregistered binding, even when a matching file has already appeared.
- **Scratch** budgets one 32-byte nonce file separately for each of verification, decompression and diagnostics whose binding still needs registration. A bound intent already present on scratch consumes its initial row budget. A checked restart does not confer continuation authority on that scratch binding.
- **External ledger parent** samples the encoded current document length `V0`, which includes both chains and expected tails. Let `P` be `V0` plus the sum of the canonical row lengths and one comma per remaining normal pre-launch append before INVENTORY. Let `F` be `P` plus the canonical INVENTORY row length and one comma. The final append has the largest visible predecessor and replacement. Require `ceil(F / u) + ceil(P / u) - ceil(V0 / u) + 1` fragments. The subtraction credits the visible ledger already charged to the sampled counters. The `+ 1` budgets the temporary's namespace entry. Require one fresh inode because the publisher creates one temporary at a time and each rename replaces the previous ledger. Orphaned publisher files already consume available space.

  Reserve PREPARED with the verified generation set and six bindings when opening the attempt, prepared settlement, an initial or renewed intent and a registered record for each outstanding binding as applicable, and INVENTORY with the bound generation set. Record sizes use the actual codec, attempt ordinal, observed identity fields or retained registration, 64-hex-digit digests and nonces, and the maximum 78-digit encoding of a B-0b descriptor session (`2**256`) wherever a new session can occur. A subsequent renewal includes all appended intents in its sampled prefix and budgets the next route from there.

  Policy-chain appends fall outside the pre-launch envelope. A supervisor-first POLICY witness is dispatched independently of the normal migration route and writes through the policy path of the same publisher. The migration bound assumes a fixed policy chain after each sample. A later capacity check includes any intervening policy rows already visible in `V0`. A POLICY write or sync failure fails closed through its existing writer error path.

On PREPARE planning and again during apply, sample the allocation unit on each held descriptor and call `host.require_capacity` independently on the instance (custody pin), verification, decompression, diagnostics and the trusted external ledger parent used by the ledger store. Repeat at first and renewed nonce intent preflight. The adapter re-observes before effect under its writer lease. Require every demand to fit the unprivileged fragment and inode counters. An invalid or unavailable capacity sample or insufficient space refuses as `prepare_capacity_unproved` before effect. Pin and ledger-parent verification failures retain their observation diagnostics, including `target_allocation_unproved` for a path read failure. Missing or changed stopped-source identity retains `stopped_source_unproved`. The observation is a conditional bound, with filesystem overhead reflected in available capacity and a namespace allowance as above. It neither reserves physical space nor removes retained data to make room. A sync or write failure follows the existing writer error path.

**B-5b and L3.** Apply the full qualified-profile 0.42 §B5 bound at READER authorization, before any allocation-using write. This includes the independent object-count and byte bounds, failure-state amplification and per-allocation/profile demand. A failed READER check holds the existing PREPARED fence and ordinary admission pending lawful Gate A ABANDON. The pre-launch input does not qualify that larger envelope.

## 2. Target first-write observation

Bind the observation to the actual pinned target and intended write boundary, stable instance, active enrollment, exact attempt and cut and this acquisition. Revalidate immediately before use. B-5a builds the pre-START producer under §B6.3's independent durable witness with reviewed ordering. It reads A on instance independently of the ledger document on its separate filesystem.

| Observation | Source and model input |
|---|---|
| Positively absent before START | Return `()` for the exact positively verified never-written target when the effective head is PREPARED, A binds its exact digest and the ledger and other required projections prove its settled cut, with no STARTED row for the attempt. Either no phase intent exists or the exact duly synced START intent names this attempt and the current ledger tail as predecessor, and its append is absent. Require intact mutually consistent authority and store observations, active fences, independently established fresh-enrollment/target provenance excluding historical or foreign writes, and exclusive control of writer admission. The M, L1 and L2 first-attempt paths have this scope. |
| Unknown | Return `None` for every other B-5a cut, including unreadable or mismatched peers, possible foreign mutation, a raw or projected STARTED record, and WRITE authorization with no conclusive independent physical trace. Refuse producer handoff whenever the observed evidence requires a producer hold. |
| Present | At B-5a use supplied traces for classification. The successor writer and stopped-target observer must jointly define the exact first canonical mutation boundary and a conclusive physical trace or independent durable witness that survives each applicable crash and rollback. A complete read supplies the sorted distinct attempt set in `Container.migration_writes`, including any foreign attempt. Incomplete coverage holds at the producer. |

START's intent reaches stable A before STARTED can append. Later phases project ledger → A → journal → settled, and WRITE requires a settled projected STARTED with active fences and current IMAGE. Consequently, in the two PREPARED cuts above a WRITE could never have been authorized if the positive scope is established. The surviving STARTED authority distinguishes a lone ledger rollback from these cuts. If a raw STARTED append survives but the START intent is lost, the model holds. A raw STARTED append rolled back to the surviving intent still precedes projected and settled STARTED. A joint rewind of ledger and authority, or an out-of-profile authority restore, lies outside §B0.1/5. B-4 routing and the B-0d launch refusal exclude the legacy writer on the pre-launch path. Where any writer, retained trace or older target cannot be ruled out, the pre-START witness gives unknown.

**B-5a acceptance.** Measure a genuine pre-START absence from the real producer's durable inputs at its isolated boundary, with enrollment-dependent paths classified there and composed at M. Exercise both allowed shapes, including a supplied intent-only boundary until genuine START is available, and require unknown at every incompatible or unreadable cut. Exercise lost intent, raw versus projected START, surviving A under lone ledger rollback, scope substitution, possible foreign write, and conditional authorization versus observation. At M, positive absence permits the prepared-route nonce sequence before real INVENTORY. The physical post-START trace remains held for B-5b's START path and the Gate C real writer. Gate A retains its independent prior-cut no-write and original-admissibility proofs for ABANDON and RESCIND.

**Unknown at the consumer.** Round 11i holds on a settled PREPARED head, a pending START or ABANDON intent, or a STARTED head before a WRITE row when those guards are reached. It holds before prepared-route nonce registration after `settle_prepared`, and before INVENTORY, READER, IMAGE, START, ABANDON and WRITE as their applicable PROCEED paths require. Ordinary admission remains held, including on the unknown reconcile outcome. RESCIND independently requires `()`. The list extends candidate 14's short B-5a summary. After a WRITE row, unknown alone can no longer expose a foreign write at the model boundary. The successor producer must hold the affected handoff if that coverage is missing. Independent owner policy, authorized boot and exact owner disposition retain their own guards. [0.42:107–113, 197–201, 214–231, 266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L107) [model:181–194, 1181–1241, 1356–1375, 1394–1453, 1783–1868, 1989–1997, 2080–2120](../../src/upms/gateb_protocol.py#L181) [tests:2286–2459](../../tests/test_gateb_protocol.py#L2286) [candidate 14:189–191](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L189)

## 3. Recovery inventory and write-ahead intent

**Copy discovery.** Before creation, S registers prospective obligations in the durable prepared attempt. Bind every path by deriving the R13 stem from the independently verified owner enrollment and the exact PREPARE ordinal. The existing INVENTORY prepared digest and ordered generation tuple bind the attempt and exact scratch allocations. The fixed R13 suffix and role for each destination reconstruct the identical paths on restart, including verification, stage and diagnostics. Do not accept another path from the writer. Enumerate custody, stage and verified scratch allocations under namespace exclusion independent of ledger existence or attempt list. Enumerate all matching R13 sealed/partial/working and decompression staging names, including legacy forms, then correlate with attempts and each required PREPARE/settled/inventory/reader authorization. Include legitimate inventory obligations at verification, stage and diagnostic copy owners even when they are not a modeled capture-residue tuple. Probe expected paths as well as enumerating each source, with held descriptors, exact generations and positive observation of absence. Unavailable old mapping, unreadable path, ambiguous alias, unknown root or incomplete enumeration is a producer hold. An empty residue tuple requires a complete scan. Map actual custody residue to `Container.capture_residue` and actual staging attempt IDs to `Scratch.capture_staging`; retain independent inventory of other recoverable copies with their owners. Do not map a release, retirement or dispensation from unknown physical presence. W44a asserts `capture_residue_without_authorization` for a discovered attempt outside the effective PREPARED set. The model reserves `custody_residue_without_attempt` for surviving custody projections with no head. Record the 0.42 §B3.5 label as an owner-routed erratum for the next amendment. Preserve the exact model reason and the hold without cleanup or adoption.

**Restricted disposition observation (§B7.2).** The readiness-absent supervisor projection of an exact durable owner disposition is the sole consumer. Hold the shared lifecycle lock and the configured endpoint exclusions, verify the matching active owner line and ledger, and require a current clean policy sample. Keep the instance allocation pinned and completely enumerate live, stage and custody under namespace exclusion. Apply the reserved copy-name checks at all three roots and feed custody residue to `Container.capture_residue`. Failed enumeration, unreadable owner records and incomplete instance pins hold.

Scratch can be left unpinned only when M's `gateb_entry._scratch_unmapped` reader positively measures every slot as unmapped. It reuses B-0b host-reader primitives over the mapper device namespace, sysfs `dm/name` beneath `sys/block/dm-*` and mountinfo at or below each slot. Repeat the measurement under the same acquisition during validation. For each verified absence supply the 11i restart shape `mapping=None, directory=None, capture_staging=()`. Mapped scratch and unmeasurable mapping keep the full observation and its holds. A mapped but unmounted or otherwise unverifiable slot is an unmeasurable observation and holds. When an exact durable owner disposition exists and readiness is absent, a mix of positively unmapped slots and any still-mapped slot also holds. That projection remains held until a reboot yields the all-unmapped shape or B-0d provides its applicable successor path. The restricted observation grants no scratch custody, readiness, write or cleanup authority. Existing mounted observations and exact disposition checks continue to apply. [Owner reading](UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md) [Round 11i restart](../../src/upms/gateb_protocol.py#L2261)

**Redundant partial link** requires one held exact final inode with durably published final link, names still aliasing that inode, namespace exclusion and parent sync after exact unlink. Sole-copy, uncertain final publication, different object, lookup failure or OD-5 hold after selection prevents unlink. Where a modeled nonce temporary or a scratch removal would be protected, the B-0d gate precedes any effect. These are different boundaries. [0.42:156–176, 179–187](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L156) [model:181–194, 317–332, 1096–1116, 1181–1205, 1809–1813](../../src/upms/gateb_protocol.py#L181) [upgrade_image.py:124–161](../../src/upms/upgrade_image.py#L124)

**Intent publication.** After current `begin` and effect validation for START or a selection, publish the canonical exact record (kind, attempt, data, predecessor and digest) in A beside the current projected digest. Sync the file and parent before the ledger document can append it. Under a fresh observation reconcile only the exact saved row when the tail equals its predecessor, with exact fences and proof. Compare-and-append both tails. Re-read whether it appended already. With exact matching appended record and intent, update A and supersede that intent atomically, then project J and settle separately. Failures keep the fence across file sync, rename and parent sync. Surviving intent with older-than-required tail or mismatched row holds; surviving raw append with lost intent holds; surviving intent constrains the decision even after a lone ledger rollback. A model prediction cannot restore the physical writer's result. [model:1212–1311, 1394–1453, 2102–2147, 2223–2249](../../src/upms/gateb_protocol.py#L1212) [tests:1887–1992, 2250–2285, 3221–3242](../../tests/test_gateb_protocol.py#L1887)

## 4. Attestation content and current measurement

Canonical content for newly produced proof digests uses one versioned check-and-origin domain and canonical typed encoding: ordered arrays for tuples, deterministic maps with unique sorted keys, canonical ASCII JSON encoding as in the model record codec, and SHA-256 over those bytes. The proof payload is a distinct domain from record envelopes. Include stable instance, enrollment, attempt and exact cut wherever the check has those subjects, and check-specific durable scope and measured content references below. A later occurrence of a check name at a different scope builds a different claim. Durable lineage, filesystem/protection/inode generation and known nonce, exact write row, and setting-specific authorities are content. Current boot, mount and device numbers, lock/session identity, timestamps of remeasurement and receipt lifetime are observation envelope fields. Where the decision inherently binds a historical boot (such as close completion), that original boot is content. Signed historical device metadata stays in the signed artifact unchanged. The new session must remeasure the same durable claim and produce the same digest, using independently verified surviving source records or their lawful equivalent as defined by the same check. Reading a digest from its consumer is not reproducing it.

For S PREPARE, the same domain and version bind the instance, enrollment, attempt ordinal, exact current ledger tail in `cut`, and the ordered persistent and scratch allocation identities in `allocations`. Each allocation tuple contains role, filesystem UUID, protection kind and identity, inode, inode generation and object ID. Include the measured stopped live `system_identifier` and boolean `stopped`. Revalidate the pinned allocations, stopped source, the shared lifecycle acquisition, descriptor session, and cutover and runtime exclusions at each preflight. Lock and descriptor identities remain in the observation envelope. Include `capacity` as an ordered array of `[allocation, required_fragments, required_inodes, fragment_bytes]` arrays in the order `instance`, `scratch:verify`, `scratch:decompress`, `scratch:diag`, `external_ledger`. The required demand is §1.1’s independently checked result. Available fragment and inode counters are current observations outside the digest. Each replay of the saved plan must remeasure them and reproduce the same required demand.

For supervisor POLICY, hash the canonical JSON object with `domain="upms.gate-b.attestation"`, integer `version=1`, `check` and `origin` as model enum strings, `instance`, enrollment identity in `enrollment` (JSON null if absent), `incident`, exact ordered `affected` role-and-generation pairs and ordered `statuses`. Statuses correspond to swap, resume, hibernation, crash kernel, core pattern, dumpable and core limit. In supervisor-first order the affected set comes from manifest currents and openings with open intent. In owner-first order it comes from the durable owner incident. A supervisor-first incident ID uses 32 fresh random bytes in lowercase hexadecimal, stable within the acquisition and never reused. Refuse collisions with the policy chain or surviving owner receipts before append. For owner-first bind the published owner incident.

The producer verifies before populating model fields. Some model fields are deliberately empty, including check-specific `attempt` outside ABANDON and `selection` outside written-selection uses. Those are lookup shapes, not permission to ignore attempt or cut in producer validation. Bind IMAGE, READER, WRITE, IMAGE_GONE, ACCOUNT, TERMINAL and all selections to their actual attempt/cut. For ABANDON set the exact effective or canceled attempt required by 11i. For written selections compute `SelectionScope(attempt, migration_write.digest, exact selected aid-1)` from the pinned actually selected role. EXCHANGE and RETAIN produce the same historical proof identities at corrected-selection revalidation, with a fresh verified selection-scope envelope. Revalidation must check that cut, WRITE row and exact moved/retained allocations support the recorded identities, without hashing the change of envelope as a new identity. FORENSIC_GUARD measures the exact current guard and is pinned through apply. Never re-label a different attempt's payload or accept a different digest for one recorded scope. Two different digests claiming the same model lookup scope hold in both orders. A same-digest proof with wrong scope still fails. Change or loss of measured proof after planning invalidates the step before effect even if apply itself does not repeat the check. [model:241–302, 490–530, 639–769, 820–822, 1242–1294](../../src/upms/gateb_protocol.py#L241) [tests:1824–1886, 2011–2081, 2168–2249](../../tests/test_gateb_protocol.py#L1824)

## 5. Later proof consumers in 11i

For every **recheck** below, destroy the prior plan and receipt, then independently rebuild on process restart and session reacquisition. Do the same across a lawful reboot that can precede that consumer. Use the exact saved identity concurrently tested with absent, wrong scope, changed result, conflicting and withdrawn proofs. Supply process/boot scenarios only where lawful; other cases stay held. For **record/binding** uses assert acceptance of the actual binding and refusal of tampering without inventing another current attestation requirement. If a new command repeats a check with different scope it is a new claim. The model tests provide classifier oracles, including operation-specific reasons.

| Proof and canonical source | Rechecks at actual consumer (with saved-step rechecks through apply where recorded) | Record/binding consumers and allocation |
|---|---|---|
| FIRST · exact owner authorization, instance, identity, independently provisioned empty slot and observed clean initial prefix with O's current §1.1 observation when live is nonempty | S ENROLL checks the pending authorization and absence-of-prior-enrollment condition. O activation checks same FIRST after exact sole enrolled row. Reproduce original claim from O retained authorization and initial-slot evidence while verifying the legal changed prefix. | Active admission checks tuple/status. M real process/session activation, L1; reboot control successor only if a lawful pending prefix can survive qualification. Verify that the R13 marker still reflects the generation set after the pending and active publications. |
| IMAGE · exact signed admitted seal, encrypted content digest, domain, purpose, signer, recipient, cut and restart verifier's durable oracle | START planning/intent publication, intent append and its apply, START authority projection, WRITE precondition. Where recorded proof collector captures IMAGE, apply repeats it. | START/J/settlement after the checked A uses exact record/projection. B-1/M supplied; B-5b/M2 and L3 real, L4 actual reboot reconstruction at a genuine prepared capture consumer where reachable. Keep L4 outside §B9.7; use separate true intent/START trajectories for §B9.7 controls. |
| ABANDON · independent proofs at §6, exact attempt/cut and affected pinned original | Same digest before saved selection append and before selection authority projection, and apply at both cuts. Earlier attempt's digest refuses. | RESCIND first checks ABANDON for its precise scope and records it; rescission cleanup consumes canceled phase, exact bindings and J/A/marker state (1789–1807), without a fresh proof at cleanup. L5a Gate A-backed; a reboot case only with lawful exact prerequisites after reboot. |
| FORWARD · complete proved authorized result, current pinned original, attempt and WRITE row | At selection intent append and authority projection and their apply, exact result. | J then settled use exact selected/A/fence facts, as do later selection-dependent consumers. Held for authorized written-result producer and trajectory, live after applicable Gate C prerequisites. |
| CORRECTED · corrected result and validated plan, exact WRITE and pinned stage | Same as FORWARD plus exact EXCHANGE, RETAIN and current FORENSIC_GUARD at append, projection and apply. | Exact J/settlement and later record consumers. Gate C, outside current implementation. |
| RETAIN · exact original guard facts, authoritative exchange plan, original scope/cut | Retained-intent projection and settlement; EXCHANGE admission; corrected append, A projection and apply in current selection scope. | Retained intent guards future replacement and remains after release. Gate C. |
| EXCHANGE · exact authorized move and parent sync, durable slots and content | Corrected append, A projection and apply. | Matching slot-move/RETAIN/settled records gate corrected selection. Gate C. |
| RELEASE · exact selected aid-1 and durable selection and disposition/accounting chain, admitted release prerequisites including required settled/accounted cut | Release authority projection and its apply. With new A, settle, clear J, clear marker, then recheck through reconcile for ordinary `may_serve`, next-attempt PREPARE and DEENROLL, independently. Repeat across restart, new session and lawfully admitted reboot at each reachable cut. Mutable cleanup position controls admissibility independently of the stable identity. Do not hash the current availability of J/marker into the canonical claim. | Resolve exact release row and selected identity for downstream released operations. W07/W17/P08 real at L6a/L6b after OD-5 authorized implementation. Exercise DEENROLL at L6a. Allocate next-attempt PREPARE to a separate successor fixture leg at the L6 release boundary with active enrollment, no retained intent and fresh unbound scratch. Ordinary entry has its own witness. Keep all required fences or hold on mismatch. No RELEASE positive at M. |
| TERMINAL · owner exact terminal disposition, release lineage, no retained intent | Owner mark-enrollment-terminal rechecks TERMINAL at plan and apply. | Terminal status and retained ledger act as record at later entry; no new enrollment shortcut. L6a only. |
| READER and WRITE · authorized reader sinks and actual write-cut authority, respectively | Initial fresh issue, with applicable same-plan checks. There is no later positive admission that re-invokes either recorded check in these paths. | IMAGE/START bind `reader_authorized`; residue checks the reader row against prepared digest. Result selection binds exact `migration_write` row and cut, not a fresh WRITE authorization. B-5b/L3 and later authorized actual writable-result path. |
| REMOVE · exact measured gone paths, parent sync, reaped children, removal scope | Initial removal-fact plan after independent authorized physical effect; no positive same-digest REMOVE recheck at REQUEST. | REQUEST checks exact current role/generation, removal row, filesystem and record digest. Publication/close/disposition back-check request. B-4 retirement/M2 and L5b same-boot measured boundary; a reboot that loses the mapping is not the same witness. |
| DISPOSE and POLICY · O exact affected scope and every-copy/key proof; S exact incident and affected-set proof with seven measured statuses from §4 | Initial relevant check by its origin. A check on a different role/generation or incident is new. | `project_owner_disposition` appends exact O record; SEAL/RELEASE consume accounted obligations. Policy projection/taint/clear uses exact witness record and receipt, not fresh POLICY reproduction. B-0b/B-1/M/E.b; genuine L4/later, W24 included. |
| IMAGE_GONE and ACCOUNT · actual authorized, synced disposition; exact read-only or terminal mirror proof | Initial effect on lawful OD-5/accounting path. No separate later check of the earlier proof at SEAL/RELEASE. | SEAL consumes retirement evidence and closed scratches; RELEASE binds exact `accounted` record and independently runs RELEASE. L6a/L6b subject to OD-5/Gate C. |
| REREGISTER · O evidences fully released eligible replacement and exact release-head scope | O AUTHORIZE_REREGISTER runs a current proof for the proposed replacement. A later different replacement first makes its own fresh authorization. | S REREGISTER consumes unchanged exact O scope/digest. Nonce progression consumes captured binding under fresh PREPARE and fresh receipts, not the old REREGISTER proof. Genuine L6b held for the SC-5 owner decision on the O→S handoff before capture. |
| PREPARE, OWNER_CLOSE, CLOSE_RESULT, FORENSIC_GUARD | Fresh check when used; no historical proof digest in a model row for these checks. PREPARE uses the §1.1 stopped-source observation and runs again at nonce intent apply; OWNER_CLOSE/CLOSE_RESULT are independent at close/completion. FORENSIC_GUARD is current and pinned through that selection apply. | PREPARE B-2/M/L1, close successor B-0d/M2/L5b, forensic Gate C. Boot OWNER_CLOSE is a distinct source and scope from close by request. |

Consumer references [model:639–769, 1242–1453, 1566–1641, 1662–1707, 1783–1896, 1915–2220, 2355–2365](../../src/upms/gateb_protocol.py#L639), [model tests:1792–2089, 2168–2249, 3045–3107, 3399–3499](../../tests/test_gateb_protocol.py#L1792), [candidate 14:150–156, 281–294](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L150).

### Exact refusal oracles

| Boundary | Model reason when this guard is the first failing check |
|---|---|
| Same-scope distinct digests or explicit recorded RELEASE allocation/REMOVE generation mismatch | `conflicting_attestations` or `recorded_proof_scope_mismatch` respectively. A nonmatching attestation excluded by lookup does not necessarily reach the explicit scope-mismatch guard. |
| Explicit current proof absent or stale, including at applicable explicit `begin` | `current_proof_required` where the initial check runs. After a recorded-proof-bearing plan, generic `apply` checks produce `recorded_proof_revalidation_required`. |
| Pending FIRST activation, later nonce preflight or terminal manifest | `pending_enrollment_unverified`, `registration_preflight_revalidation_required` and `de_enrollment_proof_required` at their corresponding guards. |
| Saved intent append, written or ABANDON authority projection, START authority projection or WRITE's added IMAGE check | `phase_intent_revalidation_required`, `selection_revalidation_required` or `image_revalidation_required`, respectively. |
| RELEASE projection, settlement, cleanup or settled ordinary-admission proof | `release_revalidation_required` on the underlying decision and an ordinary entry that remains held. Distinguish this from `release_fence_lost_before_settlement` when the proof matches but a required fence is missing. |

Observe the planner/reconciliation refusal and the saved-step `apply` refusal independently where both exist. Record which check ran and which stage supplied its actual input. [model:490–530, 639–741, 897–918, 1297–1341, 1383–1439, 1937–1941, 2116–2120](../../src/upms/gateb_protocol.py#L490)

## 6. W17 decision boundaries

| Decision | What the producer must prove afresh | Discriminating witness and exit |
|---|---|---|
| Original admissibility at ABANDON | Exact pinned original, cut/registry and stopped-source admissibility under Gate A M4/M7, including admitted sealed oracle where required. Verify source identity independently of OD-7 continuity. | With genuine otherwise admissible no-write state, omit this proof alone before planning and withdraw it alone before effect, including before exact intent append and before A projection. Retain fence. B-2/M supplied, L5a real with Gate A. |
| No-write at ABANDON | Independent target trace/absence and absence of START row and START intent. Bind the same attempt and cut as original proof, with sources kept independent. | Prove original admissibility, withhold only no-write, then reverse controls and a genuine positive. Kill at durable selection intent before append and after append before authority; freshly reconstruct current evidence. L5a with Gate A’s independent no-write producer. The B-5a pre-START witness does not substitute for this proof. |
| Displaced-copy custody or disposition | Exact inventory for the displaced object and every destination, tied to old/new bound identities and authorization. Inventory keeps obligations when a replacement is permitted; completeness or exact disposition must be positively observed before a custody clearance or explicit `DISPOSE`/other authorized disposition. In a retired unavailable case the independently accountable copy/key evidence must be exact. | B-2 supplied and producer negatives, M any actual available boundary. L3 observe protected custody, L4 disposition for unavailable scratch, L5b measured disjoint removal and L6a/L6b actual authorized downstream disposition/replacement cases. Remove displaced-copy proof independently after lawful plan. For persistent roles keep the fence under open §B9.1 until the copy owners supply exact positive custody or disposition. For scratch, §B4.4 gives key-disposition evidence conditional on §B3.3 continuity and requires positive accounting for every copy, including an exact owner `mapping-unavailable` disposition where applicable. Absent the actual sources, hold W17c and dependent disposition or release. |
| Selected allocation at RELEASE | Same immutable selected aid-1/cut and durable accounting/copy/key proof under a fresh lock, with every current condition checked for that decision. | Start at an actual valid RELEASE plan, withdraw selected proof independently, require no effect; then exact same-digest positive at each later consumer in §5. L6a/L6b. |

Independently discard file/parent nonce receipts after process/session loss. L3 same-boot stop/reacquire and L4 actual reboot test obsolete receipts at the bound nonce consumer where lawful. W17 on post-release re-registration needs the separate eligible L6b authorization and binding. W17 labels a custody/disposition boundary and never adds a new model recheck. [0.15:44–73](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#L44) [0.42:122, 171–176, 214–223, 259–266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L122) [candidate 14:183–193, 282–294, 303–315](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L183)

## 7. Successor inputs

- **B-0d lock design.** Two configurations can name the same enrolled live allocation and use different sockets. Their endpoint-keyed `.cutover` and `.lease` locks can both succeed. The instance-bound ledger writer lease serializes appends while inventory and copy effects can still occupy separate exclusion domains. Carry an exclusion keyed to the owner's stable instance identity and shared by every enrolled S entry into B-0d's single lock protocol and check it before multi-entry M composition and B-5b writers. [Claude review, SC-2 residual](UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md#21-judgments-on-sols-three-possible-serious-challenges)
- **Next R13 erratum.** T-5's stage list omits `postmaster.pid`. A crashed stage can leave that name and hold inventory. The R13 owner should decide whether to list it as an exact stage regular file or state the hold explicitly. Revision 6 remains the inventory oracle for the B-2 tests. [Claude review, §1.2](UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md#12-text-verdicts)
