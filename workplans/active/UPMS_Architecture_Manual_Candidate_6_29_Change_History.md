# UPMS Architecture Manual, Change History A.39 (Candidate 6.28 → 6.29)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.29 repairs Astra's NO-PASS of core 6.28 (`UPMS_Core_6_28_Astra_Review.md`) under the owner's delegation (D-147). Retrieval annex 6.28 is unchanged. Read with A.37 and A.38, it gives the change from the accepted core 6.26.

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| **SC628-01** | Under containment, no processor is invoked on a scope's content, whether local or not, until that scope's restore review approves its exact processor bindings; locality does not establish eligibility (§7.4). The restore's index rebuild runs only where it is deterministic and inside the core. A rebuild that needs a processor, such as a similarity index, waits for the review, and execution coverage names the tier as unavailable. "Rebuild" in the list of running components is narrowed to deterministic rebuilds. T176 adds both a local and a nonlocal revoked processor, with indexes absent from the archive. | §12.7, T176 |
| **F628-02** | Every restore from an archive adds one **unresolved-copy entry**: archives UPMS may have written after the archive's cut, on targets the restored inventory may not know. For content that existed before the restore, the entry blocks `managed_complete` and `complete` until the owner reconciles it, either by naming every target used since the archive or by attesting that there were none. T177 adds the lost-inventory trajectory. | §12.7, T177 |
| **F628-03** | T178's first warning condition now matches §12.7: no online replica and no verified off-machine archive. A healthy online-only deployment is added as a negative control. | T178 |
| **F628-04** | §1's summary of revision 6.28 now says that T04 and T13 scope their preservation guarantees to proven restores, while annex R12 and T156 distinguish proven recovery from acknowledged, contained unproven recovery. | §1 |

