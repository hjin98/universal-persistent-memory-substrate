"""Credential replacement on restore, increment 6a (D4 0.51 §14.7, §4.2; evidence 1.53 BK-11 in the
parts this slice builds: the serving branches (a) to (d) and (f) at library level; (e) and (g) are
not built, see ``src/upms/README.md``, reading I-56)."""
from __future__ import annotations

import base64
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest import mock

import psycopg

from upms import archive, backup_worker, credentials as creds, crypto, recovery_log as rl, restore, sessions
from upms.backup import Writer
from upms.bootstrap import SERVICES
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from . import test_restore
from .child_environment import ChildEnvironments
from .test_backup import LOG_KEY, PG_BIN, Crash, crash_at
from .test_restore import RestoreCase, perm_args

# The permission, configuration and grant tables, compared at the cut with D4 §14.6's restore
# columns excluded; the session grant of this slice is the scope configuration's default grant.
KINDS = ("absent", "unreadable", "malformed", "not_an_object", "undecodable_key", "deeply_nested")
PRESERVED = (("permission_revision", ("restore_ref",)), ("scope_config", ("restore_ref",)),
             ("session_group_history", ()))


def raw(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def encodings(secret: bytes) -> list[bytes]:
    # Without the padding, so that both the padded and the unpadded form are found.
    return [secret, secret.hex().encode(), *(encode(secret).rstrip(b"=")
                                             for encode in (base64.b64encode, base64.urlsafe_b64encode))]


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Replacement(RestoreCase):
    """BK-11: an archive of a provisioned instance holding a planted unresolved entry P, and the
    machine lost; each serving branch restores it as the owner's instance on a new machine."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.o1 = creds.read_credential(cls.credential_places.path("owner"))
        cls.s1 = {s: creds.read_credential(cls.credential_places.path(s)) for s in SERVICES}
        cls.old_server_key = cls.kms.get_secret(creds.SERVER_KEY_SECRET)
        cls.session_key = "stable-" + new_id()[:8]
        cls.session_id = sessions.session_open(
            cls.committer, owner=cls.owner, transmitter=cls.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="t", binding="per_session",
            session_key=cls.session_key).result["session_id"]
        # P (evidence 1.53 BK-11's plant at ``log.after_local_append``): the process stops after P's
        # operation entry is appended and before its canonical commit, and the archive is built
        # with P undecided and no idempotency row for it. The writer's own first logged operation
        # after the build then resolves P (``_resolve_before``), which stands in for the release:
        # the surviving log holds P's decision.
        cls.scope = cls.ids["scope"]
        cur = cls.sql_cls("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                          (cls.scope,))[0][0]
        cls.p_rid = new_id()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.p_rid, operation="permission_revision",
                            args=perm_args(cls.scope, cur, "r---"))
            except Crash:
                pass
        cls.p_position = cls.log.head
        out = cls.writer(cls, prefix_deadline_s=0.2).run()
        assert [o.state for o in out] == ["current"], out
        cls.path = os.path.join(cls.target["locator"]["path"], out[0].name)
        cls.surviving = cls.local_log.raw()
        assert [e.body["kind"] for e in cls.log.entries() if e.body.get("decides") == cls.p_position] == ["commit"]

    @classmethod
    def sql_cls(cls, query, params=()):
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            return c.execute(query, params).fetchall()

    # ------------------------------------------------------------------ helpers

    def gate(self, core: str, data: str, places, trace=None, hook=lambda p: None) -> creds.Authenticator:
        auth = creds.Authenticator(core, crypto.LocalKeyStore(restore.Places(data).keys), trace=trace)
        auth.start(places, hook=hook)
        return auth

    def secrets_at(self, places) -> dict:
        return {p: creds.read_credential(places.path(p)) for p in places.places()}

    def refused(self, auth, credential) -> None:
        with self.assertRaises(UpmsError) as e:
            auth.authenticate(credential)
        self.assertEqual((e.exception.code, e.exception.fields), ("unauthenticated", {}))

    def principals(self, dsn: str) -> dict:
        return {r[0]: r for r in self.q(dsn, "SELECT principal_id, tenant_id, commit_position, committed_at,"
                                             " principal_kind, service_name, credential_hmac"
                                             " FROM canonical.principal WHERE tenant_id = %s", (self.tenant,))}

    def check_c1(self, dsn: str, cut: int) -> dict:
        """C1: every principal row is the archive's in every field but ``credential_hmac``, which
        differs in every row; the permission, configuration and grant tables are the archive's."""
        restored, source = self.principals(dsn), self.principals(self.super_dsn)
        self.assertEqual(set(restored), set(source))
        self.assertEqual(len(restored), 1 + len(SERVICES))
        for pid, row in restored.items():
            self.assertEqual(row[:6], source[pid][:6])
            self.assertFalse(row[6] == source[pid][6], "an archived credential hash was kept")
        for table, ex in PRESERVED:
            self.assertEqual(self.digest(dsn, table, cut, ex), self.digest(self.super_dsn, table, cut, ex), table)
        return restored

    def check_serving(self, auth, places, *, old_owner: bytes, old_services: dict) -> dict:
        """After a serving branch opens: the old and an absent credential are refused with nothing
        else; the new owner and service secrets authenticate as their principals."""
        self.refused(auth, old_owner)
        for s in SERVICES:
            self.refused(auth, old_services[s])
        self.refused(auth, os.urandom(32))
        new = self.secrets_at(places)
        self.assertFalse(new["owner"] == old_owner, "the owner's credential was kept")
        self.assertEqual(auth.authenticate(new["owner"]), self.owner)
        for s in SERVICES:
            self.assertFalse(new[s] == old_services[s], "a service credential was kept")
            self.assertEqual(auth.authenticate(new[s]), self.ids["services"][s])
        for p in places.places():
            self.assertEqual(os.stat(places.path(p)).st_mode & 0o777, 0o600)
            self.assertEqual(glob.glob(places.path(p) + ".pending-*"), [])
        return new

    def check_record(self, dsn: str, rid: str, new: dict, places) -> None:
        """C3: ``credentials_replaced`` in the record and the ``restore`` entry names the time and every
        principal, with no secret or hash; the restore line states the replacement."""
        rec = self.q(dsn, "SELECT credentials_replaced FROM canonical.restore_record WHERE restore_id = %s",
                     (rid,))[0][0]
        self.assertEqual(set(rec), {"at", "principals"})
        self.assertEqual(sorted(rec["principals"]), sorted([self.owner, *self.ids["services"].values()]))
        rp = restore.Places(self.data_of[rid])
        log = rl.RecoveryLog(crypto.LocalKeyStore(rp.keys).get_secret(restore.LOG_KEY_SECRET),
                             rl.FileLogCopy(rp.log), None)
        entries = [e.body for e in log.entries() if e.body["kind"] == "restore"
                   and e.body["replayable_state"]["restore_id"] == rid]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["replayable_state"]["credentials_replaced"], rec)
        hashes = [bytes(r[6]) for r in self.principals(dsn).values()]
        text = json.dumps(rec).encode() + json.dumps(entries[0]).encode()
        for value in [*new.values(), *hashes]:
            for enc in encodings(value):
                self.assertFalse(enc in text, "a secret or a hash in the restore record or its log entry")
        with psycopg.connect(dsn, autocommit=True) as c:
            lines = restore.status(c, self.tenant)["restore_lines"]
        self.assertTrue(any(f"credentials replaced at {rec['at']}" in ln and f"(restore {rid})" in ln
                            for ln in lines), lines)

    def run_restore(self, *, surviving=None, places=None, hook=lambda p: None, trace=None, c1=None):
        admin, core, data = self.fresh()
        places = places or self.places()
        log_path = None
        if surviving is not None:
            log_path = os.path.join(self.dir("surviving"), "local.log")
            with open(log_path, "wb") as f:
                f.write(surviving)

        def hooked(p):
            if p == "restore.after_load" and c1 is not None:
                c1.append(self.check_c1(admin, self.validated(self.path).manifest["cut"]))
                # The snapshot holds no idempotency row for P.
                self.assertEqual(self.q(admin, "SELECT count(*) FROM canonical.idempotency WHERE log_position = %s",
                                        (self.p_position,)), [(0,)])
            hook(p)
        with mock.patch("builtins.input", return_value="yes"):
            out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                pg_bin=PG_BIN, confirm=lambda info: True, credentials=places,
                                surviving=log_path, owner=self.live_owner(),
                                hook=hooked, trace=trace)
        out.update(admin=admin, core=core, data=data, places=places)
        if "restore_id" in out:
            self.data_of[out["restore_id"]] = data
        return out

    def setUp(self):
        self.data_of: dict = {}

    def children(self) -> ChildEnvironments:
        """From here to the test's end, the product's child programs save the environment they receive."""
        children = ChildEnvironments(self.dir("children"), PG_BIN)
        self.enterContext(children.observed(sys.modules[__name__], test_restore))
        return children

    def scan(self, needles: list[bytes], allowed: set[str], roots: list[str], dsn: str) -> None:
        """No needle outside the allowed files: every file under the roots, a dump of the
        database and the process environment."""
        for root in roots:
            for dirpath, _, files in os.walk(root):
                for name in files:
                    f = os.path.join(dirpath, name)
                    if os.path.abspath(f) in allowed:
                        continue
                    with open(f, "rb") as fh:
                        data = fh.read()
                    for n in needles:
                        self.assertFalse(n in data, f"a secret in {f}")
        dump = subprocess.run([os.path.join(PG_BIN, "pg_dump"), "-d", dsn], capture_output=True, check=True).stdout
        env = "\0".join(f"{k}={v}" for k, v in os.environ.items()).encode()
        for n in needles:
            self.assertFalse(n in dump, "a secret in the database")
            self.assertFalse(n in env, "a secret in the process environment")

    # ------------------------------------------------------------------ the archive

    def test_the_archive_holds_p_undecided_and_never_the_server_key(self):
        v = self.validated(self.path)
        self.assertEqual(v.manifest["closure"], {"closure": "undecided", "positions": [self.p_position]})
        with open(v.part("log/log.bin"), "rb") as f:
            chain = rl.authenticated_prefix(LOG_KEY, rl.read_frames(f.read())[0])
        self.assertIn(self.p_position, [e.position for e in chain])
        self.assertFalse([e for e in chain if e.body.get("decides") == self.p_position])
        # The key part, decrypted, holds the scope keys, the log key and the signing key only.
        keys = v.keys()
        self.assertEqual(set(keys), {"scope_keys", "log_key", "archive_signing_key"})
        text = json.dumps(keys).encode()
        for enc in encodings(self.old_server_key):
            self.assertFalse(enc in text, "the server key is in the archive's key part")
        workdir = os.path.dirname(v.part("manifest.json"))
        self.scan(encodings(self.old_server_key), set(), [workdir, self.target["locator"]["path"]], self.super_dsn)

    # ------------------------------------------------------------------ (a) the archive alone

    def test_a_archive_alone_replaces_every_credential_under_containment(self):
        children = self.children()
        c1 = []
        trace = creds.Trace()
        out = self.run_restore(c1=c1, trace=trace)
        self.assertEqual(out["state"], "restore_unproven")
        rid, places = out["restore_id"], out["places"]
        # The renames completed before step 2's prompt.
        self.assertEqual([e[2] for e in trace.events if e[1] == "rename"], places.places())
        auth = self.gate(out["core"], out["data"], places)
        new = self.check_serving(auth, places, old_owner=self.o1, old_services=self.s1)
        # The acknowledgment without re-authentication by the new owner credential is refused.
        for wrong in (self.o1, os.urandom(32)):
            with self.assertRaises(UpmsError) as e:
                restore.acknowledge_unproven(rid, core_conninfo=out["core"], data_dir=out["data"],
                                             confirm_warning=lambda w: True, auth=auth, owner_credential=wrong)
            self.assertEqual(e.exception.code, "unauthenticated")
        with self.assertRaises(UpmsError) as e:
            restore.acknowledge_unproven(rid, core_conninfo=out["core"], data_dir=out["data"],
                                         confirm_warning=lambda w: True, auth=auth, owner_credential=new["mcp"])
        self.assertEqual(e.exception.code, "forbidden")
        self.assertEqual(self.q(out["core"], "SELECT state FROM upms_meta.restore_state")[0][0], "closed_unproven")
        done = restore.acknowledge_unproven(rid, core_conninfo=out["core"], data_dir=out["data"],
                                            confirm_warning=lambda w: True, auth=auth, owner_credential=new["owner"])
        self.assertEqual(done["state"], "open")
        # C3.
        self.check_record(out["core"], rid, new, places)
        self.assertEqual(done["unresolved_entries"], [self.p_position])
        # The principal rows are still C1's after replay and the record.
        self.assertTrue(self.principals(out["core"]) == c1[0], "a principal row changed after the load")
        # The earlier session is ended (§14.6).
        self.assertEqual(self.q(out["core"], "SELECT ended_by_restore FROM canonical.session WHERE session_id = %s",
                                (self.session_id,)), [(rid,)])
        # C4: the set-aside and the review, each by the new owner credential; the old one is refused.
        c, kms, log, ops = self.opened(out)
        with self.assertRaises(UpmsError) as e:
            restore.resolve(ops, auth=auth, owner_credential=self.o1, position=self.p_position, choice="set_aside")
        self.assertEqual(e.exception.code, "unauthenticated")
        r = restore.resolve(ops, auth=auth, owner_credential=new["owner"], position=self.p_position,
                            choice="set_aside")
        self.assertEqual(r["resolution"].outcome, "committed")
        self.assertEqual([e.body["kind"] for e in log.entries() if e.body.get("decides") == self.p_position],
                         ["disposition"])
        with psycopg.connect(out["core"], autocommit=True) as conn:
            items = restore.review_items(conn, self.scope)
        rv = restore.review(ops, auth=auth, owner_credential=new["owner"], scope_id=self.scope, restore_id=rid,
                            eligible_processors=items["eligible_processors"], entries=items["permission_entries"],
                            default_session_grant=items["default_session_grant"])
        self.assertEqual(rv.outcome, "committed", rv.result)
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.scope_config WHERE scope_id = %s"
                                             " AND restore_ref = %s", (self.scope, rid))[0][0], 1)
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.permission_revision"
                                             " WHERE scope_id = %s AND restore_ref = %s", (self.scope, rid))[0][0], 1)
        # The scan: the new server key only in the instance's KMS, each new secret only in its file.
        key = kms.get_secret(creds.SERVER_KEY_SECRET)
        self.assertFalse(key == self.old_server_key, "the server key was kept")
        roots = [out["data"], places.owner_dir, places.service_dir, os.path.dirname(self.validated(self.path)
                                                                                    .part("manifest.json"))]
        self.scan(encodings(key), {os.path.abspath(restore.Places(out["data"]).keys)}, roots, out["admin"])
        for p, secret in new.items():
            self.scan(encodings(secret), {os.path.abspath(places.path(p))}, roots, out["admin"])
        # (f): an archive of the restored instance, the machine lost again, and a second restore.
        third = self.second_restore(out, c, kms, log, ops, new)
        self.check_children(children, [self.o1, *self.s1.values(), *new.values(), *third.values(),
                                       self.old_server_key, key],
                            [("pg_restore", "--single-transaction"), ("pg_dump", "--data-only")])

    def check_children(self, children, secrets, expected) -> None:
        children.check(self, [e for secret in secrets for e in encodings(secret)], expected)

    @unittest.skipUnless(shutil.which("rclone"), "needs rclone's local backend")
    def test_the_transfer_worker_and_rclone_receive_no_secret_of_the_restored_instance(self):
        children = self.children()
        out = self.run_restore()
        os.mkdir(os.path.join(out["data"], "pg"), 0o700)
        private = Path(self.dir("private"))
        conf = private / "rclone.conf"
        conf.touch(0o600)
        conf.write_text("[fixture]\ntype = local\n")
        with (private / "lock").open("ab") as lock, backup_worker.start(
                str(conf), self.tenant, nullcontext(lock.fileno()), data_dir=out["data"]) as worker:
            self.assertEqual(set(worker.config_dump()), {"fixture"})
        key = crypto.LocalKeyStore(restore.Places(out["data"]).keys).get_secret(creds.SERVER_KEY_SECRET)
        self.check_children(children, [key, *self.secrets_at(out["places"]).values()],
                            [("python", "upms.backup_worker"), ("rclone", "config")])

    def second_restore(self, out, c, kms, log, ops, new):
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = Writer(ops=ops, store=store, kms=kms, log_key=kms.get_secret(restore.LOG_KEY_SECRET),
                   instance=self.instance, data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                   recovery_principal=self.ids["services"]["recovery"])
        built = w.run()
        self.assertEqual([b.state for b in built], ["current"], built)
        path2 = os.path.join(self.target["locator"]["path"], built[0].name)
        v2 = self.validated(path2)
        workdir = os.path.dirname(v2.part("manifest.json"))
        self.scan(encodings(kms.get_secret(creds.SERVER_KEY_SECRET)), set(), [workdir], out["admin"])
        c.close()
        admin, core, data = self.fresh()
        places2 = self.places()
        second = restore.begin(v2, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                               confirm=lambda info: True, credentials=places2)
        auth2 = self.gate(core, data, places2)
        third = self.check_serving(auth2, places2, old_owner=new["owner"],
                                   old_services={s: new[s] for s in SERVICES})
        for p in places2.places():
            self.assertFalse(third[p] == new[p], "a credential was kept")
        self.refused(auth2, self.o1)
        self.assertEqual(second["state"], "restore_unproven")
        # Opened by the third owner credential, and C3 for the second restore (F-R6A6A-02): an archive
        # that already holds a restore record gets a new one naming the second replacement.
        self.data_of[second["restore_id"]] = data
        with self.assertRaises(UpmsError):
            restore.acknowledge_unproven(second["restore_id"], core_conninfo=core, data_dir=data,
                                         confirm_warning=lambda w: True, auth=auth2, owner_credential=new["owner"])
        done = restore.acknowledge_unproven(second["restore_id"], core_conninfo=core, data_dir=data,
                                            confirm_warning=lambda w: True, auth=auth2,
                                            owner_credential=third["owner"])
        self.assertEqual(done["state"], "open")
        self.check_record(core, second["restore_id"], third, places2)
        first_rec = self.q(core, "SELECT credentials_replaced FROM canonical.restore_record WHERE restore_id = %s",
                           (out["restore_id"],))[0][0]
        second_rec = self.q(core, "SELECT credentials_replaced FROM canonical.restore_record WHERE restore_id = %s",
                            (second["restore_id"],))[0][0]
        self.assertNotEqual(first_rec["at"], second_rec["at"])
        self.assertEqual(sorted(first_rec["principals"]), sorted(second_rec["principals"]))
        self.assertTrue(self.secrets_at(places2) == third, "a credential changed after the restore")
        return third

    # ------------------------------------------------------------------ (b) proven

    def test_b_proven_restore_keeps_the_session_for_a_transmitter_with_its_new_secret(self):
        c1 = []
        out = self.run_restore(surviving=self.surviving, c1=c1)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["proof"], "proven")
        # C2: the replayed revisions are the surviving log's, and the principals are still C1's.
        self.assertTrue(self.principals(out["core"]) == c1[0], "a principal row changed after the load")
        # P was released after the build and committed; the surviving log decides it.
        self.assertEqual(out["unresolved_entries"], [])
        rights = {e["who"]: e["rights"] for e in self.q(
            out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                         " ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0][0]}
        self.assertEqual(rights["other"], "r---")
        auth = self.gate(out["core"], out["data"], out["places"])
        new = self.check_serving(auth, out["places"], old_owner=self.o1, old_services=self.s1)
        self.check_record(out["core"], out["restore_id"], new, out["places"])
        self.assertEqual(self.q(out["core"], "SELECT ended_by_restore FROM canonical.session WHERE session_id = %s",
                                (self.session_id,)), [(None,)])
        # The old transmitter secret obtains no principal; the new one resumes the session.
        self.refused(auth, self.s1["mcp"])
        transmitter = auth.authenticate(new["mcp"])
        c, kms, log, ops = self.opened(out)
        r = sessions.session_open(c, owner=self.owner, transmitter=transmitter, request_id=new_id(),
                                  integration_name="codex", integration_build="t", binding="per_session",
                                  session_key=self.session_key)
        self.assertEqual(r.result["session_id"], self.session_id)

    # ------------------------------------------------------------------ (c) interrupted load

    def test_c_an_interrupted_load_replaces_nothing_and_the_next_restore_removes_its_files(self):
        places = self.places()
        # This machine already holds provisioned files (copies of O1 and S1).
        for p in places.places():
            creds._write_secret(places.path(p), self.o1 if p == "owner" else self.s1[p])
        before = {p: raw(places.path(p)) for p in places.places()}
        fired = []

        def hook(p):
            if p == "restore.mid_load":
                fired.append(p)
                raise Crash(p)
        with self.assertRaises(Crash):
            self.run_restore(places=places, hook=hook)
        self.assertEqual(fired, ["restore.mid_load"])
        self.assertTrue({p: raw(places.path(p)) for p in places.places()} == before, "a provisioned file changed")
        stale = {p: glob.glob(places.path(p) + ".pending-*") for p in places.places()}
        self.assertTrue(all(len(v) == 1 for v in stale.values()), stale)
        stale_secrets = {p: creds.read_credential(v[0]) for p, v in stale.items()}
        # The next restore into a fresh instance, on the same machine.
        out = self.run_restore(places=places)
        for v in stale.values():
            self.assertFalse(os.path.exists(v[0]))
        auth = self.gate(out["core"], out["data"], places)
        for secret in stale_secrets.values():
            self.refused(auth, secret)
        self.check_serving(auth, places, old_owner=self.o1, old_services=self.s1)

    def test_c_an_interrupted_instance_authenticates_nothing(self):
        places = self.places()
        admin, core, data = self.fresh()
        with self.assertRaises(Crash):
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=places,
                          hook=crash_at("restore.mid_load"))
        auth = self.gate(core, data, places)
        for p in places.places():
            (pending,) = glob.glob(places.path(p) + ".pending-*")
            self.refused(auth, creds.read_credential(pending))
            self.assertFalse(os.path.exists(places.path(p)))
        self.refused(auth, self.o1)

    # ------------------------------------------------------------------ (d) start-up held between renames

    def test_d_startup_completes_the_renames_before_it_authenticates(self):
        for variant in ("product", "mutant"):
            with self.subTest(variant=variant):
                self.held_startup(variant)

    def held_startup(self, variant):
        places = self.places()
        trace = creds.Trace()
        admin, core, data = self.fresh()
        fired = []

        def stop(p):
            if p == "restore.mid_credential_rename":
                fired.append(p)
                raise Crash(p)
        with self.assertRaises(Crash):
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=places, hook=stop, trace=trace)
        self.assertEqual([e[2] for e in trace.events if e[1] == "rename"], ["owner"])
        o2 = creds.read_credential(places.path("owner"))            # already renamed
        self.assertTrue(all(glob.glob(places.path(s) + ".pending-*") for s in SERVICES))
        held, release = threading.Event(), threading.Event()
        kms = crypto.LocalKeyStore(restore.Places(data).keys)
        cls = creds.Authenticator if variant == "product" else MutantStartup
        auth = cls(core, kms, trace=trace)

        def hold(p):
            if p == "restore.hold_startup_rename":
                fired.append(p)
                held.set()
                assert release.wait(30)
        t = threading.Thread(target=auth.start, args=(places,), kwargs={"hook": hold})
        t.start()
        self.assertTrue(held.wait(30))
        # While start-up is held, O2 is not authenticated and nothing it requests commits.
        self.refused(auth, o2)
        rid = self.q(core, "SELECT restore_id FROM upms_meta.restore_state")[0][0]
        with self.assertRaises(UpmsError):
            restore.acknowledge_unproven(rid, core_conninfo=core, data_dir=data, confirm_warning=lambda w: True,
                                         auth=auth, owner_credential=o2)
        self.assertEqual(self.q(core, "SELECT state FROM upms_meta.restore_state")[0][0], "closed_unproven")
        if variant == "mutant":
            auth.on_enabled = lambda: auth.authenticate(o2)          # a connection right at release
        release.set()
        t.join(30)
        self.assertEqual(fired, ["restore.mid_credential_rename", "restore.hold_startup_rename"])
        self.assertEqual(auth.authenticate(o2), self.owner)
        ok = creds.renames_precede_authentication(trace, places)
        if variant == "product":
            self.assertTrue(ok, trace.events)
        else:
            self.assertFalse(ok, trace.events)                       # the oracle catches the mutant


    # ------------------------------------------------------------------ the gate is the target's (F-R6A6A-01)

    def test_owner_commands_refuse_another_instances_gate_and_credential(self):
        """Two instances restored from one archive share every identity; an owner command on one
        never accepts the other's gate or credential, nor the source's."""
        b = self.run_restore()
        c = self.run_restore()
        gate_b = self.gate(b["core"], b["data"], b["places"])
        gate_c = self.gate(c["core"], c["data"], c["places"])
        gate_a = creds.Authenticator(self.core_dsn, self.kms)
        gate_a.start(self.credential_places)
        o_b, o_c = (creds.read_credential(x["places"].path("owner")) for x in (b, c))
        rid = c["restore_id"]
        for gate, cred in ((gate_b, o_b), (gate_a, self.o1), (gate_c, o_b), (gate_b, o_c), (gate_a, o_c)):
            with self.assertRaises(UpmsError) as e:
                restore.acknowledge_unproven(rid, core_conninfo=c["core"], data_dir=c["data"],
                                             confirm_warning=lambda w: True, auth=gate, owner_credential=cred)
            self.assertEqual(e.exception.code, "unauthenticated")
            self.assertEqual(self.q(c["core"], "SELECT state FROM upms_meta.restore_state")[0][0], "closed_unproven")
        done = restore.acknowledge_unproven(rid, core_conninfo=c["core"], data_dir=c["data"],
                                            confirm_warning=lambda w: True, auth=gate_c, owner_credential=o_c)
        self.assertEqual(done["state"], "open")
        self.data_of[rid] = c["data"]
        _, kms, log, ops = self.opened(c)
        head = log.head
        with psycopg.connect(c["core"], autocommit=True) as conn:
            items = restore.review_items(conn, self.scope)
        for gate, cred in ((gate_b, o_b), (gate_a, self.o1), (gate_c, o_b)):
            with self.assertRaises(UpmsError) as e:
                restore.resolve(ops, auth=gate, owner_credential=cred, position=self.p_position, choice="set_aside")
            self.assertEqual(e.exception.code, "unauthenticated")
            with self.assertRaises(UpmsError) as e:
                restore.review(ops, auth=gate, owner_credential=cred, scope_id=self.scope, restore_id=rid,
                               eligible_processors=items["eligible_processors"], entries=items["permission_entries"],
                               default_session_grant=items["default_session_grant"])
            self.assertEqual(e.exception.code, "unauthenticated")
        self.assertEqual(log.head, head)                       # nothing logged
        self.assertEqual(self.q(c["core"], "SELECT count(*) FROM canonical.scope_config WHERE restore_ref = %s",
                                (rid,))[0][0], 0)
        # The service credentials of the right instance are still refused as owners.
        with self.assertRaises(UpmsError) as e:
            restore.resolve(ops, auth=gate_c, owner_credential=creds.read_credential(c["places"].path("cli")),
                            position=self.p_position, choice="set_aside")
        self.assertEqual(e.exception.code, "forbidden")
        r = restore.resolve(ops, auth=gate_c, owner_credential=o_c, position=self.p_position, choice="set_aside")
        self.assertEqual(r["resolution"].outcome, "committed")

    # ------------------------------------------------------------------ a failing target store (F-R6AR-01)

    def test_owner_commands_refuse_a_failing_target_store_and_change_nothing(self):
        """A target key store that is absent, unreadable, malformed, not an object, or whose server
        key does not decode (F-R6AS-01), or nested past the parser's limit (F-R6AT-01) refuses every owner command
        ``unauthenticated`` before anything changes, and is never created or rewritten."""
        b = self.run_restore()
        c = self.run_restore()
        gate_b, gate_c = self.gate(b["core"], b["data"], b["places"]), self.gate(c["core"], c["data"], c["places"])
        o_b, o_c = (creds.read_credential(x["places"].path("owner")) for x in (b, c))
        keys = restore.Places(c["data"]).keys
        saved = raw(keys)

        def failing(kind):
            if kind == "absent":
                os.unlink(keys)
            elif kind == "unreadable":
                os.chmod(keys, 0)
            elif kind == "malformed":
                with open(keys, "w") as f:
                    f.write("{not json")
            elif kind == "not_an_object":
                with open(keys, "w") as f:
                    f.write("[]")
            elif kind == "deeply_nested":               # valid JSON past the parser's nesting limit
                with open(keys, "w") as f:
                    f.write("[" * 100000 + "1" + "]" * 100000)
            else:                                   # valid JSON; only the server key does not decode
                body = json.loads(saved)
                v = body[creds.SERVER_KEY_SECRET]
                body[creds.SERVER_KEY_SECRET] = "g" + v[1:]
                with open(keys, "w") as f:
                    json.dump(body, f)

        def repaired():
            if os.path.exists(keys):
                os.chmod(keys, 0o600)
                os.unlink(keys)
            fd = os.open(keys, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(saved)

        shown = []
        for kind in KINDS:
            for gate, cred in ((gate_b, o_b), (gate_c, o_c)):
                with self.subTest(kind=kind, command="acknowledge", own=gate is gate_c):
                    failing(kind)
                    with self.assertRaises(UpmsError) as e:
                        restore.acknowledge_unproven(c["restore_id"], core_conninfo=c["core"], data_dir=c["data"],
                                                     confirm_warning=lambda w: shown.append(w) or True,
                                                     auth=gate, owner_credential=cred)
                    self.assertEqual((e.exception.code, e.exception.fields), ("unauthenticated", {}))
                    if kind == "absent":
                        self.assertFalse(os.path.exists(keys))
                    repaired()
        self.assertEqual(shown, [])                                # the warning was never shown
        self.assertEqual(self.q(c["core"], "SELECT state FROM upms_meta.restore_state")[0][0], "closed_unproven")
        done = restore.acknowledge_unproven(c["restore_id"], core_conninfo=c["core"], data_dir=c["data"],
                                            confirm_warning=lambda w: True, auth=gate_c, owner_credential=o_c)
        self.assertEqual(done["state"], "open")
        _, kms, log, ops = self.opened(c)
        head = log.head
        with psycopg.connect(c["core"], autocommit=True) as conn:
            items = restore.review_items(conn, self.scope)
        for kind in KINDS:
            for command in ("resolve", "review"):
                with self.subTest(kind=kind, command=command):
                    failing(kind)
                    with self.assertRaises(UpmsError) as e:
                        if command == "resolve":
                            restore.resolve(ops, auth=gate_c, owner_credential=o_c, position=self.p_position,
                                            choice="set_aside")
                        else:
                            restore.review(ops, auth=gate_c, owner_credential=o_c, scope_id=self.scope,
                                           restore_id=c["restore_id"], eligible_processors=items["eligible_processors"],
                                           entries=items["permission_entries"],
                                           default_session_grant=items["default_session_grant"])
                    self.assertEqual((e.exception.code, e.exception.fields), ("unauthenticated", {}))
                    if kind == "absent":
                        self.assertFalse(os.path.exists(keys))
                    repaired()
        self.assertEqual(log.head, head)
        self.assertEqual(self.q(c["core"], "SELECT count(*) FROM canonical.scope_config WHERE restore_ref = %s",
                                (c["restore_id"],))[0][0], 0)
        r = restore.resolve(ops, auth=gate_c, owner_credential=o_c, position=self.p_position, choice="set_aside")
        self.assertEqual(r["resolution"].outcome, "committed")

    # ------------------------------------------------------------------ (g) beside a live instance

    def test_g_a_test_restore_changes_no_live_credential(self):
        """This slice's test restore (``archive.test_restore``, increment 5) loads the database part
        into a scratch database and generates no key and no secret (reading I-56)."""
        live = self.credential_places
        before = {p: raw(live.path(p)) for p in live.places()}
        listing = {d: sorted(os.listdir(d)) for d in (live.owner_dir, live.service_dir)}
        auth = creds.Authenticator(self.core_dsn, self.kms)
        auth.start(live)

        def live_unchanged():
            self.assertTrue({p: raw(live.path(p)) for p in live.places()} == before, "a live credential file changed")
            self.assertEqual({d: sorted(os.listdir(d)) for d in listing}, listing)
            self.assertEqual(auth.authenticate(self.o1), self.owner)
            for s in SERVICES:
                self.assertEqual(auth.authenticate(self.s1[s]), self.ids["services"][s])
        live_unchanged()
        report = archive.test_restore(self.validated(self.path), scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertTrue(report["row_counts_match"], report)
        live_unchanged()
        self.assertTrue(self.kms.get_secret(creds.SERVER_KEY_SECRET) == self.old_server_key, "the live server key changed")


class ChildEnvironmentControls(unittest.TestCase):
    def test_a_secret_given_to_a_child_or_grandchild_is_seen_and_a_clean_child_is_not_blamed(self):
        secret = os.urandom(32)
        grandchild = "import os, subprocess, sys; env = {**os.environ, 'FIXTURE': sys.stdin.read()};" \
                     " subprocess.run([sys.executable, '-c', 'pass', 'inner'], env=env, check=True)"
        for leaked in (None, *encodings(secret)[1:]):
            with self.subTest(leaked=leaked is not None), tempfile.TemporaryDirectory() as folder:
                children = ChildEnvironments(folder, PG_BIN or "/usr/bin")
                with children.observed():
                    subprocess.run([sys.executable, "-IB", "-c", grandchild, "outer"],
                                   input=(leaked or b"none").decode(), text=True, check=True)
                with self.assertRaisesRegex(AssertionError, "received a secret") if leaked else nullcontext():
                    children.check(self, encodings(secret), [("python", "outer"), ("python", "inner")])
                with self.assertRaisesRegex(AssertionError, "no rclone child"):
                    children.check(self, [], [("rclone", "config")])


class MutantStartup(creds.Authenticator):
    """Evidence 1.53 BK-11 (d)'s mutant: authentication is enabled as soon as the hold is released,
    and only then are the service renames completed."""

    on_enabled = staticmethod(lambda: None)

    def start(self, places, *, hook=lambda p: None):
        with psycopg.connect(self.conninfo, autocommit=True) as c:
            rid = creds.load_completed_restore(c)[0]
        creds.complete_renames(places, rid, after_owner=lambda: (hook("restore.hold_startup_rename"),
                                                                 self._ready.set(), self.on_enabled()),
                               trace=self.trace)

