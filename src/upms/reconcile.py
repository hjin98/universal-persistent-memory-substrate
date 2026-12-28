"""Archive reconciliation and provider residuals (D4 §§12.6 and 14.5)."""
from __future__ import annotations

import hashlib

from datetime import datetime, timedelta, timezone

from psycopg.types.json import Jsonb

from . import archive, backup, canonical
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import Prepared

KINDS = {"reconcile", "reconcile_none", "residual", "residual_exit"}
POLICY_NOTICE = "expired by the provider's stated policy, not verified"


def residual_notice(item):
    """What a provider-held residual copy entry says (D4 §14.5)."""
    return f"earlier versions on {item['target']} after {item['archive_time']} may be held by the provider"


def utc(value):
    return value.astimezone(timezone.utc).isoformat()


def expiry(retention, at):
    if retention == "unknown":
        return None
    try:
        return utc(at + timedelta(seconds=retention["seconds"]))
    except OverflowError:
        raise UpmsError("plan_invalid", reason="retention") from None


def provider_entries(conn, tenant, *, created_position=None):
    rows = conn.execute(
        "SELECT restore_id, archive_time, state, named_targets, scans, residual_entries"
        " FROM canonical.unresolved_copy WHERE tenant_id = %s"
        " AND (%s::bigint IS NULL OR %s < commit_position) ORDER BY restore_id",
        (tenant, created_position, created_position))
    return [{"restore_id": rid, "archive_time": utc(at), "state": state,
             "named_targets": targets, "scans": scans, "residual_entries": entries}
            for rid, at, state, targets, scans, entries in rows]


def holds_keys(conn, tenant, created_position=None):
    """Report a possible key copy, optionally for a key created at a given canonical position."""
    return conn.execute(
        "SELECT 1 FROM canonical.unresolved_copy WHERE tenant_id = %s"
        " AND (%s::bigint IS NULL OR %s < commit_position)"
        " AND (state = 'open' OR residual_entries @> '[{\"may_exist\":true}]'::jsonb) LIMIT 1",
        (tenant, created_position, created_position)).fetchone() is not None


def target_history(conn, tenant):
    """Latest settings for each immutable target identity, including removed targets."""
    targets = {}
    for (older,) in conn.execute(
            "SELECT targets FROM canonical.backup_config WHERE tenant_id = %s ORDER BY revision_no", (tenant,)):
        for target in older:
            identity = target["target_id"]
            previous = targets.get(identity)
            if previous is not None and backup._binding(previous) != backup._binding(target):
                raise UpmsError("plan_invalid", reason="target_rebound")
            targets[identity] = target
    return targets


def source_copies(conn, tenant, created=0, until=None):
    """The source survives as a possible copy when the cut predates its own inventory row."""
    rows = conn.execute(
        "SELECT r.restore_id, r.archive_id, r.backup_position, u.archive_time, u.residual_entries"
        " FROM canonical.restore_record r JOIN canonical.unresolved_copy u USING (restore_id, tenant_id)"
        " WHERE r.tenant_id = %s AND r.archive_id IS NOT NULL AND r.backup_position >= %s"
        " AND (%s::bigint IS NULL OR r.backup_position < %s)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.backup_inventory b WHERE b.tenant_id = r.tenant_id"
        " AND b.archive_id = r.archive_id AND b.current_at IS NOT NULL) ORDER BY r.restore_id",
        (tenant, created, until, until))
    result = []
    for rid, aid, cut, at, entries in rows:
        attested = next((item for item in entries if item.get("kind") == "archive_source"), None)
        copy = {"copy": rid, "archive_id": aid, "cut": cut, "archive_time": utc(at),
                "kind": "archive_source", "target": None, "state": "unreachable",
                "closure": {"closure": "unknown"}, "may_exist": True, "exit_basis": None, "rotation_due": None}
        result.append({**copy, **(attested or {})})
    return result


def attest_source(conn, tenant, copy, entry):
    match = next((item for item in source_copies(conn, tenant) if item["copy"] == copy and item["may_exist"]), None)
    if match is not None:
        record = exited(match, "attested", entry)
        conn.execute("UPDATE canonical.unresolved_copy SET residual_entries = residual_entries || %s"
                     " WHERE tenant_id = %s AND restore_id = %s", (Jsonb([record]), tenant, copy))


