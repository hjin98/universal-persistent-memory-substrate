# UPMS Gate B: review of B-4 revision 4 (Part 0) and stage B-5a

**Date** 18 December 2026
**Reviewer** Claude agent (cross-family)
**Governing protocol** SSDP 7.2.1 (no task or workplan rebinds it)
**Mode** Independent D4 implementation review. I edited nothing in the worktree, made no git writes, and touched no real host path.
**Candidate** The uncommitted work in `R/.dev/wt16m` on branch `upms-increment-16c-merged`, base `ecbe8f5`.

## Inputs

Paths are relative to `R/.dev/wt16m` unless they start with `R/`.

| Input | SHA-256 |
|---|---|
| `R/.dev/runs/s16cb5a/brief.md` | `207fa8a38303741e398542925d62302a2d290f297c2494c931091bf3827b09e2` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r4_2026-12-18.md` | `acc5789b50b054d86c2eb289920c301d5f69f487c16d989d6c94b123bf3e7512` |
| `workplans/active/UPMS_Gate_B_B5a_Implementation_Report_2026-12-18.md` | `d60c5ac906e72d154a23c2f8cdc6991aa2f1f99d3f11b47d852153e23c2a62c1` |
| `workplans/active/UPMS_Gate_B_B4_R3_Claude_Delta_Review_2026-12-18.md` | `3c5f3ebbee1a1d0083fe2ddea07d4a950041875eab4cfddf4a77d385dbafe6c4` |
| `src/upms/gateb_first_write.py` (new) | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `src/upms/upgrade.py` | `491c721ab2429ef4006f8536f82e920f86fbedbf2bc290cc41d204bb1655761e` |
| `src/upms/gateb_entry.py` | `cf04cf8e75dc00792b3afda585b8bd19e97f3c5eb2100fffbfc4cf4741fdab4f` |
| `tests/test_gateb_upgrade.py` (new) | `eb391abd1efdc9fd07bd3499b08255e9df343156634cabc502351a6b6fac9520` |
| `tests/__main__.py` | `241901877481c01dea3662acafb0e4fcc4aee9fa9ccf5025e9cd788e33d5889a` |
| `tests/fixture_host.py` (new) | `b19fc5297374103f0a5c31b56ea97907310d2e4a9151497e1b36d9be3fcbeca2` |
| `tests/gateb_site/sitecustomize.py` (new) | `df2ffc565c791a8d3e94cdb2157cc69555b9038ea674634779f3c759a7662078` |
| `tests/test_fixture_host.py` (new) | `1534ec4b40401010c178af3b86cf96859eb870b680b005e06fbfd6da6b3a9503` |
| `tests/test_gateb_routing.py` | `a553dd03e4a2e7b5b6ea0ab4b051221cea8d5577a949e7ced380ffddbb9cb58c` |
| `tests/test_daemon.py` | `2d7ad590e190f2c0de2e418ebe6dd4fd8ab1e3cc8e80e35f1ac9048eec8370c8` |
| `tests/test_restore_assembly.py` | `e2251b5cc412c2c32913b49ba5fa193de081c99082ba11646565b662a7e2c328` |
| `tests/test_migration_contract.py` | `90ec496ad04f9fc1accf655db0e74e7cf119b86e044efdb8915aaa270690d3c6` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `src/upms/gateb_protocol.py` (model, frozen) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` (frozen) | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `src/upms/gateb_adapter.py` (frozen) | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `src/upms/gateb_recovery.py` (frozen) | `7d66b1d1bc0d64768fc912169863ab6ad000bd87358fd4edd2e888e56e2dff5f` |

**Frozen files.** `git diff --stat ecbe8f5` over `gateb_protocol`, its test, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, `gateb_recovery`, `ops-draft/` and every `tests/test_gateb_*` file other than `test_gateb_routing.py` is empty. The model and model-test hashes equal the bound hashes in producer contracts r4.

## Verdicts

