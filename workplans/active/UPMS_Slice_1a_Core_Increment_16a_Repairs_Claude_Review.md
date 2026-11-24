# UPMS Slice 1a-core Increment 16a Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Model:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). This is outside the author's family (GPT-6.2 Sol).
- **Harness:** Claude Code (Agent SDK), as a read-only subagent. I launched no agents.
- **Date:** 24 November 2026.
- **Subject:** `.dev/wt16r` at `d24753121e6987fe98fd1eb241c36c5fef7a5563`, a clean worktree.
  - Subject diff `cfe9873..d247531`: 22 files, +827/−176.
  - Commits: `f509569` (repairs), `fe2e6bf` and `d247531` (test fixes).
- **Independence:** I read Astra's round-one record as the package allows. I read no round-two Astra record.

## 2. Files and hashes checked

- **The request:** `bfd1ee70dcef11094369cc91d898313b02c6f4810635a34d10931cc09d6dafbc`, which matches.
- **Package files:** all 39 entries in the request's §3 match (`sha256sum -c`, no mismatch):

```
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
5a4c56435ebbcbdcbfe63fe6f5629535289941b4faf4d8f02bf0847497702b56  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16a.md
8fcf7d49095f64aa577cd9ea4da23d23a3557d51e5f09ddd8683f9d5884e31f7  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Claude_Review.md
48bb81b4bf455ca4144efd6e239e364f702bbc0f7324a46e7b4c0c1acd546e96  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Astra_Review.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
6e8e6ee805c128afae3714376070ddcba2d97c9b5cece2000d5ff3d8bbf511e5  .dev/runs/s16ar1/brief.md
12acab7e61834ee0991a58c84c92d270cfe6342c938bac12861ccd28930482a9  .dev/runs/s16ar1/report.md
90e5398bfead49a512198426dff47b9da29dabcddcb0e1659a1ddbf9b0e60fd4  .dev/wt16r/src/upms/README.md
37b4a7349c51e6e8953f5a5c228e159d14b7dad15e019eb4de84753cc0741a36  .dev/wt16r/src/upms/backup_worker.py
e3a05a679b3d69a788d3b7ba80ff079d2cef54207b0570e8b63bc5c764cd2881  .dev/wt16r/src/upms/cli.py
c708315388838245c585e17cf8a78f3fadea61be14334f4754748bc3ef557c7d  .dev/wt16r/src/upms/committer.py
0d36a92842438bffcb10e632fb6cf3b84c64f99dfaa971e236a93c985903a7f0  .dev/wt16r/src/upms/daemon.py
b21f8790f310f575ffcf4e36e29d30b3c4b0a77222432dd0beccdd20efc800c9  .dev/wt16r/src/upms/deletion.py
e762f471bc482b9f337ba3a59dcf8441de9cbef45330f3227c8f1be9465b2651  .dev/wt16r/src/upms/delivery.py
aee4d3579bef6f17bbfaf2f07309dc833935639653bb9afc3db826453949d56f  .dev/wt16r/src/upms/errors.py
fea2c6d4cd44c92fad181365470a73d5e0bdf0d85b4f0fd47066aa242df117ec  .dev/wt16r/src/upms/keys.py
b22ee574527b2adff9cfde81acfd864a7611bd2dbda6be5b2e84a43d508e8455  .dev/wt16r/src/upms/overview.py
f295691f9d9de2e93a8d5f89a3f0adcfdf181936624281437ea8c64e679bb3e2  .dev/wt16r/src/upms/physical_restore.py
494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7  .dev/wt16r/src/upms/purge.py
62bb42187568796de7a7a1ef637ce9a4c6c2592a95e4991a2208f9b0ac3559c3  .dev/wt16r/src/upms/reconcile.py
1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4  .dev/wt16r/src/upms/recovery_log.py
cc5af6a459fbe5fe80a9217cebd352387a3d7cbca90224ffc6cfba3cb0833c1a  .dev/wt16r/src/upms/restore.py
c5c7b19f60c86233010e6a6b94cee5cb121b788351fa12ab9f42bf2ea1edf884  .dev/wt16r/src/upms/restore_command.py
a7b70833f7651761b56be5e0252a55dd8761dc72fac391181f82f7147556445a  .dev/wt16r/src/upms/restore_coverage.py
2d4436fdf15e65950859e1512235d661c736dee0896843945f5ce8ac897de8cc  .dev/wt16r/tests/README.md
fd755d394b064dab9629289fda749f8160c8e74dadd25dd72cab1fe661771020  .dev/wt16r/tests/review_mutants.py
1e3414e9a8d9f9f2267e1e4aba3c7aaf8e95677d9c2349366048bdbcff94f712  .dev/wt16r/tests/test_overview.py
1916897c23ea585a7577a70542d25b0c26cc8cc214577fcee97f65563f03c49f  .dev/wt16r/tests/test_replica.py
d64f272e0e0558be5c62fcdd1a178b07e37ff8eb4e8164345575292bd3158af7  .dev/wt16r/tests/test_restore_assembly.py
168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5  .dev/wt16r/src/upms/lifecycle.py
dee2b9c5271f7b5ea4f473aa5722e476a8bff99754bf638cd00c084f40a77979  .dev/wt16r/src/upms/archive.py
d336a1654d4ca8e6e1310fa3f2c6bdfd291eb5df3da6998801807d18910c3bf9  .dev/wt16r/src/upms/backup.py
f64c5b93399e93cf88e3704106d3795da1b7b65d3abf22ac065762803fe0ff46  .dev/wt16r/src/upms/replica.py
53937a8101d6bdaf693b1c7eab3eb5ae408b0a64f5e90997e1c0ea25f9dd19b8  .dev/wt16r/src/upms/scope_controls.py
d1753853f83fd10e647ab6deba4aac200b1471cd1b7b8108244fd231d261ad28  .dev/wt16r/src/upms/history.py
57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a  .dev/wt16r/tests/base.py
```

