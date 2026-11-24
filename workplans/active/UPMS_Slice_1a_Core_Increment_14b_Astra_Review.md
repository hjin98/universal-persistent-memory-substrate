# UPMS Slice 1a-core Increment 14b Review (Astra)

**Reviewer:** OpenAI family, Codex, GPT-6-based. “Astra” identifies the requested review role; the exact backend model identifier is not independently attested here.  
**Harness:** Codex read-only shell and Python hashing; no subagents.  
**Date:** 23 November 2026, America/Chicago; 24 November UTC.  
**Protocol:** SSDP 7.2.1, explicitly bound by workplan candidate 4. Software-design implementation-review procedure applied.

**Decision: NO-PASS for increment 14b within its stated scope.** Two concrete D4 defects support this decision: concurrent scheduler reads can observe a transaction that subsequently rolls back and terminate the maintenance thread; fresh instances omit the required L0 protection warning.

This is **same-family supplementary review**, not the outside-family review required for Sol’s implementation. No files were created, changed, renamed or deleted. No tests, mutants, database operations or product programs were run.

## 1. Candidate and checked hashes

The worktree was clean at:

`af868abfabd5c578a1d6b15b36d167d9aedd429b`

I inspected the changes from `0234f8f`, including the subsequent test repairs. All **33 supplied hashes matched**.

