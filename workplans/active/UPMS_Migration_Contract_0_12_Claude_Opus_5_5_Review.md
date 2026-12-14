# Independent delta review: UPMS migration contract 0.12 and repair delta 773b544..067783f

**Date:** 14 December 2026 · **Reviewer:** Claude Opus 5.5 (Anthropic, AI) · **Mode:** no tools; read-only analysis of the supplied text.
**Draft:** `ea6477d` · **Repair delta:** `773b544..067783f` · **Author of draft and patch:** Codex.

## Conditions

- I ran no tests and did not recompute any digest. All test outcomes come from the supplied logs. All digests are recorded as supplied.
- I treated the supplied records and code as data.
- This record does not ratify contract 0.12 and does not accept increment 16c.
- I took the four owner choices as given and did not reopen them:
  - the qualified isolated reader;
  - the corrected-build-only path;
  - pre-write refusal of unrepresentable states;
  - forensic-only custody of the failed source.

## Inputs (SHA-256, as supplied)

| Digest | Input | Cross-check against supplied text |
|---|---|---|
| `aa4f951c…1573da` | `proposal-0.12.md` | — |
| `e6658911…2443` | `review-0.11.md` | Matches the proposal's 0.11-review row |
| `8fef43c4…634c` | `candidate-delta.patch` | Not bound inside the proposal |
| `97727018…a4b64a`¹ | `source-marker-pg.log` | Not bound inside the proposal |
| `2960c28d…be4c141` | `source-marker-unit.log` | Not bound inside the proposal |
| `eebba674…4b64a` | `source-replay-metadata-probe.log` | Matches the proposal text |
| `65105bec…64a` | `predecessor-stage-witness.log` | Matches the proposal text |
| `f6520d78…fa676`² | `predecessor-stage-witness.sh` | Not bound inside the proposal |
| `3369deab…0c5fa676` | `D4-0.77-sec-14.4-excerpt.md` | An excerpt; the proposal binds the full D4 0.77 (`508e0426…`) |

¹ Full digests are in the request header; they are abbreviated here only for width.

² The script runs its candidate side from `.dev/wt16m` and does not name a commit. It references `SOURCE_STAGE_MARKER`, so it postdates the marker change. Its binding to `067783f` specifically is not shown.

## Scope

**In scope**
1. The F-CL11-01/03 repairs and the F-CL11-05 marker gates.
2. The 0.12 build-binding and starting-state comparison rules, read against the D4 0.77 §14.4 excerpt.
3. The marker lifetime around a future corrected exchange.

**Out of scope:** M1–M6 and M8–M9 mechanics, the forensic producer, and any owner decision.

**Classification used in the findings:**
- **New:** a contradiction in the code or the draft.
- **Draft gap:** the contract text is incomplete or inconsistent.
- **Owed:** implementation or evidence that is deliberately missing.

---

## Q1. Executable repairs and marker gates

### What the delta does

| Repair | Change | Test |
|---|---|---|
| F-CL11-01 | After `replay`, with `source_stage` set, it refuses `restore_incomplete{step=replay, reason=source_state_unproved}` when `unresolved_entries` or `missing_references` is non-empty. | `test_unresolved_suffix_refuses_before_the_restore_record` appends an undecided `permission_revision` with no idempotency row. It asserts the refusal, `replaying` state, zero `canonical.restore_record` rows and an unchanged original local log. |
| F-CL11-03 | The log-suffix veto changes from truthy to `.get("replica_enabled") is not False`, so `True`, `None` and a missing key all refuse. The `KeyError` path is gone. | Three subtests (`True`, `None`, `{}`), all asserting `stage_requires_offsite`. |
| F-CL11-05 | It writes `.restore-source-stage` (content: `restore_id`) and fsyncs the directory before `_load`. `require_no_source_stage` uses `lstat` and treats any `OSError` other than ENOENT as refusal. The check runs in four places: `daemon.require_no_launch_record`, `upgrade.take_upgrade_lease` (after the lease), the `worker` before `Guard`, and the top of `_publish`. | One test per entry point. Each asserts refusal before side effects: no launch record, status 3, no `.restore-retired`, and the marker preserved. |
| F-CL11-10 (partial) | Ordinary `_load` now runs `_schema_admissible` before computing `archive_version`. | Covered indirectly by the 22 unit tests and one ordinary in-place test. |

