"""``upmsd``, its socket protocol, configuration and opaque tokens (increment 8a; D4 0.51 §3.1, §3.2,
§4.2, §4.3, §5.1, §8.1, §17; evidence 1.53 AUTH-1, S-4, TOKEN-1, CONF-1 and S-1 in the branches this
increment realizes, not closed here: workplan candidate 4 §4.1).

Most cases drive ``Connection`` and ``Daemon.serve`` with in-memory streams, since the author's
sandbox forbids Unix-domain sockets. ``SocketCases`` and ``InitCase`` need them and run in the
owner's terminal (``tests/README.md``)."""
from __future__ import annotations

import dataclasses
import io
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import contextmanager, redirect_stderr
from unittest import mock

import psycopg

from upms import config, credentials, crypto, daemon, protocol, recovery_log, refsize, replica, tokens
from upms.client import Client
from upms.committer import CommitterBusy
from upms.errors import UpmsError
from upms.ids import new_id
from upms.restore import LOG_KEY_SECRET

from .base import DbCase, cluster
from .fixture_host import isolated_entry


def _unix_sockets() -> bool:
    d = tempfile.mkdtemp(prefix="us")
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(os.path.join(d, "s"))
        s.close()
        return True
    except OSError:
        return False
    finally:
        shutil.rmtree(d, ignore_errors=True)


UNIX = _unix_sockets()
PG_BIN = os.environ.get("UPMS_PG_BIN")


def make_config(root: str, tenant: str, binding: str = "conservative") -> config.Config:
    raw = config.render(tenant=tenant, data_dir=os.path.join(root, "data"),
                        socket=os.path.join(root, "run", "upmsd.sock"), pg_socket_dir=os.path.join(root, "pg"),
                        pg_bin=os.path.abspath(PG_BIN or "/usr/bin"), owner_dir=os.path.join(root, "owner"),
                        service_dir=os.path.join(root, "services"), binding=binding)
    return config.parse(raw)


class DaemonCase(DbCase):
    """A provisioned tenant served by an ``Instance`` over the test cluster's connection."""

    applied = True
    sizer = refsize.StandInTokens()          # what is sent is sized and recorded first (reading I-74)
    quota_bytes = 1 << 30

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.root = tempfile.mkdtemp(prefix="upd")
        os.mkdir(os.path.join(cls.root, "data"), 0o700)
        cls.tenant = "tenant-" + new_id()[:8]
        cls.cfg = make_config(cls.root, cls.tenant)
        os.mkdir(os.path.dirname(cls.cfg.key_store), 0o700)
        cls.kms = crypto.LocalKeyStore(cls.cfg.key_store)
        cls.kms.put_secret(LOG_KEY_SECRET, os.urandom(32))
        cls.inst = daemon.Instance(cls.cfg, core_conninfo=cls.core_dsn, kms=cls.kms, sizer=cls.sizer)
        use_synchronous_disk_sample(cls.inst)
        cls.inst.hold_serving()              # what Instance.start does first (F-S16CM3-01)
        cls.inst.committer.acquire()
        cls.ids = credentials.provision(cls.inst.committer, cls.kms, cls.inst.places, quota_bytes=cls.quota_bytes)
        cls.inst.authenticator.start(cls.inst.places)
        if cls.applied:
            config.apply(cls.inst.committer, cls.cfg, owner=cls.ids["owner"],
                         transmitter=cls.ids["services"]["cli"], request_id=new_id())
        cls.d = daemon.Daemon(cls.inst)
        cls.d.recheck_configuration()
        cls.secret = {p: credentials.read_credential(cls.inst.places.path(p)) for p in cls.inst.places.places()}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.inst.close()
        shutil.rmtree(cls.root, ignore_errors=True)

    def connection(self, transmitter: str = "cli") -> daemon.Connection:
        c = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
        c.hello({"op": "hello", "owner_credential": self.secret["owner"].hex(),
                 "transmitter_credential": self.secret[transmitter].hex()})
        return c

    def call(self, conn: daemon.Connection, op: str, **args) -> dict:
        # Existing owner fixtures exercise the mutation after the D-245 question has been answered.
        if (op == "add_restriction_tag" and "confirmation_token" not in args and conn.transmitter_name == "cli"
                and "target" in args and "tag" in args):
            question = self.call(conn, "restriction_tag_question", target=args["target"], tag=args["tag"])
            if "error" in question:
                return question
            args["confirmation_token"] = question["result"]["confirmation_token"]
        return conn.handle({"id": 7, "op": op, "args": args})

    @contextmanager
    def barrier_lines(self):
        """The lines about barriers that ``upmsd`` logs in here, each as its kind, outcome and four times."""
        lines, out = [], io.StringIO()
        with redirect_stderr(out):
            yield lines
        for line in out.getvalue().splitlines():
            if line.startswith("upmsd: barrier "):
                names, values = zip(*(part.split("=") for part in line.split()[2:]))
                self.assertEqual(names, ("kind", "outcome", "total", "waiting", "writing", "fence"))
                self.assertRegex(" ".join(values), r"\A[a-z_]+ [a-z_]+ \d+\.\d{3}( (\d+\.\d{3}|null)){3}\Z")
                lines.append((*values[:2], *(None if value == "null" else float(value) for value in values[2:])))

    def late(self, owner, name, *, wait=60):
        """The time of the request ends just before ``owner.name`` runs for the first time."""
        cache, call, shift = self.inst.committer.key_cache, getattr(owner, name), [0.0]
        clock = cache.clock

        def slow(*args, **options):
            shift[0] = shift[0] or wait
            return call(*args, **options)

        return mock.patch.multiple(cache, clock=lambda: clock() + shift[0]), mock.patch.object(owner, name, slow)


