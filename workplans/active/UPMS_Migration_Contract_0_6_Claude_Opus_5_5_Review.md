# Focused cross-family review: migration and serving contract proposal 0.6

| Item | Value |
|---|---|
| Reviewer / model | Claude Opus 5.5 (`claude-opus-5-5`), fresh session, tool-free |
| Candidate | `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_6.md` |
| Candidate SHA-256 (supplied label, not independently verified) | `811dbcc0924c384e0b7de2f833639170412951c6b611962e2fdc844b2fa53286` |
| **Design readiness** | **NO-PASS** |
| Date | 14 December 2026 |

**Independence.** This review is cross-family only for Codex's 0.6 changes. I am the same model that wrote the 0.5 review, and the same family that authored the 0.4 direct-child design (M1). My judgement on whether M1 is sound, and on whether my own F-CL05 findings were answered, is therefore not independent.

## 1. Verdict summary

| Subject | Verdict | Basis |
|---|---|---|
| F-CL05-01 resolution | **Partial** | Schedule A (unknown registry on first read) is resolved by M3's retirement of a `prepared` intent. Schedule B is not resolved for the admitted archives-only profile (F-CL06-02). Retirement also covers only registry refusals, which leaves a wider class of attempts that wrote nothing permanently stranded (F-CL06-01). |
| Safety core (M1, M2, M4, M5, M6, M9) | Holds within the stated envelope | F-CL05-02 and -04 through -12 are answered. Residuals are F-CL06-03 to -08. |
| Evidence amendment (F-CL05-03) | Adequate in design; adoption still pending | Missing counterfactuals are listed in F-CL06-05. Adoption requires the evidence owner's revision. |
| Owner decisions vs. proposed defaults | Mostly distinguishable | Two consequences needing owner decisions are not surfaced (F-CL06-02, F-CL06-06). |
| Implementation readiness | Conditional | M1, M2, M4, M5, M6 and M9 can proceed. M3's retirement rule and M7's restore path should wait for F-CL06-01 and -02. |

## 2. Serious Challenges

### F-CL06-01 · SERIOUS CHALLENGE · A `prepared` attempt that wrote nothing can be stranded by any refusal other than a registry refusal

**Owner:** D4 contract owner (Codex, as author of 0.6). The abandonment default in the repair is a proposal the product owner can accept or replace.

**Locators.**
- M3 "Failure before publication" (line 50): retirement applies only "after the initial read-only check reports an incompatible or unreadable registry". It then says: "Every other prepublication failure retains its intent."
- M3 Journal (line 47): a new intent begins `prepared` when its predecessor was durably `prepared`.
- M1.4 (line 24): enabled logical subscriptions are refused as `maintenance_profile` only after launch, through a cluster-wide SQL check.
- M7 row "Cluster stopped, any pending intent" (line 86): the intent is kept until a new intent supersedes it.
- M8 (lines 104–106): older binaries are excluded.

**Counterexample.**
1. An instance has an enabled logical subscription. Before the contract it served normally.
2. The operator runs `upms upgrade --confirm-offline-pilot`. M2 cannot see catalog state, so admission succeeds.
3. The intent is written as `prepared` and the child launches. The M1.4 subscription check refuses with `maintenance_profile`, before any write.
4. The stop is verified, but the intent is retained because the failure was not a registry refusal.
5. Every rerun carries `prepared` forward and fails in the same way.
6. `upmsd` now answers `maintenance`. Older binaries are barred. Disabling the subscription requires cluster administration outside the procedure. In-place restore is unavailable (F-CL06-02).

The same thing happens for any deterministic failure after launch and before the `migration_started` transition:
- a start or readiness failure (for example the M1.4/M9 `wal_level` conflict in F-CL06-07);
- a mismatch in peer or system identity;
- failed verification of session durability or preload state.

It also happens when the operator simply decides not to migrate: a `prepared` intent combined with a known-pending registry has no exit except completing the migration. If that migration then fails, the instance falls into Schedule B.

