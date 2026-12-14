# Independent review of UPMS migration and serving contract proposal 0.5

14 December 2026 · Claude Opus 5.5 (`claude-opus-5-5`, Anthropic) · fresh read-only session · SSDP 7.2.1 · supplied corpus only

## 1. Candidate binding, reviewer and scope

| Item | Binding as labelled in the corpus |
|---|---|
| Candidate | `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_5.md` · `8a4e41c6…7e762` (called **P05** below), lines 1–135, the only pending worktree artifact over baseline `cb9fe1f05907f5883d241936e5200e11619e0bc0` |
| Parents | D-208 `ebaf4271…d166f0`; core 6.34 `bb4b44c8…0bc6`; D4 0.77 `508e0426…42ae7`; evidence 1.79 `d1458627…b809`; proposal 0.4 `2bd7b1ef…6793`; Sol's review `028be491…33c7` |
| Supporting excerpts | Pilot profile 0.60 `5d459cbb…40fc`; `src/upms/upgrade.py` `722c788f…04b3`; `src/upms/daemon.py` `a11a35b9…245`; `src/upms/restore_command.py` `a7f0089b…d2`; `src/upms/mcp.py` `9abe090c…6d9`; `tests/mutant_campaign/closure_launch.sh` `6aaaee38…04c5`; ledgers r9 and r10; `probe05.log`; closure8 and closure8r `.DONE` |

The hash strings in P05's parent table agree with the corpus labels and with D-208's table. The `upgrade.py`, `daemon.py` and `closure_launch.sh` labels also agree with Sol's listing at `4be0983`. **I computed no hashes.** Those agreements are textual comparisons only. Most items are excerpts, and I treated them as excerpts.

**Lineage.**
- Codex (OpenAI) authored P05, so this review of P05 is **cross-family**.
- My own model family (Claude Opus 5.5) authored proposal 0.4, its implementation, ledger r10 and the closure8/8r bindings (r10:53).
- My reinspection of that completed work (§5) is therefore **same-family and supplementary**. Sol's review is the independent review of the 0.4 work.

**Scope.** This review covers the contract text before any 0.5 implementation, plus the bounded disposition of completed 16c work. It does **not** claim to have executed 0.5, audited the 259 cases, or ratified or accepted anything. All dispositions below are recommendations to the owner.

## 2. Verdicts

| Subject | Verdict | Basis |
|---|---|---|
| **P05 as a D4 addition** | **Not sound to ratify as written** | One Serious Challenge (F-CL05-01) is a recoverability contradiction, not a safety failure. The safety core holds within the stated envelope: child identity and custody (M1.1–M1.2), descriptor-pinned target (M1.3), journal before launch with a single visibility transition (M3), serving order (M4), and the M5 table against D4 §13.2. The M9 split between maintenance durability and deployment admission also holds. |
| **Readiness to implement** | **Conditional** | M1, M3's journal and publication, M4 and M5 can be implemented once F-CL05-02 moves the SIGCHLD reset. M7's recovery rules and restore coexistence should wait for the F-CL05-01 repair. No acceptance claim is possible until F-CL05-03 binds the oracles to evidence. |
| **Bounded disposition of completed 0.4 work** | **Appropriate, with two corrections** | I concur with Sol's F-S16CM8-01–10. Corrections: ledger r10:16 still credits m32 collectively and needs a successor ledger, and the 0.4 implementation diverges from P05 at the places listed in §5. |
| **Increment 16c** | **Consistent with the proposed hold** (P05:135) | The hold is the owner's decision. |

## 3. Serious Challenge

### F-CL05-01 · SERIOUS CHALLENGE · A well-formed pending intent has no supported exit except successful publication

