# UPMS Gate B installed data-directory layout r5 · Round L1

SSDP 7.2.1 · D4 · Fixture qualification only · Implementation working record.

## Baseline and authority

- Worktree `.dev/wt16m`, branch `upms-increment-16c-merged`, clean baseline `1c382bd57c7b3e84ede21b7a17857f0d1f7562ff`.
- Owner ratification SHA-256 `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` binds r5 SHA-256 `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10`. Sol review SHA-256 `f8c9c1d4deeb7710576657ebb6c6f3919abeeb220a50b6c9aced0bfbe4edb806`. F-LAY5-02 points M4b to r5 §4.4.
- B1 fixture binding `2bc377a49efae95e3778e0bbfd7a648b67aa4af2`, record SHA-256 `d9493eaabda4b696b46d509f0e964769d403ffe7610fbce79d74dd7bba6f96fb`. B1-E fixture binding `a25a22883150fdb4159d193c280efab66fc86f4b`, record SHA-256 `0d9ed17e19d11a5edd222fad701ff3e394f941ff23bf7c22ef02a635fab9dd85`.
- A0 commits `cc6ec3f`, `072bd36`, `1c382bd` remain an unbound candidate. A0 scope and disposition are outside L1.

## Pre-edit gap table

Source and test locators below refer to the baseline. Existing witnesses are identified from source and the B1/B1-E records.