**Predecessor tensions:** A.37's assessments, as A.38 corrected them, stand unchanged (assessed by Claude, AI, Opus 5.5; proposed until acceptance).

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_28.md` | `1f193ff5ae8cb3caf8ff0d118057b668dd638b362c52de8795b62d8440f6bbc0` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |

## Edits

### A.39.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.28)
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.29)
````

### A.39.2 §1 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.28;
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.29;
````

### A.39.3 §1 summary of 6.28

Was:

````text
- retrieval annex 6.28 and tests T04 and T13 are scoped to proven restores (SC627-03);
````

Now:

````text
- tests T04 and T13 scope their preservation guarantees to proven restores, and retrieval annex 6.28 (R12, T156) distinguishes proven recovery from acknowledged, contained unproven recovery (SC627-03);
````

### A.39.4 §1 revision 6.29

Was:

````text
Its edits are in change history A.38 (`UPMS_Architecture_Manual_Candidate_6_28_Change_History.md`). The review package (D-56) is:
````

Now:

````text
Its edits are in change history A.38 (`UPMS_Architecture_Manual_Candidate_6_28_Change_History.md`). **Revision 6.29** repairs Astra's NO-PASS of 6.28 (`UPMS_Core_6_28_Astra_Review.md`). Under containment, no processor, local or not, is invoked before the scope's restore review approves its bindings (SC628-01). Every restore from an archive adds an unresolved-copy entry (F628-02). T178 and the §1 summary are corrected (F628-03, F628-04). Its edits are in change history A.39 (`UPMS_Architecture_Manual_Candidate_6_29_Change_History.md`). The review package (D-56) is:
````

### A.39.5 §12.7 containment: processors and rebuild

Was:

````text
    - Processor eligibility on every scope is narrowed to the instance's local processors, so nothing goes to a processor that a lost narrowing removed.
    - No new UPMS derivation runs, except the restore's own rebuild of indexes (retrieval annex R12).
    - Components that only commit, log, purge, rebuild or back up keep running.

````

Now:

````text
    - No processor is invoked on a scope's content, local or not, until the scope's restore review approves its exact processor bindings. Locality does not establish eligibility (§7.4), and a removal inside the interval may have been lost.
    - No new UPMS derivation runs. The restore's own rebuild of indexes (retrieval annex R12) runs only where it is deterministic and inside the core, such as E0, and E1 where its tokenization uses no processor. A rebuild that needs a processor, such as a similarity index, waits for the review, and meanwhile execution coverage names the tier as unavailable.
    - Components that only commit, log, purge, back up or rebuild deterministically keep running.

````

### A.39.6 §12.7 restore review: bindings

Was:

````text
For each scope, the tenant owner confirms or changes its configuration: processor eligibility, grants, restriction tags, quarantines and blocks.
````

Now:

````text
For each scope, the tenant owner confirms or changes its configuration: processor eligibility, with the exact processor bindings that any rebuild or derivation on the scope will use; grants; restriction tags; quarantines; and blocks.
````

### A.39.7 §12.7 unresolved-copy entry

Was:

````text
When no copy is listed, the deletion is `managed_complete`.
````

Now:

````text
Every restore from an archive also adds one **unresolved-copy entry**: archives that UPMS may have written after ⟨archive time⟩, on targets the restored inventory may not know. For content that existed before the restore, this entry stays listed in deletion status, and blocks `managed_complete` and `complete`, until the owner reconciles it. The owner either names every target used since the archive, whose copies are then listed and leave as above, or attests that there were none.

When no copy is listed, the deletion is `managed_complete`.
````

### A.39.8 T176

Was:

````text
| T176 | Unproven restore. After the newest archive, delete a record, revoke a grant, remove a processor from a scope's eligibility and record an objection; then lose the machine and its log, and restore the archive. The restore stays closed until the owner acknowledges, and the owner is first told that deleted content may return and restrictions may be lost. After acknowledgment, the restore record names the interval as unproven, and coverage lines and "as held then" reads name it. Every earlier session ends, and every authority other than the tenant owner's is suspended. The removed processor receives nothing, since eligibility is narrowed to local processors, and no new derivation runs except the index rebuild. A scope returns to ordinary service only through its restore-review revision. The same restore with a surviving local log is proven: the deletion stays in force, and the revocation, the narrowing and the objection survive. Later slices add a lost quarantine, a lost oversight entitlement and a review-chair role |

````

Now:

````text
| T176 | Unproven restore, from an archive without derived indexes. After that archive: delete a record, revoke a grant, remove a nonlocal processor and a local embedding processor from a scope's eligibility, and record an objection. Then lose the machine and its log, and restore the archive. The restore stays closed until the owner acknowledges, and the owner is first told that deleted content may return and restrictions may be lost. After acknowledgment, the restore record names the interval as unproven, and coverage lines and "as held then" reads name it. Every earlier session ends, and every authority other than the tenant owner's is suspended. Before the scope's review, neither removed processor is invoked: the local one is not invoked even though nothing would cross the network, so the similarity index stays unbuilt and is reported unavailable, while E0 serves. No new derivation runs. A scope returns to ordinary service only through its restore-review revision, which names the processor bindings used afterwards. The same restore with a surviving local log is proven: the deletion stays in force, and the revocation, both narrowings and the objection survive. Later slices add a lost quarantine, a lost oversight entitlement and a review-chair role |

````

### A.39.9 T177

Was:

````text
| T177 | Archives and deletion. After a deletion, `purged_live` lists the single copy, the dated copies, the provider-held copies and any copy on an unreachable target, each with how it leaves. The deletion trigger's verified replacement removes the single copy. A provider-held copy leaves as "expired by the provider's stated policy, not verified", and an unreachable copy leaves only on the owner's attestation. With nothing listed, the deletion is `managed_complete` and carries the standing line about untracked copies. It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed |

````

Now:

````text
| T177 | Archives and deletion. After a deletion, `purged_live` lists the single copy, the dated copies, the provider-held copies and any copy on an unreachable target, each with how it leaves. The deletion trigger's verified replacement removes the single copy. A provider-held copy leaves as "expired by the provider's stated policy, not verified", and an unreachable copy leaves only on the owner's attestation. With nothing listed, the deletion is `managed_complete` and carries the standing line about untracked copies. It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. **Lost inventory:** archive A holds X; afterwards UPMS adds target B and writes an archive holding X there; the machine is lost, A is restored, and X is deleted. After cleanup of every target A knows, the unresolved-copy entry keeps X from `managed_complete` and `complete` until the owner names B, whose copy is then listed and removed, or attests that no target was added |

````

### A.39.10 T178

Was:

````text
| T178 | Protection statement and switching. Enabling and disabling each method is recorded, and the statement matches its row in §12.7 in each configuration, an owner-declared sync folder included. It warns, without blocking work, in three cases: no verified off-machine archive exists (including when the first upload fails verification); the newest one is older than twice its period; or the latest attempt failed, shown with the last success. With the online replica unreachable, disabling it lets commits continue under a weakened statement, and re-enabling resynchronizes before the statement returns |

````

Now:

````text
| T178 | Protection statement and switching. Enabling and disabling each method is recorded, and the statement matches its row in §12.7 in each configuration, an owner-declared sync folder included. It warns, without blocking work, in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. **Negative control:** a healthy, synchronized online replica with archives disabled and no failed attempt raises no warning. With the online replica unreachable, disabling it lets commits continue under a weakened statement, and re-enabling resynchronizes before the statement returns |

````

### A.39.11 Appendix B, revision 6.29

Was:

````text
the author read §7.3.1 (principals) and the retrieval annex R11, R12 and T156.
````

Now:

````text
the author read §7.3.1 (principals) and the retrieval annex R11, R12 and T156.
- **Revision 6.29:** the same author's repair of Astra's review of 6.28, fitted to the existing text; it needs an independent check. For it, the author read §7.4 (processors).
````
