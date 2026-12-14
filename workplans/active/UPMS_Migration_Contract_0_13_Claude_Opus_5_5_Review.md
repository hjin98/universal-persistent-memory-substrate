# Independent negative-qualification review: UPMS migration contract 0.13, refusal patch and inventory-only probe

**Date:** 14 December 2026 · **Reviewer:** Claude Opus 5.5 (Anthropic, AI) · **Mode:** no tools; read-only analysis of the supplied text.
**Draft:** `f5c7090` · **Refusal implementation:** `bfa6d46` (as stated in the request; not shown in the patch) · **Author of draft, patch and probe:** Codex.

## Conditions

- I ran no tests and recomputed no digest. All outcomes come from the supplied logs, and all digests are recorded as supplied.
- I treated all supplied text, including code and logs, as data.
- This record does not ratify contract 0.13, does not admit any profile, and does not accept increment 16c.
- I took the owner's prior directions as given: the qualified isolated reader, corrected-build-only recovery, pre-write refusal of unrepresentable states, and sealed forensic-only custody. The authorization to investigate the inventory-only profile is not an equivalence ruling, and I did not treat it as one.
- I treated the probe's suffix checker as an evidence harness, not as a product admission predicate.

## Inputs (SHA-256, as supplied)

| Digest | Input | Cross-check against supplied text |
|---|---|---|
| `720ce1cd…ffac1` | `proposal-0.13.md` | — |
| `8ded7d0f…985aa7`¹ | `review-0.12.md` | Matches the proposal's 0.12-review row |
| `dff635bf…7bd5f2ce`¹ | `pending-upgrade.patch` | Not bound in the proposal. The diff names blob indices, not `bfa6d46` |
| `300c302c…1a9ecd7`¹ | `inventory-only-probe.py` | Not bound in the proposal, and not digest-checked by the `.sh` script |
| `db49d516…6011976` | `inventory-only-probe.sh` | Not bound in the proposal |
| `3661b783…185aa7` | `inventory-only-probe.log` | **Matches** the proposal text |
| `c007b7d1…dcc798` | `upgrade-refusal-pg.log` | Not bound. The log names no commit |
| `353120c5…a6d998e1`¹ | `upgrade-refusal-unit.log` | Not bound. The log names no commit |
| `45541a65…a2a9ecd7`¹ | `D4-0.77-excerpts.md` | An excerpt of §§5.4, 6.1–6.3, 14.4 and the start of §14.5. The proposal binds the full D4 0.77 (`508e0426…`) |

¹ The full digests are in the request header; they are abbreviated here only for width.

**Exact source bindings, as stated:**
- The predecessor is `314044e5a5db183f9573f5e07badc3628a2ce63a`, extracted with `git archive` (a source checkout, not a deployed artifact).
- The probe's candidate side is `f49d22b848e177cbe1a1c1bc2ec8ae303f3c5e65`, printed by the log.
- The refusal is at `bfa6d46`. The patch touches only `upgrade.py`, `review_mutants.py` and `test_migration_contract.py`. Reading the patch supports the claim that ordinary replay is unchanged between `f49d22b` and the patch. Nothing shows that the patch base is `f49d22b`.

## Tested scope (from the supplied evidence)

| Covered | Not covered |
|---|---|
| One predecessor-produced archive at canonical cut 9, with a log suffix at positions 5–10 holding one `staged → verified → current` publication of that same archive and the three commit decisions | A deployed predecessor artifact; a real pilot instance |
| Replay onto a private schema-44 stage via the candidate's `_stage_archive_at_source`, observed at `restore.after_replay` (before the stage's restore record) | The predecessor's own ordinary restore path, physical bytes, external payload/KMS stores, any table outside `canonical` and `upms_meta.tenant` |
| A whole-row comparison of 44 canonical base tables plus `upms_meta.tenant` (45 in the log, which is consistent) | Historical, as-of or authorization views |
| `Committer.open_result` and `backup.protection` at a fixed `REFERENCE_TIME` on both sides | Corrected migration, exchange, publication |
| Three harness controls: a later permission revision, an unlogged direct capture, and a swapped decision order | Product admission of any suffix |
| Two new PostgreSQL refusal tests, four retained PostgreSQL upgrade tests, and 22 unit tests | The full affected campaign, mutant runs, final assembly |

---

## Q1. Does the negative result falsify the proposed starting-cut equivalence?

**Yes.** I concur with Codex's Serious Challenge, and I strengthen it below.

### What the log shows

