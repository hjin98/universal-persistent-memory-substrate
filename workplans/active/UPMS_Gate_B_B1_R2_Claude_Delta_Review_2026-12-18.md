# UPMS Gate B B-1 revision 2 and B-0c R13 r4: Claude cross-family delta review

18 December 2026 · Reviewer: Claude (Anthropic, Opus 5.5, AI) · Implementer and author: GPT-6.2 Sol (OpenAI) · SSDP 7.2.1
Worktree `R/.dev/wt16m` at HEAD `b641fb1`, reviewed as the uncommitted diff plus two new files. `R` = repository root. This was a read-only review: nothing in the worktree was edited, staged or committed. All probes and mutants ran on scratch copies under the sandbox `$TMPDIR`, which were deleted afterwards.

**Bound inputs (sha256 verified)**

| File | SHA-256 |
|---|---|
| `R/src/upms/gateb_adapter.py` | `6c289c3b00acc806e30fb85fd219c5ec2a2fa8de4caefdae9e01b2ded082a272` |
| `R/src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `R/src/upms/gateb_owner_records.py` | `50eb29f564518765ed747402fd981a4de82c475e97ab0c2c230aaa30c86ea8c3` |
| `R/tests/test_gateb_adapter.py` | `74ebdb7fed1e8fb6783b367ca735dc45530fb36f0fa67af43f6fa218e0b4e1a9` |
| `R/tests/test_gateb_ledger.py` | `6b81029c81abdb22b71b6c77246cc10f80e7938081047efe1fac84f5053a48e6` |
| `R/tests/test_gateb_classifiers.py` | `ca5b359db30af747a84c91d346cd9904a4162cb181f685418dcbcad223c130c1` |
| `R/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r4_2026-12-18.md` | `9fce7940e82e7b817bb66fecc6d04142818a6c21f130dbd0ce6d9b0216c425e2` |
| `R/workplans/active/UPMS_Gate_B_B1_Implementation_Report_r2_2026-12-18.md` | `525a26285b467efaa59e4bb1329c6e8fa83c01b8f3f6926909b6bc38cf9fb511` |
| `R/src/upms/gateb_protocol.py` (11i) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2`: starts `7b1cad41`; `git diff HEAD` is empty, so the model is untouched |
| `R/tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |

Every hash matches Sol's report. The R13 r4 change map binds r3 (`1439640f…`), the B-1 review (`ca75d62a…`), D1 r3 (`9444d361…`) and D2 r2 (`8743d3a9…`). I re-hashed all four, and they match.

---

## 1. SERIOUS CHALLENGE

**None.** SC-1 is resolved as a lawful D4 clarification. The reasoning is in §4.

---

## 2. Verdicts

| Subject | Verdict |
|---|---|
| **B-0c R13 r4** | **PASS with repairs (text only).** The supervisor-first witness branch is a lawful D4 clarification within 0.42 §B3.3 and §B7.2, D1 r3 and D2 r2, and model 11i. It needs no model round and no owner decision. Four small text clarifications are listed as T-1 to T-4 in §6. They can go into the next R13 revision with a diff check; a full re-review is not needed. |
| **B-1 revision 2** | **PASS with repairs (code: tests plus one small guard).** MJ-1 and MN-1 to MN-8 are applied and verified. MN-9 is applied in code; the interface text is still to follow (T-4). All 9 survivors from the earlier review are now killed. There is one new Major exit-evidence gap: the new witness branch's negative preconditions are mostly untested (MJ-A). There is one Minor guard gap: reuse of an incident identity that has a receipt (MN-A). The code is correct on every precondition I probed except MN-A. |

---

## 3. Repair table (from the earlier review)

| Item | Sol's claim | My check | Result |
|---|---|---|---|
| **MJ-1** | Re-plan rejects altered fields before writes | See the MJ-1 detail below. | **Closed** |
| MN-1 | Gates at the `execute` and `validate` boundary | `test_G02_relabelled_plan_hits_execute_and_validate_gates` kills R03 and R04. `test_G03_partial_nonce_cleanup_is_held` reaches the real 11i `remove_partial_nonce_temporary` step on a supplied prefix. That gives classifier credit, through `_reconcile`. | **Closed** |
| MN-2 | Pre-effect re-sync | `test_W04_pre_effect_resyncs_visible_ledger_and_projection_peers` faults fsync on the ledger file and parent, then on the journal, marker and their parents. It asserts the store snapshot is unchanged and that the same plan succeeds afterwards. R12 and R13 are killed. | **Closed** |
| MN-3 | Readback comparisons | R18 is killed by `test_W04_adapter_rejects_inconsistent_post_effect_observation`. R19 is killed by `test_W04_document_refuses_inconsistent_post_rename_readback`. | **Closed** |
| MN-4 | Projection parents checked by device and inode | `_matches_directory` (`gateb_adapter.py:190–195`) compares the pin's inode with the observed directory and uses `samestat` between the projection parent and the session pin. R20 (whole check removed) and my R20b (device comparison dropped) are both killed. | **Closed** |
| MN-5 | Scratch-mapping filesystem identity | R16 is killed by `test_W02_scratch_mapping_filesystem_must_match_owner_generation`. | **Closed** |
| MN-6 | Operation inventory | `test_D1_explicit_reconciliation_and_specialized_owner_operation_inventories` compares the `Action` and `Operation` enums, `_RECONCILIATION_OPERATIONS`, `_OWNER_OPERATIONS`, `_INTENT_ACTIONS`, the gated sets and `_OWNER_SAFETY` against independent literal lists. A new model operation fails the enum equality. | **Closed** |
| MN-7 | Evidence labels | The report relabels the model-only tests as classifier credit. The tautological RB01 assertion is removed and the test renamed. The new `test_RB01_unprojected_policy_rollback_matches_crash_before_witness` is a model-level oracle, so it earns classifier credit. | **Closed** |
| MN-8 | Exception controls | Restart accounting is now exercised through the public `reconcile_one` with real fixture files and the switch closed. The test asserts that stores and the manifest are unchanged. The report cites the B-0b positives: `test_W09a_G04_restore_withdraws_before_event_and_leaves_backing` (`R/tests/test_gateb_owner.py:489`) and `test_W40a_G04_exact_never_enrolled_teardown` (`:519`). Both exist. | **Closed** |
| MN-9 | Temporary naming | See the MN-9 detail below. | **Closed in code; text follow-up T-4** |
| SC-1 | R13 r4 | See §4. | **Resolved (PASS, text repairs)** |
| SC-2 | Disposition adopted | Matches the review. | **Closed** |

**MJ-1 detail.** `test_W02_replan_rejects_altered_fields_before_writes` and `test_W02_replan_refuses_removed_owner_receipt` alter one field after planning in each case:
- `step.after` (a forged `enrolled` row): `planned_effect_changed`;
- `recorded_proofs=()`: `planned_effect_changed`;
- `selection_proofs`: `planned_effect_changed`;
- `role`: `wrong_action_scope` on ENROLL, `planned_effect_changed` on the journal projection;
- `Planned.generation=99`: `planned_effect_changed`, through the new check at `gateb_adapter.py:377`;
- `Planned.preflight`: `registration_preflight_revalidation_required`;
- the owner receipt removed after planning: `supervisor_policy_sample_unverified`, because the earlier witness becomes pending again.

Each case compares `store_snapshot()`: the ledger bytes, all three projection documents, and the lease file's device, inode, mtime, ctime and bytes, or its absence. R10 is killed (4 failures and 1 error). My probe PR1 adds a forged witness plan, which the code also refuses (§5).

**MN-9 detail.** The new names are `.upms-b1-{authority,journal}-<24 hex>.tmp` in custody and `.upms-b1-marker-<24 hex>.tmp` in stage, recognized by `is_projection_temporary` (`gateb_ledger.py:18–28`).
- They are disjoint from the R13 recovery-copy grammar (`upms-b8-<64 hex>-<ordinal>{.upmsimg,.upmsimg.partial,.working,.staging}`). The leading dot and the `upms-b1-` prefix cannot match the `upms-b8-` stem.
- They are also disjoint from the legacy `upgrade-<id>.upmsimg` forms.
- The helper is role-scoped and full-match. The test rejects the wrong root, an extended name and a recovery-copy name.
- The ledger publisher's temporaries are `.upms-b1-ledger-…tmp` in the external ledger parent. That parent is not a §B3.5 allocation, so the helper correctly omits it.
- The bytes in these temporaries are projection digests, not recoverable payload, so ignoring them does not hide a recovery copy.
- **Follow-up:** R13 still says "An unclassifiable candidate holds at the producer" and does not name these forms. Until the R13 recovery-copy section, or the B-2 interface, names this grammar as ignorable, B-2 has no authority to skip them. That is text repair T-4.
- Stale temporaries accumulate, one per killed pre-rename writer, and are never swept. That is a note only.

**Correction to the earlier Claude review.** Sol is right that the earlier review's mutant totals were wrong. Of the 23 reviewer mutants, **10 were killed and 13 survived** (R03, R04, R06, R08, R10, R12, R13, R14, R15, R16, R18, R19, R20), not 11 and 12. The table in that review was correct; the prose subtotal was not.

---

## 4. R13 r4 analysis (SC-1)

### 4.1 Text delta r3 → r4

`diff` r3 against r4 shows that only these changed:
- the status line;
- a new "Revision 4 change map" with 4 bound inputs and a one-line rationale;
- in **One lock helper**, the sentence "`unproved` holds at the producer and is never passed to the model as `None`". It is replaced by "`unproved` holds `readiness_unproved` at the producer for admission and all other effects whenever readiness is reached. The supervisor-first witness has the restricted observation below."
- two new paragraphs: the four numbered preconditions, and the restricted-State construction with the "fresh complete observation for every other decision" rule.

Every other section is byte-identical to r3, including the API, storage, recovery-copy grammar, lock order and the bound-source table.

### 4.2 Model trace (11i, unchanged)

The restricted state is built at `gateb_adapter.py:234–249` and `:271–284`. These are the 11i functions it reaches on the adapter's actual call path, transitively:

| Function (`gateb_protocol.py`) | Fields read | Reads `readiness`? | Reads the fabricated fields (empty `Container`, `restore_serial=0`, `owner_dispositions=()`, generation-less `Scratch`, manifest `boot`)? |
|---|---|---|---|
| `sample_supervisor_policy_violation` (2328–2339) | `_lifecycle_held` (evidence.state equality, SHARED, session); `policy_sample`; `policy_incident`; `_policy_affected` → `scratches[*].current/opening/open_intent`; `_valid_chain(policy_log)`; `_pending_supervisor_incident` → `policy_log`, `policy_projected`; earlier incident identities in `policy_log`; `_checked_proof(POLICY)` → `_proof` (evidence attestations) and `_recorded_proof(POLICY)` → `policy_log` | No | No. `current`, `opening` and `open_intent` are the only `Scratch` fields read, and `policy_scope` fills them from the manifest exactly as the full path does. |
| `reconcile` (1644–1660) → `_reconcile` first branch (1664–1671) | `policy_sample`; `_valid_chain(policy_log)`; `_lifecycle_held`; `_append(policy=True)`; then `replace(policy_sample=None, nonce_sync=None)`. The wrapper adds `lifecycle_session`. No `_checked_proof` runs, so `recorded_proofs=()`. | No | No. It returns before `_loss_or_restore`, `_policy_step` and every readiness, topology or phase function. |
| `apply` (490–549) for RECORD_POLICY_WITNESS | `state == step.before` (whole-State equality); actor; `_lifecycle_held`; `lifecycle_session`; the clean-sample check, which is exempt for this operation; `container.phase_intent`, which is `None`, so `_written_selection(None)` is false; the `recorded_proofs` loop, which is empty; `step.after` is returned | No | Only through equality. `phase_intent` is `None` on both sides. |
| `_valid_chain`, `_append`, `_record`, `_policy_affected`, `_pending_supervisor_incident`, `_proof`, `_recorded_proof` (POLICY arm only, 684–690), `_checked_proof` (the non-ABANDON arm) | as above | No | No |

The adapter then uses the state in `_validate` (362–386):
- `_operation_gate`: RECORD_POLICY_WITNESS is not gated, and the reserve or open clause does not apply.
- The new `policy_sample` restriction (365–367) and the switch exemption.
- The actor, session and descriptor-session equality checks.
- `model.apply`.
- `self._reconcile` → `model.reconcile` (the same branch) → `_operation_gate` → `Planned` with an empty preflight.
- The generation, preflight and `current == step` checks.

`_discard_earlier_attempt_proofs` is skipped in witness mode (296–297). That is equivalent, because POLICY attestations are never in the earlier-attempt set.

**Conclusion on the model.** No function on this path reads `readiness`, and none reads any fabricated field except through whole-State equality with a step built from the same snapshot. I also confirmed this empirically: the W24a test, and my PR1, plan and execute the witness with readiness `unproved` and an empty container.

### 4.3 The restricted state cannot reach another decision

| Path | Snapshot mode | Evidence |
|---|---|---|
| `ordinary` (307–320) | Always the full snapshot (`allow_policy_witness` defaults to False). `unproved` raises `readiness_unproved`. | The test patches `may_serve` to raise if it is reached, and asserts the `readiness_unproved` reason while an incident is named. Mutant W5a (`ordinary` takes the restricted state) is killed. |
| `plan` (322–331) | Always full | W5b is killed |
| `reconcile_one` (353–360) | Restricted only if the target is IN_PROCESS **and** the producer names an incident. The sampler then always sets `policy_sample` or raises. `_reconcile` (336–338) refuses anything other than a supervisor RECORD_POLICY_WITNESS. | W5c (restricted without an incident) is killed: 14 failures and 7 errors. |
| `validate` and `execute` (388–438) | Restricted only when `planned.step.before.policy_sample` is set, and only if the fresh producer still names an incident and the target is IN_PROCESS. Otherwise the snapshot is full and `apply` raises `stale_step`. `_validate` (365–367) refuses any other operation or an explicit action. Even without that guard, `model.begin` refuses while `policy_sample` is set (1918), and the re-plan always yields the witness. | W5f is killed. W5d and W5e (the two adapter restriction guards) survive as defence in depth, equivalent under 11i. PR1 shows that a forged `after`, a forged `before.policy_sample`, an `action=ENROLL` relabel and a `SETTLE_PREPARED` relabel all refuse with stores unchanged. |
| Non-IN_PROCESS transactions | Gated transactions refuse at `_transaction_gate`. The owner exceptions refuse in `_reconcile` (339–342), because the witness is not RECORD_RESTART_RETIREMENT. | W9 (IN_PROCESS clause dropped) survives as equivalent. |
| Re-observation after the effect | Every later call runs a fresh `_snapshot`. The post-effect readback (434–437) is a restricted snapshot without sampling, and it compares only the chains and the empty projections. That matches the r4 text "readback proves the chains alone". | Test `test_W24a_supervisor_witness_precedes_holds`: after the append, the clean `reconcile_one` and `ordinary` both return the original hold reason. |

One residual exposure, a note rather than a defect: `execute` and `validate` **return** the restricted State (readiness `None`, empty container) to their caller. No adapter API accepts a State back, so this cannot reach an adapter decision. A composed caller at B-4 or M could still misread `readiness is None` as verified absence. That is text repair T-3.

### 4.4 Preconditions: necessity and adequacy against 0.42 §B3.3, D1 r3 R3 and D2 r2

| R4 precondition | Necessary? | Implemented (file:line) | Tested by the bound suites? | My probe or mutant |
|---|---|---|---|---|
| Shared S lifecycle acquisition held through append and readback; B-0d gate | Yes. §B7.2 requires a shared lock for the safety record; D1 R3 needs a current shared acquisition. | `check_supervisor_lifecycle` in every snapshot; `_transaction_gate`; `acquisition.check()` | Yes, inherited | — |
| **Journal absent** (owner publication) | Yes. The manifest is the source of the affected set, and a publication in flight makes it untrustworthy. This is the one parser hold that must still pre-empt the sample. | `read_owner_records` checks before and after the reads (`gateb_owner_records.py:168, 183`). Serials and boot are now read *after* the second check (`:38–42`, `:190–194`). That is equivalent under the shared lock, because O cannot start a publication while S holds it shared. | Yes. `test_W24a_owner_publication_still_prevents_witness` covers both the plan and execute. | W1 (both checks) is killed. W1b (first check only) survives, equivalent like R08. |
| **Affected set from the manifest** (current plus open-intent openings, ordered) | Yes. 0.42 §B3.3 defines the affected set as current generations and openings with a recorded open intent. A producer-sourced set could be forged or mis-scoped, and an under-scoped set under-taints, which is the unsafe direction. | `OwnerRecords.policy_scope` (`gateb_owner_records.py:44–56`) derives the set from `manifest.current` and `manifest.openings` in `locks.ROLES[1:]` order, which equals `PROFILE_SCRATCH`. The producer's `observed.scratches` is ignored in witness mode. `parse_manifest` already rejects current-and-opening conflicts and internal generation gaps (`gateb_host.py:507–520`). | **No.** The fixture's producer mapping equals the manifest's current generation, and no fixture has an opening. | W2a (openings dropped), W2b (`open_intent` ignored) and **W2c (affected set taken from the producer)** all survive the suites. PR3 kills all three. The code is correct; see MJ-A. |
| A surviving receipt must match identity, origin and incident scope; a receipt without its row stays a loss observation | Yes, per D2 r2 receipt binding | `policy(..., witness_only=True)` (`gateb_owner_records.py:112–134`) skips only a missing row and still binds rows that are present. `policy_projected` keeps every receipt digest. | Partly. The missing-row case is in W24a (`projected_policy_witness_missing`); the binding-mismatch case is not. | W8 (binding skipped in witness mode) survives; PR7 kills it. See MJ-A. |
| No open owner incident, pending supervisor witness or **previously used incident identity** | Yes. It enforces one incident per sample and keeps the owner-first ordering. | The model sampler checks `policy_incident`, `_pending_supervisor_incident` and earlier identities **in the chain**. The store codec rejects duplicate identities (`gateb_ledger.py:91–92`). | The pending witness is tested; W4a is killed. The open owner incident is **not** tested. | W4b (owner incident ignored) survives; PR5 kills it. **A receipt identity is not checked; see MN-A (PR2).** W4d (store duplicate check) survives, equivalent to the sampler's check. |
| Stable incident identifier within the acquisition | Yes. Otherwise the re-plan diverges. | Not enforced; it is a producer duty. An identity change gives `stale_step`, which fails closed (N-1 of the earlier review stands). | — | — |
| **Both chains valid** in the canonical document | Yes. 0.42 §B6.2 requires a whole-document compare-and-append, and SC-2 covers the broken-migration-chain case. | `LedgerStore.read` → `Chains.decode` → `_chain` validates both chains (`gateb_ledger.py:69–96`). The model also checks the policy chain. | Yes | W3 (migration chain) and W3b (policy chain) are both killed. |
| **External filesystem** through a current, revalidated instance allocation pin | Yes. 0.42 places the ledger outside the instance, and a witness written onto the instance filesystem could be rolled back by an instance restore. | `gateb_adapter.py:237–242`: the first persistent directory that claims the manifest instance UUID with `luks2`, whose session pin has the same inode, is compared by `st_dev` against the ledger parent. Every pin is revalidated by `_DescriptorSession.revalidate`. | **No.** The fixture patches `_different_filesystems` to True globally, and the only False test exercises `plan`. | W6 (check removed), W7 (anchor ignores the instance claim) and W7b (anchor ignores the pin inode) all survive; PR4 kills all three. The code is correct; see MJ-A. |
| Seven-probe sample with at least one verified violation; one unambiguous 64-hex POLICY digest in the incident scope; evidence bound to the same restricted state and acquisition | Yes. Otherwise this is a **wrong witness**: recorded without an observed violation. | `gateb_adapter.py:288–303`; the 64-hex digest and conflicting-attestation refusal come from the model. | Length is tested (G02); the **violation-status** check is not. | W4c (violation not required) survives; PR8 kills it. With W4c, a producer that names an incident with all seven statuses OK gets a witness recorded. See MJ-A. |
| Lease, re-read, durability, re-plan, both tails, exactly one four-field append, preserved migration chain, whole readback | Yes | `execute` (404–438); `compare_and_append` | Yes (W24a, W03) | — |

**Adequacy.** Together, the preconditions bind the witness to the following:
- a trustworthy, journal-free owner manifest for scope;
- a valid, external, bound ledger document;
- a current shared acquisition;
- a verified failing sample with a fresh scoped proof.

These are exactly the inputs the 11i branch consumes. The holds that r4 deliberately lets through are each loss or readiness observations that 11i itself orders after `policy_sample`: readiness, persistent topology, a serial ahead of its bodies, a receipt without its row, and an unreadable projection.

One point needs stating. When a serial is ahead of its bodies, the manifest affected set can miss a lost generation body, which would under-scope the witness. This is exactly what 11i does with the same facts. 0.42 accepts the qualification class (§B9 item 2). D2 r2 also requires O to verify the four-field row's scope independently before PROJECT_POLICY, and the S-side `generation_history_missing` hold persists. So this is not a defect, but the B-0b owner projection must refuse a scope it cannot reconcile with its serials. That is already in D2 r2 ("O independently verifies … scope").

**Conservative deviation (note, T-2).** R4 says the other allocations "need not pass readiness topology". The code still requires every descriptor-session pin to revalidate, including the B-0b `verify` hook on each pin. PR6 shows that a failing `stage` pin holds the witness with "directory path no longer resolves to its pin". This fails closed. The text should say so, or the code should revalidate only the anchor pin; I recommend changing the text.

### 4.5 Attempts to break the witness

| Attack | Result |
|---|---|
| Forged `step.after` (narrower affected set) | `planned_effect_changed`, stores unchanged (PR1) |
| Forged `step.before.policy_sample` together with a forged `after` | Refused (`stale_step`), stores unchanged (PR1) |
| Restricted state relabelled to `action=ENROLL` or to the `SETTLE_PREPARED` operation | Refused, stores unchanged (PR1) |
| Duplicate execution of the same witness plan | Refused (`supervisor_policy_sample_unverified`: the incident is now pending and its identity used), stores unchanged (PR1) |
| Second incident while the first is unprojected | Refused (`test_W02_replan_refuses_removed_owner_receipt`; W4a killed) |
| Witness during an open owner-first incident | Refused (PR5); **untested in the suite** |
| Incident named, no violating status | Refused (PR8); **untested in the suite** |
| Producer-sourced or forged affected set | The code uses the manifest (PR3); **untested in the suite** |
| Ledger on the instance filesystem, or an anchor not on the instance | Refused (PR4); **untested in the suite** |
| Receipt identity mismatch with the row present | Refused, `policy_receipt_binding_mismatch` (PR7); **untested in the suite** |
| **Reuse of an incident identity whose row was lost to a lone rollback but whose receipt survives** | **Accepted.** PR2: after the rollback the clean path holds `projected_policy_witness_missing`. A new sample with the same identity plans and executes. The re-recorded row has the **identical digest**, and the loss observation disappears; the clean path returns to the ordinary pre-enrollment reason. See MN-A. |

### 4.6 Judgment

**PASS: a lawful D4 clarification.** It needs no model round and no owner decision.

- 0.42 §B3.3 says a supervisor-sampled violation "is durably recorded in its ledger before any other action". §B7.2 says "Without readiness the supervisor may still write the §B3.3 safety record". D1 r3 R3 and D2 r2 order the four-field append before loss/restore, enrollment and readiness. 11i encodes this order in `_reconcile`.
- R13 r3's "never passed as `None`" rule conflicted with these sources inside the B-0c package. R4 resolves the conflict in the direction the ratified 0.42 already settles.
- Using an 11i `State` whose `readiness` field is inert on the reached branch is a faithful translation for the decision it feeds. I verified this by tracing every function the branch reaches (§4.2). It does not change the model's semantics or its reachable decisions.

---

## 5. Test results

Command, run from the worktree with `TMPDIR` in the sandbox:
`PATH="$PWD/../env/bin:$PATH" PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_adapter tests.test_gateb_classifiers tests.test_gateb_ledger tests.test_gateb_lock tests.test_gateb_host`

**Ran 122 tests in 24.612 s, OK** (exit 0). This matches Sol's 122. No `/tmp/upmspg*` was created. The protocol and owner suites were not run.

Scratch baseline for the mutants: `tests.test_gateb_adapter tests.test_gateb_ledger` → **56 tests, OK**.

Reviewer probes: 8 methods in one scratch file subclassing `AdapterFixture`. All pass on the unmutated code; PR2 and PR6 are informational.
- **PR1:** forged and relabelled witness plans, and a duplicate execution, are refused with stores unchanged. The returned state has `readiness=None` and an empty container.
- **PR2:** reuse of an incident identity after a lone rollback (MN-A).
- **PR3:** affected set from the manifest. An opening with intent `yes` is included and with intent `no` is excluded.
- **PR4:** the external-filesystem check, anchor inode and anchor instance claim on the witness path.
- **PR5:** an open owner incident blocks the supervisor sample.
- **PR6:** a failing non-anchor pin holds the witness (T-2).
- **PR7:** receipt binding mismatch in witness mode.
- **PR8:** an incident named with no violating status is held.

---

## 6. Mutant table

Each mutant changes one guard in a scratch copy and runs `tests.test_gateb_adapter tests.test_gateb_ledger`. For each survivor, the eight probe methods were then run (PR6 is informational) to tell a test gap from an equivalent mutant.

| ID | Guard changed | Suites | Probes | Assessment |
|---|---|---|---|---|
| R03 | `_transaction_gate` removed from `execute` | Killed | — | MN-1 closed |
| R04 | `_operation_gate` removed from `_validate` | Killed | — | MN-1 closed |
| R10 | `current == step` removed | Killed | — | MJ-1 closed |
| R12 | Pre-effect ledger `confirm_durable` removed | Killed | — | MN-2 closed |
| R13 | Pre-effect projection `confirm` removed | Killed | — | MN-2 closed |
| R16 | Scratch-mapping filesystem identity removed | Killed | — | MN-5 closed |
| R18 | Post-effect readback compare removed | Killed | — | MN-3 closed |
| R19 | Per-document readback removed | Killed | — | MN-3 closed |
| R20 | Projection-pin check removed | Killed | — | MN-4 closed |
| R20b | `samestat` device comparison dropped (inode only) | Killed | — | MN-4 closed |
| W1 | Both owner-journal checks removed | Killed | — | — |
| W1b | First owner-journal check removed | Survived | Survived | Equivalent under the shared lock (as R08) |
| W2a | Witness scope drops openings | Survived | Killed (PR3) | **MJ-A** |
| W2b | Witness scope ignores `open_intent` | Survived | Killed (PR3) | **MJ-A** |
| W2c | **Witness scope from producer observations** (forged affected set) | Survived | Killed (PR3) | **MJ-A** |
| W3 | Migration-chain validity skipped in the codec | Killed | — | — |
| W3b | Policy-chain validity skipped in the codec | Killed | — | — |
| W4a | Pending supervisor witness ignored (one-incident check) | Killed | — | — |
| W4b | Open owner incident ignored in witness mode | Survived | Killed (PR5) | **MJ-A** |
| W4c | Violation status not required for a named incident | Survived | Killed (PR8) | **MJ-A** (wrong witness) |
| W4d | Store duplicate-identity check removed | Survived | Survived | Equivalent to the sampler's chain check; defence in depth |
| W5a | `ordinary` uses the restricted state (admission) | Killed | — | — |
| W5b | `plan` uses the restricted state | Killed | — | — |
| W5c | Restricted state without an incident in `reconcile_one` | Killed | — | — |
| W5d | `_reconcile` witness-only guard removed | Survived | Survived | Equivalent under 11i (the branch always yields the witness or a hold) |
| W5e | `_validate` witness-only guard removed | Survived | Survived | Equivalent under 11i (`begin` refuses while `policy_sample` is set; the re-plan binds) |
| W5f | `execute` always restricted | Killed | — | — |
| W6 | Witness external-filesystem check removed | Survived | Killed (PR4) | **MJ-A** |
| W7 | Anchor ignores the instance claim | Survived | Killed (PR4) | **MJ-A** |
| W7b | Anchor ignores the pin inode | Survived | Killed (PR4) | **MJ-A** |
| W8 | Witness mode skips all receipt binding | Survived | Killed (PR7) | **MJ-A** |
| W9 | Witness for non-IN_PROCESS transactions | Survived | Survived | Equivalent: gated transactions refuse at the gate, owner exceptions in `_reconcile` |
| S-R06 | (Sol's claimed equivalent) exact intent at append | Survived | Survived | **Agree, equivalent.** `_complete_phase_intent` (`gateb_protocol.py:1310–1311`) appends exactly `state.container.phase_intent`. `apply` binds `state == step.before`, and the re-plan binds `step`. |
| S-R08 | (Sol's claimed equivalent) first owner-publication check | Survived | Survived | **Agree, equivalent for effects.** O is excluded by the shared lifecycle lock, and the second check precedes every handoff. Only the reported reason can differ. |
| S-R15 | (Sol's claimed equivalent) single-append shape | Survived | Survived | **Agree, equivalent under 11i.** Every 11i supervisor ledger step is a single `_append` with no `_projection` field change (I checked all append sites, 904–2218). Keep the guard: it is the only barrier between a future model change that emits a combined step and a partial effect before the readback refuses. |

**Totals.** 35 mutants: the 9 re-applied earlier survivors plus the R20b variant, 22 new mutants on the witness branch (including W1b), and 3 re-creations of Sol's equivalents.
- Suites killed 18 and 17 survived.
- Of the 17 survivors, probes killed 9 (W2a, W2b, W2c, W4b, W4c, W6, W7, W7b, W8): test gaps on correct code, MJ-A.
- The other 8 are equivalent or defence in depth (W1b, W4d, W5d, W5e, W9, S-R06, S-R08, S-R15).
- All 9 earlier survivors (R03, R04, R10, R12, R13, R16, R18, R19, R20) are now killed.
- The required new mutants are covered:
  - journal check: W1 killed;
  - affected-set source: W2c survived, a gap;
  - chain validity: W3 and W3b killed;
  - one-incident check: W4a killed;
  - restricted state used for an admission: W5a, W5b, W5c and W5f killed.

---

## 7. New findings

### Major

**MJ-A · Most negative preconditions of the new witness branch have no test (exit evidence for SC-1 and W24a).**
- **Where:** `R/src/upms/gateb_adapter.py:234–249, 298–303`; `R/src/upms/gateb_owner_records.py:44–56, 112–134`.
- **Why it matters:** The witness branch deliberately *relaxes* holds. Each R4 precondition is what keeps a recorded witness correct and correctly scoped. With all 56 adapter and ledger tests passing, the following mutants publish a witness that is wrong, mis-scoped or written to the wrong storage domain:
  - W2c: affected set taken from the producer, the forged-scope case;
  - W2a: open-intent openings dropped, which under-taints (the unsafe direction);
  - W4c: a witness without any violating status;
  - W4b: a four-field witness during an open owner-first incident;
  - W6, W7 and W7b: the ledger-domain anchor removed or weakened;
  - W8: receipt binding skipped.
- **The code is correct on every one.** My probes PR3, PR4, PR5, PR7 and PR8 show the right refusal or scope. This is a test gap on the same standard as the earlier MJ-1.
- **Fix:** Add adapter tests for each of the following, each asserting stores and the lease unchanged on refusal:
  - a manifest with an opening with intent `yes` and one with intent `no`, asserting `policy_sample[1]`;
  - a producer mapping that differs from the manifest current generation, asserting the manifest wins;
  - an open owner incident with a supervisor sample;
  - an incident named with all statuses OK;
  - `_different_filesystems` False on the witness path;
  - an anchor whose pin inode differs, and an anchor whose directory claims a non-instance UUID;
  - a present-row receipt with the wrong identity or origin in witness mode.

### Minor

**MN-A · A receipted incident identity can be reused after a lone rollback, which clears the loss observation.**
- **Where:** `R/src/upms/gateb_owner_records.py:115–118` (a missing row is skipped and its receipt identity is not retained); `R/src/upms/gateb_adapter.py:301–302`.
- **What R4 says:** precondition 2 states "No … previously used incident identity permits a new sample".
- **What the code does:** It checks identities only in the surviving policy chain (the model sampler and the codec). PR2 runs the sequence:
  1. witness `reused` is appended and projected by O;
  2. the whole document is rolled back to empty, giving `projected_policy_witness_missing`;
  3. the sampler names `reused` again;
  4. the branch plans and executes;
  5. the new row has the **same digest**, so the receipt matches and the loss observation is gone.

  With different data under the same identity, the loss hold persists, but the chain then holds a second use of an identity the owner already projected.
- **Severity:** No false admission follows. Either the hold stands, or the byte-identical lost row is restored, and every other lost record keeps its own peer under §B6.2. It is still a spec-to-code mismatch on a stated precondition, and it erases evidence that a rollback occurred.
- **Fix:** In witness mode, refuse when `observed.policy_incident` equals any receipt identity in `manifest.policy_receipts` (or the manifest incident identity), and add PR2 as a test. This is a producer-side hold and needs no model change.

### Notes

- **N-A · Private B-0b internals.** `_snapshot` now type-checks `locks._DescriptorSession` and reads `observed.descriptor_session._pins` (`gateb_adapter.py:220–225`). This is stricter than duck typing, but it couples B-1 to B-0b's private fields. B-0b should expose a public read-only pin accessor at the next B-0b touch.
- **N-B · Owner-records read bracket.** Serials and boot are now read after the second `check_owner_publication` (`gateb_owner_records.py:38–42, 190–194`). This is equivalent under the shared lifecycle lock (as R08), but the bracket no longer covers every owner read. A comment, or moving the read back inside the bracket, would keep the invariant visible.
- **N-C · D4 allocation.** D4 r3's W24a row still describes "readiness-absent pending enrollment". R4 extends the witness to readiness-unproved and to topology, serial, receipt and projection holds. Record the widened coverage (`test_W24a_supervisor_witness_precedes_holds`) in the D4 allocation at its next revision.
- **N-D · Witness-plan tampering not in the suite.** MJ-1's tests alter ENROLL and projection plans. A forged witness plan (PR1) is refused by the same `current == step` guard, but no suite test covers it. Fold it into the MJ-A tests.

### Text repairs for R13 (T-1 to T-4, all text only)

- **T-1 (MN-A):** Keep the "previously used incident identity" sentence and add "including an identity bound by a surviving owner receipt", once the code enforces it. Otherwise narrow the sentence to the surviving chain and record the PR2 consequence.
- **T-2 (PR6):** State that every descriptor-session pin still revalidates, so a failing non-anchor pin holds the witness. Alternatively, restrict revalidation to the anchor in code. I recommend the text change.
- **T-3 (§4.3):** State that the State returned by `execute` or `validate` for this branch is effect-local, its `readiness=None` conveys nothing, and it must never be used as an observation by a composed caller.
- **T-4 (MN-9):** Add the `.upms-b1-{authority,journal}-<24 hex>.tmp` (custody) and `.upms-b1-marker-<24 hex>.tmp` (stage) forms to the recovery-copy discovery section as ignorable S publisher temporaries. They are recognized only by exact role-scoped full match.

---

## 8. Scope and limits

**Examined:**
- the full source and test diff;
- R13 r4 in full, and the r3 → r4 diff;
- the B-1 report r2;
- the earlier B-1 review;
- 0.42 §B3.3, §B7.2 and the recovery-copy bullet (§B3.5 item 5 at 171–176);
- D1 r3, the R3 safety-branch rows and the operation-inventory note;
- D2 r2, the policy and ledger rows;
- the D4 r3 W23a and W24a rows;
- the D3 r4 E35 row;
- the candidate 14 B-1 row and stage plan;
- the R13 recovery-copy grammar;
- model 11i at the following points: `apply`, `_append`, `_valid_chain`, `_proof`, `_recorded_proof`, `_checked_proof`, `_pending_supervisor_incident`, `_policy_step`, `_loss_or_restore`, `reconcile`, `_reconcile` (policy branch), `_complete_phase_intent`, `may_serve`, `_policy_affected`, `sample_supervisor_policy_violation`, and every `_append` site (for S-R15);
- `gateb_lock.observe_readiness`, `_DescriptorSession` and `check_owner_publication`;
- the `gateb_host` manifest opening and generation-gap rules.

**Not examined:**
- the protocol suite and the owner suite (not run, by instruction);
- `R/ops-draft/upms-luks.sh` and the B-0b owner projection's scope verification. My adequacy argument relies on D2 r2's statement that O verifies the four-field scope, not on reading that code;
- D5 r2, D6 r2 and the producer-contract documents beyond what was cited;
- composed behaviour with B-2, B-4, B-5 or M, including lock order;
- real hosts, real devices and power-loss durability;
- Sol's exact mutant patches (I re-created the guards from their labels);
- R14 and the other killed labels Sol re-ran (only my own set was run).

No subagents were used.

---

## 9. Required questions

**1. Material findings, including from any tools or agents launched.**
- R13 r4: PASS. SC-1 is a lawful D4 clarification, needing no model round and no owner decision. There are four text repairs (T-1 to T-4).
- B-1 r2: PASS with repairs.
  - MJ-1 and MN-1 to MN-8 are closed. MN-9 is closed in code and needs text (T-4).
  - All 9 earlier survivors are killed.
  - New finding **MJ-A** (Major, tests only): nine witness-branch precondition mutants survive the suites. The code is correct on each, as shown by probes.
  - New finding **MN-A** (Minor, code): reuse of a receipted incident identity after a lone rollback is accepted and clears the `projected_policy_witness_missing` observation.
  - Notes N-A to N-D.
- Sol's three equivalence claims (R06, R08, R15) are accepted, with the R15 guard to be kept.
- A correction to the earlier Claude review's prose totals: 10 killed and 13 survived.
- No subagents were launched. The tools were one local test run, scratch probe tests and scratch mutant runs.

**2. Did this work produce, run or review realized results or prepare gate evidence? Null envelope.**
Yes. I ran the B-1 exit suites and reviewed the realized results as B-1 and SC-1 gate evidence.
- **Examined:**
  - the 122-test run;
  - the scratch 56-test baseline;
  - 35 mutant executions, plus 17 probe runs on survivors;
  - 8 probe methods on the unmutated code.
- **Not examined (material areas):**
  - the protocol and owner suites;
  - the owner-side PROJECT_POLICY scope check;
  - real hosts, real topology and power loss;
  - composed B-2, B-4, B-5 and M;
  - Sol's exact mutant patches and Sol's 88 mutation executions.

  No conclusion here depends on those areas, except the under-scoping remark in §4.4, which relies on D2 r2's text about the owner check.

**3. Did this work evaluate more than one analysis, pipeline, preprocessing, model or parameter variant? Count and kind, selection, lineage.**
Yes, as code variants for mutation testing.
- **Count and kind:** 35 single-guard mutant variants of the three B-1 modules, each run once against the same two test modules. Every survivor also ran once against the reviewer probe file, 17 probe runs in all.
- **A setup fix after seeing results:** my first campaign attempt failed before any test ran, because the scratch copy held a dangling symlink (`_hostcheck_tool.py`). I removed the symlink from the scratch base and re-ran the whole campaign once. No mutant result was discarded, and no mutant text changed after I saw results.
- **Probes:** 8 methods, written before the mutant campaign and unchanged afterwards. They ran once on the unmutated code.
- **Selection criterion:** the earlier review's survivors and the R13 r4 preconditions named in the task. I added variants (W2a, W2b, W2c, W4b to W4d, W5a to W5f, W6 to W9, R20b and W1b) chosen by reading the code before any mutant ran.
- **Data:** the repository's fixture tests plus my probes; no held-out data and no reuse.
- **Lineage:** a single session with no delegated or resumed work, so there is no unknown interval.

**4. Reliance on accepted D1/D2 authority.**
"D1" and "D2" in this file mean the B-0c operation-contract and owner-producer workplan documents, not the accepted D1 1.22 or D2 1.18 authority. No judgment here relies on accepted D1 or D2 authority.
