# UPMS Gate B B-0c · R13 interfaces

**Author** Codex, OpenAI, AI
**Status** D4 revision 7 candidate for cross-family review
**Date** 2026-12-18  
**Governing protocol** SSDP 7.2.1

## Revision 7 change map

| Bound input | SHA-256 |
|---|---|
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md` | `2095ec2eb8a5d6214e1fc338571096a16a6cf9e45fd1996a8299920113f72089` |

| Item | Location | Change |
|---|---|---|
| A-3 | `policy_receipt` | State both round 11i publication orders. The owner tool already follows these orders. |

## Revision 6 change map

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |
| `workplans/active/UPMS_Gate_B_B2_Claude_Review_2026-12-18.md` | `d38a0152e45667572f96971f3e983eae74128acbbfc1ab221ca0b14fbd90fd10` |

| Repair | Location | Change |
|---|---|---|
| T-5 (MJ-1) | Recovery-copy names and attempt identity | Freeze the nonce names and the closed per-root non-copy list. |
| SC-3 | Recovery-copy names and attempt identity | Derive all three additional copy destinations from the same stem. |

## Revision 5 change map

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r4_2026-12-18.md` | `9fce7940e82e7b817bb66fecc6d04142818a6c21f130dbd0ce6d9b0216c425e2` |
| `workplans/active/UPMS_Gate_B_B1_R2_Claude_Delta_Review_2026-12-18.md` | `bc60675ac16873947d175ee40a01be06f7f53ba30f2d6db1609e7ecfa62fcbb5` |

| Repair | Location | Change |
|---|---|---|
| T-1 | One lock helper, witness precondition 2 | Include identities bound by surviving owner receipts. |
| T-2 | One lock helper, witness precondition 3 | Revalidate every descriptor-session pin. |
| T-3 | One lock helper, witness result | Limit the returned State to the effect that produced it. |
| T-4 | Recovery-copy names and attempt identity | Exclude exact role-scoped B-1 publisher temporary names. |

## Revision 4 change map

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md` | `1439640f9b1801a4267aadb782f92f31f150f762a5df97ed936f95412d35030a` |
| `workplans/active/UPMS_Gate_B_B1_Claude_Review_2026-12-18.md` | `ca75d62a63b0d4710a4d90f114c790f5df43061f3d4f0b7f88167d21d0eab4c1` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |

SC-1 changes the readiness handoff in **One lock helper** and adds the restricted witness observation and publication rules directly below it. This implements the ordering in D1 r3 and D2 r2 and in 0.42 §§B3.3 and B7.2.

| Bound source path (repository-relative) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r2_2026-12-18.md` | `bdf42b90d6ce926f19412f4713553641ca751a929727b7fabcee5b786feff1a1` |
| `workplans/active/UPMS_Gate_B_B0c_R2_Claude_Delta_Check_2026-12-18.md` | `1de8cee85f269eaa247c02889aace33a9016185e3cf0a0f3a324216378d8a0a3` |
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
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `src/upms/restore_command.py` | `c2a96130d913093e6cb9145e505cf55779f770cbbfc9e944af7d79bf17ce8de2` |
| `src/upms/daemon.py` | `46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_2026-12-18.md` | `e489698e2b915218eecc913f6a2aa9a9befe1fcd7e74b1301ac19af8625acb07` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` | `ebfca6818ed3a1beb9bedececfb7185aae3ed93af4e60af691bdd1b68d9083f1` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD7_Reregistration_2026-12-17.md` | `4e605c4f85740c0115d5e5160190103906a30c5ae0cda388631605dc12cc2766` |
| `src/upms/upgrade_capture.py` | `d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f` |
| `src/upms/upgrade_image.py` | `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826` |

## Revision 3 change map

- N1 · Limit the installed outer switch to enrollment and S admission. State the closed-switch owner and boot rules.
- N2 · Map the readiness reader's three observations at the lock/helper boundary.
- N3 · Require a positive, non-reused descriptor session and verify path-to-pin identity at reacquisition.

## Revision 2 change map