**Mutant sensitivity.** Deleting any one of the four marker calls, or the marker write, fails a test. Reverting the veto to truthiness fails the `None` and `{}` subtests. Three deletions fail no test:
- the `missing_references` disjunct;
- the archive-row SQL veto;
- the non-ENOENT `OSError` refusal path.

**What is not there.** There is no corrected publisher, no orchestrator, no supervised completion and no marker removal. The test's "corrected" migration is still the build's own migration 45 (`migrate.migrate(admin).applied == [45]`). The test also shows that `migrate.migrate` and `migrate.serve` accept the marked stage at library level. So the failing and corrected plans are still never distinguished; they are only fenced at command entry. `_SOURCE_STAGE_BUILD_VERSION = 45` is unchanged, so F-CL11-02 has no code response in this delta.

### Findings

| ID | Severity | Kind | Finding | Earliest owner |
|---|---|---|---|---|
| F-CL12-01 | Material | New (code vs 0.12 M7.4) | **The replay gate enumerates two keys and omits conflicting outcomes and other containment.** M7.4 says to refuse "unresolved entries, conflicting outcomes, missing references". §14.4 step 3 also contains a scope when an idempotency row conflicts with a decision or cannot be read, and when an authenticated entry cannot be applied. The 0.11 review identified `outcome_conflicts` as a separate `leave` path. If any of these is reported outside `unresolved_entries`, an `open`/`proven` stage with a contained scope still passes. This is the F-CL11-01 Serious Challenge in a narrower form. **Fix:** refuse positively, so that any contained scope or any `leave` call refuses, rather than listing keys. Add tests for `missing_references` and for a conflicting row. | D4 implementation; the report shape is set by the §14.4 replay owner |
| F-CL12-02 | Material (Minor if the column is `NOT NULL`) | New | **The archive-row veto is still SQL-truthy.** `WHERE … AND replica_enabled` does not select NULL rows. That contradicts the new comment "require every archived configuration … to be archives-only". The branch is also untested. **Fix:** use `replica_enabled IS NOT FALSE`, and add one test that seeds `canonical.backup_config`. | D4 implementation |
| F-CL12-03 | Material | Owed (F-CL11-04 sharpened) | **An accepted duty is visible in the excerpt.** §14.4 step 1 says: "Every archive restore writes an unresolved-copy entry (§14.5)." The source stage skips `_bind_restore_copy`, and nothing shows where, or whether, the stage writes that entry. §14.5 also defines `remote` and `declared_off_machine` archive targets, which the replica-only veto does not consider. Until the duty inventory is confirmed, the archives-only stage may be dropping an accepted obligation, which 0.12 forbids. | §14.5 backup owner (inventory); D4 implementation |
| F-CL12-04 | Material | Draft gap and Owed | **The marker fence is at command entry, and its reach is stated two ways.** The disposition table says "Ordinary commands refuse a marked stage". M7.4 enumerates daemon, workers, upgrade and ordinary exchange, and the code matches that list. Not shown: physical restore intake, test or discovery restore, `restore resolve`/`acknowledge-unproven`, backup jobs, `status`, and whether `sweep_staging` treats a marked, unpublished stage as sweepable residue. The library seams are demonstrably not fenced. **Fix:** make the draft give one authoritative list, and have the evidence exercise every entry on it. | Contract author; evidence owner |
| F-CL12-05 | Minor | Draft gap | **The marker refusal has no row or type in the draft.** Upgrade raises `schema_unsupported{reason=maintenance}` immediately after the lease, before admission. M2 says pre-admission refusals are `unsupported_in_slice` reasons, and binds `maintenance` for serving startup only. No M2, M4 or M7 row places the marker in the decision order relative to status, journal or running cluster. | Contract author (§18 routing) |
| F-CL12-06 | Minor | New | In the source-stage refusal branch, `max(ver for ver, _ in m["schema"])` is evaluated inside the `raise`. An empty or malformed schema would therefore produce an untyped `ValueError` instead of `recovery_profile_unavailable`, unless `check_manifest` guarantees a non-empty list of pairs. | D4 implementation |

