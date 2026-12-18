<!-- Recorded by Claude from a Claude (Opus 5.5) subagent review report, .dev/wip/i16c/b0b-review-tests.md. -->

<!-- Claude (Anthropic) cross-family review of Sol's B-0b tests at a68eb9d. Read-only review; only this file written. -->

# B-0b test review (cross-family): owner, lock and host tests at `a68eb9d`

**Verdict: NO-PASS.** The run is green, and the B-0b tests that remain are mostly well built: real kill cuts, exact model reasons, snapshot-equality "no prefix" checks and an honest supplied-state labelling. However, the rewrite dropped the whole `OwnerTool` class from `tests/test_gateb_host.py` (22 methods) without moving its destructive-path and key-path guards anywhere. Revision 8 still implements those guards, and B-0b is the stage allocated to test them. I ran 15 single-line mutants of `ops-draft/upms-luks.sh`, each removing one such guard. **All 15 survived the complete owner and host suites** (82 tests each). Most W04 kill-cut tests also assert only an oracle that the cut point makes true by construction. The exit therefore isn't met for W04h/W04i (oracle), W40a's §B7.5 negatives, D3 E35 setup and teardown first effects or the W02 owner inventory.

Subject: `git diff 4b1e4bc a68eb9d -- tests/`. That is `tests/test_gateb_owner.py` (new, 1026 lines), `tests/test_gateb_lock.py` (new, 117 lines) and `tests/test_gateb_host.py` (−22 methods, +3). It is read against `ops-draft/upms-luks.sh` at `a68eb9d`, candidate 14 §3 (B-0b row, R14), the D4 r3 witness table, D3 r3 (E35 rows) and Sol's report `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_2026-12-18.md`.

## Findings

