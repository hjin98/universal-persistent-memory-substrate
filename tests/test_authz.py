"""Authentication and authorization (D4 §4.2, §4.4, §7.1, §7.2; evidence S-4)."""
from __future__ import annotations

import os

import psycopg

from upms import authz, bootstrap
from upms.authz import Caller
from upms.committer import Committer
from upms.errors import UpmsError
from upms import crypto
from upms.ids import new_id

from .base import DbCase
from .test_committer import allow


class Authz(DbCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        import tempfile
        cls.kms = crypto.LocalKeyStore(os.path.join(tempfile.mkdtemp(), "k.json"))
        cls.tenant = "authz-" + new_id()[:6]
        cls.server_key, cls.owner_cred = os.urandom(32), os.urandom(32)
        cls.committer = Committer(cls.core_dsn, cls.tenant, cls.kms, os.urandom(32))
        cls.committer.acquire()
        cls.ids = bootstrap.init_tenant(cls.committer, server_key=cls.server_key,
                                        owner_credential=cls.owner_cred,
                                        service_credentials={s: os.urandom(32) for s in bootstrap.SERVICES},
                                        quota_bytes=1 << 30)
        owner, scope = cls.ids["owner"], cls.ids["scope"]
        cls.s1, cls.s2 = new_id(), new_id()

        def setup(t):
            for s in (cls.s1, cls.s2):
                t.insert("session", {"session_id": s, "principal_id": owner, "integration_name": "codex",
                                     "integration_build": "test"})
            out = {}
            for name, session, tags, archive in (("by_s1", cls.s1, [], "active"), ("by_s2", cls.s2, [], "active"),
                                                 ("direct", None, [], "active"),
                                                 ("tagged", None, ["embargo"], "active"),
                                                 ("archived", None, [], "archived"),
                                                 ("deleted", None, [], "active")):
                rev = new_id()
                t.insert("record", {"revision_id": rev, "logical_id": rev, "kind": "event", "home_scope": scope,
                                    "owner": owner, "schema_version": 1, "source_classes": ["A"],
                                    "restriction_tags": tags, "archive_state": archive})
                t.insert("event", {"revision_id": rev, "channel": "agent_note" if session else "direct_entry",
                                   "witness_principal": owner, "source_namespace": "t",
                                   "observed_at": t.committed_at, "observed_precision": "exact",
                                   "payload_ref": "x", "payload_bytes": 0, "session_id": session,
                                   "declarations_state": "not_required"})
                out[name] = rev
            t.insert("tombstone", {"logical_or_revision_id": out["deleted"], "unit_kind": "event",
                                   "deleted_at": t.committed_at, "request_id": "r"})
            return out

        cls.rec = cls.committer.commit(principal=owner, request_id=new_id(), operation="setup",
                                       logical_args={}, result_scope=scope, authorize=allow,
                                       apply=setup).result

    @classmethod
    def tearDownClass(cls):
        cls.committer.close()

    def conn(self):
        return psycopg.connect(self.core_dsn, autocommit=True)

    def test_authenticate(self):
        with self.conn() as c:
            self.assertEqual(authz.authenticate(c, self.server_key, self.owner_cred), self.ids["owner"])
            with self.assertRaises(UpmsError) as e:
                authz.authenticate(c, self.server_key, b"wrong")
        self.assertEqual(e.exception.to_dict(), {"error": "unauthenticated"})

    def test_owner_has_all_rights_by_direct_entry(self):
        with self.conn() as c:
            self.assertEqual(authz.rights_on(c, Caller(self.ids["owner"]), self.rec["direct"]), set("rwcm"))

    def test_other_principal_cannot_tell_absent_from_unreadable(self):     # S-4
        other = Caller(self.ids["services"]["cli"])
        errors = []
        with self.conn() as c:
            for target in (self.rec["direct"], "no-such-revision"):
                with self.assertRaises(UpmsError) as e:
                    authz.require(c, other, target, "r")
                errors.append(e.exception.to_dict())
        self.assertEqual(errors[0], errors[1])
        self.assertEqual(errors[0], {"error": "not_found_or_unauthorized"})

    def test_session_grant(self):
        s1 = Caller(self.ids["owner"], self.s1)
        with self.conn() as c:
            self.assertEqual(authz.rights_on(c, s1, self.rec["by_s1"]), {"r", "w"})
            self.assertEqual(authz.rights_on(c, s1, self.rec["by_s2"]), {"r"})     # another session's record
            self.assertEqual(authz.rights_on(c, s1, self.rec["direct"]), {"r"})    # direct entry's record
            with self.assertRaises(UpmsError) as e:
                authz.require(c, s1, self.rec["by_s2"], "w")
            self.assertEqual(e.exception.code, "forbidden")
            with self.assertRaises(UpmsError) as e:
                authz.require_scope(c, s1, self.ids["scope"], "m")              # no manage for sessions
            self.assertEqual(e.exception.code, "forbidden")
            self.assertEqual(authz.rights_on(c, Caller(self.ids["owner"], "unknown-session"),
                                             self.rec["by_s1"]), set())

    def test_narrowing(self):
        owner = self.ids["owner"]
        with self.conn() as c:
            self.assertEqual(authz.rights_on(c, Caller(owner), self.rec["tagged"]), set())   # unknown tag denies
            self.assertEqual(authz.rights_on(c, Caller(owner), self.rec["deleted"]), set())
            self.assertEqual(authz.rights_on(c, Caller(owner, route="proactive"), self.rec["archived"]), set())
            self.assertEqual(authz.rights_on(c, Caller(owner), self.rec["archived"]), set("rwcm"))

    def test_other_means_tenant_humans_not_services(self):                 # F-I3-08
        cli = Caller(self.ids["services"]["cli"])
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, entries) VALUES (%s, 99, %s, 1, now(), %s)",
                 (scope, self.tenant, '[{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]'))
        try:
            with self.conn() as c:
                self.assertEqual(authz.rights_on(c, cli, self.rec["direct"]), set())
        finally:
            self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = 99", (scope,))

    def test_unknown_permission_state_denies_before_entitlement(self):     # F-I3-08
        scope = self.ids["scope"]
        saved = self.sql("SELECT revision_no, tenant_id, commit_position, committed_at, entries::text"
                         " FROM canonical.permission_revision WHERE scope_id = %s", (scope,))
        self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s", (scope,))
        try:
            with self.conn() as c:
                self.assertEqual(authz.rights_on(c, Caller(self.ids["owner"]), self.rec["direct"]), set())
                with self.assertRaises(UpmsError) as e:
                    authz.require_scope(c, Caller(self.ids["owner"]), scope, "w")
                self.assertEqual(e.exception.code, "not_found_or_unauthorized")
        finally:
            for r in saved:
                self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id,"
                         " commit_position, committed_at, entries) VALUES (%s, %s, %s, %s, %s, %s)", (scope, *r))

    def test_write_without_read_and_revoked_write(self):                    # F-I3-06 boundary
        scope, owner = self.ids["scope"], Caller(self.ids["owner"])
        for rights, outcome in (("-w--", None), ("r---", "forbidden"), ("----", "not_found_or_unauthorized")):
            self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                     " committed_at, entries) VALUES (%s, 99, %s, 1, now(), %s)",
                     (scope, self.tenant, f'[{{"who": "owner", "rights": "{rights}"}}]'))
            try:
                with self.conn() as c, self.subTest(rights=rights):
                    if outcome is None:
                        authz.require_scope(c, owner, scope, "w")
                    else:
                        with self.assertRaises(UpmsError) as e:
                            authz.require_scope(c, owner, scope, "w")
                        self.assertEqual(e.exception.code, outcome)
            finally:
                self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = 99",
                         (scope,))
