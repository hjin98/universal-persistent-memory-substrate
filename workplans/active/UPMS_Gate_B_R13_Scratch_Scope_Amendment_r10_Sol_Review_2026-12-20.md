# UPMS Gate B R13 scratch scope amendment r10 · Sol review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 interface, with the capacity owner for §5.** The fixed descendant scopes resolve the mount-root quota conflict in design. The proposed admission rule conflicts with authorized provisioning and nonce publication. The readiness rules also give conflicting outcomes at an owner publication cut. See F-SCR10-01 and F-SCR10-02. The repair can preserve contract 0.42, D2 r2, B-0d r8 and owner-tool r4.

## Verdict

**NO-PASS under SSDP 7.2.1.** Keep the invariant-based structure. Repair the scope of admission, the host-wide publication rule and the adoption consequence before joint ratification. The additional call paths and witness details below are D4 obligations.

Independent text review of the Claude-authored candidate. W is `R/.dev/wt16m`. All W citations refer to committed bytes at `66012cd9c1202e81d5680aad484c6882dbd10f32`.

| Bound input | Verified SHA-256 |
|---|---|
| Scratch draft r10 | `8e204f7bba1c1efc6a1a06c4ce723663d6c3b1e6dd3ab31c45f168d01a50a819` |
| Scratch draft r9 | `917be0630364f0cdcc7b666a19b06c792bba1691a97359cad480815b7f3c4e31` |
| Sol r9 review | `72f28fe1b694c67d0c67a98f484cf062a935b69c5f0074aa23d5a15cc312e5df` |
| Owner Q1(a) record | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| 20 December Gate B package ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| Contract 0.42, bound by OD-8 | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| D2 owner producers r2 | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| Owner-tool r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| B-0d r8 | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| Adopted capacity errata in `findings-r8.md` | `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c` |
| R13 interfaces r7, proposed partial incorporation | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |

## Closure of r9 findings

| Finding | Disposition | Basis |
|---|---|---|
| F-SCR9-01 | Legacy path covered. I-1 needs a scope repair. | A scratch path/device check before legacy return covers the reported `cli.init` route. It also covers enrolled entry and B-3 birth in principle. The universal rule conflicts with legitimate scratch effects. See F-SCR10-01. |
| F-SCR9-02 | Reported late cut closed. Publication rule still needs repair. | I-2 and §6.2 preserve the hold after `boot-settled` commits with no marker. `open_all` 1751–1755 and W04j specify that outcome. An uncommitted journal can roll back to `booting`. The all-allocation gate and the second replay failure need exact normative outcomes. See F-SCR10-02. |
| F-SCR9-03 | Boot binding closed. Prefix wording needs repair. | I-3 bars earlier-boot proof. No file and an equal current-boot record are different cases. The text both requires and forbids the pre-S6 classification read. See F-SCR10-03. |
| F-SCR9-04 | Closed at the invariant level. | I-4 keeps the restricted observation free of scratch admission and scratch scope pins. It keeps the independent policy and disposition effects under their existing gates. Copy-dependent decisions still need positive evidence. Contract 0.42 §§B3.5 and B7.2 and D2 r2 lines 62 and 65–66 control which evidence is needed. The producer and bind isolation belong to D4. |
| F-SCR9-05 | Closed for ratification. D4 witness cases remain. | C1–C4 remove the single-state requirement. A2 keeps the malformed S5 journal negatives and A7 observes `restart` before successor reservation. Some exact controls still need correction. See F-SCR10-05 and the carried obligations. |

## New findings

### F-SCR10-01 · High · R13 admission and placement · §§4.3, 6.1, 6.4 I-1, 13 and 18

Fresh `setup` must create and tag scope roots before readiness or enrollment. I-1 applies to every scratch writer and requires a default `_Entry` bind first. The owner has no such bind. There is a second conflict even after readiness. Sections 3 and 4.3 retain the authorized scratch-root nonce publisher. Q3 and §13 hold all writers absent from the §4.1 scope and child list. The nonce must stay at the allocation root under contract 0.42 §B1.4 and R13 r7 lines 154–165. It has no row in §4.1. The conflict applies to both classes of authorized effects. See owner-tool r4 §§2 and 4 and `upms-luks.sh` 1353–1368 and 1808–1819.

**Repair.** Apply I-1 to service and workload admission. Classify every affected target before the effect, including targets created by the operation. An unresolved possible scratch target holds. State the separate §6.1 owner provisioning authority and preserve I-4 lifecycle effects under their own gates. Name the nonce publisher as the bounded runtime project-0 case under its existing readiness, intent and pin checks. Carry that case into Q3 and §13. Freeze the required proof under the current acquisition. Leave the `_Entry` method and call-site wiring to D4.

