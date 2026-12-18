**Verdict: PASS with repairs (B-0b exit met once the repairs below land; the repairs are test-only plus text, with one optional small code hardening).** R1 is closed. The publication journal is correctly ordered, and every owner publication is classified. Every classification agrees with R13 r3 and D1 r3: restrictive and bookkeeping steps roll forward, and authority releases roll back. E1 and E2 pass on revision 3, and the probes reproduce the report exactly. They show zero `manifest differs`, zero raw errors, no key change, no double format and no close. A second crash inside recovery never changes the outcome. R2–R6 are closed, R6 as an erratum. There is no Blocker or Major finding. Two journal guards that are correct in the code are not pinned by any test. One of them (MJ2, the predecessor-manifest check) is safety-relevant: without it, a stale private-state and journal pair erases a public incident and guard. Repair X1 adds that test. The remaining findings are Minor or Notes.

# Delta review of Gate B stage B-0b, revision 3

18 December 2026 (UTC). The reviewer is Claude (Anthropic, Opus 5.5), cross-family to the implementer GPT-6.2 Sol (OpenAI). The review follows SSDP 7.2.1. It ran read-only on the worktree at HEAD `639d76f`, plus the uncommitted revision 3 diff. All scratch work was under `$TMPDIR`. R is the repository root.

**Subject.** The uncommitted diff against `639d76f` changes seven files:
- `R/ops-draft/upms-luks.sh`, `R/src/upms/gateb_lock.py`, `R/src/upms/gateb_host.py` and `R/src/upms/daemon.py`;
- `R/tests/test_gateb_owner.py`, `R/tests/test_gateb_lock.py` and `R/tests/test_gateb_host.py`.

It comes with the new `R/workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r3_2026-12-18.md` (`4ffca009…8c4b`).

**Hashes.** I recomputed all seven subject hashes, and each equals the report's value:
- script `25215b32…ad90`;
- lock `329beb48…bb53`, equal to `LOCK_SHA256` at `upms-luks.sh:61`;
- host `9a29cc6b…be46b`;
- daemon `d8d89e0a…10773`;
- tests: owner `c8e973a1…94e9`, lock `2c545a39…7b4e`, host `22dcd7ca…86e9`.

`src/upms/gateb_protocol.py` (`7b1cad41…f2ef2f2`) and `tests/test_gateb_protocol.py` (`5f05ed5e…ac42d`) are untouched: `git diff --stat` on both is empty.

**Authority used.**
- The revision 2 delta review, §4 and §§6–7.
- R13 r3: the owner record table, the serial row, and "Reacquisition makes prior plans and transient receipts unusable".
- D1 r3, rows `record_restart_retirement`, `retire_interrupted_open`, `publish_generation`, `publish_readiness`, `clear_policy_guard` and `finish_policy_invalidation`.
- D3 r4 and D4 r3: W02, W04h–k and W24b.
- Ratified 0.42: §B0.2, §B3 item 3 ("an interrupted taint write, or an unprovable window holds"), §B7.4 and §B7.5.

## 1. R1–R6

