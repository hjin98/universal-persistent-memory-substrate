# UPMS Gate B stage E implementation evidence

18 December 2026 · SSDP 7.2.1 · D4 · branch `upms-increment-16c-merged` · base `641c635fdb6c33f460d5627d67b0eae461d1eeb7`

**Disposition.** Stage E remains held. The installed enrollment and admission controls, daemon POLICY publication, owner resumed-entry refusals, W40 and the supplied §B7.2 projection have fixture evidence. The installed supervisor cannot decode enrolled close-intent and completion manifests. W01's installed executable hash refusal is missing, and the §B7.2 mixed-scratch path exposes a contract tension. Candidate 14 §3 assigns the stage exit to a cross-family PASS after implementation evidence. [Candidate 14](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md) [M exit](UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md)

The tests use disposable instances of M's committed `EnrolledHost` fixture. M retains the fixture recipe and evidence. Its test launcher disposes of the runtime roots. Each instance uses real fixture-mode O AUTHORIZE, CLI S ENROLL and O activation. The fixture's owner setup installs the revision-8 script and unit under the fixture root. Boot controls use `Owner.boot_entry` to read that unit's `ExecStart`, prefix the fixture root and invoke the script in fixture mode. Kernel observations use M's fixture mount, device and inode-generation shims. The stage E tests preserve the fixture boot UUID and exercise owner and supervisor code without live host operations. W40 and the E-bounded OD-4 positive use separate never-enrolled setups with fixture key material.

## Possible SERIOUS CHALLENGES

