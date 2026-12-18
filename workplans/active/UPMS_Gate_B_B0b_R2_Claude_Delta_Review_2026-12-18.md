**Verdict: PASS with repairs.** Eleven of the twelve repair items are closed, and the remaining one is closed in part. Every safety item is closed and reproduced: the policy-incident blocker, the setup gate order, the 15 mutants and the kill-cut oracles. Item 6 is partly closed. O2, O3 and O4 are closed, but O1 is not. O1 is the permanent "manifest differs" hold after a kill between the private-state rename and the manifest rename. Sol's possible SERIOUS CHALLENGE about it is **not** a real challenge: it is option **(b)**, a D4 defect with a local fix (repair R1). R1 changes the owner publisher. It therefore needs a focused delta check, with a kill matrix, before the B-0b exit is recorded. The other repairs (R2–R6) are Minor.

# Delta review of Gate B stage B-0b, revision 2

18 December 2026 (UTC). The reviewer is Claude (Anthropic, Opus 5.5), cross-family to the implementer GPT-6.2 Sol (OpenAI). The review follows SSDP 7.2.1. It ran read-only on the worktree at `b517444`; all scratch work was under `$TMPDIR`. R is the repository root.

**Subject.** The uncommitted diff against `b517444` changes seven files: `ops-draft/upms-luks.sh`, `src/upms/gateb_lock.py`, `src/upms/gateb_host.py` and `src/upms/daemon.py`, plus `tests/test_gateb_owner.py`, `tests/test_gateb_lock.py` and `tests/test_gateb_host.py`. It is accompanied by two new files: `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r2_2026-12-18.md` and `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md`.

**Hashes.** I recomputed every hash in the report and all of them match.
- Script: `a12b8096…8edc`.
- Lock helper: `70d0772d…8edd`, equal to `LOCK_SHA256` in the script.
- Host: `d50c44b9…405a`.
- Daemon: `e7198bec…894f`.
- Tests: owner `26be6c9a…9811`, lock `7f406c47…f1d5`, host `02c6902e…405a`.
- D3 r4: `ae80e738…040e`.

`src/upms/gateb_protocol.py` (`7b1cad41…f2ef2f2`) and `tests/test_gateb_protocol.py` (`5f05ed5e…ac42d`) are untouched: `git diff --stat` on both is empty.

**Authority used.**
- Review record `UPMS_Gate_B_B0b_Claude_Review_2026-12-18.md` and its parts A and B.
- R13 r3, D1 r3, D3 r3, D4 r3 (`UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md`).
- Ratified 0.42: §B0.2, §B0.5, §B3.2, §B7.4 item 4 and §B7.5 (the "Owner tool, revision 7" paragraph).
- The candidate 14 B-0b row.

## 1. The twelve repair items