| # | Repair | Status | Evidence (reproduced unless stated) |
|---|---|---|---|
| R1 | Journal-based exact-interruption recovery, per-publication rule, initial-serials tolerance, kill matrix and negatives | **Closed** (test gap X1) | §2 for the design check, §3 for the attacks, §4 for the probes. The code is at `upms-luks.sh:40–51` (classes), `:478–507` (`read_publication`), `:509–516` (`clear_publication`), `:518–544` (`recover_publication`), `:559–580` (`publish`) and `:393–431` (initial setup). P1 and P4 have 0 `manifest differs` (revision 2 had 66 and 84). All five initial-serial cuts complete. E1 and E2 pass. New tests: `test_W04i_initial_serials_and_setup_journal_kill_matrix`, `…_replay_is_exact_and_recovery_can_itself_be_interrupted`, `…_stale_private_and_reverted_manifest_hold`, `…_forged_or_mismatched_journal_holds`, `test_W04h_private_latch_clear_requires_committed_publication` and `test_W04i_boot_settled_private_rollback_replans_readiness`. The "optional" serial-ahead extension was not taken (X4). |
| R2 | Named hold for an unreadable ledger slot | **Closed** | `upms-luks.sh:626–629`. A slot that is absent, a symlink, a directory or mode 0666 each gives `held: configured external ledger slot unreadable`. The only new paths come from lock acquisition (`run/upms-luks/lifecycle.lock` and its directories), as in revision 2 item 2. |
| R3 | CLI-wait oracle and body-count pin | **Closed** | `test_W02_owner_cli_waits_for_shared_lifecycle_lock` (`tests/test_gateb_owner.py:1396–1416`) waits until `/proc/locks` lists the owner PID as an exclusive FLOCK waiter on the fixture lock inode. It then asserts that trace and commands are unchanged before release, so the oracle can no longer pass vacuously. M16 is killed (§5). It fails at `:1151` with the generic model reason `generation_history_missing`, so the dedicated reason is what pins it. |
| R4 | Same-boot instance reopen roll-forward | **Closed** | `upms-luks.sh:1201–1214` and `:1378–1380`. It cannot release on an unverified mapping. The roll-forward requires all of: the exact `reopen_boot` intent in this boot; `usable` from `mapping_observation`, which covers mapper, loop source, backing, filesystem UUID and the `metadata_csum` measurement; key custody; mount root `owner:group 0700`; and exact role inodes equal to `setup_roles`. The mount root is synced and re-observed before `instance-current` (roll-forward class). Readiness still needs a re-planned `publish_readiness` and `verify_readiness`. My probes after a kill at `mounted-instance` hold, with owner records unchanged and no close, for each of: root mode 0755, key mode 0600, a removed role, a replaced role, a changed filesystem UUID, and unmounted but mapped. The control and four second-stage `instance-current` cuts complete. An extra non-role entry in the instance root is accepted, as on a normal reopen (Note). |
| R5 | Name the never-enrolled owner-first-incident hold | **Closed** | Report, "Operator-repair holds", bullet 3. |
| R6 | D3 r4 change-map gap | **Closed as an erratum** (text, X5) | The erratum is in the B-0b report. The revision 2 review asked for it in the next D3 revision or an r5. Carry it into the next D3 revision. |

## 2. The journal design check

**Format.** The journal is `R/etc/upms-luks.d/publication.json`, read with `read_owner_file(mode=0o600)`: a regular file, owned by the owner, single link, no `O_NOFOLLOW` traversal, at most 1 MiB. It must be canonical ASCII JSON with a terminal LF and exactly seven keys:
- `format` must be the integer 1;
- `operation` must be a classified label;
- the four digests must be lowercase 64-hex, null only for the setup-state predecessors;
- `rollback_state` must be present exactly for roll-back operations, and its SHA-256 must equal `before_state`.

Every journaled private state gets a fresh `publication_id`, so successor digests never repeat.

**Write order** (`publish`, `:559–580`):
1. Under exclusive O lock, require that no journal is present (`check_owner_publication`).
2. Read the predecessor manifest and private state, and require `manifest == projection(predecessor)`.
3. Write the journal: temp file, fsync, rename, parent fsync, readback.
4. Write the private state the same way.
5. Write the manifest the same way.
6. Unlink the journal and fsync its parent.

Setup first fsyncs `R/etc` so that both metadata directory names are durable (`:335–338`). Serials still advance before the body (`:1471`). The readiness marker comes after the journal is cleared (`:1437–1440`). Withdrawal precedes policy and restore records.

**Recovery rule** (`:518–544`, which runs in `load` before `check_public` at every entry except a teardown with its latch set, where a journal holds, `:444–450`):
1. Check the serials.
2. If the private bytes equal `before_state`, the publication is unapplied: require the manifest to equal `before` and the projection, then discard the journal.
3. Otherwise require that the private bytes equal `after_state`, the projection equals `after`, and the manifest is in {`before`, `after`}.
4. For a roll-back operation whose manifest has not moved (or whose projection does not change), restore the journaled predecessor, after checking its serials and that its projection equals `before`.
5. Otherwise finish the manifest rename, unless the manifest already equals the projection.
6. Run `check_public`, fsync both directories, and unlink the journal.