| r5 rule | Baseline assessment |
|---|---|
| §4.1 layout, mount and projects, M1 | **Met in part.** `config.py:68–73,126–139` derives PGDATA, keys, objects and log under data_dir. `upms-luks.sh:2004–2010` checks the mount names, and `gateb_project_quota.py:123–162` checks tag and descendant inheritance. Witnesses include B1 storage and owner setup. **Missing:** `gateb_entry.py:731–737` equates configured PGDATA with the live role. |
| §4.1 typed instance, reserved names and PG inventory, M6a/b | **Missing.** `gateb_recovery.py:251–318` omits live instance contents for normal observation. `upms-luks.sh:2019–2036` allows empty FIRST and reads nonempty flat PGDATA. Owner W04f/W10a witnesses encode those baseline shapes. Staged archive inventory goes to L2 under OI-10. |
| §4.2 M2, M3, M4a | **Missing.** `gateb_b3_workload.py:224–229,348–407` uses the role as the source data pin. `gateb_b3_helper.py:254–265` launches non-postmasters from scratch. §11.2a's first parent check is missing. |
| §4.2 M4b, §4.4 | **Missing:** distinct plain ID, live child validation and full observation through a held child. `gateb_first_write.py:51–103` reads stopped identity on the live role. `upgrade.py:499–509` uses that for PREPARE and registered continuity. FORWARD and release use model evidence on the selected binding. **Met:** restricted empty identifier `gateb_entry.py:531–541,666–696`, W24 integration and model incident tests. |
| §4.2 M5 | **Held in L2** with OI-2 and HP-6 for corrected-stage fit. Existing physical PREPARE sample has separate roots at `gateb_entry.py:596–618`, tested at `test_gateb_integration.py:912,945`. |
| §4.2 M6c, §4.3 NI-6 | **Missing.** Stage still admits flat PG names in `gateb_recovery.py` through its non-copy list and inventory. Stage PGDATA and corrected publication stay held by HP-1 through HP-4. |
| NI-1 and NI-3 | **Met in model:** `gateb_protocol.py:591–611,1297–1311,1793–1807`, model crash/projection/rescission tests at `test_gateb_protocol.py:2835`. **Held for L2:** corresponding typed inventory reconciliation, F-LAY5-03, and release revalidation under HP-3. |
| NI-2 | **Missing:** enrolled and A5 typed live instance and wrong-root residue checks, beyond existing setup and copy grammar above. |
| NI-4 | **Held for L2** under F-LAY5-03 and OI-9. Inventory skips exact temporary names at `gateb_recovery.py:286–287`. |
| NI-5 | **Met in model:** `gateb_protocol.py:810–922,2024–2056`; model tests at `test_gateb_protocol.py:2874,2991,3194,3399,3458`. **Missing:** live child identity for the real continuity consumer. L2 owns expanded reused and replacement cut inventory witnesses. |
| NI-7 | **Met in part:** known-copy role/type classification and surviving inventory in `gateb_recovery.py:143–173,282–318`, with recovery module and owner W40 witnesses. OD-5 stays HP-3. R13 scratch scopes are outside L1. |
| NI-8 | **Met in part:** policy runs first in `gateb_entry.py:771–794` with a role-only anchor, and a restricted disposition path exists at `gateb_entry.py:583–594,808–822`. **Missing:** separate full and stopped dependencies when adding live inventory. |
| §4.5 stopped consumers | **Missing:** positive PID and shutdown checks exist at `gateb_first_write.py:51–81` and `upms-luks.sh:269–295` but use the role FD. Installed READER stays held. |
| §4.5 lawful running source | **Met in part:** helper peer/session checks `gateb_b3_helper.py:555–599`, capture before/after checks `upgrade_capture.py:343–355,429–442` and B3 fixture `test_gateb_b3_glue.py:1416`. **Missing:** the r5 live child, running-source-specific proof at its real entry, and charged failed-stop role witness. |
| §4.5 other live writers, §4.7 forward/residue | **Held** by HP-7 and HP-3. START-first-effect witness and forward and release qualification belong to L2 (F-LAY5-04). Existing model witnesses cover record order. |
| §4.6 classification first | **Met:** B1 strict path-only PGDATA and targets `gateb_entry.py:396–413,862–884`, tests for E21/E22/E33 and B1-E direct and alias cases. A0 adds off-scratch refusal and retains the B1-E prospective refusal. |
| §4.6 configured entry, descendants and leaves | **Missing:** the exact configured-root path and checked mount walk, agreeing-child alias refusal, live child and its operand checks. Existing role binding `gateb_entry.py:478–519`. Scratch path classes outside L1. |
| §4.6 endpoints and backup | **Met in part:** B1-E production subjects and off-allocation backup witness `test_gateb_routing.py:1127,1190`. **Missing:** explicit outside-allocation requirement for enrolled ordinary endpoints and owner backup path at admission. `service_dir` activation held HP-5. |
| §4.7 clean source | **Missing:** existing stopped check under r5 live child. |
| §7 adoption and A1–A5, AR-1–6 | **Met in part:** W40 teardown uses `upms-luks.sh:1978–2042,2077` and rejects any nonempty role before an effect. **Missing:** FIRST does not require typed nonempty A5, committed configuration and measured fit. The installed owner procedure and adoption remain held under OI-3. |
| §7 E19 | **Met:** parent `backup_worker.py:130–152` and child `backup_worker.py:268–306` independently classify production operands. B1-E and `test_gateb_routing.py:1127,1190` cover first effects, real live/pg and off-allocation owner backup. Prospective wholly missing PGDATA stays held per F-RB1E-01. |
| §7 credentials | **Held:** HP-5 and OI-5, including activation and Q2(b). Staged credential inventory and release credential proof remain outstanding. |
| §7 key store | **Met for placement:** `config.py:126–127`. **Missing:** exact enrolled/A5 inventory. Host wrapper, profile discrepancy and erasure claim remain OI-4. |
| §7 WAL/tablespaces and diagnostics | **Missing:** enrolled/A5 proof at live/pg for real WAL and empty tablespaces. OI-7 holds conversion and SC-R5-INIT stays. **Met in part:** `gateb_b3_workload.py:370–381` uses stderr and empty temp_tablespaces. OI-6 holds a new persistent diagnostics writer. |

