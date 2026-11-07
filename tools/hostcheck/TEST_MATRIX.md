# Host check: source and form matrix

Each source a check reads, and the unit tests (in `test_upms_hostcheck.py`) that supply it absent, denied (permission removed) and malformed, each against otherwise valid sources. Every cell's result must be `UNKNOWN`, never `OK`; "—" marks a form that does not apply, with the reason. `TestMatrix` fails if a cited test does not exist.

| Source (check) | Absent | Denied | Malformed |
| --- | --- | --- | --- |
| `/proc/swaps` (swap) | `test_unreadable_is_unknown` | `test_swaps_denied_unknown`, `test_each_source_denied` | `test_malformed_swaps_unknown`, `test_each_source_malformed`, `test_malformed_rows_beside_reassuring_inputs`, `test_swap_table_accepted_only_whole` |
| Device node of a partition (swap, hibernation) | `test_partition_node_unidentified_unknown` | — (a node that cannot be examined is treated as absent) | `test_real_nodes` (a node that is not a block device) |
| Device name, `/sys/dev/block/*/uevent` (swap) | `test_device_name_unestablished_unknown` | `test_device_name_denied_or_malformed_unknown` | `test_device_name_denied_or_malformed_unknown` |
| dm identity, `/sys/dev/block/*/dm/uuid` (swap, hibernation, disk) | — (absence means not device-mapper: `test_partition_plain`) | `test_dm_uuid_denied_unknown` | `test_dm_uuid_empty_unknown`; only dm-crypt types encrypt (integrity, verity and subdevices are followed, unknown types `UNKNOWN`): `test_only_dm_crypt_types_encrypt`, `test_luks2_subdevice_over_plain_is_plain`, `test_luks2_subdevice_over_encrypted_is_encrypted`, `test_luks2_subdevice_over_unresolved_is_unknown` |
| Slaves, `/sys/dev/block/*/slaves` and their `dev` (swap, hibernation, disk) | `test_unresolved_slave_unknown`, `test_dm_without_slaves_unknown` | `test_unreadable_slaves_unknown` | `test_slave_device_number_malformed_unknown` |
| zram backing, `/sys/dev/block/*/backing_dev` (swap) | `test_zram_backing_absent_unknown` | `test_zram_backing_denied_unknown` | `test_zram_backing_empty_or_odd_unknown` |
| `/sys/power/state` (hibernation) | `test_state_absent_unknown` | `test_state_denied_unknown`, `test_each_source_denied` | `test_state_empty_or_odd_unknown`, `test_each_source_malformed` |
| `/sys/power/resume` (hibernation) | `test_absent_sources_unknown` | `test_each_source_denied` | `test_resume_malformed_unknown`, `test_each_source_malformed` |
| `/proc/cmdline` (hibernation) | `test_absent_sources_unknown` | `test_each_source_denied` | `test_each_source_malformed`, `test_unresolved_destination_unknown` |
| `kernel.core_pattern` (crash dumps) | `test_pattern_missing_unknown` | `test_each_source_denied` | `test_malformed_values_unknown`, `test_each_source_malformed` |
| `/etc/default/apport`; systemd-coredump's `coredump.conf` and `coredump.conf.d/*.conf` in `/etc`, `/run`, `/usr/local/lib` and `/usr/lib` (crash dumps, D-145, D-146) | `test_apport_keeping_dumps_warns`, `test_systemd_coredump`, `test_coredump_hierarchy_and_sections` | `test_apport_config_denied_still_warns` (an active apport handler warns whatever its file says), `test_systemd_coredump`, `test_coredump_hierarchy_and_sections` | `test_storage_none_alone_still_warns`, `test_coredump_hierarchy_and_sections`, `test_coredump_exact_sections_and_logical_lines` (settings outside `[Coredump]` or in `[ Coredump ]` configure nothing; any line continued by a backslash is `UNKNOWN`: `test_coredump_backslash_forms_unknown`); handler identity by exact path: `test_systemd_coredump_exact_handler_paths`, `test_discarding_handler_exact_paths`; an unapplied `enabled=0`: `test_apport_disabled_but_not_applied_warns` |
| `/sys/kernel/kexec_crash_loaded` (crash dumps) | `test_kexec_missing_unknown` | `test_each_source_denied` | `test_malformed_values_unknown`, `test_each_source_malformed` |
| `kernel.yama.ptrace_scope` (memory inspection) | `test_ptrace_missing_unknown` | `test_each_source_denied` | `test_malformed_values_unknown`, `test_each_source_malformed` |
| `/proc/self/mountinfo` (data directory) | `test_absent_sources_unknown` | `test_each_source_denied` | `test_each_source_malformed`, `test_ambiguous_or_malformed_table_unknown`, `test_ambiguous_stack_unknown`, `test_mount_row_extra_field_beside_reassuring_input` (an empty source is valid: `test_empty_mount_source_accepted`) |
| The device under the data directory's mount: its kernel name, sysfs path, partition parent, NVMe controller transport, loop backing file and slaves (data directory) | `test_unresolved_or_denied_device_unknown`, `test_nvme_partition_follows_its_disk` | `test_unresolved_or_denied_device_unknown` | `test_loop_device_follows_its_backing_file` (a deleted backing file); a kind with no recognized local form is `UNKNOWN`: `test_local_disks_and_unknown_kinds`; network forms: `test_network_block_devices_warn`, `test_iscsi_disk_warns`, `test_fabric_and_san_paths_warn`; a SCSI disk needs a local interface in its sysfs path, read below the host root: `test_scsi_disk_needs_a_local_interface`, `test_outer_sysfs_transport_markers_ignored` |
| The data directory's path (data directory) | `test_no_data_dir_unknown` | `test_inaccessible_link_unknown` | — (any path string is a path) |
| Sync marker places (data directory), searched up to the fixtures' base | `test_sync_folder_warns_and_negative_is_info`, `test_outer_sync_folder_not_consulted` | `test_unreadable_marker_location_unknown` | — (presence only) |
| The data directory's device (disk encryption) | `test_unknown_device` | — (as its dm identity and slaves above) | — (as above) |
| Client record places, including those under `CODEX_HOME` and `CLAUDE_CONFIG_DIR` and Antigravity's (external clients) | `test_none_info_lists_locations`, `test_relocated_and_antigravity_records_warn` | `test_unreadable_unknown` | — (presence only) |
| Backup configuration places (external backups) | `test_backups` | `test_backup_location_unreadable_unknown` | — (presence only) |
| `/etc/passwd`, `/etc/group` (administrators) | `test_admins_unreadable_unknown` | `test_each_source_denied` | `test_admins_unreadable_unknown`, `test_each_source_malformed`, `test_malformed_rows_beside_reassuring_inputs` |