Every other combination raises `PREFIX_HOLD` with no write.

**Classification.** Every `publish()` call site carries a classified label, and an unclassified label is refused (`:560`). I enumerated the call sites at `:431`, `:749`, `:829`, `:841`, `:845`, `:866`, `:891`, `:1363`, `:1393`, `:1437`, `:1484`, `:1541` and `:1596`, and the model operations that reach `:749`, `:891`, `:1484` and `:1541`. Each one is in `ROLL_FORWARD` or `ROLL_BACK`.

| Class | Operations | Judgment against R13 r3, D1 r3 and 0.42 |
|---|---|---|
| Roll forward | `setup-state`, `boot-intent`, `instance-current`, `reserve_generation-*`, `record_open_intent-*`, `publish_generation-*`, `record_restart_retirement-*`, `retire_interrupted_open-*`, `policy-sampling`, `policy-incident`, `policy-project`, `persist_generation_taint`, `restore-event` | **Correct.** Each one only adds a restriction (latch, incident, guard, taint, restore hold, `booting` phase) or bookkeeping that no consumer treats as authority. D1 r3 marks retirement and abandoned-open as "(accounting)" and says "intact usable rolls forward". A `cur` row from `publish_generation` or `instance-current` cannot release by itself: readiness needs a fresh `publish_readiness` re-plan under the new acquisition and `verify_readiness` re-observation (D1 r3 `publish_readiness`). `policy-incident` clears the sampling latch, but only in the same publication that sets a stronger incident and guard. So rolling forward never completes an authority-releasing plan from an earlier acquisition. |
| Roll back | `authorize_first_enrollment`, `activate_enrollment`, `clear_policy_guard`, `finish_policy_invalidation`, `owner_disposes_unavailable_scratch`, `owner_resolves_unbound_scratch`, `boot-settled`, `policy-sampled` | **Correct.** Each one releases authority or clears a latch. None adds a restriction that the rollback could lose. No physical effect and no serial advance lies between the predecessor save and the manifest rename. The re-plan runs under the new acquisition, which is what R13 requires. `clear_policy_guard` and `finish_policy_invalidation` roll back to a state with the guard or incident still present, which meets W24b ("can only hold or complete"). I checked this by mutation: MJ4 moves `clear_policy_guard` to roll-forward and is killed by W04h, because the guard is published cleared. Once the manifest rename of a before≠after release is visible, that release is committed and recovery only clears the journal. That is correct, since the release is already public. |

**`status` now writes.** Any O entry, including `status`, may finish or roll back a pending publication under exclusive lock. This is consistent with the design, and D3 r4 does not forbid it (Note).

## 3. Journal attack results (revision 3)

The rows group three kinds of evidence: **(a)** my experiments; **(s)** the same experiment run on a scratch mutant; **(t)** existing tests that I read.