Route to the **D4 contract owner** (P05's author). The restore owner is needed for repair (i).

**Locators.**
- P05 M4 ¶1 (line 49): live-instance restore "must pass the same marker/settled-absence check".
- M3 "Failure before publication" (line 45): "Do not remove the pending intent on any prepublication failure".
- M7 row "Cluster stopped, any pending intent" (line 81): the intent is kept until superseded, and custody resolution is defined only for *malformed, legacy or identity-mismatched* records.
- M7 row "registry incompatible or unreadable" (line 85): "retain the intent".
- Line 87: "Confirmed target replacement is a separate restore operation".
- M8 ¶2 (line 93): select only the intended build after publication.

**Schedule A.** The instance is at a registry version this build does not know, for example after a binary rollback.
1. Before any upgrade, `upmsd` refuses with typed `schema_unsupported`, and live restore is permitted.
2. The operator runs `upms upgrade --confirm-offline-pilot`. M2 has no registry row, so the attempt is admitted. The intent is written, the child starts, the registry check returns its typed refusal, the stop is verified, and the intent is retained (line 85).
3. Every rerun matches line 81 and ends the same way.
4. `upmsd` now answers `maintenance`. Live restore is refused by M4. Pre-contract binaries are barred by M8.

**Schedule B.** A known migration fails deterministically, or §5.4 rolls back.
- Validation requires the exact current registry, so the attempt can never publish.
- The intent stays pending, and the D4 §14.3 recovery for "Logical corruption or operator error" (restore) is refused for the instance.

**Contradicted authority.**
- Core §9.6 requires "interruption recovery".
- D4 §14.3 makes restore the recovery for operator error.
- P05's own line 87 routes target replacement to restore, which M4 then refuses.

**Consequence.** There is no false eligibility. But running the upgrade turns a recoverable instance into one that no supported command can restore in place. The only remaining exit is deleting the journal by hand, which the contract elsewhere forbids. That would erode the marker discipline M3 and M4 depend on.

**Minimum repair** (stays within the supervised pilot):
1. Let live-instance restore supersede a **well-formed** pending intent. Conditions: the runtime lock is held, the intent's identities match the pinned instance and cluster, pinned status is stopped, and the operator confirms. The intent may be cleared only as part of, or after, restore's own replacement publication. Otherwise restore refuses with a typed reason.
2. An attempt whose first registry read returns a typed incompatible or unreadable result, before any migration batch, may remove its own intent after a verified stop and return the typed refusal. This restores the pre-attempt state.
3. Add both schedules to the evidence table (P05:113–114).

## 4. Other findings on P05

| ID · severity | Locator | Counterexample or gap | Minimum repair |
|---|---|---|---|
| **F-CL05-02 · High** | M1.1 (line 18), "Before any maintenance fork"; M2 decisions (lines 25–33) | Admission helpers (`pg_ctl status`, `postgres -C`) run **before** the reset. Under inherited `SIG_IGN` or `SA_NOCLDWAIT` they are reaped automatically, and CPython reports `ECHILD` as returncode 0. P05:103 observed exactly this (23 reported as 0). Failed status probes become "running", a benign wrong-reason refusal. But a failed `postgres -C synchronous_standby_names` or `data_directory` probe returns "success" with empty output (cf. `upgrade.py:75–81`). The M9 file veto then passes silently, contrary to M2's typed `configuration_unreadable`. Separately, CPython's `send_signal` polls and then kills. A **separate** blocking waiter thread can reap in that gap, which the text's "exclusive child waiter" does not exclude. | Establish default `SIGCHLD` with no `SA_NOCLDWAIT` at process start, before the first helper. Treat any unavailable helper status as the applicable unknown or unreadable refusal. State that the liveness check and the signal are serialized with the sole waiter (same thread, or one lock across both), or use a pidfd. |
| **F-CL05-03 · High** | "Basis and evidence required" (lines 108–118); change map (line 130); owner decisions (line 135); evidence 1.79 §1 items 4–5; r9:13 | Evidence 1.79 has no clauses for M1–M5, M7 or M9 (r9:13). Proposal 0.4 planned "C-5.4 gains clauses" (0.4:190), and P05 drops that plan. Its oracles therefore have no case home, named mutant or clause-deletion mutant. The R(c) rows keep resting on unratified text, and §1.5's blocking-gap rule cannot apply to M-clause failures. | Add an evidence-1.79 amendment to line 135's owner decisions: new C-5.4 clauses and cases with mutants, including the F-CL05-01 schedules. Alternatively, record an explicit decision crediting the oracles under existing case IDs. Route to the **evidence owner**. |
| **F-CL05-04 · Medium** | M2 (line 25); M7 rows at lines 79 and 81, upgrade column | "Refuse before any new launch" (unsyncable absence) and "needs supervised custody resolution" (invalid final record) name no code or reason. They are also not placed before or after admission. M2 says a refusal changes no journal, yet row 81 discards temp bytes and residue "after M2". | Add M2 rows for unsyncable absence and an invalid or mismatched record, after `cluster_running`, with typed reasons. State that discarding temp bytes and removing residue are post-admission steps reported with a stage (e.g. `recover`). |
| **F-CL05-05 · Medium** | M9 ¶2 (line 99); M2 (lines 32–33) | PostgreSQL rewrites `postmaster.opts` at start, so after any admitted attempt the record is the **maintenance** invocation (`-D /proc/self/fd/N`, private `hba_file`, empty standby list). A retry either rejects it as out-of-envelope, blocking recovery and compounding F-CL05-01, or accepts it as evidence about the service when it is not. Line 99 also conflicts with itself on an absent record ("Reject … missing required" versus "does not prove the protection mode"), and `pg_basebackup` omits that file. | Recognize a record matching this build's maintenance invocation for the journaled attempt as carrying no veto, with the confirmation governing. State whether an absent record refuses or defers to the confirmation. |
| **F-CL05-06 · Medium** | M9 ¶1 last sentence (line 97); ¶2 (line 99) | "The normal owner's … service settings are restored by a normal subsequent service start." If `upmsd`'s service start passes server options, that source is what protects the next service run. It is neither the cluster files nor a possibly overwritten `postmaster.opts`. `pg_start` is not in the corpus. | Name the service-start option source and check it with the same conservative parser, or state that the service start passes no server options. |
| **F-CL05-07 · Medium** | M5 (lines 57, 63, 66); 0.4:94; D4 §13.2 (lines 668–672) | §13.2's `uncertain` and `aborted` transitions are made by a running `upmsd`, using a handle taken at connection. M5 makes exit 4 an expected path, yet P05 drops 0.4's explicit statement about rights left `sending`. Unless D4 has a restart rule (none appears in the supplied excerpt), such rights make later barriers fail with `barrier_deadline_failed`. | Cite the D4 restart rule, or restore 0.4's stated limit. Add the oracle: loss with a right in `sending`, restart, then a barrier. |
| **F-CL05-08 · Medium** | M1.4 (line 21); M2 (line 38); M8 (line 91) | The built-in logical replication launcher starts apply workers for enabled subscriptions. They retain the lease, so M7's inference holds, but they connect outward and write during migration. Neither M2 nor M8 names them. Separately, `upgrade.py:164` forces `wal_level=replica`, and PostgreSQL 16 refuses to start with logical slots under a lower `wal_level`. | Bind `max_logical_replication_workers=0` on the child, or exclude enabled subscriptions in M8. State that `wal_level` is inherited from the service. |
| **F-CL05-09 · Low** | M1.3 (line 20) pins only the cluster; M3 (lines 42–44) | The journal directory, the runtime root and the lease pathname are used by path. Replacing them is covered only implicitly by M8's "stable operator custody". | Use descriptor-relative operations for the journal directory and runtime root, and check after locking that the lease path still names the locked inode. Or list these explicitly as M8 custody limits. |
| **F-CL05-10 · Low** | M4 ¶2 (line 50) | The service postmaster is not `upmsd`'s child, so peer-PID matching is not pinned. M1.4 already requires the system-identifier check for maintenance sessions. | Require the same identifier check on `upmsd` and worker sessions, or keep the residual as the stated M8 limit. |
| **F-CL05-11 · Low** | M3 Publication (line 44) | After a reported writeback error, a later directory `fsync` from a new descriptor can succeed on Linux without making the earlier unlink durable. The consequence is benign: the registry, verified on a cleanly stopped cluster before the unlink, is what gates serving, and a resurrected intent only yields `maintenance` and a rerun. | State that the marker is coordination and the registry is the eligibility gate. Do not present the re-sync as proof of absence. |
| **F-CL05-12 · Low** | Various | (a) M1.4: the identity query is itself SQL, so say "before any other statement". (b) M2 `synchronous_replica` refers to an M8 "declaration", but M8 proposes a flag; specify its form. (c) A §5.4 rollback can never pass validation, so state its terminal state (intent retained). T16(a) and V-54 need this. (d) After a verified stop, a logging collector can briefly retain the lease and cause a transient `instance_running`; the oracle should measure lease release. (e) The binding table omits profile 0.60, although M8 and M9 depend on its archives-only mode (profile:33). The profile's optional replica mode (synchronous standby plus WAL archiving, profile:87–88) has no upgrade path under P05; the owner should see that consequence. (f) The new reasons extend D4 §18, which is not in the corpus and which I could not check. | Text edits only |

### Disposition of F-S16CM8-01–10 in P05

| Finding | P05 disposition | Assessment |
|---|---|---|
| -01 · SC | M1.1 | Substantially addressed. Residual: F-CL05-02. |
| -02 · SC | M1.2, M2, M8 | Addressed by narrowing the envelope. The operator-confirmation dependence is explicit (line 91). Residual: F-CL05-08. Witnesses are owed. |
| -03 · SC | M1.3, M3, M7 | Addressed: journal before launch, missing handle is never proof, `/proc/self/fd` pin (supported by `probe05.log:3,5,10–11`), single cleanup, temp residue, visible removal under uncertain sync, partitioned rows. Residual: F-CL05-01, -04, -09, -11. |
| -04 · SC | M5 | Addressed. The table is consistent with §13.2 and with `mcp.py:394–408`. Residual: F-CL05-07. |
| -05 | M1.4, M2, M9 | Addressed: two separate claims, effective session check, preload suppression (supported by `probe05.log:6–9`). Residual: F-CL05-05, -06. |
| -06 | M2, M4, M5 | Addressed: checks before sweeps, fence-read decision point, scoped cleanup, explicit endpoints. Residual: F-CL05-04, -10. |
| -07 to -10 | Routed out | Appropriate. See §5. |

## 5. Completed 0.4 work (same-family, supplementary)

I concur with Sol's ten findings. I found no counterexample Sol missed in the supplied 0.4 code. For the implementer, these divergences from P05 remain in the 0.4 implementation (expected, since no implementation changes are claimed):

- **`upgrade.py`**
  - 75, 111, 165: path-based `-D` and probes, not the pinned descriptor.
  - 101: `IndexError` when the setting name appears only in the program path.
  - 142–143: a missing record is treated as not synchronous.
  - 164: `synchronous_commit=on` rather than per-session `local`, and a forced `wal_level`.
  - 178: the handle is assigned after fork.
  - 218: signalling without disposition control.
  - 232–234: prefix sweep.
  - 255–257: cleanup before the intent.
  - 279–282: second cleanup in the exception handler.
  - 283: `ValueError` escapes the error mapping.
- **`daemon.py`**
  - 2533–2537: sweeps run before the checks.
  - 2384: no check for temp residue.
  - 2412–2413: missing file is returned without a directory sync.
  - 2552: absence is not synced.
  - 1980–1983 combined with 224–227 is consistent with P05's decision-point rule.
- **`restore_command.py`** 745–751: no marker check before `pg_stop`.
- **`closure_launch.sh`** 40, 43, 72–73: stale `.status` files survive, and `mv` is not an exact-target rename (F-S16CM8-09 still present).
- **Ledger r10:16**: "m32 … is that run" remains in the file. A successor ledger should replace it with case-specific credit.

Counts check internally: 225 + 32 + 1 + 1 = 259; 225 − 17 = 208. Sol's 128 label appearances and 123 distinct labels equal 56 + 65 + 7 and 121 + 2.

### Independent verification still owed (after 0.5 implementation and the evidence decision)

| Case | Owed |
|---|---|
| **T16(a)** | `migration.mid_batch` interrupted by killing the CLI so the child ends by death signal; rerun resume; the rollback branch with its stated terminal state; unknown version rejected (including F-CL05-01 behaviour); mutant "migration dropping tombstones". All through the 0.5 maintenance path on the final assembly. |
| **V-54** | A barrier held before the interruption stays blocking after resume and rollback via the same path; mutant "barriers rebuilt empty". |
| **X23** | Re-judge the two branches (r9:19) against P05; the worker registry read under M4's binding; the command set with the proposed flag. |
| **X10** | Map the M6 retention and liveness-only commit check to the case oracle. The credited test is M6 evidence under X10's name (r9:20). |
| **W-21** | Exact command set with 0.5's surface. |
| **CM-6** | Decide whether `index` served for `excerpt` under starvation is permitted degradation or a defect. The starvation diagnosis is unverified. Controlled and representative runs. |
| **HC1c** | 5/10 historical and 1/4 latest. Diagnose or bound it; isolated passes alone are insufficient. |
| **S-9** | Stays **P**. Separate task lifetimes, define discontinuous-write matching, account for metadata, run a live same-value allowed/forbidden control, repeat the tap. |
| **Campaigns** | Freeze selection and bindings before execution and rerun the full affected campaigns. Because r10:53 records author-written bindings, a binder from a different family than the 0.5 implementer would strengthen independence. |

The SIGCHLD observation cited at P05:103 has no supplied log; `probe05.log` covers only the PostgreSQL items. Its probe script was not supplied.

## 6. Owner decisions versus proposals

- **Owner decisions named by P05 (line 135):**
  - the M9 exclusion focused on synchronous protection;
  - M8's supervised procedure for older binaries;
  - holding 16c until the contract and final assembly pass.
- **Codex proposals, not decisions:**
  - the narrowed helper, archiving and preload envelope;
  - `--confirm-offline-pilot`;
  - the new refusal reasons;
  - D4's delegated helper boundaries and timeouts (line 118).
- **Decisions this review recommends adding:**
  - the evidence-1.79 binding (F-CL05-03);
  - the restore and intent supersession rule (F-CL05-01).

Ratification of P05, of any implementation, and acceptance of 16c remain separate owner decisions.

## 7. Disclosure

- **Material findings.** F-CL05-01 to -12, all from static review of the supplied corpus. I used no tools, launched no agents, made no repository or memory writes, and ran nothing.
- **Realized results and null envelope.** I reviewed retained results documentarily only: `probe05.log` lines 1–14, the closure8 and closure8r `.DONE` files, and the r10 and Sol summaries of m32, m32r, tap15 and the campaigns. I produced and prepared no gate evidence.
  - **Not examined** (absent or excerpted): D4 §§14.1–14.2 and §18; evidence Appendix B and the C-5.4 rows; the remainder of profile 0.60; `pg_start`, `pg_listening_socket`, `migrate.py`, restore's `_stop_live` and `_publish`; all tests, `write_tap.py` and the mutant driver; the m32 and tap15 logs; the probe scripts and the SIGCHLD probe output; the 259 ledger rows.
  - Statements about CPython, Linux and PostgreSQL 16 behaviour come from my knowledge of those sources. I did not re-fetch them in this session.
- **Variants.** I evaluated none: no analysis, pipeline, model or parameter variant, and no post-result change. Prior lineage visible in the corpus:
  - closure8 had 121 labels, and closure8r had 7. Of those 7, 5 were rebound after closure8's results were seen and 2 were new, giving 123 distinct labels and 128 appearances.
  - m32 and m32r reuse tests under different load.
  - **Known lower bound:** those campaigns plus the earlier closure7 mentioned at r10:47.
  - **Unknown interval:** exploratory work before closure8 that is outside the record.
  - **Claim limit:** no statement about selection effects beyond the recorded runs.
- **D1/D2.** No judgment here relies on D1 or D2. D-208 lists D2 1.18 and D1 1.22 as accepted-current. Neither text, and no D1/D2 tension record, was in the corpus, so I made no such search and make no finding about tensions.