| ID | Severity | File:line | Counterexample | Repair |
|---|---|---|---|---|
| F1 | **Major** | `ops-draft/upms-luks.sh:1461-1480` (teardown guard), `:1409-1458` (`setup_roots_only`); tests `tests/test_gateb_owner.py:454-489, 911-918` | The never-enrolled teardown's §B7.5 prechecks have no negative test, except "unmounted current generation" (W40b) and "recovery-copy name in wrong root". Each mutant below deletes one precheck from a path that then `unlink`s every backing, the unit, the installed binary and the instance key. Each one survived all 82 owner and host tests: **M1** drops `not self.state["restores"]` (teardown after an OD-4 restore event), **M2** drops `not self.request_names()` (outstanding supervisor requests), **M3** drops the `set(names) != expected` content check (`:1437`) (an unaccounted `verify/payload` or `instance/.registration-nonce` is deleted), **M8** drops `state["boot"] == self.boot` (later-boot teardown), **M12** drops the tainted-generation check and **M13** drops the boot-unit identity check. The old `test_teardown_needs_current_unbound_authority_and_no_restore` and `test_never_enrolled_teardown_checks_contents_even_with_clean_manifest` guarded the rev 7 equivalents, and nothing replaced them. D3 r3 E35 teardown requires that the "never-enrolled positive starts only after full §B7.5 proof". | Add one teardown negative per precheck: restore event, request file present, tainted generation, later boot, policy receipt or log present, unit bytes differ, installed bytes differ, and unaccounted content in each of instance, scratch and `lost+found`. Each case asserts its own reason (see F6), an unchanged snapshot, the backing still present and no `cryptsetup close` or `umount`. |
| F2 | **Major** | `ops-draft/upms-luks.sh:355-367` (`load` fresh-setup custody refusal), `:772-811` (`setup_backing`), `:813-850` (`check_key`, `instance_header`) | Setup's key and backing creation paths are untested. **M4** (accept fresh setup over an existing key, backing or serials file), **M5** (drop the `unadmitted backing already exists` refusal before `O_CREAT`) and **M15** (drop the 0400/64-byte/nlink custody check on an existing instance key) all survived. No test kills at `instance-key-before-publish`, `instance-key-synced-unnamed`, `instance-key-linked`, `instance-key`, `instance-header`, `backing-created-*`, `backing-*`, `mapped-*`, `formatted-*`, `mounted-*` or `install-*`, and no test reruns setup after any kill. The old `test_setup_kill_and_resume_at_every_checkpoint`, `test_existing_instance_key_and_identity_survive_setup` and `test_backing_first_creation_excludes_an_unadmitted_file` covered these. This is the path that runs with real keys at L0/L1. | Restore an every-trace-point setup kill matrix: enumerate `trace` from a clean run, kill at each label's first occurrence, then rerun setup. Assert either a settled ready state or a named hold, and assert that an existing key's bytes and inode are unchanged across resume, that `luksFormat` occurs at most once per backing and that an injected unadmitted `*.img` is refused and preserved. Add explicit refusals for existing key, backing or serial custody, and for wrong key mode or size. |
| F3 | **Major** | `tests/test_gateb_owner.py:730-746` (W04i), `705-728` (W04h owner-first), `772-801` (W04h projection), `958-966` (W04k) | **Self-fulfilling W04 oracle.** After each kill these tests assert only `ready` absent (or unchanged) plus no close. Setup publishes `ready` only as its last step, and policy and restore withdraw it before every cut tested. So `assertFalse(self.ready.exists())` holds for any implementation of the cut publishers, including one that writes garbage or nothing. Disposition never touches `ready`, so "marker unchanged" is likewise vacuous for W04k. D4 W04 requires that "every unsafe/uncertain prefix keeps fence". That means the next actor (owner rerun, installed boot, H reader) must hold on, or complete exactly, the prefix the cut left. Only W04f (`:676-703`, status reason "manifest differs"), W04j (`:810-832`) and the single cut in `:845-860` re-observe the prefix. The test named `..._boot_serial_reservation_intent_...` (`:730`) runs **setup only**, never the post-reboot `open`, so the D4 W04i "boot" sub-row has no cut at all. | After every cut, re-enter through the installed boot `open` and owner `status`/`setup`, and assert the specific hold reason or the exact completed state (generation numbers, UUIDs, serials). Add the same publisher cuts on a post-reboot installed `open`. For W04k, assert the disposition row is absent or exact and that `status` holds or passes per prefix. |
| F4 | **Major** | `ops-draft/upms-luks.sh:730-745` (`check_store`, `backing_stat`), `:958-964` (`qualify_fs`), `:1508-1519` (`install`), `:1585-1592` (setup digest and trusted source directory) | Setup integrity guards are untested. **M9** (store identity), **M10** (backing inode identity, which guards `luksFormat`, `fallocate` and teardown `unlink`), **M6** (metadata_csum absent), **M7** (feature-measurement UUID mismatch) and **M14** (install re-reads the mutable source instead of the verified buffer) all survived. The shim still implements the triggers `replace-source-on-fallocate`, `no-metadata-csum` and `wrong-feature-uuid` (`tests/test_gateb_owner.py:112-116, 192-194`), but no test sets them. A wrong `--expect-sha256` and an untrusted (group-writable) source directory are also untested now. | Restore the removed tests `test_setup_digest_source_and_store_identity`, `test_setup_installs_the_verified_buffer_even_if_source_changes` and `test_owner_measures_ext4_feature_on_exact_generation` against rev 8 reasons. |
| F5 | **Major** | `tests/test_gateb_owner.py:834-843`; D4 r3 W02 | The W02 owner inventory is a single case: the switch is withdrawn after plan. D4 W02 allocates the owner side to B-0b ("B-0b owner") for wrong actor, altered State, lock reacquisition, policy change, forged or swapped proof, altered role, generation or incident, and missing receipt after planning. None is exercised at the owner. The report marks this "Partial", which is honest. However, the B-0b exit asks for plan, apply and observe tests "for every executable row", so the exit isn't met. | Add owner-side after-plan withdrawals using the existing `switch-off-after` hook pattern: a generic `mutate-after=<label>` fixture that changes policy inputs, the external ledger tail, the receipt, or the state file between plan and validate. Assert the model's reason and an unchanged snapshot. |
| F6 | Minor | `tests/test_gateb_owner.py:466, 488, 673`; `ops-draft/upms-luks.sh:1411-1412, 1473-1476` | **Non-discriminating reasons.** W40b, W40c and the (missing) content checks share the reason "setup-only mount or generation scope unverified". W40c does discriminate behaviourally. Probe P3 shows the same fixture without the supplied later generation tears down successfully (rc 0), so the refusal is caused by the later generation. It doesn't pin the dedicated guard, though. **M11** replaces the later-generation check at `:1412` with `if False`, and W40c still passes because another `setup_roots_only` branch also refuses that state. Separately, the W04g post-cut `self.invoke("open", installed=True, status=1)` passes `reason=""`, which always matches. Probe P2 shows each cut actually yields a specific named hold, so the oracle is available but unasserted. | Give each precheck a distinct reason (or trace label) and assert it, so W40c fails if `:1412` is removed. In W04g, assert the per-cut reasons that P2 lists. |
| F7 | Minor | `tests/test_gateb_owner.py:368-400, 402-423` | G02 requires "With the outer switch open …". Neither the G02 catalog nor the G03 installed-boot test writes `gate-b-enable`. The asserted "B-0d" and "deferred" reasons do come from the inner gate (`run_locked`, `:296-300`), so the result is discriminating today. A refactor that checks the switch first would still pass with the switch closed for the gated rows. | Run both loops with `gate-b-enable` = `enabled\n`. |
| F8 | Minor | `tests/test_gateb_owner.py:337-348`; report row "Pinned loader and W01" | Report over-claim: "Installed entry exercised below". No test mismatches a pinned module and then runs the installed `open`. The W01 refusal is shown only at `setup`. | Add the installed-entry variant, or drop the claim. |
| F9 | Minor | report rows W04f/W04k/W24 | R14 credit wording. The W04f active-publication cuts (`:748-770`), the W04k disposition cuts (`:920-976`, where a harness monkeypatches `disposition_proof`) and W24a/b (supplied S witnesses) run real owner publishers on **supplied** precursors. The report's "Pass" column reads as publisher credit. Under R14 these earn classifier or refusal credit only, and D4 W04 says "real publisher credit only". | Mark these cells "classifier (supplied precursor)" in the report's table. |
| F10 | Minor | `tests/test_gateb_host.py:582-597`; owner tests | W03b is incomplete. Interior generation body missing beneath a surviving serial isn't tested on either side, and serials file missing isn't tested at the owner. Host and owner both use count equality, so the newest-missing case shares the code path. | Delete one interior `ret` row at the host reader and at owner `status`, and delete `serials.tsv` at owner `status`. |
| F11 | Minor | old `test_owner_operation_waits_for_shared_lifecycle_lock`, `test_policy_reports_items…` | Lost lower-risk properties. The owner CLI's blocking wait on a held shared lock is now covered only by the helper's non-blocking exclusion plus the shim's per-command `LOCK_EX\|LOCK_NB` probe (`:34-42`). Policy failure at the boot `open` entry, and the "no swap path in stderr" log-hygiene check, are gone. Resumed never-enrolled teardown (`state["teardown"]` set, `:1473-1480`, and `:388-389` "later-boot teardown") is untested. | Restore the CLI wait test and one `open`-entry policy failure with the no-path-leak assertion. Add a teardown kill at `teardown-remove-verify` followed by a rerun (positive), and a later-boot resumed teardown (hold). |
| F12 | Note | `ops-draft/upms-luks.sh:1557`, `tests/test_gateb_owner.py:214, 941` | The stub-root safety guard requires the parent to be exactly `/tmp`. In this reviewer's sandbox, `/tmp` is read-only (only `$TMPDIR` is writable), so all 30 `Owner` tests error in `setUp` when run unchanged. This is not a defect of the subject. It means the owner suite can't run under a sandboxed TMPDIR, and my green owner results come from a copy with only that parent path rewritten (see "Runs"). | Optional: accept the parent from an explicit, validated fixture environment variable, or document the `/tmp` requirement. |

