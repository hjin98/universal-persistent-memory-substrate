"""W-45 (evidence 1.90 section 4.10; annex R13): what a save does before it is acknowledged.

Sixty saves (20 direct entries, 20 notes, 20 corrections; half of 1 KiB, half of 100 KiB) go, the same ones in
the same order, to a store of 100 records and to a larger one. Each request is a frame on a socket to the
daemon's own connection loop, and its time runs until the whole answer is back. What a save does is observed
where it takes effect: PostgreSQL's counters for each table and each statement, the kernel's report of every
file opened under the object store, the key store's unwraps, the embedding model's calls and the processes
started. The daemon's background loops do not run, so every effect belongs to the save.

``SmallForm`` makes 12 of the saves in stores of 100 and 150 records, reports the times and does not judge
them. It is no evidence for the 2 s. ``UPMS_W45_FULL=1`` runs the row as written (``FullForm``): all 60 saves, up
to 100,000 records, on the pilot profile's host, idle. It refuses to start elsewhere and writes its record into
the folder ``UPMS_W45_RECORD``."""
from collections import Counter
from contextlib import contextmanager
import ctypes
from datetime import datetime, timezone
from fnmatch import fnmatchcase
import hashlib
import json
import os
from pathlib import Path
import platform
from random import Random
import shutil
import socket
import struct
import sys
import tempfile
from threading import Thread
import time
import unittest
from unittest.mock import patch

import psycopg

from upms import authz, capture, daemon, embedding, reads
from upms.ids import new_id
from upms.index_jobs import MERGE

from . import base, sizing
from .pgcluster import Cluster
from .test_increment16c8c_db import EnvironmentFixture

FULL = os.environ.get("UPMS_W45_FULL") == "1"
TARGET = 2.0                                            # seconds from the request to the acknowledgement
ENVELOPE, SAVES = 100_000, 60
SMALL = 100
SEED = 45                                               # of the texts and their order
KIB = 1 << 10

# What the row names, as the tables that hold it (schema serving, and the catalogue of segments).
WRITTEN = {
    "index segment": ("canonical.segment", "canonical.index_rotation", "serving.e1_*", "serving.index_retry"),
    "extraction": ("serving.e2_*",),
    "embedding": ("serving.a_*",),
    "summary": ("serving.hub_*",),
}
# Rows that ask for work after the acknowledgement (a correction orders the old text's vectors erased, D4 section
# 12). They start nothing, and are reported with the tables.
QUEUES = ("serving.a_cleanup", "serving.a_rewrite")      # a correction asks for a later erasure there
JOBS = {"e1_segment": "index segment", "e2_rule_extraction": "extraction", "embedding": "embedding",
        "label_embedding": "embedding"}
# A coordination record's text lies in its row, long ones in the table's TOAST relation.
SEALED = ("canonical.coordination", "canonical.key_registry_entry")
SUM = "sum(%payload_bytes)"                             # the quota's sum over all records


def saves(each=10):
    """The 60 saves, or the first ``each`` of every kind and size: (kind, bytes, text), in a seeded order.
    Half of them mix English and Chinese."""
    rng = Random(SEED)
    english = ("The review of the harbour model moved to Thursday.", "The second run used the smaller grid.",
               "Mira asked for a shorter summary of the results.", "The old pump failed again after two hours.")
    chinese = ("新的网格在第二次运行中更稳定。", "请在星期四之前检查这些结果。")
    out = []
    for kind in ("direct entry", "note", "correction"):
        for size in (KIB, 100 * KIB):
            for number in range(each):
                pool = english + chinese if number % 2 else english
                raw = f"{kind.capitalize()} {number}.\n".encode()
                while len(raw) < size:
                    raw += (rng.choice(pool) + rng.choice((" ", "\n"))).encode()
                text = raw[:size].decode(errors="ignore")
                out.append((kind, size, text + " " * (size - len(text.encode()))))
    rng.shuffle(out)
    return out