def known_targets(conn, tenant, restore_id):
    """The surviving inventory can itself prove some targets must be named."""
    return {tid for tid, in conn.execute(
        "SELECT DISTINCT b.target FROM canonical.backup_inventory b JOIN canonical.restore_record r"
        " ON r.tenant_id = b.tenant_id"
        " WHERE b.tenant_id = %s AND r.restore_id = %s AND b.kind = 'archive'"
        " AND b.archive_id IS DISTINCT FROM r.archive_id AND lower(b.covered_positions) > r.backup_position"
        " AND (b.may_exist OR b.current_at IS NOT NULL)", (tenant, restore_id))}


def _row(conn, tenant, restore_id):
    row = conn.execute(
        "SELECT archive_time, state, named_targets, scans, residual_entries FROM canonical.unresolved_copy"
        " WHERE tenant_id = %s AND restore_id = %s", (tenant, restore_id)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    return row


class Attestations:
    """The reconcile and residual variants of the existing log-first attestation operation."""

    def __init__(self, tenant):
        self.tenant = tenant

    def validate(self, args):
        kind = args["kind"]
        expected = {"kind", "restore_id"}
        if kind == "reconcile":
            expected |= {"named_targets", "scan"}
        elif kind == "residual":
            expected |= {"target"}
        elif kind == "residual_exit":
            expected |= {"copy", "basis"}
        if set(args) != expected or not is_id(args["restore_id"]):
            raise UpmsError("plan_invalid", reason="reconciliation")
        if kind == "residual" and not is_id(args["target"]):
            raise UpmsError("plan_invalid", reason="reconcile_targets")
        if kind == "residual_exit" and (not is_id(args["copy"])
                                        or args["basis"] not in ("attested", "expired_by_provider_policy")):
            raise UpmsError("plan_invalid", reason="residual_exit")
        if kind == "reconcile":
            targets, scan = args["named_targets"], args["scan"]
            if not isinstance(targets, list) or not all(is_id(t) for t in targets) or len(set(targets)) != len(targets):
                raise UpmsError("plan_invalid", reason="reconcile_targets")
            if scan is not None:
                self._validate_scan(scan)
        return args

    def _validate_scan(self, scan):
        if (not isinstance(scan, dict) or set(scan) != {"target", "listed_at", "outcome", "untracked"}
                or not is_id(scan["target"]) or scan["outcome"] not in ("listed", "interrupted", "unreachable")
                or not isinstance(scan["untracked"], list)
                or not all(isinstance(n, str) and archive.NAME.fullmatch(n.removesuffix(".partial"))
                           for n in scan["untracked"])):
            raise UpmsError("plan_invalid", reason="reconcile_scan")
        if scan["outcome"] == "listed":
            try:
                if datetime.fromisoformat(scan["listed_at"]).utcoffset() != timedelta(0):
                    raise ValueError
            except (TypeError, ValueError):
                raise UpmsError("plan_invalid", reason="reconcile_scan") from None
        elif scan["listed_at"] is not None or scan["untracked"]:
            raise UpmsError("plan_invalid", reason="reconcile_scan")

    def authorize(self, conn, principal, state):
        kind = state["kind"]
        if kind == "residual" or state.get("basis") == "expired_by_provider_policy":
            backup.ArchiveCopy(self.tenant).authorize(conn, principal, state)
        elif principal != backup._owner(conn, self.tenant):
            raise UpmsError("forbidden")

    def prepare(self, conn, principal, state):
        at, prior, named, scans, entries = _row(conn, self.tenant, state["restore_id"])
        kind = state["kind"]
        result = dict(state)
        before = _fingerprint(prior, named, scans, entries)
        ids = []
        if kind == "residual_exit":
            item = next((e for e in entries if e["copy"] == state["copy"]), None)
            if prior != "reconciled" or item is None or not item["may_exist"]:
                raise UpmsError("revision_conflict", reason="residual_not_pending")
            due = item["rotation_due"]
            if state["basis"] == "attested":
                if due is not None:
                    raise UpmsError("forbidden", reason="retention_stated")
            elif (state["basis"] != "expired_by_provider_policy" or due is None
                  or datetime.fromisoformat(due) > backup._now()):
                raise UpmsError("revision_conflict", reason="retention_pending")
        elif prior != "open":
            raise UpmsError("revision_conflict", reason="reconciliation_closed")
        elif kind == "reconcile_none":
            if named or known_targets(conn, self.tenant, state["restore_id"]):
                raise UpmsError("revision_conflict", reason="targets_already_named")
        elif kind == "residual":
            target_id = state["target"]
            targets = target_history(conn, self.tenant)
            scan = next((item for item in scans if item["target"] == target_id), None)
            if target_id not in named or scan is None or scan["outcome"] != "listed":
                raise UpmsError("revision_conflict", reason="scan_pending")
            if any(item["target"] == target_id for item in entries):
                raise UpmsError("revision_conflict", reason="residual_exists")
            items = []
            # Listing cannot authenticate an untracked archive's cut or closure.
            for name in scan["untracked"]:
                items.append({"target": target_id, "name": name, "state": "unreachable",
                              "closure": {"closure": "unknown"}})
            if targets[target_id]["class"] == "remote":
                items.append({"target": target_id, "archive_time": utc(at), "state": "provider_held"})
            for item in items:
                identity = new_id()
                ids.append(identity)
                item.update(copy=identity, may_exist=True, exit_basis=None, rotation_due=None)
            result["residual_entries"] = items
        else:
            targets = target_history(conn, self.tenant)
            selected, scan = state["named_targets"], state["scan"]
            required = set(named) | known_targets(conn, self.tenant, state["restore_id"])
            if not selected or required - set(selected) or set(selected) - targets.keys():
                raise UpmsError("plan_invalid", reason="reconcile_targets")
            if scan is None:
                if set(selected) != {s["target"] for s in scans if s["outcome"] == "listed"}:
                    raise UpmsError("revision_conflict", reason="scan_pending")
                for target_id in selected:
                    expected = sum(len(s["untracked"]) for s in scans if s["target"] == target_id)
                    expected += targets[target_id]["class"] == "remote"
                    if sum(item["target"] == target_id for item in entries) != expected:
                        raise UpmsError("revision_conflict", reason="residual_missing")
                now = backup._now()
                result["closed_at"] = utc(now)
                result["deadlines"] = {
                    item["copy"]: expiry(targets[item["target"]]["retention"], now)
                    for item in entries if item["state"] == "provider_held"}
            elif scan["target"] not in selected:
                raise UpmsError("plan_invalid", reason="reconcile_targets")
        return Prepared(result, ids, [], {"before": before}, backup._personal_scope(conn, self.tenant))

    def preconditions_hold(self, conn, entry):
        s, p = entry["replayable_state"], entry["preconditions"]
        _, prior, named, scans, entries = _row(conn, self.tenant, s["restore_id"])
        return _fingerprint(prior, named, scans, entries) == p["before"]

    def apply_live(self, txn, entry):
        self.apply_decided(txn, entry)
        state = entry["replayable_state"]
        row = _row(txn.conn, self.tenant, state["restore_id"])
        return {"restore_id": state["restore_id"], "state": row[1]}

    def apply_decided(self, txn, entry):
        s = entry["replayable_state"]
        _, status, named, scans, entries = _row(txn.conn, self.tenant, s["restore_id"])
        kind = s["kind"]
        if kind == "reconcile_none":
            status = "attested_none"
        elif kind == "reconcile":
            named, scan = s["named_targets"], s["scan"]
            if scan is not None:
                scans = sorted([v for v in scans if v["target"] != scan["target"]] + [scan],
                               key=lambda v: v["target"])
            if "closed_at" in s:
                status = "reconciled"
                entries = [{**item, "rotation_due": s["deadlines"][item["copy"]]}
                           if item["copy"] in s["deadlines"] else item for item in entries]
        elif kind == "residual":
            identities = {item["copy"] for item in entries}
            entries += [item for item in s["residual_entries"] if item["copy"] not in identities]
        else:
            entries = [exited(item, s["basis"], entry) if item["copy"] == s["copy"] else item
                       for item in entries]
        txn.conn.execute(
            "UPDATE canonical.unresolved_copy SET state = %s, named_targets = %s, scans = %s,"
            " residual_entries = %s WHERE tenant_id = %s AND restore_id = %s",
            (status, Jsonb(named), Jsonb(scans), Jsonb(entries), self.tenant, s["restore_id"]))


def _fingerprint(*state):
    return hashlib.sha256(canonical.dumps(state)).hexdigest()


def exited(item, basis, entry):
    state = "attested_destroyed" if basis == "attested" else basis
    return {**item, "state": state, "may_exist": False, "exit_basis": basis,
            "exit_evidence": {"time": entry["time"], "principal": entry["request_binding"]["principal"]}}


def scan(writer, owner, restore_id, target_ids, *, none=False):
    """Persist the named set and each scan attempt before contacting its target."""
    tenant = writer.tenant_id
    with writer._conn() as conn:
        if owner != backup._owner(conn, tenant):
            raise UpmsError("forbidden")
    with writer.locked(work=False) as lock_fd:
        with writer._conn() as conn:
            row = _row(conn, tenant, restore_id)
            if row[1] != "open":
                return {"restore_id": restore_id, "state": row[1]}
            if not none:
                targets = target_history(conn, tenant)
                required = known_targets(conn, tenant, restore_id)
                names = sorted(set(target_ids) | set(row[2]) | required)
                if not names or set(names) - targets.keys():
                    raise UpmsError("plan_invalid", reason="reconcile_targets")
                active = backup.current_config(conn, tenant) or {"targets": []}
        if none:
            return _record(writer, owner, kind="reconcile_none", restore_id=restore_id)
        active_ids = {t["target_id"] for t in active["targets"]}
        cfg = {"targets": [targets[tid] for tid in sorted(active_ids | set(names))]}
        pending = [targets[tid] for tid in names
                   if not any(s["target"] == tid and s["outcome"] == "listed" for s in row[3])]
        common = {"kind": "reconcile", "restore_id": restore_id, "named_targets": names}
        if pending:
            with writer.transfer_session(lock_fd, cfg["targets"]) as transfer:
                for t in pending:
                    tid = t["target_id"]
                    _record(writer, owner, **common, scan={
                        "target": tid, "listed_at": None, "outcome": "interrupted", "untracked": []})
                    writer.hook("reconcile.mid_scan")
                    try:
                        _, target, _ = writer._preflight(cfg, [t], transfer)[0]
                        if target is None:
                            raise UpmsError("archive_failed", reason="target_unavailable")
                        listed = target.names()
                        copies = writer.copies(tid)
                        known = {n for c in copies if c["may_exist"] for n in c["claimed"]}
                        # A restored inventory may lack newer names. Preserve their existence and
                        # unknown closure; a listing alone cannot authenticate an archive's cut.
                        untracked = sorted(n for n in set(listed) - known
                                           if archive.NAME.fullmatch(n.removesuffix(".partial")))
                        observation = {"target": tid, "listed_at": utc(backup._now()), "outcome": "listed",
                                       "untracked": untracked}
                    except (OSError, UpmsError):
                        observation = {"target": tid, "listed_at": None, "outcome": "unreachable", "untracked": []}
                    if writer.check is not None:
                        writer.check()
                    writer.mark_unreachable(tid, set(listed) if observation["outcome"] == "listed" else set())
                    if observation["outcome"] == "listed":
                        writer.verify_returns(tid, target, listed)
                    _record(writer, owner, **common, scan=observation)
        with writer._conn() as conn:
            _, state, _, scans, entries = _row(conn, tenant, restore_id)
        if set(names) != {s["target"] for s in scans if s["outcome"] == "listed"}:
            return {"restore_id": restore_id, "state": state, "scans": scans}
        for t in names:
            scan_result = next(s for s in scans if s["target"] == t)
            needs_residual = targets[t]["class"] == "remote" or scan_result["untracked"]
            if needs_residual and not any(item["target"] == t for item in entries):
                _record(writer, writer.principal, kind="residual", restore_id=restore_id, target=t)
        return _record(writer, owner, **common, scan=None)


def _record(writer, principal, **args):
    result = writer.ops.run(principal=principal, request_id=new_id(), operation="attestation", args=args)
    if result.outcome != "committed":
        fields = dict(result.result)
        raise UpmsError(fields.pop("error"), **fields)
    return result.result


def expire_due(writer):
    """Policy exits use the retention bound captured when the copy became provider-held."""
    now = backup._now()
    for c in writer.copies():
        if c["state"] == "provider_held" and c["rotation_due"] is not None and c["rotation_due"] <= now:
            writer._transition(c, "expired_by_provider_policy", may_exist=False,
                               exit_basis="expired_by_provider_policy")
    with writer._conn() as conn:
        rows = provider_entries(conn, writer.tenant_id)
    for row in rows:
        if row["state"] != "reconciled":
            continue
        for item in row["residual_entries"]:
            due = item["rotation_due"]
            if item["may_exist"] and due is not None and datetime.fromisoformat(due) <= now:
                _record(writer, writer.principal, kind="residual_exit", restore_id=row["restore_id"],
                        copy=item["copy"], basis="expired_by_provider_policy")