**Why this matters.** While an intent is `prepared`, no statement that can change the registry or canonical state has run. Retiring it after the child's exit has been verified restores the state before the attempt. That is the same justification 0.6 already accepts for registry refusals.

**Note on the earlier review.** Minimum repair (2) in my 0.5 review named only the registry outcome. 0.6 implemented that repair as written. The repair was too narrow for the class of failures.

**Minimum repair.**
1. Allow retirement of any intent that never synced `migration_started`, after any failure. Conditions:
   - no launch was attempted, or the actual child exit, PID-file absence and stopped status have all been verified;
   - the target has been rechecked;
   - scoped cleanup has been synced.

   Return the original typed failure.
2. Enforce read-only behaviour during the `prepared` phase, for example with `default_transaction_read_only` or a `READ ONLY` transaction. Ordering alone should not be what guarantees it.
3. Optionally, add an explicit operator abandonment command for a `prepared` intent. This would be a proposed default for owner choice.
4. Add the counterfactuals listed in F-CL06-05.

### F-CL06-02 · SERIOUS CHALLENGE · Schedule B persists: in-place restore of a journaled instance is unreachable, and the distinct-target fallback cannot prove the latest position in the archives-only pilot

**Owners:**
- D4 contract owner and restore owner, to specify a mechanism;
- product owner, for the decision on which consequence to accept.

**Locators.**
- M7 stopped-target restore (lines 96–100). It requires "the accepted live-owner and archive-first conditions". It says "this path never starts ordinary service for the old cluster". It mentions "a compatible isolated reader … if qualified" but leaves that reader unspecified.
- M7 (line 100): distinct-target restore "must meet the existing latest-log proof or accepted unproven acknowledgment/containment criteria".
- `restore_command.py:745–747`: every in-place logical restore calls `_guard_stopped`.
- `restore_command.py:681–701`: `_guard_stopped` runs `pg_start(cfg)` on the normal service endpoint, then `Instance(cfg)`, `instance.start()`, `configuration_applied()` and `guard_archive`.
- `restore_command.py:438`: `surviving = _local_log(...) if in_place else None`.
- D4 §14.4 step 2 (line 765): a surviving local log is a witness only "as the live writer's log in place".
- D4 §14.3 (line 739), last row: operator-error recovery without the replica is a restore "with the surviving local log, which proves the latest position".

**Counterexample (archives-only pilot, no replica log copy).**
1. A known migration fails deterministically, and §5.4 rolls the registry back to version N−1. The intent stays `migration_started`, and every rerun fails.
2. **In-place logical restore.** The live-owner proof and the archive-first guard are obtained only through `_guard_stopped`. That function:
   - starts ordinary service, which M7 forbids for the old cluster;
   - builds a serving `Instance` on a registry this build reports as `migration_pending`. I infer this fails as `live_instance_unreadable`, given `require_current` and §5.4's rule that an unknown version is rejected.
3. No qualified isolated reader exists.
4. The running-daemon path `_stop_live` is also closed, because `upmsd` refuses with `maintenance`.
5. **Distinct-target restore.** It runs with `in_place=False`, so the original's surviving log is not a witness. With no replica head, the result is `restore_unproven`. The instance opens only after `acknowledge-unproven`, under the core 6.29 §12.7 warning that deleted content may return and restrictions may be lost. The original's positions newer than the archive stay in custody, with no supported reader.
6. **Physical in-place corruption restore** (`physical_restore.py:288`) does not need the guard. However, M2 requires `archive_mode=off`, so a physical cut source does not appear to be available in the admitted profile. I have not examined this.

**Consequence.** No false eligibility results. But running a failed upgrade turns an instance whose operator-error recovery is a proven in-place restore into one whose only supported recovery is unproven. Before the contract, a rolled-back migration left a registry the older binary could serve. The 0.5 consequence, "no supported command can restore in place", still holds for Schedule B. The degradation is not disclosed in M7 or in the owner-decision list (line 176).

**Minimum repair.** The product owner chooses one, and it is recorded as an owner decision, not a default:

| Option | What it requires |
|---|---|
| (a) Qualified isolated reader | Specify a reader under M1 custody: private socket, never serving, schema-specific READ access to credential and position data only. It performs the §14.7 re-authentication and the §14.4 archive-first guard on a journaled cluster. |
| (b) Prior authorization | Add an M8 precondition. Under the lease and before `migration_started`, capture a verified local archive and the live owner's re-authenticated confirmation, bound to the attempt identity and its positions. The stopped-target restore consumes them. This changes when §14.7 authorization is obtained, so it is a D4 owner decision. |
| (c) Accept the fallback | Explicitly accept the unproven distinct-target fallback, and disclose it in the profile and the §14.3 protection statement. |

Whichever is chosen, add the Schedule B in-place and distinct-target branches to MIG-6, with "fallback reported as proven" as a counterfactual.

## 3. Other findings

| ID · severity | Locator | Gap | Minimum repair |
|---|---|---|---|
| **F-CL06-03 · Medium** | M7 line 98 ("original directory, including its pending intent … transitions together"); M8 line 104; `restore_command.py:628–646, 738` | The exchange's correctness depends on where the journal directory and the lease file sit relative to `cfg.data_dir`, and 0.6 does not bind that. **If the lease is inside:** `renameat2` swaps the lease inode while it is locked, which breaks M8's stable-lease assumption. A contender could then lock the new inode before `cleanup_retired` finishes. **If the journal is outside:** the new cluster, with a new system identifier, is fenced by an intent with a mismatched identity, and needs custody resolution. | State both locations. Require the lease to sit outside the exchanged directory and the intent to sit inside it, or define the alternative. Add both to MIG-6. |
| **F-CL06-04 · Medium** | M2 table (lines 30–41) | Admission does not refuse restore residue or restore state: `.restore-retired`, pending credential files (§14.7), or `restore_unproven` closure. An upgrade could therefore migrate an instance midway through restore cut-over. This is an inference, because `_retired` and the startup renames were not supplied. | Add an M2 refusal (for example `restore_in_progress`), or justify why it is safe. |
| **F-CL06-05 · Medium** | Evidence amendment (lines 137–145) | No counterfactual covers the sticky-state invariants: starting `prepared` after a `migration_started` predecessor, retiring a `migration_started` intent, or writing while `prepared`. Retirement after a non-registry failure is also uncovered, as are the F-CL06-02 branches. | Add these to MIG-2 and MIG-6. |
| **F-CL06-06 · Medium** | M5 line 71 | Rights still `sending` or `uncertain` after an exit 4 stay blocking "unless the ordinary accepted evidence for a transition is available". No such evidence is defined for a new daemon. Barriers on affected scopes can then fail indefinitely, and deletion requests stay pending. This preserves safety but has no liveness bound. Exit 4 is now an expected path. | Name the evidence or the recovery path, or list the permanent blocking as an owner-visible consequence in line 176. MIG-4 should observe a second barrier after restart. |
| **F-CL06-07 · Low** | M1.4 ("Preserve the effective service `wal_level`"); M9 ¶1 ("maintenance start itself does not force `wal_level`"); `daemon.py:2330` | The service start forces `replica`, while maintenance uses the file's value, so the two can differ. Example: a file `wal_level=minimal` with default `max_wal_senders` > 0. Ordinary service starts, but my recollection of PostgreSQL 16 (not verified here) is that the maintenance start fails deterministically, which feeds F-CL06-01. | Pass the service start's effective `wal_level` to the child, or refuse a mismatch in M2. |
| **F-CL06-08 · Low** | M2 line 28; M3 line 50; M4 line 54; D4 §18 | (a) `restore_incomplete` does not appear in the supplied §18 table. (b) The error code that carries `upmsd`'s `maintenance`, `instance_running` and `cluster_status_unknown` is not named. (c) The field for "a separate coordination outcome" after an uncertain retirement is unspecified. (d) An absent registry relation on the initial read-only check (for example undefined table) has no classification. | Text edits. |
| **F-CL06-09 · Low** | Line 151 header; M8 line 104; line 176 | (a) The change-map header still reads "Proposed 0.5 disposition". (b) M8 mixes an owner decision with Codex defaults (the flag). (c) The new §18 reasons are not listed among the Codex proposals. | Text edits. |