Question routed to D3 (not a SERIOUS CHALLENGE): D3 r3's "Resumed teardown" row says "No fallback withdrawal, … or removal regardless of previous prefix". Rev 8 deliberately continues a **never-enrolled** teardown whose intent is durable (`upms-luks.sh:1473-1480`, `:388-389`). The row appears to mean enrolled teardown only, given its "Genuine enrolled history held until §B9.4". D3 should say so explicitly, so that the B-0b resume test in F11 has an unambiguous oracle.

## Mutation evidence (reviewer variants, not subject artifacts)

Each mutant is a one-line edit to a scratch copy of `ops-draft/upms-luks.sh`. Each was run against `tests.test_gateb_owner` and `tests.test_gateb_host` (82 tests). **All 15 survived**, and every run reported "Ran 82 tests … OK".

| Mutant | Guard removed (line) | Old test that would have killed it |
|---|---|---|
| M1 | teardown requires no restore event (1463) | `test_teardown_needs_current_unbound_authority_and_no_restore` |
| M2 | teardown requires no request files (1474) | same |
| M3 | teardown content equality (1437-1438) | `test_never_enrolled_teardown_checks_contents_even_with_clean_manifest` |
| M4 | fresh setup refuses existing key/backing/serials (361-362) | (rev 8 replacement of `test_existing_instance_key_and_identity_survive_setup`) |
| M5 | backing-first exclusion (781) | `test_backing_first_creation_excludes_an_unadmitted_file`, setup kill matrix |
| M6 | metadata_csum measurement (964) | `test_owner_measures_ext4_feature_on_exact_generation` |
| M7 | feature-measurement UUID (961-962) | same |
| M8 | teardown same boot (1464) | (rev 8 guard) |
| M9 | backing store identity (734) | `test_setup_digest_source_and_store_identity` |
| M10 | backing inode identity (744) | same |
| M11 | later-generation teardown refusal (1412) | W40c is meant to |
| M12 | teardown refuses tainted generation (1475) | (rev 8 guard) |
| M13 | teardown boot-unit identity (1468-1469) | (rev 8 guard) |
| M14 | install verified buffer, not source (1512) | `test_setup_installs_the_verified_buffer_even_if_source_changes` |
| M15 | existing instance key custody (813-817) | `test_existing_instance_key_and_identity_survive_setup` |