def use_synchronous_disk_sample(instance):
    """Direct-handler fixtures have no daemon monitor. Keep their initial sample current."""
    disk = instance.committer.disk
    disk.clock = lambda: 0
    disk.refresh()


class Hello(DaemonCase):
    """AUTH-1's connection branches: both credentials authenticate, as the right kinds, or nothing."""

    def hello(self, owner: bytes, transmitter: bytes, **extra) -> dict:
        c = daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), 1))
        return c.hello({"op": "hello", "owner_credential": owner.hex(),
                        "transmitter_credential": transmitter.hex(), **extra})

    def test_the_owner_through_each_transmitter_is_authenticated(self):
        for t in ("cli", "mcp"):
            r = self.hello(self.secret["owner"], self.secret[t])
            self.assertEqual((r["principal"], r["transmitter"]), (self.ids["owner"], t))

    def test_every_wrong_pairing_is_unauthenticated_and_nothing_else(self):
        cases = [
            (os.urandom(32), self.secret["cli"]),                 # a wrong owner secret
            (self.secret["owner"], os.urandom(32)),               # a wrong transmitter secret
            (self.secret["owner"], self.secret["owner"]),         # the owner as its own transmitter
            (self.secret["cli"], self.secret["mcp"]),             # a service in the owner's place
            (self.secret["owner"], self.secret["capture"]),       # a service that is not a transmitter
            (self.secret["owner"], self.secret["indexer"]),
        ]
        for owner, transmitter in cases:
            with self.subTest(), self.assertRaises(UpmsError) as e:
                self.hello(owner, transmitter)
            self.assertEqual((e.exception.code, e.exception.fields), ("unauthenticated", {}))

    def test_a_malformed_hello_is_unauthenticated(self):
        c = daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), 1))
        for frame in ({"op": "hello"}, {"op": "ping", "owner_credential": "00", "transmitter_credential": "00"},
                      {"op": "hello", "owner_credential": "zz", "transmitter_credential": "00"},
                      {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                       "transmitter_credential": self.secret["cli"].hex(), "extra": 1}):
            with self.subTest(frame=list(frame)), self.assertRaises(UpmsError) as e:
                c.hello(frame)
            self.assertEqual(e.exception.code, "unauthenticated")

    def test_a_failed_hello_writes_only_unauthenticated_and_closes(self):
        r = io.BytesIO((json.dumps({"op": "hello", "owner_credential": os.urandom(32).hex(),
                                    "transmitter_credential": self.secret["cli"].hex()}) + "\n"
                        + json.dumps({"id": 1, "op": "ping", "args": {}}) + "\n").encode())
        w = io.BytesIO()
        self.d.serve(daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), 1)), r, w)
        self.assertEqual(w.getvalue(), b'{"error":"unauthenticated"}\n')    # the ping is never answered