### F-SCR10-02 · High · Owner readiness · §§2, 6.1–6.4 and 18

S5 is per allocation. S6, `boot-settled` and S7 are host-wide. Cut just after the first scratch S5. The §6.2 row applies to that present generation and directs S6 through S7. The other scratch roles can still need S1–S5. There is no complete v2 to derive. At W the ratified model advances those roles first and reaches `publish_readiness` only with the full usable set. See contract 0.42 §B7.1, D2 r2 line 59 and `gateb_protocol.py` 1020–1034.

A second cut exposes a conflicting failure rule. Let the first replay pass. S6 and `boot-settled` become durable. Now the second replay read fails or v2 differs. Section 6.2 says nothing of S6, `boot-settled` or S7 is written on any failure. The prescribed order already committed the first two. I-2 correctly holds the resulting markerless settled boot, but the predicate paragraph gives a different durable outcome.

**Repair.** In I-2, bind the complete verified current-boot set and all existing readiness gates before S6. Continue lawful per-role boot work until that precondition holds. Specify the two failure consequences. Failure before S6 writes no readiness publication. Failure before S7 forbids the marker and preserves whatever owner prefix already committed. Classify that prefix through the existing journal rules and keep the same-boot settled hold. Preserve §6.3 exit priority. D4 can write the detailed prefix rows from these rules.

### F-SCR10-03 · Medium · Storage binding · §§6.2, 6.4 I-3 and 9.3

The `booting` row must classify a retained v2 before S6. The predicate paragraph and §9.3 say that the owner reads no v2 before S6. A boot identifier in the public file alone also cannot establish predecessor provenance. The file can survive more than one boot if an intervening boot stops before S6 (`begin_boot` 1693–1702, `publish_readiness` 1784–1797, fixture reboot 409–419).

**Repair.** Permit the bounded pre-S6 classification read under O. Derive replay facts from private rows and live observations. Recognize an earlier record only when its exact historical generation set and owner provenance are proved, including through intervening boots without S6. Hold ambiguous or differing current-boot bytes. Keep predecessor proof and read encoding in D4. The owner rule is that stale bytes confer no scope evidence and replacement requires lawful S6.

### F-SCR10-04 · High · Adoption authority · §§2, 7.2 and 18

Section 18 asks the owner to accept the hold for a surviving socket or other unattributed special inode. Section 2 delegates all of §7, and I-1–I-5 do not require the §7.2 adoption verdict. An implementation could use a different adoption rule that admits the socket. That would reverse the owner's stated consequence. Also, the settled markerless hold applies to readiness resumption. It does not cancel independently eligible never-enrolled teardown. At W teardown checks its own predicate independently of the ready marker (`upms-luks.sh` 966–968 and 2059–2094; 0.42 §B7.5).

**Repair.** Bind the adoption condition in §2 or an invariant. Require stopped writers and positive scope-charge attribution before relying on adopted readiness. Keep the special-inode hold and existing lawful exits. Leave the walk and syscall details in D4. Scope the markerless hold to readiness resumption in §18. In the other direction, leave §10.4's caller and hash list and §4.1's module-import arrangement in D4. The single authoritative mapping, stable pins, lock lifetimes, exact placements and operand identities remain owner rules.

### F-SCR10-05 · Low · Witness specification · §§6.2 and 17

A3 names `setup` and `open` under C2. An enrolled C2 cannot reach the `setup` marker check. A6's mounted C3 alone cannot exercise the verified-unmapped disposition branch. The S1–S3 `status` row also needs an explicit observable result. W's marker reader returns `absent` before invoking the verifier (`gateb_lock.py` 231–260).

**Repair.** Use C1 for same-boot `setup`, a valid installed fixture for `open`, and a separate verified-unmapped disposition control. Distinguish an absent readiness result from any separately authorized scope diagnosis. Run A1 around the `boot-settled` journal's rollback and committed cuts. Preserve the old W04i rollback assertions (`tests/test_gateb_owner.py` 1728–1739). These are D4 fixture choices.

## Earlier closures and carried D4 obligations

