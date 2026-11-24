# UPMS Slice 1a-core Increment 15a Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5 (`claude-opus-5-5`). This review is independent of the author, GPT-6.2 Sol (OpenAI family).
- **Harness:** Claude Code, Agent SDK subagent, read-only.
- **Date:** 23 November 2026, the host's date. The request is dated 24 November.
- **Brief:** `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15a.md`, SHA-256 `8b40059ca8368bb6b46fe5b9b8e98a79de94ca82a8a8f76bbeef688193302a49` (verified).
- **What I did:**
  - Wrote, created, renamed and deleted no files.
  - Ran no tests, mutants or PostgreSQL.
  - Did not read any Astra review of 15a.
- **Subject:**
  - The worktree `.dev/wt15`, with HEAD at `a1253ea`. Its parent is `fb806a6`.
  - `git status` shows a clean tree.
  - The diff from `fb806a6` to `a1253ea` touches exactly the 20 files marked "Subject" in the request.

## 2. Files and hashes checked

I ran `sha256sum -c` on every row of the request's §3 table. **All 31 match, with no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s15a/brief.md` | `5f3476b581bd014492f10915f2830c1a8933634c80831d70dd06071aff1f99cb` |
| `.dev/runs/s15a/report.md` | `9c7f7dd4c2348fcaf7fe8e0b714b6ad3a59dab54924e1bdd047c5aa65034b87d` |
| `.dev/wt15/src/upms/README.md` | `45c53849df3be584ae9ee75db3750b64226bb7131ddf5448315cb83f725bfb4b` |
| `.dev/wt15/src/upms/archive_ops.py` | `c11ad5ed4c002a8203d1f39d4c522a16c3eb7757c1ee3458820706eeb71e225b` |
| `.dev/wt15/src/upms/backup.py` | `e2f198a816a1c71664f21cad2d94f3e69033480b07df559f07c77112900189c9` |
| `.dev/wt15/src/upms/backup_worker.py` | `a559e05210fe9901cc12f221039350373d4c46b8a3b039f5f2b942ebdb900aa8` |
| `.dev/wt15/src/upms/cli.py` | `e0f29452c5fab6da4f6c08fbc0e07e6cc123dcc655716940db2d8366968fd764` |
| `.dev/wt15/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15/src/upms/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` |
| `.dev/wt15/src/upms/daemon.py` | `b9f4e37626ccc3a83bfb6d979fed8badd8eedb616ad1598c6ac4ecff2c4657ce` |
| `.dev/wt15/src/upms/delivery.py` | `b433d0e5cfc8f23c266db8d31db0a9208162858bc05b9d7362ff81ecd1b1ffb3` |
| `.dev/wt15/src/upms/disable_marker.py` | `0283d5ff20ce66b2650c159fadb80228c55d8d88a17192523f52fcb686939071` |
| `.dev/wt15/src/upms/logged.py` | `31f53945ec485485ca98789942b5b3acae469e85970793e70ed2269a52a5da7c` |
| `.dev/wt15/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |
| `.dev/wt15/src/upms/release.py` | `7203133885c4d8ed94a7accb9b2b1bb78fd03ed42603cba9a88cdf9e915835f6` |
| `.dev/wt15/src/upms/replica.py` | `78592e477c3ee835b1b320866190715cedd015530bfc322a6be9fb98da3cbe87` |
| `.dev/wt15/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `.dev/wt15/tests/README.md` | `6ab4a7e3d29dddbcb64b1f69eeed8b9ca1b605e1503023d453f1ed2545684870` |
| `.dev/wt15/tests/base.py` | `137ebbb9cc379dd49f236f07e2ce904244f79a346ed61b2519e3120bc1ab44a6` |
| `.dev/wt15/tests/pgcluster.py` | `8239d99157f922a3d8334942420cbcadaab7525d5c96585107d683a195a87e61` |
| `.dev/wt15/tests/review_mutants.py` | `ab52aef4154ae9a7546fd3611cd6ec2018f5a5a2a0f50dc77faac328222975c5` |
| `.dev/wt15/tests/test_replica.py` | `7a1c1cc9dd7c1084fa8772af0b736627bb0716a643ade1c6c0250736c1985e68` |
| `.dev/wt15/src/upms/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `.dev/wt15/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `.dev/wt15/src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` |