class Opens:
    """Every open of a committed object file, by any process, as the kernel reports it (inotify)."""
    OPEN, OVERFLOW, DIRECTORY = 0x20, 0x4000, 0x40000000

    def __init__(self, folder):
        self.folder, self.shards = folder, set()
        self.libc = ctypes.CDLL(None, use_errno=True)
        self.fd = self.libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), "inotify")

    def begin(self):
        for name in set(os.listdir(self.folder)) - self.shards:
            if self.libc.inotify_add_watch(self.fd, os.fsencode(os.path.join(self.folder, name)), self.OPEN) < 0:
                raise OSError(ctypes.get_errno(), "inotify watch")
            self.shards.add(name)
        self.take()

    def take(self):
        found = Counter()
        while True:
            try:
                data = os.read(self.fd, 1 << 16)
            except BlockingIOError:
                return found
            while data:
                _, mask, _, length = struct.unpack_from("iIII", data)
                name = data[16:16 + length].rstrip(b"\0").decode()
                data = data[16 + length:]
                if mask & self.OVERFLOW:
                    found["(more than the queue holds)"] += 1
                elif name and not mask & self.DIRECTORY:
                    # A file on its way to its place is named ".tmp.<revision>.<random>".
                    found[name.split(".")[2] if name.startswith(".tmp.") else name] += 1


_started = None                                         # the processes started while a save is observed


def _audit(event, args):
    if event == "subprocess.Popen" and _started is not None:
        _started.append(" ".join(map(str, args[1])) if isinstance(args[1], (list, tuple)) else str(args[1]))


sys.addaudithook(_audit)


class Client:
    """A client of the daemon's own connection loop, over a pair of connected sockets."""

    def __init__(self, case, transmitter):
        self.socket, served = socket.socketpair()
        self.back = self.socket.makefile("rb")
        conn = daemon.Connection(case.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))

        def serve():
            with served, served.makefile("rb") as rfile, served.makefile("wb") as wfile:
                case.d.serve(conn, rfile, wfile)

        self.thread = Thread(target=serve, daemon=True)
        self.thread.start()
        case.addCleanup(self.close)
        self.send({"op": "hello", "owner_credential": case.secret["owner"].hex(),
                   "transmitter_credential": case.secret[transmitter].hex()})

    def send(self, frame):
        """The answer, and the seconds from the request's first byte to the answer's last."""
        data = json.dumps(frame).encode() + b"\n"
        started = time.perf_counter()
        self.socket.sendall(data)
        line = self.back.readline()
        seconds = time.perf_counter() - started
        answer = json.loads(line)
        if "result" not in answer:
            raise AssertionError(answer)
        return answer["result"], seconds

    def call(self, op, **args):
        return self.send({"id": 1, "op": op, "args": args})

    def close(self):
        self.socket.shutdown(socket.SHUT_WR)
        self.thread.join(30)
        self.back.close()
        self.socket.close()


class CountingCluster(Cluster):
    """A cluster that counts statements."""

    def resume(self):
        with open(os.path.join(self.data, "postgresql.conf"), "a") as settings:
            settings.write("shared_preload_libraries = 'pg_stat_statements'\n")
        super().resume()


