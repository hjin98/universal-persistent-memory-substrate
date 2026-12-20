# UPMS Gate B R13 scratch scope amendment r7 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 D4.** Round A leaves scratch writer placement open. The scoped layout addresses the direct-root conflict on paper. F-SCR7-01 blocks ratification of its recovery rule. Contract 0.42 can remain in force.

## Verdict

**NO-PASS** under SSDP 7.2.1. r7 closes the reported `status` publication bypass for a present current-boot generation. The same journal cut can block required `restart` accounting after a reboot. Reviewer is Codex in the Sol role. The draft is attributed to Claude Opus 5.5.

| Input | Binding |
|---|---|
| Scratch draft r7 | `c335014d595a138b21eaf658b308c206e193bb7544df0ab3679d6a404735529a` |
| Scratch draft r6 | `a4e53c2c525aa0007073e4720276d34567b6daa282905eede37ef873176db3e5` |
| Sol r6 review | `028e7d7f64c8ea6c1d79b2349a754da08e3ba0a603e624dbbbfebcf70bfabf05` |
| Owner Q1 decision | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| W | `66012cd9c1202e81d5680aad484c6882dbd10f32` |

## Closure table

| Finding | Status | Basis |
|---|---|---|
| F-SCR6-01 | Closed for the reported live-prefix bypass. | `upms-luks.sh` 44–55 and 1834–1842 identify the scratch forward journal. Publication saves owner state before replacing the manifest (737–764). `status` reaches recovery before its readiness report (463–470, 579–580, 691–722). r7 §§6.2 and 9.4 override owner-tool r4 §4 at this cut. Unauthorized callers hold in `load` with all three records intact. Authorized completion requires full live replay without v2. T1d and T2 exercise the actual `load` path. |
| F-SCR5-02 | Closed for publication of a verified live prefix. | §§6.2 and 7.1 require exact root names and private identity, active accounting and enforcement, both hard limits, zero soft limits and exact root-only usage. A mismatch or unknown holds before publication, including on journal recovery. T1d and T2 bind the independent negatives. F-SCR7-01 concerns the separate D2 exit. |

## Ratification blocker

### F-SCR7-01 · High · Owner-tool and R13 D4 · §§6.2, 6.3, 9.4, 18 and T1d–T2

Take the T1d cut after the private `current` state is durable and before the public manifest leaves `opening`. Reboot. Verify that the previous scratch mapping is absent. D2 r2 §B7.4 line 79 requires `restart` accounting on this fact for an earlier-boot opening or current generation. r7 promises that exit at lines 219–222, 259 and 549.

The journal still meets the new cut at lines 247–250. Live replay now has no mount descriptor and cannot pass. The rule leaves the journal and both records intact. Skipping completion alone cannot reach the old exit. `load` checks the public projection (579–605), and the boot snapshot checks it again (1572–1582) before reconciliation. The committed path reaches the later-boot classifier (1553–1562, 1745–1768) only after legacy recovery can publish the successor at 715–722. Retaining that forward write here would publish S5 without the required replay. T2 names earlier-boot absence and the journal cut, but specifies no outcome for their combination.

**Repair.** Bind the pending journal outcome for verified earlier-boot absence. Preserve `restart`, serial and disposition history, and interrupted-close priority. Resolve that cut durably without publishing the absent generation as current. State how the pending cut joins the current-boot absence rule when an interrupted opening is proved. Keep present or ambiguous earlier-boot mappings held. Require a combined T1d/T2 witness through `load` that checks exit accounting, surviving records and the absence of an S5 or readiness publication for the lost generation. A permanent hold on verified earlier-boot absence would require a D2 owner decision.

## Delta and prior closures

All 51 distinct resolved binding paths matched. The r6-to-r7 normative edits are confined to the pending journal rule and its witnesses. The remaining edits update the input rows, revision history and scope statements. The new rule regresses the exact D2 exit protected by F-SCR2-01. Its durability order, owner-only live replay and close priority carry.

- **F-SCR2-02, F-SCR2-08, F-SCR3-02 and F-SCR4-04.** The special-inode adoption hold, one-cap design, W22b WAL-link refusal, read authority split and enrollment order carry. Early replay uses private rows. S6 adds v2 equality.
- **F-SCR4-01, F-SCR4-02 and F-SCR5-01.** The admitted crossing fails at above 288 MiB or 384 inodes. Later samples, including an interrupted restore boundary, use 384 MiB and 512 inodes. Capacity r6 lines 179–183 retain the verifier's closed schedule, residual ledger and separate term bounds inside 512 MiB and 2,048 inodes. Lines 185–193 retain anchor pacing under the amended phase rule. Q6 and ratification D1 identify the anchor as the comparison database. Q7's initializer hold carries. Q8 changes for the anchor. Gate C and line 197 carry.
- **F-SCR4-03.** The three parser routes stay distinct from postmasters through the final recheck. The no-follow leaf check order carries. The committed helper routes at 49–52 and 239–243 and workload branches at 365–420 confirm where D4 must change the final socket recheck.

## Owner readiness

Q3 and Q4 are ready to answer. Hold joint ratification of the amendment and §5 until F-SCR7-01 closes. Q1(a) sets one cluster cap. WAL can consume the anchor's data and temp headroom between samples. Other writers' physical space depends on the admission fit proof. Q2 closes co-residence and keeps line 115 charged.

- **Q3.** Confirm the scratch-only hold on unplaced writers, including lines 112–113. Keep their budgets charged.
- **Q4.** Confirm 60 MiB and 1,000 inodes for sockets and 4 MiB and 24 inodes for the sink. The sink admits no temp writer. A no to either answer reopens the amendment.
- **Fail-closed consequences.** A surviving special inode blocks adoption. A present current-boot generation without proved durable S4 rows holds. Classify durable interrupted close first. Use `abandoned-open` only for a proved interrupted opening with verified current-boot mapping absence. Use `restart` on verified earlier-boot absence. A failed WAL stop keeps the fence, drain and stopped-state requirements, and charged residue. Recovery start needs separate authority.

## Assigned D4 work

The draft assigns the scoped sampler, transient observer, phase and verifier qualification, caller and manifest rebindings, and quota, fit and durability witnesses. Installed `setup` and `open`, both initializers, verifier restore and positive READER stay held.

## Review envelope

Material findings are carried SC-B1-1 and new F-SCR7-01. Local tools checked hashes, text deltas and committed paths. No agents were launched. A changed publication, exit or qualification decision counted as material.

This is evidence for the owner's text decision. It covers the bound drafts, prior reviews, owner records and committed source. It produced, ran and reviewed zero realized product results and prepared no operational gate evidence. Live host state, kernel and crash behavior, PostgreSQL runs and Gate C qualification were outside scope.

Four amendment snapshots were compared in Claude's r4 → r5 → r6 → r7 lineage. r7 was the sole verdict subject, fixed by the brief. The comparison checked authority, earlier closures and the committed call paths. r1–r3 supplied inherited bindings and clauses. There were zero implementation, workload or parameter trials and zero post-result changes. No data or held-out set informed selection.
