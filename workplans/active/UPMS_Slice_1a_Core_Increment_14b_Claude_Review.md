# UPMS Slice 1a-core Increment 14b Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude, Opus 5.5 (Anthropic family). This is the independent review: the implementation was written by GPT-6.2 Sol (OpenAI).
- **Harness:** Claude Code subagent, run read-only. I did not write, create, rename or delete any file. I ran no tests and no PostgreSQL. I used only file reads, grep, `sha256sum` and `git log/show/diff`.
- **Date:** 23 November 2026 by the harness clock. The request is dated 24 November.
- **Independence:** `UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` is present in `workplans/active/`. I deliberately did not read it, so that this review is not anchored on Astra's.

## 2. Files and hashes checked

Every hash in the request's table matched (`sha256sum -c`, all OK). The worktree `.dev/wt14b` is at `af868abfabd5c578a1d6b15b36d167d9aedd429b` with a clean status.
- `3e62049..af868ab` touches only `tests/test_archive_ops.py`, `tests/test_backup.py` and `tests/test_committer.py`, so product code is unchanged after the build, as reported.
- The request itself: `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` (matches the brief).

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `.dev/runs/s14b/brief.md` | `bb492bf97eb3d1aede6635953969201bcf095159b98b0a8d3f51f31ce1ede12b` |
| `.dev/runs/s14b/report.md` | `e327eac1f79fd540bb1917b5ab012a9e2c0480c91bc643f0fb48cf072e06314c` |
| `.dev/runs/s14bf1/brief.md` | `eca22a03e200457fd00baedc96b1f54b7f28338962ffc55798254e83ea21c190` |
| `.dev/runs/s14bf1/report.md` | `33d3c75e4d2fe9b50f13b2b369f2e9b0051830a42b28c21e333a3a65c9a9b218` |
| `.dev/wt14b/src/upms/README.md` | `bf86ec95cd48949cd9a4787f970ed2049c0756acfff00e5ccfb132e2efeb3cee` |
| `.dev/wt14b/src/upms/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` |
| `.dev/wt14b/src/upms/archive_ops.py` | `c78a0a603819666d5e0bfb089cc306ea8a7b01ab3195d5ca27c71c1760266456` |
| `.dev/wt14b/src/upms/backup.py` | `7dca3328fee4c4e69db003d4b367f73231a9e2951140e828f12219580ebdbe83` |
| `.dev/wt14b/src/upms/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` |
| `.dev/wt14b/src/upms/cli.py` | `0a6b767b30af5e50efbecabf989308955390ed36dc41577e95280a15fea44b94` |
| `.dev/wt14b/src/upms/daemon.py` | `f9fbb7df599c627fd07d0052ca9e345a5275ed5faa0a8b2a8b68098b28e3be84` |
| `.dev/wt14b/src/upms/deletion.py` | `3bba9b3754add489b518a22efb826a2c5afc2f8d928010a1766c6a359091c4a6` |
| `.dev/wt14b/src/upms/keys.py` | `4143541073ed6a16ab464d8110c2be0d9cd400fb35a52a2435074ca040d04b2c` |
| `.dev/wt14b/src/upms/overview.py` | `d571cba551673d60559d64e89db81a18ebe04ce50ded6466cdd0aae31f3ad9b4` |
| `.dev/wt14b/src/upms/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` |
| `.dev/wt14b/src/upms/reconcile.py` | `67b3f8ac489e3a58909826a583a9595e842c8f271333043ab65f8e45f77d0992` |
| `.dev/wt14b/tests/README.md` | `347b2771bb059b0dd874e175e1d41dff9c56727c9709ba8c1244182b6f2271d0` |
| `.dev/wt14b/tests/review_mutants.py` | `0885bbbf8e2b221368b13e4547997daf86400a72878ef4f72ad6c4a81554cfe2` |
| `.dev/wt14b/tests/test_archive_ops.py` | `ef8b96b58ab6cabebe90d643c443dfe92622253a7d74445c880666c87d8469f6` |
| `.dev/wt14b/tests/test_backup.py` | `d501b4a910619dbf0b4a9351d9bd9ef2406ca9f7b79e910c55856c5f1fc96e2d` |
| `.dev/wt14b/tests/test_committer.py` | `e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7` |
| `.dev/wt14b/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` |
| `.dev/wt14b/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` |
| `.dev/wt14b/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `.dev/wt14b/src/upms/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` |
| `.dev/wt14b/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` |

Mismatches: none.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.**
- **SC-I14AR-C01 is still open and correctly preserved.** Under literal §15, every post-purge archive carries the `destroy_pending` wrapped form, so destruction and `managed_complete` cannot be reached while archiving continues.
  - The implementation keeps the safe literal behavior, sets `erasure_claimed: false`, and lists every post-purge archive as a copy (`deletion._copies` `copy_until`).
  - The T84 test shows the new single-copy archive held as `may_exist`.
  - See F-4 for how far the decision point is localized.
- **SC-I12C-01, SC-I14A-A01 and SC-I13A-A01:** untouched by 14b.

## 4. Findings

### F-1: Medium-High (blocking). Reconcile's owner attestations skip re-authenticated direct entry and are attributed to the service

**What the authority requires:**
- D4 §4.4: "Backup and restore administration (§§14.4 to 14.6) uses the owner's re-authenticated direct entry" (R-25: credential re-authentication and a stated reason, valid for the one command; agent sessions never qualify; F-D442-07).
- `upms backup reconcile` (§14.5) is that administration. `--none` is "the owner's attestation that no target was used", and `--targets` is the owner's statement of "every target used since the archive".
- §14.1 requires each `attestation` entry to carry its attesting principal.

**Location:**
- `src/upms/cli.py:212-224`: `reconcile` is sent non-interactively, with no credential and no reason. The client authenticates from the 0600 credential file (`cli.py:128-130`). By contrast, the config commands require a tty and `getpass` (`cli.py:227-229`).
- `src/upms/daemon.py:373-383`: `op_backup_reconcile` uses `_backup_owner` (identity only, `daemon.py:338`), not `_backup_reauthenticate` (`daemon.py:392`).
- `src/upms/reconcile.py:300, 320, 328, 329`: the named-set, scan and closing `reconcile` entries are logged under `writer.principal`, the recovery service principal, not the owner who named the set.

**Counterexample:**
1. Take a restored instance with an open unresolved-copy entry R.
2. Any process of the owner's OS account without a terminal (for example an agent runtime's shell tool) runs `upms backup reconcile R --none`.
3. The command commits `reconcile_none`, and R becomes `attested_none`.
4. `copy_state` no longer blocks on R, and the `reconcile.holds_keys` hold on `destroy_retired` lifts.
5. Deletions of pre-restore content can then move toward `managed_complete`/`complete`, and key versions can be destroyed, on an attestation no re-authenticated owner made.

The expected result is `forbidden{reauthentication_required}`, as BK-8's negative control gives for configuration.

The same unauthenticated path also carries 14b's new unknown-retention residual exit through `attest_copy` (`deletion.py:845-853`, §14.5 "leaves only on the owner's attestation"). That command is the 14a deletion command, so I note it rather than base the decision on it.

**Bounded repair:**
- Route `backup_reconcile` (both forms) through `_backup_reauthenticate` with a reason, and have the CLI prompt like the other admin commands.
- Record the owner as the attesting principal of `reconcile_none` and of the named-set and closing `reconcile` entries (for example the owner's identity in the replayable state, or the owner as the logged principal).
- Add a BK-8-style negative test (no credential, wrong credential, MCP session) and a `c14b_` mutant.

If the owner instead rules that reconcile is not "administration" in §4.4's sense, this becomes a reading to record and route to D4 (D-147). It is not disclosed anywhere today. I-27 still says re-authentication "belongs to the command line, which is not built", which 14b has now partly built.

### F-2: Medium. A reading narrows §14.5: the L0 backup warning is suppressed in mode `none` without a configuration revision

**Location:** `src/upms/overview.py:384`, the gate `backup.current_config(scan, tenant) is not None`; reading I-147.

**Counterexample:**
1. On a fresh `upms init` instance, `init` records no `backup_config`.
2. `backup.protection` returns mode `none` with warning `no_verified_off_machine_copy` and a non-null `l0_line`, which `upms status` shows.
3. `get_overview` at L0 carries no `Backup:` line.

D4 §14.5 says "While a warning holds, L0 carries one line", and core T178 case 1 and BK-6 (configuration "none") warn exactly here. BK-6 is not one of 14b's listed cases, and I-147 discloses the narrowing, so I scope this rather than block on it.

**Repair:** drop the configuration gate (adjusting fixtures that assume an L0 without that line), or route the reading to D4.

### F-3: Low-Medium (pre-existing since 14a; touched by 14b). `attest-copy` on a copy UPMS itself records as `current` splits deletion status from the inventory

**Location:**
- `deletion.py:845-853` accepts `attest_copy` for any listed copy except `provider_held` with a stated due time.
- `deletion.py:862-868` (14b) moves the inventory row to `attested_destroyed` only from `unreachable` or unknown-retention `provider_held`.
- `deletion._copies` (`identity in attested`) and `keys.destroy_retired` (`- attested`) still treat the attested copy as gone.

**Counterexample:**
1. A local single target holds current archive C, cut after X was created.
2. Delete X to `purged_live`, with no later archive yet.
3. The owner runs `attest_copy C`.
4. Deletion status shows C as `attested_destroyed`, the deletion can reach `managed_complete`, and X's data key can become `destroyed`.
5. Meanwhile `backup.protection` and the inventory still list C as `current`, a restorable archive holding X's payload.

Core 6.29 §12.7 gives a current single or dated copy its exit by verified replacement or removal, and attestation only for unreachable copies (or unknown retention). The 14a repairs review noted this as an owner's false attestation.

**Repair:** refuse `attest_copy` for inventory copies in `staged`/`verified`/`current`, or transition the inventory row with the attestation so both surfaces agree.

### F-4: Low. SC-I14AR-C01's decision point is only partly localized

`archive._dump_canonical_snapshot` (`archive.py:336-340`) localizes the dump. But both of Owner Questions 11's options also require changing the consumers that infer which cuts hold a pending wrapped form:
- `keys._archive_copies_holding`, `inventory_copies` and `destroy_retired`, whose upper bound is `destroyed_position`;
- `deletion._copies`, with `copy_until = None` while any key is pending.

Under option (a) these would otherwise go on holding destruction for post-pending archives. I-150's claim is therefore true of the dump policy, not of the whole rule.

**Repair:** name these companion sites in I-150.

### F-5: Low. A shutdown timeout records failure on every target, including targets whose final archive succeeded

**Location:** `archive_ops.py:278-286`. `_record_timeout` calls `_failed_attempt(cfg["targets"], ...)` with a fresh identity.

**Counterexample:** target A publishes `current` inside the window while target B stalls past 120 s. A's "last attempt" then shows `failed: shutdown_timeout` after its success.

**Repair:** record the timeout only for targets without a terminal outcome in this attempt.

### F-6: Low (over-conservative, not unsafe). Residuals and unresolved-copy entries are not scoped to content that existed before the restore

**Location:** `deletion._copies` appends every residual (`reconcile.provider_entries`), and `reconcile.holds_keys` holds all key destruction tenant-wide.

**Effect:**
- With the pilot provider's retention `unknown` (profile §3.5), one unattested residual keeps every later deletion, including of content created after the restore, at `purged_live`.
- It also blocks every retired derived or scope key's destruction.
- An attestation needs some deletion to attach to.

Core 6.29 blocks only "for content that existed before the restore".

**Repair:** a scoping reading now; filter by unit creation versus the restore later.

### F-7: Low. Further test and robustness gaps

- **P-9/T168 test:** `test_P9_T168_development_real_segment_and_interrupted_rewrite` does not assert T168's "no crash serves deleted content" after the injected `purge.mid_rewrite` crash. It asserts only that the original segment is still published. `c14b_rewrite_interruption_ignored` kills on the failpoint's existence, not on a product claim.
- **Boundary mutants:** `c14b_known_copy_never_expires` and `c14b_residual_exit_after_deadline` change `<=` to `<`, a boundary shift. Their names overstate what they show.
- **Retry storm:** when the scheduled trigger meets a failure that records nothing (`disk_reserve`, `restore_unresolved`), `scheduled` stays true. `tick` then retries every 15 s, with remote preflight listings and a new `upms-backup` child each time.
- **Stuck `unreachable` state:** a copy marked `unreachable` by a transient reconcile-scan failure (`reconcile.py:319`, `mark_unreachable` with an empty set) never returns to `current`. The protection statement therefore stays degraded until the next archive.

All are bounded and none affects safety.

### What I checked and found conformant

- **Reconcile mechanics:**
  - The named set and an `interrupted` scan are written log-first before the target is contacted.
  - Closing requires a recorded `listed` scan for every named target and every required target (`known_targets`), plus the expected residual count.
  - Every named remote target gets a `provider_held` residual even with an empty listing.
  - Untracked listed names stay possible copies with closure `unknown`.
  - Replay comes from typed `attestation` entries.
  - Restore-unresolved reconcile entries block archive runs.
- **Exits:**
  - A stated retention binds at removal (inventory) or at reconciliation close (residual). Expiry requires `due <= now`, re-checked under preconditions, and is shown with the "not verified" notice.
  - Unknown retention exits only by attestation, and a stated retention refuses attestation.
  - `provider_held` copies never count as exited (`exit_basis` is moved to `target_removal_basis`).
- **Standing line:** it is shown until `complete`.
- **Triggers:**
  - Schedule: a local daily slot against the latest durable attempt; a missed slot fires once.
  - Deletion trigger: single-copy targets only, until a cut covers the latest purge, with a 10-minute due time in status.
  - Orderly shutdown: SIGTERM keeps the listener during a bounded 120 s attempt, and SIGINT does not archive.
- **`upms-backup`:**
  - It is a separate child holding only its socket and the writer lock.
  - It receives a read-only descriptor of sealed bytes and target metadata, and returns only backend types from `config dump`.
  - Its configuration must sit in a mode-0700 directory outside the data directory.
  - It kills its group if the parent departs.
  - It refuses an occupied name.
- **Rotation:** it uses the existing fenced rewrap. O-5 digests are unchanged, since the index key is not rotated, and this is stated.
- **X8:** the result-record surface is present.
- **Exit criterion:** the deletion surfaces are enumerated with states (A is `not_enabled`; replica surfaces are left to increment 15).
- **Regression:** I traced the changes to `backup.py` (`_apply_policy` now waits for a current replacement, UTC rendering) and the 14a paths in `keys.py`, `deletion.py` and `purge.py` and found no regression.

## 5. Disposition of the new readings

| Reading | Disposition |
| --- | --- |
| I-145 Reconciliation custody | Accepted. Note that an untracked listed copy on a reachable target leaves only by attestation, not by removal (T177 says "listed and removed"). This is conservative; state it as a limit. |
| I-146 Provider exits | Accepted. `provider_held` rows written before 14b carry no `rotation_due` and fall back to attestation; negligible before deployment. |
| I-147 Triggers | Partly accepted. The L0 gate narrows D4 §14.5 (F-2). Timeout recording is over-broad (F-5). |
| I-148 Process and file custody | Accepted. |
| I-149 Rotation schedule | Accepted as a stated implementation choice, not an authority claim. It should be proposed as a D4 §22 initial default at the next D4 revision. I-27 is now stale (F-1). |
| I-150 SC-I14AR-C01 | Accepted for its safety and honesty: no erasure is claimed. The localization claim needs the companion sites named (F-4). |
| I-151 Result records | Accepted. |
| I-152 Timing evidence | Accepted as a development check with honestly stated gaps (pilot P-9, aggregate T168). See F-7 for the missing no-serve-after-crash assertion. |

## Decision

**NO-PASS for increment 14b within its stated scope.**

It rests on F-1's concrete counterexample: the §14.5 reconcile attestations (`--none`, and the owner's naming of targets) commit through non-interactive direct entry without re-authentication or a reason, and are partly logged under the service principal, contrary to D4 §4.4, R-25 and §14.1.

The repair is one bounded round: route `backup_reconcile` through `_backup_reauthenticate`, prompt in the CLI, attribute to the owner, and add a negative test and a mutant. F-2 and F-3 should be repaired or scoped in the same round. F-4 to F-7 can be recorded as limits.

Apart from F-1, the reconcile, provider-exit, trigger, separate-process, rotation, X8 and exit-criterion work is sound for its branches. Any later PASS stays conditional on the full suite, the Unix run, and every `c14b_` mutant being killed by its intended tests, none of which I ran.

## Closing answers

- **Material findings:** F-1 (blocking), F-2, F-3, and the lower findings F-4 to F-7, all as above. I launched no tools beyond read-only inspection, and no agents.
- **Realized results:** I produced and ran none. I reviewed reported results only: Sol's reports (offline checks, 5 of 31 mutants killed offline) and the reported 255-test PostgreSQL module run. I prepared no gate evidence.
  - **Null envelope, examined:** the subject diffs `0234f8f..af868ab`, the 14b tests and mutants, and the relevant D4, core, evidence and owner-question text.
  - **Null envelope, not examined:** any execution; mutant outcomes; live-provider behavior; real SIGTERM or SIGKILL trajectories; pilot-scale P-9 and T168; the unchanged context modules beyond the call paths named above; and Astra's 14b review, deliberately unread.
- **Variants:** I evaluated no analysis, pipeline, model or parameter variants. The only "variants" were the 31 mutants as written, which I read and did not run.
- **D1/D2 tensions:** no consequential judgment relied on D1 1.22 or D2 1.11. My judgments rest on D4 0.51, core 6.29 (D3), evidence 1.53, profile 0.60 and Owner Questions 11. I therefore did not search for recorded tensions against D1 or D2 and did not read them. None found within the documents I reached.