| Attack | Result |
|---|---|
| **E2 rerun**: stale private copy, no journal. Setup, then `policy-check` with swap records incident and guard; swap off; private state replaced by the pre-incident copy | **Holds.** `status`, `policy-check` and `setup` each give `manifest differs`, with files byte-identical. After a simulated reboot, installed `open` holds the same way; the manifest still carries the incident and `policy_guard yes`; no readiness, no journal. (a) |
| Stale private copy **with** a journal: authorize killed after the manifest rename, then private state reverted to the journal's own `rollback_state` | **Holds** (`manifest differs`), with no write. The unapplied branch requires manifest = `before`. (a) |
| Stale journal from an earlier **completed** publication, restored after later work (three origin cuts: before unlink, after the manifest rename, after the state rename; the later work is a clean `policy-check`) | **Holds** at `status`, and again at installed `open` after a reboot, with no write. Removing the stale journal restores `current`. (a) |
| Stale journal restored with **no** later save | Benign. Forward: the manifest already equals the projection, so the journal is only cleared. For the one before=after roll-back operation (`policy-sampled`), recovery re-imposes the sampling latch, which is a restriction (X3). (a) |
| Coincidental manifest match after a later change | Not reachable from in-model faults. The successor digest covers a fresh `publication_id`, a journal requires byte-exact private bytes, and no publication can start while a journal exists (`:561`). |
| Stale private-state **and** journal pair restored against a newer manifest (pair from a kill at `publish_generation-diag-state-after-rename`; then setup completes, an incident and guard are recorded, and the pair is restored) | **Revision 3 holds** (`manifest differs`); incident and guard stay public; installed `open` after a reboot also holds. (a) **Under mutant MJ2**, which drops `current in (before, after)` (`:530`), `status` exits 0 and **rewrites the manifest without the incident and guard**. (s) No test kills MJ2 (X1). |
| Forged or mismatched journal: symlink, hard link (nlink 2), directory, FIFO, mode 0640 | `held: owner publication journal unreadable or untrusted`, no write. (a) The tests cover wrong owner (by patched `fstat`), mode 0644 and a symlink at the shared reader. (t) |
| Forged contents: oversized, non-canonical, `format` 2 or `true`, unknown or unclassified operation, missing or altered `rollback_state`, wrong `before_state`, extra field, uppercase digest, empty | `held: invalid owner publication journal`, no write. (a) The tests cover altered `before_manifest`, `after_manifest` and `after_state`, plus a duplicate key. (t) |
| A roll-back journal **relabelled** as a roll-forward operation, with `rollback_state` null | **Accepted**: recovery rolls the authorization forward and publishes the pending enrollment row. (a) This needs a fabricated root-owned 0600 record, which is outside the §B0.2 fault model, as the report states. Defense in depth (X2). |
| Kill during the journal write | P1 and P4 include every `*-journal-*` label: they complete, or hold only in the serial-ahead window (§4). (a) Initial setup with a temporary private file and an exact setup journal: the temporary file is removed and setup completes. An unrelated private file, non-initial serials, or a non-setup entry holds without deleting anything. (a) |
| Kill during roll-forward or rollback, and a second crash during recovery | P5 (§4): 355 double-kill runs, no outcome change and no raw error. (a) The tests kill rollback and forward recovery at all four write cuts. (t) |
| Rollback restoring stale or superseded predecessor bytes | Not possible. The rollback bytes are bound to `before_state` (`:501`), their projection must equal `before`, the current manifest must equal `before` (or before=after), and their serials are re-checked (`:532–536`). (a)+(t) |
| Rollback re-releasing authority, or erasing an incident, taint or guard | Not possible in-model. The predecessor is the last published, manifest-checked state, and no roll-back operation adds a restriction. MJ1 (roll-forward instead of rollback) is killed. MJ4 (`clear_policy_guard` rolled forward) is killed. (s) |
| A journal left behind that later misleads | After every completed entry in P1, P4 and P5, no journal remains. A journal is left only beside a hold: the 15 serial-ahead cuts per probe (X4). It is then consumed exactly or held. The host reader refuses readiness while the name exists (`gateb_host.py:823`, `:843–844`; the test is `test_revision8_ready_holds_during_unresolved_owner_publication`). Teardown with its latch set refuses a journal, and teardown removes it with its temporaries. (a)+(t) |
| **E1 rerun**: every entry after a private-ahead cut (setup `reserve_generation-verify-state-after-parent-sync`; boot `boot-intent-state-after-parent-sync`) | All 14 entry runs recover the journal, and **none** ends in `manifest differs`. Outcomes: `setup`, `status`, `policy-check` and `restore` exit 0; setup-context `open` gives `setup has not installed the boot unit`; `project-policy` gives `supervisor_policy_incident_required`; after a reboot, `teardown` gives `setup mount or mount intent unverified`. The follow-on `setup` or `open` completes to `current`, except after `restore`, which correctly holds `owner_restore_pending_provenance`. (a) |

## 4. Probes