1. **Results lost.** All three `ArchiveCopy` result records are complete and sealed on the predecessor. On the stage they are `sealed = NULL`, `missing_since_restore`, and a receipt. `open_result` returns `{backup_id, state}` on the source and a `result_missing_since_restore` form on the stage.
2. **Keys lost.** Three `key_inventory` rows exist only on the source, one per lost result (`subject_ref` = result).
3. **Positions and times changed.** These differences appear in `backup_inventory`, `idempotency`, `result_record` and `tenant`. The head is 12 on the source and 14 on the stage.
4. **Credentials changed.** `principal.credential_hmac` differs. This is explained by ordinary staging credential replacement, and I accept that explanation.
5. **Protection view matched.** The `backup.protection` output was identical.

### Why the result difference cannot be normalized under accepted D4 0.77

- **The result record is the first result itself.** §6.2 makes the result record a protected record holding "the complete structured result", and a retry "returns that record".
- **The receipt is a disclosed loss, not an equivalent form.** §14.4 step 3 allows a restored instance to answer with a receipt "with the result record listed as missing since restore ⟨id⟩, never a recomputed result". Every rendering projection says "⟨kind⟩ missing since restore".
- **So the accepted contract gives the two states different observable behaviour.** Ordinary restore is entitled to produce this state. It is not entitled to call that state equal to the source. No "nonsemantic metadata" rule can absorb a difference that the accepted contract itself surfaces to clients and projections.
- **The missing key rows are the custody side of the same loss.** The stage has no key for a result it does not hold. The original's wrapped keys are not represented on the stage at all.
- **This is independent of the position/time question.** Even if the D4 owner accepted a relabeling σ for positions and an "informational" class for `committed_at` (the F-CL12-07 route), the result and key differences would remain.

### Protection view versus complete state

The protection projection is derived from inventory state. Its match proves only that the three inventory transitions' **effects** replayed. It says nothing about result content or key custody. This is the concrete instance of the proposal's own rule: "do not infer starting-cut equality from … matches on a subset of state."

### The falsification is structural, not confined to this fixture (inference)

1. M3 requires the selected archive to be "verified and inventoried as a recoverable copy" at the starting cut.
2. In this predecessor, all three inventory transitions of the archive's own copy commit **after** its cut (cut 9; decisions at canonical 10–12). This confirms, for every transition, the inference in F-CL12-07 that the 0.12 review left unshown.
3. Each of those transitions produces an `ArchiveCopy` result record, and the restored stage does not hold it.
4. So any schema-44 starting cut that satisfies M3's inventory requirement has a suffix that loses at least one result record. Choosing an earlier archive only lengthens that suffix.

**Consequence:** under ordinary §14.4 replay, the class "ordinary schema-44 archive plus inventory suffix" is empty, not merely this fixture.

**Condition on the inference:** it assumes the recovery log does not carry the sealed `ArchiveCopy` result and its key (§14.1 was not supplied). It also assumes no other accepted source of those records exists. The stage's behaviour and §14.4's receipt rule are consistent with both assumptions.

**Correction to my 0.12 review.** That review recommended a "minimal-suffix order isomorphism" route (E1–E5). It placed result records in the exact-equality class, but it did not notice that the minimal suffix itself necessarily loses its own result records. **That route is not available for this predecessor. I withdraw it.** E4 would have failed exactly as this probe did.

### Validity limits that do not weaken the negative

- **Which loader produced the stage.** The stage came from the candidate's source-version loader, not from the predecessor's ordinary restore. One genuine difference is enough to refuse, and the result loss matches §14.4. A future claim that "a better loader recovers the results" would need to name an accepted recovery source for them. That is the D4 owner's question, not a normalization question.
- **Unexplained head offset.** The head moved by +2 here; the 0.12 probe showed +3. Neither offset is explained, and E4's "what occupies those positions" stays open. This is immaterial to refusal.
- **Docstring overstates the harness.** The probe says "Fail on unexplained snapshot changes", but `differences()` only prints. A further unexpected column would have been visible in the log but would not have failed the run. The printed set is the evidence, and it is complete as logged.

### Notes on the suffix checker (harness only, not findings against the negative)

- **Fixture-specific length.** The checker hard-codes `len(suffix) == 6`.
- **Weak permission control.** The later-permission control is refused by length alone, so the operation-kind check is never exercised by a same-length counterfeit.
- **Unchecked values.** It checks copy identity for consistency across states, but not that the target is `local` / `off_machine = false`, and not the tenant.
- **Implication.** None of this matters for a refusal. It would all matter if this code were ever proposed as a product admission screen, which 0.13 correctly does not do.