class Store(EnvironmentFixture):
    """An instance with a database of its own on a cluster that counts statements."""

    own = None

    @classmethod
    def setUpClass(cls):
        with patch.object(base, "cluster", lambda: cls.own):
            super().setUpClass()
        # Two sessions of the test: one reads counters of the instance's database, one of the cluster.
        cls.watch = psycopg.connect(cls.super_dsn, autocommit=True)
        cls.addClassCleanup(cls.watch.close)
        cls.statements = psycopg.connect(cls.own.conninfo(), autocommit=True)
        cls.addClassCleanup(cls.statements.close)
        cls.statements.execute("CREATE EXTENSION IF NOT EXISTS pg_stat_statements")
        cls.database, = cls.watch.execute("SELECT oid FROM pg_database WHERE datname = current_database()").fetchone()

    @contextmanager
    def filling(self, quick):
        """A quick fill does not wait for the disk. The saves always do."""
        def commits(value):
            with self.inst.committer._commit_lock:
                self.inst.committer._connection().execute(f"SET synchronous_commit = {value}")

        if not quick:
            yield
            return
        commits("off")
        with patch.object(os, "fsync", lambda fd: None):
            yield
        commits("on")

    @classmethod
    def measured(cls, own, records, idle, quick, each):
        """The realized saves of a new store that holds ``records`` when they begin."""
        cls.own = own
        try:
            cls.setUpClass()
            case = cls()
            try:
                case.setUp()
                return case.measure(records, idle, quick, each)
            finally:
                case.doCleanups()
                cls.tearDownClass()
        finally:
            cls.doClassCleanups()

    # -------------------------------------------------------------- the observers

    def counters(self):
        """Rows read, inserted, updated and deleted, and scans, of each table since the cluster began."""
        return {name: row for name, *row in self.watch.execute(
            "SELECT coalesce(o.nspname || '.' || o.relname || ' (TOAST)', s.schemaname || '.' || s.relname),"
            " coalesce(s.seq_tup_read, 0) + coalesce(s.idx_tup_fetch, 0), s.n_tup_ins, s.n_tup_upd, s.n_tup_del,"
            " coalesce(s.seq_scan, 0) + coalesce(s.idx_scan, 0) FROM pg_stat_all_tables s"
            " LEFT JOIN (SELECT c.reltoastrelid, n.nspname, c.relname FROM pg_class c"
            "   JOIN pg_namespace n ON n.oid = c.relnamespace) o ON o.reltoastrelid = s.relid"
            " WHERE coalesce(o.nspname, s.schemaname) NOT IN ('pg_catalog', 'information_schema')").fetchall()}

    def settle(self):
        """Wait until every session of the product has reported its counters. A session reports when it ends;
        the ones that stay are asked to."""
        committer = self.inst.committer
        with committer._commit_lock:
            standing = [committer._connection(), committer._lock_conn, self.inst._serving]
            for conn in standing:
                conn.execute("SELECT pg_stat_force_next_flush()")
        own = [conn.info.backend_pid for conn in (*standing, self.watch)]
        limit = time.monotonic() + 30
        while self.watch.execute("SELECT 1 FROM pg_stat_activity WHERE datid = %s AND backend_type = 'client backend'"
                                 " AND pid <> ALL(%s) LIMIT 1", (self.database, own)).fetchone():
            if time.monotonic() > limit:
                raise AssertionError("a session of the product is still open")
            time.sleep(0.005)

    def position(self):
        return self.watch.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                  (self.tenant,)).fetchone()[0]

    def observed(self, action):
        """What ``action`` returns, and its effects."""
        global _started
        cache = self.inst.committer.key_cache
        with cache._lock:
            cache._entries.clear()                      # as after a pause: every key that is used is unwrapped
        self.settle()
        before, first = self.counters(), self.position()
        self.opens.begin()
        self.unwrapped.clear()
        self.embedded.clear()
        _started = []
        self.statements.execute("SELECT pg_stat_statements_reset()")
        try:
            value = action()
        finally:
            processes, _started = _started, None
        self.settle()
        statements = self.statements.execute(
            "SELECT query LIKE %s, sum(calls)::bigint, sum(rows)::bigint,"
            " (sum(shared_blks_hit + shared_blks_read) * current_setting('block_size')::int)::bigint,"
            " sum(wal_bytes)::bigint FROM pg_stat_statements s JOIN pg_roles r ON r.oid = s.userid"
            " WHERE dbid = %s AND rolname LIKE 'upms%%' AND query NOT LIKE '%%pg_stat_force_next_flush%%'"
            " GROUP BY 1", (f"%{SUM}%", self.database)).fetchall()
        after = self.counters()
        changed = {name: [new - old for new, old in zip(row, before.get(name, [0] * 5))]
                   for name, row in after.items()}
        effects = {
            "positions": (first, self.position()),
            "tables": {name: dict(zip(("read", "inserted", "updated", "deleted", "scans"), row))
                       for name, row in changed.items() if any(row)},
            "opened": self.opens.take(), "unwrapped": sorted(set(self.unwrapped)),
            "embedded": len(self.embedded), "processes": processes}
        for apart, calls, rows, blocks, wal in statements:
            effects["sum" if apart else "statements"] = {"count": calls, "rows": rows, "bytes_of_pages": blocks,
                                                         "bytes_of_log": wal}
        return value, effects

    def named(self, effects):
        """The jobs, and the other records whose text was opened or whose key was unwrapped. Read once all
        saves are done, so that reading them warms nothing for a save."""
        first, last = effects["positions"]
        effects["jobs"] = [list(row) for row in self.sql(
            "SELECT p.processing_kind, p.configuration_ref FROM canonical.processing p JOIN canonical.record r"
            " USING (revision_id) WHERE r.commit_position > %s AND r.commit_position <= %s", (first, last))]
        touched = sorted({*effects["opened"], *effects["unwrapped"]})
        own = {ref for ref, in self.sql("SELECT revision_id FROM canonical.record WHERE revision_id = ANY(%s)"
                                        " AND commit_position > %s", (touched, first))}
        records = {ref for ref, in self.sql("SELECT revision_id FROM canonical.record WHERE revision_id = ANY(%s)",
                                            (touched,))}
        effects["opened_others"] = sorted(set(effects["opened"]) - own)
        effects["unwrapped_others"] = sorted((records - own) & set(effects.pop("unwrapped")))
        effects["opened"] = sum(effects["opened"].values())
        return effects

    # -------------------------------------------------------------- the run

    def project(self):
        """The daemon's work on committed events: the index's queue, and the summaries (the overview's lines)."""
        for consumer in (self.inst.index_outbox.drain_ready, self.inst.projection.run):
            done = None
            while done != (done := self.sql("SELECT count(*) FROM upms_meta.outbox_done")):
                consumer(limit=128)

    def background(self):
        """What must not happen in a save, done on purpose: index, extraction, embedding, merge, summary, and
        the text of another record."""
        self.put("One more record to index.")
        self.catch_up()
        self.jobs.begin(self.scope, MERGE)
        self.project()
        with reads.read_snapshot(self.core_dsn) as conn:
            target = reads.target(conn, self.caller, self.tenant, self.targets[0])
            reads._text(self.inst.committer, self.inst.store, target)
            conn.execute("SELECT md5(sealed) FROM canonical.coordination").fetchall()

    def measure(self, records, idle, quick, each):
        began = time.monotonic()
        self.assertIsNone(self.inst.replica)
        self.assertEqual(self.sql("SELECT current_setting('fsync'), current_setting('synchronous_commit')"),
                         [("on", "on")])
        # The base: the fixture's first record, a long coordination record, F-ENV, and one record more.
        self.create(value="A decision that takes more than one page. " * 100)
        with (self.filling(quick),
              patch.object(sizing, "f_env_part", return_value={"limit": records - 3, "first": 0})):
            self.environment("UPMS_W45", sizing.Phases(f"W-45, {records} records", self.own, self.root))
        self.project()
        self.caller = authz.Caller(self.ids["owner"])
        self.targets = [ref for ref, in self.sql(
            "SELECT revision_id FROM canonical.event ORDER BY commit_position OFFSET 1 LIMIT 20")]
        self.opens = Opens(self.inst.store.objects)
        self.addCleanup(os.close, self.opens.fd)
        self.unwrapped, self.embedded = [], []
        unwrap, embed = self.kms.unwrap, embedding.Model.embed

        def unwrapping(ref, wrapped, context):
            self.unwrapped.append(context.decode().rsplit("|", 1)[1])
            return unwrap(ref, wrapped, context)

        def embedding_text(model, *args, **kwargs):
            self.embedded.append(1)
            return embed(model, *args, **kwargs)

        for patcher in (patch.object(self.kms, "unwrap", unwrapping),
                        patch.object(embedding.Model, "embed", embedding_text)):
            patcher.start()
            self.addCleanup(patcher.stop)
        _, control = self.observed(self.background)
        control = self.named(control)
        self.assertEqual(self.sql("SELECT (SELECT count(*) FROM canonical.event)"
                                  " + (SELECT count(*) FROM canonical.coordination)"), [(records,)])
        self.assertEqual(self.inst.committer._connection().execute("SHOW synchronous_commit").fetchone(), ("on",))
        owner, agent = Client(self, "cli"), Client(self, "mcp")
        opened, _ = agent.call("session_open", request_id=new_id(), integration={"name": "codex", "build": "t"})
        self.assertEqual(opened["outcome"], "committed")
        ready = time.monotonic()
        idle()
        targets, out = iter(self.targets), []
        for number, (kind, size, text) in enumerate(saves(each), 1):
            if kind == "direct entry":
                def save(): return owner.call("capture_direct", request_id=new_id(), text=text)
            elif kind == "note":
                def save(): return agent.call("save_note", request_id=new_id(), text=text, marks=[],
                                              declarations=[{"kind": "none"}])
            else:
                target = next(targets)
                def save(): return owner.call("correct", request_id=new_id(), target_revision=target,
                                              replacement=text)
            (answer, seconds), effects = self.observed(save)
            if kind == "direct entry":
                self.assertEqual(answer["outcome"], "committed")
                result = answer["result"]
            else:
                envelope = json.loads(answer["envelope"])
                self.assertIsNone(envelope["error"], envelope)
                result = envelope["result"]
            out.append({"number": number, "kind": kind, "bytes": size,
                        "sha256": hashlib.sha256(text.encode()).hexdigest(), "seconds": round(seconds, 4),
                        "revision": result["revision_id"], **effects})
        idle()
        self.finish(out)
        return {"records": records, "seconds_to_fill": round(ready - began, 1), "control": control, "saves": out}

    def finish(self, out):
        """Settle what each save left, once all are done."""
        sealed = dict(self.sql("SELECT revision_id, payload_bytes FROM canonical.event WHERE revision_id = ANY(%s)",
                               ([save["revision"] for save in out],)))
        # The rows that one sum visits: counted by running the product's own statement once at the end. Every
        # save added one event.
        with self.watch.transaction():
            self.watch.execute("SET LOCAL max_parallel_workers_per_gather = 0")
            capture._quota(self.watch, self.scope, 0)
            visited, = self.watch.execute("SELECT sum(coalesce(seq_tup_read, 0) + coalesce(idx_tup_fetch, 0))::bigint"
                                          " FROM pg_stat_xact_user_tables").fetchone()
        for save in out:
            self.named(save)
            if sealed.get(save["revision"]) != save["bytes"]:
                raise AssertionError(f"save {save['number']} is not stored whole")
            read = sum(row["read"] for name, row in save["tables"].items() if "TOAST" not in name)
            save["sum"]["rows_read"] = save["sum"]["count"] * (visited - (len(out) - save["number"] + 1))
            save["statements"]["rows_read"] = read - save["sum"]["rows_read"]
            save["statements"]["rows_written"] = sum(
                row["inserted"] + row["updated"] + row["deleted"] for name, row in save["tables"].items()
                if "TOAST" not in name)