The probes use the same design as the revision 2 review. P1 kills `setup` at the first occurrence of each distinct label of a clean setup, then reruns `setup`. P4 runs setup and a simulated reboot, kills installed `open` at each label of a clean boot, then reruns installed `open`. Each P1 and P4 run gets a fresh fixture. Every run checks the instance key's inode and bytes when present, that `luksFormat` ran at most once, that no `cryptsetup close` or `umount` ran, and that every rc-0 rerun reports `current`.

P5 is new. It applies a second kill inside recovery. For every publication on the setup and boot paths, it takes three first cuts: `-journal-after-parent-sync` (unapplied), `-state-after-rename` (forward or rollback) and `-manifest-after-rename`. Each recovery label (everything up to and including the first `publication-after-parent-sync` of the rerun) is then killed, followed by a third run. The third run's outcome is compared with the single-kill outcome.

| Probe | Labels or runs | Completed | Named hold | `manifest differs` | Raw error | Key change, double format, close, rc 0 without `current` |
|---|---|---|---|---|---|---|
| P1 revision 2 (earlier review) | 320 | 179 | 141 | 66 | 0 | none |
| **P1 revision 3** | **383** | **304** | **79** | **0** | **0** | **none** |
| P4 revision 2 (earlier review) | 238 | 106 | 132 | 84 | 0 | none |
| **P4 revision 3** | **316** | **256** | **60** | **0** | **0** | **none** |
| **P5 revision 3** (36 P1 and 45 P4 first cuts) | **355** second-crash runs | **349** | **6** | **0** | **0** | **none.** Every outcome equals the single-kill outcome. |

Holds by reason:
- **P1:**
  - 32 `unpublished_mapping_unverified`;
  - 30 `generation or restore history missing beneath serial`;
  - 12 `unadmitted backing after allocation intent` (3 per role);
  - 5 `readiness is unavailable`.
- **P4:**
  - 30 serial;
  - 25 `unpublished_mapping_unverified`;
  - 5 `readiness is unavailable`.
- **P5:** 6 `readiness is unavailable`, all after the `boot-settled` manifest rename, which is the committed settled prefix without a marker.

These match the report's figures exactly. All five `initial-serials` cuts complete. The 15 `reserve_generation-*` journal cuts and pre-rename state cuts in each probe hold with the serial reason and leave the journal in place (X4).

## 5. Test results

| Run | Result |
|---|---|
| `PATH=…/env/bin PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host` with `TMPDIR` set to a nested sandbox directory | **122 tests OK in 1494.5 s** (the report gives 122 in 1438.3 s). The tests run in the sandbox without path edits. The run overlapped my probes, under `nice`. |
| `tests.test_daemon` at revision 3 | 15 run: 1 failure (`FailedStart.test_a_failed_start_is_followed_by_a_stop`), 6 `setUpClass` errors (`RuntimeError: PostgreSQL did not start`), 4 skipped. |
| `tests.test_daemon` at HEAD `639d76f` (`git archive` of `src`, `tests` and `tools`) | Identical: 15 / 1 / 6 / 4, with the same failure and errors. No regression. |
| `tests.test_gateb_protocol` | Not run, as instructed. The model and its tests are unchanged (hashes above). |
| `/tmp/upmspg*` | None before or after. |

## 6. Mutants

Each mutant is a single-change scratch copy under `$TMPDIR`. Line numbers refer to revision 3 of `upms-luks.sh`. "Killed" means the target test fails on the intended assertion.

