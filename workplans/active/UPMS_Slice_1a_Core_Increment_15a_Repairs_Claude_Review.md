# UPMS Slice 1a-core Increment 15a Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5 (`claude-opus-5-5`). This review is independent of the author, GPT-6.2 Sol (OpenAI family).
- **Harness:** Claude Code, Agent SDK subagent, read-only.
- **Date:** 23 November 2026, the host's date. The request is dated 24 November.
- **Brief:** `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15a_Repairs.md`, SHA-256 `6f3eed8896777e147b1b70ff490170ac7642b01b877d71b02b65a4870bb2f02e` (verified).
- **What I did:** I wrote, created, renamed and deleted no files, and ran no tests, mutants, programs or PostgreSQL.
- **Subject:** `.dev/wt15` has a clean tree at `6a8e975`. Its history is `a1253ea`, then `a5b11ad`, then `6a8e975`. I read the full diff `a1253ea..6a8e975` and Astra's first-round review, which is now permitted.

## 2. Files and hashes checked

**All 34 rows of the request's §3 table match, with no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15a.md` | `8b40059ca8368bb6b46fe5b9b8e98a79de94ca82a8a8f76bbeef688193302a49` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Claude_Review.md` | `57a0d7512c3e38e864d53d651b3f341ba66aab0518d87d5f9c8e4b07473e8f71` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Astra_Review.md` | `f7297cf8acbf0e71ba71feefe9e98b62b6ebee57fd94fb63629a06029c17d683` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15ar1/brief.md` | `14ad2be1a0399468eaa8607eccf5b5ad555b9f2e17b0dddbc086e5cf51f28d9b` |
| `.dev/runs/s15ar1/report.md` | `b9c524e977fd765fb30f3fe91cea3af959c0101211ba0eeb3f2bb31dafa1eb2c` |
| `.dev/runs/s15ar1f/brief.md` | `1f78b93795959536e9c391037f101c3e1ecbad7c8f9802f01f8ccd914ca9bee6` |
| `.dev/runs/s15ar1f/report.md` | `8ce0975cc168ad651df69cb7208441bb9e182b9f2a6ea4640ad12c245d66f785` |
| `.dev/wt15/src/upms/README.md` | `fdb135743b9856fa7356fc1886b620698cf2ec502ea64aa25233546dcf5207d6` |
| `.dev/wt15/src/upms/archive.py` | `0671005c9d4f902e458bef93a8f91a2d6df37d26923b4ed471cd9664cd8e243e` |
| `.dev/wt15/src/upms/archive_ops.py` | `1b70aa15890047a79d2c9d3f6ce1aba235dddfe7f1fa01e9025427051870590f` |
| `.dev/wt15/src/upms/backup.py` | `7d9a1642943e7a5e48f79d57583a0968b10b9f39cf1b684fe51ee241c70df04c` |
| `.dev/wt15/src/upms/backup_worker.py` | `44575a7191bfeae98119dda0208e4b59196033164aaaec6c7e53d4ac3367acef` |
| `.dev/wt15/src/upms/daemon.py` | `764aa49ad691695e3cc101368a81850013401694cc27aed45c822d9cdaf6c14a` |
| `.dev/wt15/src/upms/delivery.py` | `c0ea085bd4be83ee27f7f3e418470c720590f9b0cc5ffd2a7a14dfdfe225fcb3` |
| `.dev/wt15/src/upms/disable_marker.py` | `ef4674d5eb17648210c1df0520e5903ac95d5aca2dc9dff15a566c8ec82be68f` |
| `.dev/wt15/src/upms/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` |
| `.dev/wt15/src/upms/reconcile.py` | `b0aaa1404f657231647b6df898d76a45718abec8b3bde25d291eecc93d5d40a4` |
| `.dev/wt15/src/upms/replica.py` | `7df7552390f196182375828ee36653bd8da08f3d8d7d6330b3bcefdda218770e` |
| `.dev/wt15/tests/README.md` | `5bacd7d157f0273dfabcf413775685de5b9ff6041382461e27dd3e164b749868` |
| `.dev/wt15/tests/review_mutants.py` | `17441dd28e81b5611fdbb042ef0a27ce8b6d99be9febac6cad862b725272a01a` |
| `.dev/wt15/tests/test_archive_ops.py` | `d558842240fae3a4928c5f397ebba82283e7f6d3c4fa6196ad911ac0842bec28` |
| `.dev/wt15/tests/test_replica.py` | `24b7024b78499f6a5a85714b4ac132ae9494ea5182fa5721b0ea49aecfbbdbf5` |
| `.dev/wt15/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |
| `.dev/wt15/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `.dev/wt15/src/upms/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` |
| `.dev/wt15/src/upms/cli.py` | `e0f29452c5fab6da4f6c08fbc0e07e6cc123dcc655716940db2d8366968fd764` |
| `.dev/wt15/tests/base.py` | `137ebbb9cc379dd49f236f07e2ce904244f79a346ed61b2519e3120bc1ab44a6` |
| `.dev/wt15/tests/pgcluster.py` | `8239d99157f922a3d8334942420cbcadaab7525d5c96585107d683a195a87e61` |

