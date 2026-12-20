# UPMS Gate B R13 scratch scope amendment r11 · Sol review

## SERIOUS CHALLENGES

**SC-B1-1 remains open.** The fixed descendant scopes resolve the design conflict between physical mount-root measurements and project quotas on writer trees. R13 and the owner tool still need a common rule for a durable ready generation that fails owner adoption. I-6 and §18 promise a hold until a lawful exit. I-1 leaves later consumers with a separate current-marker test. The owner must settle the reach of the hold. See F-SCR11-01. Route the decision to the R13 and owner-tool owners, with the B-3 owner for affected admission. The repair can preserve contract 0.42.

## Verdict

**NO-PASS under SSDP 7.2.1.** Keep the scope map, §5 erratum and invariant structure. Resolve the adoption consequence before joint ratification. The remaining fixture and wiring findings are D4 obligations.

Sol review role, OpenAI Codex. The candidate identifies its author as Claude Opus 5.5. W is `R/.dev/wt16m`. Source and test citations refer to committed bytes at `66012cd9c1202e81d5680aad484c6882dbd10f32`.

| Bound input | Verified SHA-256 |
|---|---|
| Scratch draft r11 | `9a71fc7ed3fa6c9d787872ccd94d5cb6bcb2435c0420c94730af14722b4d3801` |
| Scratch draft r10 | `8e204f7bba1c1efc6a1a06c4ce723663d6c3b1e6dd3ab31c45f168d01a50a819` |
| Scratch draft r9 | `917be0630364f0cdcc7b666a19b06c792bba1691a97359cad480815b7f3c4e31` |
| Sol r10 review | `769f99177a1a9841a73c250697e69cac5767858102039a25bf7798d2f88e08d8` |
| Sol r9 review | `72f28fe1b694c67d0c67a98f484cf062a935b69c5f0074aa23d5a15cc312e5df` |
| Owner Q1(a) record | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| Gate B package ratification, 20 December | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| Contract 0.42, OD-8 | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| D2 owner producers r2 | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| Owner-tool r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| B-0d r8 | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| Capacity errata in `findings-r8.md` | `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c` |
| R13 interfaces r7, clauses proposed for incorporation | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |

## Closure table

| Finding | Disposition | Basis |
|---|---|---|
| F-SCR10-01 | Closed | I-1 covers service and workload targets before effect, including creations and unresolved possible scratch targets. Owner provisioning has separate authority. The nonce exception is bounded by names, readiness, intent and pins. §§4.3, 6.1, 13 and Q3 agree. |
| F-SCR10-02 | Closed normatively | Per-role work continues after an early S5. Only the complete verified set under the existing producer gates can reach S6. A failed first replay gives no new readiness publication. A failed second replay leaves the committed prefix with no marker. The table carries rollback, markerless settled hold and §6.3 exit priority. |
| F-SCR10-03 | Closed | I-3 and §9.3 allow bounded classification under O and use private rows and live facts for replay. Missing, proved historical, equal current and ambiguous are distinct outcomes. Exact historical provenance must survive intervening boots. |
| F-SCR10-04 | Partial | I-6 makes the owner adoption predicate normative. §18 keeps the markerless hold specific to readiness resumption and preserves eligible teardown. The table's import arrangement and caller bindings are D4. The effect of a failed adoption on a surviving marker still needs an owner rule. See F-SCR11-01. |
| F-SCR10-05 | Reported controls repaired | A3 uses C1 for `setup` and C2 for installed-fixture `open`. C5 exercises verified-unmapped disposition. Accounting and enforcement have independent negatives. A1 needs the corrections in F-SCR11-02. |
| F-SCR9-01 | Closed normatively | I-1 applies before the legacy return, including an about-to-be-created target. The `cli.init` and B-3 call-path proofs are D4. |
| F-SCR9-02 | Closed normatively | A committed `boot-settled` with no marker holds readiness resumption in the same boot. An existing journal rollback can return to `booting`. Eligible disposable teardown keeps its own gates. |
| F-SCR9-03 | Closed normatively | Earlier-boot bytes are inert for consumers. Only lawful S6 can replace them. The predecessor proof remains D4. |

## New findings

### F-SCR11-01 · High · Effect of failed adoption · §§2, 6.2, 6.4 I-1 and I-6, 7.2 and 18

