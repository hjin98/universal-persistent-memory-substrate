"""Typed errors (D4 0.48 §18).

Every error is a code with fields. No field may carry content the caller is
not allowed to read; callers construct errors with identities and reason
classes only.
"""
from __future__ import annotations

import re

CODES = frozenset({
    "unauthenticated", "not_found_or_unauthorized", "forbidden",
    "idempotency_conflict", "revision_conflict", "fenced",
    "capture_rejected", "never_store_match", "quota_exceeded", "disk_reserve",
    "processing_deferred",
    "declarations_required", "declaration_referent_unreadable",
    "validated_not_accepted", "plan_invalid", "escalation_required",
    "position_unsatisfied", "preview_changed", "deletion_too_late",
    "barrier_deadline_failed", "release_unavailable", "release_revoked",
    "decision_kind_unsupported", "basis_invalid", "recovery_log_unavailable",
    "restore_unresolved", "replica_unavailable", "exposure_required",
    "payload_unavailable", "processor_ineligible", "unsupported_in_slice",
    "schema_unsupported",
    # Backup and restore (D4 0.48 §18, §14.4–§14.6).
    "archive_signature_invalid", "recovery_key_mismatch", "archive_failed",
    "archive_identity_mismatch", "restore_unproven", "scope_contained",
    # A restore that has not completed: the instance is never served (reading I-40).
    "restore_incomplete",
})


class UpmsError(Exception):
    """A typed UPMS error: ``code`` from §18 and content-free ``fields``."""

    def __init__(self, code: str, **fields: object) -> None:
        if code not in CODES:
            raise ValueError(f"unknown error code {code!r}")
        super().__init__(code)
        self.code = code
        self.fields = fields

    def to_dict(self) -> dict:
        return {"error": self.code, **self.fields}


# These are the public, payload-free fields for restore failures. A database
# message, subprocess command line or peer-supplied identifier is never printed.
_PG_RECOVERY_REASONS = frozenset({
    "recovery_target_not_reached", "wal_segment_missing", "timeline_mismatch", "server_not_running",
    "read_only_after_recovery", "recovery_target_paused", "wal_backup_end_missing", "wal_checkpoint_missing",
    "pg_data_permissions",
})
_RESTORE_CHECKS = {
    "prepare": frozenset({"working_directory", "instance_running", "physical_destination",
                          "halted_standby_required", "physical_bundle", "standby_copy",
                          "test_restore_directory", "test_restore_running"}),
    "load": frozenset({"initdb", "pg_verifybackup", "pg_start", "pg_promote", "pg_stop",
                       "postgresql_recovery_settings", "peer_configuration", "database_create",
                       "migration_error", "connection_refused", "database_connection", "canonical_cut",
                       "recovery_probe", "recovery_wait_timeout",
                       "invalidate_serving", "record_loading", "payloads_and_keys",
                       "credentials", "archive_load", "archive_validation", "load_interrupted",
                       "pg_verify_checksum", "pg_verify_file_set", "pg_verify_file_size",
                       "pg_verify_manifest"}) | _PG_RECOVERY_REASONS,
    "replay": frozenset({"source_discovery", "stage_log", "backup_inventory", "logged_replay"}),
    "cutover": frozenset({"new_credentials", "replacement_exchange", "replacement_marker",
                          "live_confirmation_required", "live_database_running", "live_instance_unreadable",
                          "retained_replacement", "restore_staging_unsafe", "restore_staging_cleanup",
                          "restore_staging_running",
                          "outstanding_send", "archive_target_inside_replacement",
                          "active_requests", "replacing_instance"}),
}
_LOG_COPIES = frozenset({"local", "offsite", "archive", "local_and_offsite", "available_sources"})
_LOG_REASONS = frozenset({"not_configured", "unreachable", "log_conflict", "invalid_chain",
                          "invalid_marker", "invalid_local_prefix", "manifest_head_mismatch",
                          "copy_pending", "decision_missing", "source_missing", "io_error"})


def restore_diagnostic(error: UpmsError) -> str:
    """Render only the registered values for recovery errors, including replies from upmsd."""
    reason = error.fields.get("reason")
    if error.code == "restore_incomplete":
        step = error.fields.get("step")
        # Errors also originate in the live daemon during cutover.
        if step is None and isinstance(reason, str):
            step = next((name for name, checks in _RESTORE_CHECKS.items() if reason in checks), None)
        if isinstance(step, str) and isinstance(reason, str) and reason in _RESTORE_CHECKS.get(step, ()):
            sqlstate = error.fields.get("sqlstate")
            status = (f" sqlstate={sqlstate}" if isinstance(sqlstate, str)
                      and re.fullmatch(r"[A-Z0-9]{5}", sqlstate) else "")
            recovery = error.fields.get("recovery")
            detail = f" recovery={recovery}" if isinstance(recovery, str) and recovery in _PG_RECOVERY_REASONS else ""
            return f"{error.code} step={step} reason={reason}{detail}{status}"
    elif error.code == "recovery_log_unavailable":
        copy = error.fields.get("copy")
        if copy is None and reason == "log_conflict":
            copy = "local_and_offsite"
        if (isinstance(copy, str) and copy in _LOG_COPIES and isinstance(reason, str)
                and reason in _LOG_REASONS):
            return f"{error.code} copy={copy} reason={reason}"
    elif error.code == "disk_reserve" and reason in ("measurement_unavailable", "startup_margin"):
        return f"{error.code} reason={reason}"
    elif error.code == "unsupported_in_slice" and reason == "cluster_status_unknown":
        return f"{error.code} reason={reason}"              # contract 0.4, M4
    elif error.code == "schema_unsupported":
        # A refused start names its registered reason and versions (contract 0.2, M4; F-S16CM5-05).
        parts = [error.code]
        if isinstance(reason, str) and reason in _SCHEMA_REASONS:
            parts.append(f"reason={reason}")
        for name in ("schema_version", "code_version"):
            value = error.fields.get(name)
            if type(value) is int:
                parts.append(f"{name}={value}")
        return " ".join(parts)
    return error.code


_SCHEMA_REASONS = frozenset({"maintenance", "migration_pending", "registry_unreadable",
                             "migration_definition_changed", "upgrade_interrupted"})
