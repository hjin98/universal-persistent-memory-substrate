# UPMS Gate B R13 scratch scope amendment r8 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 D4.** Round A leaves the scratch placement conflict open. The scoped layout addresses it in principle. Three recovery defects block ratification of this successor. Contract 0.42 and the D2 exit matrix can remain in force.

## Verdict

**NO-PASS under SSDP 7.2.1.** Codex reviewed the Claude Opus 5.5 draft in the independent Sol role. The superseding journal can carry the existing exits. r8 leaves their entry and crash-retry rules incomplete.

| Input | Binding |
|---|---|
| Scratch draft r8 | `297bfa3974212de15de88124bd2b50f141ff8504e95a594d84e723749efa79af` |
| Scratch draft r7 | `c335014d595a138b21eaf658b308c206e193bb7544df0ab3679d6a404735529a` |
| Sol r7 review | `4ce32a021d0a4d99512c33411544a5f2b345137c7555a01cb0208680624bd8ad` |
| Owner Q1 decision | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| D2 r2 | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| Owner-tool r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| W | `66012cd9c1202e81d5680aad484c6882dbd10f32` |

## Closure table

| Finding | Status | Basis |
|---|---|---|
| F-SCR7-01 | Open. The exit choice is repaired on paper. | §6.2 lines 260–275 selects `restart` on verified earlier-boot absence and `abandoned-open` on verified same-boot absence of a proved interrupted opening. It keeps close priority and forbids an intervening S5 or readiness publication. T1e names the combined witness. D2 r2 §B7.4 lines 74–79 already authorizes these outcomes. Owner-tool r4 §§2–4 allows exact authorized resumption and existing history reconciliation under its gates. The forward journal at `upms-luks.sh` 44–55 and 737–764 keeps no predecessor bytes for S5. A superseding journal fits this authority if the three defects below close. |

## Ratification blockers

### F-SCR8-01 · High · Owner-tool and R13 D4 · §6.2 lines 258–266 and T1d–T2

The new handler runs after the existing boot observation and policy checks and before any `snapshot`. The existing policy check itself calls `snapshot(physical=False)` before accepting a clean policy sample (`upms-luks.sh` 1745–1768, 1030–1039). That snapshot still calls `check_public` (1572–1582). At the T1d cut, the public manifest still says `opening` while owner state says `current`. An authorized earlier-boot retry with verified absence holds before it can record `restart`. The same check also blocks live completion. In the same-boot absence case, `boot_observations` rejects the privately `current` item even earlier (1553–1562). Both problems persist with the stated `load` exception at 579–605.

**Repair.** Bind the exact pending-prefix path through the pre-effect policy and physical checks. Keep the preflight, close, history, incident and model authorization gates. Classify the exact unpublished opening using the existing physical proof. Preserve the current-generation refusal for ordinary published state. Give the read-only policy check a validated view of the pending prefix. Keep normal snapshot equality for ordinary observations. Exercise these checks in the real command order in T1d and T1e.

### F-SCR8-02 · High · Owner-tool and R13 D4 · §6.2 lines 268–276 and T1e

Cut after the superseding journal replacement and before the state save. Step 4 tells an authorized retry to redo step 1. Step 1 requires the original `publish_generation` journal. The replacement contains its digest and bears a retirement label. No surviving record specified here supplies the original journal for that predicate. Legacy unapplied recovery also cannot clear this cut. It requires the before-manifest to equal the projection of the private before-state (691–703). Here one projects `opening` and the other projects `current`. T1e promises recovery of this cut without a realizable retry rule.

**Repair.** Make the superseding journal sufficient to verify the original opening-to-S5 prefix after replacement. Retain the original journal bytes or bind equivalent independently checkable facts. Define the unapplied retry against the surviving journal. Recheck boot, mapping absence and close priority before saving retirement. If a same-boot exit was still unapplied at a subsequent reboot, classify it by the earlier-boot row. Bind applied-state recovery to the exact retirement projection. Add the second-reboot case to T1e and require one retirement with the correct reason.

### F-SCR8-03 · High · Owner-tool and R13 D4 · §6.2 lines 256–258 and 268–272

The `load` exception skips all of `check_public`, including the independent serial check (589–605). It also defers ordinary forward recovery, which verifies the operation and successor projection and checks serials before a write (659–665, 691–722). A missing or mismatched serial document leaves the three named cut facts intact. Under the new rule it can reach the superseding journal replacement and state save once the routing defect is fixed. D2 r2's generation-serial row and owner-tool r4 §3 require independent history proof beyond the serial values in owner state.