| Review repair | Disposition and location |
|---|---|
| 1 | Applied in Ready marker and readiness publication controls. |
| 5 | Applied in replacement and Directory observation. Genuine L6b stays owner-held. |
| 10 | Applied in Installed outer switch and shared reader. |
| 11 | Applied in Recovery-copy names and attempt identity. |
| 12 | Applied in pre-B-0d launch scope via D3. |
| 16 | Applied in legacy bound tag and lock-helper installation. |

## Frozen interface and source binding

This is the shared interface for B-0b, B-1, B-2, B-4 and B-5. The following revision 8 tags, typing and API names are B-0c interface choices for cross-family review. The interface freeze is pending the Claude delta check. The measured replacement scope is specified below. The genuine L6b handoff stays held for the owner’s SC-5 decision. Round 11i's objects and record codec are fixed by OD-8. [candidate 14:122–156, 183–193, 270–317](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L122) [0.42:197–230, 243–251](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L197) [model:154–302, 317–424](../../src/upms/gateb_protocol.py#L154)

### Owner record wire formats

R is the machine or isolated root. Resolve locators only inside their declared domains. Owner records come from root-controlled regular files reached through trusted directory descriptors without symlink traversal or group/other write permission. Private owner state stays private. Local/public copies provide evidence only under a current lock and after exact cross-store checks. Whitespace and field order are part of the wire contract. Manifest and serial rows are UTF-8, tab-separated, single LF terminated, with no tabs, LF, CR, NUL or empty identifiers in value fields; do not skip a malformed row. Use existing UUID, identifier, UTC timestamp, yes/no and digest validators. Unsigned numbers are canonical decimal; use positive ordinals except where zero is explicitly allowed. Duplicate keys, unknown tags/versions, missing required entries, unsupported vocabulary or mismatched scope hold. Prior version parsers retain their legacy contract wherever still supported; they cannot supply revision 8 enrollment evidence.