Take a durable S7. All writers have stopped. A well-formed postmaster socket survives. The ordinary sidecar inventory can accept its type, owner, mode and name. The owner adoption walk must refuse it. Section 7.2 preserves the residue. It gives no consequence for the marker. A later shared acquisition can still observe the same current marker and exact v2 under I-1. The ordinary sidecar rule stays in force. Neither the I-1 proof nor the published record carries the owner's failed adoption. See `gateb_recovery.py` 208–230, `gateb_host.py` 789–832 and `upms-luks.sh` 1751–1755 at W. This is a scope decision even with every known call site wired.

**Repair.** Bind what the failed verdict means for later consumers. The smallest repair is to state that the hold is on owner adoption, with ordinary admission and routine sidecar checks governed by their existing gates. Say so in I-6, the S7 row and §18. If the owner intends to hold all later scratch admission on a failed adoption, bind a fail-closed result visible across acquisitions and review its authority under 0.42 §B7.2. Keep the representation and caller wiring in D4. Distinguish a live writer or an unproved stop from a stopped generation with persistent unsupported residue. The former can be checked again after a lawful drain. Preserve independently authorized lifecycle effects and close priority.

### F-SCR11-02 · Low · Status and journal witness expectations · §§6.2 and 17 A1–A2

A1 expects `absent` and no writes after every cut. A durable S7 has a `current` positive. The existing marker-rename cut can also report `current` when the published bytes survive and verify. A1 overlaps two authorized `load` writes. Status can complete S5 under A2. It can also restore `booting` at a `boot-settled` rollback cut. See `upms-luks.sh` 579–581 and 691–722 and `tests/test_gateb_owner.py` 1728–1739, 1855–1872.

**Repair.** Key the assertions to the actual journal and marker outcome. Exercise both sides of the settled manifest rename while the journal survives. Assert the exact forward or rollback recovery and the marker verdict separately. Check that status initiates no S6, `boot-settled` or S7. Preserve lawful recovery writes. Keep all cuts in D4.

### F-SCR11-03 · Low · Fixture controls · §17 A4–A6 and A10

The multi-boot A4 control needs distinct boot IDs. W's fixture `reboot()` writes the same next ID each time (`tests/test_gateb_owner.py` 409–419). A5 uses markerless C3 for a general outside-scratch control that must pass. Default enrolled entry can lawfully refuse that state at W (`gateb_entry.py` 234–238, 345–349). A10 needs an owner adoption attempt after durable readiness, with a writer-holding case reachable under the lock rules.

**Repair.** Use three distinct boot IDs for A4. Assert the existing markerless refusal and use a separate valid ready state for A5's enrolled positive. Keep A6 on C3 and C5 for its restricted paths. In A10, distinguish lock contention with a live S acquisition from an orphan still visible to the last-use census. Observe the next owner and consumer results according to the resolution of F-SCR11-01.

### F-SCR11-04 · Low · Normative wording and D4 mechanics · §§2, 6.2 and 6.4 I-3

The explanation for the nonce hold says no supervisor runs before readiness. I-4 preserves authorized restricted supervisor observations and incident publication. The nonce hold itself is sound. I-3 also fixes the read count in the invariant. The authority boundary is a bounded classification observation under O.

**Repair.** State that nonce publication cannot precede readiness. Keep the same exact replay inventory. Leave descriptor reads and bounded I/O mechanics to D4. Require one stable classification of the existing file under O, with no scope evidence derived from it.

## Earlier closures and authority boundary

- The layout, fresh-before-identity ordering, no-retrofit rule, read privilege split, enrollment order, held descendant identity, file-leaf ordering and parser-only route carry from F-SCR2 through F-SCR4. The conservative scratch adoption walk carries. Its effect on later acquisitions needs F-SCR11-01. The instance adoption disposition remains separate.
- F-SCR5-02 is retained at both publication edges. It requires exact root names, private identity, active accounting and enforcement, both hard limits, zero soft limits and exact root-only usage. A current v2 joins private state before S7. A classification read contributes no fact to replay.
- F-SCR6-01 and F-SCR8-01–03 remain closed at the S5 journal boundary. `load` can forward the exact journal projection. S5 grants no admission by itself. There is no supersession. F-SCR7-01 remains closed. A current same-boot generation with verified absent mapping holds. `abandoned-open` applies to the qualifying interrupted intent. Verified absence in a later boot allows `restart`. A durable interrupted close keeps priority. Copy disposition still needs its own proof.
- I-4 retains F-SCR9-04. Policy and disposition keep their own authority and evidence. General scratch inventory is unnecessary for the policy append. Unknown copy evidence holds the dependent decision. The mounted and verified-unmapped routes require separate controls. F-SCR9-05 remains closed for ratification.
- Section 5 is byte-identical in r9, r10 and r11. F-SCR5-01 and the B-3 restore attribution rule carry. The anchor crossing fails above 288 MiB or 384 inodes in the admitted phase. A later sample during stop can pass within 384 MiB and 512 inodes. The original hold keeps its attribution. The verifier keeps both its structural term bounds and total envelope. Capacity lines 228 and 232 keep the independent physical-fit proof. Line 234 keeps the fence, drain, stopped-state evidence and charged residue. Line 197 and the Gate C part of Q8 carry.
- Section 2 correctly binds the authoritative mapping, lock and pin lifetimes, placements, operand identity, replay and accounting rules. The codec, imports, walk, witnesses and caller list belong in D4. The cross-acquisition meaning of a failed adoption belongs with the owner because it changes admission.

