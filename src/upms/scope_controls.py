"""The owner controls needed by restore to replay narrowed configuration and tags."""
from __future__ import annotations

import re

from . import authz, bootstrap, capture, deletion, embedding, release, rendering
from .errors import UpmsError
from .ids import is_id, new_id
from .index_jobs import barred, withdraw_staged
from .logged import PermissionRevision, Prepared


class ScopeConfig(PermissionRevision):
    """A complete numbered scope configuration, with the previous revision as its precondition."""

    kind = "scope_config"

    def validate(self, args):
        if (set(args) != {"scope_id", "expected_revision", "eligible_processors", "quota_bytes",
                          "default_session_grant"} or not is_id(args["scope_id"])
                or type(args["expected_revision"]) is not int or args["expected_revision"] < 1
                or type(args["quota_bytes"]) is not int or not 0 < args["quota_bytes"] < 2**63):
            raise UpmsError("plan_invalid", reason="scope_config")
        processors, grant = args["eligible_processors"], args["default_session_grant"]
        if (not isinstance(processors, list) or any(p not in (capture.LANGUAGE_PROCESSOR, embedding.PROCESSOR)
                for p in processors) or len(set(processors)) != len(processors) or not isinstance(grant, dict) or grant.keys() != bootstrap.DEFAULT_SESSION_GRANT.keys()
                or any(type(value) is not bool for value in grant.values())):
            raise UpmsError("plan_invalid", reason="scope_config")
        return args

    def _current(self, conn, scope):
        return conn.execute("SELECT max(revision_no) FROM canonical.scope_config"
                            " WHERE scope_id = %s", (scope,)).fetchone()[0]

    def prepare(self, conn, principal, state):
        scope = state["scope_id"]
        prior = conn.execute("SELECT revision_no, narrative_language FROM canonical.scope_config WHERE scope_id = %s"
                             " ORDER BY revision_no DESC LIMIT 1", (scope,)).fetchone()
        if prior is None:
            raise UpmsError("not_found_or_unauthorized")
        if prior[0] != state["expected_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(prior[0]))
        snapshot = {k: v for k, v in state.items() if k != "expected_revision"}
        snapshot.update(revision_no=prior[0] + 1, narrative_language=prior[1])
        return Prepared(snapshot, [new_id()], [scope], {"current_revision": prior[0]}, scope)

    def _write(self, txn, entry):
        state = entry["replayable_state"]
        identity, = entry["allocated_ids"]
        scope, owner = state["scope_id"], entry["request_binding"]["principal"]
        txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "control",
                              "home_scope": scope, "owner": owner, "schema_version": 1, "source_classes": ["A"]})
        txn.insert("control", {"revision_id": identity, "control_kind": self.kind,
                               "target_refs": [scope], "state": "applied"})
        txn.insert("scope_config", {**state, "applied_by": owner})
        txn.conn.execute("UPDATE canonical.scope SET config_revision = %s WHERE tenant_id = %s AND scope_id = %s",
                         (state["revision_no"], txn.tenant_id, scope))
        txn.outbox("scope_reconfigured", [scope])
        return release.fence(txn, [scope], owner).cutoff

    def apply_live(self, txn, entry):
        state = entry["replayable_state"]
        if not self.preconditions_hold(txn.conn, entry):
            raise UpmsError("revision_conflict", current_revision=str(self._current(txn.conn, state["scope_id"])))
        return {"scope_id": state["scope_id"], "revision_no": state["revision_no"],
                "control_id": entry["allocated_ids"][0], "barrier_cutoff": self._write(txn, entry)}

    def apply_decided(self, txn, entry):
        state = entry["replayable_state"]
        revision = state["revision_no"]
        current = self._current(txn.conn, state["scope_id"])
        if current is None:
            raise UpmsError("not_found_or_unauthorized")
        if current < revision:
            self._write(txn, entry)