| Mutant | Change (revision 3 line) | Target test | Killed? | Failing assertion |
|---|---|---|---|---|
| M3 | setup-root content equality (`:1638`) | `test_W40a_teardown_refuses_each_unaccounted_root_and_artifact` | Yes | teardown exits 0 with unaccounted content (4 failures, 2 errors) |
| M4 | fresh-setup custody (`:414–415`) | `test_E35_setup_refuses_earlier_key_backing_or_serial_custody` | Yes | all 3 custody cases miss the dedicated reason |
| M5 | backing-first exclusion (`:952`) | `test_E35_setup_refuses_unadmitted_backing_before_allocation_intent` | Yes | later `unadmitted backing after allocation intent` instead |
| M11 | later or retired generation (`:1614`) | `test_W40c_supplied_later_generation_refuses_below_teardown` | Yes | `setup filesystem differs` instead |
| M14 | install from the verified buffer (`:1714` reads the source) | `test_E35_setup_install_uses_the_verified_buffer` | Yes | installed bytes include the post-verification change |
| M15 | key mode custody (`:987`) | `test_E35_setup_refuses_invalid_existing_key_custody` | Yes | setup exits 0 |
| K_h | interrupted-sample latch (`:809`) | `test_W04h_owner_first_sampling_and_incident_publication_cuts` | Yes | 27 cuts give `readiness is unavailable` instead of `interrupted owner policy sample` |
| K_i | blind republish in `check_public` (`:470`) | `test_W04h_W04i_W04k_stale_private_and_reverted_manifest_hold` | Yes | `status` exits 0 for the private and manifest sides and after reboot |
| K_k | `check_public` ignores mismatch (`:470`) | same | Yes | `status` exits 0 |
| J_match | drop the successor private and projection match (`:529`) | `test_W04i_W04k_forged_or_mismatched_journal_holds` | Yes | `status` reports `current` for altered `after_manifest` and `after_state` |
| M16 | per-role body count (`:459–462`) | `test_W03b_owner_status_refuses_interior_generation_and_serial_loss` | Yes | the generic `generation_history_missing` replaces the dedicated reason |
| **MJ1** (mine) | roll every authority release forward (`:531` → `if False`) | replay, latch-clear and boot-settled rollback tests | Yes | 7 failures; for example, the rollback recovery cut is never reached (`status` exits 0 instead of being killed at `publication-rollback-state-*`) |
| **MJ4** (mine) | `clear_policy_guard` moved to roll-forward (`:42`, `:47`) | `test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts` and W24a/b | Yes | 6 failures: the guard is published cleared after a kill after the state rename |
| **MJ2** (mine) | accept a journal whose old manifest digest does not match: drop `current in (before, after)` (`:530`) | forged, replay, stale and initial journal tests; then the whole owner module | **No (survives)** | 4 targeted tests pass; whole owner module: **62 tests OK in 1451 s**. The §3 pair experiment shows the hazard: the public incident and guard are erased (X1). |
| **MJ3** (mine) | drop the `rollback_state` → `before_state` digest binding (`:501`) | forged and replay tests; then the whole owner module | **No (survives)** | 2 targeted tests pass; whole owner module: **62 tests OK in 1451 s**. My altered-rollback probe makes `status` exit 0 and write the altered bytes into the private state (X2, out-of-model). |

**Result: 13 of 15 killed.** The 9 required spot checks (M3, M4, M5, M11, M14, M15, K_h, K_i and K_k) and the journal-match mutant are all killed, and so are M16 and my MJ1 and MJ4. My MJ2 and MJ3 survive. MJ2 guards an in-model fault, so its survival is repair X1. MJ3 guards only against fabrication (X2).

## 7. Other files

- **`gateb_lock.py`:** the new `check_owner_publication` (`:151–163`) requires a lifecycle acquisition. It checks that the name is absent with `lstat` through the trusted-directory walk and never reads the contents, then re-checks the acquisition. A symlink or any other type counts as present and holds. No regression.
- **`gateb_host.py`:** the revision 8 reader checks the absence before observing the topology (`:823`) and again afterwards (`:843–844`). The revision 7 path is unchanged. Because O publishes under the exclusive lock and the reader holds the shared lock, a journal seen here means an interrupted O, and readiness is reported `unproved`. No regression.
- **`daemon.py`:** `_legacy_child_fd()` moves inside the `try` (`:2457`), so a lock change before the handoff maps to `forbidden/runtime_directory` instead of escaping raw. This narrows revision 2's N7 and is tested (`tests/test_gateb_lock.py:175–177`). There is no `test_daemon` change against HEAD.
- **`upms-luks.sh`, other changes:**
  - `manifest_bytes(state=None)` is a pure refactor.
  - `chains` now maps `OSError` and `LockUnavailable` to a named hold (R2).
  - teardown now removes the journal and its temporaries (`:1704`).
  - `check_setup_gate` (`:379–390`) still reads the private state before recovery. With a pending `authorize` rollback, `setup` refuses `B-0d: enrolled setup or teardown` until another entry recovers. This fails closed (Note).