| §10.1 cut | Baseline assessment and witness |
|---|---|
| 1 · A1 | **Met** for teardown, `upms-luks.sh:2077`, W40a at `test_gateb_owner.py:628`. **Missing** for FIRST, W04f baseline accepts empty. |
| 2 · Any nonempty non-A5 | **Met** for teardown, W40a `test_gateb_owner.py:681`. **Missing** for FIRST, W10a probes only flat stopped cluster and structural exclusions. |
| 3 · A5, pending, active before PREPARE | **Missing** for real layout and actual A5 proof. Model transitions and old flat PG fixture `test_gateb_owner.py:883` already exist. Installed adoption stays OI-3. |
| 4 · L or L+J | **Met** for model projections, `test_gateb_protocol.py:2835`. **Held for L2** for temporary proof and charge. |
| 5 · L+J+A | **Met** for model continuation, same witness. **Held for L2** for the charged marker-temporary retry. |
| 6 · Settled PREPARED | **Met** for projected marker, `test_gateb_integration.py:1205`. **Held for L2** for temporary residue proof. |
| 7 · Rescission | **Met** in model, `test_gateb_protocol.py:2449,2835`. **Held for L2** for surviving publisher residue and retry. |
| 8 · Fresh registration | **Met** in model, `test_gateb_protocol.py:2874,2907,2991`. **Missing** joined real live child continuity. |
| 9 · Reused bindings | **Met** in model, `test_gateb_protocol.py:3194,3221`. **Held for L2** for real all-role later attempt cuts. |
| 10 · Replacement | **Met** in model, `test_gateb_protocol.py:3399,3458,3462`. **Held for L2** for real re-registration and temporary tests across replacement. |
| 11 · READER, capture, running source | **Missing** joined live child with both stopped bookends and failed-stop charge. Existing B3 fixture exercises legacy placement. Installed READER stays held. |
| 12 · Stopped READER/first-write | **Missing** child proof. E24 model/entry classifiers at `test_gateb_integration.py:1796` are baseline evidence. |
| 13 · START/WRITE | **Held** HP-7, F-LAY5-04 goes to L2. |
| 14 · Selections through ACCOUNT | **Held** for terminal effects by HP-3 and HP-7, L2. Existing model gates in `test_gateb_protocol.py:1931,2011`. |
| 15 · RELEASE before settlement | **Met** in model, `test_gateb_protocol.py:2011,3399`. **Held for L2** for exact real witness and HP-3. |
| 16 · After release settlement | **Met** in model, `gateb_protocol.py:1423–1439`. **Held for L2** for installed-shaped custody and live identity readbacks. |
| 17 · Supervisor-first incident | **Met:** `gateb_entry.py:666–696,771–794`; `test_gateb_protocol.py:2324` and owner W24a `test_gateb_owner.py:1201`. |
| 18 · Configured alias | **Missing** agreeing-child alias refusal at the configured owner admission. Protected classification already met under B1. |

| §10 supplemental obligation | Baseline assessment |
|---|---|
| §10.2 F-LAY3-01 through -03 | **Held for L2:** temporary and rescission variants, reused and replacement roles, and the journal-only post-settlement path. Existing model witnesses above. |
| §10.3 inventories, plain/full/restricted identity, paths, native launch | **Missing** L1 joins as enumerated above. Ordinary restore sibling-work refusal remains met under B1-E and at HEAD. |
| §10.3 E19 | **Met** for the production operand and effect boundary. |
| §10.3 staged credentials/archive and capacity | **Held:** HP-5, OI-10 and OI-2 respectively. L2 owns archive inventory and application, project and physical readings with ledger reserve measured separately. |
| §10.4 publisher/rescission and reuse | **Held for L2** under F-LAY5-03, F-LAY5-04 and OI-9. |
| §10.4 source and stop | **Missing** joined real source run and crash residue proof. Complete forward is HP-7. |
| §10.4 OD-5 | **Held for L2** under F-LAY5-01 and HP-3. An image never produced still requires IMAGE_GONE disposition authority. |
| §10.4 E19/archives | **Met** for E19 parent and child and direct/alias inputs. **Missing** configured live-root alias witness. Staged credential and archive witnesses remain HP-5 and OI-10. |
| §10.4 capacity | **Held for L2**, application, project, physical and separate ledger readings. |