Prefixes below are exact path abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt14b/src/upms/`
- `T/` = `.dev/wt14b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `.dev/runs/s14b/brief.md` | `bb492bf97eb3d1aede6635953969201bcf095159b98b0a8d3f51f31ce1ede12b` |
| `.dev/runs/s14b/report.md` | `e327eac1f79fd540bb1917b5ab012a9e2c0480c91bc643f0fb48cf072e06314c` |
| `.dev/runs/s14bf1/brief.md` | `eca22a03e200457fd00baedc96b1f54b7f28338962ffc55798254e83ea21c190` |
| `.dev/runs/s14bf1/report.md` | `33d3c75e4d2fe9b50f13b2b369f2e9b0051830a42b28c21e333a3a65c9a9b218` |
| `S/README.md` | `bf86ec95cd48949cd9a4787f970ed2049c0756acfff00e5ccfb132e2efeb3cee` |
| `S/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` |
| `S/archive_ops.py` | `c78a0a603819666d5e0bfb089cc306ea8a7b01ab3195d5ca27c71c1760266456` |
| `S/backup.py` | `7dca3328fee4c4e69db003d4b367f73231a9e2951140e828f12219580ebdbe83` |
| `S/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` |
| `S/cli.py` | `0a6b767b30af5e50efbecabf989308955390ed36dc41577e95280a15fea44b94` |
| `S/daemon.py` | `f9fbb7df599c627fd07d0052ca9e345a5275ed5faa0a8b2a8b68098b28e3be84` |
| `S/deletion.py` | `3bba9b3754add489b518a22efb826a2c5afc2f8d928010a1766c6a359091c4a6` |
| `S/keys.py` | `4143541073ed6a16ab464d8110c2be0d9cd400fb35a52a2435074ca040d04b2c` |
| `S/overview.py` | `d571cba551673d60559d64e89db81a18ebe04ce50ded6466cdd0aae31f3ad9b4` |
| `S/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` |
| `S/reconcile.py` | `67b3f8ac489e3a58909826a583a9595e842c8f271333043ab65f8e45f77d0992` |
| `T/README.md` | `347b2771bb059b0dd874e175e1d41dff9c56727c9709ba8c1244182b6f2271d0` |
| `T/review_mutants.py` | `0885bbbf8e2b221368b13e4547997daf86400a72878ef4f72ad6c4a81554cfe2` |
| `T/test_archive_ops.py` | `ef8b96b58ab6cabebe90d643c443dfe92622253a7d74445c880666c87d8469f6` |
| `T/test_backup.py` | `d501b4a910619dbf0b4a9351d9bd9ef2406ca9f7b79e910c55856c5f1fc96e2d` |
| `T/test_committer.py` | `e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7` |
| `S/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` |
| `S/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` |
| `S/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `S/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` |
| `S/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` |

Additional authority, evidence and runtime-source hashes checked:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `.dev/env/lib/python3.12/site-packages/psycopg/transaction.py` | `a01fab7d0008bacc04748e728a12149364de1213fdecff7cf0d2d2c73ffcb558` |
| `.dev/env/lib/python3.12/site-packages/psycopg/connection.py` | `0095cbe8262b43645f54611b817226ecab68a24252a1d38afbdfdc6d72573ab4` |
| `.dev/logs/wt14b_mod2.log` | `ddfddf703e36c436e5aad6869203a2f29436807ad240cec118a80109b7cbb724` |

Hash verification establishes identity, not correctness or complete semantic coverage.

## 2. SERIOUS CHALLENGE

**SC-I14AR-C01 remains open at its existing D4 owner. No new upstream Serious Challenge is established.**

The counterexample remains: purge leaves a wrapped key `destroy_pending`; a subsequent archive includes that wrapped form; single-copy replacement retains a successor archive containing it. Continued archiving can therefore prevent destruction indefinitely.

The candidate preserves this conservative behavior and explicitly sets `erasure_claimed=False`. I found no new bypass of that pending ruling in the inspected paths.

**Localization limit:** `archive._dump_canonical_snapshot`, at `archive.py:336`, localizes the dump policy. It does **not** make the complete proposed resolution a one-function repair. If later dumps omit pending wraps, `keys.destroy_retired` still tests archive cuts through the destruction boundary, and deletion accounting likewise includes subsequent archives. Those copy predicates must be reconciled with any owner-approved omission policy. Changing the dump alone would leave false holds and continued non-completion.

SC-I12C-01, SC-I14A-A01 and SC-I13A-A01 remain outside this review’s disposition authority.

## 3. Findings

### F-I14B-A01 — High, D4 blocker: background archive reads share the live transaction connection

**Locations:**

- `archive_ops.py:153–165`, particularly `writer._conn()` at line 163.
- `archive_ops.py:30–45`, configuration read and unconditional unpack.
- `backup.py:1074–1075`, returning `committer._connection()`.
- `committer.py:269–272` and `490–530`, the shared connection and transaction.
- `daemon.py:1275–1282`, the maintenance loop’s exception handling.

**Requirement:** Automatic archives must follow committed configuration and continue providing D4 §14.5’s scheduled operations and provider-expiry processing.

`Writer._conn()` returns the same connection on which the committer performs canonical transactions. The scheduler holds its archive `busy` lock, but does not hold `_commit_lock`. Consequently, its reads can execute inside another thread’s still-open transaction and see that transaction’s provisional writes. The installed psycopg transaction implementation does not hold its connection lock across the entire transaction body.

**Concrete counterexample, derived statically:**

1. An owner configuration transaction adds a previously unused target B. `BackupConfig._write` inserts the revision at `backup.py:531–537`.
2. Before that transaction completes, the maintenance thread enters `trigger_status` through the shared connection. Its `current_config` read sees B.
3. The configuration transaction fails and rolls back—for example, result sealing encounters KMS unavailability after the configuration insert.
4. The scheduler continues to the lookup at `archive_ops.py:42–45`. No committed configuration row contains B, so `fetchone()` returns `None`.
5. Unpacking it raises `TypeError`. `_maintenance` does not catch that exception, and its thread terminates.

Scheduled archives, post-purge archive processing and automatic provider-policy expiry then stop until the maintenance thread is restarted. This does not require a foreign target writer or an incorrect owner attestation.

**Bounded repair:** Give archive supervision and its configuration/inventory reads their own properly scoped connection and committed snapshot. Audit the new callers of `Writer._conn()` for the same transaction-sharing assumption. Preserve the committer as the mutation owner; merely catching `TypeError` would conceal the underlying defect.

Add a controlled two-thread regression that pauses after the configuration insert, permits the scheduler’s read, then rolls back the configuration. Assert that provisional targets are never observed and that maintenance continues afterward.

**Evidence limit:** This interleaving was not executed. It follows from the inspected connection ownership, transaction and exception paths.

### F-I14B-A02 — Medium, D4 blocker: an unconfigured instance omits the required L0 warning

**Locations:** `overview.py:384–388`; `test_archive_ops.py:423–440`; reading I-147 at `src/upms/README.md:411`.

**Requirement:** Core 6.29 §12.7 requires the session-start warning when no replica and no verified off-machine archive exist. D4 §14.5 requires the corresponding budgeted L0 line while that warning holds.

**Concrete counterexample:**

1. Initialize an instance and use it without ever enabling backups.
2. There is no `backup_config` revision.
3. `backup.protection` correctly computes `no_verified_off_machine_copy` and its L0 warning.
4. `get_overview` suppresses that warning because line 384 additionally requires `backup.current_config(...) is not None`.

The default unprotected instance therefore lacks the required orientation warning. The new test always calls `configure` first, so it misses this branch.

**Bounded repair:** Remove the configuration-existence prerequisite and let the protection projection determine whether a warning exists. Extend the paginated L0 test to the never-configured state, checking the warning and budget accounting. Correct I-147’s restriction to warnings “after an archive configuration has been recorded.”

## 4. Readings I-145 onward

These are technical dispositions, not owner ratification.

| Reading | Disposition |
| --- | --- |
| **I-145 — Reconciliation custody** | Retain the conservative semantics. Named scans are recorded before contact; failed scans remain open; untracked names and source archives remain possible copies. The operational read path needs F-I14B-A01’s connection repair. |
| **I-146 — Provider exits** | Conforming in the inspected paths. Known-copy deadlines bind at removal; residual deadlines bind at reconciliation closure. Unknown retention requires owner attestation. Directory removal alone does not discharge provider custody. No live-provider behavior was verified. |
| **I-147 — Triggers** | **Revise.** F-I14B-A01 defeats maintenance continuity; F-I14B-A02 defeats the warning restriction. The healthy-committer qualification for timeout recording is a disclosed limit, not proof of the full shutdown trajectory. |
| **I-148 — Process and file custody** | Retain within stated bounds. The child receives a private socket, writer lock and read-only descriptors for sealed files; configuration inspection returns filtered backend metadata. Actual signal, privacy-scan and stalled-provider coverage remains open. |
| **I-149 — Scope-wrapper rotation** | Retain as a stated implementation default. The 365-day interval is identified as implementer-chosen. Scope-wrapper rotation preserves index-key bytes/version, so this operation does not require registry-digest recomputation. Future index-key rotation remains a separate obligation. |
| **I-150 — Pending-key archive policy** | Retain the current conservative behavior and open challenge. Narrow the localization claim as explained in §2: dump selection is localized; the eventual liveness repair also affects copy accounting. |
| **I-151 — Result records** | Retain within the documented legacy-dependency limit. The new X8 test checks protected-result removal and surviving receipt identity/outcome. This does not close the inherited legacy-results limitation. |
| **I-152 — Timing evidence** | Accept as an honest development-evidence limitation. It does not establish P-9 sizing or aggregate T168 under D-128. Increment 14’s full timing exit criterion remains open. |

## 5. Evidence, tests and claim limits

I inspected the new tests and all 31 `c14b_` mutation definitions and their named test mappings. Their assertions provide useful bounded evidence, but an intended-test kill must not be read more broadly than its oracle:

- The shutdown tests establish callback ordering, invocation of the timeout-recording helper, and preservation of the archive-pin budget. They do **not** establish durable timeout recording and completed shutdown under a real stalled transfer with concurrent commits.
- `c14b_transfer_overwrite` removes an explicit collision refusal while retaining rclone’s `--ignore-existing`. Its kill demonstrates refusal behavior, not an observed overwrite.
- `c14b_rewrite_interruption_ignored` checks that the interruption hook is exercised. It does not independently establish process-crash recovery or pilot-scale rewrite timing.
- `c14b_known_copy_never_expires` changes `<=` to `<`; its kill establishes the exact deadline boundary, not permanent failure to expire.
- Neither reported mutant coverage nor the new L0 test covers the two counterexamples above.

`tests/README.md` explicitly leaves the assembled BK-5(f) historical-closure/failed-removal trajectory and real BK-7 signal/stall/privacy trajectories open. Those are coverage limits, not newly demonstrated product failures. Under workplan §4.1, no complete case closes here.

The inspected module log records **255 tests, OK, in 376.654 seconds**. I did not rerun it or independently reconstruct its launch provenance. At inspection, the full-suite and Unix log tails lacked terminal summaries. I did not verify completed results for all 31 new mutants or the stacked 421-mutant run.

P-9/T168’s new fixture uses real E1 segments, two deletions, interleaved ingestion and an injected transactional interruption. Its assertions compare elapsed and barrier-to-purge times with 24 hours. It does not exercise D-128’s population, sustained capture, lifecycle mix, burst size, rebuild concurrency or reserved-I/O envelope. The report states these gaps honestly; no pilot qualification follows.

## 6. Decision and reviewer disclosures

**NO-PASS for increment 14b at `af868abfabd5c578a1d6b15b36d167d9aedd429b`.**

F-I14B-A01 and F-I14B-A02 are concrete implementation counterexamples within the requested scope. Passing pending suites and mutants would not dispose of them without evidence exercising their trajectories.

**Material findings:** The two D4 blockers above, the bounded localization limit on I-150, and the stated evidence gaps. No new scientific or numerical finding is asserted.

**Realized results and null envelope:** I reviewed reported development results and the completed module-log summary; I produced hashes and static review conclusions. I ran no product tests or experiments. Examination covered changed archive/reconciliation/rotation/deletion paths, relevant inherited owners, authority clauses, tests and mutant definitions. Unexamined materially: live provider behavior, actual signal-driven shutdown, runtime concurrency reproduction, complete regression execution, replica branches, deferred restore branches, pilot-scale timing and KMS erasure qualification. Materiality was judged against copy-accounting truthfulness, committed configuration, operational continuity and required inspection surfaces.

**Variants:** One assembled product candidate was evaluated. I compared it with its base and inspected the subsequent test repairs; I inspected 31 proposed mutant variants without executing them. No experimental survivor, model or parameter configuration was selected, and no held-out data was used. The reports do not establish the implementation’s complete historical trial count.

**D1/D2 tension search:** The disposition rests on D3/D4 contracts, not a new judgment about D1 formulation or D2 retrieval validity. For context, I searched the local ratifications, semantic history, current owner questions and named D1 1.22/D2 1.11 reviews using the revision paths and recorded finding identifiers. The records retain F-D122-01 as historical-label editorial debt and F625-01 as the `X_mod` unit-cell editorial defect; their asserters are the OpenAI/Codex reviewers named in those records, with the owner dispositions recorded by Claude. I neither close those findings nor extend their applicability. Native external issues and the complete predecessor tension history were not searched, so this is not a comprehensive D1/D2 tension-clearance claim.

This response is the review artifact for the caller to retain. It grants no implementation acceptance, case closure, merge or deployment authority.