## Reviewer probes (diagnostics on the path-rewritten copy; not subject tests)

These probes measure what the removed kill-and-resume tests used to measure. They show the behaviour is mostly fail-closed and key-safe, which is why F2 and F3 are test-coverage findings rather than implementation defects.

- **P1, setup: kill at the first occurrence of every trace label (321 labels), then rerun `setup`.** 184 runs resume to completion (`status` current, or absent in the five ready-adjacent cuts noted below). 137 hold, by reason:
  - 66: `held: manifest differs from the durable owner prefix` (private state renamed ahead of the manifest)
  - 32: `unpublished_mapping_unverified`
  - 15: `held: … history missing beneath serial`
  - 12: `held: unadmitted backing after allocation intent: <name>` (kill at `backing-created-*` before the identity is saved)
  - 5: `held: earlier backing, key or serial custody`
  - 6: a raw `[Errno 2] No such file or directory: 'manifest.tsv'` (kill after `setup-state` is saved, before the first manifest)

  Where a key existed at the kill, its bytes were unchanged after the rerun in **all 321** cases. Every `instance-key*`, `instance-header` and `install-*` cut resumes to a current state.
- **P2, restore cuts (the W04g list), then installed `open`.** Every cut except `restore-withdraw-before-unlink` yields a named hold: `readiness is unavailable` → `history missing beneath serial` → `manifest differs …` → `owner_restore_pending_provenance`, in publisher order. The W04g test could assert these (F6).
- **P3, the W40c fixture without the later generation.** Teardown succeeds (rc 0). This is the control for F6.
- **P4, boot (installed `open` after reboot): kill at each of 232 labels, then rerun `open`.** 100 runs resume to current. 132 hold:
  - 84: `manifest differs from the durable owner prefix`
  - 24: `unpublished_mapping_unverified`
  - 15: `history missing beneath serial`
  - 5: `readiness is unavailable`
  - 4: `earlier_boot_mapping_present_or_ambiguous`