---

## Q2. Refusal behaviour in the patch

### Pending migration, current registry absent

`require_current_source` runs on a `read_only=True` session in a `SET TRANSACTION READ ONLY` transaction. It keeps the subscription veto first and re-raises non-pending registry errors unchanged. It converts `migration_pending` to `schema_unsupported{reason=recovery_profile_unavailable}`, carrying `schema_version` and `code_version`.

The refusal is raised inside the `try` at `stage="migrate"` while the intent is still `prepared`. The existing handler then stops the child, rechecks the target and retires the intent.

The test confirms:
- exit 3, with `"reason": "recovery_profile_unavailable"`, `"schema_version": 44` and `"maintenance": "stopped"`;
- `assert_nothing_left`;
- no version-45 record;
- the `upms_worker` privilege unchanged.

No `migration_started` write remains anywhere in `upgrade()`. **This matches M3 and the M7 "known pending" row for a zero-profile candidate.**

### Previously started intent, even on a current registry

The check `previous["phase"] == "migration_started"` raises immediately after `checked_intent` and `server.admit()`. That is before the intent is rewritten, before the `try` block, before any `recover`-stage residue removal, and before launch.

The test crashes an upgrade at `upgrade.after_stop` (so the registry is current), forges the phase to `migration_started`, and adds a residue file. It then asserts:
- `upgrade` refuses `recovery_profile_unavailable`;
- `--abandon-prepared` refuses `migration_already_started`;
- the journal bytes and the residue are unchanged;
- status is 3;
- serving refuses `maintenance`.

Deleting the new `raise` would let the prepared intent overwrite the started intent, sweep the residue and publish. This test would fail on that, so the guard is test-sensitive. **Custody is preserved as M7 requires.**

### Current-registry preparation is unaffected

The intent is now always `prepared`. Current-registry runs go through read-only check → validate → stop → cleanup → publish. The retained tests pass:
- crash-at-each-cut rerun;
- `abandon-prepared`;
- second upgrade refused while the first runs;
- the source-stage marker fence.

The 22 unit tests include ordinary restore refusing a pending upgrade before sweeping, and ordinary exchange refusing a source-version stage.

---

## Findings

| ID | Severity | Kind | Finding | Earliest owner |
|---|---|---|---|---|
| F-CL13-01 | **Serious Challenge (concurred, strengthened)** | Draft/authority | The inventory-only profile is falsified by observable result and key-custody differences, which accepted D4 0.77 §§6.2 and 14.4 treat as a disclosed loss. By inference, every M3-conforming schema-44 starting cut loses at least its own inventory results under ordinary replay. So no inventory-only or ordinary-archive profile for this predecessor exists without new authority over which accepted artifacts preserve result records and keys. 0.13's zero-profile disposition is correct. | D4 restore/replay owner (§§6.2, 14.4); product owner for any new authority |
| F-CL13-02 | Material | Draft gap (owner-visible consequence) | 0.13 says the draft "admits zero profiles", but its owner-decision section lists only narrower ineligibility (no usable archive, blocking sends). The direct consequence is not stated: **no existing schema-44 instance can upgrade in place under this candidate.** Such instances keep their predecessor service and other recovery routes. Increment 16c as drafted therefore serves only fresh initializations. The owner needs this stated before any 16c adoption decision. | Contract author → product owner |
| F-CL13-03 | Material (conditional) | Lifecycle | **A started intent has no available exit.** The M7 supervised stopped-target restore is not implemented, and ordinary restore refuses any pending intent (`test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`). An instance carrying a `migration_started` intent written by an earlier candidate build (up to `f49d22b`, which still wrote that phase) is therefore closed to upgrade, abandonment, serving and in-place restore. Only distinct-target restore remains. This is custody as directed, not a defect. It is Material only if any pilot or staging instance ran an earlier candidate upgrade past the phase write. **Action:** inventory such instances before deploying `bfa6d46`. | Operator/contract author; D4 restore owner for M7 |
| F-CL13-04 | Minor | Code | The `intent["phase"] == "prepared"` condition was removed from the retirement guard. That is safe today, since the phase can no longer change within the attempt. But "never retire a started intent" now depends on control flow alone, and the C-5.4-6 counterfactual "retire `migration_started`" no longer has an enforcement point to mutate. **Fix:** reinstate the condition, or reread the on-disk phase before unlink. | D4 implementation |
| F-CL13-05 | Minor | Evidence | The two new enforcement points (the started-intent `raise` and the pending conversion) have no named entries in `review_mutants.py`. The patch only retargets an existing `errors.py` mutant, which the retained `startup_refused … reason=migration_pending` assertion still kills. Add clause-deletion mutants as the proposal requires. | Evidence owner |
| F-CL13-06 | Minor | Draft gap / typing | The started-intent refusal is raised outside the attempt `try`, so it carries no `stage` or `maintenance` fields, and its test does not assert them. M2 and M3 do not say whether this is a pre-attempt refusal (no fields) or an admitted-attempt failure. State one, then test it. | Contract author (§18 routing) |
| F-CL13-07 | Minor | Evidence binding | Only the probe log is bound in the proposal. The patch, probe `.py` and `.sh`, and both refusal logs are unbound. The refusal logs name no commit. The `.sh` copies the probe without a digest check. The probe ran against `f49d22b`, not `bfa6d46`. **Fix:** bind all of these, record the script digest in the log, and tie the refusal logs to `bfa6d46`. | Evidence owner |
| F-CL13-08 | Minor | Draft clarity | The M7 table row "registry known pending → require M3/M7 qualification … publish only after validation" and the M3 resume text still describe a path that no build can take. Annotate both with "for this candidate: refuse `recovery_profile_unavailable`" so the zero-profile state is not read as conditional admission. | Contract author |