**Authority sections read:**
- **D4 0.51:** §6, §14.1–§14.7 and §15–§16.
- **Core 6.29:** §12.4 and §12.7.
- **Profile 0.60:** §3.5 and §3.6.
- **Evidence 1.53:** the F-MODE, T13, RL-1, X18, V-4, BK-6 and BK-9 rows, and the Appendix B rows for C-14.2, C-14.3, C-14.5 and C-15.
- **Workplan candidate 4:** increment 15's row and the SC-G1P-01 row.

## 3. SERIOUS CHALLENGE

**I raise no new SERIOUS CHALLENGE.**

**Disposition of SC-I15A-01: not sustained as a SERIOUS CHALLENGE. It is an availability limit under a combined fault, and the implementation's fail-closed behaviour is the conforming one.**

What D4 actually requires:
- **§14.2 sets a start-up gate.** Reconciliation (a) and (b) happens "At start, before serving".
- **Rule (b) is the only rule for a torn local tail.** The tail is discarded only if the off-site copy does not hold that position, and replaced from it otherwise. When the copy is unreachable, (b) cannot be evaluated.
- **§14.5's sentence has a narrower scope.** "Disabling the replica is accepted during an outage" governs a running instance whose chain head is known. It does not promise a disable before §14.2's start-up rule has completed. The more specific start-up precondition governs.

Why D4 must be read this way:
1. After a complete local write and the off-site acknowledgement, local media damage can tear positions `p+1` and later locally.
2. The off-site copy then holds `p+1`, possibly with a `commit` decision at `p+2` for an acknowledged deletion.
3. If the writer appended the disable at `p+1`, it would fork the authenticated chain and drop an acknowledged restriction that exists "by authenticated presence". That breaks §14.2 and core §12.4.
4. Extending from `p+1` is impossible without its digest.

So no D4-conforming implementation can accept that disable, and fail-closed is required, not a design choice.

The implementation fails closed correctly. `daemon.py` `Instance.start` raises `LogError` for a missing or torn local log when the copy is unreachable, and allows the control-only disable only for a complete local log.

**What I recommend:**
- Re-record SC-I15A-01 in `src/upms/README.md` as a limit, not an open challenge. Recovery is the copy's return, or a §14.4 restore path.
- Optionally note it to the D4 owner for a later §24 reading: "the outage disable presupposes a reconciled or complete local log".

**Related limit.** The control-only start guards a clean-suffix loss only through `len(frames) < max(idempotency.log_position)`. A local log cut cleanly after an operation entry, whose `commit` decision exists only off-site, passes that check. A later disable would then fork position `p+1`. That loss needs a volume rollback or media loss, which is outside the trusted-operator boundary (D4 §14.4 step 2). The canonical row makes the local decision equal to the lost one. On re-enable, the conflict surfaces as `PositionConflict`, and `_retry_replica` stops serving. This is a limit, not a defect.

## 4. Findings

### F-1 (High, conformance; the basis of NO-PASS): disable markers make their archive targets non-exclusive

**Locations:**
- `.dev/wt15/src/upms/backup.py:1422`. In `Writer._preflight`, `own = re.compile(rf"^upms-{re.escape(self.instance)}-\d{{8}}T\d{{6}}Z-[0-9a-f]{{8}}\.upmsarc(\.partial)?$")`.
- `backup.py:1454–1456`: `foreign = [n for n in tgt.names() if not own.fullmatch(n)]` refuses the target with `target_not_exclusive`.
- `.dev/wt15/src/upms/archive_ops.py:186–252`, together with `disable_marker.py:16`, writes `upms-<instance>-disable-<position>.upmsmark` into each target. Nothing removes it, and it must persist, because D4 §14.4 step 2 reads markers on "any reachable archive target".