| # | Item (severity in the review) | Status | Evidence (reproduced unless stated) |
|---|---|---|---|
| 1 | Policy violation with readiness absent records nothing (A-F1, Blocker) | **Closed** | I reran Part A's Y1. Setup, reboot, then installed `open` killed at `observe-open_mapping` leaves `verify` 2 `opening`. With swap on, installed `open` refuses with `held: host memory policy violated or unknown (active swap)`. The manifest changes: incident `affected=(('verify', 2),)`, guard on, private `policy_sample` set; the swap path is not leaked. Swap off, rerun `open`: `held: policy incident requires exact projection`, readiness stays absent. The same hold applies again, to `setup` and after `project-policy`, so the generation stays tainted. Setup-time variant (setup killed at the same cut): the incident records `(('verify', 1),)`. The `policy-check` control and the readiness-present `open` also record the exact sets. Code: `ops-draft/upms-luks.sh:665–704` takes the owner-first path whenever the model's affected set is non-empty. The regression test is `test_W23a_W04h_violations_without_readiness_record_exact_live_set`, covering both timings. |
| 2 | Setup publishes before the inner gate (A-F2, Major) | **Closed** | X1 (`teardown.tsv` residue) and X2 (`requests/r1.tsv`): refused with the named B-0d reasons. The only new paths are `run/upms-luks/lifecycle.lock` and its directories, which come from lock acquisition, not an owner record. A partial setup plus a request file changes nothing. Code: `run_locked` → `check_setup_gate` (`:301–303`, `:357–368`) runs before `trusted_dir(create_last)`, `directory()` and `load()`. Test: `test_E35_setup_gate_refuses_before_work_roots` (five residues, whole-tree equality). See N3 for a raw message on the same path. |
| 3 | Destructive and key paths untested (Major) | **Closed** | 15 of 15 mutants killed by the intended assertion (§2). The kill-and-rerun tests cover the key, header, backing, map, mount and install checkpoints (`test_W04i_setup_checkpoint_resume_preserves_key_header_and_backings`) and installed boot reopen (`test_W04i_installed_boot_reopen_cuts_keep_the_instance_key`). The key inode and bytes are unchanged and at most one `luksFormat` runs. |
| 4 | Kill-cut tests that cannot fail (Major) | **Closed** | One targeted mutant per test, each killed (§2: K_h, K_i, K_k). W04i now cuts both `setup` and installed `open` after a reboot. Each cut re-enters and asserts the named hold or the exact resumed generation, UUID and serial. |
| 5 | W02 owner checks (Major) | **Closed** | `test_W02_owner_revalidates_actor_state_lock_and_first_proof` covers wrong actor, altered state, lock reacquisition, forged and missing FIRST proof, a ledger tail changed after an activate plan, and the fresh-proof control advancing. Policy change after plan: `test_W02_after_plan_policy_change…`. Receipt and witness loss after a taint plan: `test_W02_policy_receipt_loss…`. Switch withdrawal: `test_W02_W10a_…`. Swapped role, generation, incident or digest for disposition: the W04k scope substitutions, with classifier credit stated. This matches D4 r3 W02. |
| 6 | Private state ahead of manifest; O2–O4 (liveness) | **Partly closed** | **O2 closed:** a current-boot instance reopen records `reopen_boot` (`:1220–1222`), and `boot_observations` reports `unpublished_mapping_unverified` (`:1058–1059`); P4 has no `earlier_boot_mapping…` misattribution (rev 1: 4). **O3 closed:** P1 and P4 have zero raw errors (rev 1: 6). The six former `[Errno 2]` cuts now give `held: owner manifest missing`. **O4 closed:** a settled same-boot setup without a marker now exits 1 with `held: readiness is unavailable`, and P1 has no "rc 0 with readiness absent". **O1 not closed:** 66 setup cuts and 84 boot cuts still end in a hold that no owner command clears (§4). The SERIOUS CHALLENGE judgment is (b), and repair R1 applies. |
| 7 | Specific refusal reasons (Minor) | **Closed** | M11 is killed: the dedicated `later or retired generation outside disposable setup` reason is now asserted. W04g asserts a per-cut installed-entry reason and has a `before-unlink` control that completes. |
| 8 | Test configuration and report accuracy (Minor) | **Closed** | G02 and G03 write `gate-b-enable` = `enabled` (`tests/test_gateb_owner.py:419, 454`). W01 runs the installed entry with a missing and a changed module (`:391–401`). The report marks W04f active, W04h projection, W04k and W24a/b as classifier credit. |
| 9 | Lost lower-risk tests (Minor) | **Closed** | Host interior gap: `test_W03b_revision8_missing_interior_generation_beneath_surviving_serial`. Owner interior row and missing serial: `test_W03b_owner_status_refuses_interior_generation_and_serial_loss`. CLI waits on a real shared flock. Boot-entry policy failure without a path leak. Resumed never-enrolled teardown plus the later-boot refusal. Two weaknesses remain (N4, N5). |
| 10 | Lock and loader details (Minor) | **Closed** | A symlinked or hard-linked endpoint and a mode-0644 lock now map to `forbidden/runtime_directory`, and this is tested (`tests/test_gateb_lock.py:123–147`). `Readiness.projection` raises `LockUnavailable` on `unproved` (a `ValueError`, so the owner reports a named hold). The helper checks path-to-pin itself (`src/upms/gateb_lock.py:272–280`), and the test uses a permissive topology callback. The isolated interpreter starts with `-I -S`. The dead stale-marker branch is removed, and the boot-local `/run` precondition is stated (`:1205–1207`). The report names the A-F4 operator-repair holds but omits one class (N8). |
| 11 | Test portability | **Closed** | The three fixture modules ran under `TMPDIR=$TMPDIR/b0br2/fx` (not `/tmp`): 112 tests OK. The stub accepts only a canonical, private, `upms-luks-test-*` directory directly under the resolved `TMPDIR`, as a non-root user (`:1597–1604`). Root euid is still refused, so stub mode gains no privileged reach. |
| 12 | D3 question about resumed teardown | **Closed** | The report answers it, and D3 r4 makes the one-row clarification (§5). |