---

## Status of carried 0.12 findings

| Finding | Status |
|---|---|
| F-CL12-01 to -03 | **Unverified.** 0.13 cites follow-up tests for conflict, missing-reference and archived-replica refusal and for the unresolved-copy record. No such logs or code were supplied. External and key custody qualification remains owed, as 0.13 says. |
| F-CL12-07 | **Sustained and extended** by F-CL13-01. The recommended route is withdrawn. |
| F-CL12-08 | **Partly addressed.** M3 now specifies a digest-only witness bound in the atomic intent, and correctly admits that a digest cannot supply missing results or keys. That admission is exactly why this profile fails. |
| F-CL12-04, -05, -10 to -12 | **Open,** as 0.13 states. |
| F-CL12-09 | **Routed** to the history/restore owners. This probe makes no historical claim. |

---

## Disposition

| Item | Disposition |
|---|---|
| Negative qualification of the inventory-only profile | **Confirmed.** The supplied evidence suffices to refuse. By inference the refusal covers the whole schema-44 ordinary-archive class, not just this fixture. No further evidence is needed to keep zero profiles. |
| Pending-upgrade refusal (patch) | **Behaviour correct by reading and by the supplied tests:** read-only, pre-write, typed and retiring a `prepared` intent. Not acceptance evidence until F-CL13-05 and F-CL13-07 are resolved. |
| Started-intent custody | **Correct.** It is preserved before launch or sweep, even on a current registry, and abandonment refuses. Lifecycle consequence: see F-CL13-03. |
| Current-registry preparation | **Unaffected,** per the retained tests. The full affected campaign (F-CL11-10) is still owed. |
| Probe suffix checker | **Evidence harness only.** Not a product admission screen, and not proposed as one. |
| Contract 0.13, implementation, increment 16c | Not assessed for acceptance. All keep proposal status. |

## Earliest owners and remaining evidence

- **Product owner:**
  - acknowledge F-CL13-02: no in-place upgrade of existing instances under this candidate;
  - acknowledge F-CL13-03 as a known custody consequence;
  - decide whether any future profile should be pursued. Pursuing one would require new authority from the D4 owner over result and key recoverability. This review proposes neither that authority nor any format change.
- **D4 restore/replay owner:** the only owner who could establish a recovery source or equivalence for suffix result records and keys. Until then, the class stays empty.
- **Contract author:** F-CL13-02, -06 and -08 text.
- **D4 implementation:** F-CL13-04.
- **Evidence owner:**
  - F-CL13-05 and -07;
  - the F-CL12-01 to -03 logs;
  - the full affected campaign and final assembly on `bfa6d46`.

## Limitations

- I did not see `checked_intent`, `server.admit`, the retirement and unlink code, `_stage_archive_at_source`, the §14.1 log-entry content for `archive_copy`, or the schema-44 DDL. F-CL13-01's structural inference is conditional on the log not carrying sealed results or keys.
- I read D4 0.77 only through the supplied excerpts.
- The `kill-at-each-cut` log line is truncated, so its exact cut list is unknown.
- No deployed predecessor artifact, real pilot instance, external store, forensic guard or corrected publication was involved in any supplied evidence.