**Counterexample:**
1. In F-MODE `replica`, configure a `local` target L, or the cloud target, and enable the replica.
2. Disable the replica with `upms backup disable-replica`.
3. The maintenance loop publishes `upms-<tenant>-disable-N.upmsmark` to L. The BK-6 test asserts exactly this.
4. The next `ArchiveOperations.tick()` (schedule, shutdown, deletion or manual run) calls `Writer.run`, then `_preflight`. `LocalTarget.names()` returns the marker, which fails `own`, so L is refused with `target_not_exclusive`.
5. Every later archive to every marked target fails. The protection statement degrades to `last_attempt_failed`, and the off-machine copy ages. This happens exactly when, after the disable, archives are the only protection left.
6. The owner's only way back is to delete the marker. That destroys the §14.4 step 2 witness.

**Why this fails the contract:**
- D4 §14.5 says disabling writes markers to every reachable target, and that archiving continues.
- Profile 0.60 §3.5 (D-171) says the folder holds only "this instance's archives … and their `.partial` names".
- Together they require the implementation to treat its own markers as own names. It does not.
- No test runs an archive after a marker is published, so the defect is untested.

**Bounded repair:**
1. In `_preflight`, and anywhere else that judges exclusivity or ownership, accept this instance's marker names. Use `disable_marker.NAME`, anchored with `re.escape(self.instance)`.
2. Keep markers out of single-copy and dated-copy cleanup.
3. Add a test: publish a marker to L and to F-REMOTE, then run an archive to the same targets. Assert that it succeeds and that the marker survives.
4. Add a `c15a_` mutant that reverts the pattern.
5. Record a reading that reconciles profile §3.5 and D-171's name list with D4 §14.5 markers. This is an implementation reading, not a profile revision.

### F-2 (Low): a bound but disabled replica can serve before start-up resolution completes

**Location:** `.dev/wt15/src/upms/daemon.py`, `Instance.start`, at the new `retry_replica` block:
- `startup_replay` is set only when `cfg["replica_enabled"]`.
- `except (CopyUnavailable, crypto.KmsUnavailable): pass`.
- `recover_payloads` and `complete_key_destructions` are deferred to a successful `retry_replica`.

**Counterexample:**
1. Run `upmsd --test-replica …` with the replica disabled.
2. Start with the KMS unavailable, or hit any `KmsUnavailable` raised while sealing a result in `_resolve_before`.
3. The error is swallowed and `startup_replay` stays `False`. The daemon serves while undecided entries remain, and before `capture.recover_publishes` and `expire_stages` have run.

This violates D4 §14.2 "before serving" and the §8.2 start-up recovery. With `replica is None` (14b, and the pilot) the same error aborts start. It is reachable only through the fixture flag.

**Repair:** set `startup_replay = True` whenever a replica is bound, or swallow these errors only while `replica.active`.

### F-3 (Low): "effective mode" diverges from D4 §14.5's definition

**Location:**
- `.dev/wt15/src/upms/backup.py:1663–1667`: `effective_mode(...)` returns `replica` only when synchronized.
- `backup.py:1583`: the archive manifest takes its `effective_mode` from it.

**Divergence:**
- D4 defines the effective mode from configuration: "`replica` when the online replica is enabled".
- D4 separately makes the effective protection depend on synchronization: "the replica counts only while it is synchronized".
- The implementation folds both into `mode`. An enabled but resynchronizing replica, and every 15a replica, shows `mode: archive` or `none`, and archives record the same.
- Showing the protection row truthfully is correct, and I-159 discloses the choice. The design is permanent, not only for 15a.

**Repair, either:**
- report `mode` from configuration and keep `replica_synchronized` and `would_lose` as the effective protection; or
- record I-159 explicitly as a D4 concretization for the owner.

### F-4 (Low, test gap): the fail-closed start-up refusal is neither tested nor mutated

**Location:** `daemon.py` `Instance.start`, the `CopyUnavailable` branch, which raises `LogError` for a missing or torn local log or when `len(frames) < recorded`.
- No test or mutant exercises it.
- `test_RL1h_j_…` covers reconciliation only with the copy reachable.
- The control-only disable is covered through the BK-6 restart test.

**Repair:** add a two-cluster test. Tear or delete the local tail, stop the log service and restart. Assert that start refuses and nothing serves. Add a mutant that drops the torn or recorded check.

### Limits (scoped claims, not defects; record them in the readings)

