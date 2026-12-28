# UPMS increment 16c · P106

28 December 2026 · SSDP 7.2.1 · Implementation evidence for D-249 point 9. Amendment 7 draft 3 matches the owner's SHA-256
`cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21`. Checked the loaded authority hashes. D4 §12.6, core §12.7,
T177, W-123 and C-12.6-37 apply.

**SERIOUS CHALLENGE · F-P106-01 · D3.** Fixture standby identity comes from its configured endpoint and database. Reassigning
that endpoint to another server can alias two standbys. A repository location can likewise be reused. A live binding needs a
persistent identity for the actual storage instance. P35S already recorded the same-address tension. F-RP94-01 remains open
for live deployment. F-CK-01's earlier exits need separate reconciliation.

**SERIOUS CHALLENGE · F-P106-02 · D4 §§14.1–14.4.** A restore from an archive and log that both precede the record of a
replacement cannot name a target seen only in the lost history. Restore warnings cover the gap. The rejected standalone frame
conflicted with §14.2. The delivered variant carries binding history on ordinary operations. Complete accounting beyond that
prefix needs an independently durable record of the binding.

## Change and schema 50 contract

An epoch records the targets bound at a canonical position and on a restore history. Mirror identity uses the device and inode
of its pinned staging and object directories. The cut excludes later units from a former mirror on the same history. For a
staged replacement the predecessor supplies the earliest possible position (F-P106-03). A former standby can still receive WAL
after the switch, so its upper bound is unknown. An unknown unit position remains eligible. A former repository with an
incomplete restored catalog carries an unknown hold.

The initial enable can record a binding with its logged settings revision. Later binding epochs are canonical and travel as
content-free metadata on the next ordinary logged operation. Replay re-establishes them from that field. Each deletion's
surface evidence carries the target and epoch. A verified purge on a returned target can cover its earlier custody. The owner
answer addresses one listed copy and a repeated answer under a new request records it once. An unknown copy ID is refused.

`deletion_status` shows the copy, its target, coverage and exit. Backup inventory shows target epochs and physical artifacts
with their repository identities. Owner `status.former_secondary_targets` shows former bindings. A recovery-log endpoint is
shown as content-free. WAL segments and physical bases keep their own inventory rows, and publication, rotation and physical
restore use the repository that owns the row.

Removed the name-only replacement of purge proofs and the no-disable early exit when a former target has returned. Schema 50
creates empty `canonical.secondary_binding` and adds nullable `backup_inventory.secondary_target`. The preceding rows retain
their values. Source changes total +496/−87 lines, including +19/−0 for the generated schema contract.

## Evidence

Whole modules passed. `test_p106` (7), `test_replica` (100), `test_migrate` (17), `test_upgrade_one_transaction` (35),
`test_recovery_log` (36) and `test_objectstore` (28). The physical corruption-cut case passed on retry. PostgreSQL used TCP
and the log copy used short Unix sockets. The environment was one level above the supplied relative path. Logs are in
`scratch/logs/`.

**Open · F-P106-04 · Private source-stage profile.** The build-49 pin refuses the schema-50 route as
`recovery_profile_unavailable`. `SourceVersionStage` and `test_upgrade_source` passed 31 tests in the isolated build-50 probe.
Both profiles refused `test_capture_admits_catalog_before_reading_cut` at `socket_path`. Its image checks did not run. The
broader image trial stopped after the same class of refusal. The pin stays at 49.

Earlier checks. `test_T84_unidentified_physical_files_hold_until_absence_is_verified` expects the original repository identity
under “Proof applies to its target alone.” `test_version_and_tables` includes the epoch table. U1 and U3 compare the earlier
row values across a new empty table and null column. U3 adds predecessors 48 and 49.

Earlier faults. `c15b_keys_at_next_cut` rebinds the V-16 same-cut witness to repository-specific publication.
`c15b_r2_pre_enable_deletion_lists_mirror` tests the “may have received” exclusion. `p42r_a_disable_during_the_look_is_missed`
keeps the §14.5 resynchronization fence. `p94_reenable_misses_prior_batch` now defeats the epoch-aware batch revisit.

Variants and limits. Two implementation variants from P94's copy accounting, with the standalone frame discarded and the
operation field retained. W-123 exercised two mirror and two physical standby switches, a scheduled deletion across two
switches and a return, a redaction staged across the cut, both archive cuts, a base and WAL in the former repository, and
replacement of the content-free log endpoint. Five new faults failed at the intended checks.
`p106_replacement_erases_history`, `p106_replacement_gets_old_credit`, `p106_stage_assumed_committed`,
`p106_old_rotation_by_name` and `p106_replay_ignores_binding`. Four earlier faults failed assertions. The V-16 cut fault
failed at the shared-cut unpack. All 5,057 registry anchors passed.

Tools exposed the socket-path limit, the changed upgrade comparison and the private profile pin. The initial rotation fault
errored at SQL typing, and the first replay oracle missed the intervening target. Both reruns reached the intended assertions.
No agents ran. Searched P94/P95, D-244 point 7, D-249, semantic history and D1 1.22/D2 1.18 by custody and replacement terms.
Found F-RP94-01 and its F-CK-01 predecessor. No D1/D2 judgment depended on this change. External issues were outside the
search. These results cover disposable fixtures. Live endpoints, historical exit repair, full-window V-16 and the full
repository suite remain outside the run. F-RP94-04's unbounded batch reset remains open.