## 3. SERIOUS CHALLENGE

None new.

SC-I16A-01 is unchanged and with the owner. The README now states both reviewers' dispositions accurately. The safe half (barrier reinstated, payload purged before opening, replacement listed missing) is now evidenced by a test and a mutant (see F4).

## 4. Disposition of round-one findings

**A01 (Astra): archive restore discarded the off-site log binding. Repaired.**
- The archive restore now stores `replica_log_socket` (`restore_command.py` `_stage_archive` → `restore.begin` → `stage_loaded`, `coalesce`).
- `attest_continuity` and `_complete` no longer pass a remote to `instance()`. They bind the copy through `_bind_restore_copy`, which:
  - requires the endpoint whenever the cut's configuration or the committed prefix's configuration enables the replica;
  - syncs the off-site copy and checks it is a prefix of the local log;
  - sets `verified_head`, so missing entries are re-sent.
- Replay calls `before_decision` before every recovered or row-derived decision, and again before the `restore` entry.
- The stored configuration governs after replay, so a replayed owner disable is honoured.
- Unavailability leaves the restore pending and closed: `Instance.start` catches it and sets `restore_pending`. Retries:
  - the same request identity resumes;
  - `attest_continuity` on a proven `replaying` state goes straight to `_complete`;
  - `acknowledge_unproven` accepts `replaying` with `proof = unproven`.
- `test_BK3_iii_offsite_lost_acknowledgments…` interrupts both decision acknowledgements and shows the restore stays closed and retries. The BK-3 (iii) test checks that the two log copies are byte-equal and both hold `attestation` and `restore` with their commits.
- One residual is benign. On the committed-`restore_resolution` path, `ops._after_commit` can append a disposition locally before the first `bind_copy`. Because `configure_offsite(verified_head=…)` makes the next bound append carry it, nothing is acknowledged local-only.

**A02 / F1: proof of the log head erased the canonical gap. Repaired in the product.**
- `_run_archive` passes `guard.cut_at`, or otherwise the command's start time, as `gap_end`. `begin` defaults to `_now()` for non-scratch restores. `_complete` falls back to `[cut_at, restore_state.started_at)`.
- Affirmation clears only `unproven_interval`. `gap_interval` is recorded from `gap` alone (`restore.py:646–647`, `659`).
- `_canonical_gap` gives an unbounded upper end with the text "gap end unknown" when the times cannot be ordered. Both endpoints rest on evidence.
- The BK-3 (iii) test brackets a post-cut capture and checks status, history, overview and a targeted read.
- The mutant has a problem: see N1.

**A03: the overview fallback dropped restore lines. Repaired for lines already read.**
- `partial_page` and its empty-locator fallback carry `restore_lines` and charge for them. They raise `NothingFits` when even those lines cannot fit.
- Two tests and two mutants cover this.
- A narrower residual remains: see N3.