## 2. Mutant kills

Each mutant is a scratch copy under `$TMPDIR/b0br2/mut/<id>` with one guard removed or changed. Each was run against its target test in `tests.test_gateb_owner.Owner`. The unmodified tree passes all of these tests (§3).

| Mutant | Guard removed (revision 2 line) | Target test | Killed? | Failing assertion |
|---|---|---|---|---|
| M1 | teardown restore history (`:1502`) | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Yes | teardown exits 0 after OD-4 restore |
| M2 | teardown request files (`:1508`) | same | Yes | teardown exits 0 with a request file |
| M3 | setup-root content equality (`:1479`) | `test_W40a_teardown_refuses_each_unaccounted_root_and_artifact` | Yes | teardown exits 0 with `instance/.registration-nonce`; follow-on errors after removal |
| M4 | fresh setup over earlier key, backing or serials (`:376–377`) | `test_E35_setup_refuses_earlier_key_backing_or_serial_custody` | Yes | all three custody cases miss the dedicated reason; serials case exits 0 |
| M5 | backing-first exclusion (`:809`) | `test_E35_setup_refuses_unadmitted_backing_before_allocation_intent` | Yes | later O_EXCL reason instead of `unadmitted backing already exists` |
| M6 | `metadata_csum` (`:993`) | `test_E35_setup_requires_feature_and_exact_measurement_uuid` | Yes | setup exits 0 without the feature |
| M7 | feature measurement UUID (`:990–991`) | same | Yes | setup exits 0 with wrong UUID |
| M8 | teardown same boot (`:1503`) | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Yes | teardown exits 0 in a later boot |
| M9 | store identity (`:762–763`, identity terms dropped) | `test_E35_setup_refuses_replaced_store` | Yes | setup exits 0 on replaced store |
| M10 | backing inode identity (`:772`) | `test_E35_setup_refuses_replaced_backing_inode` | Yes | setup exits 0 over replaced inode |
| M11 | later or retired generation (`:1455–1456`) | `test_W40c_supplied_later_generation_refuses_below_teardown` | Yes | `setup filesystem differs` instead of the dedicated reason |
| M12 | tainted generation (`:1517–1518`) | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Yes | teardown exits 0 on tainted history |
| M13 | boot-unit identity (`:1511–1512`) | `test_W40a_teardown_refuses_each_unaccounted_root_and_artifact` | Yes | teardown exits 0 with altered unit bytes |
| M14 | install from the verified buffer (`:1555` reads the source instead) | `test_E35_setup_install_uses_the_verified_buffer` | Yes | installed bytes include the post-verification change |
| M15 | existing key custody (`:843–845`) | `test_E35_setup_refuses_invalid_existing_key_custody` | Yes | setup exits 0 after key mode change |
| K_h (item 4, W04h) | drop the interrupted-sample latch (`:666`) | `test_W04h_owner_first_sampling_and_incident_publication_cuts` | Yes | `policy-sampling-*` cuts give `readiness is unavailable`, not `interrupted owner policy sample` |
| K_i (item 4, W04i) | resume by blind republish in `check_public` (`:423`) | `test_W04i_boot_serial_reservation_intent_and_current_publication_cuts` | Yes | 36 subtests: the rerun completes where a hold is required |
| K_k (item 4, W04k) | `check_public` ignores manifest mismatch (`:423`) | `test_W04k_W34a_RB02_owner_disposition_with_supplied_proof` | Yes | `status` reports `current` at the torn cuts |
| M16 (extra) | body-beneath-serial check (`:415–418`) | owner and host modules (105 tests) | **No (survives)** | 105 tests OK in 692 s (N5) |