| Subject | Verdict |
|---|---|
| **Part 0 (B-4 r4)** | **PASS with repairs.** F-1, F-2 and F-3 of the B-4 r3 review are closed. My C11 rerun is killed by both the enrolled and the legacy test, and the reverted F-2 mapping is killed by two routing tests. The committed hook binds every real Gate B path to a per-run scratch root, in process and in children. The sentinel fails the launcher on a real-host probe even when the test catches the guard's exception. Four Minor repairs remain (P-1 to P-4). None reopens B-4. |
| **B-5a** | **PASS with repairs.** Every item of the B-5a row's exit evidence is present and reproduces, with no allocation-using launch. One Major repair (F-1) is latent: no production path reaches it yet, so it does not block the exit, but it must land before M. Three Minor repairs follow. |
| **B-5a exit under candidate 14** | **Met.** F-1 must land before M composes a real PREPARE proof. |
| **Codex's possible SERIOUS CHALLENGE for L4** | **Upheld, and stronger than stated.** It is a real conflict, not a hold that waits for the mount. The model puts the supervisor's projection ahead of every owner boot step, and the owner tool's boot loop refuses any step that is not an owner step. So at that cut the owner's boot waits on the supervisor, and the supervisor waits on boot's mounts: a deadlock. The conflict is in the candidate D4 producer texts, not in ratified 0.42 or the model. It does not block the B-5a exit. It must be dispositioned before a live enrolled host can hold a prepared attempt across reboots (L1), and in any case before L4. See SC-1. |

## SERIOUS CHALLENGE

### SC-1. The §B7.2 owner-disposition projection deadlocks with the owner's boot at a readiness-absent re-boot cut

**Texts in conflict.**
- **Ratified 0.42 §B7.2** (`…Proposal_0_42_Gate_B_Allocations.md:244`). "Without readiness the supervisor may still … project once an exact durable owner disposition, whenever readiness is absent and whatever the restart history." The append "supplies neither readiness nor allocation or phase authority".
- **Round 11i model.** In `_reconcile`, the supervisor's `project_owner_disposition` step (`gateb_protocol.py:1683–1703`) comes before the `if state.booting:` branch (`:1704`). `host_restart` (`:2261–2266`) observes every scratch slot as `mapping=None, directory=None, capture_staging=()`. So the model has a lawful view of unmapped scratch, and it requires the projection before any owner boot step.
- **Owner tool.** The boot loop requires `step.actor is OWNER` and otherwise refuses with the decision's reason (`ops-draft/upms-luks.sh:1583`).
- **Candidate D4.**
  - Producer contracts r4 §3 (`…Producer_Contracts_r4_2026-12-18.md:102–104`): "Unavailable old mapping, unreadable path, ambiguous alias, unknown root or incomplete enumeration is a producer hold."
  - The frozen B-2 namespace check requires every inventory root to be pinned (`gateb_recovery.py:127`, `_ROOTS <= pins.keys()`).
  - The B-5a composition pins and chain-observes every role, including each scratch mount (`gateb_entry.py:161–201`, used from `:310–318`).

**Model evidence (round 11i fixtures, my scratch script).**
1. `prepare(enroll(owner_selected()))`, then `host_restart` to boot-2 and settle. Boot completes with readiness published. Only then does owner DISPOSE become possible; during booting it refuses `durable_state_unverified`.
2. The owner DISPOSEs all three scratch roles. Before the supervisor projects, `host_restart` to boot-3.
3. At boot-3 the state is booting, readiness is absent and every mapping is `None`. The next decision is `project_owner_disposition` with actor SUPERVISOR. It comes before `record_restart_retirement`, `reserve_generation`, `open_mapping` and `publish_readiness`.
4. Stepping the model shows three supervisor projections and then the owner boot, ending ready.

**Implementation evidence.** At that cut the owner tool's boot refuses: the next step is the supervisor's. The B-5a supervisor route refuses `target_allocation_unproved`, because the current scratch mounts are absent. Codex's `test_B72_missing_current_mount_keeps_allocation_observation_held` shows that refusal. Only boot can mount the fresh scratch generations, so neither actor can move. I did not run the composed deadlock end to end. That needs the installed owner tool on an enrolled fixture (M/E). The claim rests on the model trajectory plus the two refusals, each observed separately.

**Judgment.**
- On the natural reading of §B7.2, the phrase "any other write or cleanup" governs both refusal clauses, so the disposition projection is exempt from the missing-allocation clause. On that reading, ratified 0.42 and the model agree with each other. The candidate D4 producer texts, and the B-2 and B-5a code built on them, make the ratified projection unrealizable exactly where the model requires it. That is a material contradiction between candidate D4 and ratified authority. It is not a local D4 nicety, and it is not a hold that waits, because nothing else will mount the scratch.
- On the other reading, the missing-allocation clause also covers the disposition. Then ratified 0.42 plus the model's ordering deadlock by themselves, and the challenge goes to the 0.42 owner and a model round.
- I recommend the first reading. The owner should confirm it when dispositioning this challenge.

