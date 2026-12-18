# Gate B stage E (E.a, E.b): cross-family review of Sol's implementation

18 December 2026 · SSDP 7.2.1 (no other `protocol_version` assigned) · D4 implementation review · reviewer: Claude agent (cross-family) · worktree `R/.dev/wt16m`, base `641c635`, candidate = uncommitted work

## Verdicts

- **E: PASS with repairs.** None of the repairs blocks the E exit.
- **E exit met: yes.** Credit is limited as stated below. In particular, the supervisor's exact close-intent and completion guard earns no credit. All three of Codex's holds are real observations, but none of them stops the E row as candidate 14 and D4 r6 allocate it.
- **No SERIOUS CHALLENGE.** None of the three possible challenges is a text conflict or unrealizable authority:
  - Finding 1 is a plain defect in a frozen B-0b file.
  - Finding 2 is a remainder that D4 r6 already allocates to L-act.
  - Finding 3 is the "mapped or unmeasurable" hold that producer contracts r7 §3 requires.
- **Frozen files.** The diff against `641c635` is empty for the model and its tests, the owner tool, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, `gateb_recovery`, the owner tests, the fixture host and the site guard.
- **Real host.** No real `systemctl` ran and no real unit directory was touched. The sentinel reported zero real-host probes.

## Inputs (SHA-256)