### Implementation observations from the probes (routed, not test findings)

- **O1 (D3/D4 liveness question).** A kill between any owner private-state rename and its manifest publication leaves a hold that nothing in rev 8 repairs: 66 setup cuts and 84 boot cuts. The hold persists across reboot, because `check_public` runs at every entry (`upms-luks.sh:391, 393-402`), and teardown is held too. Revision 7 republished the lagging projection from the locked state (removed test 15). Holding is permitted ("every unsafe/uncertain prefix keeps fence"). However, the owner's own exact private record isn't an *uncertain* prefix, and no recovery path is specified for L1 or L4 hosts. D3/D4 should decide whether this is the intended terminal hold. I don't raise it as a SERIOUS CHALLENGE, because it fails closed.
- **O2.** A kill at `mapped-instance` or `mounted-instance` during a **current-boot** reopen is reported as `earlier_boot_mapping_present_or_ambiguous`. The instance has no current-boot open intent, so the producer can't attribute the mapping. It fails closed, but the reason misnames the boot. The implementation should confirm whether the instance reopen needs a current-boot intent record.
- **O3.** Six setup cuts surface an unclassified `OSError` text instead of a `held:` reason. The run still fails closed.
- **O4.** After a kill at `ready-before-file-sync`, `ready-after-file-sync` or the late `boot-settled-manifest-*` cuts, a rerun `setup` exits **0 with readiness absent**, while installed `open` holds `readiness is unavailable` for the rest of the boot. This bears on Sol's open W04j serious challenge: readiness can't be republished in the same boot after these cuts, and setup's exit status doesn't say so.


## Capability transfer for the 22 removed `OwnerTool` methods

"Rev 8 status" says whether revision 8 still implements the property. "Now tested by" names the new test, if any.

