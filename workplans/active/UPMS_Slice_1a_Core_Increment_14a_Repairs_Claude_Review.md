# UPMS Slice 1a-core Increment 14a Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude Opus 5.5, Anthropic family. This review is independent of the implementer, GPT-6.2 Sol (OpenAI family).
- **Harness:** Claude Code agent, read-only subagent. I wrote no file, ran no tests or programs, and used only reads, grep, `sha256sum`, and read-only `git` (`diff f3f68d1 0234f8f`, `log`, `status`).
- **Date:** 24 November 2026.
- **Instructions:** `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14a_Repairs.md`, SHA-256 `d2999c21afac111783baa8e561e58a543c59c927a127cc870b8c84ae63b7726e` (verified), and `AGENTS.md`.
- **Subject:** `.dev/wt14` at `0234f8f`, whose parent is `f3f68d1`. `git status` is clean.
- **Other inputs read:** Astra's first review of 14a, which this round permits.

## 2. Files and hashes checked

All 29 hashes match the request's table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14a.md` | `d94c3b9948d4bb831dec9390221056e69bbab0ffe3296c72ffd187835b8dbdfe` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Claude_Review.md` | `90fc5fece33770a9e5dc80a1ac6f48aa9db2e5d0c307cd8b716e03dab4d26f2a` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Astra_Review.md` | `60403408f0ab6e0af752257a8a2eec046083e0a635fe1408400f3a3d9513cc8e` |
| `.dev/runs/s14ar1/brief.md` | `8cd2e3d079f3094c9745259ffd279dba68428a46ead254ef14308ad0ee6d120c` |
| `.dev/runs/s14ar1/report.md` | `b8c9dd9ce0f44f3934ac80a58af3334e72a9d3760042d3bb80014ad3fcb0cd1c` |
| `.dev/wt14/src/upms/README.md` | `96552441487555f1db8700cd991f7901d771b0b86639a6aa5a67082474ac59c3` |
| `.dev/wt14/src/upms/authz.py` | `958f9cf63617184e3c8ca87b06dfa7761d090682e181893886859885c8ac65bc` |
| `.dev/wt14/src/upms/capture.py` | `5c6566c4aa8bd2b43856762140158402f3f646d03a70fb47e4e56652deaa6776` |
| `.dev/wt14/src/upms/checkpoint.py` | `206622e58cb009039dcae4654c22a435dee26c5ed9713194d63d57ee616d784d` |
| `.dev/wt14/src/upms/daemon.py` | `62db274d0f4e475771dde47fdc909886c7f3a4bb6b774d0e7634d6ff3a33214d` |
| `.dev/wt14/src/upms/db/migrate.py` | `a92bd2f106eda82c90791472caa5673e6774e729d1cc81cd44aebb9ae73cee11` |
| `.dev/wt14/src/upms/db/migrations/0017_deletion_review.sql` | `d3cb6c23ad058cf950c123ea58403225bdcaeac83666101040deabd632198dd7` |
| `.dev/wt14/src/upms/deletion.py` | `0b38a8d8034333575cee905dd5688f7e11f96455a0d85149ee66fe71892c423c` |
| `.dev/wt14/src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` |
| `.dev/wt14/src/upms/history.py` | `cd83bc621f5015b855a53c3d302675bcf2613d0ceff5b8b36e0326c25c7f1854` |
| `.dev/wt14/src/upms/keys.py` | `481646bbd6077203b10a3f0825402ae20fe82e3769c2fddd48c21e9f0e92a6fd` |
| `.dev/wt14/src/upms/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` |
| `.dev/wt14/src/upms/purge.py` | `3de84180c3d19d52d251ac9bfc3fc7477b5cb9563733b715a120424cacdc1da7` |
| `.dev/wt14/tests/README.md` | `8201d9102cb0c505336084fe00023921822d9a7fe29088a64c7724df6f33733d` |
| `.dev/wt14/tests/review_mutants.py` | `98b68072d93847a8d7e15e6bd061f2cdbc6fc4a599fd938a4b0b41d819c78eb3` |
| `.dev/wt14/tests/test_deletion.py` | `95bed7d227a1deb81310d941d18b56c5378899f008a7544d1491dc5f6ad0753c` |
| `.dev/wt14/tests/test_migrate.py` | `4e4b6c8eba1a3d694146da4e0fc2c0098ee375511db19131ad51f043a4846c55` |
| `.dev/wt14/src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `.dev/wt14/src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` |
| `.dev/wt14/src/upms/db/migrations/0016_deletion.sql` | `bb032948e9dca634d37f0d50f94af06f8c9c4cf9839ae743775a1545721d02ee` |

## 3. SERIOUS CHALLENGE

### SC-I14AR-C01 (raised by Claude; earliest owner D4: §15 with §5.2, §12.6 and §14.5): a purged unit's data key is never destroyed while archiving continues

**The authority, as written:**
- **D4 §15:** "On purge the unit's key moves to `destroy_pending` and is destroyed when the last backup holding it rotates."
- **D4 §14.5 steps 1 and 3:** every archive dumps the canonical store "record for record" and exports "the key inventory at c". A `destroy_pending` version still holds its wrapped form, so each archive cut after the purge contains that wrapped key.
- **Archive policies:**
  - `single` publishes the new archive before deleting the old one (R-22);
  - `dated` keeps at least one.
  - At every moment, then, a current archive exists, and once one archive has been cut after the purge, a current archive holds the key.

**The consequence:** for any unit that existed when a retained archive was cut, "the last backup holding it" never rotates. The repair implements that literal rule:
- `keys.py:466-473` bounds holders by `destroyed_position`, which is NULL while the key is pending.
- `deletion.py:603-611` lists the same archives in the status.

**Counterexample (single policy):**
1. Archive A is cut after unit U is created.
2. U is deleted and purged. Its key K is `destroy_pending`.
3. `upms backup run` writes archive B, which holds K's wrapped form (as `ReplayDeletion.test_BK2_*` confirms), and A exits as `replaced`.
4. `destroy_retired` is held by B. The next run, C, replaces B and holds K, and so on indefinitely.

The deletion also stays `purged_live` forever, because `copy_state` sees a `may_exist` archive with no exit basis.

The only escape is an owner attestation via `attest_copy` for a copy that in fact still exists, which would be false. The same holds for any non-archive backup taken after the purge with no exit basis.

**The texts disagree:**
- §5.2's constraint and annex R11 hold a key only "while a backup holding *what it protects* survives". That supports the pre-repair interval `[created, purged)`.
- §15 says "holding it", and Astra's F-I14A-A01 was argued from §15.

**Safety:** the implementation is now on the safe side. No key is destroyed while a known copy of its wrapped form exists, and the status is honest. What fails is liveness: key destruction and `managed_complete`/`complete` are unreachable whenever archives are in use, which is the pilot's normal protection.

**Bounded resolutions for D4 to choose between:**
- (a) Archives cut after a key goes `destroy_pending` do not carry its wrapped form, consistent with step 3's "protects a unit in the snapshot". For example, keep pending wrapped forms in a non-archived custody store. Keep the copy interval `[created, unused)`.
- (b) Adopt §5.2's wording. A post-purge archive's wrapped key is then a listed but non-holding copy, and destruction is accepted while that copy exists, with no erasure claimed.

Until D4 rules, this is a stated limit of 14a, not an implementation blocker.

### Other challenges

- **Sol's challenge and SC-I14A-A01:** dispositioned by Claude's §12.6 reading and pending ratification by the owner. I see nothing new beyond the routed residue (a hidden rendering that copies the target's bytes).
- **SC-I13A-A01 and SC-I13B-A01:** inherited, remain open, and are not touched by this delta.

## 4. Disposition of my first review's findings

| Finding | Disposition | Evidence |
| --- | --- | --- |
| **F-1** (blocking) | **Repaired.** The digest is `[selected, affected, visible, rights, bulk]`. Rights now cover only the target scope and the scopes of visible rows. Hidden descendants are dropped. | `deletion.py:180-194`. Tests: `test_X11_hidden_authored_dependent_does_not_change_confirmation` commits; the grant-narrowing and visible-dependent tests still refuse. Mutant `c14a_r1_hidden_digest` would fail the hidden test. |
| **F-2** | **Repaired.** Admission applies only to pending deletions that are not `purge_failed` and are inside their final hour (`barrier_at+23h ≤ now < barrier_at+24h`). It returns `capture_rejected{reason: "purge_backpressure"}`, and the extra error code is removed. | `purge.py:22-30`; `errors.py`. `test_T168_*` covers the failed state and the past-deadline case. |
| **F-3** | **Repaired**, with the legacy limit stated in I-142. Schema 17 adds `checkpoint_reference`, written at capture and on correction. `_descendants` joins it. | `capture.py:700-701`; `lifecycle.py:423-424`; `checkpoint.py:60-69`; `deletion.py:122-124`. `test_T84_checkpoint_*` covers all four lists, present at preview time and arriving between preview and confirmation. Mutant `c14a_r1_omit_checkpoint_edges`. |
| **F-4** | **Stated as a limit** (I-144). | |
| **F-5** | **Repaired.** The cascade now follows only `of_revision` and the `renders` edge. A link-only rendering is an authored descendant: it survives, is not retired, and shows `rendering_link: input deleted`. A deleted link no longer blocks reading the rendering if the caller could have read the link. A hidden rendering that copies the target's bytes is routed to D4 (I-141). | `deletion.py:77-82`; `0017` view; `authz.py:209-214`; `history.py:297-302`. Tests: `test_CH3_*` (both branches). |
| **F-6** | **Repaired.** Whole-scope classification now compares the targets with the readable population. | `deletion.py:187-191`; `test_BULK1_whole_scope_counts_readable_population`. |
| **F-7** | **Repaired.** The unique index `deletion_preview_unique` lets one preview yield one deletion, even across `request_id`s. | `_confirmed` at `deletion.py:450-457` and `:514-518`; `test_BULK1_one_deletion_per_preview_result`. |
| **F-8** | **Repaired for `_execute`.** Per-deletion failures are recorded in `reason_class`, which `_block` clears, and the thread catches `Exception`. Residual: see N-2. | `purge.py:229-239`; `daemon.py:1123`; `test_T168_due_failure_*`. |
| **F-9** | **Deferred to 14b with BK-5**, as stated. | |
| **F-10** | **Repaired.** Commit-time recheck (`c14a_r1_no_commit_recheck` with `test_X11_commit_rechecks_*`); early-execute guard (`c14a_r1_early_execute`); hidden stimulus. BULK-1's 1,000-target stimulus is still absent, as stated. | |
| **F-11** | **Repaired.** `source_revision` is threaded through capture and `IS NOT DISTINCT FROM` is used in both lookups. | `capture.py:297-308`; `test_I131_*`. |

**Astra's findings, as they bear on mine:**
- **F-I14A-A01:** repaired as the brief directed, which produced SC-I14AR-C01.
- **L-I14A-A03:** repaired. `test_ENC1k_published_segment_and_ready_marker_hold_index_key` uses a real segment and a real ready marker, and `c14a_r1_ignore_index_dependencies` targets it.

**Falsification questions:**
- **§3.2, can a hidden change still refuse?** Only through `affected`, that is, a hidden rendering that copies the target's bytes (the stated residue). Every other input to the digest (`visible`, the readable bulk test, rights on visible scopes) is a function of what the caller may read.
- **§3.2, can a visible change fail to refuse?** No. The visible rows, the units acted on, bulk, and the caller's rights and grant on every scope that contributes a visible row are all bound. Both prepare and commit recheck the digest.
- **§3.3:** no key version can be destroyed while a known archive, staging copy or exit-less backup that may hold it remains, nor while a pin or an open unresolved copy exists. The cost is SC-I14AR-C01. Replica copies remain out of scope (increment 15).
- **§3.4:** migration 0017 is correct:
  - it opens with `SET LOCAL ROLE upms_owner`, closes with `RESET ROLE`, and is registered in `migrate.py`;
  - `checkpoint_reference` is in `SUPPORT_TABLES`, has foreign keys to `record`, is append-only for the core, and `upms_worker` has no SELECT (tested);
  - `CREATE OR REPLACE VIEW` keeps the view's columns and grants;
  - the partial unique index is sound;
  - checkpoints written before schema 17 are not backfilled (stated in I-142).
- **§3.5, regression:** checked in:
  - capture: idempotency digests do not change when `source_revision` is absent;
  - authz: rendering reads;
  - history: the new `rendering_link` evidence rows;
  - purge: the tick;
  - daemon: the purge thread.

  I found no regression beyond N-1 and N-2.

## 5. New findings

**N-1 (low, limit):** a repeat confirmation reports a stale status.
- **Location:** `deletion.py:420-427` combined with `daemon.py:704-706`.
- **What happens:** a second confirmation of a non-bulk preview whose deletion has already reached `purged_live` or `complete` returns `status: "serving_blocked"`. That is true but out of date.
- **Repair:** return the row's state, or state the limit.

**N-2 (low, limit):** an unexpected exception from `_step` starves other deletions.
- **Location:** `purge.py:270-295`. An exception outside the caught tuple propagates on every tick.
- **What happens:** the same deletion (`ORDER BY barrier_at`) is selected again on each tick and starves the others for up to 24 hours, until `missed` marks it `purge_failed` and it sorts last.
- **Repair:** record any `_step` exception as `purge_failed{controller_error}`.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-132 | Accepted. It implements the visible-effects reading; ratification by the owner is pending. |
| I-134 | Accepted. |
| I-136 | Accepted. |
| I-137 | Accepted as a safety statement. It should also record SC-I14AR-C01's non-termination as a limit when D4 rules. |
| I-141 | Accepted. The residue is routed to D4. |
| I-142 | Accepted, with its legacy limit. |
| I-143 | Accepted. Schema 16 previews and schedules need fresh approval, because the digest formula changed. |
| I-144 | Accepted as a limit. |

The split conditions are recorded in the README's not-yet-implemented list:
- 14b: increment 14's exit criterion, X8 and BK-5;
- 10b: Tier A's surface, CH-3's vector branch and V-6's A part.

## Decision: **PASS** for increment 14a within its stated scope

The PASS is conditional on:
- the full suite;
- the Unix run;
- every `c14a_` mutant, all 36, being killed by its intended test.

**What I checked:** every finding of my first review against the delta, its tests and its mutants; the digest's inputs for hidden and visible sensitivity; the key-destruction predicate against archives, staging, backups, the pin and unresolved copies; and migration 0017.

**Owner questions open:**
- the §12.6 visible-effects reading;
- the hidden byte-copy rendering residue;
- SC-I14AR-C01 (key-copy interval and archive contents).

**Explicit answer to §3.6:** apart from those owner questions, no implementation blocker remains. SC-I14AR-C01 behaves on the safe side and is a stated limit until D4 rules. N-1 and N-2 are limits.

## Closing answers

1. **Material findings:** SC-I14AR-C01, a liveness failure of key destruction and deletion completion while archiving continues, routed to D4. N-1 and N-2 are low-severity limits. My first-round findings are repaired or stated as limits, as tabulated in §4.

2. **Realized results:** I produced and ran none. I reviewed the reported results without reproducing them: 281 PostgreSQL tests OK with 5 skipped; 116 offline tests (115 OK, 1 skipped); 586 anchors with 0 invalid.
   - **Null envelope, examined:** the full `f3f68d1..0234f8f` diff; `archive.py`'s dump and key export (lines 470-510); the archive copy policy in `backup.py`; and the earlier view in `0009`.
   - **Null envelope, not examined:** runtime behaviour, concurrency, the archive pin and destroy race (unchanged code from earlier increments), replica copies, and the unchanged 1-13b modules outside the changed call sites.

3. **Variants:** I evaluated none. I compared two readings of the key-copy interval (§5.2 and §15) and give them as alternatives for D4 rather than choosing one.

4. **Recorded tensions against D1 and D2:**
   - **Searched:** D1 1.22 F-53, for exact-set confirmation against the hidden-copy rendering residue; D2 1.11 §3.4, where rewritten summaries stay covering; Astra's recorded-tension list (R-16, SC-I13A-A01, SC-I13B-A01); and D4 §5.2, §15 and §14.5 together with annex R11, for the key interval.
   - **Not reached:** the owner decision records beyond those cited, and anything outside the repository.
   - **Found:**
     - the F-53 tension with the hidden rendering residue (already routed);
     - no new D1 or D2 tension;
     - the new tension lies within D3/D4 (core R11 and D4 §5.2 against D4 §15), and is SC-I14AR-C01.
