# Amendment 8 draft 2 · Sol review · 25 December 2026

SSDP 7.2.1 · Codex Sol (OpenAI, AI), outside Claude's author family · **NO-PASS overall.** The single transaction can publish atomically. Its proposed checks cannot establish what it publishes or what the owner can recover.

| Draft point | Verdict | Basis |
| --- | --- | --- |
| 1 · §5.4 | NO-PASS | Inner steps 1–5 NO-PASS, 6 PASS as a prohibition on downgrade. See F-A8-01–05. |
| 2 · §14.2 | NO-PASS | F-S1-04's ordinary case is settled. The universal decision conflicts with containment. |
| 3 · §20 | PASS | The inventory addition fits D-218. |
| 4 · D3 scope | NO-PASS | The exception extends to failed checks and leaves an existing attempt ambiguous. |
| 5 · evidence | NO-PASS | T16(a), V-54 and X10 each admit a wrong product. |

## Findings and exact edits

**F-A8-01 · SERIOUS CHALLENGE to D3/D4 recovery (§5.4.3,6).** Archive A precedes a capture and a logged operation's canonical commit. Crash before its decision. A authentic log ending at the operation and a genuine A pass. Start finds the outcome row. Restore lacks it and contains the scope (§14.4 step 3). Even a decided log lacks the capture payload (§14.1). D3 0.3 §Decision records lost results and key rows. D-218 permits this loss of exact recovery. A signature also passes with a lost recovery key, an incompatible schema or an intact shorter log. Amendment 4 §2 requires an owner witness. A damaged live schema may defeat the mandatory live guard archive. An unproven opening can return deleted content.

Replace point 3 and the restore alternative in 6 with:

> Require the owner to present the kit and recovery key. Under exclusion, use §3.2's backup helper and isolated non-serving upmsd verifier to test-restore the identified last verified target copy (§14.5) with this build. Bind instance, cut, schema, archive log prefix and complete authenticated live log through every recorded outcome and decision, checking §14.4 step 2 including Amendment 4. Refuse on failure, torn tail or missing proof. Show cut, head, post-cut loss of unlogged work, credential replacement and unresolved scopes and require confirmation. Preserve the live log and outcome evidence. After a fault use a corrected build or §§14.4–14.7 in full. If guard, proof or replay fails, keep the affected instance closed. Never use unproven opening to undo an upgrade.

A new archive after commit is unnecessary if the retained source remains readable through ordinary rotation and the proven log survives. Recheck at recovery. A preflight cannot guarantee future availability.

**F-A8-02 · Staged validation (§5.4.2,4).** Omit 45's grant or change a barrier function while recording the expected digest. Old values and registry agree. Workers fail or blocked content becomes eligible. A deferred trigger can still run after comparison. Plain SQL can advance a sequence through rollback. A declaration cannot establish transactional safety.

> Admit only reviewed, digest-bound transactional steps with no effects surviving abort. Before commit force deferred work, verify the actual target schema including grants, constraints and functions against a clean build, compare all protected rows as multisets by identity and old values, check identity allocation, barriers and deletion state, and invalidate incompatible serving data. Abort on any mismatch or unverifiable check. Permit no later mutation before durable commit.

**F-A8-03 · Interruption (§5.4.5).** A dies after commit before unlink. Build B adds a step. The registry is neither B's nor identifiable as A's target from an unspecified mark. A fresh run can also answer “Nothing to do” forever. A killed client can leave its child holding the locks (upgrade.py, Server).

> Before ordinary dispatch recover any mark under exclusion after verified child shutdown and crash recovery. Durably bind instance, source and target registries including digests, and attempt before migration. Only the bound source permits abandonment or full retry. Only the validated committed target permits completion. Refuse other states and builds. Durably clear the mark before reopening. Fence every server and worker while marked. Reap or safely stop an orphaned owned child before retry.

**F-A8-04 · Offline admission and serving (§3.2, §18, M1–M6).** “Never waits” conflicts with child startup and remote reads. Point 3 needs two separately held privileges. The draft omits worker refusal on mismatch, guard-loss exit and a typed busy code. A stale worker can retain a key across restart. A registry check that fences before writing a void defeats X10.

> Refuse contention immediately before migration writes with instance_busy{reason} (add to §18). Hold exclusion through verified child stop, including inherited locks across parent death. Admit only peer-authenticated bootstrap SQL. Keep target credentials with upms-backup and KMS access with isolated upmsd. Give workers SELECT on the registry only in addition to §3.2. On incompatible admission refuse schema_unsupported{reason} before recovery or work. On session loss fence, close all sessions and exit. Recheck at request admission and inside logged authorization before effects. With a live guard, incompatibility there writes §14.2's terminal void.

**F-A8-05 · Compatibility table.** An unknown step alongside a missing early step gets both MIGRATE and REJECT. An unrecorded hole can be a branch or lost metadata. Repeating every later row change can double-apply a step already present on a branch. A data-dependent failure such as 43 has no disposition. A replica can be configured during resynchronization without an active synchronous standby (§14.5).