**Result: 15 of 15 review mutants killed, plus 3 of 3 targeted item 4 mutants.** M16 is outside the review's set and survives (N5).

## 3. Test and probe results

| Run | Result |
|---|---|
| `PATH=…/env/bin PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host` with `TMPDIR` set to a nested sandbox directory (item 11) | **112 tests OK in 676.4 s.** The tests run in the sandbox without path edits. |
| `tests.test_daemon` at revision 2 | 15 run: 1 failure, 6 errors, 4 skipped. The failure is `FailedStart.test_a_failed_start_is_followed_by_a_stop` (`AssertionError: CalledProcessError not raised`). The six `setUpClass` errors are `RuntimeError: PostgreSQL did not start`. |
| `tests.test_daemon` at HEAD `b517444` (from `git archive` of `src`, `tests` and `tools` into `$TMPDIR`) | Identical: 15 / 1 / 6 / 4, with the same failure and errors. No regression. |
| `tests.test_gateb_protocol` | Not run, as instructed. The model and its tests are unchanged (hashes above). |
| `/tmp/upmspg*` | None before or after; none created. |

**Kill-and-rerun probes.** These are the same design as Part B's. P1 kills `setup` at the first occurrence of every trace label from a clean run, then reruns `setup`. P4 runs setup and a reboot, kills installed `open` at every label of a clean boot, then reruns `open`. Each run also checks that the key bytes and inode survive, that `luksFormat` runs at most once, that nothing is closed or unmounted, and that every rc-0 rerun has a marker and a `current` status.

| Probe | Labels | Completed | Named hold | Raw error | Notes (key change, double format, close, rc 0 without readiness) |
|---|---|---|---|---|---|
| P1 revision 1 (Part B) | 321 | 184 | 131 | 6 | 5 rc 0 with readiness absent (O4) |
| **P1 revision 2** | 320 | **179** | **141** | **0** | **none** |
| P4 revision 1 (Part B) | 232 | 100 | 132 | 0 | 4 misattributed `earlier_boot…` (O2) |
| **P4 revision 2** | 238 | **106** | **132** | **0** | **none** |

The revision 2 holds, by reason:

- **P1 (141):**
  - 66: `held: manifest differs from the durable owner prefix` (O1)
  - 32: `unpublished_mapping_unverified`
  - 15: `held: generation or restore history missing beneath serial`
  - 12: `held: unadmitted backing after allocation intent: <name>`
  - 6: `held: owner manifest missing` (formerly raw)
  - 5: `held: earlier backing, key or serial custody` (cuts at `initial-serials*` and `setup-state-state-before/after-file-sync`; see R1)
  - 5: `held: readiness is unavailable` (formerly rc 0, O4)
- **P4 (132):**
  - 84: `manifest differs…` (O1)
  - 28: `unpublished_mapping_unverified`
  - 15: serial
  - 5: `readiness is unavailable`

O3 asked for named holds instead of raw `OSError`. Both probes meet it. The extra probe in N3 found one raw message that is outside this probe set.

## 4. Judgment of the possible SERIOUS CHALLENGE (item 6, O1)

**Option: (b), a D4 defect with a local fix.** It is not (a), because there is no lawful owner exit. It is not (c), because the "indistinguishable" state comes from revision 8's own two-file write order, and a D4-owned write order removes it within R13 r3's existing text.

**Actual write order.** `publish(label)` (`:438–440`) works as follows:
1. `save()` writes the private state: temp file, `fsync`, rename, parent `fsync`, readback (`:425–436`, `atomic` `:146–163`).
2. `replace_file(manifest)` then repeats the same sequence for the manifest.
3. For `reserve_generation` and `restore`, the serials are published earlier (`:1313–1314`, `:1434–1435`).

There is no record of the step outside these two files. A kill after step 1's rename and before step 2's rename therefore leaves the private state ahead of the manifest. `check_public` (`:408–423`) runs at every entry except a resumed teardown latch, and it holds.