**L-A04: one answer per candidate. Recorded as a limit, but the workaround it states is inaccurate:** see N2.

**F2: restore over a stopped instance skipped archive-first and re-authentication. Repaired.**
- `_guard_stopped` (`restore_command.py:596–630`):
  - brings up the stopped cluster;
  - checks the owner's entry against that instance's own hashes and server key (`owner_entry`);
  - starts the instance;
  - publishes and verifies the guard archive through `guard_archive`.
- It refuses `forbidden{reauthentication_required}` or `live_instance_unreadable` otherwise.
- Only an exchange marked `archived:` authorizes `cleanup_retired` to delete the old directory. The physical route writes `retain:`. Its original is kept, listed as `retained_instance` / `unknown_custody` in protection and deletion status, and further replacements are refused (`retained_replacement`).
- Tests and mutants exist for both routes.
- Limit: in replica mode the guard path refuses, because the product's replica binding is not built, which is safe.

**F3: crashed staging was untracked. Repaired.**
- `sweep_staging` runs under the `.cutover` lock at the start of every restore (`_restore_work`) and at `upmsd` start, after both locks are taken. It covers staging and the new `.⟨data⟩.restore-work-*` working directories.
- It stops a running staging cluster before removing it, and refuses if the cluster stays up.
- `restore_custody` holds deletion completion: `purge._completion` and `copy_state`, and `_status` adds a surface and `copies_may_exist`.
- Nothing can be swept while in use. Non-test restores hold `.cutover` throughout, and a daemon or test restore that cannot take it is refused.
- Residual: see N4.

**F4: pre-redaction-cut replay was untested. Repaired.** `test_BK1_X12_proven_pre_redaction_cut…` holds at `restore.after_purge` and shows the original's payload is gone before the instance opens. It also shows `not_found_or_unauthorized` and the replacement in `missing_references`. Mutant `c16a_r1_redaction_replay_skips_deletion` is valid.

**F5: the continuity refresh was untested. Repaired.** A marker written after the offer gives `revision_conflict`, an ineligible and changed candidate, and no `restore_continuity` row. Mutant `c16a_r1_continuity_uses_stale_offer` is valid.

**F6: the clock fence. Repaired with a position fence.** `created_position < unresolved_copy.commit_position` is applied in:
- `deletion._copies` (`min(commit_position)`, with a missing row giving the conservative hold);
- `keys.inventory_copies`, `destroy_retired`, `destroy_scope_key` and `reclaim_scope_wrappers`.

It is sound on every path. Positions are monotone within the restored branch, and both units from the cut and units created by replay precede the restore record. A later restore that replays an earlier `restore` entry recreates its row at a replay position above every unit it covers.

**F7: restore-reader snapshots were never swept. Repaired.** The worker sweeps its `⟨tenant⟩-restore` namespace under a shared reader lock in `upms-backup`'s private directory, inherited by the transfer process. That pattern does not match the serving worker's namespace, nor the reverse. Test and mutant are valid.

**F8 and F9: recorded as limits; accurate.**

## 5. New findings

**N1 (Medium; evidence, not product). Mutant `c16a_r1_affirmation_erases_canonical_gap` is masked and will survive its intended test.**
- *Where:* the mutant at `tests/review_mutants.py` targets `restore.py:488`. The fallback is at `restore.py:646–647`.
- *Counterexample:* with `gap_interval = NULL` added to the attestation update, `_complete` reads `gap = None` and recomputes `[cut_at, restore_state.started_at)`. The test asserts only:
  - one line naming the restore;
  - `lower < lost_at < upper`.

  `started_at` falls after the post-cut capture, so every assertion still passes. The mutant is equivalent for the claim as tested, so the request's PASS condition ("every `c16a_` mutant killed") cannot be met as written.
- *Repair (either):*
  - retarget the mutant so it also defeats the fallback, for example by deleting both the `begin` default and lines 646–647;
  - or assert in the test that the gap's upper bound equals the restore command's recorded start rather than the restore state's start, and rerun.