| Path (relative to R) | SHA-256 |
|---|---|
| `.dev/runs/s16ce/brief.md` | `e595c5e847e06244c04df3a29fd4a922c0601303c3043f1109a7643912b770d1` |
| `.dev/wt16m/src/upms/daemon.py` | `b162890389ed1556e232b9660bfc8a0f9824688ab6cccb8faf835c47b6e567fa` |
| `.dev/wt16m/src/upms/gateb_entry.py` | `f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515` |
| `.dev/wt16m/src/upms/upgrade.py` | `edf5fff2c774a403613f7d8036a7d6f8736481b746322e252ec9be405d4b7bec` |
| `.dev/wt16m/tests/test_gateb_enablement.py` | `e7e4685186df389f1cfd5adaa569b507db67bbd551ed35549792ee33487b0906` |
| `.dev/wt16m/tests/test_gateb_integration.py` | `9347341b3a590ddee7bd8d8d19782abc24aee0c38bbfa739fc247b64d1728fff` |
| `.dev/wt16m/tests/test_gateb_upgrade.py` | `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_E_Implementation_Report_2026-12-18.md` | `df8ea4dca3dd9847355443f936cfe514c08658e7bc59af91d0a43f42da3a5b32` |
| `.dev/wt16m/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md` | `34754c6dedc92e219cfc3b8cfa0f1a86a3f3505f826a025efcb0afd73d7cb8bd` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md` | `c60e9c2f3cb95982b085abee6dad4d2321baae4c7de8520cd60de21c79e880e5` |
| `.dev/wt16m/workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified 0.42) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `.dev/wt16m/src/upms/gateb_host.py` (frozen) | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `.dev/wt16m/src/upms/gateb_adapter.py` (frozen) | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `.dev/wt16m/ops-draft/upms-luks.sh` (frozen) | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `.dev/wt16m/tests/test_gateb_owner.py` (frozen) | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` |

The candidate source hashes match the hashes in Codex's report.

## Judgments on Codex's three holds

### 1. The manifest reader rejects enrolled close-intent and completion records

**Judgment: a defect in a frozen B-0b file that needs an authorized change. It is not a SERIOUS CHALLENGE and it does not block the E exit.**

**Cause.** In `src/upms/gateb_host.py:410`, the `intent`/`done` branch unpacks `request, enrollment, attempt, ... = fields`. That reuses the manifest-level `enrollment` variable from line 336. The owner producer writes `intent`/`done` rows before `policy_guard` and before the `enrollment` tuple (`ops-draft/upms-luks.sh:1733–1744`). So:
- At the later `enrollment` row, line 427 fails with "duplicate or invalid enrollment".
- In the other order, `enrollment` ends up holding a request's enrollment string. The checks at lines 533 and 536 and the returned `Manifest` then receive a string, not the tuple.
- On a manifest with no enrollment line, an `intent`/`done` row would also turn `Manifest.enrollment` into a non-`None` string, which `route()` reads as enrolled (`gateb_entry.py:642`). Every path I traced fails closed, but the classification is wrong.

**The refusal still happens, with a different reason.**
- `route()` decodes the manifest under `_read_owner` (`gateb_entry.py:641`) and maps `HostUnknown` to `target_allocation_unproved` (`gateb_entry.py:664`).
- This happens before the outer switch, before automatic reconciliation and before any R12 prefix.
- The test `test_G03_published_request_teardown_and_close_prefixes` asserts byte-equal stores at the three physical observations. `test_G03e_G03f…` does the same at the two completion cuts.

**Credit.** The E row and D4 r6 G03b/G03f give "E.b separately supplied-state refusal", which means refusal credit only. That credit is earned: the transaction refuses before its prefixes and the stores are preserved. D4 r6 §Row allocation says "No later guard is credited when an earlier one refused." So the supervisor's exact transaction guard earns no E credit. That guard is `gateb_adapter.py:134`, plus whatever automatic reconciliation would do once decoding works. Codex's report already withholds that credit, correctly.

**Why it does not block the E exit.**
- Close intents and completions cannot be produced on any host before B-0d (candidate 14 §5; D4 G03b "no genuine history injected on live host").
- The defect fails closed.
- L1 cannot meet such a manifest.

The repair is still required: the successor's E2, B-4 retirement and M2 stages would inherit a reader that cannot decode its own producer's output.

**Owner of the fix.** A B-0b D4 reader repair, which needs authorization to change a frozen file. The deadline is before any stage that produces `intent`/`done` rows (E2, B-4 retirement, M2), and preferably before L1 because the fix is one line. See F-1.

### 2. W01: the installed unit starts changed owner executable bytes

**Judgment: a remainder that D4 r6 already allocates to L-act. It is not an E blocker and not a SERIOUS CHALLENGE. One D4 wording repair is needed, and an operator check before L1 is recommended.**

**What the texts say.**
- D4 r6 W01 (line 151) has the oracle "Wrong hash, wrong owner, wrong interpreter/model binding refuses before operation". Its fixture exit is "E installed".
- Its Held remainder column says "Hash/interpreter/producer negative before privilege; installed B-0d set separate". Its successor is L-act.
- Ratified 0.42 item 5 (line 251) binds executable identity at install time ("Runs as root from a root-owned copy; `setup --expect-sha256` installs exactly the verified bytes"). It does not require a hash check at boot.

So the E part of W01 is:
- the installed positive;
- the pinned model/helper negatives;
- the wrong owner account in the unit.

Codex delivered all three in `test_W01_installed_owner_bytes_model_and_lock_binding`: missing, hash-altered and mode-altered `gateb_protocol.py` and `gateb_lock.py`, plus the owner-account mismatch. The executable-hash check before privilege is the stated held remainder.

**Who should enforce executable identity.** The changed executable cannot enforce it on itself: a self-check inside the changed bytes is circular. Only a component outside those bytes can, for example:
- the boot unit invoking a separately pinned, root-owned verifier before the owner tool;
- the L-act staging verification of the ratified artifact set, plus root ownership and mode checks on the executable and its directories.

That is a successor design choice at L-act, bound with the installed B-0d set, and it falls in the D4/D3 cutover domain. The ratified install-time model covers L1, where tampering needs root.

**Repair.** The wording "before operation" (oracle) versus "before privilege" (held remainder) is ambiguous enough that Codex read it as an E obligation. D4 should say plainly that the executable, interpreter and filesystem-owner negatives are held to L-act, and should name the enforcing component there (F-4).

**Recommended before L1.** Add a read-only operator step to the L1 brief: compare the installed executable and unit bytes with `install_sha256` and the canonical unit immediately before L1. This needs no code change.

### 3. A missing scratch mount blocks an otherwise exact §B7.2 projection

**Judgment: Codex's case is the mapped/unmeasurable case, so the hold is correct. It is not a genuine conflict with the owner's reading, and it does not block E. A D4 clarifying sentence is needed (F-3), and there is an optional owner confirmation.**

**Codex's case.** The case keeps `upms-diag` in `dev/mapper` and removes only its mountinfo row. The other slots stay mapped and mounted.
- `_scratch_unmapped` (`gateb_entry.py:189–207`) needs every slot to be positively unmapped. Here three slots are mapped, so the restricted path is never available, with or without the fault.
- The full observation then cannot verify diag's directory and refuses `target_allocation_unproved`.

Producer contracts r7 §3 says exactly this: "Scratch can be left unpinned only when … every slot [is] unmapped … Mapped scratch and unmeasurable mapping keep the full observation and its holds."

**Compared with the owner's reading.**
- The owner's reading says the projection "is **not** refused because an allocation is missing, late, wrongly mounted or partial", with all other conditions still applying.
- The same record's Consequences bind the D4 realization to "each scratch slot observed as positively unmapped … in the model's post-restart shape".

A slot that is mapped but not mounted has neither of the two measured shapes the producer can supply: positively unmapped, or fully verified. Reporting it as unmapped would be false, and a new "mapped, not mounted" measurement is a new host fact, which candidate 14 §5 routes to review. So the hold here is the producer's refusal of an unmeasurable observation, not a refusal of a missing allocation.

**It does not create a new deadlock.** In round 11i the disposition projection is ordered before any owner boot step (`gateb_protocol.py:1683–1703` precedes the `booting` branch). So a mixed state with a pending disposition arises only from:
- an interrupted owner open in the current boot, which O already holds as `unpublished_mapping_unverified` until B-0d (G03d); or
- an outside unmount.

A reboot returns the host to the all-unmapped shape, where the restricted path admits the projection (M/SC-1 evidence).

**Residual tension.** It is narrow and worth one D4 sentence. With some slots verified and mounted and one slot positively unmapped (for example an owner open interrupted between slots), r7's all-or-nothing rule also holds. The owner's words ("missing … partial") would not refuse that case. This is a liveness question, not a safety one, and a reboot clears it. F-3 asks D4 to state the intended scope. The optional owner question below covers it.

## Exit evidence against the E row

| E row item | Evidence (re-run by me unless noted) | Result |
|---|---|---|
| E.a: closed switch refuses every enrolled request | `EnrolledHost.test_G01_closed_switch_refuses_enrolled_entry_matrix` writes `disabled` to the installed `gate-b-enable` under the O lock and repeats the W12 sweep: daemon, worker, transfer, RPC, restore and sweeps, capture, and CLI with and without `--enroll`, `--reconcile-gate-b` and `--abandon-prepared`. It expects `gate_b_enablement_closed` and byte-equal stores. In `test_G03…`, the published request refuses with the outer reason when the switch is closed and the inner reason when it is open. Mutant E07 (route switch check removed) is killed on that distinction. | Met. Scope matches D4 G01 (enrollment and S admission; O paths keep their own gates). |
| E.a: first enrollment of a never-enrolled fixture | `test_G01_first_enrollment…`: O AUTHORIZE refuses while closed with stores equal; allowed while open (pending); S ENROLL refuses while closed; allowed while open; O activate refuses while closed; allowed while open. | Met. |
| E.b: fresh-entry refusals | `test_G02_fresh_installed_owner_and_supervisor_refusals` (15 owner operations refuse "B-0d" with stores equal; daemon refuses on the inner gate; same-boot installed open and ordinary admission succeed) and `test_W12_enrolled_entry_refusals_precede_effects` (switch open). | Met at the early gates. Later W12 guards remain with their D4 holders. |
| E.b: injected resumed-prefix controls (refusal credit) | G03a/c/e: published request, legacy teardown challenge and ledger-only request. These refuse at the installed boot and at automatic S, with request bytes and stores preserved. G03b/f: O reaches its exact guard; S refuses earlier, at decode (finding 1). G03d: resumed open in its own fixture state; O `unpublished_mapping_unverified`; S `readiness_absent`; the command log after injection shows only topology queries. | Met for refusal credit. S's exact guard for G03b/f is uncredited (F-1). |
| E.b: positives without reboot | W24a: supervisor-first automatic POLICY, writer fault before file sync holds, one canonical four-field witness, re-entry refuses. W24b: owner-first three-field witness, then O projection and receipt. G04: supplied same-boot `abandoned-open`. W40 teardown and unobservable-intent refusal on separate never-enrolled same-boot setups with fixture keys. OD-4 on its own never-enrolled setup. W40c reused from B-0b (not re-run by me). | Met. |
| E.b: §B7.2 projection given a supplied record | `test_W04k_W34b…`: omitted record holds; attempt-2 record refuses `owner_disposition_authorization_missing` with the ledger unchanged; exact record appends once (`gate_b_reconciliation_advanced`); retries hold through the daemon and the CLI; readiness stays absent and ordinary admission stays held. | Met at supplied-record scope. |
| E.b: W01 with the installed unit | See judgment 2. The unit is written to `<fixture>/etc/systemd/system/upms-luks.service` (`tests/test_gateb_owner.py:271`). `Owner.boot_entry` runs its `ExecStart` under the fixture root with `--stub`. In stub mode the owner tool runs only `<root>/shims/<program>` and requires it to exist (`upms-luks.sh:350–353`). The `systemctl` shim accepts only fixture-root units (`test_gateb_owner.py:174–181`). | Met at E scope. No real `systemctl` and no real unit directory. |
| Reboot-dependent witnesses go to the successor | Codex's successor table names each one with a holder and claims no credit. It agrees with candidate 14 §7 item 8. | Met. |

### Carried items

Codex's carried-items list is **complete and truthful** as far as I checked. I searched every Claude review and report in `workplans/active` for E, E.a, E.b, "E-bounded" and "before E" assignments:
- B-1 r3 exit line 41 (composed W24a at M and E.b): covered.
- B-5a r2/M F-3 ("keep the daemon's automatic reconciliation for E.b"): covered.
- B-0c part C items: the ledger-only request control and the resumed teardown record with the installed boot unit. Both covered.
- B-0c part B F11 (W09 only after E on the M fixture): held post-E.
- B-4 r4/B-5a §B7.2 E.b predecessor: covered.
- M r3 F-16, F-17, A-7 and A-8: the M r4 exit records them as closed. I checked lines 39–45.
- M r4 N-6 and N-7: N-7 is implemented at `tests/test_gateb_upgrade.py:1223–1232`. N-6 is conditional and correctly left.

The one inaccuracy is the report's description of the three holds as "possible SERIOUS CHALLENGES" (F-5).

### Automatic POLICY reconciliation in the daemon

**It is sound.**
- `daemon.py:2633` calls `entry.reconcile_automatic()` after the endpoint locks and before `_enrolled_postmaster`.
- `_Entry.reconcile_policy` is the one shared producer path. `upgrade.reconcile_gate_b` now calls it, a behavior-preserving refactor: the condition is equivalent and the readiness-absent and upgrade branches are unchanged.
- An append, or any non-witness result, raises a refusal. So a local post-append state never grants admission.
- I/O and host-unknown errors fail closed.

**It is tested in both orders.**
- Supervisor-first: W24a, including the writer fault and re-entry.
- Owner-first: W24b, through O projection.
- The M CLI selectors still pass after the refactor (below).

**One gap.** When an owner-first incident exists and the supervisor's own sample is clean, the right branch is taken. No test pins it: my mutant A1 survived (F-2). The code is correct; only the coverage is missing.

**A note for the F-1 recheck.** `reconcile_automatic` has explicit protected-prefix guards for request files, the teardown challenge and the ledger request, but none for decoded close intents or completions. Once F-1 lets the manifest decode, S would classify the postmaster (read-only, not an R12 prefix) and then refuse in ordinary admission (`gateb_adapter.py:134`). If a disposition is pending with readiness absent, it would first try the projection. The recheck must assert the exact reason and that nothing is appended. If the D3 first-effect column treats postmaster classification as a prefix, the recheck must also add a guard.

## Findings and required repairs

None of these blocks the E exit.

- **F-1 (frozen B-0b reader; needs the integrator's authorization to change a frozen file; deadline before E2, B-4 retirement and M2, recommended before L1).**
  - In `src/upms/gateb_host.py:410–418`, unpack the row's enrollment into a local name that does not reuse the manifest-level `enrollment`.
  - Add parser tests for:
    - the owner's real row order (`intent` or `done` before `policy_guard` and `enrollment`);
    - tuple-first order;
    - a manifest with no enrollment line and a `done` row, which must not report enrolled.
  - Then re-run E.b G03b/f so that S reaches its exact guard. Assert the exact reason, byte-equal stores, and no automatic append. Claim the supervisor guard credit only then.
- **F-2 (test, local, non-blocking; may ride with F-1).** Add an owner-first automatic case where the supervisor's sample is clean: the owner incident is still recorded, then the witness is appended through the daemon. This kills A1.
- **F-3 (D4 producer contracts, next revision, before L1 together with N-6).**
  - Add one sentence to §3: a slot that is mapped but unmounted or unverifiable is an unmeasurable observation and holds. This is not a "missing allocation" refusal, and the restricted observation covers only the all-unmapped shape, as the owner decision's Consequences state.
  - State explicitly whether a mixed state (some slots verified, one positively unmapped) is meant to hold. If it is meant to proceed, route a per-slot restricted observation through review.
- **F-4 (D4 witness table, next revision).** For W01, separate "before operation" in the E fixture scope from the executable, interpreter and filesystem-owner negative "before privilege", and assign the latter to L-act. Name the component outside the executable that enforces it (a pinned verifier in the unit, or the L-act staging check). Recommended, not required: a read-only operator hash check of the installed executable and unit as an L1 precondition.
- **F-5 (E report wording; can be done in the exit record instead of a new Codex round).**
  - Replace "Stage E remains held" and "Possible SERIOUS CHALLENGES" with the dispositions above:
    - G03b/f S: refusal credit at decode, with the exact guard uncredited pending F-1;
    - W01: met at E scope, with the remainder at L-act;
    - the mixed-scratch case: the correct r7 hold, with clarification F-3.
  - Note that W40c was reused from B-0b.

**Optional owner question.** If an exact disposition exists while some scratch is still mapped (an interrupted open in the same boot, or a mix of mounted and unmapped slots), should the readiness-absent projection:
- (a) hold until a reboot or until B-0d, as D4 r7 does now (my recommendation, consistent with your record's Consequences); or
- (b) proceed, which needs a new per-slot producer measurement and its review?

## Evidence I ran

All runs used `nice -n 19`, `R/.dev/env/bin` first in `PATH` and `PYTHONPATH=src`, through `python -m tests` with the committed fixture binding. The load average was about 5 on 32 cores. `tests/__main__.py` exits 1 if the sentinel's `violations` file exists, so exit 0 means zero real-host probes.

| Run | Result |
|---|---|
| `tests.test_gateb_enablement` (11 tests) | OK, 161.9 s, exit 0 |
| `EnrolledHost.test_G01_closed_switch…`, `EnrolledHost.test_W12…`, `test_gateb_upgrade.PrepareCapacity` (includes N-7), `tests.test_fixture_host` (8 tests) | OK, 129.8 s, exit 0 |
| M CLI regression after the `upgrade.py` refactor: `W04h_RB02` owner-first and supervisor-first, `W24_policy_clean_and_reused…`, `W24_supervisor_first…`, `DispositionHost.test_SC1_boot3…`, `UpgradeEntry.test_policy_dispatch_refuses_non_witness_plan`, `UpgradeEntry.test_B72_exact_disposition…` (7 tests) | OK, 102.0 s, exit 0 |
| Frozen-file diff against `641c635` | Empty |
| Worktree after review | Unchanged (same 7 entries in `git status`) |

### Mutants

Each mutant is one exact text replacement in a fresh scratch copy (`src`, `tests`, `ops-draft`, `pyproject.toml`) under `$TMPDIR`. I re-implemented Codex's mutants from their descriptions, not from their scratch copies. All copies were removed afterwards.

| ID | Mutation | Selector | Result |
|---|---|---|---|
| E01 (Codex) | Remove the daemon's `reconcile_automatic()` call | W24a | Killed: `readiness_unproved` instead of `target_allocation_unproved` |
| E02 (Codex) | Move it after `_enrolled_postmaster` | W24a | Killed: postmaster probe called |
| E04 (Codex) | Owner-first incident uses the supervisor observer | W24b | Killed: `supervisor_policy_sample_unverified` |
| E07 (Codex) | Remove `route()`'s outer switch check | G03 | Killed: inner reason instead of `gate_b_enablement_closed` |
| E09 (Codex) | Fall through after a policy result | W24a | Killed: `readiness_unproved` |
| E12 (Codex) | Skip the readiness-absent disposition branch | W04k | Killed: `readiness_absent` |
| A1 (mine) | Ignore an owner incident when the supervisor sample is clean | W24b | **Survived** (F-2) |
| A2 (mine) | Fall through to ordinary admission after a successful disposition append | W04k | Killed: no `gate_b_reconciliation_advanced` |
| A3 (mine) | Do not execute the RECORD_POLICY_WITNESS plan | W24a, W24b | Killed in both |
| A4 (mine) | Fail open (`return None`) on I/O or host-unknown in automatic reconciliation | W24a | Killed: writer fault no longer holds as `target_allocation_unproved` |

## Scientific checks

- **Material findings.** F-1 to F-5 above. F-1 is the only code defect, and it is in a frozen file. None changes a scientific or numerical meaning. This is Gate B safety software with no D1 or D2 result.
- **Realized results and null envelope.** I reviewed and re-ran fixture gate evidence: 26 tests and 10 mutants, as listed. What I examined:
  - the candidate source diff;
  - all 11 E tests;
  - the closed-switch changes to the integration tests;
  - the frozen reader and owner-producer lines behind finding 1;
  - D4 r6 W01 and G01–G04, producer contracts r7 §3, the owner's §B7.2 reading and ratified 0.42 item 5;
  - the carried-item sources named above.

  Materially unexamined:
  - Codex's other seven mutants (E03, E05, E06, E08, E10, E11, E13);
  - the uncommitted W01 executable-perturbation probe;
  - W40c and the W04g/W09b owner selectors, which I did not re-run;
  - real kernel, device, reboot and power-loss behavior;
  - interpreter identity under the real shebang (the fixture calls `/bin/bash` explicitly).

  Materiality basis: candidate 14's E row and R12/R14, and the D4 r6 allocations.
- **Variants.** 10 single-guard source mutants: 6 of Codex's 13, chosen to cover the daemon boundary, both policy orders, the outer switch, fall-through and the disposition branch; plus 4 of mine, chosen at the new shared policy function and the automatic error path. I chose them before running anything; there was no selection on outcomes and no data reuse. There was no earlier history for this review.
