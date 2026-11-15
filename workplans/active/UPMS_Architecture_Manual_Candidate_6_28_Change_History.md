# UPMS Architecture Manual, Change History A.38 (Candidate 6.27 → 6.28)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.28 repairs Astra's NO-PASS of core 6.27 (`UPMS_Core_6_27_Astra_Review.md`) under the owner's delegation (D-147). It also takes retrieval annex 6.28 (change history A.38R, `UPMS_Architecture_Manual_Candidate_6_28_Annex_Retrieval_Scale_Change_History.md`). Read with A.37, it gives the change from the accepted core 6.26.

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| **SC627-01** | An unproven restore opens contained. Until a per-scope restore review, only the tenant owner is served, through direct reads and agent sessions granted after review. Contained means: every earlier session ends; every authority other than the owner's is suspended (grants, entitlements, oversight, administrator and review-chair roles, agent principals, and disclosing component roles); processor eligibility is narrowed to local processors; and no new derivation runs except the restore's index rebuild. Before acknowledging, the owner is told that restrictions may be lost. A suspended authority returns only through a recorded review revision. | §4.3, §12.7, §13, §15 (D1, B1), T176 |
| **SC627-02** | New state `managed_complete`: every copy UPMS wrote has left, and the way each left is named (verified removal, provider-policy expiry shown as unverified, or owner attestation). `complete` needs one of two things: no archive was written while the content existed, or the owner attests that no outside copy remains. Until then a standing line names untracked copies. A copy whose retention the provider binding cannot state stays listed until the owner attests. | §12.4 table, §12.7, §15 (B1), T177; annex R11 |
| **SC627-03** | Annex 6.28: R12 item 1 admits minimum service after an unproven restore only after the owner's acknowledgment and under containment, and T156 is scoped to match. T04 and T13 hold for proven restores, and T176 covers the unproven case. A replica whose replication was disabled before the loss proves nothing later than the disable (Astra §4). | §1 (annex binding), §12.7, T04, T13; annex R12, T156 |
| **F627-04** | The status warns in three cases: no verified off-machine archive exists (owner-declared copies do not count), the newest one is older than twice its period (an author-proposed threshold), or the latest attempt failed (shown with the last success). The schedule is an attempt cadence, and owner-declared targets get their own row in the protection statement. | §12.7, T178 |
| Astra §4: recovery-key mechanism | Archives are written unattended without the secret that reads them, for example under a public key whose private half only the owner holds. | §12.7 |
| Astra §4: authority | `configure_backup`, `restore_archive`, acknowledgment and `review_restore` are the tenant owner's alone. Automatic archives run under the backup component role. | §4.3, §12.7 |
| Astra §4: sealed custody | The recovery key's custodians are inside the trusted-operator boundary, and restored in-product sealed access still follows the anonymous-review annex. | §12.7 |
| Astra §5: D-150 | Unresolved operations found by a restore are contained, never decided `void`. | §12.7 |
| Astra §7: D2 assessment | Corrected below. | This header |

**Predecessor tensions, corrected** (assessed by Claude, AI, Opus 5.5; proposed until this revision's acceptance considers them). A.37's assessments stand, with three corrections:
- **D2 1.11 is applicable, not inapplicable.** Restored and rebuilt summaries keep D2 §3.4's coverage and version conditions, and eligibility precedes approximate retrieval (D2 §5.2). Both are preserved: a restore rebuilds through annex R12, and the eligibility predicate of annex R5 applies on every path, including under containment.
- **R-14, F62-07, U1 to U3:** their closure premise (synchronous recovery of every restrictive control) holds only for proven restores. For unproven restores the new disposition is containment plus disclosure (SC627-01, SC627-03).
- **R64-04:** applicable. Archives and provider-held copies are added copy surfaces under the same erasure obligations.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_27.md` | `6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28.md` | `1f193ff5ae8cb3caf8ff0d118057b668dd638b362c52de8795b62d8440f6bbc0` |

## Edits

### A.38.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.27)
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.28)
````

### A.38.2 §1 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.27;
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.28;
````

### A.38.3 §1 revision 6.28

Was:

````text
No other rule changes (change history A.37, `UPMS_Architecture_Manual_Candidate_6_27_Change_History.md`). The review package (D-56) is:
````

Now:

````text
No other rule changes (change history A.37, `UPMS_Architecture_Manual_Candidate_6_27_Change_History.md`). **Revision 6.28** repairs Astra's NO-PASS of 6.27 (`UPMS_Core_6_27_Astra_Review.md`):
- an unproven restore opens contained, serving only the tenant owner through local processors until a restore review (SC627-01);
- deletion distinguishes `managed_complete` from `complete`, and `complete` requires that no untracked copy can hold the content (SC627-02);
- retrieval annex 6.28 and tests T04 and T13 are scoped to proven restores (SC627-03);
- the warning covers a missing or failed verified off-machine archive (F627-04).

Its edits are in change history A.38 (`UPMS_Architecture_Manual_Candidate_6_28_Change_History.md`). The review package (D-56) is:
````

### A.38.4 §1 annex binding

Was:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md`, revision 6.26 of the annex of 6.21, changed only in T148)
````

