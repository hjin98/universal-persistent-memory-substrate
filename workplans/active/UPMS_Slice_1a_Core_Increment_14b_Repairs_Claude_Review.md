# UPMS Slice 1a-core Increment 14b Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude, Opus 5.5 (Anthropic family). This is the independent review: the repairs were written by GPT-6.2 Sol (OpenAI).
- **Harness:** Claude Code subagent, run read-only. I did not write, create, rename or delete any file. I ran no tests and no PostgreSQL. I used only file reads, grep, `sha256sum` and `git log/diff`.
- **Date:** 23 November 2026 by the harness clock. The request is dated 24 November.
- **Subject:** `.dev/wt14b` at `ac3de17`, which follows `af868ab`, with a clean status. I reviewed `git diff af868ab ac3de17`. This round I also read Astra's first-round review, as permitted.

## 2. Files and hashes checked

Every hash in the request's table matched (`sha256sum -c`, all OK).
- The request itself: `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b_Repairs.md` `e7b35d87374305705c1176cb56d5715d3f8e1d85e16472352f9e4ea00d4395ca` (matches the brief).

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` | `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Claude_Review.md` | `4b30940479be84f7412d372f4d5ebf0d0efe02338c50daaebf8822314b364308` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` | `052bdb2f86489caa4a9ef357bedfc415481b7277c55a10cbae974d2a891cbf00` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s14br1/brief.md` | `319f9dda0dc5959a4fe76119e39a00e5a1ed46633b14aa62e5dfbae768540c67` |
| `.dev/runs/s14br1/report.md` | `c9f540d4c3eb53a3c1c09b92210b16396ac8fc00b840d3079510ca2286ba7c44` |
| `.dev/wt14b/src/upms/README.md` | `ece38a346926e80a449a7492427deeebdbba4cf832ffe052dfa8191175d72f2c` |
| `.dev/wt14b/src/upms/archive_ops.py` | `2271f3cda750864b081ff706e94b4862ad2c7de4e7c862557d190d3837c382b5` |
| `.dev/wt14b/src/upms/backup.py` | `32f6162fe8997b21b7a3e636301393ce44ba328e197f6febbff3daa7345e5b1a` |
| `.dev/wt14b/src/upms/cli.py` | `5aa27864c1878707cd4ba47aa79fcf63ffa61bb196b040d92587f537eb4f1bdc` |
| `.dev/wt14b/src/upms/daemon.py` | `ff19cfb62e07d029c9163ff4e393faaa32fa5bf8e770865063d679d0c64e8361` |
| `.dev/wt14b/src/upms/deletion.py` | `eeb455c7a5758cae955331c812916a6255df87478a5352af975b4ac088137a63` |
| `.dev/wt14b/src/upms/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `.dev/wt14b/src/upms/overview.py` | `cf139daf679d0311821897613a96667e4f5822c0c7ad72520267bc5ee2a95448` |
| `.dev/wt14b/src/upms/reconcile.py` | `36232702167a8a173a4205617a4d5c4bf28adf62663e6be83344e3088ee7a15a` |
| `.dev/wt14b/tests/README.md` | `ca87f37d0e5f2d90cb51bcc34ba39d1ac8133e9bc4309eeeffab5bfd5ad6a408` |
| `.dev/wt14b/tests/review_mutants.py` | `656677509892fe9f7c4dfc3969ef57676940d590f519ad35b1546c3e8685197d` |
| `.dev/wt14b/tests/test_archive_ops.py` | `8c423caf79973d6bb954636e8b5a7093a9900e26831c4aecc4d51b8c580c6837` |
| `.dev/wt14b/tests/test_overview.py` | `a56ef8b7bc04bf005a3541c3307ac780a59d92aad066467875549d827c345796` |
| `.dev/wt14b/src/upms/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` |
| `.dev/wt14b/src/upms/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` |
| `.dev/wt14b/src/upms/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` |
| `.dev/wt14b/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` |
| `.dev/wt14b/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` |
| `.dev/wt14b/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` |

Mismatches: none.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.**
- **SC-I14AR-C01 is still open with the owner.** The literal behavior is kept, `erasure_claimed: false` remains, and I-150 now names the four companion copy-accounting sites.
- **SC-I12C-01, SC-I14A-A01 and SC-I13A-A01:** untouched.