class Operations(DaemonCase):
    def test_each_operation_is_served_only_through_its_transmitter(self):
        mcp, cli = self.connection("mcp"), self.connection("cli")
        self.assertEqual(self.call(cli, "session_open", request_id=new_id(),
                                   integration={"name": "codex", "build": "t"})["error"], "forbidden")
        self.assertEqual(self.call(mcp, "capture_direct", request_id=new_id(), text="x")["error"], "forbidden")
        self.assertEqual(self.call(mcp, "config_apply", request_id=new_id(), digest=self.cfg.digest)["error"],
                         "forbidden")
        self.assertEqual(self.call(cli, "ping")["result"], {"configured": True})

    def test_an_unknown_operation_and_a_bad_frame_are_typed_refusals(self):
        c = self.connection()
        self.assertEqual(self.call(c, "set_permissions")["error"], "unsupported_in_slice")
        self.assertEqual(c.handle({"id": 3, "op": "ping", "args": [], })["error"], "plan_invalid")
        self.assertEqual(c.handle({"id": 3, "op": "ping", "args": {}, "x": 1})["error"], "plan_invalid")
        with self.assertRaises(protocol.ProtocolError):
            c.handle({"op": "ping", "args": {}})                    # no id: which request is answered?
        with self.assertRaises(protocol.ProtocolError):
            c.handle({"id": True, "op": "ping", "args": {}})

    def test_p80_an_agents_unknown_operation_is_accounted_under_a_fixed_name(self):
        """D4 §13.1: each refusal of a session has an entry. The name that the agent sent is not written down."""
        c = self.connection("mcp")
        self.assertEqual(self.call(c, "session_open", request_id=new_id(),
                                   integration={"name": "codex", "build": "t"})["result"]["outcome"], "committed")
        for sent, refused in (("no_such_operation", "unsupported_in_slice"), (["a", "list"], "plan_invalid"),
                              (None, "plan_invalid")):
            with self.subTest(sent=sent):
                reply = c.handle({"id": 3, "op": sent, "args": {}})
                self.assertIn("result", reply)                          # an envelope, which names its entry
                envelope = json.loads(reply["result"]["envelope"])
                self.assertEqual(envelope["error"]["error"], refused)
                self.assertEqual(self.sql("SELECT entry_kind, session_id, operation FROM canonical.release"
                                          " WHERE release_id = %s", (envelope["release_record_ref"],)),
                                 [("size_only", c.session_id, "unknown")])

    def test_direct_entry_through_the_socket_is_the_owners_capture_without_a_session(self):
        c, rid = self.connection(), new_id()
        r = self.call(c, "capture_direct", request_id=rid, text="Meeting moved to Thursday.")["result"]
        self.assertEqual(r["outcome"], "committed")
        rev = r["result"]["revision_id"]
        row = self.sql("SELECT e.channel, e.witness_principal, e.transmitter_identity, e.session_id,"
                       " r.source_classes, r.owner FROM canonical.event e JOIN canonical.record r"
                       " USING (revision_id) WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(row, ("direct_entry", self.ids["owner"], "cli", None, ["R"], self.ids["owner"]))
        again = self.call(c, "capture_direct", request_id=rid, text="Meeting moved to Thursday.")["result"]
        self.assertEqual((again["replayed"], again["result"]["revision_id"]), (True, rev))

    def test_a_refused_capture_carries_its_code_and_category_only(self):
        r = self.call(self.connection(), "capture_direct", request_id=new_id(),
                      text="key: AKIAABCDEFGHIJKLMNOP")["result"]
        self.assertEqual(r["result"], {"error": "never_store_match", "category": "aws_access_key_id"})
        self.assertNotIn("AKIA", json.dumps(r))

    def test_a_session_opens_once_per_connection_in_the_conservative_group(self):
        c = self.connection("mcp")
        r = self.call(c, "session_open", request_id=new_id(), integration={"name": "codex", "build": "0.166.0"},
                      session_key="k1")["result"]
        self.assertEqual(r["outcome"], "committed")
        self.assertEqual(r["result"]["group_id"], "all-sessions-of:" + self.ids["owner"])
        self.assertEqual(c.session_id, r["result"]["session_id"])
        refused = self.call(c, "session_open", request_id=new_id(),
                            integration={"name": "codex", "build": "0.166.0"})
        self.assertIn("result", refused)
        envelope = json.loads(refused["result"]["envelope"])
        self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "session_already_open"})
        self.assertEqual(c.session_id, r["result"]["session_id"])
        self.assertEqual(self.sql("SELECT entry_kind, session_id FROM canonical.release WHERE release_id = %s",
                                  (envelope["release_record_ref"],)), [("size_only", c.session_id)])

    def test_no_receipt_carries_a_commit_position(self):
        """F-I8A-04: a consistency position leaves upmsd only as an opaque token (§5.1)."""
        cli, mcp = self.connection("cli"), self.connection("mcp")
        receipts = [self.call(cli, "capture_direct", request_id=new_id(), text="no position here"),
                    self.call(cli, "config_apply", request_id=new_id(), digest=self.cfg.digest),
                    self.call(mcp, "session_open", request_id=new_id(), integration={"name": "codex", "build": "t"})]
        for r in receipts:
            self.assertEqual(set(r["result"]), {"outcome", "result", "replayed"})
            self.assertNotIn("position", json.dumps(r))

    def test_malformed_arguments_are_refused_before_any_commit(self):
        c = self.connection("mcp")
        for args in ({"integration": {"name": "codex", "build": "t"}},          # no request id
                     {"request_id": "x", "integration": {"name": "codex", "build": "t"}},
                     {"request_id": new_id(), "integration": {"name": "codex"}},
                     {"request_id": new_id(), "integration": {"name": "c" * 300, "build": "t"}}):
            with self.subTest(args=sorted(args)):
                self.assertEqual(c.handle({"id": 1, "op": "session_open", "args": args})["error"], "plan_invalid")