1. **Enrolled close-intent and completion manifests fail to decode before the supervisor's R12 gate.** In `src/upms/gateb_host.py` the `intent`/`done` parser assigns the row's enrollment identity to the manifest-level `enrollment` variable. The frozen owner producer emits those rows before its enrollment tuple. At the later tuple, the parser reports `manifest: duplicate or invalid enrollment`. Installed S startup returns `target_allocation_unproved`. The exploratory row order with the tuple first also held, at `enrollment_binding_mismatch`. The supplied usable, unmounted and absent close cases, and the acknowledged and unacknowledged completion cases, preserve the files and stop before the postmaster path. That establishes an earlier refusal. Installed O independently reaches its close or successor gate. **The holder is** the B-0b D4 reader repair with separate frozen-file authorization, then E.b recheck of G03b/f (and G01 on those decoded prefixes). Genuine selected close and successor histories remain with B-4 retirement/M2/E2 and L5b. [D3 r4](UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md) [D4 r6](UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md)
2. **The installed unit starts changed owner executable bytes.** The fixture unit points to the exact installed owner executable, and setup verifies the bytes it copies. Installed `open` rejects missing, altered and untrusted pinned model/helper files. A separate fixture probe inserted a harmless shell no-op into the installed executable, then invoked the unchanged unit through `Owner.boot_entry`. The altered executable returned 0. The hash comparison against `install_sha256` in the frozen owner tool is on the teardown path. The boot wrapper selects `/usr/bin/python3 -I -S`. The fixture exercised that selection and the model/helper pins. Independent interpreter identity and wrong-filesystem-owner proofs remain open. **The holder is** the D4 installed-artifact amendment and authorized B-0b owner/install review, then E.b W01 recheck before L1 and successor L-act artifact verification. The observed gap requires a decision on which trusted component enforces executable and interpreter identity before privileged operation. [D4 r6 W01](UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md#L151)
3. **A partial scratch mount can hold the exact §B7.2 projection.** With the exact supplied `verify` disposition, readiness absent, a clean sample and verified instance observations, withholding only the `diag` mount observation while its mapper stays visible makes startup refuse `target_allocation_unproved`. Restoring that observation admits exactly the same disposition. Producer contracts r7 §3 take the full observation path whenever any scratch is mapped or unmeasurable, while the owner reading excludes a missing or partial allocation as a reason by itself to refuse this projection. This is a possible scope conflict about the additional scratch evidence required by the projection. **The holder is** a D4 producer-contract disposition before L1 with the owner reading bound, then L4 for the genuine history. If a mixed state needs a new model observation, Candidate 14 §5 requires a separately reviewed model round. [Owner reading](UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md) [Producer contracts r7 §3](UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md#L167)

## E.a exit evidence

| Required evidence | Status and holder |
|---|---|
| Closed installed switch refuses the enrolled requests | **Met for exercised installed admission entries.** `EnrolledHost.test_G01_closed_switch_refuses_enrolled_entry_matrix` repeats the W12 entry sweep under the disabled root configuration, including daemon startup, worker/transfer, ordinary RPC and maintenance, restore/sweeps, capture and CLI upgrade/enroll/reconcile/abandon. The published-request fixture also checks installed automatic and explicit refusal before the inner gate. **Held for exact installed S close-intent and completion scope** by B-0b D4 then E.a/E.b recheck, as above. Independent O safety and boot paths keep their own R13 preconditions. |
| Refuse first enrollment of an otherwise eligible never-enrolled fixture | **Met.** O refuses before pending-line publication and leaves stores byte-equal. With the switch open, the same source produces a pending line. Closing again refuses S ENROLL without append. Reopening allows the S append. Closing again holds O activation with byte-equal pending state, and reopening admits activation. |

## E.b exit evidence

| Required evidence | Status and holder |
|---|---|
| Fresh entries, G02 and W12 | **Met at exercised early gates.** The enrolled W12 matrix checks before-effect refusal with installed configuration open, including fresh stopped daemon, worker, archive and backup boundaries, restore work/sweeps, capture/verify and direct transfer. Fresh O protected commands and enrolled teardown refuse. Ordinary same-boot independent O open and the enabled ordinary admission control succeed. Later W12 projection/publication guards retain the witness table's E2/L3/B-5b/L5b/L6/Gate C allocation. E10 authorized distinct-target positive remains with the successor. |
| G03a/c/e and W40d supplied published retirement, teardown and ledger-only request | **Met for refusal.** O installed boot and automatic S refuse the published request. Installed boot refuses to cancel the legacy challenge. Direct teardown refuses before fallback. A separate exact ledger-only request assembled through 11i refuses before the request directory or file exists. Daemon stops before postmaster classification, preserving stores and request bytes. |
| G03b/f supplied close and completion | **Owner refusal met. Supervisor inner-gate credit held by the B-0b D4 reader repair.** O preserves the exact intent in three physical observations and the injected completion/request at acknowledged and unacknowledged cuts. S refuses earlier during manifest decode. The explicit owner `adopt` command stays gated. Genuine S ADOPT/cleanup or later qualified effects remain with B-4 retirement/M2/E2 and L5b. |
| G03d interrupted open | **Met for refusal.** A separate same-boot injected opening has its mapper but lacks the exact mount. Installed O returns `unpublished_mapping_unverified`. Readiness, ledger and owner stores remain equal. The fixture command log records only topology queries after injection. S independently holds on readiness absence. |
| G04 policy and RB02 safety | **Met at stage E scope.** Both automatic S orders use the production producer and adapter. Supervisor-first appends one canonical four-field witness despite an unproved marker and scratch mount observations deliberately withheld. Before file sync an injected writer error holds startup and preserves both chains. Reacquisition appends once and another attempt refuses while projection is pending. The owner-first path appends the three-field record after O has withdrawn readiness, then O consumes that exact row and publishes its receipt. The M actor/cut evidence covers the wider publication matrix. Full child/key-lifetime evidence remains L3/§B9.2. |
| G04/W32b same-boot abandoned open and §B3.2 exceptions | **Met at allocated scope.** Supplied same-boot open intent plus verified mapping absence records `abandoned-open`, consumes the old ordinal and publishes the next one without closing a mapper. W40a/b run on separate never-enrolled same-boot setups with clean teardown and unobservable-intent refusal. W40c is the separate supplied ordinal control. OD-4 withdrawal is exercised on a separate eligible never-enrolled setup. Restart accounting remains L4. |
| W04k/W34b exact supplied §B7.2 disposition | **Met at supplied-record scope.** E starts with real M preparation and fences, then injects matching owner history and a durable disposition in the public manifest with readiness absent and the boot UUID unchanged. Omitted record and attempt-2 mismatch leave the ledger equal. The exact attempt-1 record appends once through daemon startup, changes only the expected chain row, and retries continue to hold ordinary admission. The mixed-scratch mount case stays held by D4 before L1. L4 owns the genuine two-boot history and owner producer, including the every-copy/key proof and owner-side fence observations identified by SC-1. L5b retains requested scope. [SC-1 producer hold](UPMS_Gate_B_SC1_Implementation_Report_2026-12-18.md) |
| W01 installed unit | **Installed positive and pinned model/helper negatives met. Held for the executable/interpreter and privilege identity requirements** by the D4 installed-artifact amendment and B-0b owner/install review above. |

## Carried items and disposition

| Item and source | Disposition |
|---|---|
| F-3 daemon automatic POLICY, B-5a r2/M Claude review, B-1 r3 Claude exit W24a, and M r1/r3 W04h, W24, M01 and RB02 | E.b exercised both orders, restricted supervisor sampling and writer failure. The CLI and daemon call the same producer through existing B-1 APIs. Broader live schedules and key policy continuity stay with L3/M2 and the existing qualification rows. [B-5a r2/M review](UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md#L230) [B-1 review](UPMS_Gate_B_B1_R3_Claude_Check_and_Exit_2026-12-18.md#L41) [M r3](UPMS_Gate_B_M_Implementation_Report_r3_2026-12-18.md) |
| F-9 / SC-1 and installed supplied §B7.2, B-4 r2/r3/r4 and B-5a reports/reviews, M r1/r2/r3 and SC-1 implementation | M owns and delivered the PGDATA/live binding and restricted observation predecessor. E exercised omitted/conflicting and exact supplied disposition through daemon, with retry through daemon and CLI. Genuine two-boot remains L4. [B-4 r3](UPMS_Gate_B_B4_Implementation_Report_r3_2026-12-18.md#L102) [B-4 r4/B-5a review](UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md#L158) [B-5a report](UPMS_Gate_B_B5a_Implementation_Report_2026-12-18.md#L74) [M/SC-1 review](UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md#L54) |
| W12/E35, installed fresh and resumed entries, C-F5/F8/F9, G01–G03, W04l–n and W40d, B-4 reports and M r1–r3 | See exit tables. Protected close and completion S observations have the B-0b repair holder. B-0d/M2/E2 and L5b hold the protected-history and publisher cases. E earns no later W12 guard credit from an early refusal. [B-4 r2](UPMS_Gate_B_B4_Implementation_Report_r2_2026-12-18.md#L74) [M r3](UPMS_Gate_B_M_Implementation_Report_r3_2026-12-18.md#L212) [B-0c part C](UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md) |
| SC-9 / B-F3 / C-F12, B-F7, W32b and G04 | Supplied same-boot classification and supplied incomplete-open refusal exercised in separate fixture states. Genuine abandoned-open and the distinct post-mapper open interruption remain L4/E2 as allocated. [B-0c part A](UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md#L218) [D4 r6](UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md#L298) |
| W04g, W09a/b, G04 and B-F11, M report's E-bounded OD-4 follow-up | E.b never-enrolled withdrawal and the B-0b isolated restore-publication fault matrix exercised. D4 r6, D3 r4 and D5 r2 require completed E before the composed enrolled W04g/W09a/b event, ledger-ahead and surviving-serial/body-loss checks on M's fixture. **The holder is** the post-E fixture follow-up after independent PASS and repair of the two holds above. L2 owns genuine separate authorized prepared instance and live faults. No restore backing replacement or clearance is authorized. [M r1](UPMS_Gate_B_M_Implementation_Report_2026-12-18.md#L54) [D4 r6](UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md#L183) [B-0c part B](UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md#L44) |
| W44a/b, FW01/02, M r1's M/E.b independent owner-path reference | M r3 W44a/b credits measured residue plus pre-reader INVENTORY. E verifies the owner gates and the scoped disposition path's read-only inventory. Actual copy creation, post-START bytes, recovery and removal remain B-5b/L3, Gate A/C and B-4 retirement as applicable. [M r1](UPMS_Gate_B_M_Implementation_Report_2026-12-18.md#L73) [D4 r6](UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md) |
| F-15–F-17 and A-7/A-8, M r3 delta review | M r4 exit closed these. A-1/Q-1 option (a), A-2–A-6 and F-1–F-14's M predecessors are covered by the M repair records. F-3's automatic remainder is tracked above. [M r3 review](UPMS_Gate_B_M_R3_Claude_Delta_Review_2026-12-18.md#L146) [M r4 exit](UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md#L43) |
| N-6 and N-7, M r4 exit | N-6 is conditional on revising producer contracts. This change leaves r7 frozen. N-7 adds the per-append external-ledger peak oracle to the resumed live-intent route at fragment sizes 512 and 4096. [M r4 exit](UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md#L51) |

## Successor reboot witnesses

| Witness withheld from E | Holder |
|---|---|
| Verified-absence restart retirement after a genuine earlier boot (W32b/W39a) | L4 |
| Genuine same-boot abandoned-open accounting after interrupting the newly booting open before mapping | L4, or E2 with a fixture reboot |
| Genuine post-mapper interrupted-open refusal in the same boot, with the installed entry and no close or retry | E2 or named successor after the lawful new-open path exists |
| Genuine §B7.2 two-boot readiness/disposition/projection, exact retry and ordinary hold (W04k/W34) | L4, with requested-scope follow-on at L5b |
| Actual prepared fenced restart outside §B9.7, W34 and W39a/b continuity, measured device inequality and per-consumer W19a–e revalidation, plus W11/W20 reboot topology | L4, with per-consumer credit bounded by actual predicate coverage |
| W17 reboot stale receipt, reboot-sensitive old scratch/nonces and authorized prepared-route revalidation | L4, with the same-boot stale-receipt half at L3 |
| Genuine W33 reboot before ADOPT from a selected, measured-removal, exact request/completion prefix | B-4 retirement/M2 fixture and L5b owner-authorized live |
| Genuine published-request, close-intent, completed/acknowledged request and resumed teardown entries | E2 or successor named row with lawful producers, and L5b for selected close. Enrolled teardown needs §B9.4 authority. |
| W40 later-generation refusal | E used only supplied state. Any genuine rerun would require a separate L0-qualified owner-authorized never-enrolled reboot branch in the successor. |

Candidate 14 §7 item 8 also carries the L-act artifact cutover, successor staging, START/READER/IMAGE and later release/terminal and W25 obligations. This evidence claims no successor witness credit. [Candidate 14 §7](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L270)

## Mutant check

Each row changes one guard, call or guarded input in a fresh disposable copy of the source. Every run invoked the committed fixture launcher with the method named by the witness. The baseline ran with those guards intact. The outer-switch mutant initially survived the eligible-enrollment selector because B-1 independently refuses the same operation. Its repeated run on the published-request automatic path distinguishes the outer reason from the inner reason.

| ID | Single mutation | Killing observation |
|---|---|---|
| E01 | Skip daemon automatic reconciliation | Writer-fault path falls through to readiness refusal |
| E02 | Move automatic reconciliation after postmaster lookup | Postmaster lookup occurs before the POLICY boundary |
| E03 | Send a clean sample down the witness branch | Wrong policy hold on a clean fixture |
| E04 | Send owner-first incident down supervisor-first branch | Exact owner-first witness fails to append |
| E05 | Reverse the seven statuses in the POLICY digest | Canonical digest differs |
| E06 | Shorten the incident random input to 16 bytes | Incident fails exact width oracle |
| E07 | Bypass outer switch check in shared routing | Installed automatic request reaches the inner guard while disabled |
| E08 | Skip published-request guard in automatic reconciliation | Postmaster lookup runs |
| E09 | Fall through after an automatic policy reconciliation result | Startup reaches readiness after the POLICY append |
| E10 | Skip legacy teardown prefix guard in automatic reconciliation | Postmaster lookup runs |
| E11 | Skip the ledger-only retirement request guard | Postmaster lookup runs with a pending ledger request |
| E12 | Skip the readiness-absent disposition branch in automatic startup | Wrong-scope diagnosis disappears and the exact append is absent |
| E13 | Allow any planned operation in readiness-absent projection | Non-disposition plan runs instead of refusing |

## Tests and sentinel

All test selectors ran under `nice -n 19 python -m tests` with `PYTHONPATH=src`, the repository's existing environment and the committed fixture-host binding. The suite imports 11i model helpers for the supplied-state controls. It runs only the named test modules or methods.

| Run | Result |
|---|---|
| `tests.test_gateb_enablement` (11 selectors), the M G01/W12/W24 integration selectors (3), `PrepareCapacity` (3), the POLICY and §B7.2 dispatch selectors (2), the owner W40c and W04g/W09b selectors (2), and `tests.test_fixture_host` (3) | **24 passed**, 304.349 s, exit 0 |
| E.b installed §B7.2 rerun with the added partial-mount control | **1 passed**, 48.978 s, exit 0 |
| E.a first-enrollment/activation and E.b fresh-owner rerun after adding closed activation and enrolled setup controls | **2 passed**, 20.070 s, exit 0 |
| Source mutants E01–E13 and the five affected selector retests | **13 of 13 unique mutants killed on assertions**. All five retests killed their mutant. |
| W01 installed-executable byte perturbation | **1 fixture probe passed**, 9.910 s, exit 0. The expected observation in this probe is the demonstrated contract gap. |

The committed launcher reported **zero real-host probes** in the completed runs. The three sentinel self-tests use their own disposable sentinels for intentional denials. Preliminary tests corrected the fixture diagnostics, the model-supplied enrollment line and owner row ordering. A preliminary W01 probe selector imported extra M test methods and was interrupted during its first M method. The isolated W01 method subsequently finished with the committed launcher. All source-copy and fixture scratch directories from this work were removed. The frozen file diff is empty. The worktree is uncommitted.

## Null envelope

Examined the bound D1–D6 and producer texts, the owner decisions and ratified contracts, the relevant 11i transitions, and the realized installed-fixture evidence named by the exit tables. The results concern independent enablement, early refusals, scoped policy appends and the supplied owner disposition. The evidence leaves live kernel and device behavior, real reboot, power-loss durability, actual child containment, genuine protected histories, the qualified owner DISPOSE producer, retained enrolled OD-4 follow-up and cross-family stage acceptance open. The materiality criterion is Candidate 14 R12/R14 and the reviewed D4 r6 witness allocations. The variants were 13 single source changes and one installed executable byte perturbation in addition to the fixture controls in the exit tables.

## Artifact hashes

The canonical fixture unit generated for `fixture-owner` has expected SHA-256 `23d711cbd5c330307f8ec33876ee6f87874b1a7593978548fa9e250afc36f2f3`, computed from the frozen unit template. The installed executable matched the source bytes in the passing control. Paths are relative to `R`. The captured model and test hashes match Candidate 14 §1 and both ratified contract hashes match the owner records.

| Path | SHA-256 |
|---|---|
| `.dev/wt16m/src/upms/daemon.py` | `b162890389ed1556e232b9660bfc8a0f9824688ab6cccb8faf835c47b6e567fa` |
| `.dev/wt16m/src/upms/gateb_entry.py` | `f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515` |
| `.dev/wt16m/src/upms/upgrade.py` | `edf5fff2c774a403613f7d8036a7d6f8736481b746322e252ec9be405d4b7bec` |
| `.dev/wt16m/tests/test_gateb_enablement.py` | `e7e4685186df389f1cfd5adaa569b507db67bbd551ed35549792ee33487b0906` |
| `.dev/wt16m/tests/test_gateb_integration.py` | `9347341b3a590ddee7bd8d8d19782abc24aee0c38bbfa739fc247b64d1728fff` |
| `.dev/wt16m/tests/test_gateb_upgrade.py` | `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` |
| `.dev/wt16m/ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `.dev/wt16m/src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `.dev/wt16m/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `.dev/wt16m/tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `.dev/wt16m/tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `.dev/wt16m/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md` | `8b863386ad7099659d3aa35620bdd20b49ccca90aed3f19d11c9b9fc3a033e79` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md` | `34754c6dedc92e219cfc3b8cfa0f1a86a3f3505f826a025efcb0afd73d7cb8bd` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md` | `c60e9c2f3cb95982b085abee6dad4d2321baae4c7de8520cd60de21c79e880e5` |
| `.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `.dev/wt16m/workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `.dev/wt16m/workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md` | `19800baa41a9e6f3d6967b3c6715011ad6381df7d21174b3c9127285aec2571e` |
| `.dev/wt16m/src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `.dev/wt16m/src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `.dev/wt16m/src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `.dev/wt16m/src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `.dev/wt16m/src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `.dev/wt16m/tests/test_gateb_owner.py` | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` |
| `.dev/wt16m/tests/test_fixture_host.py` | `52490011fa44ea5f75bfe5e9c05c5e357b3407b6035f0709dc70603855c11509` |
| `.dev/wt16m/tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