> Reject first any unknown, altered, unfinished, missing-registry or unlisted history. Enumerate supported complete source registries by step and digest, including branch histories. For each archive load by its source mapping and apply exactly the missing transformations in dependency order, validating before publication. Refuse incompatible data atomically. Refuse in-place upgrade while replication is configured or resynchronizing. Route supported pre-40 histories to archive restore and unsupported histories to schema_unsupported.

**F-A8-06 · §14.2 and X10.** A restore-unresolved operation survives even a compatible start (§14.2(d)). An existing outcome needs completion, not re-execution. X10 drops the explicit live retry assertion and allows a refused start to truncate the log or a retry to recompute a matching answer.

> A schema-refused start changes neither store nor log. The next admitted start applies §14.2(a)–(d) and its outcome and disposition rules before serving.

> X10: For each live cut inspect the durable decision and receipt, retry by the same identity and require the stored error with no second effect. Across death compare log and outcomes before and after refusal. Exercise valid, narrowed, already committed and restore-contained entries. Require respectively one commit, forbidden void, completion without reapplication and continuing containment. Retry and restore each decided case and compare identities, decisions and effects.

**F-A8-07 · D3 scope.** A qualifying SQL plan on an enrolled instance is refused, bringing it under the first exception and potentially out of the second. A committed faulty upgrade now needs recovery even though its plan passed. D-218 pauses Gate B.

> Only a fresh supervised offline §5.4 single-transaction attempt on an unenrolled instance is exempt from D3 0.3, its profile prerequisite, Gate B allocations and the 14 December image route. Keep Gate B paused and refusing, including outstanding custody or attempt state. Preserve all existing obligations for those attempts. A failed check grants no alternative migration authority. Ordinary restore retains its own safeguards.

**F-A8-08 · T16(a) and V-54.** A product can retain rows but release blocked content, skip comparison on a clean plan, stall purge forever or lose an unlogged row and compare restore only to itself. Killing the client before commit and immediately retrying also misses loss of the mark on host restart. “Each unfit case” leaves the 44 branch indeterminate. “Every operation” includes voids.

> Run each supported history through the command, including 44 without 41/43 as success on valid data. Independently compare recovered schema, grants, registry and complete rows before startup with the source or clean target as appropriate. Crash between steps, at mark creation and removal and on both sides of durable commit. Exercise worker admission, contention and guard loss. Reject unknown and altered steps, a wrong schema with matching registry, a changed row and failed recovery proofs. Restore before first restart and after decisions against independent §14.4 outcomes, including missing references and containment. Kill mutants that skip validation or apply voids.
>
> V-54: Seed a real barrier, erased unit and pending purge with a survivor. Probe denial and survivor access on every admitted restart, abandonment, success and restore. Verify purge progress, original deadlines and overdue reporting. Kill an intact-row barrier bypass and a reset purge clock.

Pending purge and undecided entries can survive an atomic upgrade under these rules. Preserve §12.7's clock and Amendment 4's key limits through downtime. A purge near deadline can miss it during an unbounded download.

## Basis and limits

Reviewed UPMS_D4_0_85_Amendment_8_Draft_2_2026-12-24.md, SHA-256 `5b5d055a5c5b5474a7175a2a55eaf402bc480c03f7918abce5fbc921b022a2cb`. Its three parent hashes match. Read relevant portions of core 6.34 §§9.6, 12.4, 12.7, 14.2, D4 0.85 §§3.2, 5.4, 12–15, 18, 20, amendment and ratification records 1–6, evidence 1.89 rows and coverage, D3 0.3 and ratification, December 11 and 14 directions, M1–M6, D-218, semantic history, state report, trial, draft 1 review excerpts and closure review. Inspected src/upms/{upgrade.py,db/migrate.py,restore.py,daemon.py,cli.py} and selected SQL including 18, 30 and 41–45. Restore checks later step kinds by maximum version. Upgrade still refuses pending work. State and trial are unreviewed inputs. One candidate evaluated, Claude's second textual revision of the single-transaction design. No alternate build evaluated.

All material tool findings appear above. No agents. Reviewed reported realized outcomes only. Produced and ran none. Null envelope covers the reported small fixture interruptions and logical recovery observations only. No raw logs, deployed data, timing, power-loss, full-disk or mutant verification. Searched local semantic history and closure records for replay, deletion, barrier and recovery tensions, F-S1-04, F621-01 and SC-16C7-01. Found the D4/evidence startup conflict, the older retrieval equality objection and the worker-key issue addressed by Amendment 4. No applicable recorded challenge to accepted D1 1.22 or D2 1.18 found there. Branch-only ledgers outside the export, private deliberations and remote issues were beyond reach. No scientific or numerical premise decides this verdict.