## 4. Disposition of the first-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-1** (Claude, blocking): reconcile re-authentication and attribution | **Closed** | See the F-1 notes below the table. |
| **F-I14B-A01** (Astra): supervision on the committer's connection | **Closed** | See the A01 notes below the table. |
| **F-I14B-A02 / F-2:** L0 warning without a configuration | **Closed** | The `overview.py:384` gate is removed; the protection projection alone decides. `FreshArchiveOverview.test_BK7_never_configured_…` pages through continuations and checks each page against the release ledger and the L0 bound. `c14b_unconfigured_L0_warning_hidden` (`review_mutants.py:2718`) restores the exact gate against that test. The `assemble` change `lines[:0] = …` keeps the checkpoint first in `get_context`. Before 14b nothing preceded the checkpoint in `lines`, so this restores the prior order rather than changing it. I-147 is corrected. |
| **F-3:** attest-copy on a copy UPMS holds | **Closed for its stated scope** (but see N-1) | `staged`, `verified` and `current` archive copies are refused `forbidden{managed_copy}` (`deletion.py:850-852`). The deletion-level override no longer applies to archives (`deletion.py:623`), and `destroy_retired` no longer subtracts attested archive copies (`keys.py:496-497`). The inventory is now the single authority, so deletion status and the protection statement agree. Test and mutant are present. |
| **F-4:** localization of SC-I14AR-C01 | **Closed as a reading** | I-150 names `keys._archive_copies_holding`, `inventory_copies`, `destroy_retired` and `deletion._copies`'s `copy_until`. This also answers Astra §2. |
| **F-5:** shutdown timeout over-recorded | **Closed** | See the F-5 notes below the table. |
| **F-6:** restore-wide holds | **Closed as a limit** | I-154 states the tenant-wide over-conservative hold and owes filtering by unit creation. No behavior changed, as decided. |
| **F-7:** test and robustness gaps | **Closed** | See the F-7 notes below the table. |

**F-1 notes:**
- **Re-authentication.** `op_backup_reconcile` now calls `_backup_reauthenticate` (`daemon.py:377`), which also refuses non-CLI peers and session-bound connections (`daemon.py:396-397`). `op_deletion_attest` re-authenticates `attest_copy` and strips the credential and reason before the logged operation (`daemon.py:773-775`), so neither reaches the log or the idempotency digest.
- **CLI.** It prompts with `getpass` and requires a tty and `--reason` for both reconcile forms and for attest-copy (`cli.py:213-216, 228, 401`).
- **Attribution.** The named-set, scan, closing and `--none` entries are recorded under `owner` (`reconcile.py:303, 323, 333`). `Attestations.authorize` now requires the owner for `reconcile` (`reconcile.py:156`). Residual and policy-expiry entries stay with the recovery service, which is appropriate because they are derived records.
- **Replay.** It applies decided entries without re-authorization. `test_BK5_replayed_…` checks the owner's idempotency bindings after restore.
- **Tests and mutants.** Negative cases cover no credential, the wrong credential, a missing reason and an MCP peer, each with no attestation committed. Positive cases check the principal. Three mutants are aimed at these claims.
- **Not covered:** `attest_no_outside_copies` remains without re-authentication, since the brief did not require it (§12.6, outside §§14.4–14.6). I note it, and it does not block.

**A01 notes:**
- **Own connection.** `Writer._conn` now returns a fresh read-only REPEATABLE READ connection (`backup.py:1075-1079`).
- **Audit.** I re-ran the audit myself: all 14 callers in `archive_ops.py`, `backup.py` and `reconcile.py` use it as a scoped `with` block. Each scope closes before its result drives writes or remote I/O, and reconcile re-reads after its records (`reconcile.py:324`).
- **What remains.** `set_config` and `KitOffer.activate` (`backup.py:742, 774`) still read through `committer._connection()`. They are library helpers outside supervision, and the daemon's config path uses `read_snapshot`.
- **Maintenance loop.** It catches `Exception` and logs only the class (`daemon.py:1288`).
- **Two-thread test.** It pauses a real committer transaction after the provisional insert, observes three ticks, and checks the provisional target is never seen and the loop survives a `RuntimeError`.
- **Mutant.** `c14b_archive_reads_committer_transaction` restores the shared connection.

**F-5 notes:**
- The run's identity, time, name and due targets are fixed under `record_lock` before the build (`backup.py:1522-1526`).
- `_record_timeout` waits for an in-flight record, then marks only targets with no copy, or with a copy whose `attempt` is still null, as `failed`/`shutdown_timeout`, keeping `may_exist` (`archive_ops.py:299-321`).
- `Cancelled` is checked inside the lock before each record (`backup.py:1093-1096`).
- The test publishes one target and stalls the other under the same identity.

**F-7 notes:**
- **T168 no-serve assertion.** After rollback, `expand` is refused and E1 evaluation through the surviving published segment returns only the survivor, with a positive control. `c14b_deleted_postings_serve_after_rollback` removes the product's tombstone filter, so it now targets a product claim.
- **Backoff.** It is added for `disk_reserve` and `restore_unresolved`: one minute, with the reason and UTC retry time in `backup status`, tested on the fixture clock.
- **Mutants.** The boundary and collision mutants are renamed to what they show.
- **Stuck `unreachable` state.** Recorded as limit I-155.