**Repair.** Exempt only ordinary manifest-to-private-projection equality while the exact journal explains it. Before any journal, state or manifest write, require independent serial and contiguous history checks, exact operation binding, and verification of the applicable before-manifest and successor projection. Apply the checks to both journal kinds and both authorized outcomes. Add a missing or mismatched serial negative through `load` with all publication records intact.

## Delta and earlier closures

All 53 resolved binding paths matched. The r7-to-r8 edits cover the pending S5 route, its consequences and T1e, plus revision records and citations. No unrelated normative delta surfaced.

- **F-SCR2-01 and F-SCR6-01.** Durability order, close priority and the unauthorized hold at the original cut carry. The new ordering regresses reachable live completion. Exact exit recovery remains open under the findings above.
- **F-SCR2-02, F-SCR2-08, F-SCR3-02, F-SCR4-03 and F-SCR4-04.** The special-inode adoption hold, one cap and W22b WAL-link refusal carry. The observation split and pre-effect enrollment checks carry. Owner replay uses private S4/S5 rows. S6 adds v2 equality. The parser routes still omit the socket and HBA operands. `gateb_b3_helper.py` 49–52 and 239–243 and `gateb_b3_workload.py` 365–420 confirm the existing route split and the final socket recheck assigned to D4. `upms-luks.sh` 1874–1877 and 2074–2081 retain the two setup-root checker callers.
- **F-SCR4-01, F-SCR4-02, F-SCR5-01 and F-SCR5-02.** The phase rules, verifier term envelope, interrupted-restore attribution and full live replay predicate carry. Capacity r6 lines 179–183 keep the verifier's closed schedule and residual ledger. Lines 185–193 keep anchor pacing with the amended phase rule. Q6 and ratification D1 identify the anchor as the comparison database. Q7 and ratification D2 keep the initializer qualification hold. §5 replaces the anchor's Q8 peak clause and keeps Gate C and line 197 in force.

## Owner readiness

Q3 and Q4 are ready to answer. Hold joint ratification of the scratch amendment and §5 until the recovery defects close. Q1(a) directs one cluster cap. Anchor WAL can consume data and temp headroom between samples. Other writers' physical space depends on the admission fit proof. Q2 closes co-residence and keeps line 115 charged.

- **Q3.** Confirm the scratch-only hold on every unplaced writer, including lines 112–113. Keep their budgets charged.
- **Q4.** Confirm 60 MiB and 1,000 inodes for sockets and 4 MiB and 24 inodes for the sink. The sink admits no temp writer. A no to either answer reopens the amendment.
- **Fail-closed consequences.** A surviving special inode blocks adoption. A present generation without proved durable S4 rows holds. Classify interrupted close first. Present or ambiguous earlier-boot mappings hold. The admitted WAL ceiling is 288 MiB and 384 inodes. The stop tail has 384 MiB and 512 inodes. A failed stop keeps the fence, drain, stopped-state proof and charged residue. Recovery start needs separate authority.

## Assigned D4 work

The draft assigns the journal fields, exact private marker encoding, sampler, transient observer, caller and manifest bindings, and the quota, fit and durability witnesses to D4. Installed `setup` and `open` stay held pending F-RB1-01 and the existing installed authority. Both initializers, verifier restore and positive READER stay held.

## Review envelope

Material findings are the carried SC-B1-1 and F-SCR8-01 through F-SCR8-03. Read-only tools checked hashes, text deltas and committed paths. No agents were launched. A changed exit, publication, authority gate or qualification outcome counted as material.

This record supports an owner text decision. It covers the bound drafts, prior reviews, owner records and committed source. Zero realized product results were produced, run or reviewed. Zero operational gate evidence was prepared. Kernel behavior, crash execution, PostgreSQL runs, installed host state and Gate C qualification were outside scope.

Five amendment snapshots were compared in Claude's r4 → r5 → r6 → r7 → r8 lineage. The brief fixed r8 as the sole verdict subject. The comparison tested scope, earlier closures and authority against committed source. r1–r3 supplied inherited bindings and clauses. r8 records two paper routes in its own drafting lineage, rollback and supersession. The absence of predecessor bytes ruled out rollback at W. This review ran zero implementation or parameter variants and made zero post-result changes. No data or held-out set informed selection.