## 3. SERIOUS CHALLENGE

**I raise none.**

**SC-I15A-01: I agree with Claude's D-147 decision.**
- Keep failing closed on a missing or torn local tail.
- Record the case as a combined-fault availability limit, with the owner question on the §14.5 wording left open.
- Astra's "ambiguity" and my "limit" lead to the same behaviour: fail closed, and claim no completeness proof. The only remaining question is D4 wording, which is the owner's.

**The proposed wording does not match the implementation (finding N-2 below).**
- The recommended D4 0.52 sentence is: "the outage disable presupposes a complete, *reconciled* local log".
- The implementation, and the BK-6 restart test, accept a control-only disable when the local log is complete but **not** reconciled, because the copy is unreachable.

**F-15A-A02: I agree with Claude's decision.**
- The reachable escape needs a clean frame-boundary suffix loss, which means a volume rollback or media loss. That is outside the trusted-operator boundary of D4 §14.4 step 2.
- The README no longer claims a completeness proof.
- `test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict` shows the guard passing, the forked disable, the conflict on re-enable, the closed serve gate and the preserved off-site frames.
- As a limit, this is honest and adequately tested.

## 4. Disposition of first-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-1** (markers versus exclusivity) | **Closed** | See (a) below. |
| **F-15A-A01** (uncertain switch commit) | **Closed at its cause,** with one bounded residual (N-1) | See (b) below. |
| **F-15A-A03** (marker poisoning) | **Closed** | See (c) below. |
| **F-2** (bound but disabled start-up) | **Closed** | `daemon.py` sets `startup_replay = True` whenever a replica is bound. `CopyUnavailable` and `KmsUnavailable` are swallowed only while `replica.active`. `startup_replay` is cleared only at the end of a successful `Instance.retry_replica`, after payload recovery and key destructions. Test `test_RL1_disabled_replica_binding_propagates_startup_kms_failure`; mutant `c15a_r1_disabled_startup_ignores_kms_failure`. |
| **F-3** (effective mode) | **Closed** | `effective_mode` is configuration-derived, as D4 §14.5 defines it. `replica_synchronized`, `would_lose` and the warnings carry the effective protection. The manifest records both at the cut and `check_manifest` checks they are consistent. Older manifests without `protection` still validate. The manifest's `replica_synchronized` is always `False`, which is conservative and correct for 15a; 15b must supply the real value. Tests and mutant `c15a_r1_mode_depends_on_synchronization`. |
| **F-4** (fail-closed start untested) | **Closed** | `test_RL1h_j_unreachable_copy_refuses_start_after_torn_or_missing_local_tail` covers a torn frame, an empty file, and a clean cut below the recorded canonical position, and asserts that nothing serves. Mutant `c15a_r1_accept_missing_or_torn_log`. |
| **SC-I15A-01** | **Dispositioned as a limit, owner question open** | See §3 and N-2. |
| **F-15A-A02** | **Dispositioned as a limit; readings corrected and tested** | See §3. Mutant `c15a_r1_serve_after_position_conflict`. |
| **L-1 to L-5** | **Closed (recorded)** | In I-156 to I-158. |
| **L-6** | **Closed (moved)** | On the 15b list in both READMEs. |