Readings I-145 (attestation-only exit for untracked copies), I-149 (365 days as a proposed D4 §22 default) and I-27 are updated honestly.

**Regression questions from request §4.2:**
- **Torn or stale reads.** Each block reads one committed snapshot. Separate blocks within a run can see different committed states, as the earlier autocommit reads also could. Mutations still re-check preconditions in the committer under the writer lock, so no trigger is misled by uncommitted state.
- **Backoff suppressing a due archive.** It delays automatic attempts by at most one minute, and only after a refusal that recorded nothing and would recur. Manual `backup run` and the shutdown archive are unaffected, and policy expiry still runs on each tick. I found no case where it suppresses an archive that could have run.
- **Re-authentication and replay or restore.** No credential enters the log, and replay and start-up resolution do not consult it.

## 5. New findings

### N-1: Low-Medium, nonblocking. The F-3 repair removes the only exit for `failed` copies that may still exist

**Location:** `deletion.py:850-852` refuses every archive state outside `unreachable`, `provider_held` and `attested_destroyed` as `copy_not_attestable`. Together with the removed deletion-level override (`deletion.py:623`) and the removed `- attested` subtraction (`keys.py:496-497`), this means a copy in `failed` with `may_exist=true` has no exit. Two paths produce such a copy:
- `ownership_unproven`, from `backup.py:1160-1162`; by I-22 these are "never deleted automatically";
- an interrupted cleanup on a target that never becomes reachable again.

`TRANSITIONS` has no `failed → attested_destroyed` or `failed → unreachable`.

**Counterexample:**
1. Archive A is cut after X is created.
2. Its publication meets a claimed name whose header is not A's, so cleanup records A as `failed`, `may_exist`, `ownership_unproven`.
3. Delete X to `purged_live`.
4. The owner inspects the name, removes it by hand, and runs `upms deletion attest-copy D A --reason …`.
5. The command is refused `forbidden{copy_not_attestable}`.

The deletion then stays `purged_live` permanently. `destroy_retired` is held by A's cut through `_archive_copies_holding` for every key version whose interval covers it. Before `ac3de17`, the deletion-level attestation was the exit.

**Effect:** this fails toward less change: safe and truthful, but not live. It needs a damaged header or a foreign writer in the exclusive folder, so it is rare.

**Bounded repair:**
- Admit `attest_copy` for archive copies in `failed` with `may_exist`.
- Add `failed → attested_destroyed`, and extend the inventory `UPDATE` at `deletion.py:868-871` to that state.
- Add a test with an `ownership_unproven` copy, and a mutant.

Alternatively, state it as a limit beside I-22 and I-146 (D-147). It may wait for the next touch of this code, but should be fixed before BK-2 and BK-5 close at increment 16.

### N-2: Note (no repair required)

`set_config` and `KitOffer.activate` still read `current_config` on `committer._connection()` (`backup.py:742, 774`). They are not supervision paths, the committer re-checks `expected_revision`, and the daemon does not use them. I record them only to complete the A01 audit.

## Decision

**PASS for increment 14b within its stated scope.** It is conditional on three things still outstanding: the full suite and the Unix run at `ac3de17`, and every one of the 40 `c14b_` mutants being killed by its intended test. I ran none of these.

**What I checked:** every hash; the full diff `af868ab..ac3de17`; each repair against its cause in D4 §§4.4, 14.1, 14.5 and 12.6 and in core 6.29 §12.7; the `_conn()` caller audit; the backoff, shutdown and re-authentication regression questions; the new tests and the mutant definitions against their claims; and the updated readings I-27 and I-145 to I-155.

**Not blocking:** N-1 is a liveness-only regression in a rare corner, with a one-step repair, and I state it as a limit under D-147. If the owner prefers a strict bar on repair-introduced regressions, N-1 is the single item to fix first.

## Closing answers

- **Material findings:** N-1 (Low-Medium, nonblocking) and the N-2 note. Every first-round finding is closed, or recorded as a limit as decided. I launched no tools beyond read-only inspection, and no agents.
- **Realized results:** I produced and ran none. I reviewed reported results only: the 338-test module run at `ac3de17` as stated in the request, and Sol's offline checks (anchor preflight, 6 offline mutant kills). I prepared no gate evidence.
  - **Null envelope, examined:** the repair diff, the tests and mutant definitions, the authority text above, and Astra's first-round review.
  - **Null envelope, not examined:** any execution or mutant outcome; the still-running full and Unix suites; real SIGTERM, provider-stall and remote behavior; pilot-scale P-9 and T168; the context modules beyond the call paths named.
- **Variants:** I evaluated none. The 40 mutants were read, not run.
- **D1/D2 tensions:** no consequential judgment relied on D1 1.22 or D2 1.11. My judgments rest on D4 0.51, core 6.29 and evidence 1.53, so I did not search for D1 or D2 tensions. None found within the documents I reached.