**What Sol gets right.**
1. The two surviving files alone cannot separate an interrupted publication from a public-record loss. They also cannot separate a private state restored from an older copy, which is a §B0.2 in-model fault ("a restored container or file without its peers"). I added that case; Sol did not name it.
2. A blind republish is unsafe. I reproduced this as experiment E2, using variant K_i, which republishes the manifest in `check_public` whenever it differs.
   - Sequence: setup → `policy-check` with swap records the incident and guard → swap off → the private state is replaced by its pre-incident copy.
   - The republish erases the public incident and guard.
   - After a reboot, installed `open` publishes readiness with incident `None`, guard `no` and every generation untainted. That is release on stale facts.
   - Revision 2 holds in the same sequence, with `manifest differs`, both before and after the reboot.

**Why it is not (a).** Experiment E1 tried every owner entry after a private-ahead cut.
- After a setup cut at `reserve_generation-verify-state-after-parent-sync`, all of these hold with `manifest differs`: `setup`, `open`, `status`, `teardown`, `policy-check`, `project-policy` and `restore`.
- After an installed boot cut at `boot-intent-state-after-parent-sync`, `open`, `status`, `teardown`, `policy-check` and `restore` hold the same way, and `open` still holds after another reboot.
- `teardown` holds because `load()` runs `check_public` unless the teardown latch is already set (`:403–406`).

So there is **no owner command or sequence that gets out**.
- **Never-enrolled setup.** The only exit is manual removal of the owner state, manifest, serials, key and backings outside the tool, followed by a fresh setup. That discards the setup but holds no data.
- **Enrolled instance.** For the 84 boot cuts on an enrolled instance (L4), no supported procedure clears the hold without editing owner-private state.

This conflicts with ratified 0.42 §B7.4 item 4: "setup is resumable or refuses with a clean path". It also conflicts with §B7.5, which admits teardown "with its durable state agreeing with the manifest (republished from state under the lock when it lags)". R13 r3's serial row holds such a prefix only "until the exact O prefix is independently observed". That is a condition for ending the hold, not a terminal state.

**Why it is not (c).** R13 freezes the externally observed fields, "not an owner-private file layout". A D4-local write order makes the exact interrupted O publication observable from a record that is independent of both the manifest and the private state:

> Before the private rename, write and sync an O-private journal, for example `R/etc/upms-luks/publication` at mode 0600. It names the SHA-256 of the current manifest (or `-`) and the SHA-256 of the successor projection. On entry under exclusive lock, if the manifest differs from the private projection, O may finish the rename only when the journal names exactly (current manifest, current private projection). Every other mismatch still holds.

I prototyped this as reviewer variant J. It is a diagnostic, not a proposal to copy.
- E1: setup resumes to completion after the same cut, and installed `open` resumes after the boot cut.
- E2: the stale-private case still holds, with the incident and guard kept.
- P1 on J: 380 labels (60 are journal cuts), 285 completed, 95 named holds, **0 `manifest differs`**, 0 `owner manifest missing`, 0 raw errors, no key change, no double format and no close.
- P4 on J: 313 labels, 239 completed, 74 named holds, **0 `manifest differs`**, 0 raw errors and no notes. The holds are 33 `unpublished_mapping_unverified`, 30 serial and 11 `readiness is unavailable`.
- The cuts that still hold on J are only the ones revision 2 holds for other reasons: the serial-ahead window, the unadmitted-backing window, the incomplete-mapping window, the same-boot settled-without-marker case, and the initial-serials custody check. The journal cut points add samples inside those windows.

**Revision 7's republish.** It was not unsafe in its own scope, for three reasons.
1. It ran only inside `teardown`.
2. It refused any manifest carrying enrollment, done, ret, bound, restore, incident or intent rows (`4b1e4bc:ops-draft/upms-luks.sh:1025–1040`).
3. Its only consumer was the teardown decision, which then re-proved the disposable scope physically.

It still could not tell a stale private state from an interrupted publication. Generalized to setup and boot, which is what item 6 implicitly asked for, it is unsafe (E2). Sol was right not to restore it as it was.

**Constraint the repair must respect.** R13 r3 says "a lifecycle reacquisition invalidates the plan". Completing a publication after a kill makes a step public that was validated under an earlier acquisition. The repair should therefore apply one rule per publication:
- **Roll forward** (finish the rename) when the publication only adds restrictions or bookkeeping: setup-state, boot intent, reservation, open intent, generation publication, restart and abandoned-open accounting, incident, taint and the policy-receipt projection.
- **Roll back** to journaled predecessor private bytes when it releases authority: `authorize_first_enrollment`, `activate_enrollment`, `clear_policy_guard`, `finish_policy_invalidation`, dispositions and `boot-settled`. Rolling back is safe because only O saw the successor, no physical effect lies between the private save and the manifest rename, and none of these steps advanced a serial. The normal path then re-plans under the new acquisition.
- **Alternatively**, re-validate the step on a fresh observation before rolling forward.