## 8. New findings

| ID | Severity | File:line | Finding | Fix |
|---|---|---|---|---|
| X1 | **Minor** (test gap, safety-relevant guard; code correct) | `ops-draft/upms-luks.sh:530`; `tests/test_gateb_owner.py` | No test pins the forward-branch requirement that the current manifest be the journaled `before` or `after`. Mutant MJ2 survives. Without the guard, a stale private-state and journal pair restored against a newer manifest rewrites the manifest from the stale projection: E2 again, but through the journal. I reproduced this: the public incident and `policy_guard yes` were erased and `status` exited 0. This is an in-model §B0.2 "restored … without its peers" case. Revision 3 holds correctly. | Add a negative test. Kill at a roll-forward publication's `-state-after-rename`; save the private state and journal; complete; record an owner-first incident; restore the pair. Assert that `status` and installed `open` after a reboot hold with `manifest differs`, and that the manifest, incident and guard are unchanged. |
| X2 | Minor (defense in depth; outside the fault model) | `ops-draft/upms-luks.sh:478–507`, `:531` | The recovery class comes from the journal's own `operation` field. A roll-back journal relabelled with a roll-forward name and a null `rollback_state` makes recovery publish the authority release (pending enrollment row) under a new acquisition. Separately, mutant MJ3 (no `rollback_state` → `before_state` binding) survives the tests, and an altered rollback string would be written into private state. Both need a fabricated root-owned 0600 record, which the report declares out of model. | Record the operation in the private successor next to `publication_id`, and require on recovery that `journal["operation"]` equals the successor's recorded operation. Add forged-journal subtests for `operation`, `rollback_state` and `before_state`. |
| X3 | Minor (liveness; documented, lawful) | `ops-draft/upms-luks.sh:43`, `:845`; `test_W04h_private_latch_clear_requires_committed_publication` | `policy-sampled` rolls back (before = after projection), so the journal unlink is its commit point. A clean explicit `policy-check` killed anywhere from the private rename to the journal unlink now leaves the permanent `interrupted owner policy sample` hold. Revision 2 completed at the post-rename cuts. This is consistent with R13 ("Reacquisition makes … transient receipts unusable") and 0.42 §B3 item 3 ("an unprovable window holds"), and the class is in the operator-repair list. | No code change required. Optionally say in the operator-repair bullet that this window includes the private latch clear that was never acknowledged. |
| X4 | Minor (liveness, carried optional) | `ops-draft/upms-luks.sh:1471` → `:1484` | The serial-ahead window now holds at 30 cuts per probe instead of 15, because the journal adds cut points inside it. 15 of these leave the journal beside the hold. Those journals do not mislead: they are discarded exactly once the serial issue is repaired, or they hold. The revision 2 review's optional extension of the journal to the serial window was not taken, and the report keeps the class as operator repair. | Optional (D4): journal `reserve_generation` and `restore` before their serial publication, carrying the successor bytes, so that recovery can complete them under R13's "until the exact O prefix is independently observed". |
| X5 | Minor (text) | report, "D3 r4 erratum" | The erratum is recorded in the B-0b report rather than in a D3 revision. | Carry it into the next D3 revision or into r5. |
| X6 | Note | `ops-draft/upms-luks.sh:448–450` | `status` (and any O entry) may now finish or roll back a pending publication. This is fine under exclusive O lock. | Say so in the operator text. |
| X7 | Note | `ops-draft/upms-luks.sh:379–390` | `check_setup_gate` reads the unrecovered private state. This fails closed (§7). | None, or recover before the setup gate. |
| X8 | Note | `ops-draft/upms-luks.sh:572–580` | Power-loss limit: for a before≠after release, the commit point is the manifest rename. A crash after the rename and before its parent fsync releases the lock. A reader could then act on a manifest that a power loss later reverts, and recovery would roll back. The probes here cover process kills only. The owner's back-checks would hold. | Record as a real-host durability limit (L-stage). |
| X9 | Note | `ops-draft/upms-luks.sh:52`, `:530` | A journal mismatch and a plain manifest mismatch share one reason, so an operator cannot tell a stale journal from a stale private state. | Optional distinct reason. |

