# UPMS increment 16c: D4 0.86 beside the program, piece CD (what piece CC did not reach in sections 14 and 15)

Date: 27 December 2026. Author: Claude (Opus 5.6). Governing method: SSDP 7.2.1.

**Status.** Reading by an agent of the same model family as the authors of the text and the program. This is not an independent review and accepts nothing.

**Result.** Two proven findings, both `should`. No `must`, no Serious Challenge. One broken call on a rare path was found again; it was already known and is repaired elsewhere (below). The physical branches were read, not run: their tests need Unix sockets, which the sandbox refuses.

**Inputs.** D4 0.86 sections 14.3, 14.4 (physical branches), 14.5 (full validation, test restore, backup worker) and 15 (clock and removal rules, rewrite before a base backup), and the program tree F167. The probes are in `tests/test_cd_probe.py` of this copy. They assert the behavior **as built**, so a repair must turn the two finding probes red.

**Deviation of this copy.** `src/upms/restore.py` line 1712 has the known repair `ops._operation_lock()`. F167 is unchanged and still holds the broken call. No other product file differs.

## Findings

### F-CD-01 · should · A scope-key version is recorded `destroyed` while a physical backup still holds it

- **Sentence.** D4 15, first item: "A superseded version is `retired` once nothing uses it and is destroyed when the last backup holding what it protected rotates".
- **Code.** `keys.destroy_scope_key` and `keys.reclaim_scope_wrappers` look at archive copies, archive staging, archive pins and unresolved restores. They do not look at `backup_inventory` rows of the other kinds (`base`, `wal_segment`, `key_inventory_snapshot`, `physical_residual`). `keys._retirement_ready`, for data and derived keys, does.
- **What happens.** With the online replica on, a base backup and its key snapshot carry the scope keys of their cut. After a rotation, `ArchiveOps.rotate_due` calls the reclaim. If no archive holds the old version, it is marked `destroyed` and removed from the KMS at once, up to 7 days before the last base that holds it rotates. The record then says that a key is gone while a recorded copy of it exists on the secondary node.
- **What does not happen.** By reading, no data is lost: a physical restore takes the scope keys from the snapshot of its base. The deletion states follow the data keys, which do wait for the physical copies.
- **Proof.** `PhysicalCopies.test_scope_key_version_is_destroyed_while_a_base_holds_it`: a current `base` and a current `key_inventory_snapshot` row cover the version, the scope key is rotated, and `destroy_scope_key` answers `destroyed`, `kms_removed: true`, with no reason to defer. The rows are inserted by the probe; no real base backup was made.
- **Known before?** README I-63 states the rule for archives only and names no exception for physical backups. No earlier report was found.
- **Smallest repair.** Defer with a reason (for example `physical_copies`), in both functions, while a non-archive row without `exit_basis` may cover a position at which the version was in use.

### F-CD-02 · should · A search does not count an index part that the KMS kept shut

- **Sentence.** D4 10.5: "`coverage` with every R4 dimension", availability among them. D4 15: "Reads that need such an unwrap return `payload_unavailable{reason:kms}`" and "Missing search work stays unevaluated".
- **Code.** `search.AVAILABILITY_REASONS` lists `key` and `key_deadline`, but not `kms`. `_group_skipped` counts only the listed reasons.
- **What happens.** The KMS does not answer for the key of one embedding part, and answers again for the rest of the search. The answer names the part under `skipped` with reason `kms`, but `availability.unavailable_parts` says `value: 0, status: exact`. With an absent key in place of an outage the same part gives 1. A reader who takes the count alone is told that nothing was unavailable.
- **Limits.** In a lasting outage the search should be refused as a whole, since its plan and answer cannot be sealed; this is by reading. So the case needs a short outage. By reading, an E1 or E2 part whose key version is older than the scope's current one takes the same path.
- **Proof.** `KmsAway.test_parts_that_the_kms_keeps_shut_are_not_counted`, through the registered search with a KMS that refuses that one part. The query vector is a stand-in.
- **Known before?** The stated search availability limit (F-SWSR6-01 and -02) covers other cases. No earlier report was found.
- **Smallest repair.** Add `kms` to `AVAILABILITY_REASONS`.