**(a) F-1, markers and target exclusivity.**
- `Writer._preflight` accepts `disable_marker.name_matches(n, self.instance)`. The match is anchored on the escaped instance and also covers the `.partial` staging name.
- `reconcile.scan` counts only archive names as untracked.
- Cleanup deletes only inventory-claimed archive names (`backup.py` around line 1152), and discovery filters by `archive.NAME`, so no listing-based judgement treats a marker as foreign or as a copy.
- **Tests:** the preflight logic test, which includes the adjacent-instance case `fixture-10` and the invalid position 0; a local plus F-REMOTE archive round trip across two rotations, with the markers kept; and the restored-inventory scan.
- **Mutants:** two.
- **Reading:** I-160 reconciles profile §3.5 and D-171 with D4 §14.5.

**(b) F-15A-A01, the uncertain switch commit.**
- `_switch_replica` sets `configuration_pending` before the `local_only` commit. A `finally` then calls `_reconcile_replica_configuration`, which aligns `active`, the KMS binding and the log attachment with the latest committed configuration.
- While `configuration_pending` holds, `Core.transaction` refuses every non-local commit. If the reconciling read itself fails, the state stays closed until `run()` or the background retry, which reconciles unconditionally each second, succeeds.
- Stored switch results (`_stored`, and `_resolve` when a row exists) reconcile before returning.
- A committed switch whose decision is missing is resolved from its row, because `_switch_replica` returns `None` when a stored row exists.
- An older switch cannot be replayed over a newer one: stored retries take the latest configuration, and undecided stale switches fail their precondition and become void.
- Both directions are tested with the daemon kept alive, through same-identity retry, background resolution, subsequent commits, and an old receipt after a newer switch. Mutant `c15a_r1_uncertain_switch_keeps_old_runtime`.

**(c) F-15A-A03, marker publication.**
- `_put_marker` stages to `<marker>.partial` and verifies it. On the local path it then `fsync`s, and moves the staged file to the final name without overwriting.
- It recovers only artifacts that are a strict prefix of this attempt's bytes, and keeps any other occupant.
- I traced crashes after the staged put, after the deletion of a partial final, and after the local hard-link move. Each retry converges.
- Both the local and remote-worker paths are tested. Mutant `c15a_r1_marker_published_in_place`.

## 5. New findings

### N-1 (Low; record as a limit): the post-error reconciling read can race a commit that becomes visible late

- **Location:** `.dev/wt15/src/upms/logged.py`, the `finally: self._reconcile_replica_configuration(conn)` in `_switch_replica`, together with `replica.py` `Core.transaction`.
- **Counterexample:**
  1. The owner sends an enable E.
  2. The committer's socket breaks while the backend is still flushing the COMMIT. The client sees `OperationalError` before the commit is visible to other sessions.
  3. The immediate read in `finally`, on the separate `run()` connection, sees the old disabled configuration and clears `configuration_pending`.
  4. The commit then becomes visible.
  5. Until the next unconditional reconcile in the background `retry_replica` (at most about 1 s, unless blocked behind the operation lock), non-logged commits are acknowledged with local durability while the configuration says the replica is enabled.
- **Bounds:** E itself is not acknowledged, and no surface claims `replica` protection. The reverse direction, a late disable, fails closed.
- **Bounded repair, either:**
  - record this as a limit in I-158; or
  - capture `pg_current_xact_id()` in the switch transaction, and on an uncertain COMMIT keep `configuration_pending` until `pg_xact_status` reports `committed` or `aborted`.

### N-2 (Low, documentary): the owner-question wording contradicts the implemented control-only disable

- **Location:** `src/upms/README.md`, the SC-I15A-01 paragraph ("The outage disable presupposes a complete, reconciled local log"), and Claude's recommended D4 0.52 sentence in `.dev/runs/s15ar1/brief.md`.
- **Counterexample:** `test_BK6_disable_overtakes_pending_work_and_signed_marker_survives_restart` restarts with the copy unreachable, so the local log is complete but unreconciled, and completes the disable. The wording as written would forbid that.
- **Bounded repair:** say "a complete local log (no missing or torn tail); reconciliation with the copy is not required when the writer's own log is intact". The alternative, requiring reconciliation and removing the control-only disable, is the owner's choice, not an implementation repair.

