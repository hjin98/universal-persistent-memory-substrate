# UPMS Slice 1a-core Increment 16a Second Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Model:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). This is outside the author's family (GPT-6.2 Sol).
- **Harness:** Claude Code (Agent SDK), as a read-only subagent. I launched no agents.
- **Date:** 24 November 2026.
- **Subject:** `.dev/wt16r` at `b3fe206360543eba8dc62e886381ed564952e255`, a clean worktree.
  - Subject diff `d247531..b3fe206`: 9 files, +289/−39, in one commit.
- **Independence:** I read Astra's round-two record, as the package allows. I read no round-three Astra record.

## 2. Files and hashes checked

- **The request:** `24c34260a4b8f95aa04e157098617fb7549de534212654979bcc35a0470a93be`, which matches.
- **Package files:** all 26 entries in the request's §3 match (`sha256sum -c` through a pipe, no mismatch, no file written):

```
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
5a4c56435ebbcbdcbfe63fe6f5629535289941b4faf4d8f02bf0847497702b56  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16a.md
8fcf7d49095f64aa577cd9ea4da23d23a3557d51e5f09ddd8683f9d5884e31f7  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Claude_Review.md
48bb81b4bf455ca4144efd6e239e364f702bbc0f7324a46e7b4c0c1acd546e96  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Astra_Review.md
bfd1ee70dcef11094369cc91d898313b02c6f4810635a34d10931cc09d6dafbc  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16a_Repairs.md
4d647dbc1b3a13103a93ed5201efef654d97442713315c34cf52b79f49194566  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Repairs_Claude_Review.md
4439b51dbfc24992f52fcb33f11eabc4ef23dccb11c2005fec58719c8df8c54c  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Repairs_Astra_Review.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
42a0d4f5dcc3142db7f8f28f0582b2088f1fa817131be479690593d890d563d5  .dev/runs/s16ar2/brief.md
0b2b03edbf0f5d35e144e74597d81cc2ae9182d0b9d64d0212c736b50d995da3  .dev/runs/s16ar2/report.md
ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b  .dev/wip/c14s/mutdriver.py
7532c9045527ccd5a064dc51f84dd2bdeb02373101d702e290ef4f0e54a230d6  .dev/wt16r/src/upms/README.md
3444129401cf0ae7e68ed2dc8aa5d788ad6a55496010310159c1f89247897880  .dev/wt16r/src/upms/daemon.py
12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546  .dev/wt16r/src/upms/overview.py
7d928e460e7d241a8c14abf47c59d993bc1c8179a643eb3cd47469144e597c2e  .dev/wt16r/src/upms/restore_command.py
3043fd65e5121ea0d417c527e4f88dd73c7544f19d6276f06ebd9f84dc1453a1  .dev/wt16r/src/upms/restore_coverage.py
077d3a986d55ffb7c7485556579a2950887739b2b12b335d9ef36cb90bdf9d61  .dev/wt16r/tests/README.md
1e54c0766b87bc6fd8386c56bce2ae9bf7719789eda24b75ebe5421b58970016  .dev/wt16r/tests/review_mutants.py
2d58f38d868016fde6fad627429ad1bb715ac66f8ca2a206baecdad83d2b3f40  .dev/wt16r/tests/test_overview.py
f33f51e172923b206711cd6b42fdb4a5ba8f714221ad1024fcf701f089907836  .dev/wt16r/tests/test_restore_assembly.py
494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7  .dev/wt16r/src/upms/purge.py
b21f8790f310f575ffcf4e36e29d30b3c4b0a77222432dd0beccdd20efc800c9  .dev/wt16r/src/upms/deletion.py
cc5af6a459fbe5fe80a9217cebd352387a3d7cbca90224ffc6cfba3cb0833c1a  .dev/wt16r/src/upms/restore.py
1916897c23ea585a7577a70542d25b0c26cc8cc214577fcee97f65563f03c49f  .dev/wt16r/tests/test_replica.py
```

## 3. SERIOUS CHALLENGE

None new. SC-I16A-01 is unchanged and with the owner.

## 4. Disposition of round-two findings

**N4 = F-I16AR2-A01 (crashed test restores outside custody): repaired.**
- **Custody:** `restore_custody` (`restore_command.py`) now lists one `test_restore` / `unknown_custody` entry for each real, non-symlink `job-*` directory under `.⟨data⟩.restore-tests`. Neither the empty root nor its lock file counts.
  - If the root's mode or owner is wrong, or it cannot be listed, the result is an unknown-custody entry. That fails closed.
  - Completion is held through the existing `purge._completion` / `copy_state` path, which re-checks inside the publish transaction. Public status adds the surface and `copies_may_exist`.
- **No active job can be swept.**
  - `_test_work` takes the scratch lock blocking and creates its job only under that lock.
  - Both `_test_work` and `upmsd` startup sweep only while holding the scratch lock exclusively. The daemon's `sweep_test_jobs` tries it without blocking and skips if it is held.
  - The lock fd is not inherited by the scratch PostgreSQL. A killed job therefore releases the lock, and the next sweep stops the cluster before removing the job.
- **Removal is verified:** `_remove_stage` re-`lstat`s after `rmtree` and syncs the parent only on absence. Otherwise it raises, and the directory stays custody.
- **Content all lives inside the job:**
  - the decrypted parts in `work/verified`;
  - a fetched remote archive at `work/source.upmsarc`;
  - the scratch socket directory, created with `dir=work`;
  - the scratch data and key store under `work/data`.