class SmallStore(Store):
    pass


class LargeStore(Store):
    pass


def writes(effects, what):
    """What an action wrote of ``what``, by table. A row taken away is no new segment or summary; it is
    reported with the tables."""
    return {name: row for name, row in effects["tables"].items()
            if (row["inserted"] or row["updated"]) and name not in QUEUES
            for pattern in WRITTEN[what] if fnmatchcase(name.removesuffix(" (TOAST)"), pattern)}


def started(effects, what):
    return [job for job in effects["jobs"] if job[1] != MERGE and JOBS.get(job[0]) == what]


def merges(effects):
    return [job for job in effects["jobs"] if job[1] == MERGE]


def others(effects):
    """The texts of other records that an action read: files, keys, and long texts that lie in their rows."""
    return [*effects["opened_others"], *effects["unwrapped_others"],
            *(name for name in effects["tables"] if name.removesuffix(" (TOAST)") in SEALED and "TOAST" in name)]


class Clauses:
    """The row's clauses over the realized saves of both stores."""

    maxDiff = None

    large, quick, each = None, False, 10

    @classmethod
    def idle(cls):
        """Called before and after the saves of each store."""

    @classmethod
    def keep(cls, runs):
        """The record so far."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs, own = {}, CountingCluster()
        cls.addClassCleanup(own.stop)
        own.start()
        for name, store, records in (("small", SmallStore, SMALL), ("large", LargeStore, cls.large)):
            cls.runs[name] = store.measured(own, records, cls.idle, cls.quick, cls.each)
            cls.keep(cls.runs)
        for name, run in cls.runs.items():
            for kind in ("direct entry", "note", "correction"):
                for size in (KIB, 100 * KIB):
                    of = [save for save in run["saves"] if (save["kind"], save["bytes"]) == (kind, size)]
                    parts = "; ".join(f"{part}: " + ", ".join(
                        f"{field} {min(save[part][field] for save in of)} to {max(save[part][field] for save in of)}"
                        for field in of[0][part]) for part in ("statements", "sum"))
                    print(f"W-45 {run['records']} records, {kind}, {size // KIB} KiB: at most"
                          f" {max(save['seconds'] for save in of):.3f} s; {parts}", flush=True)

    def every(self, find):
        """No save of either store shows what ``find`` finds. The control, where it was done, does."""
        for name, run in self.runs.items():
            self.assertTrue(find(run["control"]), "the observer does not see it when it is done")
            found = {(name, save["number"], save["kind"]): seen for save in run["saves"] if (seen := find(save))}
            self.assertEqual(found, {})

    def test_W45_no_index_segment_is_started_or_written(self):
        self.every(lambda effects: writes(effects, "index segment"))
        self.every(lambda effects: started(effects, "index segment"))

    def test_W45_no_merge_is_started(self):
        self.every(merges)

    def test_W45_no_summary_is_started_or_written(self):
        self.every(lambda effects: writes(effects, "summary"))

    def test_W45_no_extraction_is_started_or_written(self):
        self.every(lambda effects: writes(effects, "extraction"))
        self.every(lambda effects: started(effects, "extraction"))

    def test_W45_no_embedding_is_started_or_written(self):
        self.every(lambda effects: writes(effects, "embedding"))
        self.every(lambda effects: started(effects, "embedding"))
        self.every(lambda effects: effects["embedded"])

    def test_W45_a_save_starts_no_other_job_and_no_process_but_the_language_identifier(self):
        for run in self.runs.values():
            for save in run["saves"]:
                with self.subTest(records=run["records"], save=save["number"]):
                    self.assertLessEqual({kind for kind, _ in save["jobs"]}, {"language_tags"})
                    self.assertEqual([line for line in save["processes"] if "upms.language_worker" not in line], [])
            # A new serving table must be assigned to a clause.
            for name in {*run["control"]["tables"], *(name for save in run["saves"] for name in save["tables"])}:
                if name.startswith("serving."):
                    self.assertTrue(any(fnmatchcase(name.removesuffix(" (TOAST)"), pattern)
                                        for patterns in WRITTEN.values() for pattern in patterns), name)

    def test_W45_no_payload_of_another_record_is_read(self):
        self.every(lambda effects: effects["opened_others"])
        self.every(lambda effects: effects["unwrapped_others"])
        self.every(others)

    def test_W45_statements_rows_and_bytes_are_reported_in_pairs_with_the_sum_apart(self):
        small, large = (self.runs[name]["saves"] for name in ("small", "large"))
        self.assertEqual(Counter((save["kind"], save["bytes"]) for save in small),
                         {(kind, size): self.each for kind in ("direct entry", "note", "correction")
                          for size in (KIB, 100 * KIB)})
        for one, other in zip(small, large, strict=True):
            self.assertEqual(*([save[field] for field in ("number", "kind", "bytes", "sha256")]
                               for save in (one, other)))
            for save in (one, other):
                for part, fields in (("statements", ("count", "rows", "rows_read", "rows_written", "bytes_of_pages",
                                                     "bytes_of_log")),
                                     ("sum", ("count", "rows", "rows_read", "bytes_of_pages"))):
                    for field in fields:
                        self.assertGreater(save[part][field], 0, (save["number"], part, field))


class SmallForm(Clauses, unittest.TestCase):
    large, quick, each = 150, True, 2

    def test_W45_the_full_form_makes_the_sixty_saves_of_the_row(self):
        full = saves()
        self.assertEqual(Counter((kind, size) for kind, size, _ in full),
                         {(kind, size): 10 for kind in ("direct entry", "note", "correction")
                          for size in (1024, 102400)})
        self.assertEqual([len(text.encode()) for _, _, text in full], [size for _, size, _ in full])
        self.assertEqual(full, saves())
        self.assertEqual((FullForm.each, FullForm.quick, FullForm.large + len(full)), (10, False, 100_000))

    def test_W45_the_full_form_refuses_an_unsuitable_host(self):
        good = {"machine": "x86_64", "threads": 32, "memory_gib": 62, "disk": "nvme0n1", "free_gib": 90,
                "tcp": False, "record": True}
        self.assertEqual(unsuitable(good), [])
        for fact, value in (("machine", "aarch64"), ("threads", 16), ("memory_gib", 31), ("disk", "sda1"),
                            ("disk", None), ("free_gib", FREE_GIB - 1), ("tcp", True), ("record", False)):
            with self.subTest(fact=fact, value=value):
                self.assertEqual(unsuitable({**good, fact: value}), [f"{fact}: {value}"])


# ------------------------------------------------------------------ the full form

# The pilot profile 0.60 names its host in section 3.1. No text says what "qualified" or "idle" means as a
# number, so these bounds are this test's own.
FREE_GIB = 45                                           # 16 for the store, 13 for D4 section 16's reserve, and room
BUSY = 0.05                                             # of all processors, over ten seconds
STALLED = 5.0                                           # per cent of ten seconds in which some task waits for the disk


def host_facts():
    folder = tempfile.gettempdir()
    device = os.stat(folder).st_dev
    block = Path(f"/sys/dev/block/{os.major(device)}:{os.minor(device)}")
    return {"machine": platform.machine(), "threads": os.cpu_count(),
            "memory_gib": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30),
            "disk": block.resolve().name if block.exists() else None,
            "free_gib": shutil.disk_usage(folder).free >> 30,
            "tcp": os.environ.get("UPMS_PG_TCP") == "1", "record": os.path.isdir(os.environ.get("UPMS_W45_RECORD", ""))}


def unsuitable(facts):
    """Why this host is not the profile's: 32 threads, 62 GiB, one NVMe volume, PostgreSQL on a socket only."""
    fits = {"machine": facts["machine"] == "x86_64", "threads": facts["threads"] == 32,
            "memory_gib": facts["memory_gib"] >= 60, "disk": str(facts["disk"]).startswith("nvme"),
            "free_gib": facts["free_gib"] >= FREE_GIB, "tcp": not facts["tcp"], "record": facts["record"]}
    return [f"{name}: {facts[name]}" for name, fit in fits.items() if not fit]


