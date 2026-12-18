# UPMS Gate B: review of M revision 2 and the SC-1 amendment

18 December 2026 · Reviewer: Claude agent (cross-family), Anthropic, AI, Opus 5.5 · SSDP 7.2.1 · D4 implementation and D4 text review · worktree `R/.dev/wt16m`, branch `upms-increment-16c-merged`, base `97d7a05`, candidate = uncommitted work. The code and texts under review were written by Codex (GPT-6.2 Sol). This review accepts nothing; it states verdicts for the owner's and integrator's disposition.

## Inputs

| Input | SHA-256 |
|---|---|
| `R/.dev/wt16m/src/upms/gateb_entry.py` (candidate) | `2c1df8463e6cce9824384f6363c4a0984758cb1f9ee6301fa1e46e05aec88da2` |
| `R/.dev/wt16m/src/upms/gateb_recovery.py` (candidate, SC-1 change only) | `17c01b13c7ea3058911af7d5c42417e2849313028dfafab07b2f0438e0086f37` |
| `R/.dev/wt16m/src/upms/upgrade.py` (candidate) | `f4bb700d1f4927a7ba84e1f56038c3b492754c191dae06349545da213acd8eb3` |
| `R/.dev/wt16m/tests/test_gateb_integration.py` (candidate) | `23559003c3e0df697cfa507296106f6b544699d3bd27a7c9846d2b5338dbc98a` |
| `R/.dev/wt16m/tests/test_gateb_upgrade.py` (candidate) | `a0d749d10c5ed64e06a03a0c4c21744aa60717b376d2b894f16b2364043090d4` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r4_2026-12-18.md` (A-2) | `52e0cec490694678fd1b103966d7411188d7cf001c98905c5e5b9c9f83a19e1e` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` (A-3) | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r5_2026-12-18.md` (SC-1 §3, A-4, F-2, N-1) | `c774fc000cd373a4a8dc92685fe366e5b92c7040079c7e8e543fa1a036f997d3` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_Implementation_Report_r2_2026-12-18.md` | `216a873093362dc3a2052ce2257ef4c71fe6c8267e6e3c37a902d9cbd68f9221` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_SC1_Implementation_Report_2026-12-18.md` | `138c7dc4bbd3cdf22f57dc60887b964e5f0bf25de54aaf916f0e46221fcb038e` |
| Predecessors diffed: D4 r3 · R13 r6 · producer contracts r4 | `3c947cf6…d5ae` · `0ded9d56…e933` · `bd31953c…75a8` |
| `R/.dev/runs/s16csc1/brief.md` | `641de88263b4e473ef35fbf71e80f2042a2fd24431a016b35cc0dc362dd8db01` |
| Prior review `UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md` | `2095ec2eb8a5d6214e1fc338571096a16a6cf9e45fd1996a8299920113f72089` |
| SC-1 source `UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| Owner decision `UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| Ratified 0.42 | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| Candidate 14 workplan | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| Round 11i model `src/upms/gateb_protocol.py` / its tests | `7b1cad41…f2f2` / `5f05ed5e…c42d` (unchanged) |
| Owner tool `ops-draft/upms-luks.sh` (frozen) | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |

Frozen-set check: `git diff --stat 97d7a05` over the owner tool, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, the model and all their tests is empty. The whole worktree diff touches only the five candidate files. The protocol suite was skipped because both model hashes match.

## Verdicts

- **R13 r7 (A-3): accepted.** The erratum states the round 11i order exactly. One cosmetic note (N-1 below).
- **D4 witness table r4 (A-2): accepted with errata.** The reallocation is right. But the rewritten W14a row also drops, without a change-map entry, the "Cross one field at a time" discriminator, the "fresh" stopped source and the negative column, all restored in r2 under B-F12 (A-5).
- **Producer contracts r5 (SC-1 §3, A-4, F-2, N-1): accepted with errata.** §3 is correct and minimal. It claims no absence without a measurement, applies only to the §B7.2 projection, and keeps mapped or unmeasurable scratch on the full observation with its holds. One wording erratum: it says "the B-0b host reading" measures absence, but the reader is new M code built from B-0b primitives (A-6).
- **B-2 change (`gateb_recovery`): PASS.** Confined to one caller. Every other caller is byte-for-byte unchanged in behavior. Four mutants killed.
- **M r2: PASS with repairs.** F-1 and F-3 are closed with killing tests. F-2 is closed except that its lock/session binding has no killing test. F-4 to F-9 are closed. Two guards survive mutation: the policy-branch dispatch filter (same kind as X3) and the PREPARE attestation's lock/session binding. Both are probably redundant with the adapter, but each needs a killing test (F-10, F-11). The capacity seam is honestly labelled, but its absence surfaces as the misleading reason `stopped_source_unproved` (F-12).
- **SC-1: PASS at its allocated scope**, the §B7.2 projection from a supplied disposition record (candidate 14 E.b and §7 item 8).
- **M exit met except for A-1: No.** Codex's own exit table names M itself as a holder of three rows: W04 composed ("remaining independent publication fault cuts"), W12 early pairs ("M/E.b"), and W14/W16/W18 ("M/L1 for remaining measured identity cuts"). D4 r4 allocates W04a–e, W16.1–13 and W18.1–12 to M enrolled. So answering Q-1, doing A-1 and a delta check would not close M. A per-subrow ledger and either the missing runs or justified D4 reallocations are also needed (F-13). The prior review's "M exit after these" list omitted this; that was my error in the prior round.

## SERIOUS CHALLENGE

None. Codex's "possible SERIOUS CHALLENGE for the owner DISPOSE successor" is judged below as a real D4 gap in the frozen owner tool, routed to the L4 successor. It is not a contradiction in accepted or candidate authority.

## SC-1: the genuine owner DISPOSE

**Judgment.** A genuine owner DISPOSE on the fixture is blocked by the frozen owner tool. The block has two parts:
- a deliberate, authorized hold: no every-copy/key producer (`ops-draft/upms-luks.sh:860–863` returns `None`);
- a real producer gap: the owner snapshot builds the model container from persistent directories only (`ops-draft/upms-luks.sh:1420`, `:1449`: `model.Container(directories=persistent)`), so the A/J/stage fences that model DISPOSE requires (`gateb_protocol.py:2006–2012` via `_has_active_fences`, `:1472–1474`) are never observed.

Both are properly L4 items. Neither is a local M code gap, and neither blocks anything before L1.

Evidence and reasoning:
- Candidate 14 allocates exactly this. E.b gets "a §B7.2 control limited to projection behavior given a supplied disposition record. The genuine two-boot witness goes to L4 (§7 item 8)" (candidate 14:111, :316). D2 r2 says the same ("E.b supplied record, genuine L4 two-boot … §B9.1 proof holds if unavailable", D2 r2:62), and so does D4 r4 W04k (line 116).
- The first part is a designed hold. Positive every-copy/key evidence waits on §B9.1/§B4.4 and OD-2.
- The second part is not designed. No text tells the owner tool to read authority, journal and stage marker. R13 r7:170 specifies those reads for the supervisor only. Codex's model check reproduces it: with the owner's container view, DISPOSE refuses `exact_disposition_scope_required` even with a valid proof (`tests/test_gateb_integration.py:996–999`). The same missing fields would also affect the owner's use of `_released` (model:1477–1482) at L6b AUTHORIZE_REREGISTER. That is a second consumer to check, which I did not run.
- At boot 3 the owner tool's pre-projection reason, `owner_disposition_fence_missing_or_stale`, comes from the same missing fields. The model with full state would instead plan `project_owner_disposition`. Either way the owner holds until the supervisor projects, so this is a wrong diagnostic, not a safety defect.
- L1 (candidate 14:227) needs install, enrollment, the prepared route and W14/W16/W18. It needs no DISPOSE. So nothing before L4 depends on either part.

**Route.** Add to the successor list (candidate 14 §7, item 8's prerequisites):
1. an R13/producer-contracts amendment that names the owner's read of A, J and the stage marker under its exclusive acquisition;
2. the owner-tool revision that feeds them into its snapshot.

Both are needed before the L4 genuine two-boot witness. No owner decision is needed.

## Findings

### Major (block the M exit; not code defects)

| ID | Location | Finding | Route |
|---|---|---|---|
| F-13 | M report r2, exit rows "W04 composed", "Enrolled instance negatives / W12 early branches", "W14/W16/W18 enrolled"; D4 r4 lines 106–110 (W04a–e "M"), W16.1–13 and W18.1–12 ("M enrolled", "B-2 then M real enrolled") | **M still owes M-allocated witnesses beyond A-1.** The report says these rows are "held by M" but does not list which cuts or subrows are missing. The enrolled integration tests cover a few W04 cuts: J after rename (`tests/test_gateb_integration.py:736`), the enrollment manifest rename and sync fault (`:377`, `:385`) and the taint sync fault (`:425`). That is far from the full per-publisher cut list for W04a–e. W16/W18 are covered by one composite test (`:778–928`) and one W14c test, with no subrow map. Changed inode generation (W18.8) and equal-witness recreation (W18.9/10) can be measured on the fixture by varying the test shim at `tests/test_gateb_integration.py:163`, so the constant 123 is not a reason to defer them. | M (Sol): a per-subrow ledger and runs. A D4 amendment for any subrow that truly cannot run at M. |

### Minor

| ID | Location | Finding | Route |
|---|---|---|---|
| F-10 | `src/upms/upgrade.py:506–508` | **The policy-branch dispatch filter has no killing test.** Mutant M4 executes any plan that the policy branch returns. It survived all 47 tests: both W04h tests, W24 and the whole `tests.test_gateb_upgrade`. The model probably plans nothing else there: the policy block returns before other projections (model:1053–1093). So it may be equivalent, like X3 was. R12 still makes the filter a gate. | M test mirroring `test_B72_readiness_absent_dispatch_refuses_non_disposition_plan` |
| F-11 | `src/upms/gateb_entry.py:338–339` | **The PREPARE attestation's lock/session binding has no killing test.** Mutant M5 (`if False:` in place of the acquisition/session check) survived both E23 tests and all 44 upgrade tests. The adapter's own validation of lock and session probably makes it redundant. But F-2's "lock/session part" is claimed as produced, so the producer's guard needs its own oracle. | M unit test: call the produced `attest` with a different acquisition, then with a state whose `descriptor_session` differs. Assert `stale_producer_evidence`. |
| F-12 | `src/upms/upgrade.py:576–577`, `src/upms/gateb_entry.py:455–456`; `tests/test_gateb_integration.py:538` | **A missing capacity seam surfaces as `stopped_source_unproved`.** With `_prepare_capacity_supplied()` false, no PREPARE proof is produced. The model refuses `current_proof_required`, which both entries rename to `stopped_source_unproved`, even when the stopped source was measured. An operator would chase the wrong fact. | M code: refuse `prepare_capacity_unproved` (or similar) when the seam is closed, and assert it. Keep `stopped_source_unproved` for a missing identifier. |
| F-14 | `tests/test_gateb_integration.py:1014–1017` | **The held boot-3 owner open is not byte-checked.** The test shows the owner opens the instance, holds `owner_disposition_fence_missing_or_stale`, and leaves scratch unmounted. It does not assert which owner records that held open wrote, or that none changed. The rest of the test checks stores carefully. | M test: snapshot owner publication files around the held open. Assert equality, or name the lawful setup/boot records (W04i) it writes. |
| A-5 | D4 r4 line 174 (W14a) | Unmapped text losses against r3:163: "Cross one field at a time", "fresh" before stopped source, the negative "Scratch outside OD-7; wrong/changed scope refuses" and "L4 reboot control where eligible". The live column "L1 prepared" became "—". That last change follows from A-2 but is not in the change map. The B-2 classifier test still crosses the fields (B-2 review row W14a–c), so behavior is unaffected. | D4 erratum: restore the discriminator and negative for the classifier row, and list every changed cell in the change map |
| A-6 | Producer contracts r5 §3, second paragraph | "the B-0b host reading positively measures every slot as unmapped". The measurement is `gateb_entry._scratch_unmapped` (`src/upms/gateb_entry.py:121–139`), new M code. It reuses the B-0b private helpers `_single_line`, `_below` and `_mounts`, and reads `sys/block/dm-*` rather than the host reader's `sys/dev/block`. The SC-1 report says this honestly; the contract text does not. | Wording erratum: "an M reader built from B-0b host-reader primitives (mapper directory, sysfs `dm/name`, mountinfo at or below the slot)" |
| N-1 | R13 r7, D4 r4, producer contracts r5 header | The author line changed from "GPT-6.2 Sol" to "Codex" and the status line was rewritten. Neither is in any change map. | Cosmetic. Optional. |
| N-2 | `src/upms/gateb_entry.py:136` | `_scratch_unmapped` matches the mount target by string. A symlinked configured mount root would make every row miss, which reads as false absence. The installed root is fixed, and the B-0b reader already treats a symlinked root as a topology error elsewhere, so this is a note for L1 topology qualification, not a defect. | L1 note |

## Part-by-part check

**Texts against the predecessors (diffed).**
- R13 r7 changes only the `policy_receipt` row and the header. Its four statements match the model:
  - supervisor-first publishes the receipt with the guard, before any taint (`_begin` PROJECT_POLICY, model:1921–1927);
  - owner-first raises the guard at `record_policy_incident` with readiness already withdrawn (model:2313–2325);
  - taints follow the S three-field witness while the guard holds (model:1063–1085);
  - guard clear publishes the receipt in the same step (model:1086–1091).
- D4 r4 changes only W14a and the header (A-5).
- Producer contracts r5 adds §3's restricted observation and the §4 PREPARE and POLICY payloads, folds N-1 into §5 FIRST, and extends the §5 DISPOSE/POLICY row. The change map lists all four. The code agrees with the text:
  - the PREPARE payload fields and their order are at `gateb_entry.py:342–352`;
  - the POLICY payload, with the incident key only when non-empty, is at `:33–41` and `:388–402`;
  - the incident is 32 random bytes in lowercase hex, drawn once per acquisition (`:376`);
  - collision refusal against the chain is in model:2331–2335, and against surviving owner receipts in the frozen adapter (`gateb_adapter.py:301–303`).

**B-2 change.**
- `_checked_namespace(..., disposition=True)` has exactly one caller path: `observe_disposition_inventory` → `_observe_inventory`. Its only caller is `_Entry._disposition_observed`. The other five callers pass nothing:
  - `gateb_nonce.py:121`;
  - `gateb_first_write.py:92`, `:151`;
  - `gateb_recovery.py:282`, `:290`.
- The two non-flag edits are inert for regular callers:
  - The `role == "live"` skip runs only when `live` is iterated. `_ROOTS` (`gateb_recovery.py:28`) has no `live`, so that happens only on the disposition path.
  - `_NON_COPY.get(role, {})` equals `_NON_COPY[role]` for every role in `_ROOTS`.
- The restricted check requires the pins to be exactly the three persistent roles. Each scratch slot must be exactly `(None, None, ())`.
- In the full run, the B-2 recovery and classifier modules pass unchanged. That is the regression check for the regular callers.

**M r2 items.**

| Item | Evidence | Status |
|---|---|---|
| F-1 nonce producer | `upgrade.py:557`: `secrets.token_bytes(32)` per role, once per command, closed over through plan and apply. Fixture `nonces=` supply removed. `test_E23_nonces_are_fresh_and_stable_through_apply` checks 12 calls of `(32,)`, 12 distinct values across two commands, and plan value = ledger value. Reuse refusal is shown in the model classifier (`SuppliedCuts`, :1043). The mutants: M1 (per-observe nonces) is killed by effect, `planned_effect_changed`. M2 (role-derived nonces) is killed by the call and distinctness oracles. | Closed |
| F-2 PREPARE attestation | Payload per r5 §4. The digest is pinned by an independent recomputation in the E23 test. Capacity is a labelled seam (`_prepare_capacity_supplied`, returns False). The stopped-source re-measurement is kept. Lock/session guard: see F-11. | Closed except F-11 (and A-1) |
| F-3 supervisor-first POLICY | `reconcile_gate_b` takes the owner-first observer when a manifest incident exists, and the supervisor-first observer on a sampled violation. It executes only `RECORD_POLICY_WITNESS`. The tests cover: clean sample (`settled`, stores equal); reused incident (`supervisor_policy_sample_unverified`, stores equal); a new incident on retry; wrong configured live (`target_allocation_unproved`); wrong affected set at the owner back-check; and the canonical digest in both orders, with no patching of `observe` or `attest`. M3, M6 and M7 are killed. The dispatch filter is F-10. | Closed except F-10 |
| F-4 PGDATA by effect | C01 (bypass samestat) is killed by effect: the CLI exits 0 and a `prepared` row is appended. | Closed |
| F-5 readiness-absent dispatch | X3 killed by the new dispatch test | Closed |
| F-6 owner-first oracle | The comment is rewritten. The test asserts guard raised and receipts `()` before S; the taint cut with receipt absent (owner-first) or present (supervisor-first); and the trace order. | Closed |
| F-7 report wording | The r2 report states the filesystem shim, generation 123 and the r1 supplied nonces | Closed |
| F-8 N02 wording | In the r2 report; I reproduced it (below) | Closed |
| F-9 launcher-only reporting | Stated in the report only. `tests/fixture_host.py` is unchanged. This was optional. | Closed (optional) |
| A-1 capacity | Not done, by instruction (Q-1 pending) | Open, as briefed |

**SC-1 code.**
- `_bind(disposition_only=True)` pins only the persistent roles when `_scratch_unmapped` holds. Otherwise it keeps the full six-role path, which holds on mapped or unmounted scratch (`target_allocation_unproved`).
- `_disposition_observed` measures in this order: configured live, unmapped scratch, then the scan, then unmapped scratch again. The adapter's validation calls the same observer again.
- Only `PROJECT_OWNER_DISPOSITION` executes.
- Missing owner current rows still refuse `recovery_copy_allocation_unavailable` (`gateb_entry.py:213–214`). That is correct under the owner's reading: a missing record is a record defect, not a missing allocation.
- The model gives the restricted observation no authority beyond the projection. `host_restart` (model:2261–2265) produces exactly the `(None, None, ())` shape.

## Evidence

All runs used `nice -n 19 python -m tests` with the committed fixture binding, PYTHONPATH=src, and the repository env. Load average was 3–5 on 32 cores.

| Run | Result |
|---|---|
| Candidate, W: `tests.test_gateb_integration tests.test_gateb_upgrade tests.test_gateb_recovery tests.test_fixture_host tests.test_gateb_b2_classifiers tests.test_gateb_routing` | **133 passed, OK, exit 0**, 1174.2 s (wall 19 m 35 s) |
| Mutants, 18 runs in scratch copies (table below) | 14 killed, 4 survived (the N02 pair, M4, M5) |

Sentinel: the launcher prints the fixture `violations` file and exits 1 when one exists. The candidate run printed no violation entries and exited 0: **zero real-host probes**. No mutant log contained a violation entry. No `/tmp/upmspg*` remained after the runs.

## Mutants

Each mutant is one exact replacement (asserted unique) in a fresh copy of `src`, `tests`, `ops-draft` and `tools` under `$TMPDIR`, removed after its run.

| ID | Guard changed | Oracle | Result |
|---|---|---|---|
| R1 | B-2 restricted check accepts a mapped scratch slot (drop `slot.mapping is None`) | `test_SC1_restricted_observation_requires_exact_pins_and_unmapped_slots` | K (mapping=1 subtest, 2.2 s) |
| R2 | B-2 restricted check accepts extra (scratch) pins (`==` → `<=`) | same | K (full-pin refusal, 2.0 s) |
| R3 | Another caller (first-write observer) uses the restricted check | whole `tests.test_gateb_upgrade` | K (FW01 and E23 tests fail, 61.6 s). Note: the kill is by breakage, because every regular caller holds full pins, so the restricted check refuses there. That is the intended property. |
| R4 | Live-root scan skips every name, including reserved copy names | `test_SC1_instance_scan_keeps_copy_and_blocks_other_effects` | K |
| E1 | `_scratch_unmapped` treats unreadable inputs as absent | `test_SC1_each_mapping_reader_source_can_independently_prevent_projection` | K (unmeasurable and sysfs-loop subtests) |
| E2 | Drop the post-scan absence recheck | `test_SC1_rechecks_unmapping_during_observation_and_before_append` | K |
| E3 | Restricted observer omits the configured-live check | `test_SC1_restricted_observation_requires_configured_live` | K |
| X3 | Readiness-absent branch executes any plan (reproduction) | `test_B72_readiness_absent_dispatch_refuses_non_disposition_plan` | K |
| N02 | First-write: drop `head.attempt == 1` (Codex survivor) | `FirstWrite.test_FW01_second_attempt_after_never_started_release_is_unknown` | S |
| N02c | First-write: drop `history.phases == (head,)` (Codex survivor) | same | S |
| M1 | Nonces drawn per observe call | `test_E23_nonces_are_fresh_and_stable_through_apply` | K by effect (`planned_effect_changed`) |
| M2 | Nonces derived from role names | same | K (call and distinctness oracles) |
| M3 | Supervisor incident drawn per observe call | `test_W24_policy_clean_and_reused_incident_refuse_new_witness` | K by effect (`stale_step`) |
| M4 | Policy branch executes any plan | both W04h, W24 clean/reuse, whole upgrade module (47 tests, 201.6 s) | **S** (F-10) |
| M5 | PREPARE attestation lock/session check disabled | both E23 integration tests and whole upgrade module (46 tests, 211.7 s) | **S** (F-11) |
| M6 | Supervisor-first affected set from `policy_uncertain` | `test_W04h_RB02_supervisor_first_…` | K (digest differs) |
| M7 | Owner-first incident routed to the supervisor-first observer | `test_W04h_RB02_owner_first_…` | K (`supervisor_policy_sample_unverified`) |
| C01 | Configured PGDATA samestat bypassed (reproduction) | `test_E23_qualified_preflight_missing_and_PGDATA_pin` | K by effect (exit 0, `prepared` row appended) |

**Codex's two survivors (N02, N02c).** Both are reproduced and both are equivalent in the pairwise sense:
- Each guard covers the other on the only trajectory that reaches either one.
- Removing both (N02b) was killed in the prior review.
- No single-guard test can kill either without first removing the other.

This is acceptable as reported. No repair.

Of Codex's claimed kills I reproduced 10 directly or by an equivalent single change: SC08/R2, SC09/R1, SC04/E1, SC07/E2, SC13/E3, SC12-like/R4, X3, C01, M01-like/M2 and M05-like/M6. I added 6 of my own: R3, M1, M3, M4, M5 and M7.

## Required repairs, ready for a brief

Numbering continues the prior review's. A-1 stays deferred on Q-1.

- **F-10 (M test).** Add a policy-branch dispatch test in `tests/test_gateb_upgrade.py`:
  - Make the policy branch fire, either with a manifest incident or a sampled violation.
  - Patch `SupervisorAdapter.reconcile_one` to return a CONTINUE plan whose operation is not `RECORD_POLICY_WITNESS` (for example `PROJECT_OWNER_DISPOSITION`).
  - Assert `execute` is not called and the stores are byte-equal. It must kill M4 (`upgrade.py:506–508` reduced to `if result.plan is not None:`).
- **F-11 (M test).** Add a unit test for `_Entry._prepare_attestation`, with capacity supplied. Obtain the wrapped `attest`, then:
  - call it with a different acquisition object;
  - call it with a state whose `descriptor_session` differs from the attested session.

  Assert `stale_producer_evidence` both times. It must kill M5 (`gateb_entry.py:338`).
- **F-12 (M code and test).** When `_prepare_capacity_supplied()` is false, refuse with a distinct reason (proposal: `prepare_capacity_unproved`) instead of letting `current_proof_required` be renamed `stopped_source_unproved`. Keep `stopped_source_unproved` for a missing or changed identifier. Update `tests/test_gateb_integration.py:538` to assert the new reason. Report the seam's reason in the M report.
- **F-13 (M evidence, Major).** In the M report r3, add a per-subrow ledger for W04a–e, W04f, W04h and W04j (each cut: kill before file sync, after file sync, after rename, after parent sync, the unlink cuts and the sync fault), for the W12 early pairs, W14b/c (fields crossed one at a time), W16.1–13 and W18.1–12. Give each one of:
  - (a) the test and selector that covers it at M enrolled;
  - (b) the B-1/B-2 classifier test plus the D4 r4 row that allows it outside M;
  - (c) "held", with a holder that D4 r4 actually names.

  Run every subrow that D4 r4 allocates to M and that the fixture can express. That includes W18.8 and W18.9/10: vary the generation shim at `tests/test_gateb_integration.py:163` per role and per recreation. Any subrow that cannot run at M needs a D4 r5 amendment with its reason. Do not hold it only in the report.
- **F-14 (M test).** In `DispositionHost.test_SC1_boot3_…`, snapshot the owner publication files around the held boot-3 `open` (`tests/test_gateb_integration.py:1014`). Assert them unchanged, or name the lawful W04i records it writes.
- **A-5 (D4 r5 erratum, W14a).** Restore "Cross one field at a time", "fresh stopped source" and the negative "Scratch outside OD-7; wrong/changed scope refuses" at classifier scope. List every changed cell of W14a in the change map, including live "L1 prepared" → "—" and the successor-cell change.
- **A-6 (producer contracts r6 erratum, §3).** Replace "the B-0b host reading positively measures" with a description of the actual reader: M code reusing B-0b host-reader primitives over the mapper directory, sysfs `dm/name` under `sys/block/dm-*`, and mountinfo rows at or below each slot. Keep the rest of §3 unchanged.
- **S-1 (successor list, before L4; no M or L1 dependency).** Record in candidate 14 §7, item 8's prerequisites, two items:
  - (i) an R13/producer-contracts amendment naming the owner tool's read of authority, journal and stage marker under its exclusive acquisition, which feeds `model.Container` in `snapshot` (`ops-draft/upms-luks.sh:1420`, `:1449`);
  - (ii) the owner-tool revision implementing it, with a test that model DISPOSE plans from the owner's own view.

  Check the same fields for the owner's `_released` use at L6b. The every-copy/key producer stays held under §B9.1/§B4.4 and OD-2.

**M exit after these.**
1. Q-1, then A-1 (capacity), with F-2's capacity part.
2. F-10 to F-14, A-5 and A-6.
3. A rerun of the integration module and the targeted selectors.
4. A delta review.

## Required statements

- **Material findings.** As listed above: F-10 to F-14, A-5, A-6, N-1, N-2 and the S-1 successor gap. No sub-agents or external tools were launched. The mutation runner was my own script under `$TMPDIR`.
- **Realized results or gate evidence.** Yes. I ran and reviewed fixture test results and mutant results that are M and SC-1 gate evidence.
  - Null envelope, examined: the five candidate files; the three text diffs against their predecessors; the model lines cited; the owner-tool snapshot and disposition producer; the D4 r4 rows W04, W14, W16 and W18; the candidate 14 M, E and L1 rows; the 18 mutants; and the six-module candidate run.
  - Not examined: the full suite and the protocol suite (hashes match); `tests.test_gateb_classifiers` and the owner-tool suite (frozen); real-host behavior; capacity (A-1); L4's genuine DISPOSE; the owner tool's `_released` consumer, which I flagged but did not run; and a line-by-line audit of the 278-line integration test diff beyond the tests named here.
  - Materiality basis: candidate 14's M row and the brief's five questions.
- **More than one variant.** Yes: 18 single-change source mutants (one replacement each), selected to cover each new guard the brief names, Codex's two survivors and two reproductions of prior-round mutants. No analysis variant, data or held-out set is involved. No result was selected after seeing outcomes. Every mutant run is reported above.