### N-3 (Low): a detected log conflict surfaces as an untyped connection drop and a misleading status

- **Locations:**
  - `logged.py` `_operation_lock` raises `rl.PositionConflict`.
  - `daemon.py` `Connection.handle` catches only `UpmsError`, so `_serve_socket` (around line 1445) logs the exception and closes the connection.
  - `replica.py` `Core.status` reports `resynchronizing` for a conflicted log, because it does not check `log_conflicted`.
- **Counterexample:** after the A02 trajectory, the owner's `upms backup enable-replica` or `disable-replica` gets a closed connection. `upms status` then says `resynchronizing`, although no automatic resynchronization will ever happen. Fail-closed is preserved.
- **Bounded repair:**
  - map the conflict to a structured error, for example `recovery_log_unavailable{reason: log_conflict}`;
  - show `log_conflict` in `replica_core`;
  - list the manual recovery procedure as owed.

### Other questions in the request (§4)

- **Pilot regression.** Every new replica path is gated on `replica is not None`. With no replica bound, `_operation_lock` reduces to the old lock.
- **Manifest in archive mode.** The manifest change runs on every archive. Its row names match `_would_lose`. It relies on the reported Unix runs of `test_archive_ops` and `test_backup`; the TCP full suite at `6a8e975` is still owed.
- **Staging-name collisions.** `<marker>.upmsmark.partial` cannot match `archive.NAME`, because the archive form needs `-<ts>-<id8>.upmsarc`. An archive name cannot match the marker `NAME`, because that needs the `.upmsmark` suffix.
- **Fixture `6a8e975`.** It is sound and hides no 15a defect. The mismatch is the pre-existing, open and routed F-I7-01: a mixed-tenant database dump against single-tenant payloads. The profile binds one tenant, and the test now asserts there is exactly one.
- **Mutants.** The 8 `c15a_r1_` mutants are aimed at their claims. The re-anchored `u5_01` and `c14b_scan_skips_new_copies` still mutate their original logic.
- **Mutation gap.** No mutant removes the `configuration_pending` refusal in `Core.transaction`, which is the fail-closed guard when the reconciling read fails. A mutant there would strengthen A01's evidence. This is optional.

## Decision

**PASS for increment 15a within its stated scope, conditional on:**
1. the TCP full suite at `6a8e975` completing green; and
2. all 27 `c15a_` mutants being killed by their intended tests.

**What I checked:**
- each repair at its cause, in source;
- the lost-reply, interrupted-publication and frame-boundary trajectories, traced statically;
- the gating of every new path on a bound replica, for the pilot;
- the manifest validation contract;
- the marker namespace against archive names;
- the 8 new and 2 re-anchored mutants against their tests;
- the fixture change against F-I7-01.

N-1 to N-3 are Low. They are limits or documentary repairs that do not block under D-147. They should be recorded, or fixed in the next increment.

## Closing questions

- **Material findings.** Three new Low findings (N-1 to N-3). All first-round findings are closed or dispositioned as limits. SC-I15A-01 and A02 are honest and tested as limits, with a wording correction (N-2). I launched no tools that run programs and no agents.
- **Realized results and null envelope.**
  - I produced and ran nothing, and prepared no gate evidence. I reviewed the reported results (255 Unix tests OK at `6a8e975`; 9 mutants killed offline) only as claims; I did not reproduce them.
  - **Examined:** the full diff `a1253ea..6a8e975`; the relevant unchanged code (`Connection.handle`, `_serve_socket`, cleanup, discovery and listings in `backup.py`); both round-one reviews; the briefs and reports.
  - **Not examined:** real crash and visibility timing in PostgreSQL; rclone provider behaviour beyond the local backend; run logs; mutant outputs; the TCP full-suite result.
- **More than one variant.** No. I evaluated no analysis, pipeline, model or parameter variants.
- **D1/D2 tensions.** No judgment here relies on accepted D1 or D2 authority; all rest on D4 0.51, core 6.29 and profile 0.60. I ran no new D1/D2 search this round. In round one, I searched D4 0.51 and `history/SEMANTIC_EVOLUTION.md` for torn-tail and disable-during-outage tensions and found none. Astra's record lists inherited D1/D2 tensions that do not bear on this replica review.