class PendingConfiguration(DaemonCase):
    """§17: upmsd serves only under a configuration that is the newest revision (reading I-70)."""

    applied = False

    def setUp(self):
        # Each test starts with no revision; only the bootstrap superuser may delete one.
        self.sql("DELETE FROM canonical.instance_config WHERE tenant_id = %s", (self.tenant,))
        self.d.recheck_configuration()

    def test_only_ping_and_config_apply_are_served_until_the_file_is_applied(self):
        c = self.connection()
        self.assertEqual(self.call(c, "ping")["result"], {"configured": False})
        r = self.call(c, "capture_direct", request_id=new_id(), text="x")
        self.assertEqual((r["error"], r.get("reason")), ("forbidden", "configuration_unapplied"))
        a = self.call(c, "config_apply", request_id=new_id(), digest=self.cfg.digest)["result"]
        self.assertEqual((a["outcome"], a["result"]["revision_no"]), ("committed", 1))
        self.assertTrue(self.d.configured())
        self.assertEqual(self.call(c, "capture_direct", request_id=new_id(), text="x")["result"]["outcome"],
                         "committed")
        again = self.call(c, "config_apply", request_id=new_id(), digest=self.cfg.digest)["result"]["result"]
        self.assertEqual(again, {"revision_no": 1, "unchanged": True})
        row = self.sql("SELECT applied_by, transmitter, digest, settings ->> 'tenant' FROM canonical.instance_config"
                       " WHERE tenant_id = %s", (self.tenant,))
        self.assertEqual(row, [(self.ids["owner"], self.ids["services"]["cli"], self.cfg.digest, self.tenant)])

    def test_applying_a_file_other_than_the_loaded_one_is_refused(self):
        """F-I8A-02: the owner's file must be the one upmsd loaded; a changed file needs a restart."""
        other = make_config(self.root, self.tenant, binding="per_session")
        c = self.connection()
        r = self.call(c, "config_apply", request_id=new_id(), digest=other.digest)
        self.assertEqual((r["error"], r.get("reason")), ("forbidden", "configuration_restart_required"))
        self.assertEqual(self.call(c, "config_apply", request_id=new_id(), digest="x")["error"], "plan_invalid")
        self.assertEqual(self.call(c, "config_apply", request_id=new_id())["error"], "plan_invalid")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.instance_config WHERE tenant_id = %s",
                                  (self.tenant,)), [(0,)])
        self.assertFalse(self.d.configured())

    def test_a_file_other_than_the_newest_revision_is_pending(self):
        self.call(self.connection(), "config_apply", request_id=new_id(), digest=self.cfg.digest)
        self.assertTrue(self.inst.configuration_applied())
        applied = self.inst.cfg
        try:
            self.inst.cfg = make_config(self.root, self.tenant, binding="per_session")   # another digest
            self.assertFalse(self.inst.configuration_applied())
        finally:
            self.inst.cfg = applied

    def test_configuration_revisions_are_append_only_for_the_core_role(self):
        rights = self.sql("SELECT has_table_privilege('upms_core', 'canonical.instance_config', p)"
                          " FROM unnest(ARRAY['SELECT', 'INSERT', 'UPDATE', 'DELETE']) p")
        self.assertEqual([r[0] for r in rights], [True, True, False, False])


class Peers(DaemonCase):
    """§3.2: a peer with another user ID is refused before any read."""

    class FakeSocket:
        def __init__(self, uid: int) -> None:
            self.uid, self.read = uid, False

        def getsockopt(self, level, opt, size=None):
            if opt != socket.SO_PEERCRED:
                raise OSError("no process handle on a fake socket")
            return struct.pack("3i", 1234, self.uid, 1234)

        def makefile(self, mode):
            self.read = True
            return io.BytesIO()

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return None

    def test_another_user_is_refused_before_anything_is_read(self):
        s = self.FakeSocket(os.geteuid() + 1)
        self.d._serve_socket(s)
        self.assertFalse(s.read)

    def test_the_owner_is_served(self):
        s = self.FakeSocket(os.geteuid())
        self.d._serve_socket(s)
        self.assertTrue(s.read)


class SessionZone(DbCase):
    def test_elapsed_day_across_spring_clock_change(self):
        from unittest import mock

        pg = cluster()
        self.sql(f"ALTER DATABASE {self.dbname} SET timezone TO 'America/New_York'")
        query = """SELECT current_setting('TimeZone'),
                   extract(epoch FROM ((t + interval '1 day') - t))
                   FROM (VALUES (timestamptz '2026-03-07 12:00:00-05')) AS sample(t)"""
        self.assertEqual(self.sql(query), [("America/New_York", 23 * 3600)])
        cfg = make_config(pg.root, new_id())
        cfg = dataclasses.replace(cfg, pg_socket_dir="127.0.0.1" if pg.tcp else pg.sock, database=self.dbname)
        with mock.patch.dict(os.environ, PGPORT=str(pg.port)):
            for dsn in (cfg.core_conninfo(), cfg.worker_conninfo(), cfg.super_conninfo(pg.superuser)):
                with self.subTest(dsn=dsn):
                    self.assertEqual(self.sql(query, dsn=dsn), [("UTC", 24 * 3600)])
        # The standby's session sets options of its own.
        with mock.patch.object(replica._StandbyConnection, "connect", wraps=replica._StandbyConnection.connect) as connect:
            with self.assertRaises(UpmsError), replica.Standby(self.super_dsn).connect():
                pass                                            # refused later: this server is no standby
        with psycopg.connect(*connect.call_args.args, **connect.call_args.kwargs) as conn:
            self.assertEqual(conn.execute(query).fetchall(), [("UTC", 24 * 3600)])