- **Tests:**
  - an assembled crash test drives the real completion tick after the ordinary archives leave and checks the public status;
  - a concurrency test runs a second daemon start while a job is held at its failpoint;
  - a logic test covers lock-skip and failed removal.

  Mutant `c16a_r2_test_restore_is_not_custody` removes the custody entry, which the crash test asserts, so it is valid.
- **Race:** completion can advance just before a new test restore starts. This is not material. The scratch data is derived from an archive that is either itself a listed copy, which holds completion, or an untracked owner copy, which status already treats as possibly remaining.

**N1 = F-I16AR2-A02 (masked gap mutant): repaired.**
- The mutant now replaces the final canonical owner, `"gap_interval": interval_json(gap)` at `restore.py:659` (unique anchor), with `None` for proven restores. This happens after the `_complete` fallback, so the fallback cannot restore the gap.
- On the intended BK-3 (iii) trajectory the restore record then has no gap. `gap_lines` returns nothing, and `assertEqual(len(gap), 1)` fails, so the mutant is killed by its intended test.
- The production fallback is kept, which is correct.

**N2 (limit text): repaired and truthful.** `README.md` now says the owner must move or remove the closed instance and then restore into an empty destination. It also says the moved directory holds decrypted keys and payloads and is owner-held custody. That matches the refusal paths (`_guard_stopped` gives `live_instance_unreadable`; `restore_prepare_live` is refused while a restore is pending) and the custody scan, which does not track a moved directory.

**N3 (fallback with unread lines): repaired.**
- `restore_lines` now starts as `None`. A deadline at any point before it is assigned, including partway through `gap_lines`, triggers a separate query of the coverage alone, bounded by:
  - its own connection (`connect_timeout=2`);
  - a transaction-local `statement_timeout` equal to `SCAN_SECONDS`;
  - a line limit of `max_lines + 1`.
- Overflow, or any `OperationalError` (including `QueryCanceled`), raises `NothingFits([])`, which is a budget refusal with no content, result or right.
- The revision-targeted path already refuses. I found no remaining overview path that returns content without a recorded restore line.
- The new test checks both the bounded success (`200ms`, a positive limit, the line in result and content) and the refusal. Mutant `c16a_r2_unread_restore_coverage_discarded` is valid.

## 5. New findings

No material findings. Two observations, neither blocking:

- **O1 (Low; liveness limit, fail-closed).** `upmsd` startup now also refuses (`startup_refused`) in two cases:
  - when `.⟨data⟩.restore-tests` has the wrong mode or owner (`_test_root_exists`);
  - when an abandoned job cannot be removed, for example if `job-*/data` is a symlink (`restore_staging_unsafe`) or `rmtree` fails.

  This matches the staging sweep's existing behaviour and is safe, because content is never left unaccounted. It needs operator intervention and could be named alongside I-176.
- **O2 (Info).** The mutant driver's class scoping (`mutdriver.py:40–54`, `72`) runs only the top-level classes that define each intended test. A setUp error in such a class still counts as "killed" when it is reported under an intended test's name. That rule is unchanged from earlier rounds. It is acceptable for the mutants above, whose edits each fail an assertion rather than setUp, by my reading.

**Regression (§4.5): none found.**
- `gap_lines(limit=None)` emits `LIMIT NULL`, which is unbounded, so status, history and expand are unchanged.
- The daemon's startup sweep runs under both the `.cutover` and lease locks.
- `_test_work`'s cleanup moved into `finally` with verified removal.
- `_remove_stage(cluster_dir=…)` keeps the staging callers' behaviour.
- The overview's fallback refusal reuses `NothingFits`.

## Decision: PASS for increment 16a within its stated scope, conditional

**Conditions:** the request's own. The whole-suite control at `b3fe206` must pass, and every one of the 44 `c16a_` mutants must be killed by its intended test.

**What I checked:**
- Each round-two repair against core 6.29 §12.4, D4 §§12.6, 14.4 steps 4–5 and 14.7, BK-5, BK-11 (g), BK-3 (iii) and D-123.
- Lock ordering and the crash and concurrency windows of the scratch-job sweep, and verified removal.
- The custody scan's fail-closed branches.
- That the retargeted and new mutants' anchors are unique and their kill paths lead to the intended tests' assertions.
- The bounded secondary coverage query and its refusal.
- The README limit text.
- Regressions in `daemon`, `overview`, `restore_command` and `restore_coverage`.

## Closing questions

- **Material findings:** none. Two non-blocking observations, O1 and O2. I launched no agents.
- **Realized results:** I produced and ran none, and prepared no gate evidence. I did not see the control or mutant results, which are still running according to the request.
  - *Examined:* the whole `d247531..b3fe206` diff; the custody and completion call sites in `purge.py` and `deletion.py` (unchanged context); the mutant driver's selection and scoping logic; Astra's F-I16AR2-A01 and A02; the second repair brief, by hash only.
  - *Not examined:* Sol's report (hash-checked only); the `tests/README.md` row text in detail; whether the anchors apply cleanly at run time.
  - *Writes:* none.
- **Variants evaluated:** none.
- **Tensions against D1/D2:** no judgment relies on D1 1.22 or D2 1.11. All of it rests on D4 0.51, core 6.29 and evidence 1.53. I made no new search beyond round one, which found no recorded tension.