No owner decision is needed. A one-line note in the next R13 revision saying that such a journal satisfies "independently observed" would make the point explicit, but R13 r3 does not require it.

## 5. D3 r4 judgment

**Acceptable: a minimal clarification with a minor change-map gap.**

The diff against r3 changes only four things: the status line, a binding row for r3 (`8df45e83…0d5a`, verified), a three-line change map, and row "Resumed teardown" (`:141`).

The new row limits the prohibition to enrolled teardown. It allows the never-enrolled branch to continue only in the setup boot, under exclusive exclusion, from its exact durable intent, after full §B7.5 proof. This is consistent with:
- ratified 0.42 §B3.2, which leaves §B7.5's "teardown of the tool's own never-enrolled disposable setup, under its existing positive proof" outside the gate;
- §B7.5 itself;
- D3's own E35 teardown row (`:134`), "Never-enrolled positive starts only after full §B7.5 proof";
- the code, where `check_setup_roots` and the withdrawal precede `save("teardown-intent")` (`:1516–1523`), a later boot refuses (`:403–405`), and every other entry refuses while the latch is set (`:641–642`).

D1 r3 has no teardown row, so nothing conflicts.

The change map describes the semantic change honestly. It does not mention that the evidence column was also edited: it now adds "B-0b fixture continuation … with a later-boot refusal" and narrows the E.b supplied record to "enrolled". That is a minor omission and does not change the meaning (repair R6).

## 6. New findings