class RestrictionTag:
    """Add a narrowing tag. Unknown tag semantics deny at the authorization owner."""

    kind = "restriction_tag"
    WARNING = "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back."

    def validate(self, args):
        if (set(args) - {"consent"} != {"target", "tag"} or not is_id(args["target"]) or not isinstance(args["tag"], str)
                or re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", args["tag"]) is None):
            raise UpmsError("plan_invalid", reason="restriction_tag")
        capture._never_store(args["tag"])
        return args

    def authorize(self, conn, principal, state):
        scope = self._target_scope(conn, state["target"])
        PermissionRevision().authorize(conn, principal, {"scope_id": scope})

    def question(self, conn, tenant, principal, state):
        self.validate(state)
        self.authorize(conn, principal, state)
        target, tag = state["target"], state["tag"]
        caller = authz.Caller(principal, route="inspection")
        record = authz._target(conn, target)
        if record[5] != tenant or record[-1]:
            raise UpmsError("not_found_or_unauthorized")
        current = self._current(conn, target)
        if current != target:
            raise UpmsError("revision_conflict")
        can_delete = (record[1] == principal and record[6] in deletion.KINDS
                      and authz.pilot_owner(conn, tenant, caller)
                      and "w" in authz.rights_on(conn, caller, target, own_deletion=True)
                      and authz.containment(conn, caller, record[0]) is None)
        last = "You can still delete the record." if can_delete else "You cannot delete it directly either."
        return {"actor": principal, "target": target, "tag": tag, "current": current}, last

    @staticmethod
    def _current(conn, target):
        row = conn.execute(
            "SELECT current.revision_id FROM canonical.record r JOIN canonical.record current"
            " ON current.tenant_id = r.tenant_id AND current.logical_id = r.logical_id"
            " WHERE r.revision_id = %s AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
            " WHERE t.tenant_id = r.tenant_id AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))"
            " ORDER BY current.commit_position DESC, current.revision_id DESC LIMIT 1", (target,)).fetchone()
        return row[0] if row else None

    def _check_consent(self, conn, principal, state):
        consent = state.get("consent")
        if consent is None:
            return                # historical entries already admitted under the earlier contract
        if any(consent.get(key) != value for key, value in
               (("actor", principal), ("target", state["target"]), ("tag", state["tag"]))):
            raise UpmsError("plan_invalid", reason="question_confirmation_required")
        current = self._current(conn, state["target"])
        if current is None or current != consent.get("current"):
            raise UpmsError("revision_conflict")

    @staticmethod
    def _target_scope(conn, target):
        row = conn.execute("SELECT home_scope FROM canonical.record WHERE revision_id = %s", (target,)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    def prepare(self, conn, principal, state):
        self._check_consent(conn, principal, state)
        scope = self._target_scope(conn, state["target"])
        return Prepared({**state, "scope_id": scope}, [], [state["target"]], {}, scope)

    def preconditions_hold(self, conn, entry):
        state = entry["replayable_state"]
        row = conn.execute("SELECT home_scope FROM canonical.record WHERE revision_id = %s",
                           (state["target"],)).fetchone()
        return row == (state["scope_id"],)

    def _write(self, txn, entry):
        state = entry["replayable_state"]
        target, tag, scope = (state[k] for k in ("target", "tag", "scope_id"))
        added = txn.conn.execute("UPDATE canonical.record SET restriction_tags = array_append(restriction_tags, %s)"
                                 " WHERE tenant_id = %s AND revision_id = %s AND home_scope = %s"
                                 " AND NOT (%s = ANY(restriction_tags))", (tag, txn.tenant_id, target, scope, tag))
        if added.rowcount:
            txn.outbox("restriction_tag_added", [target])
        # As with a removal, a batch at work on what names the text is refused, and what is staged with it goes where the
        # tag bars it (D4 §15, Amendment 27). A rendering is barred with its source, so also what names a rendering of it.
        affected = deletion._affected(txn.conn, txn.tenant_id, list(rendering.dependents(txn.conn, txn.tenant_id, target)))
        if added.rowcount:
            withdraw_staged(txn, {(home, tier, part) for home, tier, part, staged, _ in affected
                                  if staged and barred(tier, [tag])})
        # Also for a tag that stands: an older send may still be open behind it (§13.2; F-B14-01).
        return release.fence(txn, sorted({scope, *(home for home, *_ in affected)}),
                             entry["request_binding"]["principal"]).cutoff

    def apply_live(self, txn, entry):
        self._check_consent(txn.conn, entry["request_binding"]["principal"], entry["replayable_state"])
        return {"target": entry["replayable_state"]["target"], "barrier_cutoff": self._write(txn, entry)}

    def apply_decided(self, txn, entry):
        self._write(txn, entry)