class Configuration(unittest.TestCase):
    """CONF-1's start-up branch: an invalid file stops the start (§17)."""

    def raw(self, **kw) -> bytes:
        base = dict(tenant="t", data_dir="/a/d", socket="/a/s/u.sock", pg_socket_dir="/a/p", pg_bin="/a/b",
                    owner_dir="/a/o", service_dir="/a/v")
        base.update(kw)
        return config.render(**base)

    def test_a_rendered_file_round_trips(self):
        cfg = config.parse(self.raw())
        self.assertEqual(cfg.settings()["sessions"], {"binding": "conservative"})
        self.assertEqual(len(cfg.digest), 64)

    def test_every_invalid_file_is_refused_with_the_field_named(self):
        good = self.raw()
        bad = {
            "not toml": b"schema = ",
            "unknown setting": good.replace(b"schema = 1\n", b"schema = 1\nsecret = \"x\"\n"),
            "schema": good.replace(b"schema = 1", b"schema = 2"),
            "relative path": good.replace(b'"/a/d"', b'"a/d"'),
            "unnormalized path": good.replace(b'"/a/d"', b'"/a/../d"'),
            "binding": good.replace(b'"conservative"', b'"everyone"'),
            "long socket": good.replace(b'"/a/s/u.sock"', ('"/' + "s" * 120 + '"').encode()),
            "missing": good.replace(b'database = "upms"\n', b""),
            "schema true": good.replace(b"schema = 1", b"schema = true"),
            "schema float": good.replace(b"schema = 1", b"schema = 1.0"),
            # F-I8A-01: no path can carry PostgreSQL options or connection keywords.
            "option in a path": good.replace(b'"/a/p"', b'"/a/p -c listen_addresses=127.0.0.1"'),
            "space in a path": good.replace(b'"/a/d"', b'"/a/my data"'),
            "keyword in a path": good.replace(b'"/a/p"', b'"/a/p\tport=5"'),
            "quote in a path": good.replace(b'"/a/p"', b"\"/a/p'x\""),
        }
        for name, raw in bad.items():
            with self.subTest(name), self.assertRaises(config.ConfigError):
                config.parse(raw)

    def test_connection_strings_keep_the_path_as_one_value(self):
        from psycopg.conninfo import conninfo_to_dict
        cfg = config.parse(self.raw(pg_socket_dir="/a/p+q@r"))
        self.assertEqual(conninfo_to_dict(cfg.core_conninfo()), {"host": "/a/p+q@r", "dbname": "upms",
                                                                 "user": "upms_core",
                                                                 "options": "-c timezone=UTC"})
        self.assertEqual(conninfo_to_dict(cfg.super_conninfo("u", "postgres"))["dbname"], "postgres")

    def test_a_path_that_would_break_the_file_is_refused(self):
        with self.assertRaises(config.ConfigError):
            self.raw(data_dir='/a/"d')


class Frames(unittest.TestCase):
    """F-I8A-05: the transport carries any inline capture within §8.2's 1 MiB limit."""

    def test_the_worst_escaped_inline_text_fits_a_frame(self):
        text = "\x01" * (1 << 20)                 # valid UTF-8; JSON writes each byte as six
        w = io.BytesIO()
        protocol.write_frame(w, {"id": 1, "op": "capture_direct", "args": {"request_id": new_id(), "text": text}})
        self.assertGreater(len(w.getvalue()), 6 << 20)
        self.assertEqual(protocol.read_frame(io.BytesIO(w.getvalue()))["args"]["text"], text)


class Structure(unittest.TestCase):
    """F-I8A-03: ``upms`` holds no key store and writes no canonical table (§3.1, §3.2)."""

    def test_the_front_end_has_no_key_store_or_committer(self):
        import inspect
        from upms import cli
        src = inspect.getsource(cli)
        for name in ("LocalKeyStore", "Committer", "credentials.provision", "config.apply", "put_secret"):
            self.assertNotIn(name, src)
        self.assertNotIn("crypto", vars(cli))
        self.assertIn("--bootstrap", src)


class Bootstrap(DbCase):
    """``upmsd --bootstrap``: the core process does init's canonical and key-store work (F-I8A-03)."""

    def test_bootstrap_provisions_the_tenant_and_commits_revision_1(self):
        root = tempfile.mkdtemp(prefix="ubs")
        try:
            for d in ("data", "data/keys", "owner", "services"):
                os.mkdir(os.path.join(root, d), 0o700)
            cfg = make_config(root, "tenant-" + new_id()[:8])
            daemon.bootstrap(cfg, quota_bytes=1 << 30, core_conninfo=self.core_dsn)
            kms = crypto.LocalKeyStore(cfg.key_store, create=False)
            self.assertIsNotNone(kms.get_secret(LOG_KEY_SECRET))
            self.assertIsNotNone(kms.get_secret(credentials.SERVER_KEY_SECRET))
            rows = self.sql("SELECT c.revision_no, c.digest, o.principal_kind, t.service_name"
                            " FROM canonical.instance_config c JOIN canonical.principal o ON o.principal_id = c.applied_by"
                            " JOIN canonical.principal t ON t.principal_id = c.transmitter WHERE c.tenant_id = %s",
                            (cfg.tenant,))
            self.assertEqual(rows, [(1, cfg.digest, "human", "cli")])
            for d in (cfg.owner_dir, cfg.service_dir):
                for f in os.listdir(d):
                    self.assertEqual(oct(os.stat(os.path.join(d, f)).st_mode & 0o777), "0o600")
        finally:
            shutil.rmtree(root, ignore_errors=True)


