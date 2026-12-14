# Independent review: UPMS contract 0.11 and executable source-stage slice

**Date:** 14 December 2026 · **Reviewer:** Claude Opus 5.5 (Anthropic, AI) · **Mode:** no tools; read-only analysis of supplied text

**Base:** `2a9ecd7` · **Author of proposal and patch:** Codex

**Conditions.** I executed no tests. The test outcomes are only what the author-supplied log reports. I did not recompute the input digests; they are recorded as supplied. Supplied records and source were treated as data. This record neither ratifies contract 0.11 nor accepts the increment. The owner's earlier choices were the qualified isolated reader, a corrected-build-only path, pre-write refusal of unrepresentable states, and a forensic-only guard. I took those as given and did not reopen them.

## Inputs (SHA-256, as supplied)

| Digest | Input |
|---|---|
| `d26bf6a20928cbe57640ddfdac61b8acae4aec5ff279cea57605c22520f745f3` | `contract-0.11.md` |
| `f7adbcb35611b3364a641ad0864a8bb273b13ebc3b9b7fb75a5bb81ddddbbbed` | `candidate.patch` |
| `a74c1a7916bd8b28d7f9f2a7cd3ca098769076756783734671b89fce2d37148d` | `source-stage-focused.log` |

The excerpts of `stage_loaded`, `replay` and `BackupConfig.apply_decided`/`check_closure` were supplied without digests. I used them as context only.

## Scope

**In scope**
- `_stage_archive_at_source`, `_load(source_stage=True)`, `_SourceStageCommitter`, and `_complete(source_stage=True)`.
- The `require_schema` seam in `Committer` and `LoggedOperations`.
- The `check_manifest` forensic refusal.
- The four focused tests and their log.
- How these bear on F-CL10-01 and F-CL10-02.

**Out of scope:** acceptance of contract 0.11 or increment 16c, the M1–M6/M8–M9 process and serving mechanics, and owner decisions.

## Against the two 0.10 Serious Challenges

**F-CL10-01, exact schema replay: partially addressed for one fixed profile.**

What the patch does:
- The manifest `schema` must equal the build's own `[[version, digest]]` list for versions ≤44.
- Only that registry is installed.
- Both refusal subtests leave no `upms_migration` namespace.
- Replay and finalization run under a committer that requires the exact ≤44 registry and a `replaying`/`proven`/`surviving_in_place`/no-socket restore row.
- The hooks report version 44 at `before_log_apply`, `after_replay` and `after_purge`.
- Ordinary `serve` refuses `migration_pending` at 44.

Not addressed: see F-CL11-02, F-CL11-07 and F-CL11-08.

**F-CL10-02, no external binding: partially addressed.**

What the patch does:
- It skips `restore_remote` and `_bind_restore_copy`.
- It refuses `replica_enabled` in canonical rows or the log prefix.
- The private committer requires a NULL replica socket.
- On the happy path, mocks show the two named remote functions are not reached.

Not addressed: see F-CL11-03 and F-CL11-04. There is also no positive witness that the stage has no external effects at all.

## Findings

"New" means a contradiction found in the patch against 0.11 or its own stated intent. "Owed" means evidence that is explicitly missing.

