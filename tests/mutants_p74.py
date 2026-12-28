"""Planted faults for Amendment 28, using the review_mutants catalogue format."""

FORMS = "test_new_forms_are_withheld_until_their_size_entry_commits"
CONFLICT = "test_early_conflict_discloses_exactly_the_authorized_fields"
CONTROLS = "test_restore_controls_report_durable_facts_while_closed_and_gated"

MUTANTS = [
    ("p74_conflict_copy", "An early conflict names the copy.", "upms/daemon.py",
     [('UpmsError("recovery_log_unavailable", reason="log_conflict"),',
       'UpmsError("recovery_log_unavailable", reason="log_conflict", copy="local_and_offsite"),')], [CONFLICT]),
    ("p74_conflict_no_reauthentication", "The early conflict skips owner reauthentication.", "upms/daemon.py",
     [('                    self._backup_reauthenticate(args)\n                else:',
       '                    pass\n                else:')], [CONFLICT]),
    ("p74_conflict_agent_told", "The agent learns the early conflict without an entry.", "upms/daemon.py",
     [('                if conflicted:\n                    if op == "capture_turn":',
       '                if conflicted:\n                    if self._agent_accounts(op):\n'
       '                        return {"id": rid, **error.to_dict()}\n                    if op == "capture_turn":')],
     [CONFLICT]),
    ("p74_capture_input_unrecorded", "Malformed attributable capture input is given without an entry.", "upms/daemon.py",
     [('if op == "capture_turn" and self.transmitter_name == "capture":\n                    caller',
       'if op == "capture_turn" and self.transmitter_name == "capture" and not error.code == "capture_rejected":\n'
       '                    caller')], ["test_captured_input_refusal_accounts_to_the_verified_session"]),
    ("p74_closed_capture_unrecorded", "The attributed turn hears the restore refusal without an entry.", "upms/daemon.py",
     [('                    if closed:\n                        self._closed_refusal(caller, op, args, error, bare=True)',
       '                    if closed:\n                        raise error')],
     ["test_W68_closed_capture_refusal_is_recorded_for_its_owner_session"]),
    ("p74_presession_open_accounted", "A closed restore tries to account before the agent has a session.",
     "upms/daemon.py",
     [('self.transmitter_name == "mcp" and self.session_id is not None\n                and op not in',
       'self.transmitter_name == "mcp" and (self.session_id is not None or op == "session_open")\n'
       '                and op not in')],
     ["test_W68_closed_capture_refusal_is_recorded_for_its_owner_session"]),
    ("p74_rescan_effect_dropped", "A rescan never records its inventory findings.", "upms/daemon.py",
     [('return inst.archives.inventory(rescan=args.get("rescan", False))',
       'return inst.archives.inventory(rescan=False)')],
     ["test_CM8_rescan_effect_survives_failed_reply_entry"]),
    ("p74_existing_session_open_refusal_unrecorded", "A second session-open refusal leaves without an entry.",
     "upms/daemon.py",
     [('and op not in ("ping", "begin_send", "end_send"))',
       'and op not in ("ping", "begin_send", "end_send", "session_open"))')],
     ["test_a_session_opens_once_per_connection_in_the_conservative_group"]),
    ("p74_no_prewrite_admission", "The four logged controls run when the encoding file is missing.", "upms/daemon.py",
     [('op in SELF_ACCOUNTED or _bare_entry(op, args)', 'op in ENVELOPES or _bare_entry(op, args)')],
     ["test_missing_encoding_refuses_before_entering_mutating_handlers"]),
    ("p74_diagnostics_refused", "Diagnostics require the encoding file.", "upms/daemon.py",
     [('op in SELF_ACCOUNTED or _bare_entry(op, args)', 'op in SELF_ACCOUNTED or _bare_entry(op, args) or op == "status"')],
     ["test_missing_encoding_keeps_the_seven_diagnostics"]),
    ("p74_rescan_passes_gate", "The rescan starts while the restore gate is closed.", "upms/daemon.py",
     [('inventory_only = op == "backup_inventory" and args.get("rescan", False) is False',
       'inventory_only = op == "backup_inventory"')], ["test_rescan_waits_at_the_gate"]),
    ("p74_behind_standby_counts_as_proved", "The restore admits proof from a standby behind the head.",
     "upms/replica.py",
     [('self._replays(conn, tenant) == head', 'self._replays(conn, tenant) is not None')],
     ["test_W39_a_silent_or_behind_standby_is_unproved"]),
    ("p74_config_entry_without_proof", "A gated configuration attempts its entry without current proof.", "upms/daemon.py",
     [('if replica is not None and replica.gated:\n            seen = replica.current()',
       'if replica is not None and replica.gated and reply["operation"] != "backup_config_set":\n'
       '            seen = replica.current()')], ["test_configuration_requires_current_replica_proof"]),
    ("p74_closed_controls_need_encoding", "Closed restore controls require a tokenizer.", "upms/daemon.py",
     [('and not (op in RESTORE_CONTROLS and (pending is not None or gated))):',
       'and not (op in RESTORE_CONTROLS and gated)):')], [CONTROLS]),
    ("p74_gated_controls_blocked", "The secondary gate blocks its restore controls.", "upms/daemon.py",
     [('                if gated and op not in RESTORE_CONTROLS:', '                if gated:')], [CONTROLS]),
    ("p74_open_controls_bypass_accounting", "An open restore control never accounts.", "upms/daemon.py",
     [('or op in RESTORE_CONTROLS and (inst.restore_pending is not None\n'
       '                                             or inst.replica is not None and inst.replica.gated)):',
       'or op in RESTORE_CONTROLS):')], [CONTROLS]),
    ("p74_direct_capture_refusal_accounted", "A direct capture gives the replica error only with an entry.", "upms/daemon.py",
     [('                if self._agent_accounts(op) or outage and op in ENVELOPES:',
       '                if op == "capture_direct" and error.code == "replica_unavailable":\n'
       '                    self._refusal(authz.Caller(self.owner), op, error, None, bare=True)\n'
       '                if self._agent_accounts(op) or outage and op in ENVELOPES:')],
     ["test_W67_capture_refusal_separates_the_commit_and_reply"]),
    ("p74_early_control_refusals_accounted", "Early owner review and configuration refusals need accounting.", "upms/daemon.py",
     [('and (getattr(error, "_validate_reply", None) is not None or isinstance(error, LogError))):',
       'and True):')], ["test_owner_controls_account_log_refusals_but_exempt_early_refusals"]),
    ("p74_log_refusal_not_accounted", "Admitted backup configuration can disclose damage before its entry.", "upms/daemon.py",
     [('or isinstance(error, LogError))):', 'or False)):')],
     ["test_p70_proved_damage_of_admitted_configuration_is_accounted"]),
    ("p74_permission_waits", "Permission narrowing installs a fence and waits for an earlier send.", "upms/logged.py",
     [('        txn.outbox("permission_revised", [s["scope_id"]])\n\n    def apply_live',
       '        release.fence(txn, [s["scope_id"]], entry["request_binding"]["principal"])\n'
       '        txn.outbox("permission_revised", [s["scope_id"]])\n\n    def apply_live')],
     ["test_W66_RETRY1_e_permission_narrowing_acknowledges_during_an_open_send"]),
    ("p74_quiescing_reason_escapes", "Quiesce sends its reasons without attributable reply accounting.",
     "upms/daemon.py",
     [('        if quiescing:\n            op, args = frame.get("op"), frame.get("args", {})',
       '        if quiescing:\n            return {"id": rid, "error": "restore_incomplete", "reason": "replacing_instance"}\n'
       '            op, args = frame.get("op"), frame.get("args", {})')],
     ["test_quiescing_has_no_unrecorded_agent_or_capture_reason"]),
    ("p74_storage_admission_reason_escapes", "A storage refusal bypasses required reply accounting.",
     "upms/daemon.py",
     [('                if error.code == "schema_unsupported" and (',
       '                if False and (')],
     ["test_reply_accounting_cannot_bypass_a_refused_storage_admission"]),
    ("p74_handoff_changes_accounting_failure", "A serving loss substitutes fenced for a capture accounting failure.",
     "upms/daemon.py",
     [('                if answer.get("error") == "release_unavailable":',
       '                if getattr(conn, "transmitter_name", None) == "mcp" and answer.get("error") == "release_unavailable":')],
     ["test_handoff_preserves_the_accounting_failure_when_serving_is_lost"]),
    ("p74_request_identity_invented", "A bound direct capture accepts an omitted request identity.", "upms/daemon.py",
     [('committer, inst.store, principal=self.owner, request_id=_request(args),\n                                   scope=scope',
       'committer, inst.store, principal=self.owner, request_id=args.get("request_id") or new_id(),\n'
       '                                   scope=scope')], ["test_W11_bound_mutations_reject_omitted_client_identity_without_effect"]),
    ("p74_exempt_control_demands_identity", "The exempt approval requires a client identity.", "upms/daemon.py",
     [('        if args.keys() != {"approval_ref"}:', '        _request(args)\n        if args.keys() != {"approval_ref"}:')],
     ["test_W11_exempt_controls_reach_their_effect_without_a_client_identity"]),
]

for op in ("backup_inventory", "backup_kit", "deletion_outside_question", "restore_resolve", "restore_review"):
    subject = f'op == "{op}"'
    if op in ("restore_resolve", "restore_review"):
        subject += ' and "request_id" not in args'
    MUTANTS.append((f"p74_unrecorded_{op}", "A new reply form leaves without an entry.", "upms/daemon.py",
                    [("        if not _bare_entry(op, args):", f"        if ({subject}) or not _bare_entry(op, args):")],
                    [FORMS]))