class BootstrapRefusal(DbCase):
    """A bootstrap is refused before it changes anything existing (F-I8AR-01, F-I8AS-01): with
    another bootstrap running, over a partial instance, a live one idle past its lease, a stopped
    provisioned one and one whose key store is missing, the key store and credentials keep their
    bytes; the live daemon keeps its generation and writes again without a restart; and a request
    committed before still replays after restart."""

    def snapshot(self, cfg) -> dict:
        files = [cfg.key_store] + [os.path.join(d, f) for d in (cfg.owner_dir, cfg.service_dir)
                                   for f in sorted(os.listdir(d))]
        out = {}
        for f in files:
            with open(f, "rb") as h:
                out[f] = h.read()
        return out

    def serve(self, cfg):
        inst = daemon.Instance(cfg, core_conninfo=self.core_dsn, sizer=refsize.StandInTokens())
        inst.start()
        use_synchronous_disk_sample(inst)
        d = daemon.Daemon(inst)
        d.recheck_configuration()
        secret = {p: credentials.read_credential(inst.places.path(p)) for p in inst.places.places()}
        conn = daemon.Connection(d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
        conn.hello({"op": "hello", "owner_credential": secret["owner"].hex(),
                    "transmitter_credential": secret["cli"].hex()})
        return inst, conn

    def test_a_refused_bootstrap_changes_nothing_and_requests_still_replay(self):
        root = tempfile.mkdtemp(prefix="ubr")
        try:
            for d in ("data", "data/keys", "owner", "services"):
                os.mkdir(os.path.join(root, d), 0o700)
            cfg = make_config(root, "tenant-" + new_id()[:8])
            boot = lambda: daemon.bootstrap(cfg, quota_bytes=1 << 30, core_conninfo=self.core_dsn)  # noqa: E731

            # Another bootstrap running: its lock is held, so this one is refused, not queued.
            with psycopg.connect(self.core_dsn, autocommit=True) as other:
                other.execute("SELECT pg_advisory_lock(%s)", (daemon._bootstrap_lock_key(cfg.tenant),))
                with self.assertRaises(CommitterBusy):
                    boot()
            self.assertFalse(os.path.exists(cfg.key_store))
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.principal"), [(0,)])

            # A partial instance: a key store exists, the database holds no principal.
            with open(cfg.key_store, "w") as f:
                f.write('{"leftover/secret": "00"}')
            with self.assertRaises(UpmsError) as e:
                boot()
            self.assertEqual((e.exception.code, e.exception.fields), ("plan_invalid", {"reason": "already_provisioned"}))
            with open(cfg.key_store) as f:
                self.assertEqual(f.read(), '{"leftover/secret": "00"}')
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.principal"), [(0,)])
            os.remove(cfg.key_store)

            boot()                                        # a new instance
            inst, conn = self.serve(cfg)
            rid = new_id()
            first = conn.handle({"id": 1, "op": "capture_direct", "args": {"request_id": rid, "text": "kept"}})
            rev = first["result"]["result"]["revision_id"]
            before = self.snapshot(cfg)

            # Live, idle past its lease (F-I8AS-01): refused without a takeover. The daemon keeps
            # its generation and lock and writes again without a restart.
            self.sql("UPDATE upms_meta.committer SET lease_expiry = clock_timestamp() - interval '1 minute'"
                     " WHERE tenant_id = %s", (cfg.tenant,))
            generation = self.sql("SELECT generation FROM upms_meta.committer WHERE tenant_id = %s", (cfg.tenant,))
            with self.assertRaises(CommitterBusy):
                boot()
            self.assertEqual(self.snapshot(cfg), before)
            self.assertEqual(self.sql("SELECT generation FROM upms_meta.committer WHERE tenant_id = %s",
                                      (cfg.tenant,)), generation)
            later = conn.handle({"id": 3, "op": "capture_direct", "args": {"request_id": new_id(), "text": "later"}})
            self.assertEqual(later["result"]["outcome"], "committed")
            inst.close()

            # Stopped and provisioned.
            with self.assertRaises(UpmsError) as e:
                boot()
            self.assertEqual(e.exception.fields, {"reason": "already_provisioned"})
            self.assertEqual(self.snapshot(cfg), before)

            # Provisioned, its key store missing (moved aside): the database alone refuses it,
            # before a new store or any credential file is written.
            aside = cfg.key_store + ".aside"
            os.rename(cfg.key_store, aside)
            with self.assertRaises(UpmsError) as e:
                boot()
            self.assertEqual(e.exception.fields, {"reason": "already_provisioned"})
            self.assertFalse(os.path.exists(cfg.key_store))
            os.rename(aside, cfg.key_store)
            self.assertEqual(self.snapshot(cfg), before)

            inst, conn = self.serve(cfg)                  # restart: the request replays
            try:
                again = conn.handle({"id": 2, "op": "capture_direct", "args": {"request_id": rid, "text": "kept"}})
                self.assertEqual((again["result"]["replayed"], again["result"]["result"]["revision_id"]), (True, rev))
            finally:
                inst.close()
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), [(2,)])
        finally:
            shutil.rmtree(root, ignore_errors=True)