| ID | Severity | File:line | Finding | Fix |
|---|---|---|---|---|
| N1 | **Major** (liveness, = item 6 O1) | `ops-draft/upms-luks.sh:438–440` (write order), `:408–423` (`check_public`), `:374–377` (fresh-setup custody) | The 66 setup and 84 boot private-ahead cuts hold permanently, with no owner exit (§4). The same applies to 5 early setup cuts (`initial-serials*`, `setup-state-state-before/after-file-sync`): `setup` refuses with `earlier backing, key or serial custody` and `teardown` with `owner history missing`, although the surviving serials are the constant initial document and no key or backing exists. | **R1:** add the journal-based exact-interruption recovery, with the per-publication roll-forward or roll-back rule (§4). In the fresh-setup branch, accept a serials file that equals the initial serial bytes when no state, key or backing exists. Add a P1/P4-style kill matrix test asserting that no private-ahead cut ends in `manifest differs`, plus E2 (stale private) and manifest-reverted negatives that still hold. Optional, if D4 agrees under R13's same "until … observed" clause: extend the journal to the serial-ahead window (15 setup and 15 boot cuts). |
| N2 | Note | `ops-draft/upms-luks.sh:1150–1151`, `:1243`, `:1357`, `:1366`; validate replan `:1156–1166` | The new "fresh FIRST proof after planning" check has no defect. `validate` now runs `model.apply` on a fresh snapshot with fresh evidence, then requires `replan(fresh, ev) == step`. Since the FIRST digest is a deterministic function of instance, ledger locator and identity, a "fresh proof" is the same digest re-derived under the current acquisition. The check adds a re-plan on fresh state, which is stronger than revision 1's re-plan on the old snapshot for disposition. Boot steps reuse one `filesystems` tuple per loop iteration, so the re-plan cannot drift on random UUIDs. No false holds: 112 tests, plus 179 and 106 probe completions. | None. |
| N3 | Minor | `ops-draft/upms-luks.sh:366–367` → `chains` `:483–487` | Setup with `instance.tsv` configured but the external ledger slot absent fails with a raw `[Errno 2] No such file or directory: 'external'`. Since item 2, this happens before work roots, which is good. Revision 1 failed the same way after creating them. | Map `FileNotFoundError` from the slot read to a named hold, such as `held: configured external ledger slot unreadable`, and add a refusal case to E35. |
| N4 | Minor (test strength) | `tests/test_gateb_owner.py:1210–1221` | The CLI-wait test asserts that the process is still running after 0.25 s. Measured unlocked startup is 0.136–0.139 s. Under load, a lock-ignoring entry could still be running at 0.25 s and pass vacuously, because the query shims do not check the lock. | Also assert that no `trace` row or `commands` line appears before the release, or wait for a positive "blocked" signal. |
| N5 | Minor (test gap) | `ops-draft/upms-luks.sh:415–418` | Every test that expects "history missing beneath serial" hits the first serial check (`:413–414`). None reaches the per-role body-count check, which catches an interior or newest body lost from **both** owner stores. My probe deleted `ret verify 1` from both stores and got `held: generation history missing beneath serial`, so the behaviour is right but unpinned. Mutant M16, which deletes `:415–418`, **survives** the owner and host modules (105 tests OK). | Add one owner `status` or installed-`open` case that deletes a generation body from both stores. |
| N6 | Minor (liveness, routed) | `ops-draft/upms-luks.sh:1058–1059` | A same-boot instance reopen that left a usable mapping (cut `mounted-instance`) now holds `unpublished_mapping_unverified` until reboot. Revision 1 also held. §B7.4's current-boot rule says a mapping "verified usable … rolls forward", and setup's first instance open does roll forward at the same cut. Fail-closed, and a reboot clears it. | Either roll forward when the §B7.1 checks pass and the persistent role inodes match `setup_roles`, or state in the report why the instance reopen is outside §B7.4's roll-forward. |
| N7 | Note | `src/upms/gateb_lock.py:272–278`; `src/upms/daemon.py:2459` | `descriptor_session.revalidate` lets a raw `FileNotFoundError` escape when a configured path disappears, although the session is correctly invalidated. `runtime_lock` maps every `OSError`, including transient `EMFILE` or `EIO`, to `forbidden/runtime_directory`. Both fail closed. | Wrap the walk's `OSError` in `LockUnavailable`. Optionally give non-path `OSError`s a distinct reason. |
| N8 | Minor (report) | report "A-F4 leaves operator-repair cases" | The report omits one no-exit class created by item 1's (correct) repair. After an owner-first incident on a **never-enrolled** setup, `project-policy` refuses (`host_policy_continuity_unknown`), because no supervisor witness can exist. `teardown` refuses (`teardown has an outstanding policy hold`, as §B7.5 requires), and `setup` holds. Reproduced with and without a provisioned ledger. This follows ratified §B3.3, §B7.5 and model W24b; it is not a code defect. | **R5:** name it in the report's operator-repair list, and note it for the owner (below). |
| N9 | Minor (doc) | D3 r4 change map | See §5. | **R6:** mention the evidence-column edit in the change map. |

