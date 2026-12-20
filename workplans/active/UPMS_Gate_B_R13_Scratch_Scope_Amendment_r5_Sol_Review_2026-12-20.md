# UPMS Gate B R13 scratch scope amendment r5 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 D4.** The ratified direct-root placement routes scratch writers into project 0 when PREPARE requires a non-inheriting mount root. The scoped layout can resolve this. Round A leaves the challenge open. Closure requires a coherent successor and owner ratification. Contract 0.42 can remain in force.

**F-SCR1-01 remains open · Capacity owner.** Q1(a) settles the quota design. The joint text still carries two readings of the anchor sampling rule at a failed restore boundary. See F-SCR5-01.

## Verdict

**NO-PASS** under SSDP 7.2.1. Repair the two clause conflicts before ratifying the amendment and §5 together. Reviewer is GPT-6.2 Sol. The draft is attributed to Claude Opus 5.5.

| Input | Binding |
|---|---|
| `UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r5_2026-12-20.md` | `3df2d14e9b965813714bf2cc615bdd1be56b5ca0d0447397076b0e6e672038e3` |
| Scratch amendment r4 | `476503a3e3b6ed4ea54ebba31ad5fe71175e5edae24c3f76f13219916d69504d` |
| Sol r4 review | `0cb1799a6d92a8a511767d1a5bd348c48c8b3f58f66a4369074e4ac2480586bf` |
| `OWNER-DECISION-Q1-2026-12-20.md` | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| Gate B ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| W | `66012cd9c1202e81d5680aad484c6882dbd10f32`. Source reads used committed blobs. |

## r4 blocker closure

| Finding | Status | Basis |
|---|---|---|
| F-SCR4-01 | Partial | §5 and T15 now classify the crossing sample in the admitted phase and use 384 MiB / 512 inodes for later stop-tail charges. Q8 is explicit for the anchor and capacity r6 line 197 still governs Gate C. The B-3 carry clause still needs the phase distinction. |
| F-SCR4-02 | Closed | §5 and T15 distinguish the residual ledger at capacity r6 line 183 from the full occupancy envelope at line 181. A 128 MiB pool and 192 MiB residual charge can fit together. The separate term limits, the pre-postmaster initializer peak, counting surviving pool files once, and the 512 MiB / 2,048-inode guard carry. Lines 179–183 keep the closed schedule, operation proof and stop charges. Q6–Q8 and ratification D1 apply the comparison-database rule to the anchor. |
| F-SCR4-03 | Closed | §§9.4, 10.4, 11.1, 11.2a and T11 agree. The three probe routes use parser operands without a socket or HBA dependency, through the final recheck. `gateb_b3_helper.py` 49–52 and 239–243 identify the routes. `gateb_b3_workload.py` 365–380 separates their argv from the postmaster, while 414–420 identifies the recheck to change. The leaf sequence is no-follow metadata, open, then descriptor identity and mount ID. |
| F-SCR4-04 | Closed for the v2 dependency | Authorized S4 and S5 replay uses private rows. S6 adds exact v2 equality. `status` leaves both prefixes unpublished and T2 requires a positive replay witness. The §18 exits are correctly scoped. The listed replay predicates are incomplete. See F-SCR5-02. |

## Ratification blockers

### F-SCR5-01 · High · Capacity and B-3 D4 · §3 line 86 and §5 lines 138–150

The §3 replacement still orders a hold on any restoration sample above 288 MiB or 384 inodes. It carries B-3 r8 lines 167–176, which include the end-of-restore boundary. A restore can hit an unrelated hold and then reach that boundary while draining. A 300 MiB sample with 380 inodes at that cut passes the §5 stop-tail charge rule but triggers the §3 hold predicate. The distinction matters for attribution. The committed sampler raises `b3_anchor_wal_peak_exceeded` when its guard trips (`gateb_b3_capacity.py` 125–127). Carrying that guard into the successor's restore-boundary check would add a WAL breach to an otherwise in-budget stop. T15's ordinary shutdown case does not exercise this carried restore rule.