**Route and recommendation.**
- **Route.** D4, under candidate 14 §5 ("a silent or loose D4 rule goes to a D4 amendment"). No model round and no change to 0.42 is needed on the recommended reading.
- **Amendment content.** Producer contracts r5 §3 should define a restricted disposition observation for the §B7.2 projection only. It would consist of:
  - a complete scan of the instance allocation's roots (live, stage, custody), feeding `Container.capture_residue`;
  - each scratch slot observed as positively unmapped by the B-0b host reader. That is a measured absence of the mapping, not an unscanned directory. It maps to the model's own `host_restart` shape (`mapping=None, directory=None, capture_staging=()`).

  This claims no absence without a measurement. The ephemeral-key scratch content is unreachable by construction, and the model already encodes that.
- **Code.** Implementing it needs a sanctioned change to frozen B-2 (a disposition-scope namespace check that does not require scratch pins), or a separate observer, plus the matching change to `_bind(disposition_only=True)`.
- **Timing.** Disposition before L1, because a live enrolled host can reboot between an owner DISPOSE and the supervisor's projection. At the latest, before L4. It does not block the B-5a exit. The B-5a row does not own §B7.2, and the E.b predecessor it took on (mounted case, positive and negative) is delivered.

## Findings

### Part 0 (B-4 r4)

| ID | Severity | Location | Finding | Required repair |
|---|---|---|---|---|
| P-1 | Minor | `tests/fixture_host.py:26`; `tests/gateb_site/sitecustomize.py:73–80` | **The hook kills unrelated Python children when PYTHONPATH has a relative entry.** The documented invocation is `PYTHONPATH=src`, and `bind` keeps that entry relative. A child started in another directory cannot import `upms`, so the site hard-exits with status 125. This is reproduced: a plain `python -c "print('alive')"` child with `cwd=/tmp` exited 125. In `tests.test_gateb_routing`, `test_enrolled_postmaster_requires_pidfile_socket_and_cwd` (`:820–821`) starts its stand-in postmaster child with `cwd=self.live`. That child dies at once ("Gate B fixture binding failed: No module named 'upms'" in my module run). The test passes only because its positive check wins a race against the child's exit. | In `bind`, rewrite every PYTHONPATH entry with `os.path.abspath` before prepending the site. In `sitecustomize`, install the `os` guards and audit hook before importing `upms`. Exit 125 only when `upms` is importable and binding it fails; a child that cannot import `upms` cannot reach Gate B code. Add a test: a child with `cwd` outside the repository and a relative source entry stays alive and is still guarded. |
| P-2 | Minor | `tests/gateb_site/sitecustomize.py:50–51` | **Wrapping `os.stat`, `os.open` and the others changes the process under test.** The wrappers are not members of `os.supports_dir_fd`, `os.supports_fd` or `os.supports_follow_symlinks`. In every child that loads the site before `shutil`, `shutil._use_fd_functions` is False and `shutil.rmtree.avoids_symlink_attacks` is False. Measured: False with the site, True without. Production code calls `shutil.rmtree` in 15 places, for example `upgrade.py:396`, `restore_command.py:597` and `backup.py:401`. So child daemons under test run the symlink-race-prone rmtree. | After wrapping, add each wrapper to every `os.supports_*` set that holds its original. Do this inside `install`, before any import of `shutil`. Add a child test that asserts `shutil.rmtree.avoids_symlink_attacks` with the site loaded. |
| P-3 | Minor | `tests/gateb_site/sitecustomize.py:44–52` | **The sentinel misses directory and metadata calls.** A scratch test calling `os.listdir`, `os.scandir` and `os.statvfs` on `/mnt/upms` ran against the real host and was not recorded; the launcher exit code was 0. Python stat, lstat and open probes, including ones whose exception the test swallowed, were caught (launcher exit 1, two violations logged). | In the audit hook, also check `os.listdir`, `os.scandir`, `os.chdir`, `os.mkdir`, `os.rmdir`, `os.remove`, `os.rename`, `os.symlink`, `os.link`, `os.chmod`, `os.chown`, `os.utime` and `os.truncate`. Wrap `os.statvfs`. Extend `test_fixture_host` to probe each prohibited prefix with each call. |
| P-4 | Minor | `tests/__main__.py:10–23` | **The binding exists only under `python -m tests`.** `python -m unittest tests.test_daemon` runs with no binding and no sentinel. `ProcessFixture.child_env` raises a KeyError in that case, which is fail-closed for its own children only. In-process `daemon.main` still stats the real paths. | Make the binding idempotent and install it from `tests/__init__.py`, with one scratch root per interpreter tree. Alternatively, make `tests/base.py` and the routing, daemon and restore modules refuse to run unless the binding is installed. |

