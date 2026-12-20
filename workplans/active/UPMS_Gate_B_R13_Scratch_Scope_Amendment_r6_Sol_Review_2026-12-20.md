# UPMS Gate B R13 scratch scope amendment r6 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 D4.** The current direct-root placement conflicts with the non-inheriting mount root required for PREPARE. The scoped layout addresses that conflict on paper. Round A leaves the challenge open. The successor still needs a coherent publication rule and owner ratification. Contract 0.42 can remain in force.

**F-SCR1-01 · Capacity owner.** The §5 text now resolves the WAL authority conflict under Q1(a). The capacity erratum still needs joint ratification with the scratch amendment.

## Verdict

**NO-PASS** under SSDP 7.2.1. The draft repairs the restore rule and supplies the missing replay predicates. One publication path still has conflicting authority. See F-SCR6-01. Reviewer is Codex in the Sol role. The draft is attributed to Claude Opus 5.5.

| Input | Binding |
|---|---|
| `UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r6_2026-12-20.md` | `a4e53c2c525aa0007073e4720276d34567b6daa282905eede37ef873176db3e5` |
| Scratch amendment r5 | `3df2d14e9b965813714bf2cc615bdd1be56b5ca0d0447397076b0e6e672038e3` |
| Sol r5 review | `a4320f7a6992cc973ac293cae036f64f4e196a1f6cf7782d7c6fc34f4f1c507c` |
| `OWNER-DECISION-Q1-2026-12-20.md` | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| Pilot Profile capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| Gate B package ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| W | `66012cd9c1202e81d5680aad484c6882dbd10f32`. All W reads used committed blobs. |

## Closure table

| Finding | Status | Basis |
|---|---|---|
| F-SCR5-01 | Closed. F-SCR4-01 also closes. | Scratch r6 §3 line 97 and §5 lines 149–159 agree. The crossing sample fails in the admitted phase at above 288 MiB or 384 inodes. After a hold, a 300 MiB / 380-inode end-of-restore sample is within the 384 MiB / 512-inode stop budget. It adds no WAL failure. T15 keeps the original fence and attribution. B-3 r8 lines 167–176 keep cadence and pacing under the new phase rule. The committed sampler's unconditional peak guard at `gateb_b3_capacity.py` 125–127 belongs to the assigned D4 successor. |
| F-SCR5-02 | Predicate repaired. Publication closure is partial. | Scratch r6 §6.2 lines 224–233 require exact root names, private identity, active accounting and enforcement, both hard limits, zero soft limits and exact root-only usage. T2 adds independent name and limit negatives. Clean S4/S5 replay needs no v2. S6 adds exact v2 equality. A pending S5 journal can still reach another publication path. See F-SCR6-01. |

## Ratification blocker

### F-SCR6-01 · High · Owner-tool and R13 D4 · §§6.1–6.2, 9.4 and T1–T2

Section 6.2 reserves scratch S5 publication to authorized `setup` and `open` after the replay check. Section 9.4 preserves owner-history reconciliation, citing the exact path that can finish an interrupted S5 publication from `status`. The draft leaves the overlap unresolved.

At W, scratch `publish_generation` is a forward journal operation (`ops-draft/upms-luks.sh` 44–55, 1834–1842). The publisher saves the successor owner state before replacing the public manifest (737–764). Consider the cut after that state is durable and before the manifest replacement. `status` enters `load` before its readiness report (463–470). `load` calls `recover_publication` (579–580). The exact after-state and before-manifest can pass its journal checks. It then writes the successor manifest (691–722) using the recorded projection (659–665), without the §6.2 live replay predicate. The marker can remain absent while the scratch generation becomes public. A clean cut after S4 or S5 can pass T2 and miss this path.

**Repair.** Make pending scratch S5 journal completion explicit in §§6.2 and 9.4 and bind that exception to owner-tool §4. At the private-successor/public-predecessor cut, keep `status` and other unauthorized callers held with the journal and public manifest intact. Authorized `setup` or `open` must pass the full §6.2 check, without v2, before completing S5. Preserve the unrelated history reconciliation routes and interrupted-close priority. Require the actual `load` path in T1–T2. At this cut, assert unchanged journal and manifest on `status`, positive authorized completion with exact facts, and no manifest write on a scope or limit mismatch.