## Broken calls on rare paths

A script compared every call in `src/upms` with the signature of what it calls, for module functions, classes, imports and receivers with a type hint. It found one wrong call: `restore.py` line 1712, `ops._operation_lock(request_id=nid)`, on the path of `--reissue`. This is the known one, repaired in P81 and P82, and is not counted as a finding. The script proves nothing for calls through `*args` or `**kwargs`, for callbacks held in attributes, or for receivers without a type hint.

The operations that a read-only restore transfer may ask of the backup worker (`names`, `head`, `fetch`, `verify`) were compared by hand with what restore and the upgrade's fallback look ask. They agree.

## Sections

"Conforms" means: no deviation found by reading the code named here. It does not mean that every sentence was tested. No existing regression test was run for this piece.

| Section | State | How checked |
| --- | --- | --- |
| 14.3 Replica and outages | conforms, by reading | `replica.py`, `replica_log.py`, `mirror.py` read in full; `_check_replica` and `protection` in `daemon.py`. Nothing run. The callers of the log copy in `daemon.py` were not followed |
| 14.3 Base backups, log segments, rotation | conforms, by reading, except F-CD-01 | `replica_backup.py` read in full |
| 14.4 Promotion and physical restore | conforms, by reading | `physical_restore.py` and `restore_command.py` read in full. One limit: a base older than a migration that adds a filled column to `key_inventory` is refused (`verification_failed`). The present migrations give this only for a base older than schema 39 |
| 14.4 Proof of the latest position, disable marker, coverage | conforms, by reading | `disable_marker.py`, `restore_coverage.py` read in full; `restore.py` lines 1 to 1320, 1420 to 1592 and 1590 to 1760 |
| 14.5 Full validation, test restore | conforms, by reading | `archive.py` lines 480 to 1590; the manifest rules compared with what `backup.protection` writes. `decision_closed_prefix` was not read |
| 14.5 Backup worker | conforms, by reading | `backup_worker.py`, `backup_work.py` read in full |
| 15 Scope-key and data-key custody | F-CD-01; the rest conforms | `keys.py` read in full; probe |
| 15 Rewrite before a base backup | conforms | `_physical_rewrite` and migration 0040 read; `PhysicalCopies.test_the_rewrite_before_a_base_runs_on_the_present_schema` shows that it runs and answers true. That the old pages are gone was not measured |
| 15 Clock and removals in search | F-CD-02; the rest conforms, by reading | `search.py`: the execution, the search entry and the coverage parts, not the whole file; parts of `similarity.py`, `lexical.py`, `e2.py` and `index.py`; `segment_cache.py` in full |
| 15 Clock and removals in index jobs and workers | conforms, by reading | `worker.py` read in full; `index_jobs.py` from line 95; the index operations of `daemon.py`; the removals of `deletion.py` and `purge.py` that withdraw staged parts; `deferred_language.py` from line 120 |
| 15 Clock in upgrade | conforms, by reading, in the parts read | `upgrade_fallback.py` from line 60, `upgrade_in_place.py` from line 100, the payload check of `upgrade_source.py` and the refusal rule of `upgrade.py`. `upgrade_capture.py`, `upgrade_image.py` and the rest of `upgrade.py` were only searched for their key use |
| 15 Clock in other holders | **not reached** | `label_index.py`, `language_worker.py`, renderings, hubs and stored plans |

## Required answers

- **Material findings.** F-CD-01 and F-CD-02. The call check reported one more defect, the known call in `restore.py`. No agents were launched.
- **Realized results.** Three small local tests on a throw-away database, last run together, all passed in 27.5 s. For the two findings a pass confirms the deviation. Null envelope: in the parts marked as read, nothing else was seen; this holds for reading only, not for behavior under faults, timing or a real secondary node. The parts marked as not reached or not read carry no statement.
- **Variants.** None was evaluated or selected. The two finding probes were first run with printed results and then turned into assertions of the same results; the third was split from the first.
- **D1 and D2 authority.** No judgment here relies on it, so no recorded tensions of it were searched. For earlier reports of the two findings, the active workplans and the program's README were searched by keyword, and none was found. The project history, the archived workplans and outside issue homes were not searched.