| Supervisor boundary | Tests |
| --- | --- |
| One deadline from before start bounds the report | `test_one_deadline_for_all_checks`, `test_whole_check_process_stalled`, `test_stalled_check_times_out` |
| Acceptance completes before the deadline, in a batch too | `test_supervisor_delayed_past_deadline_accepts_nothing`, `test_acceptance_after_validation_crossing_deadline_rejected`, `test_late_result_rejected` |
| Malformed, over-long, over-full and over-nested messages ignored without taking a place | `test_malformed_messages_rejected`, `test_oversized_messages_rejected`, `test_first_result_kept_and_garbage_ignored`, `test_deeply_nested_message_rejected` |
| The check process ended and collected, or noted as pending | `test_whole_check_process_stalled`, `test_pending_termination_does_not_hold_the_report`, `test_pending_after_every_result_is_noted` |
| No thread for the wait: findings kept, collection retried by the next run, which never waits | `test_reaper_start_failure_keeps_report`, `test_next_run_does_not_wait_for_a_still_pending_process` |
| Separate process; failed start | `test_checks_run_in_a_separate_process`, `test_fork_failure_all_unknown`, `test_fork_failure_leaks_no_descriptor` |
| Read-only (a weaker guard than evidence HC-1(c)'s tracer) | `test_no_write_or_process`, `test_entry_point_writes_nothing`, `test_bytecode_suppressed_first` |
| Every warning and unknown has an action | `test_every_warning_and_unknown_has_an_action` |