## Delta and earlier closures

All 49 resolved input paths matched their hashes. The r4 bindings carry forward and the new rows bind r5 and its review. The r5-to-r6 edits are the restore clause, replay predicate, their witnesses and revision records. F-SCR6-01 is present through the retained authority, including in r5.

- **F-SCR2-01, F-SCR3-02 and F-SCR4-04.** Durability order, the exact D2 exits, the read authority split, enrollment ordering and the clean pre-v2 replay remain in the text. Their interaction at the interrupted S5 publication remains open under F-SCR6-01. At W, `check_setup_roots` (1978–2057) still serves `first_scope` (1874–1877, 1889–1892) and teardown before readiness withdrawal (2074–2081). Section 8 keeps those callers on the discriminating project view before effects.
- **F-SCR2-02 and F-SCR2-08.** The scoped adoption walk still holds on special inodes. The one-cap choice and W22b's WAL-link refusal still bind the proposed layout.
- **F-SCR4-02.** Capacity r6 lines 179–183 retain the verifier's closed schedule, per-operation deadline proof, residual ledger and fixed charges. Scratch §5 uses the full line 181 envelope, capped at 512 MiB / 2,048 inodes, with separate term bounds and the initializer peak and pool counted as specified. Capacity lines 185–193 retain anchor pacing with the new phase rule. Q6 and ratification D1 identify the anchor as the comparison database. Q7's initializer hold remains. The Q8 replacement applies to the anchor and preserves Gate C at line 197.
- **F-SCR4-03.** The parser and postmaster rows stay distinct. `gateb_b3_helper.py` 49–52 and 239–243 route the parser invocations. `gateb_b3_workload.py` 365–420 confirms the separate operand construction and the final socket recheck that D4 must change. Section 11.2a and T11 retain the no-follow metadata check, open, then descriptor identity and mount ID.

## Owner readiness

Q3 and Q4 are ready for owner answers. Ratify the repaired amendment and §5 together after F-SCR6-01 closes. Carry Q1(a) and Q2. One hard cap covers the anchor cluster. WAL can use that cluster's data and temporary headroom between samples. Other writers' physical space depends on the admission fit proof. Line 115 stays charged with no co-residence path.

- **Q3.** Recommend the scratch-only hold on unplaced writers, including lines 112–113. Keep their budgets charged.
- **Q4.** Recommend 60 MiB / 1,000 inodes for sockets and 4 MiB / 24 inodes for the sink. The sink admits no temp writer. A no to either answer reopens the amendment.
- **Fail-closed consequences.** A surviving socket or other special inode blocks adoption until a lawful exit. A present current-boot generation without verified durable S4 rows holds. Classify durable interrupted close first. Current-boot `abandoned-open` requires verified mapping absence for an interrupted opening. Later-boot `restart` requires verified absence. A WAL stop failure keeps the fence, drain and stopped-state evidence, and charged residue. A recovery start needs separate authority.

## Assigned D4 work

The draft already assigns the scoped sampler, transient observer, through-stop proof, verifier ledger and threshold, exact caller and manifest rebindings, and the quota, fit and durability witnesses. Committed code is evidence of the current paths. Installed `setup` and `open`, both initializers, verifier restore and positive READER stay held.

## Review envelope

Material findings are the carried SC-B1-1 and F-SCR6-01. Read-only tools checked the digests, text deltas and committed paths. No agents were launched. A changed publication or qualification decision counted as material.

This report supplies evidence for the owner's text decision. It examined the draft, inherited clauses, owner records and committed code. No realized product results were produced, run or reviewed. No operational gate evidence was prepared. Installed state, live quota and crash behavior, PostgreSQL runs and Gate C qualification were outside the review.

Three amendment text snapshots were compared in Claude's r4 → r5 → r6 lineage. The requested r6 was the sole verdict subject. The criteria were consistency across retained clauses, preservation of earlier closures and agreement with the committed call paths. Earlier texts supplied bindings and carried clauses. No implementation, workload or parameter variants were run or selected. No post-result changes or held-out data were used.