| ID | Severity | Kind | Finding | Owning domain |
|---|---|---|---|---|
| F-CL11-01 | Serious Challenge | New | **The replay outcome is not gated.** The helper returns `_complete`'s result without refusing non-empty `unresolved_entries`, `missing_references`, or `outcome_conflicts` (all of which call `leave`). Examples: a prefix entry whose decision was never flushed, or an unreadable stored result. Either yields an `open`/`proven` stage with contained scopes, which is not the starting canonical state. M3/M7 require reproduction of that state. Admission's "prefix must close without source writes" check is absent from the slice, so nothing enforces it. Refuse before the restore record or `open` is written, and add a test with an undecided suffix entry. | D4 implementation (Codex); replay semantics belong to the restore/replay owner (§14.4) |
| F-CL11-02 | Serious Challenge | New | **Reducer qualification is keyed on `CODE_VERSION == 45`, not on the code that replays.** M7.4 makes the source-version reducers and the restore-record/purge writer part of reader qualification. The patch's comment ("45 changes only the worker's registry grants") is an unevidenced argument. A corrected build that redefines migration 45 but keeps its version number passes the gate even if handlers, replay or purge changed. The profile also does not consume the intent's original plan digests. Bind the profile to the source digest set plus an identity of the reducer/finalizer code and the recorded plan, with per-build evidence. | D4 implementation; evidence owner |
| F-CL11-03 | Material | New | **The off-site veto is narrower than its own comment.** The comment says to refuse a "formerly enabled or undecided" revision. The code refuses only a truthy `replica_enabled`, so a null or undecided value passes, and a missing key raises an untyped `KeyError`. Only the log-suffix branch is tested; the archive-row branch (`canonical.backup_config`) is not. | D4 implementation |
| F-CL11-04 | Material | Owed | **Completeness of the external-obligation set.** The patch treats `replica_enabled` as the only external duty. It does not show what `_bind_restore_copy(..., replica=False)` does in an ordinary archives-only restore. If it records anything there, skipping it drops an accepted duty, which 0.11 forbids. The inventory columns matching the *source* does not prove they match an ordinary archives-only finalization. Also absent: enumeration of marker or off-machine target effects, and a sandboxed witness of no writes outside the stage. | Backup/replica owner (confirm inventory); D4 implementation |
| F-CL11-05 | Material | New (contract level) | **The intermediate stage is indistinguishable from an ordinary instance with a pending upgrade.** After the helper runs, the stage is `open`/`proven` at registry 44 with pending credentials. Nothing in it marks "source stage, correction required, not publishable". An exchange or ordinary upgrade at that point would run the build's own migration 45. That is the "old-version replacement requiring the known failing plan" that M7 forbids. The only prevention is the orchestrator, which does not exist yet. In the test, the "corrected" migration is simply the build's 45, so the failing and corrected plans are never distinguished. 0.11 itself prescribes `open` before correction. Either add a durable stage-only gate that ordinary upgrade and exchange refuse, or reorder the steps. Reordering would need the contract author to revise and the owner to accept. | Contract author; D4 restore owner |
| F-CL11-06 | Material | New (witness vs contract) | **The forensic test exercises the shape 0.11 forbids.** It builds an ordinary-`FORMAT` archive re-signed with the service kit and asserts the signature is *identical* to the service archive's. M7.3 requires separate magic, a domain-separated signature, and unrecognizability by older binaries. The `check_manifest` refusal protects only patched binaries. Whether base `2a9ecd7` rejects the unknown key is not shown. Further gaps: <br>• The refusal is a single-string denylist; an allowlist of ordinary purposes would be safer. <br>• It is not shown to fire before any content is extracted into the work directory. <br>• Physical, discovery, test-restore and distinct-target intakes are not exercised. <br>This counts as defense in depth only, not as the forensic guard. | D4 forensic custody (producer absent); evidence owner |
| F-CL11-07 | Material | Owed | **The predecessor is synthetic.** The source archive and log come from current-build code, with `migrate.require_current` monkeypatched for the whole process. This does not meet 0.11's "real predecessor instances" requirement. The exact-digest check fails safe on schema text, but log-body, archive-format and reducer differences between the deployed 44 release and the current build are undetected. | Evidence owner |
| F-CL11-08 | Material | Owed | **The starting-state comparison is narrow.** It covers the latest permission revision and eight `backup_inventory` columns, with one operation kind replayed (`permission_revision`). Not compared: identities, controls, restrictions beyond this one revision, tombstones, history, payloads, key inventory, idempotency rows. Other operation kinds could reach direct `migrate.require_current` callers outside the new seam and fail at 44; whether they do is unknown. | Evidence owner; D4 implementation |
| F-CL11-09 | Material | Owed (contract assigns to caller) | **The provenance claim is written on caller-supplied bytes.** The helper records `proof=proven` and `log_source=surviving_in_place` without establishing in-place provenance, latest-ness against other heads, or a link to the journal attempt or plan. `restore_state` carries no attempt identity. The head is bound by length plus last-frame hash, so prefix integrity depends on `prove()` chaining; state that dependency or bind a prefix digest. The `len(frames) != expected_head` advancement refusal is untested; only a wrong digest is tested. | Orchestrator / D4 restore owner |
| F-CL11-10 | Minor | Owed | **Ordinary restore impact is unverified.** Several changes reach all restores or serving: <br>• `check_manifest` changes for every archive. <br>• `_load` now computes `archive_version` before `_schema_admissible`. An empty or malformed schema could surface as `ValueError` instead of a typed refusal, unless `check_manifest` already guarantees the shape. <br>• A new overridable `require_schema` seam sits on the serving schema guard. <br>No ordinary restore, backup or serving regression run appears in the log (4 tests). | D4 implementation; evidence owner |
| F-CL11-11 | Minor | New | `fault_class="corruption"` is hard-coded for migration-failure recovery, and its effect on restore-record or containment semantics is not justified. | D4 restore owner |
| F-CL11-12 | Minor | Owed | **The tests are not mutant-sensitive.** No current test fails if any of these is deleted: <br>• the `CODE_VERSION` gate <br>• the `_SourceStageCommitter` restore-row predicate <br>• the head-length check <br>• the archive-row replica query <br>• the `_complete` scratch/remote guard <br>Retry with residue is also untested: stale pending credentials from an earlier `restore_id`, an `exist_ok` directory, `_fresh` on a non-empty stage, or a crash between `stage_loaded` and `_complete`. | Evidence owner |

