"""The schema-44 image profile copies only typed, content-free log history."""

from datetime import datetime
import re

from . import backup, canonical, recovery_log as rl
from .errors import UpmsError
from .ids import is_id
from .logged import PermissionRevision, RECEIPT_IDENTITY_FIELDS, VOID_REASON
from .upgrade_source import _chain


_COMMON = {"kind", "time", "position", "previous_digest"}
_OPERATION = _COMMON | {"request_binding", "allocated_ids", "result_id", "replayable_state",
                        "needed_refs", "preconditions", "result_scope"}
_REVISION = {
    "permission_revision": {"revision_no", "scope_id", "entries"},
    "backup_config": {"revision_no", "replica_enabled", "targets", "recovery_public_key", "signing_public_key"},
}
_COPY = {"backup_id", "archive_id", "target_id", "name", "cut", "cut_at", "closure", "state",
         "may_exist", "claimed", "off_machine", "time"}


def _refuse() -> UpmsError:
    return UpmsError("schema_unsupported", reason="recovery_profile_unavailable", check="log_content")


def _require(predicate: bool) -> None:
    if not predicate:
        raise _refuse()


def _time(value: str) -> bool:
    parsed = datetime.fromisoformat(value)
    return parsed.utcoffset() is not None and parsed.isoformat() == value


def _ids(values: list) -> bool:
    return isinstance(values, list) and all(is_id(value) for value in values)


def _operation(body: dict, source, tenant: str) -> None:
    rl.check_binding(body["request_binding"])
    _require(set(body) == _OPERATION and is_id(body["result_id"]) and is_id(body["result_scope"])
             and is_id(body["request_binding"]["principal"]) and _ids(body["allocated_ids"])
             and _ids(body["needed_refs"]))
    kind, state, pre = body["kind"], body["replayable_state"], body["preconditions"]
    if kind in _REVISION:
        previous = pre["current_revision"]
        _require(set(state) == _REVISION[kind]
                 and set(pre) == {"current_revision"} and type(previous) is int and previous >= 0
                 and type(state["revision_no"]) is int and state["revision_no"] == previous + 1
                 and len(body["allocated_ids"]) == 1)
        args = {k: v for k, v in state.items() if k != "revision_no"}
        args["expected_revision"] = previous
        if kind == "permission_revision":
            _require(args == PermissionRevision().validate(args) and body["needed_refs"] == [state["scope_id"]])
        else:
            _require(args == backup.BackupConfig(tenant).validate(args) and not body["needed_refs"]
                     and args["replica_enabled"] is False
                     and all(t["class"] == "local" for t in args["targets"]))
            # A locator is live deployment metadata only if the surviving
            # canonical revision independently carries this exact value.
            saved = source.execute(
                "SELECT replica_enabled, targets, recovery_public_key, signing_public_key"
                " FROM canonical.backup_config WHERE tenant_id = %s AND revision_no = %s",
                (tenant, state["revision_no"]),
            ).fetchone()
            _require(saved == (False, state["targets"], state["recovery_public_key"], state["signing_public_key"]))
    elif kind == "archive_copy":
        prior = pre["prior_state"]
        _require(_COPY <= set(state) <= _COPY | {"attempt"}
                 and set(pre) == {"prior_state"} and is_id(state["backup_id"])
                 and _time(state["time"]) and _time(state["cut_at"])
                 and state["off_machine"] is False and not body["needed_refs"]
                 and body["allocated_ids"] == ([state["backup_id"]] if prior is None else []))
        args = {k: v for k, v in state.items() if k not in ("time", "backup_id")}
        if prior is not None:
            args["backup_id"] = state["backup_id"]
        normalized = backup.ArchiveCopy(tenant).validate({**args, "prior_state": prior})
        _require(normalized == {**args, "prior_state": prior}
                 and state["closure"] == {"closure": "closed"}
                 and state["state"] in {"staged", "verified", "current"})
    else:
        raise _refuse()


def verify_contents(source, tenant: str, log_key: bytes, raw: bytes) -> None:
    """Accept exactly the original authenticated bytes of the narrow profile.

    Payload-bearing histories, multipart histories, unknown fields and new
    operation types require a different qualified log profile.
    """
    operations = {}
    decisions = set()
    try:
        for entry in _chain(raw, log_key):
            body = entry.body
            physical = rl.parse(log_key, entry.framed)
            _require(physical is not None and rl.frame(log_key, physical.body).framed == entry.framed
                     and _time(body["time"]))
            kind = body["kind"]
            if kind in rl.OPERATION_KINDS:
                _operation(body, source, tenant)
                operations[entry.position] = body
                continue
            _require(kind in {"commit", "void"} and type(body["decides"]) is int)
            decided = body["decides"]
            op = operations[decided]
            _require(decided not in decisions)
            decisions.add(decided)
            if kind == "commit":
                _require(set(body) == _COMMON | {"decides", "canonical_position", "result_ref", "created"}
                         and type(body["canonical_position"]) is int and body["canonical_position"] > 0
                         and body["created"] == op["allocated_ids"] and body["result_ref"] == op["result_id"])
            else:
                receipt = body["receipt"]
                _require(set(body) == _COMMON | {"decides", "reason_class", "receipt"}
                         and set(receipt) == {"error", "result_ref", "identities"}
                         and VOID_REASON[receipt["error"]] == body["reason_class"]
                         and receipt["result_ref"] == op["result_id"]
                         and all(k in RECEIPT_IDENTITY_FIELDS and (is_id(v) or
                                 isinstance(v, str) and re.fullmatch(r"[0-9]+", v) is not None)
                                 for k, v in receipt["identities"].items()))
        _require(bool(operations) and decisions == operations.keys())
    except (AttributeError, KeyError, TypeError, ValueError, UpmsError, RecursionError):
        raise _refuse() from None