**Repair.** Make the §3 row defer to the phase rules in §5. Apply the admitted ceiling to the sample that first triggers a hold. Apply the full sub-budget once a hold has already started the stop tail. Give T15 an interrupted-restore boundary case. Keep the original fence and failure attribution in that case.

### F-SCR5-02 · High · Owner tool and R13 D4 · §§6.2, 7.1, 9.5 and T2

The explicit S4–S6 replay check proves scope identity and root-only usage. The §9.5 carry from r2 §6.2 checks identity and continuity. The §7.1 `Q_GETQUOTA` predicate checks usage. A scope with the same identity and root charge but a mismatched hard limit can satisfy both. Owner-tool r4 §§2 and 4 require exact effective quota evidence at replay and publication. The replay check also omits the exact mount-root name set from r2 §5.2. An unexpected mount-root entry can coexist with empty verified scopes. The §8 enrollment and teardown checker runs at different authority edges.

**Repair.** Make the authorized replay predicate check the exact root namespace and live accounting and enforcement. Compare both hard limits and zero soft limits in verified units against the bound scope, as well as the existing identity and exact root-only usage. Hold before the next publication on any difference or unknown. Add independent T2 negatives for an extra root name and a wrong limit with correct scope identity and usage. Keep `status` read-only for scope observation. Keep the S4 and S5 path free of v2 reads.

## Delta and earlier closures

The r4-to-r5 diff is confined to the four repair areas, the checker locator, the two input rows and revision metadata. The 47 resolved input paths match their bound digests. `check_setup_roots` runs through `upms-luks.sh` 2057. `first_scope` calls it at 1876, and teardown calls it at 2077 before readiness withdrawal.

F-SCR2-01 retains its durability order, owner-only replay and exact exits. Its full replay predicate still needs F-SCR5-02. F-SCR2-02 retains the scratch adoption walk and holds on special inodes. F-SCR2-08 retains the single cluster quota and WAL-link refusal. F-SCR3-02 retains the read authority split, enrollment ordering and existing history and policy routes. No other material regression found.

## Owner readiness

- **Q1 and Q2.** Carry one hard anchor cluster cap, the measured WAL sub-budget, and no line 115 co-residence. Keep line 115 charged. Ratify the amendment and erratum together after repair.
- **Q3.** Ready for an owner answer. Recommend the scratch-only hold on unplaced writers, including lines 112–113. Keep their physical budgets charged.
- **Q4.** Ready for an owner answer. Recommend 60 MiB / 1,000 inodes for sockets and 4 MiB / 24 inodes for the sink. The sink admits no writer.
- **Fail-closed consequences.** A surviving socket or other special inode blocks adoption until a lawful exit. A present current-boot generation with no verified durable S4 rows holds. Classify a durable interrupted close first. Current-boot `abandoned-open` requires verified mapping absence for an interrupted opening. Later-boot `restart` requires verified absence. At a WAL stop failure, keep the fence, drain, stopped-state evidence and charged residue. Recovery start requires separate authority.

## D4 implementation and qualification

The draft already assigns the full-basis scoped sampler, transient observer, through-stop evidence, verifier ledger and threshold, caller and manifest rebindings, and quota, fit and durability witnesses to D4. The committed code still needs those changes. Existing installed setup/open, initializer, verifier restore and positive READER holds remain in force.

## Review envelope

Material findings are the two carried challenges and F-SCR5-01 and F-SCR5-02. Tools checked the file delta, digests, cited authority and committed call paths. No agents were launched. Materiality was a changed effective qualification or publication decision.

This report is evidence for the owner's text decision. It covers r5, the r4 baseline and inherited clauses, owner records and cited source. No realized product results were produced, run or reviewed. Operational gate evidence, raw fixtures, installed state, live quota behavior, PostgreSQL runs, crash cuts and Gate C qualification are outside the review.

Two amendment text snapshots were compared in Claude's r4 → r5 lineage. r5 was the sole verdict subject. Earlier drafts and reviews supplied inherited clauses and findings. The criteria were conformance, invariant preservation and agreement across retained clauses. No implementation, workload or parameter variants were run or selected. No post-result changes or held-out data were used.