## Implementation and findings

- The configured root is checked against the recorded instance mount's `live` path. Protected classification still happens before admission. An agreeing PGDATA child cannot clear a configured-root alias. The configured source entry checks the instance witness and child before endpoint acquisition. Outside-allocation endpoint and owner-backup checks cover resolved paths and current managed devices.
- The live allocation keeps its role-root object ID inputs, inode, nonce and use-lock scope. For the full source observation a directory session holds the actual `pg` child with no link traversal, a same-mount and direct-parent check, service ownership and the live project and inherit flag. The control reader separates a stable PostgreSQL 16 identifier from clean stop. The clean-stop proof checks PID absence on both sides of the control observation. First-write absence, PREPARE and READER still need their independent evidence, and the supervisor-first incident and restricted disposition have role-only entry paths.
- The stopped live-inventory check enforces the typed PostgreSQL and instance names, the key-store and log entries, object-store grammar, credential leaf names, WAL and tablespace directory constraints, and the live project checks. The stage scanner rejects flat PostgreSQL or instance content. Recognition of external recovery-copy names stays on the copy grammar. Publisher temporaries, archive-staging content, surviving copies tied to rescission and release cuts retain their assigned work.
- The source helper builds its PostgreSQL and parser operands from the held child. Before birth, it walks directory components from the prospective cwd and checks the file leaves with their parents held. The native first-access receipt includes the live parent at `..`; the existing native helper supports the additional pins without changing its C source. The parser keeps its socket-independent path. Source PostgreSQL still uses bounded diagnostics, zero spill and an empty tablespace setting. The helper checks stopped evidence before socket provisioning and source birth. Capture requires positive stop before publishing an image and remembers a failed stop on subsequent cleanup.
- The FIRST scope now requires a nonempty typed instance and a stopped `live/pg`. The owner STUB consumes a fixture-only committed-revision receipt that binds the live path and observed cluster ID. The authorization digest binds that receipt and the role inode. The STUB also checks block and inode fit against the live project bounds. The A1 teardown check remains available for a genuinely empty setup. Installed A5 remains held pending OI-3. The STUB receipt supplies fixture evidence about revision binding and order.
- The B1-E parent and child transfer code remains at its HEAD bytes. Existing E19 witnesses use the production-derived operands and off-allocation backup together. The working set adds a stage negative for a pending credential and flat PGDATA content at the real preparation entry. No R13 scratch provisioning, readiness publishing, adoption or disposition was changed.
- The current source helper fixture supplies the bounded authorization callback and scope observations. The exact R13 v2 producer and installed authorization are still prerequisites for a readiness-bound production launch. The full `capture_prepared` image producer, real kernel-backed project charge after a crash and owner-release paths remain outside the realized L1 evidence. The source failure fixture checks observed file identity and block charge and preserves the failed stop. It does not grant a custody disposition.

The apparent tension between the historical 0.42 source sort-spill location and the empty source tablespace is resolved by `UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md`, which distinguishes source zero-byte refusal from verification spill. The pinned PostgreSQL fixture exercised zero-byte forced-sort refusal under the existing packet. The r5 §4.6 rule carries that interpretation.

## Existing expectation and fixture changes