class LogAtStart(DbCase):
    serve = BootstrapRefusal.serve

    def test_p70_a_start_refuses_a_log_that_lacks_an_entry_the_store_names(self):
        """F-B62-01, D4 §14.2 (b): only what the store does not name can be a write that never completed."""
        root = tempfile.mkdtemp(prefix="ubr")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        for d in ("data", "data/keys", "owner", "services"):
            os.mkdir(os.path.join(root, d), 0o700)
        cfg = make_config(root, "tenant-" + new_id()[:8])
        daemon.bootstrap(cfg, quota_bytes=1 << 30, core_conninfo=self.core_dsn)
        inst, conn = self.serve(cfg)
        for _ in range(2):
            (scope, revision, entries), = self.sql(
                "SELECT scope_id, revision_no, entries FROM canonical.permission_revision WHERE tenant_id = %s"
                " ORDER BY commit_position DESC, scope_id LIMIT 1", (cfg.tenant,))
            inst.logged.run(principal=conn.owner, request_id=new_id(), operation="permission_revision",
                            args={"scope_id": scope, "entries": entries, "expected_revision": revision})
        inst.close()
        with open(cfg.local_log, "rb") as f:
            good = f.read()
        frames, _ = recovery_log.read_frames(good)
        last, = [e for e in recovery_log.authenticated_prefix(inst._log_key, frames)[-2:] if "decides" not in e.body]
        before = b"".join(frames[:last.position - 1])

        def start_with(raw):
            with open(cfg.local_log, "wb") as f:
                f.write(raw)
            again = daemon.Instance(cfg, core_conninfo=self.core_dsn)
            try:
                again.start()
            finally:
                again.close()
                with open(cfg.local_log, "rb") as f:
                    left = f.read()
            return left

        for raw in (before + last.framed[:-1] + bytes([last.framed[-1] ^ 1]) + frames[last.position], before,
                    before + last.framed[:-1], b""):
            with self.subTest(size=len(raw)):
                with self.assertRaises(recovery_log.LogError):
                    start_with(raw)
                with open(cfg.local_log, "rb") as f:
                    self.assertEqual(f.read(), raw)
        for tail in (b"", last.framed[:-1]):
            with self.subTest(tail=len(tail)):
                self.assertEqual(start_with(good + tail), good)


class FailedStart(unittest.TestCase):
    """A cluster upmsd tried to start is asked to stop when the start fails (F-I8AR-02)."""

    def test_a_failed_start_is_followed_by_a_stop(self):
        import subprocess
        from unittest import mock
        stops = []
        with tempfile.TemporaryDirectory(prefix="ust") as root:
            cfg = make_config(root, "synthetic")
            os.mkdir(cfg.data_dir)
            with (mock.patch.object(daemon.config, "load", return_value=cfg),
                  mock.patch.object(daemon, "pg_status", return_value="stopped"),
                  mock.patch.object(daemon, "pg_start", side_effect=subprocess.CalledProcessError(1, "pg_ctl")),
                  mock.patch.object(daemon, "pg_stop", side_effect=stops.append),
                  self.assertRaises(subprocess.CalledProcessError)):
                daemon.main(["--config", "/nonexistent/config.toml"])
        self.assertEqual(len(stops), 1)


class Tokens(unittest.TestCase):
    """TOKEN-1's verification branches (§5.1): refused for another principal, tenant, kind, key,
    a tampered token, or after 24 h; every refusal the same and content-free (reading I-69)."""

    def setUp(self):
        self.key = os.urandom(32)
        self.now = 1_800_000_000.0
        self.tok = tokens.issue(self.key, kind="snapshot", tenant="t", principal="p", scopes=["s2", "s1"],
                                position=42, now=self.now)

    def verify(self, tok=None, key=None, **kw):
        args = dict(kind="snapshot", tenant="t", principal="p", now=self.now + 60)
        args.update(kw)
        return tokens.verify(key or self.key, tok or self.tok, **args)

    def test_a_token_verifies_for_its_principal(self):
        t = self.verify()
        self.assertEqual((t.position, t.scopes, t.principal), (42, ("s1", "s2"), "p"))

    def test_every_refusal_is_the_same_content_free_code(self):
        tampered = self.tok[:-2] + ("A" if self.tok[-2] != "A" else "B") + self.tok[-1]
        cases = {"other principal": dict(principal="q"), "other tenant": dict(tenant="u"),
                 "other kind": dict(kind="watermark"), "expired": dict(now=self.now + 24 * 3600 + 1),
                 "future": dict(now=self.now - 3600), "other key": dict(key=os.urandom(32)),
                 "tampered": dict(tok=tampered), "garbage": dict(tok="v1.@@@"), "no prefix": dict(tok="x")}
        for name, kw in cases.items():
            with self.subTest(name), self.assertRaises(UpmsError) as e:
                self.verify(**kw)
            self.assertEqual((e.exception.code, e.exception.fields), ("position_unsatisfied", {"reason": "token"}))

    def test_a_replaced_server_key_invalidates_every_earlier_token(self):
        """§14.7: a restore replaces the server key, so tokens issued before it do not verify."""
        replaced = os.urandom(32)
        with self.assertRaises(UpmsError):
            self.verify(key=replaced)

    def test_the_token_reveals_nothing_of_its_contents(self):
        tok = tokens.issue(self.key, kind="epoch", tenant="tenant-xyz", principal="principal-abc",
                           scopes=["scope-def"], position=987654321)
        for s in ("tenant-xyz", "principal-abc", "scope-def", "987654321"):
            self.assertNotIn(s, tok)


