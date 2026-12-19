# UPMS increment 16c, Gate B successor workplan, candidate 2

19 December 2026 UTC · SSDP 7.2.1 · Codex · D3-to-D4 workplan proposal

## 1. Authority and scope

R is the repository root. The working copy is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, base `8a67149bb7687ea0ffeb85138095f896760036fc`. This is part 2 of B-0d. Review it with r2. The design and D4 draft await an independent delta review and owner ratification. The workplan binds after cross-family review and disposition of the findings, including Candidate 14's successor-plan pass. Post-B-0d coding waits for that pass and B-0d ratification. Each executable fixture stage needs an independent Claude review, Claude’s rerun of the affected suites and disposition to PASS. The owner performs the authorized live actions and accepts or narrows the outcome.

Candidate 14 §1 supplies the authority package. The Gate B profile is `restore_via_tool` with OD-7 continuation, through `initial_owner_selected_state`. OD-3, OD-8 and OD-10 govern the 0.28 basis, 0.42 and B-0d respectively. The owner's §B7.2 and Q-1 readings apply. The planned outcome is 0.28 §B0.2, subject to §B0.1 and the OD-6/OD-7 residuals. Gate C, OD-5 effects, §B9 clearances, enrolled teardown and deployment are outside this implementation scope. The plan records the external gates that still affect completion.

| Input | SHA-256 |
|---|---|
| [Candidate 14](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md) | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| [Candidate 9](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_9.md), §§2–4 | `5f0660cc2206c1869ec5949e5b6c92d719775fa0df319a9118f42b07488e3b47` |
| [D4 witness table r7](UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md) | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| [Producer contracts r8](UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md) | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| [D5 reachability r2](UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md) | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| [Round 11i](../../src/upms/gateb_protocol.py) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| [B-0d design r2](UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md) | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| [B-0d D4 draft r2](UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md) | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| [B-0d implementation report r2](UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md) | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| [Successor candidate 1](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_1_2026-12-19.md) | `a155e964f77ffc31df81c55d599fadcc95c007d458dceb63f9b277dbf5825e9a` |
| [Claude review of r1 and candidate 1](UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md) | `3b2d1aaf77311cda1ba708352bca78ba779d47c9829bd8f0e65929e0515c25ed` |

### Design review change map

The marks below identify where a change to r2 changes this plan. The marks in the exit table, fixture table and witness allocation apply to every listed case, including the affected R14 consumer and any later exit that relies on it. Reconcile the mark, its evidence and its outgoing dependencies when review changes the design. Record the exact revised bindings before reuse.

| Mark | Design decision and plan impact |
|---|---|
| **[birth]** | Atomic placement at birth under the exact `upms-alloc` parent, pinned working directory, role-keyed paths and sibling first-access checks, key-free creation, absolute executable, reset signal state and pipes-only workload exec. A failed post-launch check holds launches and protected S effects until drain. A change revises B-3, B-5b, M2/E2 and L3 and their launch, sink, policy and descendant witnesses. |
| **[locks]** | `upms-posix-b0d` whole-file nonblocking POSIX locks, one helper, stable instance across sockets, borrowed tokens, lock and pin lifetimes, host-wide role use locks and host-wide launch exclusion. A change revises all enabled entry sets, scope and handoff checks, W01/ACT and the affected proof, owner and supervisor witnesses. |
| **[close]** | Natural drain, immediate contention refusal, exact complete last-use sample, Sol's proposed 10-second monotonic cutoff before the close prefix and before unmount, non-lazy direct synchronous close, scoped durable attribution and fresh-O fence retirement. A change revises staged close/removal, S-1 intersections with the physical path, W30–W35, W47 and the C37 cases or their start states. |
| **[boot]** | Current versus earlier boot, accounting on verified absence, hold on unresolved mapping or execution fence, exact completion and successor lineage, readiness last. A change revises W32–W35, the W19/W39 and boot/open controls, §B7.2 and W33 order. |
| **[act]** | Exact v7 lock seal, separate closed and controlled open probes, independently verified installed set and a persistent entry fence before the first boot entry. A change revises staging, ACT, M2/E2, L-act and any live admission depending on them. |

A change to bound code or new mechanism-bearing glue needs a B-0d amendment and a new exact binding before its first enabled use. Include attempt-group creation, the creation backend, sibling verification, lock namespace, last use, the direct close backend, the completion and fence stores, the cutover script, persistent boot fence and installed permit. Run each §3 glue amendment through cross-family review and owner ratification before re-staging and testing its enabled paths. Reopen the relevant amendment if a later finding changes reviewed bytes. Repeat affected installed tests on the re-staged set before reuse. If a mechanism cannot preserve a 0.42 or round 11i guard, raise a SERIOUS CHALLENGE at the owning domain. A model change needs a new round, cross-family review and owner ratification. Route a loose D4 rule to a D4 amendment. A same-boot cut or fixture result gives only its observed credit.

## 2. Frozen rules