- The scope layout, no-retrofit rule, read privilege split, enrollment order, held descriptor identity, file-leaf ordering and parser-only probe carry from the r2 through r4 closures. F-SCR2-02's special-inode hold survives in §7.2. Its normative placement is reopened by F-SCR10-04. F-SCR4-04's private replay proof survives the separate storage-file classification issue in F-SCR10-03.
- F-SCR5-02's predicate still names the exact root inventory, private identity, live accounting and enforcement, both hard limits, zero soft limits, and exact empty-scope charge. Require it at both permitted publication edges. A3 should give accounting and enforcement their own reachable negatives.
- I-5 preserves F-SCR6-01's forward S5 recovery and F-SCR8-01..03's removal of supersession. `load` can finish the existing forward publication with its serial, history, operation and projection checks (`upms-luks.sh` 579–605 and 659–722). A public `current` row alone grants no use. F-SCR7-01 stays closed. Same-boot absent `current` holds. An interrupted opening can account `abandoned-open` on verified absence. Earlier-boot verified absence permits `restart`, with close precedence and no inferred copy disposition.
- Section 5 is byte-identical to r9. The F-SCR5-01 restore phase rule and T15 case carry. An admitted sample over 288 MiB or 384 inodes fails. After an unrelated hold, a later sample within 384 MiB and 512 inodes adds no WAL failure. Verifier term bounds and total envelope both apply. Capacity lines 228 and 232 keep the separate physical proof. Line 234 keeps the fence, positive drain, stop classification and charged residue. Gate C keeps line 197 and its own Q8 clause.

### D4 obligations to carry

- Carry O-1–O-10, A1–A9 and T3a–T15 with the repairs above. Exercise positive owner provisioning, the exact nonce publisher and refusals for unplaced writers through actual entry points. Bind the admission proof to the same exclusion and pins through use. Cover prep, child launch, missing-marker short-circuit and the outside-scratch controls.
- For each restricted operation preserve its actual evidence and gates. `RECORD_POLICY_WITNESS` uses the incident scope, policy and history. General scratch inventory is unnecessary for that append (`gateb_protocol.py` 1057–1075). Cover the supervisor-first instance-only route too (`gateb_entry.py` 533–561). For disposition, keep the exact owner row, enrollment, policy, fence and copy evidence where required. Exercise mounted and verified-unmapped branches. Hold dependent conclusions on unknown copy facts. Use an operation-specific bind that cannot be reused in either direction across default and restricted modes. Keep the independent owner taint, restore and disposal routes.
- Implement the exact v2 join, retained predecessor classification, allowed reads, and adoption and teardown checks. Enforce missing, mismatched or stale v2 refusal on readiness-dependent scope reads, capacity proofs and writers. Preserve authorized read-only status and independent owner or policy observations. Test both S6 cuts, both S7 checks, and the unchanged S5 history reconciliation. Rebind changed producers, callers, tests and manifests.
- Implement the §5 sampler and transient observer on the full charge basis. Run the separately authorized quota, durability, physical fit, adoption, socket, launch and PostgreSQL WAL witnesses. F-RB1-01's source repair is present at W (1002–1012). Independent binding, T3a and separate installed authority are still owed.

## Owner readiness

Hold joint ratification of r10 and its §5 erratum. Q1(a) directs one cluster cap with measured WAL. WAL can consume data or temporary headroom between samples. Section 5 states the concession and the qualification condition. Q2 remains closed. Q3's policy is ready once the text states the existing nonce exception. Q4 is ready for decision. It divides line 114 into 60 MiB / 1,000 socket inodes and 4 MiB / 24 sink inodes. The sink admits no temp writer.

Ratify the corrected §18 consequences with the amendment. Keep the adoption hold, the hold on an unproved mounted S4 prefix, verified-absence accounting with close priority, no admission from S5 alone, pre-enrollment legacy scratch refusal, the same-boot markerless readiness hold and the inert earlier-boot record. Preserve any independently lawful disposable teardown. Installed setup and open, both initializers, verifier restore, positive READER and Gate C remain held at their respective gates.

## Review envelope

Material findings are SC-B1-1 and F-SCR10-01–04. F-SCR10-05 records D4 witness corrections. Local tools checked identity, text changes and committed source. No agents were launched. A changed authorized effect, readiness verdict, recovery exit or owner decision was material. The authority check used the pinned Gate B owner and review records, the prior scratch findings, and the 0.42 review and decision. The Claude Round B1 record supplies the open SC-B1-1 and the reported F-RB1-01 tension. The Round A owner binding carries SC-B1-1 forward for R13. This review checked the source repair, without dispositioning the independent binding. External issue stores and host state were outside scope.

No realized results were produced, run or adjudicated. No operational gate evidence was prepared. The review examined text, static call paths and committed test assertions. Prior run reports supplied provenance. Kernel quota behavior, crash durability, installed behavior, real PostgreSQL peaks and Gate C were outside the review. The document supports a text decision only.

Two text variants were compared in the Claude r9 → r10 lineage. The brief fixed r10 as the sole verdict subject. The comparison criterion was preservation of owner semantics and earlier closures after the restructure. Earlier reviews supplied finding definitions. No executable, analysis or parameter variant ran. No observed results or held-out data selected a variant. No candidate changed after inspection.