No finding is at Major or above. I found no possible SERIOUS CHALLENGE to R13 r3 or D1 r3.

## 9. Scope and limits

- **Executed:**
  - the three fixture modules;
  - `tests.test_daemon` at revision 3 and at HEAD;
  - 15 single-change mutants: 11 from the review set (M3, M4, M5, M11, M14, M15, K_h, K_i, K_k, J_match and M16) and 4 of my own (MJ1–MJ4), with MJ2 and MJ3 also run against the whole owner module;
  - the journal attacks in §3, including E1 and E2;
  - R2 and R4 probes;
  - P1, P4 and P5.

  Everything ran as a non-root user through the stub, in fixtures under `$TMPDIR/b0br3`, which was deleted afterwards. The worktree's `git status` is unchanged. The owner tool never ran outside fixture mode. No `sudo`, `cryptsetup`, `losetup`, `mount`, `umount` or `systemctl` ran on the real system. The real `/etc`, `/run` and `/dev` were not touched, and there was no network use.
- **Not executed:**
  - `tests.test_gateb_protocol`;
  - PostgreSQL-backed daemon tests;
  - real devices, reboot, power loss and systemd ordering;
  - live supervisor composition;
  - the host reader against an owner fixture (the journal guard was checked by code reading and the host unit test);
  - the N4 lock-bypass mutant (the oracle was checked by reading);
  - M1, M2, M6–M10, M12 and M13 (the report's claims for these were not re-verified).
- **Process kills only.** The fixture page cache survives each kill.
- **Accepted authority.** No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

## 10. Answers

**Material findings.** I have the following, all from my own runs; I launched no agents.
- R1–R6 are closed (R6 as an erratum, to be carried into D3).
- X1 (Minor, safety-relevant test gap): mutant MJ2 survives, and I reproduced its hazard of erasing the incident and guard.
- X2 (Minor, out-of-model hardening): journal operation relabel and MJ3.
- X3 and X4 (Minor liveness, lawful or carried).
- X5 (text).
- Notes X6–X9.
- None is Major or above.

**Realized results and gate evidence.** Yes. I ran and reviewed fixture test results, probes and mutants that are candidate B-0b gate evidence. Null envelope:
- **Examined:**
  - the full revision 3 diff;
  - the owner publisher, recovery, initial-setup, reopen, policy and teardown paths;
  - the lock and host journal checks and the daemon handoff;
  - the new tests;
  - the report;
  - the cited rows of R13 r3, D1 r3, D4 r3 and 0.42 §B0.2, §B3 item 3, §B7.4 and §B7.5;
  - the outcomes in §§3–6.
- **Not examined:**
  - the protocol model's internals and its suite;
  - PostgreSQL daemon behaviour;
  - real-host durability and systemd ordering;
  - D2, D5 and D6 of B-0c;
  - the 10 review mutants not rerun;
  - the individual kill-label oracles inside every test;
  - L-stage consumers of the journal check (S ENROLL readers in B-1).

**More than one variant.** Yes, as reviewer diagnostics only. Nothing was selected among variants for the subject.
- **Count and kind:**
  - 15 single-change mutants of the owner script;
  - 1 HEAD archive copy for `test_daemon`.
- **Harness fixes:**
  - The P1 and P4 harness wrote its JSON side file to a wrong path; the counts come from the printed summary, which is unaffected.
  - The first A3 attempt did not fire its kill because my harness deleted the kill file. I fixed the harness (a kill-count parameter) and reran A3–A5. Only the rerun counts.
- **Selection.** There was no selection criterion, held-out data or tuning. Each mutant has a fixed kill criterion.
- **Lineage.** This is a fresh session. Mutant definitions were re-derived against revision 3 line numbers. No earlier scratch trees were reused; the revision 2 review's were already deleted.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