@unittest.skipUnless(UNIX, "Unix-domain sockets are unavailable here; run in the owner's terminal")
class SocketCases(DaemonCase):
    """The socket's modes and an end-to-end connection (§3.2)."""

    def setUp(self):
        self.run_dir = os.path.dirname(self.cfg.socket)
        shutil.rmtree(self.run_dir, ignore_errors=True)

    def serve(self):
        self.d._stop.clear()
        self.d.bind()
        t = threading.Thread(target=self.d.serve_forever, daemon=True)
        t.start()
        return t

    def test_the_socket_is_0600_in_a_0700_directory_and_a_client_works_end_to_end(self):
        t = self.serve()
        try:
            self.assertEqual(oct(os.stat(self.cfg.socket).st_mode & 0o777), "0o600")
            self.assertEqual(oct(os.stat(self.run_dir).st_mode & 0o777), "0o700")
            with Client(self.cfg.socket, self.secret["owner"], self.secret["cli"]) as cl:
                self.assertEqual(cl.hello["transmitter"], "cli")
                r = cl.call("capture_direct", request_id=new_id(), text="over the socket")
                self.assertEqual(r["outcome"], "committed")
            with self.assertRaises(UpmsError) as e:
                Client(self.cfg.socket, os.urandom(32), self.secret["cli"]).connect()
            self.assertEqual(e.exception.code, "unauthenticated")
        finally:
            self.d.shutdown()
            t.join(5)
        self.assertFalse(os.path.exists(self.cfg.socket))

    def test_a_directory_with_a_wider_mode_is_refused(self):
        os.makedirs(self.run_dir, mode=0o755)
        os.chmod(self.run_dir, 0o755)
        with self.assertRaises(RuntimeError):
            self.d.bind()

    def test_a_stale_socket_is_replaced_and_another_file_is_not(self):
        os.makedirs(self.run_dir, mode=0o700)
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(self.cfg.socket)
        s.close()
        t = self.serve()
        self.d.shutdown()
        t.join(5)
        with open(self.cfg.socket, "w") as f:
            f.write("not a socket")
        with self.assertRaises(RuntimeError):
            self.d.bind()
        os.unlink(self.cfg.socket)


@unittest.skipUnless(UNIX and PG_BIN, "needs Unix-domain sockets and UPMS_PG_BIN; run in the owner's terminal")
class InitCase(unittest.TestCase):
    """``upms init``, then ``upmsd`` and ``upms add`` as processes (reading I-72)."""

    def test_init_then_the_daemon_and_direct_entry(self):
        root = tempfile.mkdtemp(prefix="ui")
        src = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
        env = {**os.environ, "UPMS_TEST_SIZER": "stand-in"}

        def entry(module: str) -> list[str]:          # -I ignores PYTHONPATH, so the path is set here
            return [sys.executable, "-I", "-c", isolated_entry(src, module)]
        try:
            path = __import__("upms.cli", fromlist=["init"]).init(
                data_dir=os.path.join(root, "d"), config_dir=os.path.join(root, "c"),
                runtime_dir=os.path.join(root, "r"), pg_bin=PG_BIN, allocation_bytes=4 << 30)
            cfg = config.load(path)
            for p in (cfg.data_dir, cfg.owner_dir, os.path.dirname(cfg.socket), cfg.service_dir):
                self.assertEqual(oct(os.stat(p).st_mode & 0o777), "0o700", p)
            self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o600")
            with open(os.path.join(cfg.pg_data, "pg_hba.conf")) as f:
                self.assertEqual([l for l in f.read().splitlines() if l and not l.startswith("#")],
                                 ["local all all peer map=upms"])
            proc = subprocess.Popen([*entry("daemon"), "--config", path], env=env,
                                    stderr=subprocess.PIPE, text=True)
            try:
                for _ in range(200):
                    if os.path.exists(cfg.socket):
                        break
                    time.sleep(0.05)
                out = subprocess.run([*entry("cli"), "--config", path, "add", "first note"], env=env,
                                     capture_output=True, text=True, timeout=60)
                self.assertEqual(out.returncode, 0, out.stderr)
                rev = out.stdout.strip()
                with psycopg.connect(f"host={cfg.pg_socket_dir} dbname=upms user=upms_core") as c:
                    self.assertEqual(c.execute("SELECT channel FROM canonical.event WHERE revision_id = %s",
                                               (rev,)).fetchone(), ("direct_entry",))
                # No TCP listener (profile §3.1).
                with psycopg.connect(f"host={cfg.pg_socket_dir} dbname=upms user=upms_core") as c:
                    self.assertEqual(c.execute("SHOW listen_addresses").fetchone(), ("",))
                # config apply names the file read; an edited file is refused until a restart (F-I8A-02).
                same = subprocess.run([*entry("cli"), "--config", path, "config", "apply"], env=env,
                                      capture_output=True, text=True, timeout=60)
                self.assertEqual(same.returncode, 0, same.stderr)
                self.assertIn("revision 1 unchanged", same.stdout)
                edited = os.path.join(root, "c", "edited.toml")
                with open(path, "rb") as f:
                    raw = f.read().replace(b'binding = "conservative"', b'binding = "per_session"')
                with open(edited, "wb") as f:
                    f.write(raw)
                os.chmod(edited, 0o600)
                other = subprocess.run([*entry("cli"), "--config", edited, "config", "apply"], env=env,
                                       capture_output=True, text=True, timeout=60)
                self.assertEqual(other.returncode, 1)
                self.assertIn("configuration_restart_required", other.stderr)
                with psycopg.connect(f"host={cfg.pg_socket_dir} dbname=upms user=upms_core") as c:
                    self.assertEqual(c.execute("SELECT count(*) FROM canonical.instance_config").fetchone(), (1,))
            finally:
                proc.terminate()
                proc.wait(30)
        finally:
            subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", os.path.join(root, "d", "pg"), "-m", "immediate",
                            "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            shutil.rmtree(root, ignore_errors=True)