**Closure of the prior findings.**
- **F-1.** Closed. C11 swaps `daemon.py:2621–2622` and is killed: `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` and `test_W12_legacy_daemon_lifecycle_is_held_only_during_use` both fail. 36 tests ran, 2 failed, in 46.2 s.
- **F-2.** Closed. `upgrade.py:461–470` maps `instance_running` to `unsupported_in_slice/instance_busy`. Restore and init keep `instance_running`. Reverting the mapping is killed by two routing tests (33.2 s).
- **F-3.**
  - The binding is committed. It covers `gateb_entry._paths`, the retirement-request home (`gateb_entry.pwd`) and the host checker's `--root`.
  - The site is loaded by the launcher, by `ProcessFixture.child_env`, by inheriting children, by the transfer child through the site layout, and by `-I` children through `isolated_entry`.
  - No global `Popen` patch was used. Only `HostChecks._spawn` is replaced.
  - Removing the `_paths` binding in scratch (mutant S2) made `FailedStart` hit the guard. The launcher logged `stat /run/upms-luks` and failed. `test_fixture_host` also failed.
  - With the binding intact, `FailedStart` passes with no recorded probe.
  - `gateb_entry._paths` is the only production constructor of the host paths (`gateb_entry.py:59–60`). The `HostPaths()` defaults in `gateb_host` are reached only with explicit paths. So with the binding in place, no committed test I inspected can reach the real `/run/upms-luks`, `/etc/upms-luks.d` or `/mnt/upms` through Gate B code under the launcher.
  - The residual exposure is the paths named in P-3 and P-4.

### B-5a

| ID | Severity | Location | Finding | Required repair |
|---|---|---|---|---|
| F-1 | **Major (latent; before M)** | `src/upms/upgrade.py:481–490, 526–546`; `src/upms/gateb_first_write.py:90–99` | **PREPARE proceeds when the stopped-source measurement fails.** If `stopped_system_identifier` fails, `observe` returns the live directory without an identifier. `_run_gate_b_upgrade` then plans and executes PREPARE whenever a PREPARE proof is present. Scratch probe with the E23 fixture and `supply_prepare`: with `global/pg_control` removed, and again with a `postmaster.pid` present, `upgrade.upgrade` returned normally. Both times the ledger gained a `prepared` row whose live binding has `system_identifier == ""`. Producer contracts r4 §1.1 (S PREPARE, E23) requires the consumer to "require the stopped PostgreSQL observation" and to hold `stopped_source_unproved` before the first effect. Today nothing in production supplies the PREPARE proof, so `current_proof_required` maps to `stopped_source_unproved` and nothing is reachable. But B-5a's consumer has no guard of its own, and the fixture's E23 positive passes over that gap. Once a durable PREPARED row has an empty identifier, every later first-write observation for the attempt is unknown, which is a stuck attempt. | In `_run_gate_b_upgrade`, when `action is Action.PREPARE`, require that this acquisition's observer measured a nonempty live `system_identifier`. Otherwise raise `gateb_entry.refusal("stopped_source_unproved")` before `adapter.plan`. Require the same of the fresh observation at `adapter.execute`; since `execute` already re-observes, compare the measured identifier with the one in the plan. Add tests with a supplied proof, each asserting `stopped_source_unproved` and an unchanged ledger, manifest and projections: (a) missing `pg_control`, (b) `postmaster.pid` present, (c) running state, (d) a PID file that appears between the two PID checks. |
| F-2 | Minor | see the mutant table | **Guards with no test that fails when they are removed.** The brief says "for each guard, write a test that removing it would fail." 20 of my 29 new mutants survived. After equivalence analysis (table below), these real gaps remain:
- the post-read PID recheck alone (N01, with R07 as its pair);
- the settled-row requirement (N04): the cut after INSTALL_STAGE_FENCE and before SETTLE_PREPARED;
- the first-attempt scope (N02 with N03): a second attempt after a released, never-started first attempt;
- the final namespace recheck (N06);
- seven §B7.2 composition guards: N13 readiness recheck, N14 owner-record recheck, N15 preallocation and metadata checksum, N17 active line, N18 allocation set, N19 cross-role chain agreement, N20 chain equality at revalidation;
- the upgrade action selection, RESCIND before settle versus ABANDON after (N21);
- the projection filter in `reconcile_gate_b` with readiness present (N25);
- the capture-retry call site (N27). | For each one, add a test that fails when the guard is removed, or record in the report why it is equivalent. Give concrete cuts: N04, a ledger with A, J and the stage marker projected but no `prepared_settled`, expecting unknown; N02, attempt 2 after a released attempt 1, expecting unknown; N15, N17–N20, the §B7.2 fixture with the manifest lacking preallocation, a pending line, a missing allocation record, two pins disagreeing on chain, and a remount between bind and append; N21, enrolled `abandon_prepared` at the raw PREPARED cut, expecting `irreversible_or_unproved_preparation`; N25, a readiness-present state whose next step is not a projection, expecting no effect; N27, a held reconcile outcome surfacing its reason. |
| F-3 | Minor | `tests/test_gateb_upgrade.py:46–61` | **The no-launch guard can be swallowed.** It raises inside `subprocess.Popen` and the PostgreSQL helpers but records nothing. Mutant N29 puts `subprocess.run(["true"])` in a `try/except Exception: pass` inside `_run_gate_b_upgrade`, and every test passes. Without the swallow (N28), two tests fail. The launch is still prevented, but the test does not fail. | Record every blocked attempt in a list. In cleanup, assert the list is empty, as the host sentinel does. Add a positive control in which a reached launch fails the test. |
| F-4 | Minor (report) | B-5a report, "Witness credit" and the transaction table | The E23 row says "The live observation includes the measured stopped PostgreSQL system identifier". That holds only when the measurement succeeds (see F-1). The PostgreSQL-backed regression comparison (142/142) is not reproducible in this reviewer sandbox; see Evidence. | Qualify the E23 sentence after F-1. Keep the regression totals as implementer evidence. |