| Area | r5 rule and resulting change |
|---|---|
| Owner FIRST and crash/revalidation fixtures | §7: former empty-FIRST positives now instantiate a typed A5, and the A1 case explicitly refuses FIRST. The teardown and owner fault-cut assertions keep their existing effects. The existing incomplete-cluster witness removes the checked global directory from the real child. |
| Routing and integration | §§4.1, 4.4, 4.6: the shared configured fixture now has the real `live/pg`; endpoint, E19 and identity probes use that child. The intentionally unsafe PGDATA alias is introduced after a passing installed-shaped fixture. The postmaster probe checks its PID and cwd in the child. |
| Restricted incident and disposition | §4.4 and NI-8: the supervisor-first incident witness proceeds with PGDATA unavailable. The restricted configured-root refusal uses a wrong live locator instead of substituting a PGDATA operand. |
| First-write and registration | §§4.4, 4.5: a PID appearing during the measurement preserves plain identity while the stopped proof refuses. Policy, registration, fault and first-write tests retain their reason or effect assertions on the real child pin. Lower adapter fixtures still supply their model prerequisites explicitly. |
| Stage and credentials | M6c and NI-6: stage PostgreSQL names now refuse even with their former valid type. The wrong-type test uses the permitted marker as its input. |
| B-3 source | M2 through M4a and §4.5: source PGDATA starts at the child, source operand tests use the derived paths and source-start fixture backends supply the preceding control read. The failure-path fixtures preserve their child-lifetime assertions, after the new stopped prerequisite. |

## L2 and qualification boundaries

- L2 owes NI-3 through NI-5 publisher temporaries and rescission, allocation replacement and rebinding witnesses, release and all post-settlement fence cuts, F-LAY5-04 before the first START effect, the archive-staging inventory and three independent capacity readings with the external ledger reserve measured separately.
- HP-1 through HP-7, installed enrollment, setup, open, adoption, positive installed READER, ordinary serving and owner release remain governed by the existing owner records. The retained no-write case still needs positive independent proof, and terminal qualification is conditional on the existing OD-5 prerequisite.
- The fixture scope observes source-process behavior against the pinned PostgreSQL build. It supplies no independent Claude review or owner binding.

## Evidence envelope and lineage

The round examined the exact r5 and owner texts, the HEAD producer and entry paths, the pinned PostgreSQL directory layout and synthetic owner records, real fixture PostgreSQL control and source-process behavior, and the module and counterfactual outcomes recorded in the run inventory. Material findings include early alias classification versus configured admission, role and child identity, the distinct stopped read, phase-record preservation, and A5 receipt binding. The run also found a temporary A5 resident-count implementation error and fixture controls still encoding the flat layout. Both were corrected in the worktree. No external agents were launched.

Installed host and kernel topology, actual production quotas and usage, capacity at the admitted limits, live credentials, owner adoption, read/write migration outcomes, committed scientific data and full image disposition are outside this envelope. The working code implements fixture qualification boundaries only. The guard trials reuse the same fixture cases and supply no held-out scientific result.

The lineage begins at the pinned HEAD, then the FIRST/identity implementation, the source and fixture conversion, the A5 resident-count correction, and the final path and inventory tightening. Test logs distinguish first attempts, repairs and final reruns. Eight single-edit guard variants were selected by whether the same passing control discriminated the edit at its real fixture entry. Their first harness attempt could not import a symlinked fixture dependency. The corrected export includes the host-check fixture and the eight reruns are evaluated separately from that harness failure.

## Mutant discrimination and known coverage limits

The initial eight edits were followed by five further edits after examining the first results and the source session boundaries. Thirteen distinct L1 single-edit variants were discriminated. The three executed mutation batches cover the original eight edits, three routing and identity edits, and two final bookend edits. The first infrastructure-only attempt generated eight attempted invocations of the same variants, with zero executed mutant tests. The existing protocol module independently ran its inherited substitution sweep and reported 112 model mutations caught.

| L1 guard edit | Observed discriminator |
|---|---|
| Skip configured live locator | The real upgrade entry fails to refuse the agreeing-child alias before its endpoint boundary. |
| Skip managed-device equality for the live child | The prepared entry advances under the wrong observed mount. The first wrong-mount subcase supplies the kill. |
| Skip the live child project and inheritance check | The early directory refusal moves to the later live-project inventory. The exact refusal assertion distinguishes the two phases. |
| Drop the trailing PID check | A PID appearing during the control read no longer prevents a stopped result. |
| Drop the shutdown state check | Running and recovery control states are accepted as stopped. |
| Admit a PostgreSQL file at stage | The stage PG_VERSION negative advances through the real preparation entry. |
| Drop the A5 configured-path check | FIRST accepts a committed-revision receipt naming a different path. |
| Drop the nonempty FIRST requirement | The empty-role FIRST call succeeds. |
| Use a stopped read for plain identity | The otherwise stable identifier vanishes when a PID marker exists. |
| Add a PGDATA dependency to the supervisor-first incident | No incident is projected with the child unavailable. |
| Omit the backup path from external endpoint classification | The agreeing owner backup alias can reach endpoint acquisition. |
| Drop the leading PID check | A PID that disappears during the control read no longer prevents a stopped result. |
| Drop the source after-stop session check | A source after-stop read succeeds before a source session starts. |