**Verification note, not a finding.** `daemon.py` calls `recovery.require_no_source_stage`, but the delta adds no import there. The passing daemon refusal suggests an existing alias for `upms.restore`. Confirm that binding.

**Ordinary restore.** By reading, ordinary paths are unaffected: a marker-free `lstat` returns, and the `_load` reorder is an improvement. One behaviour change exists: an ENOTDIR or EACCES on `data_dir` now refuses `maintenance` earlier. The regression evidence is still 22 unit tests plus one ordinary in-place PostgreSQL test. F-CL11-10's full ordinary restore, backup and serving run is still owed.

---

## Q2. Build binding and starting-state comparison against §14.4

### Build binding

The 0.12 text is coherent. It binds the deployed source registry and digests, the journaled plan and its durable states, and a measured corrected-build artifact identity. It also says a matching numeric version or digest set gives no qualification. The code still keys on `CODE_VERSION == 45`. That is expected, since this is deliberately missing implementation, but F-CL11-02 stays open.

### Starting state: what §14.4 does and does not give

Under §14.4 step 3, a committed suffix entry is applied "from its replayable state and allocated identities". The excerpt also says canonical and log positions "count different things", and that the cut binds through idempotency rows. Ordinary replay therefore preserves identities, revision numbers, effects and receipts. It assigns fresh canonical positions and times. Both witnesses show exactly this.

Ordinary restore is behaving as accepted. 0.12 is right that §14.4 authorizes no identical-cut claim.