## Carried D4 obligations

- Bind O-1–O-14, A1–A10 and T3a–T15 on the actual entry paths. Classify absent destinations through positively identified parents and bind the authorized writer subtree before the first effect. Preserve physical sampling from the non-inheriting allocation root. Keep the nonce publisher's exact bounded effect and the separate protected cleanup rules. Rebind each changed producer, caller, witness and manifest row.
- Preserve operation-specific restricted binds. Exercise the supervisor-first instance-only branch and the mounted and verified-unmapped disposition branches. Keep the owner policy, taint, restore and disposable teardown gates. A mounted disposition with unknown required copy facts holds.
- Bind the exact v2 join and predecessor provenance. Exercise missing, stale, mismatched and current-equal bytes, the S6 readback cut, and the multi-boot predecessor. Prove positive clean adoption, refusal on a surviving special inode, unknown charge and last-use failure. Keep read-only diagnosis separate from owner adoption. Exercise the S5 and settled-journal status effects and the independently eligible markerless teardown.
- Implement the full WAL-charge sampler and transient observer and qualify them through stop. Qualify the quota views and units, S3 and S4 durability, physical fit, adoption, socket birth, file placement and launch under separately authorized fixtures. The F-RB1-01 source repair is visible at W. Independent binding, T3a and separate installed authority are still owed.

## Owner readiness

Hold joint ratification until F-SCR11-01 is resolved. The §5 erratum gives effect to Q1(a). A fast WAL burst can consume anchor data or temporary headroom before a sample. The enclosing cap and independent physical-fit proof bound the damage as specified. Q2 stays closed. Q3 is ready for decision with the bounded nonce exception and the independent owner effects. Q4 is ready for decision. It gives the socket scope 60 MiB and 1,000 inodes, and the sink 4 MiB and 24 inodes. The sink admits no temp writer.

Bind the §18 consequences with the revised text. Preserve the hold on an unproved mounted prefix, close priority and exact absence accounting, pre-enrollment scratch refusal, same-boot markerless readiness-resumption hold, inert historical storage bytes and eligible disposable teardown. State the reach of the adoption hold explicitly. Installed setup and open, initialization, verifier restore, positive READER and Gate C retain their respective holds.

## Review envelope

The material findings are the scope ambiguity in F-SCR11-01 and its effect on SC-B1-1. F-SCR11-02–04 record D4 and wording repairs. Tools verified hashes, compared committed text and inspected static source and test assertions. No agent was launched. Materiality means a changed lawful effect, readiness verdict, recovery exit or owner decision.

The local authority search covered the Gate B decision and review records, prior scratch reviews, D2 r2 and its predecessors, and the 0.42 and owner-tool bindings. Claude's Round B1 review records SC-B1-1, F-RB1-01 and the separate instance F-RB1-06. The Round A owner binding carries SC-B1-1 to R13. The B1 r2 implementation report claims repairs for F-RB1-01 and F-RB1-06. This review inspected the F-RB1-01 source change and leaves its independent disposition open. External issue stores and host state were outside scope.

This review prepares text decision evidence. It produced, ran and adjudicated no realized runtime results. The null envelope covers the hash-bound authority, static owner and consumer paths, the prefix transitions, prior closure text and committed witness assertions. It excludes actual kernel quotas, journal and power-loss durability, installed behavior, PostgreSQL WAL peaks, physical fit measurements and Gate C. Prior run reports were used for provenance. Runtime qualification remains open.

Three text revisions were compared in the Claude r9 → r10 → r11 lineage. r10 and r11 were compared for the proposed repair. r9 supplied regression context and the §5 comparison. The brief fixed r11 as the sole verdict subject. The criterion was consistency with owner authority and earlier closures. No executable, parameter or analysis variant ran. No results or held-out data selected a variant. No candidate changed after inspection.