| # | Removed method | Rev 8 status | Now tested by | Transfer |
|---|---|---|---|---|
| 1 | `test_setup_kill_and_resume_at_every_checkpoint` | Implemented: resumable setup with allocation intent, key and header steps | W04i cuts (7 publishers, verify, setup only), W04j ready cuts, `W04i_W03b` serial cut. No resume, no non-publisher points | **Lost** (F2, F3) |
| 2 | `test_boot_kill_and_resume_at_every_checkpoint` | Implemented (installed `open` after reboot) | None kill boot. W32b uses seeded states. `W04f_W10a` does one clean reboot and open | **Lost** (F3). Instance survival across boot isn't asserted |
| 3 | `test_request_kill_and_retry_at_every_checkpoint` | `rekey` is GATED (B-0d) | G02 catalog: refused before prefix | Retired with the feature. Refusal transferred |
| 4 | `test_repeated_recovery_kills_and_reboot_during_boot` | Open-intent kills implemented; rekey gated | W32b 2×4 matrix (supplied interrupted open) | Partial. Classifier credit only, as D4 W32b allocates. Repeated genuine kills lost (Minor) |
| 5 | `test_wrong_generation_request_and_restore_refuse` | Request parts gated; restore implemented | G02 (close/destroy/rekey), W09a, W04g | Transferred, except the post-cut hold reason (F6) |
| 6 | `test_existing_instance_key_and_identity_survive_setup` | Replaced by "refuse fresh setup over existing custody" (`:361-362`) | None | **Lost** (F2, M4, M15) |
| 7 | `test_owner_operation_waits_for_shared_lifecycle_lock` | Implemented (blocking acquire) | Lock `test_W02_G02_…` (non-blocking exclusion), shim LOCK_EX probe | Partial (F11) |
| 8 | `test_policy_reports_items_then_projects_only_witnessed_taint` | Implemented | W23a (per item, at setup), W24a/b, `W04h_W24a` | Mostly transferred. Boot-entry report and no-path-leak lost (F11) |
| 9 | `test_setup_digest_source_and_store_identity` | Implemented | None. W01 covers module digests, not the source digest | **Lost** (F4, M9, M10) |
| 10 | `test_setup_installs_the_verified_buffer_even_if_source_changes` | Implemented; shim trigger still present | None | **Lost** (F4, M14) |
| 11 | `test_teardown_needs_current_unbound_authority_and_no_restore` | Authority file replaced by §B7.5 prechecks; restore/request/boot guards implemented | W40a positive only (partial removal assertions) | **Lost** (F1, M1, M2, M8) |
| 12 | `test_never_enrolled_teardown_refuses_bound_or_nonmatching_evidence` | Enrollment row → "B-0d: enrolled"; bound or unknown rows → manifest mismatch | `W04f_W10a` (teardown refuses "enrolled"). Bound and unknown rows at teardown: none. Teardown kill/resume: none | Partial (F1, F11) |
| 13 | `test_owner_measures_ext4_feature_on_exact_generation` | Implemented; shim triggers present | None | **Lost** (F4, M6, M7) |
| 14 | `test_never_enrolled_teardown_checks_contents_even_with_clean_manifest` | Implemented (`:1427-1456`) | `R13_W40` covers wrong-root copy names only | **Lost** for general content (F1, M3) |
| 15 | `test_teardown_republishes_lagging_projection_from_locked_state` | Teardown intent and projection implemented | None | Lost (Minor, F11) |
| 16 | `test_teardown_reports_absent_manifest_without_deletion` | Now "held: owner history missing" (`:358-360`) | None | Lost (Minor) |
| 17 | `test_teardown_skips_uninstalled_unit` | Implemented (`:1466, 1495-1501`) | None | Lost (Minor) |
| 18 | `test_teardown_holds_after_unverifiable_mount_intent` | Implemented | W40b (unmounted current generation) | Transferred (reason generic, F6) |
| 19 | `test_teardown_removes_unit_published_before_installed_flag` | Implemented (`teardown_unit`) | None | Lost (Minor) |
| 20 | `test_owner_account_required_and_used_by_boot_unit` | Implemented; stub bypasses getent (`:197-198`) | Installed-entry tests parse `ExecStart` and need `--owner-user`. Missing-argument refusal, invalid name and `TimeoutStartSec` aren't asserted | Partial (Minor). The real getent path has no fixture |
| 21 | `test_backing_first_creation_excludes_an_unadmitted_file` | Implemented (`:781, 793`) | None | **Lost** (F2, M5) |
| 22 | `test_stub_records_replay_through_strict_reader_and_model` | Owner now plans, validates and observes through the pinned model; strict reader used by `self.read()` | `W04i_W04j_W32b` (plan<validate<observe order), all `self.read()` parses | Partial. Explicit manifest⇄model state correspondence lost (Minor); rekey/close half retired (gated) |

## Exit and D4 r3 coverage

Credit uses the D4 and R14 terms. "Supplied" means classifier or refusal credit.

