"""Typed errors (D4 0.48 §18).

Every error is a code with fields. No field may carry content the caller is
not allowed to read; callers construct errors with identities and reason
classes only.
"""
from __future__ import annotations

import re

from .ids import is_id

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
    "pending",  # D4 §14.2 provisional reply while an authenticated request is being decided.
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
OUTAGE_CAUSES = frozenset({"kms", "key", "io_error"})       # ``crypto.outage``
BLOCK_CAUSES = frozenset({"key_store", "log", "database", "storage"})   # what a paused restore waits for (§18)
_LOG_COPIES = frozenset({"local", "offsite", "archive", "local_and_offsite", "available_sources"})
_LOG_REASONS = frozenset({"not_configured", "unreachable", "log_conflict", "invalid_chain",
                          "invalid_marker", "invalid_local_prefix", "manifest_head_mismatch",
                          "source_missing", "io_error"})


def restore_diagnostic(error: UpmsError) -> str:
    """Render only the registered values for recovery errors, including replies from upmsd."""
    reason, cause = error.fields.get("reason"), error.fields.get("cause")
    cause = f" cause={cause}" if isinstance(cause, str) and cause in OUTAGE_CAUSES else ""
    if error.code == "restore_incomplete":
        step, waiting = error.fields.get("step"), error.fields.get("restore_id")
        if step is None and reason is None and is_id(waiting):
            named = error.fields.get("cause")
            return f"{error.code} restore_id={waiting}" + (
                f" cause={named}" if isinstance(named, str) and named in BLOCK_CAUSES else "")
        # Errors also originate in the live daemon during cutover.
        if step is None and isinstance(reason, str):
            step = next((name for name, checks in _RESTORE_CHECKS.items() if reason in checks), None)
        if isinstance(step, str) and isinstance(reason, str) and reason in _RESTORE_CHECKS.get(step, ()):
            sqlstate = error.fields.get("sqlstate")
            status = (f" sqlstate={sqlstate}" if isinstance(sqlstate, str)
                      and re.fullmatch(r"[A-Z0-9]{5}", sqlstate) else "")
            recovery = error.fields.get("recovery")
            detail = f" recovery={recovery}" if isinstance(recovery, str) and recovery in _PG_RECOVERY_REASONS else ""
            return f"{error.code} step={step} reason={reason}{cause}{detail}{status}"
    elif error.code == "archive_failed" and error.fields.get("cause") in ("unreadable", "digest_mismatch"):
        return refusal(error)                               # the part of the backup that failed, and how
    elif error.code == "recovery_log_unavailable":
        copy = error.fields.get("copy")
        if copy is None and reason == "log_conflict":
            copy = "local_and_offsite"
        if (isinstance(copy, str) and copy in _LOG_COPIES and isinstance(reason, str)
                and reason in _LOG_REASONS):
            return f"{error.code} copy={copy} reason={reason}"
    elif error.code == "payload_unavailable" and reason in ("kms", "key", "key_deadline", "payload_io", "database",
                                                                 "embedding_digest", "embedding_model"):
        return f"{error.code} reason={reason}"              # what stopped the start (F-B29-09, F-B33-08)
    elif error.code == "plan_invalid" and reason == "replica_unconfigured":
        return f"{error.code} reason={reason}"
    elif error.code in ("unauthenticated", "forbidden"):
        return error.code + cause                           # upmsd answers a connection without a cause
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


# The fields that the command line prints with a refusal (D4 §§13.1, 18): reasons, numbers and identities. A field
# that is not listed is not printed. Withheld on purpose: a position, which is an opaque token (§4.3), the archive
# results of ``backup run``, which are printed as JSON, and a fresh preview, which can hold a confirmation token.
_DELIVERY_FIELDS = ("pending", "request_id", "outcome", "result_available")                          # §14.2, any code
_REFUSAL_FIELDS = {
    "archive_failed": ("reason", "part", "cause", "detail", "kind", "key_id", "names"),
    "archive_signature_invalid": ("reason",),
    "basis_invalid": ("reason",),
    "capture_rejected": ("reason",),
    "disk_reserve": ("reason",),
    "escalation_required": ("estimate", "approval_ref"),
    "forbidden": ("reason", "cause"),
    "never_store_match": ("category",),
    "payload_unavailable": ("reason", "disposition", "deletion_id", "status"),
    "plan_invalid": ("reason", "detail"),
    "position_unsatisfied": ("reason",),
    "processing_deferred": ("reason",),
    "processor_ineligible": ("reason",),
    "replica_unavailable": ("reason",),
    "restore_unproven": ("restore_id", "interval"),
    "restore_unresolved": ("scope", "reason", "position", "positions"),
    "revision_conflict": ("current_revision", "reason", "phase"),
    "schema_unsupported": ("reason", "schema_version", "code_version", "migration_version", "stage", "maintenance",
                           "check", "log_head", "position"),
    "scope_contained": ("restore_id",),
    "unauthenticated": ("cause",),
    "unsupported_in_slice": ("reason", "operation", "position", "kind"),
}


def _shown(value) -> str | None:
    """A field's value in one word, or None for one that is not a code, a number, an identity or a list of them."""
    if isinstance(value, (bool, int, float)):
        return str(value)
    if isinstance(value, str):
        return value if re.fullmatch(r"[\w.:@/+-]{1,300}", value, re.ASCII) else None
    if isinstance(value, dict):
        value = [f"{name}:{shown}" for name, item in value.items() if (shown := _shown(item)) is not None]
    if isinstance(value, (list, tuple)):
        return ",".join(filter(None, map(_shown, value))) or None
    return None


def refusal(error: UpmsError | dict) -> str:
    """The code of a refusal and its §18 fields in one line for the owner, never memory text or a secret."""
    fields = error.to_dict() if isinstance(error, UpmsError) else error
    code = fields.get("error")
    if not isinstance(code, str) or _shown(code) is None:
        return "no reason given"
    if code in ("recovery_log_unavailable", "restore_incomplete"):
        line = restore_diagnostic(UpmsError(code, **{k: v for k, v in fields.items() if k != "error"}))
    else:
        line = code
    return line + "".join(f" {name}={shown}" for name in (*_REFUSAL_FIELDS.get(code, ()), *_DELIVERY_FIELDS)
                          if (shown := _shown(fields.get(name))) is not None)


_SCHEMA_REASONS = frozenset({"maintenance", "migration_pending", "registry_unreadable",
                             "migration_definition_changed", "upgrade_interrupted", "upgrade_mark",
                             "another_instance", "step_recorded_twice"})