## 4. Disposition of F-CL05-01 to -12 in 0.6

| Finding | Assessment |
|---|---|
| 01 · SC | Schedule A resolved. The sticky `migration_started` state is sound. The archive-first guard and prior authorization are kept at the level of text, but they cannot be met for Schedule B. **Not resolved:** F-CL06-01 and -02. A recoverable exchange is sound if F-CL06-03 is bound. |
| 02 | Resolved. The reset happens before the first probe, genuine wait statuses are required, and signalling is serialized with waiting in the same thread. |
| 03 | Resolved in design: clauses C-5.4-5 to -11, cases MIG-1 to -7, clause-deletion mutants and a mapping to existing cases. Residual: F-CL06-05. The evidence owner must adopt it. |
| 04 | Resolved: typed rows (`maintenance_journal_unverified`, `maintenance_journal_invalid`) and `stage=recover`. |
| 05 | Resolved. A missing record supplies no veto, and the maintenance record is recognized by its shape and carries no weight. |
| 06 | Resolved. The `pg_start` option source is named. Residual: F-CL06-07. |
| 07 | Addressed by stating the limit. Residual: F-CL06-06. |
| 08 | Resolved. However, the veto runs after launch and feeds F-CL06-01. |
| 09 | Resolved through explicit M8 custody limits. Residual: F-CL06-03. |
| 10, 11 | Resolved. |
| 12 | (a)–(e) resolved. (f) The §18 excerpt is now supplied; residual F-CL06-08(a). |

## 5. Owner decisions vs. proposed defaults

- **Kept distinct:** the M9 exclusion, the M8 procedure for older binaries, and the 16c hold are owner decisions. The envelope, the flag, restore coordination and the evidence amendment are Codex proposals.
- **Not surfaced, but needing owner decisions:**
  - the consequence of the unproven fallback, or the choice among (a), (b) and (c) (F-CL06-02);
  - permanent blocking of `sending`/`uncertain` rights (F-CL06-06).
- **A default to label as such:** abandonment of a `prepared` intent (F-CL06-01 repair item 3).

## 6. Remaining evidence

- MIG-1 to MIG-7 are all unexecuted. The probes are observations reported in the proposal's prose. I did not examine raw outputs.
- Code divergence to resolve during implementation:
  - `restore_command.py:748–751` stops a running live database, where M7 requires a refusal.
  - `_guard_stopped` starts ordinary service.
  - `_publish` and `pg_running` operate by path, not on the pinned descriptor.
- 16c still requires the conforming assembly and case-specific evidence.

## 7. Material limits

- No tools were used and nothing was run. Excerpt hashes are labels only.
- Not supplied, so my inferences about them are unverified:
  - `daemon.Instance`, `runtime_lock`, `_retired`, `cleanup_retired`, `_local_log`, `guard_archive`;
  - the journal's location on disk;
  - D4 §§5.3, 6.1, 13.1, 14.5 and 14.6;
  - profile 0.60;
  - evidence 1.79 Appendix B and the existing case bodies;
  - the text of proposal 0.5. I compared the delta against the 0.5 review's locators only.
- PostgreSQL behaviour in F-CL06-07, and the claim that `max_logical_replication_workers=0` suppresses the launcher, come from recall, not from a check.

## 8. Disclosure

- **Material findings:** F-CL06-01 and -02 (Serious Challenges), and F-CL06-03 to -09, all from static review of the supplied corpus. I used no tools, launched no agents, made no repository or memory writes, and ran nothing.
- **Realized results or gate evidence:** none produced, run or prepared. No null envelope applies.
- **Variants evaluated:** none. I evaluated no analysis, pipeline, preprocessing, model or parameter variants.
- **Not done:** no ratification, implementation or acceptance claim is made.