| Exit item or D4 cell | Claimed test | Oracle real? | Credit earned | Verdict |
|---|---|---|---|---|
| Model/helper missing or mismatched refuses | `test_W01_G02_…:337` | Yes: reason, no commands, no state | Owner `setup` entry | Met at setup. Installed-entry claim over-stated (F8) |
| Plan/apply/observe for every executable row | `W04i_W04j_W32b:350` | Order asserted for setup's five operations only | Setup | Partial. Other rows run positively, but order isn't asserted (Minor) |
| Refusal for every refused row (G02/W12/E35) | `G02_W12_E35:368` | Yes: per-row reason and unchanged snapshot (incl. ready) | Refusal | Met, with switch-closed caveat (F7) |
| §B7.4 2×4 matrix (W32b/W39a/G03d) | `W32b_W39a…:524` | Yes: model reasons, UUID retention, gen 2 after absence, readiness last | Producer seam with supplied states | Met (as D4 allocates) |
| Interrupted close (usable, unmounted-mapped, absent); precedence (W31b/W32a/G03b) | `W31b_W32a_G03b:563`, `G03…:402` | Yes: reason, snapshot and command log unchanged | Supplied refusal | Met. Retry precedence trivially via GATED |
| Readiness last | `:350, :524` | Yes (trace order, last label) | Real | Met |
| No readiness withdrawal precedes a gate refusal | `:368, :402` | Yes (snapshot includes `ready`) | Real | Met |
| W04f pending/active | `:676, :748`, host `:570` | Pending: yes (status reasons). Active: partly | Pending: publisher. Active: supplied precursor (F9) | Met (pending); classifier (active) |
| W04g restore | `:653` | Partly: open refuses, reason not asserted | Publisher | Partial (F6) |
| W04h policy | `:705, :772, :845`, host `:599` | Mostly vacuous (F3); `:845` real for one cut | Supplied S witness | **Not met** (F3) |
| W04i setup/boot reservation, intent, current | `:730`, `:803` | Vacuous except `:803` | Setup only | **Not met** (F3); boot not cut |
| W04j ready last, tri-state | `:810, :822`, host `:582` | Yes | Publisher | Met (Sol's open serious-challenge on the parent-sync visibility question stands) |
| W04k disposition | `:920` (cuts), `SuppliedOwnerClassifier:1000` | Cuts vacuous (ready untouched); final row exact | Supplied proof → classifier | Classifier only (F3, F9) |
| W04o / P09 | `:981`, G02 catalog | Model-only scope and digest refusals; owner refuses `authorize-reregister` | Classifier | Met as allocated |
| W03b | owner `:438, :803`, host `:582` | Yes for restore body, newest generation (via cut) and host serial missing | Owner and host | Partial (F10) |
| W09a | `:425` | Yes: event, withdraw order, backing inode and bytes, model hold reason | Producer | Met. Restart persistence not shown (D4 says after E for composed) |
| W09b | `:438` | Yes (two reasons) | Supplied ledger-ahead; real serial-under-body | Met |
| W10a / G01 | `:491, :834`, lock `:91` | Yes | Classifier (supplied enrolled row) | Met as allocated |
| W23a | `:633` | Yes: per-item reason, no commands | Producer | Met for listed items. Dumpability and limits only implicit (shim asserts RLIMIT_CORE) |
| W24a / W24b | `:588, :612` | Yes: reasons, receipts, guard, trace order | Supplied S witness | Met as classifier |
| W34a | `:905` | Yes | Refusal | Met |
| W40a | `:454` | Positive only. Key, unit, installed binary and serials removal aren't asserted | Real | Partial (F1) |
| W40b | `:462` | Generic reason | Real | Met, weakly (F6) |
| W40c | `:470` | Behaviourally yes (P3 control tears down). The dedicated guard isn't pinned (M11 survives) | Supplied | Met as classifier, with weak guard attribution (F6) |
| RB02 | `:862`, `SuppliedOwnerClassifier:1000` | Yes, both directions | Supplied | Met as classifier |
| P10 | W24, W34a, RB02 | As above | Per consumer | Met where wired |
| G04 | W09a, W24, W32b, W40a/b | As above | As above | Partial (W40 via F1) |
| E35 setup first effect (D3 r3) | none | — | — | **Not met** (F2, F4) |
| E35 teardown "only after full §B7.5 proof" (D3 r3) | none negative | — | — | **Not met** (F1) |

## Runs

- Load before the first run was 3.90 (32 cores). During the mutant and probe phase it peaked at about 10.8 from my own nice-19 runs. Memory was tight: about 4 GB available.
- **Unchanged tree, as instructed** (`PYTHONPATH=src nice -n 19 ../env/bin/python -m tests tests.test_gateb_lock tests.test_gateb_host tests.test_gateb_owner`): 88 tests, 58 passed and **30 errors in 0.568 s**. Every error is `Owner.setUp`, with `OSError: [Errno 30] Read-only file system: '/tmp/upms-luks-test-…'`. That comes from the sandbox: only `$TMPDIR` (`/tmp/claude-1000`) is writable, and the script hard-requires `/tmp` as the stub root's parent (F12).
- **Variant run (reviewer copy)**: an archive of `a68eb9d` `src tests ops-draft` with three edits only, changing `Path("/tmp")` and `dir="/tmp"` to the sandbox TMPDIR (`upms-luks.sh:1557`, `test_gateb_owner.py:214, 941`). Result: **88 tests OK in 187.5 s**, compared with Sol's 88 in 235.4 s.
- `tests.test_gateb_protocol` and the full suite were not run, as instructed. No PostgreSQL cluster was started. There were no `/tmp/upmspg*` before or after. No `upms-luks-test-*` directory remains under TMPDIR after the runs.
- Isolation: in `--stub` mode every owner path is `root`-relative (`:222-233`), and commands resolve only to `root/shims/<program>` with a fixed `PATH` (`:244-247`). `getent` runs only outside stub (`:197-199`). Non-stub requires euid 0 (`:1562`), and the stub requires a non-root user and a private `/tmp/upms-luks-test-*` root (`:1555-1559`). The shims call no external programs. Host and lock tests use temp `HostPaths` and fixture lock roots. The only real-path reads are `/proc/self/fd/*` for the process's own descriptors and `/usr/bin/python3` as the interpreter. **No test touches the real `/etc`, `/run` or `/dev`, or calls real `cryptsetup`, `losetup`, `mount` or `systemctl`.**

## Determinism and kill-cut fidelity

- Kill cuts are genuine and land at the named label. `Tool.point` (`upms-luks.sh:260-279`) SIGKILLs the owner process itself when the label matches. `invoke` asserts return code `-SIGKILL` and that the trigger file was consumed (`test_gateb_owner.py:267-270`), so a misspelt or unreached label fails the test. Labels come from `atomic`'s `before-file-sync` / `after-file-sync` / `after-rename` / `after-parent-sync` (`:150-161`) and from the unlink publisher (`:423-427`), matching D4's cut list. Sync faults are raised at the same labels, so they model "the sync reported an error". They don't model an error returned by the `fsync` call itself.
- The cuts kill the process, not the machine: page cache survives. Sol's envelope says so.
- There are no sleeps and no blocking lock waits in the new tests. Lock tests use `blocking=False`, which is deterministic. The removed wait test used a 0.3 s timeout. The only time-dependence left is the 45 s `subprocess` timeout per owner invocation, which is ample: about 2 s each at this load.
- `self.setUp()` is re-entered inside loops (`:528, :643, :739, :813, :828`). Each call creates a fresh `/tmp` root that is cleaned at test end, which is safe. The W32b and W04i loops hold up to 42 roots per test.
- The owner runs under the system `/usr/bin/python3`, not the project venv, so the pinned model executes on whatever system Python is installed. This matters for reproducibility notes, not for correctness.

## Answers

- **Material findings**: F1–F5 (Major) and F6–F11 (Minor), above. Also the D3 clarification question and the probe observations O1–O4, which are routed rather than counted as test findings; O1 (unrepaired state-ahead-of-manifest hold) is the most material. The findings come from my own reading, the 15 surviving mutants and the probes in the probe section. I launched no agents.
- **Realized results and gate evidence**: yes. I ran and reviewed fixture test results that are candidate gate evidence for B-0b. Null envelope: I examined the three test modules in full, the removed `OwnerTool` class at `4b1e4bc`, the owner script's stub, kill, publisher, setup, teardown and install paths, the D4 r3 rows that allocate work to B-0b, the D3 r3 E35 rows and the candidate 14 B-0b row. I did **not** examine: `tests/test_gateb_protocol.py` or the model (not run), `src/upms/gateb_lock.py` and `src/upms/gateb_host.py` beyond the functions the tests call, `src/upms/daemon.py`'s lock delegation, D1 r3 row by row, the R13 interface document, or the shell syntax and `git diff --check` that Sol reported. I did not judge implementation correctness except where a probe or mutant exposed it.
- **Files**: besides this report, I briefly wrote a run log to `.dev/logs/` and removed it. All variant trees, mutants and probes lived in session scratch space and were deleted. The work tree at `a68eb9d` is unmodified (`git status` clean).
- **More than one variant**: yes. 1 unchanged-tree run (sandbox-blocked), 1 path-rewritten variant run of all three modules, 15 single-line mutants run against the owner and host modules, and 4 reviewer probes (P1–P4) on the path-rewritten copy. All mutants and probes are reviewer diagnostics in scratch space, not subject changes. I did no model selection or held-out comparison.