- **L-1, deadline versus queueing.** Each append step's 5 s deadline starts only after the caller has `LoggedOperations._lock` and `RecoveryLog._lock`. A queued caller can therefore wait about 5 s for the lock plus 5 s of its own before it receives `pending`. D4 bounds the copy's acknowledgement, not queueing. I-157's phrase "covers the caller's queued send" should say so.
- **L-2, restart during a log-copy-only outage.** Nothing is served, captures and recall included, until the copy returns or the owner disables. This follows D4 §14.2's literal "before serving". Core §12.4's promise that service continues applies to a running instance.
- **L-3, whole-log transfers.** `LogClient.frames()` moves the whole off-site log within one 5 s deadline. `Core.status` (every `upms status`) and start-up reconciliation both use it, so a large log reads as `resynchronizing` or cannot reconcile. This is a fixture-scale limit.
- **L-4, WAL retention.** The physical slot `upms_fixture` retains WAL without bound while the replica is disabled. Disk-reserve accounting does not cover it. The README already notes the WAL assumption.
- **L-5, disable entry never sent off-site.** `_switch_replica` runs before `flush_pending`, so a disable is never sent off-site even when the copy is reachable. D4 permits this, since markers exist because "a disable after its head cannot reach the replica".
- **L-6, deletion status after a disable.** It drops the `mirror`, `mirror_staging` and `standby` surfaces, because `deletion.py:700` reads the latest configuration only. A disabled secondary should stay listed (C-14.5-22). The tests README assigns this to 15b. It is reachable only through `--test-replica`, because enabling without a bound replica returns `plan_invalid{replica_unconfigured}`.

### What I checked and found sound (falsification attempts that failed)

**Acknowledgement (§6, §14.2, RL-1):**
- `Core.transaction` checks the standby's exact head before the transaction. That check also covers `_Replay` stored results.
- It requests `synchronous_commit = on` against `FIRST 1 (upms_standby)` and checks `SHOW synchronous_standby_names`.
- It checks the exact head again after commit.
- A sync-rep wait cancelled by `statement_timeout`, which PostgreSQL commits locally with a WARNING, is caught by the post-commit check. A failed COMMIT reply closes the connection and returns `replica_unavailable`.
- `replica_unavailable` is not in `TERMINAL`, so no void outcome is stored. A retry under the same `request_id` returns the stored result only after replay.
- A recovered canonical row gets `replica.confirm` before its decision (`logged._resolve`).
- Logged operations: local append, then `flush_pending` off-site, then the canonical commit, then the decision appended through both copies, then acknowledgement.
- No canonical transaction is open during the off-site wait.
- `release._internal` maps `replica_unavailable` to `release_unavailable`.
- Every canonical writer I traced (purge, keys, release, index publication, capture) goes through `committer.internal` or `commit`, and therefore through the wrapper. The remaining raw-connection writers write derived or outbox state.

**Log copy:**
- The server appends at an exact position and accepts `p+1` only after `p`.
- Identical bytes are idempotent and conflicting bytes return `C`, then `PositionConflict`.
- The server acknowledges after `fsync`, and the client checks the peer uid.
- The deadline is absolute per flush, and Python 3's `sendall` timeout is total.
- Start-up reconciliation runs before `RecoveryLog`, and the serve gate `startup_replay` holds until `retry_replica` completes.

**Disable and resynchronization:**
- A disable needs `backup_config_set` with re-authentication. `_switch_replica` also runs `handler.authorize` and `preconditions_hold`.
- The disable commits `local_only` under the commit lock, detaches the log copy and KMS member, and decides locally. Earlier queued entries are decided afterwards with local durability.
- A crash at `replica.mid_disable` is finished by `_finish_pending_disable`.
- Re-enable re-attaches with `_offsite_head = 0` and resends the whole log idempotently.
- `core_synchronized` requires an exact standby head, equal authenticated frames, a current KMS member and nothing pending.
- Markers sign `{instance, position, UTC time}` under a domain prefix, and deterministic bytes make republication harmless.

**KMS:**
- `LocalKeyStore._write` writes the secondary first, then the primary. A failed secondary write leaves the primary unchanged, so no new key version is used.
- `kms_ready = False` refuses every commit.
- `bind_secondary` copies the log and server keys. Overwriting the secondary at bind was checked against crash-between-writes cases and loses no used key.

