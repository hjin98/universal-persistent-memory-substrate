# UPMS Gate B stage B-1 (supervisor adapter): Claude cross-family review

18 December 2026 · Reviewer: Claude (Anthropic, Opus 5.5, AI) · Implementer: GPT-6.2 Sol (OpenAI) · SSDP 7.2.1
Worktree `R/.dev/wt16m` at HEAD `440f0f9`. `R` = repository root. Read-only review; nothing in the worktree was edited, staged or committed.

**Bound inputs (verified by sha256)**

| File | SHA-256 |
|---|---|
| `R/src/upms/gateb_adapter.py` (untracked) | `3aa018c62b105692f37d43c738322c3ad4b92a020d0b722af4030f798ca183f1` |
| `R/src/upms/gateb_ledger.py` (untracked) | `3358bc989661bea99b8bbbc390bc8c071e05128a0d5706e4d3f143e698eef386` |
| `R/src/upms/gateb_owner_records.py` (untracked) | `c3215e721076dc571a6425a1a788b503f3b2d57bd82e56586d18f8cc195e6834` |
| `R/src/upms/gateb_protocol.py` (round 11i) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` (starts `7b1cad41`, as required) |
| `R/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` (starts `5f05ed5e`, as required) |
| `R/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` (starts `0d94b10d`) |

The three source hashes match Sol's report. The test files were not hash-checked against the report; they were run as found.

---

## 1. SERIOUS CHALLENGE judgments (Sol's two possible SCs)

### SC-1 · Unproved readiness blocks the supervisor-first policy witness → **(b) a local D4 fix within current authority**

**What the authority says.**
- 0.42 §B3.3 (`R/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md`, line 168): a violation the supervisor samples itself "is durably recorded in its ledger before any other action". The same text accepts that a crash between sample and record loses the observation, and makes that a §B9 item 2 qualification obligation.
- 0.42 §B7.2 (line 244): "Without readiness the supervisor may still write the §B3.3 safety record".
- B-0c D1 r3 (line 220) and D2 r2 (row 66) both say the four-field witness is appended "before loss/restore, enrollment and readiness" checks.
- B-0c R13 r3 ("One lock helper") says the readiness `unproved` observation "holds at the producer and is never passed to the model as `None`".
- Model 11i `_reconcile` (`gateb_protocol.py:1662–1671`): the `policy_sample` branch reads no readiness and runs before `_loss_or_restore`.

The conflict sits **inside the reviewed B-0c package**: D1/D2 against R13. It does not reach the model or any owner decision. 0.42 already settles the direction: the safety record is written without readiness.

**Reproduction.** In `test_W23_W24a_policy_violation_and_unproved_readiness`, a marker that fails verification gives `readiness_unproved` and leaves the ledger unchanged. My probe (`PROBE2`) shows that the 11i witness step is byte-identical whether readiness is `None` or a proved tuple, so readiness does not enter the planned append.

**The hold is wider than readiness.** `_snapshot` (`gateb_adapter.py:206–263`) runs every parser, topology and storage hold before the sample at lines 257–261. Probes `PROBE5` and `PROBE6` confirmed these cases:
- an owner publication journal in flight: `held: owner publication unresolved`;
- persistent topology: `persistent_allocation_not_ready`;
- a generation serial ahead of its bodies: `generation_history_missing`, raised by the parser at `gateb_owner_records.py:62`. On the same facts, 11i would first plan `record_policy_witness`.

The same applies to:
- a receipt without its row (`projected_policy_witness_missing`, raised by the parser at `gateb_owner_records.py:95–107`);
- descriptor-session loss;
- authority, journal or marker decode errors.

Some of these preconditions are genuinely needed. The affected set (`_policy_affected`) needs a trustworthy manifest, and an owner publication in flight makes the manifest untrustworthy. Others are not needed.

**Safety consequence of the current hold.**
- Serving stays denied while the hold persists. `ordinary` returns not-admitted, and the unclean sample denies independently.
- The violation is **not durably recorded**. If it is transient and the blocking condition clears, a later clean sample with proved readiness can admit service. The affected generations then carry no supervisor witness or taint for that violation.
- This is the same consequence class 0.42 already accepts for a crash between sample and record (§B9 item 2). It is not a false admission at the time of the sample.
- The owner's own sampling and operating statement (OD-2) remain the continuity basis.

**Disposition.** This is not (c): it needs no model round and no owner decision. It is not (a) either, because B-1 deviates from D1 r3 and D2 r2 as written.

**Route.** Revise B-0c R13 to r4, with a matching D1/D2 note (Sol writes; Claude delta-reviews). The revision should:
- allow the supervisor-first `record_policy_witness` branch alone to be planned from a snapshot whose readiness observation is `unproved`;
- list the minimal preconditions for that witness: shared S lifecycle; a decodable ledger document with a valid policy chain; an owner manifest trustworthy for `_policy_affected` (no journal in flight); a current producer proof;
- state that every other step and admission from that snapshot holds `readiness_unproved`;
- let parser holds that duplicate a model loss reason (generation serial count, receipt-without-row) reach the model rather than pre-empt the sample.

B-1 then implements this. **This does not block B-1's PASS.** It must be dispositioned before M's composed W24a and before E.b.

### SC-2 · Broken migration chain with an intact policy chain → **(a) not a defect**

**What happens.**
- 11i plans `record_policy_witness` from the `policy_sample` branch whenever the policy chain is valid (`gateb_protocol.py:1665–1671`), even if the migration chain is broken.
- The store refuses to decode the document (`gateb_ledger.py:68`, `_chain(..., "ledger_missing_or_chain_broken")`), so the witness is never published.
- Reproduced by `test_W24a_catalogues_policy_witness_before_history_conflict`: the document is unchanged and the hold is `ledger_missing_or_chain_broken`.

**Why this is lawful and safe.**
- 0.42 §B6.2 requires one whole-document compare-and-append against both expected tails, and says the two chains are never stored apart. R13 r3 requires both chains to validate. Republishing known-corrupt chain bytes would mean re-signing evidence the store has detected as broken.
- `ledger_missing_or_chain_broken` is an **evidence-loss hold** (`EVIDENCE_LOSS_HOLDS`, `R/tests/test_gateb_protocol.py:956`). Under 11i it has no in-model exit; §B6.1 says it needs supervised resolution.
- Serving and every supervisor effect are therefore permanently denied inside Gate B. The lost supervisor sample cannot lead to an in-Gate-B admission.
- The owner-first path is unaffected. 11i holds the owner three-field witness behind `_loss_or_restore` too.

**Note-level follow-up** (no SC). In the B-1 disposition and the successor's supervised-resolution obligations, record that a supervisor-sampled violation may be unrecorded while this hold stands. Any future resolution transition must then treat every live generation as policy-uncertain and resample.

---

## 2. Verdict

**PASS with repairs.**

No Blocker. The implementation conforms to R13's API, store, write-order, write-ahead and gate contracts in every case I traced.

The repairs are:
- one Major gap in exit evidence: a load-bearing guard has no test;
- several Minor test and evidence gaps;
- SC-1, routed to B-0c R13 r4 as above.

---

## 3. Findings

### Blocker
None.

### Major

**MJ-1 · The only guard against executing a forged or altered plan has no test (W02).**
- **Where:** `gateb_adapter.py:335`, `require(current == step, "planned_effect_changed")`.
- **Why it matters:** `model.apply` validates state, actor, lock, session and recorded proofs, but returns `step.after` unchanged (`gateb_protocol.py:548–549`). Only this re-plan comparison stops a `Planned` whose `step.after` was altered after planning.
- **Evidence:** Mutant R10 deletes the line, and the full adapter and ledger suites still pass. My probe then forged `step.after` with an `enrolled` row of identity `forged-identity`.
  - Unmutated code refuses with `planned_effect_changed`.
  - In the R10 mutant, `execute` publishes the forged row to the ledger document.
- **Gap:** The existing `test_W02_mutated_plan_operation_and_pre_apply_actor_refuse` (`R/tests/test_gateb_adapter.py:593–602`) mutates only actor and session. D4 r3 W02 requires that "altered State … forged/swapped proof, altered role/generation/incident or missing receipt after planning each prevents unauthorized effect".
- **Fix:** Add adapter tests that mutate, one at a time, `step.after`, `step.recorded_proofs`, `step.selection_proofs`, `step.role`, `Planned.generation` and `Planned.preflight`. Also add a receipt removed after planning. Each test asserts a refusal with the ledger document, the projections and the `.lease` file all unchanged.

### Minor

**MN-1 · Gates at the `execute` and `validate` boundary have no tests.**
- **Where:** `gateb_adapter.py:345` (`_transaction_gate` in `execute`) and `gateb_adapter.py:318` (`_operation_gate` in `_validate`).
- **Evidence:** Mutants R03 and R04 survive. `PROBE3` shows that both refuse correctly today (`protected_transaction_held_by_b0d`) when a caller relabels `Planned.target.transaction` or `step.operation`.
- **Related coverage gap:** Of the gated automatic operations, only `publish_retirement_request` and `remove_acknowledged_request` are tested at the operation gate (supplied states through `_reconcile`, `R/tests/test_gateb_adapter.py:449–465`). `remove_partial_nonce_temporary` and the gated owner operations have no adapter test.
- **Fix:** Add `execute` and `validate` tests for relabelled gated transactions and operations, and a supplied-state `_reconcile` refusal for `remove_partial_nonce_temporary`.

**MN-2 · Pre-effect re-confirmation of durability has no test.**
- **Where:** `gateb_adapter.py:355` (`store.confirm_durable`) and `:360` (`projections.confirm`).
- **Evidence:** Mutants R12 and R13 survive.
- **Why it matters:** These guards fsync a rename or unlink left visible by a killed predecessor before its parent sync, before a dependent effect on another store. That is the W04 "applicable retry" leg. Only the intent case (`confirm_intent`) is tested, by `test_I01_next_run_resyncs_visible_intent_before_every_append`.
- **Fix:** Add the same fsync-observation pattern for the ledger file and parent, and for the journal and marker, before a dependent projection or append.

**MN-3 · Readback comparisons have no tests.**
- **Where:** `gateb_adapter.py:381–382` (snapshot after the effect) and `gateb_ledger.py:197` (per-document readback).
- **Evidence:** Mutants R18 and R19 survive.
- **Fix:** Patch `Document.read`, or the producer, to return different bytes after publication, and assert `readback_*_differs` or `supervisor_effect_readback_differs`.

**MN-4 · Projection directories are checked by inode only.**
- **Where:** `gateb_adapter.py:186–188` compares `st_ino` of the authority and marker parents against `Directory.inode`. It does not compare the device or the session pin.
- **Evidence:** Mutant R20, which removes the custody comparison entirely, survives. This happens because the fixture patches `_different_filesystems` and nothing else exercises the comparison.
- **Fix:** Compare each projection parent with `os.path.samestat` against the descriptor-session pin for `custody` and `stage`, and add a negative test.

**MN-5 · The scratch-mapping filesystem identity guard has no test.**
- **Where:** `gateb_owner_records.py:67`.
- **Why it matters:** 11i `_role_ready` does not compare a scratch directory's filesystem with the generation's filesystem, so this parser check is the only supervisor-side guard. The readiness verifier covers it independently.
- **Evidence:** Mutant R16 survives.
- **Fix:** Add a negative test with a mapped directory whose filesystem UUID differs from the manifest generation.

**MN-6 · The D1 r3 operation-inventory check is missing.**
- **Where:** D1 r3 line 212 assigns "B-1 checks the explicit, reconciliation and owner inventories independently, including aliases and specialized producers". No test enumerates `gateb_protocol.Operation` against the adapter's gated, supervisor-executable and owner-handoff sets.
- **My manual check:** It found the sets consistent with 0.42 §B3.2 requirement 4 and R12. The gated set is READER, REMOVE_PATHS, REQUEST, CLOSE, ADOPT, `remove_partial_nonce_temporary`, request publication and removal, and close and completion. `rename_nonce`, the Gate C exchange and RETIRE_IMAGE (custody, not scratch) are correctly not gated.
- **Fix:** Add an inventory test that fails when the model gains an unclassified operation.

**MN-7 · Some evidence is labelled more strongly than it is.**
- **Model-only tests.** These tests call only the model (`p.*` or `cases.*`) and pass with every B-1 module deleted:
  - `test_W05_W06_W12_prepared_model_entry_prefixes`;
  - `test_W07_P08_release_proof_at_every_cleanup_and_ordinary_cut`;
  - `test_P05_P07_written_intent_current_proofs_and_named_apply_refusals`;
  - everything in `R/tests/test_gateb_classifiers.py`, including the substitution sweep, which re-runs 11i's own sweep.

  Under R14 and D4 they earn model-level classifier credit only. They are not evidence about the adapter's store-to-State translation.
- **W12 loop.** `test_W12_allocated_entry_branches_share_model_fences` repeats one identical model check under 29 entry labels.
- **RB01 assertion.** In `test_RB01_reloading_earlier_whole_versions_preserves_actual_model_outcomes`, the assertion at `R/tests/test_gateb_ledger.py:322` is tautological once line 321 holds. Its real credit is store round-trip fidelity.
- **Fix:** Relabel these in the report. Where cheap, route supplied states through files with `write_chains` and `write_peers` (as `prepared_classifier` already does) and call `ordinary` and `reconcile_one`, especially for RELEASE (W07, P08) and the selection intents (P05, P07).

**MN-8 · The exception controls are mostly refusals.**
- **Where:** `test_G02_allowed_owner_exception_controls_are_handoffs` (`R/tests/test_gateb_adapter.py:467–486`).
- Restart accounting is a real positive control: an owner-step handoff with the switch closed, on a supplied state.
- §B0.5 withdrawal and §B7.5 never-enrolled teardown are shown only as `independent_owner_action_required` refusals. Their positive controls live in B-0b.
- **Fix:** Acceptable for an adapter that executes no owner effects, but the report should say so explicitly and cite the B-0b test names.

**MN-9 · Killed writers leave temporaries in custody and stage.**
- **Where:** `gateb_ledger.py:177–193`. A SIGKILL before rename leaves `.authority.<hex>`, `.journal.<hex>` (in custody) or `.marker.<hex>` (in stage). Nothing removes them.
- **Why it matters:** R13 recovery-copy discovery holds on an unclassifiable candidate at the producer, so a stray temporary could hold B-2's inventory permanently.
- **Fix:** Define the S temporary-name grammar in the B-2 interface as ignorable, or have the adapter sweep its own stale temporaries under the lease. That is not a protected effect, because custody and stage are persistent allocations, not scratch.

### Note

- **N-1 · Policy witness blocked during an open owner incident.** With an owner-first incident open, a sampler that keeps naming a supervisor incident makes `_snapshot` raise `supervisor_policy_sample_unverified` (`gateb_adapter.py:257–260`, `PROBE1`). The three-field owner witness waits until the producer stops naming an incident. This matches D1 r3 row 218's refusal rule and is fail-closed. The producer contract (B-5 or M) should state that the sampler names an incident only when no owner incident or pending supervisor witness is outstanding, and keeps the incident identity stable within one acquisition. `execute` re-samples at each snapshot (`gateb_adapter.py:346, 352, 361`), so a fresh identity per call makes the witness unexecutable.
- **N-2 · Redundant guards.** Mutants R06 (`gateb_adapter.py:372`, exact intent at append) and R15 (`:368–370`, single-append shape) survive. Each is defence in depth that duplicates a model guarantee. R08 (the first journal check removed) is equivalent under the shared lifecycle lock. No action is required.
- **N-3 · Owner-step gate.** Mutant R14 (`gateb_adapter.py:131–136`) survives. It only affects which owner step the adapter reports as a handoff, never an S effect.
- **N-4 · Transaction label on explicit plans.** For explicit plans, `execute` does not re-check that `target.transaction` is `IN_PROCESS`. `PROBE3` shows that a plan relabelled `WITHDRAW_READINESS` still executes its lawful ENROLL. Only the label is wrong; no unauthorized effect results.
- **N-5 · Ledger lease.** The ledger writer lease is the revision 7 `.lease` scope on a new path, `<ledger>.lease` (`gateb_ledger.py:233–240`). It serializes every S writer, and O excludes S through the exclusive lifecycle lock. R13 and D6 r2 require the acquisition order relative to endpoint `.cutover` and `.lease` to be reviewed on the composed call graph at M.
- **N-6 · Projection documents and the lease.** `Projections.publish` and `confirm` run inside `serialize()`, but their own `Document.check` does not re-check the lease. Only `compare_and_append` does. This is defence in depth only.

---

## 4. Conformance summary

| Obligation | Result |
|---|---|
| Adapter is the only S caller of `begin`/`reconcile`/`may_serve`/`apply` | Yes. A grep of `R/src` and `R/ops-draft` finds the only S calls in `gateb_adapter.py:271, 272, 286, 292, 324, 331`. Not wired into any existing entry. |
| R13 frozen API (`ordinary`, `plan`, `reconcile_one`, `validate`, `custody_view`) | Present, with the R13 signatures. `execute` is the effect executor. `validate` checks gate, switch, actor, session, descriptor, both tails (through `step.before` equality) and current proofs through `apply` and the re-plan. |
| One document with both chains and both expected tails; compare-and-append against both tails under the lifecycle lock and the lease through `gateb_lock` | Yes (`gateb_ledger.py:41–69, 232–267`). Exact four-key canonical envelope; both chains validated; lease target checked. |
| Write order: file sync, rename, parent sync, readback | Yes (`gateb_ledger.py:164–197`). The unlink path is unlink, parent sync, readback. |
| Policy-witness writer | Yes (`execute` with `policy=True`). Both origins tested; exempt from the switch (`gateb_adapter.py:298, 319`). |
| Owner-record parsers per the R13 formats, holding on the publication journal | Yes. `check_owner_publication` runs before and after the reads. Revision 8 required; serial grammar is canonical; receipts, dispositions, requests and intents are bound. See MN-5 and SC-1. |
| First enrollment, prepared and later projections | Yes: real-file path through `settle_prepared` and the next nonce step. |
| R9 proof checks; plan invalidation after reacquisition | Yes: lifecycle session, descriptor session, preflight, the earlier-attempt filter (matching 0.42's attempt-bound list) and the full re-plan comparison (MJ-1). |
| Adapter side of R12: outer switch, inner gate before the first effect, the three exceptions | Yes. See MN-1 and MN-8 for coverage. The gate precedes the lease file and every write; the G02 test asserts no `ledger.json.lease` is created. |
| Write-ahead | Yes. `confirm_intent` syncs the authority file and parent before the append. The append must equal the surviving intent exactly. A lone ledger rollback replays the same record. A lost intent with a surviving append holds. |

No false admission, no effect before the gate, no lost-update window and no torn publication was found. Stale plan use is prevented (MJ-1 concerns the test, not the code).

---

## 5. Exit-evidence table (candidate 14 B-1 row, against the D4 r3 allocation)

| Item | Status | Basis |
|---|---|---|
| Competing appends against both expected tails | **Covered** | `test_W03a_W03c_competing_writers_*` and `test_W03a_competing_same_tail_*` use real threads and the lease. Mutants R01, R02 and S-compare-tails killed. |
| Whole-document publication | **Covered** | `test_W04a_W24_policy_rename_keeps_ledger_and_both_tails`; codec and envelope tests. |
| Every modeled peer and trace case of lone rollback | **Covered (classifier); weak in one spot** | RB01 and RB02: a sweep over principal prefixes plus capture, write, unknown, receipt, completion, disposition, rescission, nonce and replacement peers, matching 0.42 §B6.2's producer obligations. The RB01 classification assertion is tautological (MN-7). |
| Crash on each side of each durable append | **Covered** for the publishers; **weak** for the adapter's retry re-confirmation | 33 ledger append kinds and both policy forms, each at 4 cuts, with SIGKILL. Projections kill and fault tests cover all four documents. Adapter re-confirmation of the ledger, journal and marker is untested (MN-2). |
| W02 in fixtures | **Weakly covered** | Actor, session, reacquisition, descriptor, producer freshness, identity change, proof withdrawal and conflict, preflight and clean sample are covered. Forged after-state, altered recorded proofs, role, generation or incident, and a missing receipt after planning are missing (MJ-1). RELEASE withheld after plan is model-only. |
| W03a/b/c in fixtures | **Covered** | Store and owner-wire fixtures. |
| W08 in fixtures | **Covered (model classifier + store fidelity)** | The `test_gateb_classifiers` catalogue and the RB01 store round trip. |
| W13 in fixtures | **Covered (model classifier only)** | `test_W08_W13_*`. Exercises no B-1 code (MN-7). |
| W04 for the ledger, authority, journal and stage-marker publishers | **Covered** | `test_W04a_*`, `test_W04bcd_*` and the returned sync faults. |
| W12 at model level | **Covered (model level)** | One model check, repeated under 29 entry labels (MN-7). |
| Positive proof reproduction held under R14 | **Correctly held** | Not claimed. |
| R9: conflicting same-scope digests hold in either order | **Covered** | Adapter `execute` and `plan` (FIRST), plus the model conflict sweep over every check except POLICY. |
| R9: single matching digest with the wrong recorded scope refuses | **Covered (classifier)** | `test_P01_P09_*`: `recorded_proof_scope_mismatch` for REMOVE and RELEASE, model level. |
| R9: earlier attempt's digest relabelled with the current scope refuses | **Covered (classifier)** | `test_P02_*` calls `_discard_earlier_attempt_proofs` and `begin` directly, not through `plan` or `execute`. Mutant R17 killed. |
| R9: withdrawal or conflict after planning invalidates at supervisor effects | **Covered** | Real-file `execute` for ENROLL (FIRST) and for the ABANDON intent after its durable confirmation (`test_P03_after_intent_sync_*`). |
| R9: substituted digest refuses at every recorded-proof use | **Weakly covered** | Adapter level: FIRST, PREPARE preflight, ABANDON. Every other use is the model's own sweep re-run (MN-7). |
| R9: non-reproducible proof after a settled release holds ordinary entry | **Covered (model classifier)** | `may_serve` false and `release_revalidation_required` (`test_W07_P08_*`, `test_W10b_*`). Not through `ordinary` (MN-7). |
| R9: model's operation-specific reasons asserted | **Covered** | Reasons asserted include `phase_intent_revalidation_required`, `selection_revalidation_required`, `image_revalidation_required`, `release_revalidation_required`, `recorded_proof_scope_mismatch` and `de_enrollment_proof_required`. |
| Write-ahead: authority file and parent sync before the START or selection append | **Covered** | Ordering of the `authority-after-parent-sync` and `phase-intent-confirmed-durable` events before `ledger-before-file-sync`; fsync-fault re-sync (`test_I01_*`). Mutants R05 and S-intent-resync killed. |
| Write-ahead: exact intent completion after a lone ledger rollback | **Covered** | `test_I01_I02_*` (adapter, real files); `test_I02_each_exact_intent_*` (START and all three selections). |
| Write-ahead: surviving append with a lost intent | **Covered** | `phase_intent_missing_after_append` at the adapter and model level. |
| Gate exit: every gated adapter operation refuses before its first effect | **Weakly covered** | The entry gate is covered for 6 transactions × `ordinary`/`reconcile_one`/`plan`, with the snapshot patched to fail, and for 5 gated actions, with no ledger change and no lease file. Two gated automatic operations are covered by supplied state. Gates at the `execute` and `validate` boundary and `remove_partial_nonce_temporary` are untested (MN-1). |
| Gate exit: the three §B3.2 exceptions as positive controls | **Weakly covered** | Restart accounting is a positive handoff with the switch closed (supplied state). The other two are refusals at the adapter; positive controls in B-0b (MN-8). |

**No over-claimed credit**, other than the labelling issue in MN-7. Supplied inputs are presented as classifier credit, consistent with R14.

---

## 6. Test results

Command, run from the worktree with `TMPDIR` in the sandbox:
`PATH="$PWD/../env/bin:$PATH" PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_adapter tests.test_gateb_classifiers tests.test_gateb_ledger tests.test_gateb_lock tests.test_gateb_host`

Result: **Ran 108 tests in 26.616 s, OK** (exit 0). This matches Sol's 108 tests. The protocol suite and the owner module were not run. No `/tmp/upmspg*` was created.

---

## 7. Mutant table

Each mutant changes one guard in a scratch copy under `$TMPDIR`, never in the worktree. Each runs `tests.test_gateb_adapter tests.test_gateb_ledger`; the classifier module touches no B-1 code, and the lock and host modules are unchanged by B-1.

| ID | Guard changed | Result | Assessment |
|---|---|---|---|
| R01 | Tail compare checks the ledger tail only | Killed | — |
| R02 | Tail compare checks the policy tail only | Killed | — |
| R03 | `_transaction_gate` removed from `execute` | **Survived** | MN-1 |
| R04 | `_operation_gate` removed from `_validate` | **Survived** | MN-1. R10 still catches a forged operation. |
| R05 | `confirm_intent` (write-ahead re-sync) removed | Killed | — |
| R06 | Exact-intent check at the append removed | **Survived** | N-2, duplicates the model |
| R07 | Rename before file fsync | Killed | — |
| R08 | First owner-journal check removed | **Survived** | N-2, equivalent under the shared lock |
| R09 | Both owner-journal checks removed | Killed | First run had a patch-count error; re-run |
| R10 | `planned_effect_changed` removed | **Survived** | **MJ-1**. The probe publishes a forged enrollment row. |
| R11 | `ordinary` uses reconcile PROCEED instead of `may_serve` | Killed | — |
| R12 | Pre-effect ledger `confirm_durable` removed | **Survived** | MN-2 |
| R13 | Pre-effect projection `confirm` removed | **Survived** | MN-2 |
| R14 | Owner open/successor gate clause disabled | **Survived** | N-3 |
| R15 | Single-append-shape check removed | **Survived** | N-2 |
| R16 | Scratch-mapping filesystem identity check removed | **Survived** | MN-5 |
| R17 | Earlier-attempt filter drops SELECTED rows | Killed | — |
| R18 | Post-effect snapshot readback not compared | **Survived** | MN-3 |
| R19 | Per-document readback removed | **Survived** | MN-3 |
| R20 | Projection-parent inode check disabled | **Survived** | MN-4 |
| R21 | READER removed from the gated actions | Killed | — |
| R22 | Publisher stale-bytes compare removed | Killed | — |
| R23 | Policy witness no longer exempt from the switch | Killed | — |
| S-compare-tails | (Sol) tail compare removed | Killed | Spot check agrees. First run invalid (indentation); re-run. |
| S-intent-resync | (Sol) intent re-sync removed | Killed | Spot check agrees |
| S-unproved-readiness | (Sol) `unproved` treated as absent | Killed | Spot check agrees |
| S-separate-filesystem | (Sol) external-filesystem check removed | Killed | Spot check agrees. First run invalid (indentation); re-run. |

**Totals.** Of 23 reviewer mutants, 11 were killed and 12 survived. One survivor is Major (R10). Six are Minor, all test gaps on correct code (R03, R04, R12, R13, R16, R18, R19 and R20, grouped as MN-1 to MN-5). The rest are redundant or equivalent (R06, R08, R14, R15). All 4 spot checks of Sol's mutants were killed, consistent with the report. My re-creations are interpretations of Sol's labels; Sol's exact patches were not available.

---

## 8. Scope and limits

**Examined.**
- The three new modules, line by line.
- The three new test modules.
- `gateb_lock.py` (B-0b) where B-1 calls it.
- The owner publisher and journal locations in `R/ops-draft/upms-luks.sh` (read only, not reviewed).
- Candidate 14 §1–§5, the B-1 row, R12–R14, and R9 through the candidate 5 text.
- B-0c R13 r3 (all), D1 r3 (the S and R3 rows), D2 r2 (the policy rows), D3 r4 (the adapter rows), D4 r3 (every row allocated to B-1) and D6 r2 (the lock rows).
- 0.42 §B3.2–§B3.3, §B6.1–§B6.3 and §B7.2.
- Model 11i at `apply`, `reconcile`, `_reconcile` (policy branch), `_policy_step`, `_loss_or_restore`, the proof functions, `begin`, the sampling helpers and `rollback_ledger_document`.

**Not examined.**
- The tracked revision 4 diff to `upms-luks.sh` and `test_gateb_owner.py` (out of scope by instruction).
- The 11i model's own correctness, and its exploration and evidence tables.
- The B-0c Producer Contracts r2 and D5 r2 in depth (searched only).
- Real host topology, enrollment, privileged effects and power-loss behaviour; fsync ordering is checked only through cut labels and fault injection.
- Composed behaviour with B-2, B-4, B-5 or M.
- Lock-order deadlock analysis on the composed call graph (allocated to M).

No subagents were used.

---

## 9. Required questions

**1. Material findings (including from any tools or agents launched).**
- MJ-1: the `planned_effect_changed` guard is the only barrier to executing a forged `step.after`, and it has no test. Mutant R10 survives, and a probe published a forged enrollment row.
- Minor test and evidence gaps MN-1 to MN-9, Notes N-1 to N-6.
- SC-1 judged (b): an internal B-0c conflict (D1 r3 and D2 r2 against R13 r3) on supervisor-first witness ordering, which reaches beyond readiness to several parser and topology pre-holds.
- SC-2 judged (a).
- No Blocker. No subagents were launched; the tools were local test runs, scratch mutants and scratch probe tests.

**2. Did this work produce, run or review realized results or prepare gate evidence? Null envelope.**
Yes. I ran the B-1 exit suites and reviewed the realized test results as B-1 gate evidence.
- **Examined:** the 108-test run above; 27 mutant runs; probe tests:
  - PROBE1 to PROBE6, in a scratch copy;
  - the forged-after-state probe, run against the unmodified code and the R10 mutant;
  - one partial-nonce probe that did not reach its target state. It is **inconclusive** and no conclusion is drawn from it; the `remove_partial_nonce_temporary` gate is asserted by inspection only.
- **Not examined:** the protocol suite and the owner suite (not run, by instruction); real hosts; composed stages; power-loss durability; Sol's exact 31 mutant patches (only re-created labels).

**3. Did this work evaluate more than one analysis, pipeline, preprocessing, model or parameter variant? Count and kind, selection, lineage.**
Yes, as code variants for mutation testing.
- **Count and kind:** 27 distinct single-guard mutant variants (23 reviewer and 4 spot checks of Sol's labels) of the same three B-1 modules. Each ran against the same two test modules.
- **Patch bugs fixed after seeing results:** 3 variants had patching bugs on the first run: R09 (a count of 2), S-compare-tails and S-separate-filesystem (indentation errors that counted as false "kills"). Their first results were discarded as invalid. After fixing the patch text they were re-run once, giving 30 mutant executions in all.
- **Probes:** 8 test methods (PROBE1–6, the forged probe and the partial-nonce probe) in 4 files; the forged probe ran on two code variants (unmodified and R10).
- **Selection criterion:** the guards I judged riskiest from reading the code and the task's list (tail compares, gate before effect, proof scope, journal hold, write-ahead sync, plan invalidation), chosen before seeing any mutant results. The unmodified suite was run once.
- **Data:** the repository's fixture tests; no held-out data and no reuse.
- **Lineage:** a single session with no delegated or resumed work, so there is no unknown interval.

**4. Reliance on accepted D1/D2 authority.**
This review does not rely on the accepted D1 theory–evidence formulation 1.22 or the D2 retrieval method 1.18. "D1" and "D2" in this file name the B-0c operation-contract and owner-producer documents, which are workplan-level design inputs, not accepted D1/D2 authority. I did not search for recorded tensions against accepted D1/D2 authority because no judgment here uses it. Nothing was unreachable for this purpose; none found.