Now:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md`, revision 6.28 of the annex of 6.21, changed only in T148 (6.26) and in R11, R12 item 1 and T156 (6.28))
````

### A.38.5 §1 annex revision

Was:

````text
the retrieval-and-scale annex is revision 6.26, changed only in T148.
````

Now:

````text
the retrieval-and-scale annex is revision 6.28, changed only in T148 (6.26) and in R11, R12 item 1 and T156 (6.28).
````

### A.38.6 §4.3 backup operations

Was:

````text
| `configure_backup`, `create_archive`, `restore_archive`, `test_restore` | Tenant owner or administrator in administrator mode; a restore also needs the archive's recovery key, and an unproven restore needs the tenant owner's acknowledgment (§12.7) | Admin role | Core (configuration revision, archive manifest, restore record) |
````

Now:

````text
| `configure_backup`, `create_archive`, `restore_archive`, `test_restore`, `review_restore` | `configure_backup`, `restore_archive` (with the archive's recovery key), the acknowledgment of an unproven interval and `review_restore`: the tenant owner in administrator mode. `create_archive` and `test_restore`: the tenant owner or an administrator in administrator mode. Automatic archives run under the backup component role, bound to the owner's configuration (§12.7) | Admin role; backup component role for automatic archives | Core (configuration revision, archive manifest, restore record, restore-review revision) |
````

### A.38.7 §12.4 deletion states

Was:

````text
| complete | The last listed backup has rotated or been verifiably purged |
````

Now:

````text
| managed_complete | Every copy UPMS wrote has left, and the way each left is named (§12.7); untracked copies may remain, and the status says so |
| complete | The last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content (§12.7) |
````

### A.38.8 §12.7 automatic archives

Was:

````text
and each change is a recorded configuration revision (§14.2). The two methods may be used together:
````

Now:

````text
and each change is a recorded configuration revision (§14.2). Automatic archives run under the backup component role, bound to that configuration. The two methods may be used together:
````

### A.38.9 §12.7 recovery key

Was:

````text
UPMS keeps only what it needs to check that a presented key is the right one.
````

Now:

````text
UPMS writes archives unattended without holding the secret that reads them: for example, their keys are wrapped under a public key whose private half only the owner holds.
````

### A.38.10 §12.7 attempt cadence

Was:

````text
An event trigger is best-effort: a crash or power loss runs none, so the periodic schedule bounds the loss.
````

Now:

````text
An event trigger is best-effort: a crash or power loss runs none. The schedule is an attempt cadence; what bounds the loss is the newest verified off-machine archive, whatever the schedule.
````

### A.38.11 §12.7 protection rows

Was:

````text
| Archive with a target off this machine | Loss of this machine, up to the newest verified off-machine archive |
````

Now:

````text
| Archive with only owner-declared off-machine targets, such as a sync-client folder | As the owner declared, unverified by UPMS | Unknown to UPMS; shown as declared |
| Archive with a verified off-machine target | Loss of this machine, up to the newest verified off-machine archive |
````

### A.38.12 §12.7 warning

Was:

````text
The status warns, and the tenant owner's session-start orientation carries one warning line, in two cases: no off-machine method is enabled, or the newest verified off-machine archive is older than twice its period. The warning never blocks work.
````

Now:

````text
The status warns, and the tenant owner's session-start orientation carries one warning line, in three cases:
- no online replica is enabled and no verified off-machine archive exists (an owner-declared copy does not count);
- the newest verified off-machine archive is older than twice its period (an author-proposed threshold, set in the profile);
- the latest attempt on a target failed, in which case the status shows both the failure and the last verified success.

The warning never blocks work.
````

### A.38.13 §12.7 proven and unproven restore

Was:

````text
- **Proven position.** When the restore can prove that it holds the latest position, it proceeds as §12.4 states.
- **Unproven position.** When it cannot (this machine is lost, and no log copy newer than the archive survives), it stays closed until the owner acknowledges the **unproven interval**. Before acknowledging, the owner is told that content deleted inside the interval may return and can be deleted again.
  - The restore record then names the interval as unproven.
  - Every coverage line and "as held then" read that the interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".
  - Every session, and every grant to a principal other than the tenant owner, is suspended until the owner reviews it, since a revocation inside the interval may be lost.

````

Now:

````text
- **Proven position.** When the restore can prove that it holds the latest position, it proceeds as §12.4 states. A replica's head proves the latest position only if replication stayed enabled up to the loss. After the replica was disabled, its head proves nothing later than the disable until it has resynchronized.
- **Unproven position.** When the restore cannot prove it (this machine is lost, and no log copy newer than the archive survives), it stays closed until the owner acknowledges the **unproven interval**. Before acknowledging, the owner is told two things: content deleted inside the interval may return, and restrictions made inside it may be lost (revocations, processor narrowing, quarantines, restriction tags and blocks).
  - The restore record then names the interval as unproven.
  - Every coverage line and "as held then" read that the interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".
  - **Contained opening.** Until the restore review below, the instance serves only the tenant owner: through the owner's direct reads, and through agent sessions granted after the review of their scope.
    - Every session from before the restore ends.
    - Every authority other than the tenant owner's own is suspended. This covers grants, other principals' own-record and oversight entitlements, administrator and review-chair roles, agent principals, and the component roles of workers that send content to a processor or release it outside the instance.
    - Processor eligibility on every scope is narrowed to the instance's local processors, so nothing goes to a processor that a lost narrowing removed.
    - No new UPMS derivation runs, except the restore's own rebuild of indexes (retrieval annex R12).
    - Components that only commit, log, purge, rebuild or back up keep running.
  - **Restore review.** For each scope, the tenant owner confirms or changes its configuration: processor eligibility, grants, restriction tags, quarantines and blocks. The owner may also re-apply restrictions or deletions they recall from the interval. Each confirmation is a recorded revision citing the restore. A suspended authority returns only through such a revision, and a scope not yet reviewed stays contained.

````

### A.38.14 §12.7 unresolved operations

Was:

````text
- **Test restore.** A test restore checks an archive in an isolated scratch instance that never serves and never changes the live instance.

````

Now:

````text
- **Test restore.** A test restore checks an archive in an isolated scratch instance that never serves and never changes the live instance.
- **Unresolved operations.** Log entries that a restore finds unresolved follow restore's own rule (D-150): they are contained (`restore_unresolved`) and never decided `void`.

````

### A.38.15 §12.7 archives and deletion

Was:

````text
**Archives and deletion.** Archives are backups under §12.4. `purged_live` lists every copy UPMS wrote that may hold the content, with when it leaves:
- a single copy, at its next verified replacement;
- a dated copy, when it rotates out;
- a provider-held copy, when the provider's stated retention passes;
- a copy on a target UPMS can no longer reach, when the owner confirms it destroyed.

`complete` is reached only when no copy is listed. Copies that the owner made outside UPMS's targets are not tracked, and deletion status says so. For that reason, once archives have been enabled, tombstones are kept for the life of the instance (§14.2).

````

Now:

````text
**Archives and deletion.** Archives are backups under §12.4. `purged_live` lists every copy UPMS wrote that may hold the content, with how each one leaves:
- a single copy, by its next verified replacement;
- a dated copy, by verified removal when it rotates out;
- a provider-held copy, when the provider's stated retention passes, shown as "expired by the provider's stated policy, not verified"; a copy whose retention the target's binding cannot state stays listed until the owner attests that it is removed;
- a copy on a target UPMS can no longer reach, by the owner's attestation that it is destroyed.

When no copy is listed, the deletion is `managed_complete`. It becomes `complete` only when no untracked copy can hold the content: either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. Until then, deletion status carries the standing line "copies of archives made outside UPMS's targets may still hold it". For the same reason, once archives have been enabled, tombstones are kept for the life of the instance (§14.2). They stay payload-free (§12.4).

````

### A.38.16 §12.7 key custody

Was:

````text
and no more; this is stated at enablement.
````

Now:

````text
and no more; this is stated at enablement. The recovery key's custodians are inside the trusted-operator boundary of §14.3, and restored in-product access to sealed attribution still follows the anonymous-review annex.
````

### A.38.17 §13 restore row

Was:

````text
opens only on the owner's acknowledgment of the unproven interval, with grants suspended and the interval disclosed (§12.7) |
````

Now:

````text
opens only on the owner's acknowledgment of the unproven interval, contained until the restore review, with the interval disclosed (§12.7) |
````

### A.38.18 §15 D1

Was:

````text
after an unproven restore, the interval is disclosed and grants are suspended (§12.7)
````

Now:

````text
after an unproven restore, the interval is disclosed and the instance stays contained until the restore review (§12.7)
````

### A.38.19 §15 B1

Was:

````text
a restore from an archive is complete to its cut and proves its log position or discloses its unproven interval; deletion status lists every copy UPMS wrote |
````

Now:

````text
a restore from an archive is complete to its cut and either proves its log position or discloses its unproven interval and opens contained; deletion status lists every copy UPMS wrote, and `complete` is never reported while an untracked copy may hold the content |
````

### A.38.20 T04 scope

Was:

````text
removed spans and old UPMS-derived representations never return |
````

Now:

````text
removed spans and old UPMS-derived representations never return. This holds for a restore that proves its log position; an unproven restore is covered by T176 |
````

### A.38.21 T13 scope

Was:

````text
and its retry commits once (D-84; R64-04) |
````

Now:

````text
and its retry commits once (D-84; R64-04). Every guarantee above that a deletion, a control or an objection survives holds for a restore that proves the latest position (§12.7); a restore that cannot is covered by T176 instead. A replica whose replication was disabled before the loss proves no position later than the disable |
````

### A.38.22 T176

Was:

````text
| T176 | Unproven restore. After the newest archive, delete a record, revoke a grant and record an objection; then lose the machine and its log, and restore the archive. The restore stays closed until the owner acknowledges, and the owner is first told that deleted content may return. After acknowledgment, the restore record names the interval as unproven, and coverage lines and "as held then" reads name it. Every session, and every grant to a principal other than the tenant owner, is suspended. The same restore with a surviving local log is proven: the deletion stays in force, and the revocation and the objection survive |

````

Now:

````text
| T176 | Unproven restore. After the newest archive, delete a record, revoke a grant, remove a processor from a scope's eligibility and record an objection; then lose the machine and its log, and restore the archive. The restore stays closed until the owner acknowledges, and the owner is first told that deleted content may return and restrictions may be lost. After acknowledgment, the restore record names the interval as unproven, and coverage lines and "as held then" reads name it. Every earlier session ends, and every authority other than the tenant owner's is suspended. The removed processor receives nothing, since eligibility is narrowed to local processors, and no new derivation runs except the index rebuild. A scope returns to ordinary service only through its restore-review revision. The same restore with a surviving local log is proven: the deletion stays in force, and the revocation, the narrowing and the objection survive. Later slices add a lost quarantine, a lost oversight entitlement and a review-chair role |

````

### A.38.23 T177

Was:

````text
| T177 | Archives and deletion. After a deletion, `purged_live` lists the single copy, the dated copies, the provider-held copies with their stated retention, and any copy on an unreachable target. The deletion trigger's verified replacement removes the single copy from the list. `complete` is reached only when nothing is listed, and the status says that copies made outside UPMS's targets are not tracked |

````

Now:

````text
| T177 | Archives and deletion. After a deletion, `purged_live` lists the single copy, the dated copies, the provider-held copies and any copy on an unreachable target, each with how it leaves. The deletion trigger's verified replacement removes the single copy. A provider-held copy leaves as "expired by the provider's stated policy, not verified", and an unreachable copy leaves only on the owner's attestation. With nothing listed, the deletion is `managed_complete` and carries the standing line about untracked copies. It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed |

````

### A.38.24 T178

Was:

````text
| T178 | Protection statement and switching. Enabling and disabling each method is recorded, and the statement matches its row in §12.7 in each configuration. It warns, without blocking work, when no off-machine method is enabled or the newest off-machine archive is older than twice its period. With the online replica unreachable, disabling it lets commits continue under a weakened statement, and re-enabling resynchronizes before the statement returns |

````

Now:

````text
| T178 | Protection statement and switching. Enabling and disabling each method is recorded, and the statement matches its row in §12.7 in each configuration, an owner-declared sync folder included. It warns, without blocking work, in three cases: no verified off-machine archive exists (including when the first upload fails verification); the newest one is older than twice its period; or the latest attempt failed, shown with the last success. With the online replica unreachable, disabling it lets commits continue under a weakened statement, and re-enabling resynchronizes before the statement returns |

````

### A.38.25 §18.2 D-163 row

Was:

````text
| §12.4, §12.7, §13, §14.2, B1, T13, T174 to T179 |
````

Now:

````text
| §4.3, §12.4, §12.7, §13, §14.2, B1, T04, T13, T174 to T179; annex R11, R12, T156 |
````

### A.38.26 Appendix B, revision 6.28

Was:

````text
D1 1.22 and D2 1.11, searched for restore and deletion rules.
````

Now:

````text
D1 1.22 and D2 1.11, searched for restore and deletion rules.
- **Revision 6.28:** the same author's repair of Astra's review of 6.27, fitted to the existing text. It needs an independent check. For it, the author read §7.3.1 (principals) and the retrieval annex R11, R12 and T156.
````