**Notes (no repair).**
- **N-1. Independent check of the stopped reader.**
  - I ran `initdb` (PostgreSQL 16.15, local env) on a scratch cluster in `$TMPDIR`. `stopped_system_identifier` returned the identifier that `pg_controldata` printed (`7720685055312957453`, state "shut down", control 1300, catalog 202307071).
  - This is the first check against real bytes. Codex's tests use control records built by the test's own encoder.
  - I could not start PostgreSQL in this sandbox: socket creation is not permitted. So the running and crash states are covered only by the synthetic records (state 6 and 2).
- **N-2. Private helpers of frozen modules.** The producer and the upgrade route call `gateb_recovery._checked_namespace`, `gateb_adapter._matches_directory`, `_different_filesystems`, `LedgerStore._document` and `gateb_protocol._history`. All are read-only. Every effect goes through the B-1 adapter's `plan`, `reconcile_one` and `execute`. I found no B-1 bypass. A later B-1 or B-2 revision should export these helpers, or the D4 text should record the coupling.
- **N-3. The RESCIND positive cannot be reached with this producer.**
  - The model admits RESCIND only before the prepared projections (`gateb_protocol.py:1989–1996`). The producer measures absence only at the settled cut (contract §2).
  - So every real RESCIND holds on unknown. That matches contract §2, "Gate A retains its independent prior-cut no-write … proofs", and D4 row W12/E25.
  - Record it in the gaps table as a Gate A/L5a item.
- **N-4. Owner boot and policy credit.** The FW02 "owner effects continue" evidence is model-level, at classifier credit. That is consistent with the D4 FW02 row ("Real permitted owner branches by scope").

## Exit evidence check (B-5a row)

