# UPMS increment 16c · P106 review repair

28 December 2026 · SSDP 7.2.1 · D-249 point 9 and D-250. D4 §12.6, core §12.7, T177 and W-123. Source against
pre-P106 is **+550/−95 lines**. Schema 50 keeps its single migration and contract.

- **F-RP106-01 confirmed and fixed.** A durable random mark and pinned directory inodes identify the mirror
  across device renumbering. Both store inventories validate the mark and interrupted mark writes. Payload
  scans and sweeps use staging and shards. Archives and restores copy named payloads.
- **F-RP106-02 confirmed and fixed.** Startup records the binding locally before off-site reconciliation.
  Enable writes it in the switch transaction. A lost reply leaves one durable epoch. Database failure rolls
  back before off-site work. The mirror mark can survive rollback. Retries reuse the epoch and position.
- **F-RP106-03 confirmed and fixed.** Removed synthetic repository tenure, the enable frame field, the
  `log_copy` role and `former_secondary_targets` from status. Actual base, WAL and residual records retain
  their repository IDs. Backup inventory shows targets. Deletion status shows coverage, exit and attestable
  copy IDs.
- **F-RP106-04 pin fixed.** Build 50 admits the schema-44 private source stage. The review's no-caller claim
  was wrong. Private upgrade capture and source verification call the pin.
- **F-RP106-06 covered.** The seven review faults failed at their intended assertions. With the `p106_`
  prefix, they are `standby_has_cut`, `history_ignored`, `any_epoch_counts`, `purge_with_other_target`,
  `former_residual_not_attestable`, `pending_cut_moves` and `history_not_stripped`.

**Open for the next amendment.** F-RP106-05 keeps former standby coverage unknown, including for later units,
with a separate exit for each deletion copy. F-RP106-07 leaves `secondary_history` pending an entry-form rule.
**SERIOUS CHALLENGE F-P106-01** (F-RP94-01/F-CK-01) leaves a reused standby endpoint or repository path
indistinguishable. **SERIOUS CHALLENGE F-P106-02** leaves a target unnamed if neither the archive nor replay
carries its binding. A proved log prefix can also miss a binding that never reached a frame. The instance
keeps known holds and any open restore custody. Live activation remains gated. F-RP94-04's batch reset stays open.

**Realized evidence.** Whole modules passed on disposable fixtures. `test_p106` 13, `test_replica` 100,
`test_restore` 67 including 10 SourceVersionStage, `test_migrate` 17, `test_objectstore` 30,
`test_recovery_log` 36, `test_upgrade_one_transaction` 35, `test_deletion` 99, `test_gateb_layout` 8,
`test_upgrade_source` 21 and `test_committer` 50. The sandbox blocked none. PostgreSQL used TCP and the
recovery log used short Unix sockets. All 5,067 anchors passed. The three repair faults for device
renumbering, startup ordering and the enable commit, five original P106 faults, four resync faults and
`p55b_transaction_without_an_attempt` failed at their intended assertions. Logs are in
`scratch/logs/rp106-*.log`.

**Material findings and limits.** Startup reached off-site work before retry. The deletion fixtures
`test_p42r3_resync_counts_under_steady_commits_and_preserves_disabled_copy` and
`test_p42r3_mirror_cleanup_finds_residue_outside_short_lock_batches` now use real target identity per §12.6.
The older p55b anchor retains the §15 attempt check. No agents ran. One P106 repair candidate drew on both
proposals. Twenty single-fault variants descend from the repair, ten new and ten inherited.
Searched D-249/D-250, P35S, P94/P95, semantic history and D1/D2. Found same-address and historical-exit
tensions. External issues were outside the search. Live endpoints, a machine reboot, full-window V-16, image
capture and the full repository suite were outside the run.
