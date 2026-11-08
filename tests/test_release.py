"""Release records, release rights, barriers and exposure (D4 §13; evidence T02, T63 parts)."""
from __future__ import annotations

import psycopg

from upms import release, sessions
from upms.authz import Caller
from upms.errors import UpmsError
from upms.ids import new_id

from .base import TenantCase
from .test_committer import allow, write_note


class Releases(TenantCase):
    def note(self, marker="n", tags=None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                                     logical_args={"m": new_id()}, result_scope=scope, authorize=allow,
                                     apply=lambda t: write_note(t, owner=owner, scope=scope, marker=marker)
                                     ).result["revision_id"]

    def state(self, right):
        return self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]

    def held(self):
        return release.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c1", process_id="p1")

    def test_release_flow(self):
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall",
                           items=[item])
        self.assertEqual((r["released"], self.state(h.right_id)), ([item], "committed"))
        self.assertEqual(self.sql("SELECT kind FROM canonical.record WHERE revision_id = %s",
                                  (r["release_id"],)), [("release",)])
        release.begin_send(self.committer, h.right_id)
        release.end_send(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "sent")

    def test_unreadable_items_are_withheld(self):
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["services"]["cli"]), operation="recall",
                           items=[item, "absent"])
        self.assertEqual((r["released"], r["withheld"]), ([], [item, "absent"]))

    def test_barrier_fences_unsent_rights(self):                       # T02 part
        item = self.note()
        held, committed = self.held(), self.held()
        release.commit(self.committer, committed, caller=Caller(self.ids["owner"]), operation="recall",
                       items=[item])
        fenced = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).fenced
        self.assertEqual(set(fenced), {held.right_id, committed.right_id})
        with self.assertRaises(UpmsError) as e:
            release.begin_send(self.committer, committed.right_id)
        self.assertEqual(e.exception.code, "release_revoked")
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, held, caller=Caller(self.ids["owner"]), operation="recall",
                           items=[item])
        self.assertEqual(e.exception.code, "release_revoked")
        # A right taken after the barrier is not fenced by it.
        later = self.held()
        release.commit(self.committer, later, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, later.right_id)
        release.end_send(self.committer, later.right_id)

    def test_barrier_waits_for_senders_and_fails_at_deadline(self):
        item = self.note()
        h = self.held()
        release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, h.right_id)
        cutoff = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).cutoff
        t = [0.0]
        with self.assertRaises(UpmsError) as e:
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=1.0,
                                     clock=lambda: t[0], sleep=lambda s: t.__setitem__(0, t[0] + 0.5))
        self.assertEqual(e.exception.code, "barrier_deadline_failed")
        release.connection_lost(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "uncertain")            # still blocking
        with self.assertRaises(UpmsError):
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)
        release.process_exited(self.committer, h.right_id)
        self.assertEqual(self.state(h.right_id), "aborted")
        release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)

    def test_barrier_does_not_wait_for_newer_rights(self):              # F-I7-03
        item = self.note()
        older = self.held()
        release.commit(self.committer, older, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, older.right_id)
        cutoff = release._internal(self.committer, lambda t: release.fence(t, [self.ids["scope"]])).cutoff
        newer = self.held()                                  # taken after the barrier
        release.commit(self.committer, newer, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        release.begin_send(self.committer, newer.right_id)
        with self.assertRaises(UpmsError):                   # the older sender still blocks
            release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)
        release.end_send(self.committer, older.right_id)
        release.wait_for_senders(self.committer, cutoff, deadline_seconds=0.0)   # the newer one does not
        release.end_send(self.committer, newer.right_id)

    def test_epochs_moved_since_check_are_revalidated(self):
        item = self.note()
        h = self.held()
        self.note()                                                        # advances only the evidence epoch
        self.sql("UPDATE canonical.epoch SET barrier_epoch = barrier_epoch + 1 WHERE scope_id = %s",
                 (self.ids["scope"],))
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"]), operation="recall", items=[item])
        self.assertEqual(r["released"], [item])
        recorded = self.sql("SELECT barrier_epochs_at_check FROM canonical.release_right WHERE right_id = %s",
                            (h.right_id,))[0][0]
        self.assertEqual(recorded, {self.ids["scope"]: self.sql(
            "SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.ids["scope"],))[0][0]})

    def test_exposure_edge_covers_the_groups_releases(self):           # §13.3
        s = sessions.session_open(self.committer, owner=self.ids["owner"], transmitter=self.ids["services"]["mcp"],
                                  request_id=new_id(), integration_name="codex", integration_build="t",
                                  binding="conservative").result
        item = self.note()
        h = self.held()
        r = release.commit(self.committer, h, caller=Caller(self.ids["owner"], s["session_id"]),
                           operation="recall", items=[item])
        owner, scope = self.ids["owner"], self.ids["scope"]
        note = {}

        def write(t):
            note.update(write_note(t, owner=owner, scope=scope, marker="from session"))
            release.exposure_edge(t, note["revision_id"], s["session_id"])
            return note

        w = self.committer.commit(principal=owner, request_id=new_id(), operation="save_note",
                                  logical_args={}, result_scope=scope, authorize=allow, apply=write)
        parent = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
                          " AND edge_kind = 'exposed_to_session_releases'", (note["revision_id"],))[0][0]
        group, pos = parent.removeprefix("releases:").rsplit("@", 1)
        self.assertEqual((group, int(pos)), (s["group_id"], w.position))
        with psycopg.connect(self.core_dsn) as c:
            self.assertIn(r["release_id"], release.releases_covered(c, group, int(pos), self.tenant))
            self.assertNotIn(r["release_id"], release.releases_covered(c, group, r["position"] - 1, self.tenant))



class TenantBinding(TenantCase):

    """F-I4-05 and F-I4-06: sessions and release rights stay inside their tenant."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from .base import second_tenant
        cls.b = second_tenant(cls.core_dsn)
        cls.b_session = sessions.session_open(
            cls.b["committer"], owner=cls.b["owner"], transmitter=cls.b["services"]["mcp"],
            request_id=new_id(), integration_name="codex", integration_build="t",
            binding="conservative").result["session_id"]

    @classmethod
    def tearDownClass(cls):
        cls.b["committer"].close()
        super().tearDownClass()

    def test_another_principals_session_grants_nothing(self):          # F-I4-05
        from upms import authz
        owner, scope = self.ids["owner"], self.ids["scope"]
        item = self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                                     logical_args={}, result_scope=scope, authorize=allow,
                                     apply=lambda t: write_note(t, owner=owner, scope=scope, marker="a")
                                     ).result["revision_id"]
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(authz.rights_on(c, Caller(owner, self.b_session), item), set())
            self.assertEqual(authz.rights_on(c, Caller(owner), item), set("rwcm"))
        h = release.hold(self.committer, scopes=[scope], connection_id="c", process_id="p")
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, h, caller=Caller(owner, self.b_session), operation="recall",
                           items=[item])
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")

    def test_foreign_principal_without_session_is_refused(self):         # F-I8-02
        from upms import authz
        h = release.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c", process_id="p")
        before = self.sql("SELECT count(*) FROM canonical.record WHERE kind = 'release' AND tenant_id = %s",
                          (self.tenant,))[0][0]
        with self.assertRaises(UpmsError) as e:
            release.commit(self.committer, h, caller=Caller(self.b["owner"]), operation="recall", items=[])
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                  (h.right_id,)), [("held",)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE kind = 'release' AND tenant_id = %s",
                                  (self.tenant,))[0][0], before)

    def test_mixed_tenant_rows_are_refused_by_the_database(self):         # F-I8-02, defence in depth
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self.sql("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                     " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                     " VALUES ('mixed', %s, 1, now(), 'mixed', 'release', %s, %s, 1, '{A}')",
                     (self.tenant, self.ids["scope"], self.b["owner"]))

    def test_foreign_owner_field_grants_no_entitlement(self):            # F-I8-02, authorization
        from upms import authz
        rev = "mixed-" + new_id()[:8]
        with psycopg.connect(self.super_dsn, autocommit=True) as c:
            c.execute("SET session_replication_role = replica")         # bypass the foreign keys
            c.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                      " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                      " VALUES (%s, %s, 1, now(), %s, 'release', %s, %s, 1, '{A}')",
                      (rev, self.tenant, rev, self.ids["scope"], self.b["owner"]))
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(authz.rights_on(c, Caller(self.b["owner"]), rev), set())

    def test_rights_cannot_name_another_tenants_scope(self):            # F-I4-06
        with self.assertRaises(UpmsError) as e:
            release.hold(self.committer, scopes=[self.b["scope"]], connection_id="c", process_id="p")
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")
        b_right = release.hold(self.b["committer"], scopes=[self.b["scope"]], connection_id="c", process_id="p")
        with self.assertRaises(UpmsError):                               # A cannot move B's right
            release.cancel(self.committer, b_right.right_id)


    def test_exposure_cannot_name_another_tenants_session(self):        # F-I5-05
        owner, scope = self.ids["owner"], self.ids["scope"]

        def write(t):
            note = write_note(t, owner=owner, scope=scope, marker="exposure")
            release.exposure_edge(t, note["revision_id"], self.b_session)
            return note

        r = self.committer.commit(principal=owner, request_id=new_id(), operation="save_note",
                                  logical_args={}, result_scope=scope, authorize=allow, apply=write)
        self.assertEqual(r.result, {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.ancestry_edge WHERE parent_ref LIKE %s",
                                  ("%" + self.b_session + "%",)), [(0,)])