**Noted for the owner, not a defect.** A transient policy violation during a never-enrolled setup, such as a swap unit racing the setup, now leaves a disposable setup that no owner command can clear (N8). It needs manual purge before L0 or L1. This is the combined effect of §B3.3 (record on the owner's own sample) and §B7.5 (no teardown under a policy hold) with no supervisor present. If that is not intended, the owner could ask D3 to allow §B7.5 teardown to consume an owner-first incident whose affected set lies wholly within the disposable setup. The `policy-check`-withdraws-until-reboot note from the earlier review still stands.

## 7. Repairs for revision 3

- **R1 (Major, N1):** the journal-based exact-interruption recovery, the per-publication rule, the fresh-setup tolerance for initial serials, and the kill-matrix and negative tests (§4). This needs a focused delta check by a reviewer. Rerun the P1/P4 probes and confirm that E2 still holds.
- **R2 (Minor, N3):** a named hold for an unreadable configured ledger slot at setup.
- **R3 (Minor, N4, N5):** strengthen the CLI-wait oracle, and pin the body-count serial check.
- **R4 (Minor, N6):** instance reopen roll-forward, or a stated exclusion.
- **R5 (Minor, N8):** name the owner-first-incident-on-never-enrolled-setup hold in the report.
- **R6 (Minor, N9):** complete the D3 r4 change map. Because the record is frozen, this needs an r5 or an erratum line in the next D3 revision.

N2 and N7 are notes and need no repair.

## 8. Scope and limits

- **Executed.**
  - The three fixture modules (112 tests).
  - `tests.test_daemon` at revision 2 and at HEAD.
  - 19 single-change scratch mutants: M1–M15, K_h, K_i, K_k and M16.
  - Item 1 and item 2 reproductions: Y1, Y1s, Y2, Y3, Y4, X1, X2 and partial setup with a request.
  - SC experiments E1 and E2 on revision 2, on the republish variant and on the journal prototype J.
  - P1 and P4 on revision 2 and on J.
  - Extra probes: an absent ledger slot, the never-enrolled incident exits, both-store body loss, and entry timing.

  All fixtures, mutants, prototypes and logs lived under `$TMPDIR/b0br2` and ran as a non-root user through the stub. The whole tree was deleted afterwards, and the worktree's `git status` is unchanged. The owner tool never ran outside fixture mode. No `sudo`, `cryptsetup`, `losetup`, `mount`, `umount` or `systemctl` ran on the real system. The real `/etc`, `/run` and `/dev` were not touched, and there was no network use.
- **Not executed.**
  - `tests.test_gateb_protocol` (unchanged; not rerun).
  - PostgreSQL-backed daemon tests (no cluster in the sandbox).
  - Real devices, reboot, power loss and systemd ordering.
  - Live supervisor composition.
  - B-1, B-2 and M consumers of the lock helper.
- **Process kills only.** The fixture page cache survives every kill, so the probes cover process-kill prefixes, not power-loss ordering.
- **Static only.** Report wording beyond the items listed, and the full lock and host modules beyond the diff.
- **Accepted authority.** No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

## 9. Answers

**Material findings.** I have the following, all from my own runs; I launched no agents.
- Items 1–5 and 7–12 are closed. Item 6 is partly closed: O1 is open as N1 (Major), and the SERIOUS CHALLENGE is judged (b).
- Minor findings N3–N6, N8 and N9; notes N2 and N7.
- An owner note on never-enrolled policy holds.

**Realized results and gate evidence.** Yes. I ran and reviewed fixture test results and probes that are candidate B-0b gate evidence. Null envelope:
- **Examined:**
  - the full revision 2 diff;
  - the owner script's gate, publisher, policy, boot, teardown and stub paths;
  - the test diff;
  - the report and D3 r4;
  - the cited authority rows: R13 r3's owner-record table, D4 r3 W02/W03b/W04h/W04i/W04k/W40, 0.42 §B0, §B3.2, §B7 and the candidate 14 B-0b row;
  - the outcomes in §§1–4.
- **Not examined:**
  - the protocol model's internals and its 35-minute suite;
  - PostgreSQL daemon behaviour;
  - real-host durability and systemd ordering;
  - D1 r3 beyond its teardown and AUTHORIZE rows;
  - D2, D5 and D6 of B-0c;
  - the host reader beyond the changed function and the new test;
  - every individual kill label's oracle in the 112 tests;
  - L-stage consumers.

**More than one variant.** Yes, as reviewer diagnostics only; nothing was selected among variants for the subject.
- **Count and kind:**
  - 19 single-change mutants of the owner script: 15 review mutants, 3 targeted item 4 mutants and 1 extra (M16);
  - 1 journal prototype (J), with 1 follow-up edit made after its first build and before any run (journal removal in teardown);
  - 1 HEAD archive copy for `test_daemon`.

  K_i doubled as the blind-republish variant for E2.
- **Inputs and sequence:**
  - The probes ran on revision 2 and on J.
  - I fixed one harness bug after seeing a result. The second simulated reboot in E1b failed in the fixture helper, so I replaced it with a boot-ID change and reran E1/E2 on revision 2.
  - M16's first launch died with its shell before running, and its second errored because its fixture directory was missing. I reran it a third time with the directory created; only that third run counts.
- **Selection.** There was no selection criterion, held-out data or tuning. Each mutant has a fixed kill criterion: its target test fails on the intended assertion.
- **Lineage.** This is a fresh review session that consumed the earlier review's Part A and Part B as evidence. Its Part B mutant definitions were re-derived against revision 2 line numbers. I did not reuse earlier scratch trees.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