| Row item | Evidence | Status |
|---|---|---|
| Producer present, absent, unknown | Absent measured from fixture inputs (`test_FW01_real_absence…`). Unknown on every incompatible cut: control checks, peers, enrollment, restore serial, filesystem, residue, intent, changed target. Present is supplied (`migration_write_without_authorization`), as contract §2 allows for B-5a. | Met |
| Unknown holds START, ABANDON, WRITE, RESCIND; owner policy and boot continue | `test_FW02_unknown_holds_actions…` (also INVENTORY, IMAGE and the prepared-route registration). RESCIND at the raw cut holds `irreversible_or_unproved_preparation`. Owner boot and policy are model-level (N-4). | Met |
| §B9.7 cuts | `test_FW01_F97_peers_across_start_and_write_cuts`, `test_F97_start_intent_and_raw_append_process_kills` (fork and SIGKILL, then the next run's exact hold), `test_F97_after_exact_disposition…` | Met |
| ABANDON negatives | `test_E25_ABANDON_withdrawal_and_start_barrier`; E23 `current_proof_required` | Met |
| W41–W43 pre-launch refusals | `ImageRefusals`, 5 tests. My 6 wire mutants (domain, binding, signature, recipient, ciphertext digest, manifest digest) are all killed. | Met |
| No allocation-using launch, and a test that fails on launch | Audit hook plus patched launch helpers in every class. N28 is killed. Weakness in F-3. | Met (F-3) |
| Positive live no-write ABANDON held for Gate A | Stated in the report. The code refuses `current_proof_required`. | Met |
| E.b predecessor (§B7.2 without readiness) | Positive with kill and resume; wrong-scope and missing-mount negatives | Met for the mounted case. The unmounted case is SC-1. |

## Evidence

The load average was 0.3–4.6. All runs used `nice -n 19`. Except for P-1's demonstration, runs used absolute `PYTHONPATH`, local `R/.dev/env/bin` and the committed launcher.

| Run | Result |
|---|---|
| `tests.test_gateb_upgrade tests.test_gateb_routing tests.test_fixture_host tests.test_daemon.FailedStart`, candidate tree, relative `PYTHONPATH=src` | 59 passed in 144.5 s; no sentinel entries. Stderr shows one site failure from the P-1 child. |
| `tests.test_gateb_upgrade` alone | 21 passed in about 96 s |
| `tests.test_gateb_protocol` (frozen model suite) | 55 passed in 2074.9 s (34 min 36 s), under the launcher; no sentinel entries |
| `tests.test_migration_contract` (PostgreSQL-backed) | **Not runnable here.** The fixtures create directories directly under `/tmp`, which is read-only in this sandbox (`OSError: [Errno 30]`). No other PostgreSQL-backed module was attempted. Codex's 142/142 HEAD-versus-candidate comparison is unverified by me. |
| Scratch PostgreSQL 16.15 `initdb` cluster | Reader equals `pg_controldata` (N-1). Starting the server was refused by the sandbox. |
| Model trajectories (SC-1) | Round 11i fixtures, run in-process; no files written |

I made no `/tmp/upmspg*` and none were present. All scratch trees were under `$TMPDIR/b5arev` and were removed afterwards.

## Mutants

Each mutant changed one exact text in a full scratch copy under `$TMPDIR` (source, tests, tools and `ops-draft`). Each ran `python -m tests` through the committed launcher. "Codex ID" marks a reproduction of the report's claimed kill.

**Part 0**

| ID | Change | Result |
|---|---|---|
| C11 | swap `.cutover` and `.lease` acquisitions in `daemon.main` | Killed (2 routing tests) |
| F2m | drop the `instance_running` to `instance_busy` mapping | Killed (2 routing tests) |
| S1a | scratch test stats `/run/upms-luks/…` and `/etc/upms-luks.d/…` inside `try/except Exception` | Detected: launcher exit 1, two violations logged |
| S1b | scratch test calls `listdir`, `scandir` and `statvfs` on `/mnt/upms` | **Not detected** (P-3) |
| S2 | remove the `_paths` binding from the site | Detected: `FailedStart` and the sentinel test fail, `stat /run/upms-luks` logged |

**B-5a: reproductions of Codex's claims (21 spot-checked)**

| ID | Codex ID | Change | Result |
|---|---|---|---|
| R01 | M01 | CRC32C check removed | Killed |
| R05 | M05 | stopped-state comparison removed | Killed |
| R07 | M07 (partial) | only the first PID check removed | Survived; the second check catches a static PID file. See N01. |
| R07b | M07 | `_no_pid` never refuses | Killed |
| R08 | M08 | active-line status | Killed |
| R10 | M10 | restore serial and history | Killed |
| R11 | M11 | external-ledger filesystem | Killed |
| R12 | M12 | exact A | Killed |
| R15 | M15 | retained intent | Killed |
| R16 | M16 | START intent predecessor | Killed |
| R17 | M17 | intent durability confirmation | Killed |
| R18 | M18 | signature domain | Killed |
| R20 | M20 | binding in signature | Killed |
| R21 | M21 | signature verification | Killed |
| R22 | M22 | recipient in signature | Killed |
| R23 | M23 | admitted ciphertext digest | Killed |
| R24 | M24 | inner manifest digest | Killed |
| R27 | M27 | target reread before handoff | Killed |
| R30 | M30 | READER must authorize residue | Killed |
| N24 | M25 | readiness-absent route disabled | Killed (3 B72 tests) |
| N22 | M26 | INVENTORY action on prepared retry | Killed |

Twenty of the 21 were killed as claimed. R07 is a weaker variant of M07; the full M07 (R07b) is killed.

**B-5a: my new mutants (29)**

| ID | File | Change | Result | Classification |
|---|---|---|---|---|
| N01 | first_write | drop the post-read PID check | Survived | Gap (F-2): contract §1.1 "before and after" |
| N02 | first_write | drop `attempt == 1` and `phases == (head,)` | Survived | Gap (F-2), together with N03 |
| N03 | first_write | drop "no STARTED or WRITE rows anywhere" | Survived | Redundant with N02 for STARTED; the pair is untested |
| N04 | first_write | drop the settled-row requirement | Survived | Gap (F-2) |
| N05 | first_write | drop the first-record enrollment match | Killed | |
| N06 | first_write | drop the final namespace recheck | Survived | Gap (F-2), defense in depth |
| N07 | first_write | drop the final store, projection and owner recheck | Survived | Equivalent in effect: `bind_peers` rechecks ledger, projection and line at the consumer (N09 killed) |
| N08 | first_write | `bind_peers` without the `lock is acquisition` check | Survived | Probably equivalent: the adapter binds the session; not proven |
| N09 | first_write | `bind_peers` without the ledger check | Killed | |
| N10 | first_write | a failed observation returns absent | Killed (6 failures) | |
| N11 | first_write | binding object match removed | Killed | |
| N12 | first_write | live inode scope check removed | Survived | Equivalent in effect: the object id includes the inode, so N11's check catches a substitution |
| N13 | entry | §B7.2 readiness recheck | Survived (upgrade and routing) | Gap (F-2) |
| N14 | entry | §B7.2 owner-record recheck | Survived (upgrade and routing) | Gap (F-2) |
| N15 | entry | preallocation and metadata checksum | Survived (upgrade and routing) | Gap (F-2) |
| N16 | entry | readiness-absent route executes any plan | Survived (upgrade and routing) | Equivalent: probe P2b shows the model holds `host_generation_not_ready` at a raw PREPARED cut, and the ledger and custody are unchanged |
| N17 | entry | active line in `_bind` | Survived (upgrade and routing) | Gap (F-2); the model may hold later with another reason |
| N18 | entry | allocation-set check | Survived (upgrade and routing) | Gap (F-2); removing it gives an unmapped KeyError, still no effect |
| N19 | entry | cross-role chain agreement | Survived (upgrade and routing) | Gap (F-2) |
| N20 | entry | chain equality at revalidation | Survived (upgrade and routing) | Gap (F-2) |
| N21 | upgrade | `abandon_prepared` always ABANDON | Survived (upgrade and routing) | Gap (F-2) |
| N23 | upgrade | upgrade observer bypasses the producer | Killed | |
| N25 | upgrade | `reconcile_gate_b` executes any plan with readiness present | Survived (upgrade and routing) | Gap (F-2) |
| N26 | upgrade | enrolled upgrade falls through to the legacy path | Killed, by `instance_busy`, not by the launch guard | |
| N27 | upgrade | skip the pre-PREPARE capture-retry check | Survived (upgrade and routing) | Gap (F-2); only the refusal reason changes |
| N28 | upgrade | `subprocess.run` reached in the Gate B route | Killed (2 tests) | |
| N29 | upgrade | same, inside `try/except Exception` | Survived | Gap (F-3) |

The table lists 27 of the 29 new mutants. N22 and N24 are counted with the reproductions (M26, M25).

**Totals.**
- Part 0: 2 code mutants and 3 sentinel probes. 4 behaved as required; S1b was not detected (P-3).
- B-5a: 48 runs (21 reproductions and 27 new), all on `tests.test_gateb_upgrade` (or one of its classes). Survivors of the entry and upgrade mutants were rerun on `tests.test_gateb_routing`.
- 27 killed and 21 survived:
  - 20 of 21 reproductions killed; the survivor R07 is a weaker variant of M07;
  - 7 of 27 new mutants killed. Of the 20 survivors, N03, N07, N08, N12 and N16 are equivalent or redundant, N08 unproven. The other 15 are test gaps: 14 under F-2 and N29 under F-3.
- Probes besides mutants: P1 (PREPARE with an unmeasured source; F-1), P2 and P2b (readiness-absent raw PREPARED, original and N16), and the model trajectory scripts for SC-1.

## Required repairs, ready for a brief

- **SC-1 (route to D4; no model round on the recommended reading).** Ask the owner to confirm that, in 0.42 §B7.2, the missing-allocation refusal covers only "any other write or cleanup". Then revise producer contracts §3 to define the restricted §B7.2 disposition observation: a complete instance-allocation scan, plus scratch observed as positively unmapped and mapped to the `host_restart` shape. Authorize a B-2 change, a disposition-scope namespace check without scratch pins, and the matching `_bind(disposition_only=True)` change. Add a fixture test at the boot-3 cut: owner DISPOSE, reboot, readiness absent, scratch unmounted. The supervisor projects once, and then the owner tool's boot completes. Deadline: before L1, and before L4 in any case.
- **F-1 (Major, before M).** PREPARE must hold `stopped_source_unproved` when this acquisition's stopped-source measurement failed. Check at plan and again at execute against the plan's identifier. Add four tests (missing control file, PID present, running state, PID appearing between the two checks) with a supplied proof and unchanged stores.
- **F-2 (Minor).** Add kill tests, or written equivalence, for N01, N02/N03, N04, N06, N13, N14, N15, N17, N18, N19, N20, N21, N25 and N27, with the cuts named in the findings table.
- **F-3 (Minor).** The no-launch guard records attempts and fails in cleanup, with a positive control.
- **F-4 (Minor).** Qualify the E23 "measured identifier" sentence in the B-5a report.
- **P-1 (Minor).** Absolute PYTHONPATH entries in `fixture_host.bind`. The site installs its guards before importing `upms`, and exits 125 only when `upms` is importable and binding fails. Add a child test with a foreign `cwd`.
- **P-2 (Minor).** Register the wrappers in the `os.supports_*` sets, and test `shutil.rmtree.avoids_symlink_attacks` in a child.
- **P-3 (Minor).** Extend the audit hook to the directory and metadata events listed above, and wrap `statvfs`. Extend `test_fixture_host`.
- **P-4 (Minor).** Make the binding unavoidable: idempotent install from `tests/__init__.py`, or a refusal in the Gate-B-reaching modules when it is not installed.

## Required statements

**Material findings.**
- SC-1, a deadlock between the §B7.2 supervisor projection and the owner's boot at a readiness-absent re-boot cut, caused by the candidate D4 producer texts.
- F-1, PREPARE without a measured stopped source when a proof is supplied.
- The hook's side effects P-1 and P-2, and its coverage gaps P-3 and P-4.
- 14 untested guards, and a swallowable launch guard.
- I launched no sub-agents. My tools were the shell, Python, the repository test launcher, scratch mutant copies, scratch probe tests, an `initdb` scratch cluster and model-trajectory scripts.

**Realized results and gate evidence.** Yes. I produced, ran and reviewed realized test, mutant and probe results that bear on the B-4 r4 closure and the B-5a exit gate.
- **Examined:** the Part 0 diff and hook; the first-write producer; the upgrade route; the §B7.2 composition; the B-5a tests; frozen-file identity; the model's disposition and boot ordering; the owner tool's boot loop; the real PG16 control-file layout (stopped state only).
- **Not examined:**
  - the PostgreSQL-backed regression modules (sandbox);
  - running and crashed real PostgreSQL states;
  - the installed owner tool composed with the supervisor (the SC-1 deadlock is shown in the model plus two separate refusals, not end to end);
  - enrolled M/E fixtures;
  - Codex's remaining nine mutants: M02–M04, M06, M09, M13, M14, M19 and M29, though M27/R27 and M30/R30 neighbor two of them;
  - real host paths, which I deliberately did not touch.

**Variants.** Yes. I made 53 single-change runs: 2 Part 0 code mutants, 3 sentinel probes, 21 reproductions of Codex's mutants and 27 new B-5a mutants. The 27 include the two launch-guard mutants N28 and N29.
- **Kind.** Removal or substitution of one guard or check.
- **Selection.**
  - Reproductions: the claims most bearing on exit evidence (producer scope, wire refusals, §B7.2 route).
  - New mutants: every guard in the new B-5a code that no claimed mutant named.
- **Not results-driven.** No variant was selected after seeing results.
- **Reruns.** Survivors of the entry and upgrade mutants were rerun on `tests.test_gateb_routing`.
- **Not counted above.** Two in-place probe tests (P1, P2/P2b) and one scratch PostgreSQL cluster.
- **Lineage.** One session. No earlier review history was reused beyond the B-4 r3 review's C11 definition.