def load():
    """The share of all processors in use, and of the time in which a task waited for a disk, over ten seconds."""
    def ticks():
        with open("/proc/stat") as stat:
            values = list(map(int, stat.readline().split()[1:9]))
        return sum(values), values[3] + values[4]

    total, idle = ticks()
    time.sleep(10)
    later, idle_later = ticks()
    with open("/proc/pressure/io") as pressure:
        stalled = float(pressure.readline().split()[1].removeprefix("avg10="))
    return {"busy": round(1 - (idle_later - idle) / (later - total), 4), "stalled_percent": stalled}


@unittest.skipUnless(FULL, "set UPMS_W45_FULL=1 and UPMS_W45_RECORD: hours on the idle host of the pilot profile")
class FullForm(Clauses, unittest.TestCase):
    large = ENVELOPE - SAVES

    @classmethod
    def setUpClass(cls):
        cls.facts = host_facts()
        if reasons := unsuitable(cls.facts):
            raise RuntimeError(f"W-45 does not run on this host: {'; '.join(reasons)}")
        cls.path = Path(os.environ["UPMS_W45_RECORD"], f"W45_{new_id()}.json")
        cls.loads = []
        cls.idle(patience=0)
        super().setUpClass()

    @classmethod
    def idle(cls, patience=600):
        """The host must be idle before the run, and before and after the saves of each store."""
        limit = time.monotonic() + patience
        while True:
            seen = load()
            if seen["busy"] <= BUSY and seen["stalled_percent"] <= STALLED:
                cls.loads.append(seen)
                return
            if time.monotonic() >= limit:
                raise RuntimeError(f"W-45 needs an idle host: {seen}")

    @classmethod
    def keep(cls, runs):
        """Written after each store and before any clause is judged. It holds no text."""
        cls.path.write_text(json.dumps({
            "case": "W-45", "written_at": datetime.now(timezone.utc).isoformat(), "seed": SEED,
            "host": {**cls.facts, "kernel": platform.release(), "python": platform.python_version()},
            "loads": cls.loads, "target_seconds": TARGET, "runs": runs}, indent=1) + "\n")
        print(f"W-45 record: {cls.path}", flush=True)

    def test_W45_each_save_is_acknowledged_within_2_s(self):
        self.assertEqual({(name, save["number"], save["kind"], save["bytes"]): save["seconds"]
                          for name, run in self.runs.items() for save in run["saves"] if save["seconds"] > TARGET}, {})