**N2 (Low; the limit's text is not fully truthful). L-A04's workaround, "the owner restarts the restore", does not work in place.**
- *Where:* `README.md:481`; the refusal paths are `restore_command.py:596–620` (`instance.archives is None` gives `live_instance_unreadable`) and `daemon.py:450` (`restore_prepare_live` is refused while a restore is pending).
- *Counterexample:* after an `unknown` answer the data directory holds a closed restored instance. `upms restore …` over it is refused on both the running and the stopped path.
- The owner must first move the directory aside. The moved directory holds decrypted keys and payloads, and it is not under the `.⟨data⟩.restore-*` names that `restore_custody` tracks.
- *Repair:* state the actual procedure in the limit (move or remove the closed instance, then restore into an empty destination) and name the moved directory as owner-held custody. Alternatively, let the restore command retire a closed, never-opened restored instance under a `retain:` marker.

**N3 (Low). The overview fallback can still omit restore lines that were never read.**
- *Where:* `overview.py:356–372`. `restore_lines` starts empty and is read only after scope checks and the snapshot query.
- *Counterexample:* the scan deadline expires during `scan.check()`, the authorization checks, the snapshot query, or `gap_lines` itself. `partial_page` then returns a partial overview with no `restore_coverage`, although a restore record with a gap exists. It shows zero items and its partial notice, so nothing is affirmatively misstated.
- *Repair:* in the fallback, when the lines are unread, read them in a separate bounded query or refuse through `NothingFits`.

**N4 (Low). Residue from an interrupted test restore is not custody.**
- *Where:* `restore_command.py:493` excludes `.⟨data⟩.restore-tests` from `_staging_dirs`.
- *Counterexample:* SIGKILL `upms restore test` mid-load. `job-*` keeps the decrypted archive parts, the scratch key store and the scratch cluster until the next test restore. Deletion status does not list it, so completion can advance once the archive itself leaves its targets.
- D4 §14.7 allows deferred deletion of those secrets, but not untracked custody.
- *Repair:* include stale `job-*` directories in `restore_custody`, or sweep them under the test lock at `upmsd` start.

**Regression (§4.8): none found.**
- `Instance.protection` is equivalent to the previous behaviour in archive and replica mode.
- `Committer(data_dir=…)` is optional, and other committers skip the custody check.
- `purge._completion` re-evaluates custody inside the publish transaction.
- The `keys`, `reconcile` and `deletion` signature changes are consistent at every call site I found.
- `physical_restore.run` no longer takes `.cutover`, since the caller holds it, so there is no lock collision.
- `cli` accepts `restore_incomplete` for retries.

## Decision: PASS for increment 16a within its stated scope, conditional

**Conditions:**
1. the whole-suite control passes;
2. every `c16a_` mutant is killed by its intended test, with `c16a_r1_affirmation_erases_canonical_gap` retargeted (or its test sharpened) per N1 and rerun;
3. the README limit text corrected per N2 (documentation only).

**What I checked:** each round-one repair against D4 §§14.2, 14.4 steps 1–5, 14.5 and 14.7, core §12.4, and BK-1, BK-3, BK-5, BK-11 (e)/(g), T13 and D-123.
- Code paths for A01 to A03 and F2 to F7, including lock ordering, crash windows and sweep concurrency.
- The new tests' assertions against their claims, and all 12 `c16a_r1_` mutant anchors and their kill paths. Only N1 is masked.
- The position fence on every call site.
- Regressions in the shared modules.

N3 and N4 are Low and do not block. N2 is a documentation correction. No round-one blocker survives in the product.

## Closing questions

- **Material findings:** N1 to N4 above. I launched no agents.
- **Realized results:** I produced and ran none, and prepared no gate evidence. I treated the request's reported runs (767/2/1 at `f509569`, 34/1 at `fe2e6bf`, 1/OK at `d247531`) as claims only.
  - *Examined:* the full `cfe9873..d247531` diff of every changed source file; the new and changed tests in `test_restore_assembly.py` (BK-3 iii, its lost-acknowledgement and refresh tests, the stopped-instance, crashed-staging, sweep, pre-redaction, remote-sweep and T13d_g retention tests) and `test_overview.py`; the mutant additions; the README readings I-174 to I-178 and the limits; the repair brief; Astra's round-one findings A01 to A04.
  - *Not examined:* Sol's repair report (hash-checked only); the `tests/README.md` row text; whether the mutant runner's anchors apply cleanly at run time; the `fe2e6bf` class restructuring beyond its effect on the tests above.
  - *Writes:* none. I checked hashes through a pipe without writing any file.
- **Variants evaluated:** none.
- **Tensions against D1/D2:** no judgment here relies on D1 1.22 or D2 1.11; everything rests on D4 0.51, core 6.29 and evidence 1.53. In round one I found no recorded tension. This round I did not repeat the search, and I relied on no new D1 or D2 text.