The direct no-follow opens and independent descriptor/path comparison reject the same stable symlink cases when edited individually. That overlap is limited to those fixture conditions. The additional directory-shape, nested-path, owner UID, race, scratch-record and charge guards have invariant or regression evidence of varying scope. An exhaustive one-edit mutation sweep across all L1 guards has yet to be produced. The owner, model and source logs are retained in the L1 scratch directory, together with the mutation snapshots' digests, exact selectors and first-effect assertions.

The pre-existing sort-spill owner correction used above hashes to `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1`.

## Fixture verification

The commands used `nice -n 19 python -m tests` with `UPMS_PG_BIN` set to the pinned fixture PostgreSQL bin directory. The source module additionally used the pinned relocatable PostgreSQL and interpreter tool. Fixture host and device roots were private. I used the brief's PostgreSQL scratch cleanup allowance for short, disposable runtime roots so the application sockets fit. The L1 logs and mutation exports are under `R/.dev/logs/s16clayL1/`.

| Module | Tests | Skipped | Evidence |
|---|---:|---:|---|
| `tests.test_gateb_owner` | 73 | 0 | Passed by full run and by the deduplicated current verbose run plus its two owner shards. |
| `tests.test_gateb_recovery` | 20 | 0 | Passed. |
| `tests.test_gateb_protocol` | 55 | 0 | Passed, including all three unchanged reachability profiles and the 112 inherited mutation discriminations. |
| `tests.test_gateb_host` | 56 | 0 | Passed. |
| `tests.test_gateb_integration` | 38 | 0 | Passed across deduplicated whole-run, shard and focused results. |
| `tests.test_gateb_routing` | 66 | 0 | Passed. |
| `tests.test_gateb_enablement` | 13 | 0 | Passed. |
| `tests.test_gateb_nonce` | 24 | 0 | Passed. |
| `tests.test_gateb_upgrade` | 53 | 0 | Passed after the restricted test selected the same role-only acquisition as disposition. |
| `tests.test_gateb_b0d` | 48 | 0 | Passed. |
| `tests.test_gateb_b3_glue` | 99 | 0 | Passed with the final source after-session check, including real fixture PostgreSQL and the native helper witnesses. |
| `tests.test_upgrade_source` | 17 | 0 | Passed. |
| `tests.test_upgrade_image` | 45 | 0 | Passed. |
| `tests.test_upgrade_matrix_db` | 5 | 0 | Passed on rerun with the pinned local E5 and tokenizer files. The first invocation skipped four cases because its asset path was unset. |

Six distinct implementation configurations were observed across the run waves. They cover the initial FIRST and identity trial, the source placement trial, the first broadened run, the repaired layout and fixture run, the final inventory and first-effect checks, and the source after-session revision. Earlier whole-suite invocations followed the working files as they were copied during fixture setup, so these six configurations are a lower bound rather than an exact intermediate byte history. The selection criteria were the ratified path and evidence predicates, the exact failure reason, no earlier effect, and regression behavior. Two superseded overlaps were interrupted. The later duplicate whole-module integration process was stopped once all 38 unique cases passed across the retained current runs. The thirteen authored mutants and inherited model sweep were independent counterfactual checks of the same predicates.

The baseline and final worktree file hashes, raw test and mutation log digests, and exact outcomes are recorded in `R/.dev/runs/s16clayL1/findings.md`.