Inherit **R1–R14 as stated** in [Candidate 14 §2](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#2-frozen-rules), including the unchanged R1–R11 text incorporated there from [Candidate 5 §2](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_5.md#2-frozen-rules) and its Candidate 4 references. Their full text governs. The index below records where each rule is used.

| Rule | Application |
|---|---|
| R1 | Keep owner, supervisor and host reader responsibilities distinct at each real entry. |
| R2 | Refresh authority before each effect. Preserve ordering classes, rebuild observations on handoff and invalidate old plans. |
| R3 | Preserve separate policy witness orders and exact owner disposition projection. |
| R4 | Use whole-document compare-and-append, independent serials and the model rollback classifier. Sync or rename failure retains the fence. |
| R5 | Bind attempts, measured objects, pins, scopes, generations and recorded proofs. |
| R6 | Discover recovery copies independently of the ledger. Measure presence or exact absence under exclusion. Hold uncertainty and keep inventory until OD-5. Apply only the exact partial-alias rule. |
| R7 | Apply the exact OD-7 continuation limits. Scope extension stays with the owner. |
| R8 | Keep the B-0d gate at all enrolled entries before their first effect. Enable only the exact ratified paths under the sequence below. Existing §B3.2 exceptions keep their preconditions. |
| R9 | Sync intent before START or selection appends. Use the tri-state first-write observation and exact scoped proofs. Retain the fence after stale, withdrawn or conflicting proof. |
| R10 | Use isolated fixture roots and fixture keys. Only the owner runs privileged actions on the real system in stage L. |
| R11 | Verify absence for earlier-boot restart accounting. Retain current-boot incomplete or stray and earlier-boot present or ambiguous holds. Publish readiness last. |
| R12 | Installed root-owned switch and independent inner transaction gate. Preserve E.a/E.b and no live switch opening before E.b. Keep all fresh, resumed and automatic first-effect checks. |
| R13 | Keep the frozen formats and adapter/helper duties. One helper covers owner, host reader, supervisor, adapter, launcher and endpoint callers. Candidate 14's isolation ends only via its §7 handoff and the staged sequence here. The legacy helper remains live until L-act. |
| R14 | Allocate each real witness to the first lawful wired exit. Treat supplied inputs as classifier/refusal evidence at the reached boundary. Reproduce the digest only at a real repeated check. For record consumers exercise the actual accepted and refused binding. |

## 3. Stage order and exits

O means owner tool, S means supervisor, H means host reader. The named fixture paths in §4 are isolated installed paths. B-0d r2's isolation results support only their tested mechanism and classifier boundaries. Real delegated cgroup placement, process enumeration, mounted filesystems, physical close, power-loss behavior and installed activation require their own evidence. A fixture uses the ordinary entry and root-owned configuration. M2/E2 qualification gates live use. B-3, B-4 retirement and B-5b must be able to use their named fixture paths earlier.

```text
Candidate 14 M -> E.a/E.b -> L0 -> L1 -> L2 (separate OD-4 instance)
B-0d joint review and disposition -> B-0d ratification -> Staging
Staging + M + E.b -> Fixture enablement
Fixture enablement -> B-3 glue amendment (review and owner ratification) -> B-3 re-staging -> B-3 -> B-5b
Fixture enablement + B-0b/B-1 -> S-1 owner snapshot
B-3 + S-1 -> B-4 close glue amendment (review and owner ratification) -> B-4 re-staging
B-4 re-staging + F-selected + Gate A fixture authorization and proofs -> B-4 retirement
M + E.b + B-3 + B-4 retirement + B-5b -> L-act glue amendment (review and owner ratification) -> L-act re-staging
L-act re-staging -> M2 -> E2
E2 + L1 + L-act re-staging + separate owner authorization -> L-act -> L3; L3 + S-1 -> L4
L-act + live Gate A authorization and proofs -> L5a -> L5b
L5b + separate OD-5 implementation and applicable Gate C exits -> L6a and L6b (separate)
L0 -> W25 start -> per-key entries at each live row -> W25 closeout after all dispositions/scrubs
Required live exits + W25 closeout + all required R14 live evidence -> owner completion decision
```

Each re-staging records and rechecks the exact ratified manifest and the earlier bindings it carries forward. The L-act amendment precedes M2 so later boot and cutover tests use the exact re-staged bits. The arrows to L6 refer to qualification of the retirement stage, with each L6 instance producing its own eligible history. Nothing depends on a sibling instance's phase record. Where an external approval is required, obtain it before the branch that consumes it. A held witness stays open and blocks only the exit or claim that requires it. An optional or separately governed branch adds no dependency back to its enabling stage.

| Stage | Earlier exits and start | Work and exit evidence |
|---|---|---|
| **Staging** [act] [locks] [birth] [close] [boot] | Joint B-0d review and disposition, then owner ratification. | Stage the exact ratified set in fixture roots only. Record hashes, artifact roles, entry paths, executable and interpreter identities, units, helper, owner tool, launcher, permissions and configuration. Bind the built native executable and every mechanism-bearing artifact before use. Compare bytes and metadata to the reviewed manifest. A B-0d r2 test manifest alone cannot qualify an installed set. Record each integration or cutover artifact that needs a later exact rebind before enabled use. |
| **Fixture enablement** [act] [locks] [boot] | Staging, M and E.b. | Name only the B-3 launcher/sinks, B-4 retirement and B-5b capture paths in §4 for fixture enablement. Keep each path closed until its applicable glue amendment and re-staging. Exercise the installed closed control independently. Run the open configuration on the approved re-staged set in the named fixture roots. Refuse all remaining gated paths at their first effect. Retain the current closed build elsewhere. Add the M2/E2 installed compositions only after their producers pass below. |
| **B-3 glue amendment and re-staging** [birth] [locks] [close] | Fixture enablement. | Bind the exact attempt-cgroup creation and native creation backend, workload executable, sibling first-access producer, lock callers and namespace, and complete last-use producer. Obtain cross-family review and owner ratification. Re-stage and verify the exact fixture manifest before B-3. |
| **B-3** [birth] [locks] [close] | B-3 re-staging, F-launch. | Exercise the bound effective configuration, pins, key-free and policy checks, sinks, process/reference enumeration and owner/reader/supervisor lock callers. Run the ratified provisioning for the authorized service. Verify exact local lock inodes, permissions and lifetimes and the delegated cgroup. Check stable same-instance exclusion before enabling the B-5b writers. W21–W24 and W26–W29 within actual writer scope. Check birth ownership separately from pipes-only at exec. Verify the absolute executable and signal reset. Observe failed placement, delayed first and second access, measured sibling first access, post-launch hold until drain, descendant survival, and concurrent owner exclusion in both orders. Prove the host-wide barrier against a launch in a separate process reaching only a different allocation. Full capture waits for B-5b. An enrolled request-specific close waits for the selected path. Exercise Q-1 pre-launch limits and prove the profile envelope, per-role blocks/inodes, failure amplification and ledger reserve. For W28 the stage-build writer stays at Gate C. |
| **B-5b** [birth] [locks] [close] | B-3, F-capture. | Before any allocation-using write, require full profile-scaled §B5 demand at READER. Independently check bytes and objects, per-allocation and profile limits, reserves and failure amplification. An over-demand hold keeps PREPARED fenced and can leave lawful Gate A ABANDON pending. Before admitting copy writers, prove stable owner instance and cross-configuration exclusion at these actual callers. Run E24 from genuine settled PREPARED through reader, copy owner, rotation, real sealer and fresh verifier. Exercise W21, W41–W46, capacity and sink failures. W46c requires the durable exact final link and synced unlink of the redundant name through the real sealer. Run real IMAGE and then genuine START on a distinct branch with verified IMAGE and positive pre-START trace. Recheck each actual proof consumer. Keep the L4 shape before START intent. |
| **S-1 owner snapshot** [locks] | Fixture enablement, B-0b/B-1 contracts and staged owner wiring. Complete this before any genuine DISPOSE. | Review the R13 and producer-contract amendments. O reads exact authority, journal and stage marker under its own exclusive acquisition and supplies them in `model.Container`. A real owner snapshot must reach and correctly plan DISPOSE with an otherwise valid proof. Check missing or changed inputs independently. If the positive copy/key producer is held, the view check earns only snapshot/plan credit and the genuine DISPOSE witness stays open. Repeat the check at O's real `_released` consumer before L6b authorization. |
| **B-4 close glue amendment and re-staging** [locks] [close] [boot] | B-3 and S-1. | Bind direct close, exact mounted and last-use rechecks, cutoff, attribution and owner completion storage. Bind the F-1 fence retirement and each durable cut to the real stores. Obtain cross-family review and owner ratification. Re-stage before the first enabled F-selected close. |
| **B-4 retirement** [locks] [close] [boot] | B-4 re-staging, F-selected, separate Gate A authorization and real proofs. | Exercise W30–W35 and W47 at their lawful states. Prove physical removal with exact exclusive use and host-wide launch exclusion through last-use, sync and readback. Test wrong generation and inventory overlap at the real guard. Produce the same-boot measured removal, exact REQUEST and synced request file. Run installed O readiness withdrawal, intent, non-lazy close, exact completion and re-report. Run fresh-O fence retirement, scope mismatch and interrupted-close holds. Verify supervisor admission and a later valid close on the same root. Qualify installed successor, ADOPT and request cleanup in order. Qualify W33's real reboot cut before adoption. For genuine DISPOSE, the S-1 exit below must precede the witness, with positive copy/key evidence. If lawful selected or requested states cannot be reached, hold the affected B-4 exit and its dependent M2/E2 and L-act. The independent B-5b fixture exit can proceed. |
| **L-act glue amendment and re-staging** [act] [locks] [boot] | M, E.b, B-3, B-4 retirement and B-5b. | Bind the cutover script, earliest persistent boot fence, installed permit, unit and entry ordering, W01 verifier and exact installed set. Obtain cross-family review and owner ratification. Re-stage the ratified set for M2 and E2. |
| **M2** [act] [locks] [birth] [close] [boot] | L-act re-staging, M, E.b, B-3, B-4 retirement and B-5b. F-compose and fresh selected/capture legs. | Re-run M with the exact staged set and actual boot, owner, automatic reconcile, H, launcher and S entries. Test old-first, new-first and stale retry after release, including a queued old descriptor and no effect before refusal. Run both actor orders, stable same-live/different-socket identity, worker broker, direct scratch restore with the borrowed token and independent parent/child handoff. Compare fresh observations after each new acquisition. Exercise newly wired W04 publishers, W12/E24, rollback, proof withdrawal and C37a–h at their genuine boundaries. Check the ratified cutover script, persistent fence and installed manifest against the actual staged paths. Any needed change goes through the L-act amendment again. |
| **E2** [act] [locks] [birth] [close] [boot] | M2, F-compose and F-open for the independent histories. | Re-run installed E.b on the proved subset, with B-0d lifted there alone. Test each fresh and resumed installed entry at its actual first-effect boundary. Use genuine published request, close intent and completion histories from the selected leg, and actual independent open cuts. Test refusal from those genuine histories at each still-gated entry or failed guard before its own prefix. On the ratified path, separately show the lawful continuation. Keep G03e ledger-only and G03f acknowledged/unacknowledged cuts independent. Preserve ordinary holds and separately exercise allowed safety paths. Keep the authorized teardown and any unreachable pending history held in §4. The reviewed manifest names every path allowed at L-act. |
| **L-act** [act] [locks] [boot] | E2, L1, L-act re-staging for the exact tested set and separate owner authorization. | Meet the cutover sequence and failure oracles in §3a. Record the external W01 before-privilege check, two configuration checks, boot fence, stale-actor refusals and current permit. |
| **L3 capture** [birth] [locks] [close] | L-act, B-3/B-5b, owner kit, signer and unlock. | Use enrolled, prepared and fenced instances. Run L3's actual intake, capture, verifier and writer witnesses, full READER demand, mid-session policy and same-boot stale receipts. Run the separately authorized W12/E10 distinct target while the source stays held. Test W47a where the actual preselection guard is eligible; place settled W47b at L5b. Run genuine START after verified IMAGE on a separate leg. Preserve a prepared pre-START leg for L4. |
| **L4 real restart** [boot] [locks] | L3, S-1 owner snapshot, qualified prepared leg and owner reboot/fault authority. | Use the prepared, fenced W39a leg outside §B9.7. Observe prior and new boot, actual mapping absence, restart accounting, W11/W20 topology, readiness order and explicit old-scratch disposition. Leave ordinary held where required. Perform W34, two-boot projection, W17f and W39b/W19 as in §3b. Use a separate actual boot/open interruption leg if the corresponding E2 fixture witness does not supply the needed real history. |
| **L5a Gate A ABANDON** [locks] | L-act, separate owner-authorized prepared instance after applicable OD-7 continuation, Gate A profile and independent proofs. | Use exact stopped original and no-write producers. Independently omit each W17 proof. Start with a valid plan and independently withdraw each proof before its real effect. Run positive ABANDON and P06 cuts as in §5. Use a separate lawful pre-barrier RESCIND cut with exact cleanup. |
| **L5b retirement and close** [locks] [close] [boot] | L5a selected leg, B-4 retirement, L-act, owner authority for each close and fault. | Run W30–W35, W47b–d and applicable C37. First prove same-boot removal, REQUEST binding and exact owner completion. Test real installed resumption and exact fence retirement. On the separate W33 cut, reboot only after exact completion and a successor awaiting ADOPT. Record disposition/projection separately for applicable unavailable scratch. |
| **L6a release and terminal de-enrollment** [locks] [boot] | L5b qualified, independent settled selection and the L6 external gates in §6. | Run genuine W07a–h and W17 RELEASE omission, W46/W47 dispositions and applicable W35 accounting. Reproduce RELEASE at its actual later checks, including explicit DEENROLL. Recheck TERMINAL at O's terminal projection. Test W10b history retention and same-instance re-enrollment refusal. |
| **L6b release and re-registration** [locks] [boot] | L5b qualified, a different instance with its own settled selection, L6 external gates and SC-5 disposition. | Prove release and settled ordinary entry, exact `_released` owner view, exact owner authorization and later S append and nonce consumers. Exercise all W15 states on independent eligible and refusal legs. Use the P08a fixture leg for the next-attempt PREPARE recheck. |
| **W25 closeout** [birth] [boot] | L0 record start and all live operations that create, use or dispose of keys. | Track each scratch generation and recovery-key acceptance separately. Record ciphertext remanence where applicable. W35 does not claim per-unit erasure. Record the policy qualification before each setup, time/boot and exact affected scope, incidents and continuity across handoffs, each authorized disposition and each witnessed scrub. Include L2, W40 and every separate reboot or fault branch. A gap or taint keeps the affected key entry and dependent qualification open pending exact authorized accounting. Sampling alone cannot certify an interval. The track completes when every key entry closes. |

### 3a. L-act owner cutover and failure path [act] [locks] [boot]

1. Hold ordinary live admission before installation and before any old or new entry can take effect. Verify that the entry fence survives an actual owner-authorized boot and precedes legacy service, boot, CLI and automatic entry. Cover an old entry trying to recreate a volatile lock. A mode-000 runtime inode alone provides same-boot evidence. Keep the boot test independent of L4's prepared restart and W33's selected reboot.
2. Run W01 with an external verifier before invoking any privileged entry. Verify the exact executable, interpreter, artifact hashes, owner and mode chain, unit and entry bindings against the reviewed manifest. E retains its earlier before-operation credit. Trace helper and boot protocol identity. Hold when a path, hash, owner, mode or interpreter differs or cannot be verified. Repeat identity checks over the exact set used for the probes and before ordinary admission.
3. With old actors excluded, seal and sync the exact legacy inode as ratified. Refuse a live holder, old waiter, stale acquisition or stale retry at the applicable guard. The same-boot seal and the persistent entry fence both need real installed evidence.
4. Use two separate installed configurations. The closed switch repeats G01, including first enrollment before a pending record and enrolled entry before its first effect. The controlled open configuration reaches the same approved open entries used after cutover while the separate ordinary admission fence remains held. Admit qualified positive paths with lawful O/S inputs and refuse still-gated paths at their exact boundary. The controlled probes confer no wider operation authority.
5. On probe failure, interruption, verifier loss, changed set, incomplete seal or uncertain boot fence, keep ordinary admission held. Record the exact cut and effects. On resumption re-observe the artifacts, legacy exclusion and persistent fence, then rerun both probes. A stale permit cannot resume the transition. A fixture-local permit provides evidence for its own verifier lifetime. Release ordinary admission only for the fresh verified scope after both probes and final identity check. Use only the installed permit and fence bound at L-act re-staging. Rollback or restoration of legacy admission requires its own owner-authorized, reviewed transition.

### 3b. L4 and the independent reboot witnesses [boot] [locks] [close]

- W39a uses a genuine enrolled PREPARED leg stopped before durable START intent. W39b requires measured unequal before/after device numbers for the same durable aid-1. Trace W19a cluster identity, W19b custody parent, W19c enrollment/manifest locator, W19d signed verifier with historical device value retained and W19e the installed checked-intent entry separately. An unchanged device number can finish W39a and leaves W39b plus those W19 claims open. A same-boot substitute needs a reviewed transition first.
- W34b and §B7.2 need two boots on the disposition trajectory. Finish the first through readiness. O must publish the exact durable disposition from its own fenced view with applicable positive copy/key evidence. On the second, separately authorized reboot, enter the real S path while readiness is absent and under shared lock, with a clean sample and matching active line. Require one exact projection, exact retry without duplication, and continued ordinary hold. Check wrong scope, unclean policy and missing/competing history separately.
- For genuine same-boot `abandoned-open` in a new boot, cut after a real durable open intent and before mapping. Re-enter the installed unit in that boot with verified absence. For genuine `unpublished_mapping_unverified`, cut on an independent branch after the physical mapper appears and before verified publication. Retain the incomplete mapping hold before close or retry. A close-intent hold cannot stand in for this open guard. Owner authorization covers each real reboot and interruption.
- W33 runs at B-4 retirement/M2 and L5b on the selected leg after measured same-boot removal, exact request and O completion. Its real successor must await adoption at the cut. Use fresh measured observations after reboot and the model's exact lineage checks. Classify any absent or conflicting successor separately. Earlier-boot absence permits only applicable accounting. Keep W40c at supplied classifier credit. This candidate schedules no optional live W40c rerun.

## 4. Enrolled fixture paths and lawful starts

Use fresh independent histories per destructive cut. Each enrolled fixture starts with B-0b owner publications, B-1 store/adapter, B-2 identity/nonce/copy producers, B-4 routing enrollment and B-5a's pre-launch capture prefix. M proves their composition and E.b proves installed refusal before B-0d. Repeat the applicable O AUTHORIZE, S ENROLL and O ACTIVE path for each new instance. For prepared legs take the real E23 route through settled PREPARED and exact registration. Run actual INVENTORY before a READER that needs it. Fixture keys are used throughout. The exact entry inventory comes from D3 r4, per-path first effects and the staged manifest.

| Named path | Earlier exits and lawful start | Installed entries and evidence |
|---|---|---|
| **F-launch** [birth] [locks] [close] | B-3 re-staging and a prepared enrolled fixture with B-5a's pre-launch boundary. | B-3 uses the E24 launcher at its real boundary, with H topology, S admission, supported direct/mediated callers and the owner lock counterpart. A prepared E24 positive requires the actual authorized reader scope and full-demand precheck before launch. B-5b qualifies the complete E24 transaction. Where B-3 reaches only the isolated launcher boundary, keep the caller positive at B-5b and exercise the applicable refusal first. A real opposing O admission/exclusion test proves the launch boundary. An O close effect needs F-selected. Check before work root, sweep or allocation use. |
| **F-capture** [birth] [locks] | B-3, fresh settled prepared and registered legs, B-5a prefix and actual INVENTORY. | B-5b uses real capture, reader, sealer, copy writer, verifier, rotation and restart/reacquisition via their installed entries. Use the actual E24 route. Keep a separate genuine IMAGE→START cut. |
| **F-selected** [locks] [close] [boot] | B-3, B-4 re-staging for the selected close and a separately authorized Gate A fixture profile with actual original-admissibility and no-write producers. Use the prepared fenced prefix and applicable OD-7 continuation. No START intent, START row or trace of target write. | B-4 retirement drives real S ABANDON and reconcile, removal/REQUEST, O installed request read, readiness withdrawal, intent, direct close, completion/re-report, fresh-O fence retirement, installed boot/open and successor, S automatic reconcile, ADOPT and cleanup. Use separate cases for ledger-only request, published request, close intent, completion, open/readiness and acknowledged request. Use a separately authorized fixture reboot for W33. |
| **F-prebarrier** [locks] | Fixture enablement; actual PREPARE publication cut, Gate A if RESCIND. | W05a/b and W06. Actual S PREPARE, authority, J and reconcile/RESCIND as applicable. Test each early prefix before later phases can mask it. Compose at M2, then use phase-specific L5a and L6 controls. |
| **F-compose** [act] [locks] [birth] [close] [boot] | L-act re-staging, B-3/B-4 retirement/B-5b and M/E.b. Repeat fresh F-capture, F-selected and F-prebarrier legs for the relevant witnesses. | M2 then E2. Installed boot, owner and supervisor CLI, H, automatic and explicit resume, restore entry, copy writer and launcher. Check every affected D3 E01–E35 path at its actual reachable phase. Apply OD-4 on a separate leg after E as previously allocated. |
| **F-open** [boot] [locks] [act] | M2 for E2. Fresh enrolled instance with lawful boot/open, independent of a retirement intent. Owner-approved isolated reboot for the new-boot cut. | Installed O boot/open, H readiness and S entry. Use the two §3b cuts for same-boot accounting and post-mapper hold. Pending FIRST reboot and W24a pending-enrollment remain separate. Use a true AUTHORIZE/ENROLL prefix and actual policy observation where a lawful pending history survives. Otherwise keep P04 and pending W24a as recorded holds for the enrollment/policy producer owner. |
| **F-disposition** [boot] [locks] [close] | S-1 and exact retired bound/unbound or requested scope from the relevant B-4 path. Positive every-copy/key producer as applicable. | O DISPOSE/RESOLVE_UNBOUND and real S §B7.2 projection/control. Exercise exact cleanup only after authorized projection. Use a separate readiness-absent branch at E2 if genuine records are available. L4 owns the required genuine two-boot case. Without the precise producer hold the positive and any dependent cleanup. S-1 does not grant copy or key authority. |
| **F-release** [locks] [boot] | Separate OD-5 implementation, applicable Gate C exits and independently authorized eligible selection and accounting. | Distinct terminal, eligible released-active and retained-intent histories for applicable L6 fixtures, then L6a/L6b. Add an independent P08a leg after actual settlement with active enrollment, no retained intent, fresh unbound scratch and valid new PREPARE. |
| **F-teardown** [boot] [act] | Held pending separate §B9.4 review, scope and real permit/history producer. | W40d/G03c genuine installed boot, teardown and automatic resume stay held. Carry fresh refusal and supplied resumed-state credit from E. Enrolled teardown remains gated in E2 and L-act. |
| **F-started** [boot] [locks] | Held for separately authorized §B9.7 fault scope, genuine B-5b START, applicable Gate A/Gate C producer and S-1 where DISPOSE is used. | F97a cuts after synced START intent, F97b cuts at actual raw/settled START before WRITE, F97c uses real durable WRITE authority, independent target trace observations and exact disposition. Keep results from these cuts separate from W39a. Gate C owns the real target writer and W48. |

**F-selected positive sequence.** Create a real prepared fence from the enrolled prefix. Apply and settle ABANDON under Gate A using one exact stopped original and an independent no-write measurement. Run the two omissions on fresh cuts. Do not seed SELECTED. Check signed/historical inputs where the Gate A profile requires them. Confirm the selected aid-1 and role/generation. Enumerate inventory independently, measure last use under the ratified exclusion and remove only scoped disjoint scratch. Sync the effect and observe actual removal before its append. REQUEST binds that removal and its digest while the mapping is current in that same boot. Publish the exact request durably. O obtains fresh exclusion, persists the request-bound execution fence, withdraws readiness and publishes the exact model intent. Release its own mount pins before final last-use and execute the direct close. Require its own verified absence, attribution sync and readback, and exact model completion. Retire the execution fence under fresh exclusive O before supervisor re-entry or successor work. Publish the fresh successor through readiness, then S acknowledges with ADOPT and removes only the acknowledged or lawfully disposed request where the model permits. Test each effect and sync cut separately.

**Execution fence handoff [close] [boot].** Complete the B-4 close glue amendment and re-staging before enabling the F-selected close. Under fresh exclusive O, re-observe the exact owner store. Require `retirement_completion` to match the whole request, generation and boot. Match the fence's mapping scope and file identity. Unlink the fence, sync the parent and read back absence under the same fresh lock. A crash before completion, mismatched scope, a still-mapped unmounted role or absence with only an attribution receipt holds. A durable completion can be re-reported. Test death after completion, before and after unlink, after parent sync and after readback. Where the fence survives, require the same rule on retry. Check fresh S admission and a later valid close on this root. Apply the existing model guards to successor reservation, open, readiness, ADOPT and request unlink. Earlier-boot verified absence still reaches only the model's accounting path. A different retirement rule needs a B-0d amendment.

**Fixture hold rule.** The Gate A fixture authorization and proof producers are entry conditions to be supplied. This candidate claims no present Gate A or enrolled selected execution. If they or the authorized fixture reboot are missing, B-4 cannot pass those required W30–W33/W47 cases. W32 enrolled completion, W33 real reboot, G03 selected history and dependent M2/E2/L-act credit stay open. Supplied observations retain their original R14 credit. Distinct installed open, pending, disposition, started-fault and teardown cases carry the holds in this table. Evidence from a refusal at one gate cannot close a deeper producer or guard.

## 5. Proof consumers and witness allocation

Use the full oracle, producer/consumer, lawful start, prerequisites and held remainder in the bound D4 r7 row when taking an exit. The allocation below gives the destination for every nonempty successor cell. The r7 composed subrows also apply. W04 uses every applicable replacement cut, before file sync, after file sync before rename, after rename before parent sync and after parent sync. For an admissible unlink use cuts before/after unlink and parent sync. Inject returned sync faults separately. W12 is by installed entry and phase. W17 is by decision and proof source. Preserve exact model reasons at the reached guard.

### Proof consumers under R14

| Proof | Actual check and consumer | Binding-only consumer or held scope |
|---|---|---|
| FIRST | Actual ENROLL and owner activation recheck the exact authorization/FIRST claim at their respective boundaries. P04 pending reboot needs its own lawful prefix. | Active admission reads exact tuple and status. |
| ABANDON | At F-selected/L5a, recheck the same original and independent no-write claim, with identical digest before append and before A projection and through apply. Cut after durable selection intent before append. Cut again after append before A projection. Restart or reacquire and prove the same claim at each cut. A real reboot needs a reachable and authorized exact start. | J/settlement bind the projected selection. RESCIND checks its own scoped proof at the decision. Its cleanup binds the canceled phase and exact fences. |
| IMAGE | B-5b/M2/L3 re-invoke IMAGE at START planning/intent publication, append/apply and A projection. Verify canonical historic inputs across process/session loss. L4 does prepared revalidation where that consumer can be reached lawfully. | J and settlement bind the checked START/A record. WRITE rechecks IMAGE in its Gate C scope. |
| FORWARD, CORRECTED, RETAIN, EXCHANGE and FORENSIC_GUARD | The real written or retained claim is rechecked at the applicable append, A projection and apply. Corrected scope needs exact RETAIN and EXCHANGE and a current forensic guard. Retained-intent projection, settlement and EXCHANGE admission check RETAIN as specified. | Applicable J/settlement and later decisions consume exact records. These producers are held for Gate C or separately authorized written-result governance. |
| RELEASE | L6a/L6b check genuine post-append authority projection/apply, settlement, J clear and marker clear. Reproduce at settled ordinary entry independently, at next-attempt PREPARE on F-release/P08a, and at DEENROLL on L6a/P08b. Use process/session and lawfully reachable reboot rechecks. Withdraw only the selected proof from a valid RELEASE plan for W17d. | Retain the exact release row and selected aid-1 for later released consumers. Do not derive new authority from cleanup position. |
| TERMINAL | L6a O rechecks TERMINAL on the exact terminal manifest at plan and apply. | Later entry uses terminal status and retained history. |
| REMOVE | The original REMOVE_PATHS proof comes from measured physical removal and parent sync, with selected scope and last-use under exclusion. | L5b/B-4 REQUEST consumes the exact removal row, digest, filesystem, role and current generation. Exercise the genuine accepted and altered binding. There is no fresh REMOVE check here. A reboot before request publication cannot supply the same-boot measured removal trajectory. |
| REREGISTER | L6b O AUTHORIZE_REREGISTER checks its own proof for the exact eligible scope after the `_released` S-1 check. | S's actual REREGISTER append binds authorization, release head, roles, object identity and digest. After loss or restart at the nonce boundary, S uses the captured binding, current PREPARE and fresh receipts. Prove acceptance of the exact binding and refusal of mismatch. There is no fresh REREGISTER check at either consumer. |
| READER, WRITE, DISPOSE, POLICY, IMAGE_GONE and ACCOUNT | Use a current check at the operation that originates the proof. A different role, incident or scope requires its own proof. | IMAGE/START bind reader authorization. Selection binds actual write authority and the authorized cut. S projection uses the exact O disposition. Policy taint/clear uses exact record and receipt. SEAL uses retirement evidence and closed scratches. RELEASE binds the accounted row before its own check. |
| PREPARE, OWNER_CLOSE and CLOSE_RESULT | Fresh checks at their actual current-scope boundaries. PREPARE also runs at applicable nonce intent apply. O close and same-executor completion each have their own current check. | A boot owner observation has a different scope from request close. Re-report binds the exact durable completion. |

W15a–f use eligible released-active histories, with separate uninterrupted, lost-before-first-intent and after-intent renewal cuts. Vary only release head, role authorization or selected live slot at their actual refusal guards. W15g–i use independent retained-intent histories for custody-only, stage-only and both. Those histories need their actual authorized producer. W07a–h require actual RELEASE and exact prior ACCOUNT and selected aid-1. Use independent prefixes for exact settlement, unsafe A/J/marker combinations, each cleanup effect and settled ordinary entry. Use W17c's displaced-copy proof at the actual custody or disposition boundary.

### Allocation of D4 r7 successor cells

The destination column restates r7 for each successor-bearing row. Apply §3–§5 to resolve named branches and holds. “L5” means L5a for selection and L5b for requested retirement. “L6” means L6a/L6b by consumer. Retirement means B-4 retirement. The design marks attach to each row through the cited stage cells. In particular, every added owner-close or boot case carries [close]/[boot] as applicable, every launcher/sink case carries [birth], every actor or ownership handoff carries [locks], and W01, G01–G03, M01, C37g and ACT also require [act] at installed activation. These marks require review of the affected sub-cases as well as the stage exit.

| D4 r7 witness | Successor exit or hold |
|---|---|
| W01 (before privilege) | L-act. |
| W02 | M2/L3/L5/L6 for added effects; see P01–P10. |
| W03b | L4. |
| W03c | M2 added owner paths. |
| W04a | M2 later phase appends. |
| W04b | B-5b START; L5a ABANDON; Gate C written selection. |
| W04c | B-5b/M2 later phase J. |
| W04d | L6a/L6b released cleanup. |
| W04e | B-3/B-5b or M2 at the first lawful bound temporary-cleanup caller. L6b replacement registration. |
| W04f | L6a terminal owner publisher. |
| W04h | L3 mid-session and full child path. |
| W04i | L4 restart. E2 F-open for genuine post-mapper incomplete-open. |
| W04j | L4 boot; close-dependent readiness W04n. |
| W04k | L4 genuine two-boot and L5b requested scope. |
| W04l | B-4 retirement/M2 selected prefix; L5b exact same-boot completion. |
| W04m | B-4 retirement/M2 and L5b with actual removal and close. |
| W04n | M2/E2 and L5b after exact completion. |
| W04o | L6a terminal; L6b actual eligible release authorization. |
| W05a | F-prebarrier and M2 with actual PREPARE and Gate A for RESCIND. L5a and L6 by phase. |
| W05b | F-prebarrier and M2 with actual PREPARE and Gate A for RESCIND. L5a and L6 by phase. |
| W06 | F-prebarrier and M2 with actual PREPARE and Gate A for RESCIND. L5a and L6 by phase. |
| W07a | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07b | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07c | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07d | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07e | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07f | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07g | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W07h | L6a/L6b genuine prefixes and RELEASE rechecks. |
| W08 | M2/L4/L6 added scopes. |
| W10b | L6a. |
| W11 | L4 reboot. |
| W12/E01 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E02 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E03 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E04 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E05 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E06 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E07 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E08 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E09 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E10 | L3 separately owner-authorized distinct target, source remains held. |
| W12/E11 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E12 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E13 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E14 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E15 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E16 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E17 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E18 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E19 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E20 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E21 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E22 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E23 | L3 real E23 prepared prefix needed for L3 capture; never count merely injected preparation. |
| W12/E24 | B-5b/M2 and L3 capture, READER/IMAGE/START, actual START on distinct branch from L4. |
| W12/E25 | L5a original/no-write omissions and lawful selection; exact RESCIND case separately. |
| W12/E26 | L5b selected scratch, L6a/L6b release, Gate C as applicable for written result. |
| W12/E27 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E28 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E29 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E30 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E31 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E32 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E33 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E34 | E2 installed fault variants; L3 affected live entry with lawful prepared fence. |
| W12/E35 | E2 F-selected/F-open for real resumed history and F-teardown when authorized. L4 actual boot. L5b real selected owner close. |
| W13 | L4 prepared, L6a terminal, F-started when separately authorized under §B9.7. |
| W14a | L4 reboot control where eligible; uninterrupted installed intent requires a supervised driver holding capture through first intent. |
| W14b | L4 reboot control where eligible. |
| W14c | L4 reboot control where eligible. |
| W15a | L6b. |
| W15b | L6b. |
| W15c | L6b. |
| W15d | L6b. |
| W15e | L6b. |
| W15f | L6b. |
| W15g | L6b. |
| W15h | L6b. |
| W15i | L6b. |
| W16.1 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.2 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.3 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.4 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.5 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.6 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.7 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.8 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.9 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.10 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.11 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.12 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W16.13 | L4 scratch loss, L6b eligible replacement. Protected cleanup takes the bound successor path at its first lawful caller. |
| W17a | L5a Gate A original-intent, append, projection; both exact omissions and positive. |
| W17b | L5a Gate A original-intent, append, projection; both exact omissions and positive. |
| W17c | L3 custody, L4 exact unavailable disposition, L5b removal overlap, L6a/L6b authorized disposition/replacement. |
| W17d | L6a/L6b valid RELEASE plan and §5 later rechecks. |
| W17e | L3. |
| W17f | L4. |
| W18.1 | W19 at actual L4 measured inequality. |
| W18.2 | W19 at actual L4 measured inequality. |
| W18.3 | W19 at actual L4 measured inequality. |
| W18.4 | W19 at actual L4 measured inequality. |
| W18.5 | W19 at actual L4 measured inequality. |
| W18.6 | W19 at actual L4 measured inequality. |
| W18.7 | W19 at actual L4 measured inequality. |
| W18.8 | W19 at actual L4 measured inequality. |
| W18.9 | W19 at actual L4 measured inequality. |
| W18.10 | W19 at actual L4 measured inequality. |
| W18.11 | W19 at actual L4 measured inequality. |
| W18.12 | W19 at actual L4 measured inequality. |
| W19a | L4 per consumer. |
| W19b | L4 per consumer. |
| W19c | L4 per consumer. |
| W19d | B-5b real verifier, L4 per consumer. |
| W19e | L4 per consumer. |
| W20 | L4. |
| W21a | B-3 fixture, B-5b full run, L3. |
| W21b | B-5b and L3. |
| W22a | B-3/B-5b and L3. |
| W22b | B-3/B-5b and L3. |
| W22c | B-3/B-5b and L3. |
| W23a | B-3 at real launcher/sink boundaries, L3 full checks. |
| W23b | B-3/B-5b and L3. |
| W24a | B-3 actual launcher and in-use. L3 full in-use. E2 F-open independent pending-enrollment case, held if unreachable. |
| W24b | B-3 at real launcher and in-use boundaries, L3 full in-use. |
| W25 | W25-track through each scratch-key disposition and recovery-key scrub. |
| W26 | B-3/B-5b, L3. |
| W27a | B-3/B-5b and L3, under applicable writer scope. |
| W27b | B-3/B-5b and L3, under applicable writer scope. |
| W27c | B-3/B-5b and L3, under applicable writer scope. |
| W28a | B-3 fixture capacity controls. Actual stage-build writer under Gate C. |
| W28b | B-3 fixture capacity controls. Actual stage-build writer under Gate C. |
| W28c | B-3 fixture capacity controls. Actual stage-build writer under Gate C. |
| W29a | B-3/B-5b and L3, under applicable writer scope. |
| W29b | B-3/B-5b and L3, under applicable writer scope. |
| W29c | B-3/B-5b and L3, under applicable writer scope. |
| W30a | B-4 retirement then M2/L5b after authorized selection. |
| W30b | B-4 retirement/M2/L5b. |
| W31a | B-4 retirement/M2, L5b. |
| W31b | M2/E2 installed, L5b. |
| W32a | B-4 retirement/M2, L5b. |
| W32b | L4 real restart. Separate L4 or E2 F-open reboot and same-boot accounting on verified absence. |
| W33a | B-4 retirement, M2, L5b. |
| W33b | B-4 retirement then M2; L5b real. |
| W34a | B-4 retirement F-disposition where lawful. L4 genuine and L5b requested/disjoint cases. |
| W34b | B-4 retirement F-disposition where lawful. L4 real two boots, E2 F-disposition or L5b for other lawful readiness-absent variants. |
| W34c | B-4 retirement/M2 and L5b. |
| W35 | L4/L5b scratch accounting; L6 terminal. |
| W39a | L4. |
| W39b | L4 conditional on measured inequality. W19 stays open without it. |
| W40c | Supplied-state control stays. A later voluntary rerun requires a separate never-enrolled L0-qualified owner-authorized reboot branch. |
| W40d | E2 F-teardown genuine hold pending §B9.4 review, scope and lawful producer. |
| W41a | B-5b/M2 and L3. |
| W41b | B-5b and L3 each applicable real intake. |
| W42a | B-5b/M2 and L3. |
| W42b | B-5b/M2 and L3. |
| W42c | B-5b/M2 and L3. |
| W42d | B-5b/M2 and L3. |
| W42e | B-5b/M2 and L3. |
| W42f | B-5b/M2 and L3. |
| W42g | B-5b/M2 and L3. |
| W42h | B-5b/M2 and L3. |
| W43a | B-5b and L3. |
| W43b | B-5b and L3. |
| W44a | B-5b/L3 real capture path. |
| W44b | B-5b and L3. |
| W44c | B-5b and L3. |
| W45a | B-5b/M2 and L3. |
| W45b | B-5b/M2 and L3. |
| W45c | B-5b/M2 and L3. |
| W45d | B-5b/M2 and L3. |
| W46a | B-5b/L3 through real sealer. L6a/L6b applicable removal/disposition controls under OD-5, with the copy obligations intact. |
| W46b | B-5b/L3 through real sealer. L6a/L6b applicable removal/disposition controls under OD-5, with the copy obligations intact. |
| W46c | B-5b/L3 through real sealer. L6a/L6b applicable removal/disposition controls under OD-5, with the copy obligations intact. |
| W47a | L3 if its preselection caller reaches the guard. F-selected/L5b if actual guard needs selection. Positive at L6 under OD-5. |
| W47b | F-selected/L5b at actual settled SELECTED. Positive at L6 under OD-5. |
| W47c | B-4 retirement/M2 and L5b. |
| W47d | B-4 retirement/M2 and L5b. |
| W48 | Held externally for owner-authorized Gate C. |
| P01 | M2/L3/L5/L6 for authenticated later paths. |
| P02 | L5a and applicable successor exact scopes. |
| P03 | M2 with added producers and consumers. |
| P04 | E2 F-open pending reboot where the actual producer can reach it. Otherwise held. |
| P05 | B-5b/M2/L3 real, L4 prepared revalidation on pre-START branch where applicable; WRITE Gate C. |
| P06 | L5a process and reacquisition, reboot if reachable. |
| P07 | Gate C or separately authorized written-result governance. |
| P08 | L6a/L6b, including distinct true ordinary entry after settled release. Explicit PREPARE and DEENROLL rechecks are P08a/b. |
| P08a | Independent F-release at the L6 boundary before any fresh PREPARE. |
| P08b | L6a terminal trajectory. |
| P09 | L5b REQUEST; L6a TERMINAL; L6b append and nonce. |
| P10 | B-5b/L3, L4, L5b, L6 and Gate C by actual check. |
| I01 | B-5b/L3, L5a or Gate C by intent. |
| I02 | Same destinations as I01. |
| RB01 | M2 with added producers. |
| RB02 | M2/L4/L5b later records. |
| FW01 | B-5b genuine START, Gate C real writer, Gate A independent ABANDON/RESCIND proofs. |
| FW02 | L4 and later proof-eligible paths. |
| F97a | F-started intent cut, held pending its authority and producers. |
| F97b | F-started real START cut, held pending its authority and producers. |
| F97c | F-started actual WRITE-authority cut, held pending its authority and producers. |
| G01 | L-act separate closed config recheck at the same switch boundary. |
| G02 | E2 and L-act qualified subset open config. |
| G03a | E2 F-selected after real measured removal and published request. |
| G03b | E2 F-selected after genuine durable owner close intent. |
| G03c | E2 F-teardown on held §B9.4 branch if separately authorized and produced. |
| G03d | E2 F-open genuine post-mapper incomplete-open branch. |
| G03e | B-4 retirement/M2/E2 with lawful selected prefix. |
| G03f | B-4 retirement/M2/E2 F-selected and L5b, on independent completion and acknowledgement cuts. |
| G04 | L4 two-boot §B7.2. Separate L4 boot-open cut or E2 F-open reboot for genuine abandoned-open. |
| M01 | M2 and C37g expanded post-ratification scope. |
| C37a | M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37b | B-3 at actual launch/concurrent-close boundary, M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37c | M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37d | M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37e | B-3 at actual launch/concurrent-close boundary, M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37f | B-3 at actual launch/concurrent-close boundary, M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37g | M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| C37h | M2/E2; live L-act for stale/cutover, L3 for child and L5b for owner-close orders. |
| ACT | Successor R13 staging and order. L-act glue review, ratification and re-staging precede M2 and E2. L-act precedes L3. |

### Composed subrows that also carry forward

| r7 composed subrow | Destination |
|---|---|
| W04a, W04b/c/d | M2 later real ledger appends. B-5b/M2 actual START intent, A and J. L5a actual RESCIND and cleanup. L6 closure and J/marker unlink plus parent sync. Gate C written selection. |
| W04e/f/h/j | Protected temporary unlink on its authorized bound caller with cut/fault sequence. L6b replacement registration, L6a terminal owner publisher, L3 in-use policy, L4 boot marker and L5b close-dependent readiness. |
| W12/E01–E09, E11–E22, E27–E34 | E2 installed per-entry cuts. L3 uses independently authorized applicable callers at their real custody and launch boundaries. |
| W12/E10 and E23–E26, E35 | L3 distinct-target positive with held source and genuine E23/E24. B-5b/M2 capture. Gate A/L5a true RESCIND or ABANDON, L5b selected, L6 released, Gate C written. E2 genuine resumed entries and L4/L5b actual boot and selected close. |
| W14b/c | L4 reboot renewal or reacquisition where eligible. Retain L1's actual mount/identity checks. |
| W16.11, W18.9/.10, W18.1/.11 | L4 real kernel measurements on surviving and independently recreated objects. Complete equal-tuple supplied cases retain classifier credit. Retain L1 real pin checks. |
| W18.2/.3 and W18.12 | L4/W19 real device inequality, with existing L1 cross-filesystem observations preserved. B-5b actual signed verifier and L4 real recheck, preserving signed historical device fields. |

## 6. Owner-held items and implementation residuals

| Item | Held by and effect |
|---|---|
| B-0d set and cutover [act] [locks] [birth] [close] [boot] | Owner ratifies the reviewed amendment and all mechanism-bearing code before applicable staging or enablement. Owner separately authorizes and performs L-act on the exact installed set. |
| OD-2 before L0 | Owner decides and records operating policy over key lifetimes. Turn off swap and resume, apport crash handling and hibernation as applicable, prove the other §B3.3 policy conditions and start W25 before any key on every live setup. Only the owner can qualify continuity between samples. |
| Fixture Gate A and fault scope | Owner authorizes the F-selected and F-prebarrier Gate A setup, its real proof sources and scoped fixture faults/reboots. Separately authorize live L5a and affected L5b work. The implementation team cannot infer a selection right. |
| Live fault authorizations | The owner binds each setup, ledger slot, enrollment, unlock, reboot, interruption and live fault cut. Bind scripts and expected observations first. Cover L2, distinct target, cutover failure/recovery, L4 two boots and topology/restarts, L5b W33 and the L6 controls. Privileged real-system actions remain owner-run. |
| S-1 and copy/key authority | R13/producer-contract owners and implementer supply O's fenced snapshot before genuine DISPOSE and L4, and independently at the `_released` consumer before L6b. Copy/key owners provide exact evidence under §B4.4, §B9.1 and OD-2 as applicable. Hold positive disposition or release without it. |
| OD-5 and L6 | Owner decision on the seal, a separately authorized implementation, any reviewed and ratified model rebind, and applicable Gate C items. L6a and L6b keep independent start states and authorizations. |
| SC-5 before L6b | Owner decides whether OD-7's residual covers the exact AUTHORIZE_REREGISTER→REREGISTER object-identity handoff. D4/R13 states what measured `Directory.object_id` means. A scope change to the model needs its own review and ratification. Hold the genuine handoff until resolved. |
| 0.42 §B3.5 reason-label erratum | Owner dispositions the text erratum. W44a uses the frozen model's operation-specific reason now. Preserve the held behavior and the part 1 evidence scope. |
| SC-8, W28a–c | Owner decides completion scope at Gate C. Gate C supplies the actual corrected stage-build writer. B-3 retains its fixture capacity controls at their own scope. |
| §B9.4, §B9.7 and Gate C | Owner separately reviews enrolled teardown and any started fault trajectory. The held F-teardown and F-started branches grant no admission. W48 and applicable written, exchange, retention and credential effects stay with Gate C. |
| Completion | After L5b, owner can authorize separate OD-5 work or explicitly narrow required scope. Until all required live rows, W25 entries and R14 obligations pass, the result is a checkpoint. Only the owner accepts the increment. |

| Part 1 residual | Destination and release condition |
|---|---|
| W01 external check, exact installed-set review and persistent boot entry fence [act] [locks] [boot] | The L-act glue amendment reviews and binds the script, fence and permit. Re-staging fixes the manifest for M2/E2. L-act verifies it before privilege and after actual boot. See §3a. |
| Same instance under different sockets, B-4 r3 N-4 and N-5 [locks] [birth] | B-3 binds actual measured owner identity and checks each entry. B-5b uses that shared identity for every cross-process copy writer. M2 repeats both orders, exact-token direct scratch path, worker brokering and parent/child handoff, including stale retry. An independent child gets fresh authority after the parent drops an incompatible reservation. Check before sweep or any first effect. |
| Execution fence and native/owner integration [close] [locks] [boot] [birth] | The B-3 glue amendment binds attempt-group creation, native launch and last-use sources. The B-4 close glue amendment binds the direct close backend, request scope, durability and fresh-O fence retirement under §4. M2/E2 and L5b test installed re-entry. Missing or ambiguous references hold. A required detached or late mutation reopens B-0d. |
| Q-1 full READER demand [birth] | B-5b and L3, before allocation-using writes. PREPARE uses only the pre-launch envelope at plan and apply. Retain the PREPARED fence on later refusal. |
| Reboot-dependent witnesses [boot] [close] [act] | L-act early boot fence, L4 W39/W19, W11/W20, W17f, restart accounting and two-boot W34/§B7.2. E2 F-open or separate authorized L4 open cut as appropriate. B-4 retirement/M2 and L5b W33. W40c stays supplied. |
| Candidate 14 B-2 erratum | Record at the next workplan/implementation disposition. A known partial temporary stays held while cleanup is gated. Complete but unsynced temporary loses its receipt and needs fresh round 11i sync. Same-boot recovery after EIO does not qualify power-loss durability. |
| D4 W24a erratum | Next witness table revision records supervisor-first witness before the later readiness, topology, serial, receipt-loss and projection holds. Preserve its distinct supplied pending-enrollment classifier. |
| R13 T-5 `postmaster.pid` | R13 owner resolves exact regular PID file admission or explicit inventory hold before the affected crashed-stage scope can qualify. Current inventory hold remains where applicable. |
| D3 r4 change-map erratum | Next D3 change map records the resumed-teardown evidence-column edit: B-0b same-boot fixture continuation and later-boot refusal, E.b supplied enrolled scope. |

Retain the exact reviewed manifest, entry and instance bindings, evidence for each completed, refused or held cut, source records for restored proofs, owner authorizations, key accounting and restart provenance. The review and owner can use these to find which actor took an effect and which precondition was measured. Test or run records may identify a key entry by scope. Keep secret bytes out of all retained evidence.

## 7. Candidate 14 §7 trace and Candidate 9 carry-forward

| §7 item and source finding | Where met |
|---|---|
| **1. Candidate 14 post-B-0d handoff.** Plan every stage excluded from its bounded predecessor plan, up to key disposition. | §3 graph and exits, §3a–b live cuts and W25-track. |
| **2. Sol on Candidate 9, SC-2.** Enrolled fixture exits need real predecessors and named owner and resumed entries. Live qualification cannot prevent the fixture runs that supply it. | §3 fixture/live rule and §4 path matrix. |
| **3. Sol on Candidate 9, blocker 2.** W30–W33/W47 need actual selected state, including W32 same-boot request completion. Seeded selection only classifies. | F-selected and hold rule in §4. B-4/M2 before E2. Separate W33 reboot in §3b. |
| **4. Sol on Candidate 9, blocker 3.** Name the saved ABANDON cuts, REQUEST's bound removal and L6b's distinct append and nonce consumers. A new check and a record consumer have different evidence obligations. | §5 proof table and §§3–4 trajectory. |
| **5. Sol on Candidate 9, major.** Hold ordinary admission through interruption and probe failure, while controlled probes reach the actual open entries. Exclude stale actors even after handoff. | §3a, M2 three orders and ACT. |
| **6. Earlier workplan and 0.37 findings.** Preserve the real prepared reboot, Gate A no-write selection, separate L6 starts, actual sealer and actual removal controls. Repeat 0.37 witnesses enrolled. | L4 W34/W39b/W19, L5a W17, L6 W15, B-5b/L3 W46c, F-selected/L5b W47 and C37a–h in §§3–5. |
| **7. Reviewed B-0c R14 allocation.** Carry every r7 successor part and its lawful predecessor/hold. | §5 and r7 composed subrows, §4 for named and held histories. |
| **8. Candidate 9 §§2–4.** Preserve post-B-0d criteria and apply the corrections and moved tests explicitly. | Map below. Original criteria apply unless Candidate 14 or reviewed r7 corrects placement or scope. |

| Candidate 9 carry-forward criterion from Candidate 14 §7.8 | Status | Destination |
|---|---|---|
| R13 steps 2–6, exact staging, reopen on bound change, named fixture integration, M/E plus staged exits before M2, E2 only for ratified paths and L-act before L3 | Carried | §§1–4 and ACT |
| L-act matched hashes, boot unit and helper protocol, separate closed/open checks, qualified positives and stale exclusion | Carried with §7 item 5 | §3a and ACT |
| W12 separately authorized distinct target with source held | Carried | L3, W12/E10 |
| W17 same-boot and reboot stale receipts | Carried | L3 W17e and L4 W17f |
| W46a/b sole-copy/uncertainty controls and W46c lawful positive through sealer | Carried | B-5b and L3, W46a–c |
| W47 refusal of positive disposition on apparent absence and wrong-generation/overlap controls at removal | Carried with r7 placement | L3 W47a when eligible, F-selected/L5b W47b and B-4/M2/L5b W47c/d |
| W39a can pass on unchanged device number, W39b and dependent W19 stay open, same-boot alternative needs reviewed transition | Carried | L4 and §3b |
| Fresh REMOVE and REREGISTER reproduction as formerly written | Corrected by R14 | L5b exact REQUEST binding, L6b exact owner authorization append and captured nonce binding, §5 |
| L6a/b require OD-5 decision, separate implementation, any required reviewed/ratified model rebind and applicable Gate C | Carried, owner-held | L6a/L6b and §6 |
| Gap-free W25 through every scratch-key disposition and recovery-key scrub | Carried | L0, every live setup and W25 closeout |
| Owner authority for unlock, reboot and live faults | Carried, owner-held | Each live row, §6 |
| W10 terminal retention and same-instance re-enrollment refusal, and positive AUTHORIZE_REREGISTER | Moved from predecessor | L6a and L6b respectively |
| Genuine resumed retirement request, close intent and teardown at installed entries | Moved from E.b, with §B9.4 hold | B-4 retirement/M2/E2 F-selected and L5b. E2 F-teardown stays held. |
| Genuine START after verified IMAGE, READER and IMAGE positives | Moved from M | B-5b/M2 and L3, distinct START leg |
| Restart accounting after measured earlier-boot absence | Moved from predecessor | L4 real boot |
| Genuine §B7.2 two-boot exact owner disposition, projection, idempotent retry and ordinary hold before readiness | Moved from predecessor | L4 with S-1 and qualifying copy/key record |
| Genuine same-boot post-mapper interrupted open, before close or retry | Moved from predecessor | E2 F-open; separate L4 leg where applicable |

## 8. Estimated effort

These are engineering estimates after the required inputs are available. Review and repairs are included as ranges. Owner sessions, Gate A, OD-5 and Gate C have independent schedules.

| Stage | Rough effort |
|---|---|
| Joint review, disposition and exact staging | 1–3 engineering days, plus owner ratification |
| B-3 glue amendment, cross-family review and re-staging | 1–3 engineering days, plus owner ratification |
| Fixture enablement and B-3 execution | 3–5 days |
| B-5b | 3–5 days |
| B-4 close glue amendment, F-1 review and re-staging | 1–3 engineering days, plus owner ratification |
| B-4 retirement, S-1 and fixture reboot branches | 4–7 days after Gate A fixture inputs. Can overlap B-5b. |
| L-act glue amendment, cross-family review and re-staging before M2/E2 | 1–3 engineering days, plus owner ratification |
| M2/E2 on the re-staged cutover set | 3–5 days |
| L-act and L3 | 2–3 owner sessions, including cutover boot |
| L4 and L5a/L5b | 3–5 owner sessions, paced by the independent reboot and fault authorizations |
| L6 and W25 | L6 after its separate implementation and gates. W25 runs from L0 to the last key disposition or scrub. |

## Reviewer questions

1. Can F-selected reach settled ABANDON, exact same-boot removal and owner completion with the stated Gate A inputs, then reach a real W33 cut before ADOPT? Which stage must hold if an input is absent?
2. Can any of the old entries acquire authority during cutover, after interrupted verification or across real boot? Do both installed probes reach their own guard while ordinary admission holds?
3. Does the exact installed-set review bind all mechanism-bearing glue before use? Is W01 external and before the first privileged entry?
4. Does S-1 put the right fields in O's snapshot for DISPOSE and `_released`, with the appropriate exclusive acquisition and separate copy/key authority?
5. Does every r7 successor row reach the actual producer and consumer on its named trajectory? Try to falsify the ABANDON, REQUEST, RELEASE and re-registration allocations using independent cuts and exact record changes.
6. Do any exits assume a producer, fixture, reboot, proof or authority that only exists after a dependent exit? Check the distinct-target, two-boot disposition, pending-enrollment and enrolled teardown scopes.
7. Do the [birth], [locks], [close], [boot] and [act] marks cover every affected exit if review changes r2? Does the enrolled C37 coverage distinguish cutoff from elapsed latency and same-boot exclusion from persistent entry fencing?
8. Can a key, retained copy or live R14 obligation disappear from the completion record on any branch? Verify the owner-held SC-5, SC-8, reason erratum and OD-2 boundaries.

## Change map from candidate 1

[Candidate 1](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_1_2026-12-19.md) · [Claude review](UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md)

| Finding or design delta | Sections changed |
|---|---|
| G-1 | §§1, 3, 3a, 4, 6 and 8. Add explicit amendment, cross-family review, owner ratification and re-staging for B-3, B-4's selected close and L-act. Place L-act re-staging before M2/E2. Include time for all three rounds. |
| F-1 and F-7 | §§1, 3 and 4. Bind the exact r2 cutoff and fresh-O fence retirement rules. Stage real close and retirement cuts before M2/E2 and repeat the real selected close at L5b. |
| F-2 to F-6, F-8 and F-9 | §§1, 3, 4 and 6. Bind launch and last-use producers. Carry the launch latch, absolute executable, signal state, role paths, sibling checks and host-wide role use locks into actual entry tests. |
| G-2 | §5 carries the r7 ABANDON mapping. The candidate 1 review spot-checked consumer edges. Full independent re-derivation remains outside that review credit. |