| ID | Severity | Kind | Finding | Earliest owner |
|---|---|---|---|---|
| F-CL12-07 | Serious Challenge | Draft gap (concurs with and sharpens Codex's challenge) | **For this profile, "exact equality" is not reachable, so the profile depends entirely on an equivalence that has no accepting authority.** <br>• The log does not carry the original canonical commit time (0.12: "a frame's append time is not the original canonical commit timestamp"). <br>• The probe's current inventory entry sits at 13, just before the post-archive commit at 14. That suggests the archive's own inventory transition always lands after its own cut. I infer this; it is not shown. <br>If that holds, every ordinarily produced archive has a non-empty suffix with at least one drifted row. The "exact equality" branch is then vacuous, and the first profile qualifies only if the D4 owner accepts a version-specific equivalence. No such acceptance exists. | D4 restore/replay owner (§14.4), with product-owner acceptance; contract author to state it |
| F-CL12-08 | Material | Draft gap | **The witness's form, storage and timing are unspecified, and they conflict with the intent's content rule.** The comparison rule and reference must be fixed before writes, because "the failed source cannot supply a new reference cut". Yet M3 also says the intent has "operational identities only" and no canonical content. The draft must say whether the witness is a digest over a normalized projection or a retained snapshot, where it lives, and how its rule-set digest is bound in `migration_started`. | Contract author |
| F-CL12-09 | Question, outside 16c | Possible upstream issue | **Time drift may weaken restrictions historically.** If any history or as-of authorization evaluates permission state by `committed_at` or by canonical position, replay moves a restriction's effective point later. In the predecessor witness, revision 3 (`----`) would take effect about 7 s later. Over that interval an as-of view would show the earlier `r---` grant in force. Grants drift in the safe direction; restrictions drift in the unsafe one. Ordinary proven restores would already have this property, so it is not a 16c finding. I note it for the restore owner without assessing it. | D4 §14.4 owner and core §12.4 |

### Which fields stay semantic

| Class | Examples | Rule |
|---|---|---|
| Identity and effect | allocated identities, tenant/scope binding, revision numbers and entries, restrictions, tombstones, barriers, idempotency rows/outcomes/receipts, result records, payload/key/copy references, inventory archive id/digest/cut, log head position+hash | Exact equality. This class is unaffected by the drift and is already partly shown for one revision. |
| Canonical position | `commit_position`, tenant head, any column storing a canonical position as a reference, client cursors | **Semantic.** They participate in ordering, cross-references, authorization-at-position and feeds. A position can be equivalent only under a fixed, order-preserving relabeling σ, and only if all three hold: (a) every internal reference maps consistently through σ; (b) no external holder references a relabeled position (delivered receipts, manifests, pin rows, cursors); (c) the staged positions vacated below σ's images are not readable as aliases. |
| Commit time | `committed_at` | **Cannot be reproduced** from archive and log. It is equivalent only where the D4 owner classifies it as informational for that row kind, with no temporal, authorization, deadline or coverage reader. Otherwise refuse. |

### Defensible route, and the smallest evidence

**Recommended first profile: refuse by default, with a minimal-suffix order isomorphism.**

1. **Admit only a minimal suffix.** The only suffix entries are the guard archive's own inventory and log transitions. M8 would add a step: quiesce, then take the archive, then stop. Any other canonical suffix entry, including any permission, restriction or configuration revision, refuses before writes with `archive_guard_unavailable`. This removes the timestamp question for authorization-bearing rows.
2. **Compare in two parts.** For each suffix row, require exact equality of all identity and effect columns, plus a σ that is order-preserving and reference-consistent. For the inventory row's `committed_at`, require an owner-accepted "informational" classification, or refuse.

**Smallest evidence to qualify:**
- **E1.** An inventory of every position- and time-bearing column and every reader, taken from the deployed schema-44 artifact, not from current code.
- **E2.** D4-owner acceptance of that classification as the version-specific equivalence.
- **E3.** A defined normalized witness, captured read-only before writes, with its rule digest in `migration_started` (F-CL12-08).
- **E4.** One real-predecessor run with the minimal suffix: a whole-schema comparison with zero unclassified differences, σ verified, and an explanation of the uniform +3 offset. That means saying what occupies staged positions 14–16 and whether a client-readable surface exposes them.
- **E5.** Pre-write refusal counterfactuals for three cases: a suffix containing a restriction revision, a permuted σ, and an unclassified time column.

**To refuse the first profile, nothing more is needed.** The probe, the predecessor witness and the absence of accepted equivalence authority already make it unqualified under 0.12's own text.

---

## Q3. Marker lifetime around a future corrected exchange

| Point | Active directory | Fence | Assessment |
|---|---|---|---|
| Crash during load or replay | Original, with its journal | Journal | Safe. The stage is private residue; sweep semantics for a marked stage are not stated (F-CL12-04). |
| Stage `open` or corrected, before exchange | Original | Journal; `_publish` refuses the stage | Safe at command level. |
| Exchange visible, parent sync uncertain | Either one | Journal (original) or marker (stage) | **This is the marker's main value.** Without it, a post-exchange crash would leave an `open` instance with no journal and pending credentials, and ordinary startup would rename the credentials and serve. Both outcomes are now fenced. |
| Marker unlink and sync | Stage | None once absence is visible | See F-CL12-11. |
| Startup credential renames | Stage | Ordinary gates | Renames can only happen after the marker is removed, because ordinary startup refuses a marked directory. "At startup verify that the published stage is the admitted corrected instance" therefore has to be satisfied by the supervised completion *before* unlink; by startup, the marker evidence is gone. Clarify the text. |

| ID | Severity | Kind | Finding | Earliest owner |
|---|---|---|---|---|
| F-CL12-10 | Material | Draft gap | **The marker binds only `restore_id`, but completion must "recheck the same bindings".** After an interrupted exchange, the journal sits in retained custody, and `restore_state` carries no attempt identity (F-CL11-09). Nothing durable then links the active marked directory to the original attempt, plan, archive and head, corrected build, or validation result. **Fix:** make the marker, or a companion stage record written temp-then-rename-then-fsync, bind: instance identity, original attempt id and plan digest, archive id/digest, head position/hash, `restore_id`, corrected-build identity, phase (`loading` → `replayed` → `corrected` → `validated`), and the validation digest. | Contract author; D4 restore owner |
| F-CL12-11 | Material | Draft gap | **Marker removal is the serving-visibility transition, but it lacks M3 publication semantics.** Three things are missing: <br>• a typed reply for a sync failure after unlink (the equivalent of `publication_uncertain`); <br>• a requirement that ordinary startup sync the instance directory before relying on marker absence (the journal-directory sync covers this only if it is the same directory, which is not shown); <br>• a rule for a marker resurrected *after* serving has begun. In that last case the state has advanced, so a literal "recheck the same bindings" fails, and the instance stays closed until custody is resolved. Mark the phase `published` durably before unlink so that completion can recognize the case. | Contract author |
| F-CL12-12 | Material | Draft gap and Owed | **No existing route can perform completion.** `_publish`, restore admission through `require_no_launch_record`, and daemon start all refuse a marked active directory. Completion must be a new path. After exchange the active directory has no journal, and the M7 table has no "marker present × {stopped, running, unknown}" rows, so the draft must say which M7 checks completion inherits. It must also say how completion interacts with the one-retired-instance guard. | Contract author; D4 restore owner |

The pre-load marker write followed by a directory fsync is correctly placed.

---

## Disposition

| Item | Disposition |
|---|---|
| F-CL11-01 | **Partially repaired.** The closure gate exists and has one test. It stays open on F-CL12-01, and the starting-state comparison is absent. |
| F-CL11-02 | **Open.** Draft text is adequate; there is no code change. |
| F-CL11-03 | **Log branch closed with tests.** Archive-row branch open (F-CL12-02). |
| F-CL11-04 | **Open, sharpened** by the §14.4 unresolved-copy duty (F-CL12-03). |
| F-CL11-05 | **The direction is coherent.** A command-level fence is implemented and tested at the four named entry points. The corrected publisher, completion, binding content and removal semantics are absent (F-CL12-04, -10 to -12). |
| F-CL11-06 to -09, -11 | Not addressed by this delta. -07 is partly supplemented by a source-checkout predecessor, not a deployed artifact. |
| F-CL11-10, -12 | Partly addressed (the `_load` reorder; per-gate tests). Still open. |
| Starting-state profile | **Unqualified.** The defensible route requires D4-owner authority (F-CL12-07). Refusal is already supported by the supplied evidence. |
| Delta as closing evidence | **Not acceptable.** Before re-review it needs: F-CL12-01 and -02 fixed with tests, the F-CL12-03 inventory, and draft revisions for F-CL12-04/05/08/10/11/12. |
| Contract 0.12 and increment 16c | Not assessed for acceptance. Both keep proposal status. |

## Limitations

- I did not see the source of `replay` (its report keys), `_bind_restore_copy`, `_write_file`, `check_manifest`, `refused_maintenance`, the daemon's `recovery` binding, or the schema-44 DDL. The Q2 field classification and F-CL12-01/02 are conditional on that unseen code.
- I read only the D4 0.77 excerpt (§14.4 and the start of §14.5), not the full bound specification.
- The inference that the archive's own inventory transition lands after its cut rests on a single probe ordering.
- The test logs and the witness's candidate side are not shown to correspond exactly to `067783f`.
- No actual failed production instance, deployed predecessor artifact, external marker store, forensic guard or corrected publication was involved in any supplied evidence.