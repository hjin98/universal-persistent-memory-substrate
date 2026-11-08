"""Sessions and context-sharing groups (D4 §4.3; evidence I-1's group rule)."""
from __future__ import annotations

import psycopg

from upms import sessions
from upms.ids import new_id

from .base import TenantCase


class Sessions(TenantCase):
    def open(self, binding, key=None, parent=None, transmitter=None):
        return sessions.session_open(self.committer, owner=self.ids["owner"],
                                     transmitter=transmitter or self.ids["services"]["mcp"],
                                     request_id=new_id(), integration_name="codex",
                                     integration_build="0.166.0", binding=binding,
                                     session_key=key, forked_from_key=parent)

    def test_conservative_puts_every_session_in_one_group(self):
        a, b = self.open("conservative", "k1"), self.open("conservative", "k2")
        self.assertNotEqual(a.result["session_id"], b.result["session_id"])
        self.assertEqual(a.result["group_id"], b.result["group_id"])
        self.assertIsNone(self.sql("SELECT session_key_hmac FROM canonical.session WHERE session_id = %s",
                                   (a.result["session_id"],))[0][0])

    def test_per_session_resume_and_fork(self):
        k = "thread-" + new_id()
        a = self.open("per_session", k)
        again = self.open("per_session", k)                        # resume or compaction
        self.assertEqual((again.result["session_id"], again.result["resumed"]), (a.result["session_id"], True))
        other = self.open("per_session", "thread-" + new_id())
        self.assertNotEqual(other.result["group_id"], a.result["group_id"])
        fork = self.open("per_session", "thread-" + new_id(), parent=k)
        self.assertEqual(fork.result["group_id"], a.result["group_id"])
        orphan = self.open("per_session", "thread-" + new_id(), parent="unknown-parent")
        self.assertEqual(orphan.result, {"error": "not_found_or_unauthorized"})     # F-I3-11
        stored = self.sql("SELECT session_key_hmac FROM canonical.session WHERE session_id = %s",
                          (a.result["session_id"],))[0][0]
        self.assertNotIn(k.encode(), bytes(stored))
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(sessions.group_of(c, fork.result["session_id"], fork.position, self.tenant), a.result["group_id"])

    def test_only_the_mcp_transmitter_opens_sessions(self):
        r = self.open("conservative", transmitter=self.ids["services"]["cli"])
        self.assertEqual(r.result, {"error": "forbidden"})


class TenantBinding(TenantCase):
    """F-I3-12: a session cannot mix identities of two tenants."""

    def test_other_tenants_owner_is_refused(self):
        import os, tempfile
        from upms import bootstrap, crypto
        from upms.committer import Committer
        other_tenant = "other-" + new_id()[:6]
        kms = crypto.LocalKeyStore(os.path.join(tempfile.mkdtemp(), "k.json"))
        other = Committer(self.core_dsn, other_tenant, kms, os.urandom(32))
        other.acquire()
        try:
            ids_b = bootstrap.init_tenant(other, server_key=os.urandom(32), owner_credential=os.urandom(32),
                                          service_credentials={s: os.urandom(32) for s in bootstrap.SERVICES},
                                          quota_bytes=1 << 20)
        finally:
            other.close()
        r = sessions.session_open(self.committer, owner=ids_b["owner"], transmitter=self.ids["services"]["mcp"],
                                  request_id=new_id(), integration_name="codex", integration_build="t",
                                  binding="conservative")
        self.assertEqual(r.result, {"error": "forbidden"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.session WHERE principal_id = %s",
                                  (ids_b["owner"],)), [(0,)])
