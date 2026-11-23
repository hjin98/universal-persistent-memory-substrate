"""Typed errors (D4 0.48 §18).

Every error is a code with fields. No field may carry content the caller is
not allowed to read; callers construct errors with identities and reason
classes only.
"""
from __future__ import annotations

CODES = frozenset({
    "unauthenticated", "not_found_or_unauthorized", "forbidden",
    "idempotency_conflict", "revision_conflict", "fenced",
    "capture_rejected", "never_store_match", "quota_exceeded", "disk_reserve",
    "purge_backpressure",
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