**What real replay suggests about qualifying the canonical state.** Inventory equality after a post-archive suffix shows that, for this one case, the bookkeeping is reconstructible. F-CL11-01 shows the general claim depends on admission proving the prefix closes, which the slice does not check. F-CL11-02 shows reconstruction is only as good as compatibility between the source and current reducers, which is unqualified. These are gaps in evidence and gating. They do not contradict the 0.11 design itself, except F-CL11-05.

**Sound elements.**
- Exact digest-set equality on the manifest schema.
- Refusal before any schema install.
- The private committer's restore-row predicate.
- The ordinary `_complete` path is logically unchanged.
- An ordinary startup on a stranded `replaying` stage would fail safe on the registry mismatch.
- The original local log is unchanged.
- Credentials exist only as pending files.

## Disposition

- **Isolated slice:** the direction is sound, but it is **not acceptable as closing evidence**. F-CL11-01 and -02 need code changes, and F-CL11-03 needs a fix, before re-review. F-CL11-05 needs a decision by the contract author and the owner.
- **F-CL10-01:** remains **open, partially addressed**. Blocked by F-CL11-02, -07 and -08.
- **F-CL10-02:** remains **open, partially addressed**. Blocked by F-CL11-03 and -04 and by the missing witness of no external effects.
- **Contract 0.11 and increment 16c:** not assessed for acceptance. Both keep proposal status. F-CL11-05 is the only finding that bears on the contract text.
- **Ordinary restore:** reading the diff showed no behavioral regression, but this is unverified (F-CL11-10).

## Evidence still owed

1. **Product path, all currently absent.** The helper has no CLI or orchestrator caller. Missing pieces:
   - M3 plan admission and journal binding: plan digests, archive witness and head.
   - The M7.2 failed-source isolated reader.
   - A real M7.3 forensic producer with separate magic and signature, durable custody, and key-custody accounting.
   - Corrected-build integration: run the corrected plan in the stage and validate preservation and the registry.
   - Pending-credential and directory fsync (F-CL10-05).
   - Exchange on the `retain` branch.
   - Startup renames, and both active-directory outcomes.
2. **A real 44-release predecessor** producing the archive and log, with no guard monkeypatching (F-CL11-07).
3. **A broad starting-state comparison** over every 0.11 category and every operation kind in the suffix, including undecided and unreadable entries (F-CL11-01, -08).
4. **External effects:** the external-obligation inventory, `_bind_restore_copy` semantics in non-replica mode, archive-row and undecided replica cases, and a sandboxed witness of no writes or network activity outside the stage (F-CL11-03, -04).
5. **An all-route forensic campaign:** ordinary, physical, discovery, test-restore and distinct-target intakes. It should include refusal before extraction and refusal by a base `2a9ecd7` binary, using a genuine forensic artifact (F-CL11-06).
6. **Advancement refusal, retry and residue, and crash-between-steps cases,** plus clause-deletion mutants for each new guard (F-CL11-09, -12).
7. **A full ordinary restore, backup and serving regression run** on the patched tree (F-CL11-10).