**Status:** no surface reports `replica` protection in 15a. The mode stays `archive` or `none`, `replica_synchronized` stays `False`, the manifest is consistent, and the warnings stay truthful.

**Regression in the shared modules:**
- `_commit_lock` becoming an `RLock` only permits re-entry.
- `_stored` flushing through its own decision is a correct narrowing.
- With `replica is None`, every path is unchanged except F-2's branch.

**Tests and mutants:**
- Each `c15a_` mutant targets its claim. `c15a_operation_without_remote_ack` is killed by RL-1(f,g)'s ordering oracle, not by RL-1(a).
- The fixture registers class cleanups before start, and `start` stops on failure.
- `pgcluster.stop` no longer uses `ignore_errors`, so a cluster that cannot be stopped is left in place deliberately.

## 5. Disposition of readings I-156 to I-159 and of the split

- **I-156, standby acknowledgement: accepted.** The 2 s wait is a fixture choice. The contract's timing needs its probe, as the reading says.
- **I-157, log-copy acknowledgement: accepted,** with L-1 and L-2 stated. Its SC-I15A-01 sentence should become a limit, per §3.
- **I-158, mode changes: accepted,** conditional on F-1's repair. L-5 is a permitted choice.
- **I-159, KMS and protection: KMS part accepted.** The "effective mode" fallback needs F-3's reading or alignment.
- **Split (§1): accepted.** The 15a core is separable, because no surface claims the `replica` row without the mirror. Two items belong on the 15b list explicitly: L-6, and the healthy-replica negative control of BK-6. The tests README already names both.

## Decision

**NO-PASS for increment 15a within its stated scope.**

It rests on F-1, a concrete counterexample. After any replica disable with archive targets configured, the signed marker that D4 §14.5 requires on every reachable target makes `Writer._preflight` refuse that target with `target_not_exclusive`. Archive protection then fails permanently, unless the owner deletes the §14.4 witness.

The repair is bounded: own-name recognition of markers, a test that archives after a marker, and a mutant. With F-1 repaired, and F-2 and F-4 addressed or scoped, I expect a PASS. It would remain conditional, as the request states, on the full suite and on every `c15a_` mutant being killed by its intended test. Re-review can be limited to the repair and those runs.

## Closing questions

- **Material findings.**
  - F-1 (High): disable markers break target exclusivity, and with it archive mode after a disable.
  - F-2 (Low): a bound but disabled replica can serve before start-up resolution.
  - F-3 (Low): "effective mode" diverges from D4 §14.5.
  - F-4 (Low): the fail-closed start-up refusal is untested.
  - Limits L-1 to L-6.
  - SC-I15A-01 is dispositioned as a limit, not a contradiction.
  - I launched no tools that run programs and no agents.
- **Realized results and null envelope.**
  - I produced and ran nothing, and prepared no gate evidence. I reviewed Sol's reported results (224 TCP, 244 Unix, 6 of 19 mutants offline) only as claims; I did not reproduce them.
  - **Examined:** the full diff `fb806a6..a1253ea` of all 20 subject files; the full text of `replica.py`, `replica_log.py`, `disable_marker.py` and `test_replica.py`; the relevant parts of `recovery_log.py`, `logged.py`, `committer.py`, `crypto.py`, `backup.py` (protection and `_preflight`), `archive_ops.py`, `daemon.py`, `capture.py` and `deletion.py`; and the authority sections listed in §2.
  - **Not examined:** the migrations and role grants needed for `pg_basebackup`; the restore paths (`restore.py`, beyond what start-up uses); `keys.py` rotation in detail; `sessions.py`; the MCP surface; the run logs; the mutant runner's output; and any actual cluster behaviour.
- **More than one variant.** No. I evaluated no analysis, pipeline, model or parameter variants and made no changes.
- **D1/D2 tensions.** No judgment here relies on accepted D1 or D2 authority; all rest on D4 0.51, core 6.29 and profile 0.60.
  - **Searched:** D4 0.51 for torn-tail and marker text; `history/SEMANTIC_EVOLUTION.md` for torn tails and disables during an outage. I found no recorded tension.
  - **Not reached, by design:** Astra's review of 15a.