| Record | Format in order | Parser output, consistency and lifecycle |
|---|---|---|
| Manifest header | `format TAB 8 LF` in R/etc/upms-luks.d/manifest.tsv | Whole file observed from O under lifecycle; preserve the v7 row formats below. Identity comes from installed configuration and matching line, not the candidate local allocation. |
| `cur` | name, generation, protection kind, LUKS UUID or hyphen, FS UUID, backing locator, size with G suffix, timestamp, preallocated flag, taint flag, metadata_csum flag | CurrentGeneration. `instance` LUKS2; scratch plain-ephemeral. Canonicalize root-relative locators against R without broadening trusted paths. Honor historical v7 rooted locator representation when parsing v7. |
| `ret` | name, generation, FS UUID, timestamp, retirement reason, request or hyphen, taint flag | Generation. `rekey` requires exact done tuple; use `restart` and `abandoned-open` only under D2's observations. |
| `opening` | name, generation, reserved FS UUID, reservation boot, intent flag, taint flag | Scratch opening. Validate mutual exclusion with current, reserved UUID uniqueness and serial; physical mapping and usability come from H. |
| `boot_state` | observed owner boot UUID, phase (`booting` or `ready`) | Correlate with actual kernel boot and marker; a record cannot clear an interrupted close or prove any mapped fact. |
| `enrollment` | stable instance, enrollment identity, external ledger locator, FIRST authorization digest, status (`pending`, `active`, `terminal`) | Enrollment in model field order. Resolve exact configured slot and compare received line to enrolled ledger tuple and status. Store de-enrolled history. |
| S request file | single untagged row of request identity, enrollment, attempt, role name, generation, FS UUID, removal-record digest | Request. Keep current `parse_retirement_request` v7 grammar. O checks exact matching ledger authorization before use; no boot is persisted in this S request. |
| `intent`, `done` | same seven request fields (plus tag) followed by exact intent or completion boot UUID | Parse both; done consumes same-boot attribution from root-private physical observation, and exact request/retirement. Done never arises from mere absence. Held effect through B-0d. |
| `disposition` | enrollment, attempt (zero for unbound), role, generation, FS UUID, taint flag, request-record digest or hyphen, removal-record digest or `mapping-unavailable`, incident or hyphen, proof digest | Verify owner enrollment, FS and history outside model tuple, convert hyphens in request/incident to empty string. Model tuple is attempt, role, generation, taint, request, removal, incident, proof; compare exact projection in both directions. |
| `replacement` | enrollment, release-row digest, ordered changed-directory scope, authorization digest | Structured scope is canonical JSON array of directory observations in model order with named fields from Directory. Auth row retains exact planned scope. Parser compares durable authorization to the actual scope the model computes. Use the exact measured Directory fields, including the object witness below. Genuine O→S use stays held for the owner’s SC-5 OD-7 decision. |
| `restore` | event serial, allocation name, event boot UUID | Owner restore event. Enrolled restore holds without clearance. Independently compare serial and event bodies. |
| `incident` | incident ID, then exact ordered name/generation pairs | Keep v7 incident shape. Root-private samples or stale receipt cannot synthesize current guard. |
| `policy_guard` | yes/no, incident or hyphen | Compare affected set and rows wherever policy is unresolved. Missing guard with outstanding incident is a hold unless the exact already-cleared prefix and taints can be read and proved. |
| `policy_receipt` | policy witness row digest, incident ID, origin (`owner_tool` or `supervisor`) | Verify exact ledger policy witness body, origin form and complete affected set. Map digest to State.policy_projected. O-only publication. Supervisor-first (four-field body) publishes the receipt with the guard, before any taint. Owner-first (three-field body) raises the guard at incident record with readiness withdrawn. Taints follow the supervisor witness while the guard holds. Guard clear publishes the receipt in the same step. [Round 11i supervisor-first](../../src/upms/gateb_protocol.py#L1921) [Round 11i owner-first](../../src/upms/gateb_protocol.py#L2313) [Round 11i taint and clear](../../src/upms/gateb_protocol.py#L1077) [D4 r3 RB02](UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md#L292) |
| Separate owner serial document, R/etc/upms-luks.d/serials.tsv | `format TAB 8 LF`, then one `generation_serial TAB role TAB next-ordinal LF` per scratch role and one `restore_serial TAB event-count LF` per owner history | Independently read from root domain outside instance and external ledger. No derivation from visible manifest bodies. Publish and sync the serial by or before its body advances; intermediate mismatches hold. A torn/private-ahead publication cannot masquerade as current: hold until the exact O prefix is independently observed. |
| Installed outer switch, R/etc/upms-luks.d/gate-b-enable | Exactly ASCII `enabled LF` or `disabled LF`, one LF-terminated line. | Shared reader `read_gate_b_switch(acquisition)` gates enrollment (O AUTHORIZE before pending-line publication and S ENROLL) and S admission of an enrolled instance at every entry, including resumed and automatic transactions. Owner §B3.3 policy withdrawal, incident and projection, §B0.5 OD-4 withdrawal, verified-absence restart and same-boot `abandoned-open` accounting, and §B7.5 never-enrolled teardown run under their own preconditions even when the switch is closed. For an enrolled instance, an independently lawful installed boot still opens the instance and fresh scratch and publishes readiness last while the switch is closed. S admission remains refused. The independent inner gate still refuses gated boot and close-dependent transactions before their first effect. Read through trusted root-owned directory descriptors with symlink traversal refused. Require a root:root regular file with exact mode 0644, under the current verified lifecycle acquisition. Absence, unreadability, wrong owner/mode, unsafe path, unstable identity or any other bytes read as closed. Installed configuration updates use owner-exclusive lifecycle serialization. |
| Ready marker, R/run/upms-luks/ready | Boot UUID LF followed by one `name SPACE generation SPACE fs-uuid LF` for every required current role in order `instance`, `verify`, `decompress`, `diag`. Use canonical UUIDs and positive decimal generation. | The rows are the canonical readiness projection of manifest `cur` rows onto name, generation and FS UUID. The reader requires exact bytes for this projection and current kernel boot, exact role set, verified current untainted generations, no conflicting opening/close or unresolved policy state and exact §B2.2 topology under lifecycle exclusion. O publishes the marker last. Missing marker and unreadability are distinct observations. |

Use existing public role spelling (`instance`, `verify`, `decompress`, `diag`) at the v7-shaped boundary and translate the three scratch names bijectively to protocol roles. Persistent `live`, `stage` and `custody` derive from separately pinned instance locations, not from three scratch-like rows. No v7 retired/opening/intent provenance can grant enrolled authority. R13 freezes the externally observed fields and version, not an owner-private file layout. [gateb_host.py:64–154, 226–450, 624–709](../../src/upms/gateb_host.py#L64) [upms-luks.sh:247–268, 455–488, 894–968](../../ops-draft/upms-luks.sh#L247) [model:198–229, 317–371, 1096–1178](../../src/upms/gateb_protocol.py#L198)

The revision 8 parser retires revision 7's `bound` tag. Revision 7 can continue to treat it as a custody hold in legacy mode. A v7 `bound` row supplies neither revision 8 enrollment evidence nor a conversion into an unbound setup. An unexpected `bound` row in a v8 manifest holds. Measured bindings come from the exact ledger and owner records under the existing gates. [upms-luks.sh:925–931, 1024–1030](../../ops-draft/upms-luks.sh#L925)

**Readiness publication controls.** Independently validate the complete manifest and all scope, guard and taint checks. A pending line, activation, disposition, replacement or policy receipt publication that leaves the readiness predicates and projection unchanged does not invalidate the marker merely by changing manifest bytes. At each lawful producer boundary, interrupt O after publication and have S reobserve under its own acquisition. Test the generation-tuple difference and real policy/boot hold separately. Until their actual producers exist, disposition/replacement or receipt-prefix cases earn only the credit allocated by D4. A policy withdrawal or taint still keeps readiness held under its own rule. Keep the v7 whole-manifest hash in the v7 reader. [0.42:243–249](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L243) [model:993–1017, 1314–1348, 1942–1975](../../src/upms/gateb_protocol.py#L993) [host reader:624–637, 670–709](../../src/upms/gateb_host.py#L624)

**Directory observation.** Canonically encode the measured object witness in `Directory.object_id` as the lowercase SHA-256 of the model-codec ASCII JSON array `["upms-directory-object-v1", filesystem, protection, protection_identity, inode, inode_generation, system_identifier]`. Read those fields on the held descriptor and with the applicable §B2.2 checks. Use the model's empty system identifier where inapplicable. Use inode generation only where positively measured and required for capture or replacement. At an object-continuity boundary lacking that measurement, hold. Keep role and actual nonce path observations in their respective `Directory` fields. Neither process/boot IDs nor lock-acquisition IDs enter `object_id`. The held pin and `descriptor_session` prove within-session continuity. Issue `descriptor_session` as a positive integer, with `0` never issued and no reuse for the instance across process lifetimes or boots. A lifecycle reacquisition invalidates the plan. Treat a descriptor session as continuous on each reacquisition only after re-verifying under §B2.2 that each relevant path still resolves to its pinned directory. If a pin is lost or a path-to-pin check fails, invalidate the descriptor receipts and require a fresh session for verified pins. Re-enter through the existing role-specific rules. Across O→S, compare the whole measured `Directory` and release scope. An unrelated replacement reproducing all observations can alias across acquisitions. The genuine L6b positive and its dependent nonce claims wait for the owner to decide whether OD-7 covers this pre-capture handoff. [model:168–178, 810–857, 2043–2056, 2252–2258](../../src/upms/gateb_protocol.py#L168) [OD-7 re-registration:5–11](UPMS_Owner_Decision_Gate_B_OD7_Reregistration_2026-12-17.md#L5)

### Recovery-copy names and attempt identity

A basename stem is `upms-b8-<enrollment-tag>-<ordinal>`. The tag is the lowercase 64-digit SHA-256 of the exact canonical UTF-8 enrollment identity from the independently read owner line. The ordinal is the same positive decimal attempt number as PREPARE and the model, with no leading zeros. Writers use the current enrollment and the exact admitted ordinal before allocating space. Discovery uses the grammar independent of the ledger. Neither the ordinal nor a filename grants identity or authority on its own.

| Verified root | Exact basename | Model input |
|---|---|---|
| Held `custody` parent on instance | stem + `.upmsimg` | `Container.capture_residue` sealed name |
| Held `custody` parent on instance | stem + `.upmsimg.partial` | `Container.capture_residue` partial name |
| Held `custody` parent on instance | stem + `.working` | `Container.capture_residue` working copy |
| Held `scratch:decompress` generation root | stem + `.staging` | `Scratch.capture_staging` attempt |
| Held `scratch:verify` generation root | stem + `.verify` (directory) | Verification copy-owner obligation |
| Held `stage` on instance | stem + `.stage` (directory) | Stage copy-owner obligation |
| Held `scratch:diag` generation root | stem + `.diag` (regular file) | Diagnostic copy-owner obligation |

Enumerate recognized forms on all §B3.5 allocations and require each at its declared root. A known form at the wrong root, an unsafe or unreadable candidate, or an ambiguous allocation holds before model handoff. Verification, stage and diagnostic destinations keep independent copy-owner obligations. The existing INVENTORY binding of the prepared digest and scratch generation tuple, together with the owner line, reconstructs these exact role-scoped paths on reacquisition. The writers may not supply alternate basenames. For the exact current tag, pass the encoded ordinal even if the surviving ledger has no effective PREPARED at that ordinal. For an identifiable foreign or legacy candidate in the right root, preserve the original name and observed class in custody reporting. Pass 0 as the unmatched model attempt, outside the positive PREPARED ordinal domain. This is a refusal-only representation of observed residue. An unclassifiable candidate holds at the producer. Recovery-copy discovery excludes supervisor publisher temporaries on an exact role-scoped full match: `.upms-b1-{authority,journal}-<24 lowercase hex>.tmp` in custody and `.upms-b1-marker-<24 lowercase hex>.tmp` in stage. A UUID from legacy `upgrade-<id>.upmsimg` or its recognized partial never becomes an enrolled ordinal via a ledger lookup. The legacy writer and legacy image-format checks keep their existing contract. B-5b's enrolled writers and their consumers use the R13 names, with signed-image validation still required independently of the name. [0.42:171–176](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L171) [model:181–194, 1181–1197, 2080–2093](../../src/upms/gateb_protocol.py#L181) [upgrade.py:442–467](../../src/upms/upgrade.py#L442) [upgrade_capture.py:217–222](../../src/upms/upgrade_capture.py#L217) [upgrade_image.py:124–161](../../src/upms/upgrade_image.py#L124)

**T-5.** The nonce final is `.upms-nonce` and its temporary is `.upms-nonce.tmp` in each of live, stage, custody, verification, decompression and diagnostics. Match the following non-copy entries by exact basename and root in addition to the B-1 temporary matches above. The nonce, projection and stage cluster entries are observed independently by their own consumers.

| Verified root | Exact non-copy names |
|---|---|
| Live (nonce publisher only) | `.upms-nonce`, `.upms-nonce.tmp` |
| Custody | `authority`, `journal`, `.upms-nonce`, `.upms-nonce.tmp` |
| Stage | `marker`, `.upms-nonce`, `.upms-nonce.tmp`; initialized PostgreSQL 16 cluster files `PG_VERSION`, `pg_hba.conf`, `pg_ident.conf`, `postgresql.auto.conf`, `postgresql.conf`, `postmaster.opts`; cluster directories `base`, `global`, `pg_commit_ts`, `pg_dynshmem`, `pg_logical`, `pg_multixact`, `pg_notify`, `pg_replslot`, `pg_serial`, `pg_snapshots`, `pg_stat`, `pg_stat_tmp`, `pg_subtrans`, `pg_tblspc` (empty), `pg_twophase`, `pg_wal`, `pg_xact` |
| Scratch verification | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found` |
| Scratch decompression | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found` |
| Scratch diagnostics | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found` |

The ext4 formatter creates `lost+found` at the scratch filesystem root. An unreadable or nonempty `lost+found` holds. Each excluded entry must have the expected object type. Every other name holds unless it matches the role-scoped copy grammar above.

### Supervisor storage and consumer API

- Store both chains in one atomically replaced document under the model's exact codec. Use canonical JSON envelope fields `ledger`, `ledger_expected_tail`, `policy`, `policy_expected_tail`. Chain values are arrays of canonical six-element model record arrays; each row decodes with the exact bytes from the 11i canonical encoding. Slots are identified by binding to the owner line outside instance; a storage initializer cannot derive expected heads from remaining records. Validate both chains and return both observed tails to a single compare-and-append call.
- Read authority, journal and stage marker separately on verified allocations. Preserve the model's digest and attempt semantics and exact retained intent. Publish the pending phase intent as a canonical record in the authority document alongside the prior projection; no independent intent file or append before successful sync of authority and parent. A/intent replacement is one publication.
- Frozen logical caller interface `ordinary(target, acquisition, observed_inputs)` returns admission/hold with reason and an acquisition-bound observation. `plan(action, target, acquisition, observed_inputs, role, generation)` returns one actor-attributed step or a refusal. `reconcile_one(target, acquisition, observed_inputs)` returns classify/proceed/one attributed step or hold. `validate(step, fresh_observed_inputs, acquisition)` checks gate, identity, actor, lock, session, both tails, and all current proof inputs before `apply`. `custody_view(target, acquisition)` exposes measured presence, obligations and unknown without granting mutation. Calls route through the adapter alone for S. The owner independently uses the same model under its own acquisition. Reobserve after any effect; an admission or plan object cannot authorize use after the exclusion ends.
- B-2 feeds nonce and residue observations into the adapter and uses fresh verified hold/scope at its real nonce or inventory effect. B-4 passes exact entry target and transaction to admission/planning before any effect. B-5 feeds first-write observations and real proof producers into the same validation. No public option for the installed enrollment switch; tests can choose fixtures, never a shipped entry bypass.
- Strict acquisition ordering must be reviewed on the actual composed call graph. Endpoint `.cutover` precedes `.lease` wherever both are taken. No upgrade of a shared S lifecycle lock to O exclusive during a handoff. No other writer can publish either chain between compare, sync and readback. [model:241–302, 479–561, 1212–1311, 2223–2249](../../src/upms/gateb_protocol.py#L241) [upgrade.py:430–478](../../src/upms/upgrade.py#L430) [restore_command.py:735–745, 835–871](../../src/upms/restore_command.py#L735)

### One lock helper, revision 7 protocol

The `gateb_lock` helper owns file validation, acquisition, identity check, lifetime and release for owner tool, host reader, adapter, supervisor, endpoint entries and launcher. Its interface accepts configured root, target and requested lock scope/mode, returns an opaque context-managed acquisition with protocol identity, validated inode(s), role, mode, fresh session identity and lifetime, or refuses. Separate `observe_readiness(acquisition)` uses the existing lock and returns `current`, `absent` or `unproved`. On `current`, the reader verifies the instance row and every filesystem UUID against the manifest and verified topology, then drops them from the model projection. It supplies `State.readiness` as the boot UUID and ordered (scratch role, generation) pairs, translating `verify`, `decompress` and `diag` to `scratch:verify`, `scratch:decompress` and `scratch:diag` respectively. Verified `absent` maps to `None`. `unproved` holds `readiness_unproved` at the producer for admission and all other effects whenever readiness is reached. The supervisor-first witness has the restricted observation below. Nested callers use the same acquisition where required. Keep revision 7's same-file flock lifecycle protocol (O exclusive, S/H shared) on R/run/upms-luks/lifecycle.lock and preserve the existing endpoint `.cutover` and `.lease` scope/order. Use existing lock-purpose boundaries where the revision already defines them. The B-0d-only per-allocation use-lock mechanism has no enrolled active path in this workplan; its caller obligation is frozen to exact allocations, shared at launch and required exclusive scope through protected effect, sync and readback. No additional lock kind or lock creation mechanism is selected here.

**Supervisor-first witness.** At the in-process S reconciliation entry, a named supervisor policy violation can take the restricted branch before readiness, loss/restore, enrollment status, and phase or topology checks. The branch has these preconditions.

1. Hold the exact shared S lifecycle acquisition from measurement through append and readback. Recheck the operation and its fresh proofs under the same acquisition. Keep the B-0d transaction gate.
2. Read the trusted revision 8 owner configuration and complete, decodable manifest for the exact stable instance and installed ledger locator. The owner publication journal must be absent. The manifest must independently supply the exact nonempty ordered affected set of scratch currents and openings with recorded open intent. Use the observed owner incident and projected receipt digests. A receipt whose row survives must match identity, origin and any applicable incident scope. A receipt without its row stays an independent loss observation. No open owner incident, pending supervisor witness, or previously used incident identity, including an identity bound by a surviving owner receipt, permits a new sample. Use a stable incident identifier within the acquisition.
3. Read the canonical existing whole ledger document at the bound slot, with both chains and their expected tails valid. Verify its filesystem is external to the instance using a current, revalidated instance allocation pin. Every descriptor-session pin must revalidate, including non-anchor pins. The other allocations need not pass readiness topology. Under the instance writer lease re-read, confirm the ledger's durability, re-plan, and compare both tails. Append exactly one four-field policy record, preserve the migration chain, and read the whole document back.
4. Supply a complete seven-probe host policy sample with at least one verified violation and one unambiguous current supervisor POLICY digest in the exact incident scope. The producer evidence must bind the same restricted observation and shared acquisition. The model checks the exact current/open-intent affected set, the incident constraints, and the canonical proof digest.

The adapter does not query readiness for this branch. It constructs a restricted 11i `State` with the actual chains and owner policy fields and with the manifest-derived current/open-intent scope. It leaves `readiness` unpopulated (`None` in the 11i type). Here the field is unused and conveys no readiness observation. Under the same shared acquisition S calls `sample_supervisor_policy_violation` and passes the resulting state, with its non-null `policy_sample`, only to the first `reconcile` branch and to validation of that exact supervisor `record_policy_witness` step. In 11i the sampler and that branch read no readiness. `apply` binds the same state, actor and acquisition, and the re-plan binds the complete step. The append changes only the policy chain in durable storage. Its readback proves the chains alone. It supplies no evidence about projections or readiness. [11i sampler](../../src/upms/gateb_protocol.py#L2328) [11i reconcile](../../src/upms/gateb_protocol.py#L1662) [11i apply](../../src/upms/gateb_protocol.py#L496)

The State returned by `execute` or `validate` for this witness is local to that effect. Its `readiness=None` conveys no readiness observation, and composed callers must never use the returned State as an observation. Use a fresh complete observation for every other decision, admission, handoff or effect. An unproved marker still holds `readiness_unproved` when reached. A persistent topology mismatch, a serial ahead of its bodies, a receipt without its row, or an unreadable instance projection can still hold their ordinary paths. These facts do not prevent this append when the preconditions above are met. The three-field owner-first witness keeps its existing loss/restore ordering. Verified readiness absence keeps its existing meaning, including the §B7.2 disposition path. [0.42 §§B3.3 and B7.2](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L168) [D1 r3](UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md#L214) [D2 r2](UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md#L66)

An actor verifies the trusted parent and regular file, owner, mode and stable inode under acquisition, refuses changed identity/mixed protocol before effect, and never substitutes a private fallback lock. Hold through use and readback. Reacquisition makes prior plans and transient receipts unusable. Source revision 7 explicitly passes its lock to privileged helper subprocesses; that existing behavior is not a qualification of the enrolled B-0d birth/containment rules. Before B-0d refuse the D3 allocation-using launches and protected prefixes. Any later coordinated protocol migration is from B-0d and successor staging/cutover only. [upms-luks.sh:270–289, 305–315](../../ops-draft/upms-luks.sh#L270) [gateb_host.py:641–670](../../src/upms/gateb_host.py#L641) [daemon.py:2447–2465](../../src/upms/daemon.py#L2447) [candidate 14:122–132, 274–287](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L122)

**Owner installation.** Bind the expected `gateb_lock` hash alongside the model hash in the reviewed revision 8 installation. Install the verified helper module alongside the model in the same trusted root-owned code directory. O runs under isolated Python and loads only those verified bytes from that pinned installation, without ambient import search or fallback. Missing or mismatched model or helper refuses before any privileged effect. S and H use the same helper contract and protocol. This extends the installed R13 interface to the helper without choosing a B-0d mechanism. [0.42:225–230](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L225) [candidate 14:122–132, 185–187](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L122)
