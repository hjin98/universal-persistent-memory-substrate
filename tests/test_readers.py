"""Amendment 21, Text 3 on Amendment 4 point 1: every holder of a text or key in ``upmsd`` is registered before it can
open one, and a removal is confirmed only when it has let go. The expected answers come from that text and core §9.4."""
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import gc
import io
import json
import os
import select
import socket
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import mock, skipUnless
import weakref

from psycopg.types.json import Jsonb

from upms import (authz, capture, committer as committing, coordination, crypto, daemon, deferred_language, deletion, index_jobs,
                  label_index, lang, language_worker, opening, overview, reads, release, rendering, search, similarity)
from upms.errors import UpmsError
from upms.client import IndexClient
from upms.ids import new_id
from upms.protocol import ProtocolError

from . import test_opening, test_worker_leases_db
from .test_increment10b import MODEL_DIR, NO_MODEL
from .test_increment10b_db import EmbeddingCase
from .test_session_capture import NONE


def custody():
    """Count reader registrations and the creation sites of sender and worker rights per function."""
    places = Counter()

    def walk(node, module, names):
        for child in ast.iter_child_nodes(node):
            named = isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute):
                of = getattr(child.func.value, "attr", getattr(child.func.value, "id", None))
                if (child.func.attr in ("holding", "reading") and of not in ("self", "key_cache")
                        or child.func.attr == "insert" and child.args and
                        getattr(child.args[0], "value", None) == "release_right"):
                    places[".".join([module, *names])] += 1
            walk(child, module, [*names, child.name] if named else names)

    for path in Path(committing.__file__).parent.glob("*.py"):
        walk(ast.parse(path.read_text(encoding="utf-8")), path.stem, [])
    return places


class Watched(set):
    """The registered readers; ``ends`` runs when one counts as ended."""

    def __init__(self, ends):
        super().__init__()
        self.ends = ends

    def remove(self, reader):
        self.ends(reader)
        super().remove(reader)


@skipUnless(MODEL_DIR, NO_MODEL)
class HolderCase(EmbeddingCase):
    def worker_greeting(self):
        return IndexClient(self.inst.cfg.socket, self.inst.places).greeting()

    def setUp(self):
        super().setUp()
        self.addCleanup(self.pool.shutdown)
        self.settle()

    def settle(self):
        """Pending purge work has priority and would defer the work of this case."""
        for _ in range(8):
            self.inst.purge.tick()

    @property
    def pool(self):
        if "_pool" not in self.__dict__:
            self._pool = ThreadPoolExecutor(1)
        return self._pool

    def pausing(self, owner, name, *, after=True):
        """``owner.name``, which at its first use lets the owner confirm the deletion while the caller still holds what it has."""
        real = getattr(owner, name)

        def paused(*args, **kwargs):
            out = real(*args, **kwargs) if after else None
            if not self.answers:
                self.answers.append(self.pool.submit(self.confirmed).result(20))
            return out if after else real(*args, **kwargs)
        return mock.patch.object(owner, name, paused)

    def confirmed(self):
        reply = self.call(self.owner, "delete_confirm", confirmation_token=self.token, request_id=self.request)
        return self.envelope(reply["result"])["error"] if "result" in reply else reply["error"]

    def label(self):
        self.create(key="a label " + new_id())
        with self.pausing(self.model_binding.get(), "query"):
            self.d._embed_labels_once()

    def backfill(self):
        note = self.note(text="an older declaration", declarations=[
            {"kind": "referent", "mention": "word" + new_id()[:8], "referent_ref": self.put("a target")}])["result"]["revision_id"]
        self.sql("UPDATE canonical.declaration SET mention_key = NULL WHERE revision_id = %s", (note,))
        service = SimpleNamespace(instance=self.inst, _stop=mock.Mock(**{"wait.side_effect": [False, True]}))
        with self.pausing(capture, "mention_words"):
            daemon.Daemon._project_hubs(service)

    def refresh(self):
        _, due = self.due_body()
        with due, self.pausing(similarity, "decrypt_copy"):
            self.jobs.refresh_segments()

    def offer_preparation(self):
        self.create(key="an open label " + new_id())
        while self.d._embed_labels_once():
            pass
        with self.pausing(label_index, "stored"):
            self.send(self.mcp, "record_coordination", request_id=new_id(), kind="commitment", key="another " + new_id(),
                      value="due", declarations=NONE)

    def index_key(self):
        with self.pausing(self.jobs, "_lease"):
            self.build()

    def index_fields(self):
        self.rendering(self.capture_text("He fixed it yesterday."))
        with self.pausing(rendering, "open_field"):
            self.build(tier="E2")

    def due_body(self):
        """A published vector body, and the cache's word that its copy is due for a refresh."""
        self.build(tier="A")
        segment, = self.descriptors()
        with reads.read_snapshot(self.core_dsn) as conn:
            stamp = similarity.body_stamp(conn, self.tenant, segment)
        return segment.identity, mock.patch.object(self.jobs.segment_cache, "due",
                                                   return_value=[(segment.identity, self.scope, stamp, 0.0)])

    def stored_offer(self):
        """A key offer of several pages, after its first one."""
        mark = new_id()                                 # labels that differ by a number are surely similar
        for n in range(3):
            self.create(key=f"an open label {n} {mark}")
        for size in range(530, 2000, 50):               # one row's tokens vary with its identities
            out = self.send(self.mcp, "record_coordination", request_id=new_id(), kind="commitment",
                            key=f"an open label {size} {mark}", value="due", declarations=NONE, max_content=size)
            if isinstance(out.get("result"), str):
                offer = json.loads(out["result"])["key_offer"]
                if offer["similar_open_records"]:
                    break
        self.assertTrue(offer["continuation_token"], "the offer of this case needs a second page")
        return {**offer, "size": size}

    def offer_by_continuation(self):
        offer = self.stored_offer()
        with self.pausing(coordination, "_load_offer"):
            self.send(self.mcp, "record_coordination", continuation_token=offer["continuation_token"],
                      max_content=offer["size"])

    def offer_at_first(self):
        with self.pausing(coordination, "_load_offer"):
            self.offered()

    def offered(self):
        self.create(key="an open label " + new_id())
        return self.send(self.mcp, "record_coordination", request_id=new_id(), kind="commitment", key="another " + new_id(),
                         value="due", declarations=NONE)

    def offer_by_reference(self):
        offer = self.stored_offer()["offer_id"]
        with self.pausing(coordination, "_load_offer"):
            self.send(self.mcp, "record_coordination", offer_ref=offer)

    def preview_by_reference(self):
        other = self.connection("cli")
        page = self.send(other, "delete_preview", targets=[self.put("a note in a preview")], request_id=new_id())
        stored, = self.sql("SELECT deletion_preview_ref FROM canonical.release WHERE deletion_preview_ref IS NOT NULL"
                           " ORDER BY commit_position DESC LIMIT 1")[0]
        self.assertIsNone(self.envelope(page)["error"])
        with self.pausing(deletion, "_opened_page", after=False):
            self.send(other, "delete_preview", preview_ref=stored)

    @contextmanager
    def confirming_what_changed(self):
        """Confirms a preview whose set has grown since: the answer is a fresh preview."""
        tag, other = "tag" + new_id()[:8], self.connection("cli")
        mark = "UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            self.sql(mark, ([tag], self.put("a tagged note")))
            token = self.preview({"plan": {"tag": tag}}, other)[0]
            self.sql(mark, ([tag], self.put("a note that is tagged later")))
            yield lambda: self.call(other, "delete_confirm", confirmation_token=token, request_id=new_id())

    def preview_of_a_confirmation(self):
        with self.confirming_what_changed() as confirm, self.pausing(deletion, "_opened_page", after=False):
            confirm()

    def preview_in_status(self):
        tag, other = "tag" + new_id()[:8], self.connection("cli")
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            tagged, later = self.put("a tagged note"), self.put("a note that is tagged later")
            mark = "UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s"
            self.sql(mark, ([tag], tagged))
            token = self.preview({"plan": {"tag": tag}}, other)[0]
            reply = self.call(other, "delete_confirm", confirmation_token=token, request_id=new_id())
            scheduled = self.envelope(reply["result"])["result"]["deletion_id"]
            self.sql(mark, ([tag], later))
            self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                     " WHERE deletion_id = %s", (scheduled,))
            self.settle()
            with self.pausing(deletion, "_opened_page", after=False):
                self.send(other, "deletion_status", deletion_id=scheduled, fresh_preview=True)

    def page_of_a_search(self):
        for n in range(3):
            self.put(f"quartz fixture {n}")
        self.build()
        out = self.send(self.mcp, "search", query_text="quartz fixture", page_size=1)
        return json.loads(out["result"])

    def plan_by_continuation(self):
        token = self.page_of_a_search()["continuation_token"]
        with self.pausing(search, "load_plan"):
            self.send(self.mcp, "search", continuation_token=token)

    def plan_by_reference(self):
        plan = self.page_of_a_search()["plan_ref"]
        with self.pausing(search, "load_plan"):
            self.send(self.mcp, "search", plan_ref=plan)


class Holders(HolderCase):
    def test_p72r_a_removal_waits_for_each_holder_of_the_daemon(self):
        self.each_waits(self.label, self.backfill, self.refresh, self.offer_preparation, self.index_key, self.index_fields)

    def test_p72s_a_removal_waits_for_what_is_loaded_before_its_delivery(self):
        self.each_waits(self.offer_by_continuation, self.offer_by_reference, self.preview_by_reference,
                        self.preview_in_status, self.plan_by_continuation, self.plan_by_reference,
                        self.offer_at_first, self.preview_of_a_confirmation)

    def test_p78_a_commit_hands_no_opened_text_on(self):
        """Amendment 21, Text 3: "Register each holder before it can receive or open a covered key or protected content".
        A preview and an offer are such content (D4 §6.2). Between the step that makes one and its delivery nobody is
        registered, so nobody has it: a removal at that moment is confirmed at once."""
        given, commit = [], self.inst.committer.commit_bound

        def committed(**args):
            result = commit(**args)
            given.append((args["operation"], result))
            return result

        with self.confirming_what_changed() as confirm:
            for name, act, step in (("preview", confirm, (deletion, "preview_page")),
                                    ("offer", self.offered, (coordination, "offer_result"))):
                target = self.put("a note that goes " + new_id())
                self.token, self.request, self.answers = self.preview([target], self.owner)[0], new_id(), []
                with (self.subTest(name), mock.patch.object(self.inst.committer, "commit_bound", committed),
                      self.pausing(*step, after=False)):
                    reply = act()
                    self.assertEqual(self.answers, [None])
                    self.assertTrue(reply)
        named = [(op, key, value, result.result_id) for op, result in given for key, value in result.result.items()
                 if key in ("preview", "fresh_preview", "offer")]
        self.assertEqual({(op, key) for op, key, _, _ in named},
                         {("deletion_schedule", "fresh_preview"), ("record_coordination", "offer")})
        for op, key, value, name in named:
            self.assertEqual(value, name, op)

    def test_p78_a_stored_result_is_not_opened_from_a_snapshot_before_the_removal(self):
        """D4 §15 (Amendment 21): "A new use requires a fresh authorized unwrap ordered after the barrier"."""
        other = self.connection("cli")
        page = self.send(other, "delete_preview", targets=[self.put("a note in a preview")], request_id=new_id())
        self.assertIsNone(self.envelope(page)["error"])
        preview = json.loads(page["result"])["result_id"]
        offer = json.loads(self.offered()["result"])["key_offer"]["offer_id"]
        plan = self.page_of_a_search()["plan_ref"]
        committer, unwrap = self.inst.committer, self.inst.kms.unwrap
        for name, owner, step, act in (
                (preview, committer, "open_result", lambda: self.send(other, "delete_preview", preview_ref=preview)),
                (offer, committer, "open_result", lambda: self.send(self.mcp, "record_coordination", offer_ref=offer)),
                (plan, coordination, "_open", lambda: self.send(self.mcp, "search", plan_ref=plan))):
            real, seen = getattr(owner, step), []

            def removed(*args, **kwargs):
                if not seen:
                    seen.append("removed")
                    self.pool.submit(committer.internal, lambda txn: deletion.fence_removal(
                        txn, {self.scope}, self.ids["owner"], [name])).result(10)
                return real(*args, **kwargs)

            def observed(wrapper, wrapped, context):
                if name.encode() in context:
                    seen.append("opened")
                return unwrap(wrapper, wrapped, context)

            with (self.subTest(step), mock.patch.object(owner, step, removed),
                  mock.patch.object(self.inst.kms, "unwrap", observed)):
                self.assertEqual(self.envelope(act())["error"], {"error": "payload_unavailable", "reason": "key"})
                self.assertEqual(seen, ["removed"])

    def worker(self, *requests):
        """A worker's connection and what it sends: its greeting, an attempt over the exact keys of the scope, the
        ``requests``."""
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()),
                                 _process_id=f"{os.getpid()}:0:exited")
        self.addCleanup(conn.closed)
        begin = {"scope": self.scope, "mode": index_jobs.REBUILD, "tier": "E1", "attempt": new_id()}
        return conn, [self.worker_greeting()] + [
            {"id": n, "op": op, "args": args} for n, (op, args) in enumerate((("index_begin", begin), *requests))]

    def withdraw(self):
        target = self.put("a note that goes " + new_id())
        return lambda: self.pool.submit(self.inst.committer.internal, lambda txn: deletion.fence_removal(
            txn, {self.scope}, self.ids["owner"], [target])).result(10)

    def test_p78_a_worker_gets_no_key_after_a_removal_or_after_its_time(self):
        """D4 §15 (Amendment 21): "Reject a held reply tied to the invalidated authorization"; Amendment 15: the time is
        checked again after each wait."""
        self.put("a note to index")
        real, leased = self.d.hand_over, self.jobs.lease
        for name, error in (("removal", {"error": "revision_conflict", "reason": "e1_barrier"}),
                            ("time", {"error": "payload_unavailable", "reason": "key_deadline"}),
                            ("refused already", {"error": "payload_unavailable", "reason": "key_deadline"}),
                            ("nothing", None)):
            withdraw, sent = self.withdraw(), io.BytesIO()
            conn, frames = self.worker(("index_key", {}), ("index_abort", {}))

            def waited(connection, wfile, reply, *job):
                if "key" in reply.get("result", ()):
                    if name == "removal":
                        withdraw()
                    elif name == "time":
                        connection.index_job.attempt.started -= 61
                real(connection, wfile, reply, *job)

            def lease(job, *args, **options):
                if name == "refused already":
                    job.attempt.started = job.attempt.clock() - 61
                return leased(job, *args, **options)

            with (self.subTest(name), mock.patch.object(self.d, "hand_over", waited),
                  mock.patch.object(self.jobs, "lease", lease)):
                self.d.serve(conn, io.BytesIO(b"".join(json.dumps(frame).encode() + b"\n" for frame in frames)), sent)
                reply = [json.loads(line) for line in sent.getvalue().splitlines()][2]
                if "result" in reply:
                    reply["result"] = sorted(reply["result"])       # no message of a failure shows the key
                self.assertEqual(reply, {"id": 1, **(error or {"result": ["deadline", "key", "lease"]})})

    def test_p78_a_frame_that_waits_for_room_ends_with_its_right(self):
        """As above, "after each wait": the rest of a frame does not follow after the removal."""
        self.put("a note to index")
        withdraw, (conn, (hello, begin)) = self.withdraw(), self.worker()
        conn.hello(hello)
        self.assertIn("result", self.d.dispatch(conn, begin))
        reply = {"id": 1, "result": {"fields": "x" * 900_000}}
        with socket.create_server(("127.0.0.1", 0)) as server, socket.create_connection(server.getsockname()) as sender:
            sender.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
            taker, _ = server.accept()
            taker.settimeout(10)
            with taker, sender.makefile("wb") as wfile, ThreadPoolExecutor(1) as pool:
                written = pool.submit(self.d.hand_over, conn, wfile, reply, conn.index_job)
                got = taker.recv(1000)
                withdraw()
                while written.running() or select.select([taker], [], [], 0)[0]:
                    if select.select([taker], [], [], 0.05)[0]:
                        got += taker.recv(1 << 16)
                self.assertIsInstance(written.exception(10), ProtocolError)
        self.assertGreater(len(got), 0)
        self.assertNotIn(b"\n", got)

    def each_waits(self, *holders):
        for holder in holders:
            with self.subTest(holder=holder.__name__):
                for n in range(2):
                    self.put(f"a retained note {n}")
                target = self.put("a note that goes " + new_id())
                self.token, self.request, self.answers = self.preview([target], self.owner)[0], new_id(), []
                refused = None
                try:
                    holder()
                except UpmsError as error:
                    refused = error.to_dict()           # its work may be refused after the removal
                self.assertEqual(len(self.answers), 1, f"the holder was not reached: {refused}")
                self.assertEqual(self.answers, ["barrier_deadline_failed"])
                self.assertTrue(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s", (target,)))
                self.assertFalse(self.inst.committer.readers)
                self.assertIsNone(self.confirmed())
                self.settle()

    def test_p72s_what_a_worker_is_given_is_held_until_its_reply_is_out(self):
        """A worker that exits does not end the custody of this daemon, which still writes the reply."""
        class Reply(dict):
            pass

        self.rendering(self.capture_text("He fixed it yesterday."))
        self.settle()
        frames = [self.worker_greeting()]
        frames += [{"id": n, "op": op, "args": args} for n, (op, args) in enumerate((
            ("index_begin", {"scope": self.scope, "mode": index_jobs.REBUILD, "tier": "E2", "attempt": new_id()}),
            ("index_key", {}), ("index_fields", {}), ("index_abort", {})))]
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()),
                                 _process_id=f"{os.getpid()}:0:exited")
        held, given = [], []
        dispatch, hand_over, sent = self.d.dispatch, self.d.hand_over, io.BytesIO()

        def dispatched(connection, frame):
            out = Reply(dispatch(connection, frame))
            if frame["op"] in ("index_key", "index_fields"):
                self.assertNotIn("error", out)
                held.append(weakref.ref(out))
            return out

        def handed(connection, wfile, reply, *job):
            hand_over(connection, wfile, reply, *job)
            if type(reply) is Reply and held and held[-1]() is reply:
                given.append([(r.scopes, r.attempt is connection.index_job.attempt) for r in self.inst.committer.readers])

        reached, readers = self.ended_with(held)
        with readers, mock.patch.object(self.d, "dispatch", dispatched), mock.patch.object(self.d, "hand_over", handed):
            self.d.serve(conn, io.BytesIO(b"".join(json.dumps(frame).encode() + b"\n" for frame in frames)), sent)
        self.assertEqual(sent.getvalue().count(b"\n"), len(frames))
        self.assertEqual(given, [[(frozenset({self.scope}), True)]] * 2)
        self.assertEqual(len(held), 2)
        self.assertFalse(any(map(any, reached)), "a reader ended before the reply was gone")

    def test_p72r_a_refresh_opens_nothing_from_a_snapshot_before_the_removal(self):
        """D4 §15: a new use needs an unwrap that is ordered after the barrier."""
        target = self.put("a note in a mixed segment")
        self.put("a note that stays")
        segment, due = self.due_body()
        committer, unwrap, seen, real = self.inst.committer, self.inst.kms.unwrap, [], similarity.body_stamp

        def removed(*args):
            out = real(*args)
            self.pool.submit(committer.internal, lambda txn: deletion.fence_removal(
                txn, {self.scope}, self.ids["owner"], [target])).result(10)
            return out

        def observed(wrapper, wrapped, context):
            seen.append(context)
            return unwrap(wrapper, wrapped, context)

        with (due, mock.patch.object(similarity, "body_stamp", removed), mock.patch.object(self.inst.kms, "unwrap", observed)):
            self.assertEqual(self.jobs.refresh_segments(), 0)
        self.assertEqual([c for c in seen if segment.encode() in c], [])

    def test_p72s_an_offer_opens_nothing_from_a_snapshot_before_the_removal(self):
        """D4 §15, as above, for the open labels that a new key is compared with."""
        key = self.create(key="an open label " + new_id())["key_id"]
        while self.d._embed_labels_once():
            pass
        entry, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s", (key,))[0]
        committer, unwrap, seen, inside = self.inst.committer, self.inst.kms.unwrap, [], []
        prepare, rows = coordination._prepare_offer, coordination._open_rows

        def prepared(*args):
            inside.append(True)
            try:
                return prepare(*args)
            finally:
                inside.clear()

        def removed(*args):
            out = rows(*args)
            if inside:
                self.pool.submit(committer.internal, lambda txn: deletion.fence_removal(
                    txn, {self.scope}, self.ids["owner"], [entry])).result(10)
                inside.append("removed")
            return out

        def observed(wrapper, wrapped, context):
            seen.append("removed" in inside and entry.encode() in context)
            return unwrap(wrapper, wrapped, context)

        with (mock.patch.object(coordination, "_prepare_offer", prepared), mock.patch.object(coordination, "_open_rows", removed),
              mock.patch.object(self.inst.kms, "unwrap", observed)):
            reply = self.call(self.mcp, "record_coordination", request_id=new_id(), kind="commitment", key="another " + new_id(),
                              value="due", declarations=NONE)
        self.assertEqual(self.envelope(reply["result"])["error"], {"error": "payload_unavailable", "reason": "key"})
        self.assertFalse(any(seen), "a key that the removal withdrew was opened from the older snapshot")

    def test_p72r_a_language_tag_withdraws_no_text_and_waits_for_no_reader(self):
        """Core §9.4: language-tag correction leaves the text usable; it withdraws only older analysis."""
        target = self.capture_text("Texto de prueba.")
        self.build()
        self.build(tier="A")
        segment, = self.descriptors()
        with self.inst.committer.reading(), reads.read_snapshot(self.core_dsn) as conn:
            self.jobs.segment_key(conn, segment)                    # a vector body does not depend on the tag (§12.3)
            tagged = self.pool.submit(self.applied, "correct", target, conn=self.owner,
                                      language_tag={"span": 0, "tag": "es"}).result(20)
            self.assertEqual(tagged["status"], "applied")
            request = new_id()
            fields = {"request_id": request, "target_revision": target, "retraction": True}
            waits = self.pool.submit(self.call, self.owner, "correct", **fields).result(20)
            self.assertEqual(waits["error"], "barrier_deadline_failed", waits)
        self.assertIsNone(self.envelope(self.call(self.owner, "correct", **fields)["result"])["error"])

    def test_p72s_a_language_tag_waits_for_the_holders_of_the_older_analysis(self):
        """D4 §12.3 withdraws the entries of the older tag; Amendment 21 has them dropped before the confirmation."""
        target = self.put("quartz fixture")
        self.build()
        fields = {"request_id": new_id(), "target_revision": target, "language_tag": {"span": 0, "tag": "de"}}
        real, waited = self.jobs.index_key, []

        def paused(*args, **kwargs):
            out = real(*args, **kwargs)
            if not waited:
                waited.append(self.pool.submit(self.call, self.owner, "correct", **fields).result(20))
            return out

        with mock.patch.object(self.jobs, "index_key", paused):
            self.send(self.mcp, "search", query_text="quartz fixture")
        self.assertEqual([reply.get("error") for reply in waited], ["barrier_deadline_failed"])
        self.assertIsNone(self.envelope(self.call(self.owner, "correct", **fields)["result"])["error"])

    def test_p72s_a_replayed_language_tag_has_the_same_holders(self):
        target = self.put("quartz fixture")
        self.build()
        self.applied("correct", target, conn=self.owner, language_tag={"span": 0, "tag": "de"})
        committer, logged = self.inst.committer, self.inst.logged
        entry = next(e.body for e in reversed(logged.log.entries()) if e.body["kind"] == "correction")
        handler = logged.handlers["correction"]
        for holds in (False, True):
            with self.subTest(holds_analysis=holds), committer.reading() as reader, \
                    reads.read_snapshot(self.core_dsn) as conn:
                if holds:
                    version, = conn.execute("SELECT max(key_version) FROM canonical.key_inventory WHERE key_kind = 'scope_index'"
                                            " AND subject_ref = %s", (self.scope,)).fetchone()
                    self.jobs.index_key(conn, self.scope, version)
                again = {**entry, "allocated_ids": [new_id()]}          # as if the control were not there yet
                self.pool.submit(committer.internal, lambda txn: handler.apply_decided(txn, again)).result(20)
                last = max(epoch for scope, epoch in committer.barriers if scope == self.scope)
                self.assertEqual(committer.barriers[self.scope, last].readers, (reader,) if holds else ())

    def ended_with(self, held):
        """What of ``held`` can still be reached when a reader counts as ended."""
        reached = []

        def ends(_reader):
            gc.collect()
            reached.append([ref() is not None for ref in held])
        return reached, mock.patch.object(self.inst.committer, "readers", Watched(ends))

    def test_p72r_a_reader_ends_after_its_page_is_gone(self):
        self.put("a line of the page")
        held, assemble = [], overview.assemble

        def watched(state, scopes, position, detail, task, operation, home, revision, lines):
            out = assemble(state, scopes, position, detail, task, operation, home, revision, lines)
            held.extend(weakref.ref(line) for line in lines)
            return out
        reached, readers = self.ended_with(held)
        with readers, mock.patch.object(overview, "assemble", watched):
            self.assertIsNone(self.envelope(self.send(self.mcp, "get_overview", level="L0"))["error"])
        self.assertTrue(held)
        self.assertEqual(reached, [[False] * len(held)])

    def test_p72r_a_failed_reader_ends_after_its_frames_are_empty(self):
        class Text(str):
            pass

        held = []
        reached, readers = self.ended_with(held)

        def opens():
            text = Text("opened")
            held.append(weakref.ref(text))
            raise UpmsError("payload_unavailable")
        with readers, self.assertRaises(UpmsError):
            with self.inst.committer.reading():
                opens()
        self.assertEqual(reached, [[False]])

    def test_p72r_the_label_step_ends_after_its_label_is_gone(self):
        class Labels(dict):
            pass

        self.create(key="a label " + new_id())
        held, real = [], coordination._open

        def opened(*args):
            out = real(*args)
            if "labels" in out:
                out = {**out, "labels": Labels(out["labels"])}
                held.append(weakref.ref(out["labels"]))
            return out
        reached, readers = self.ended_with(held)
        with readers, mock.patch.object(coordination, "_open", opened):
            self.assertTrue(self.d._embed_labels_once())
        self.assertEqual((len(held), reached), (1, [[False]]))

    def test_p72r_the_label_step_is_no_reader_while_it_waits_for_its_turn(self):
        self.create(key="a label " + new_id())
        committer, enter, seen = self.inst.committer, self.d.processing.enter, []

        def entered(*args, **kwargs):
            seen.append(len(committer.readers))
            return enter(*args, **kwargs)
        with mock.patch.object(self.d.processing, "enter", entered):
            self.assertTrue(self.d._embed_labels_once())
        self.assertEqual(seen, [0])


class CustodyKinds(HolderCase):
    """W-90 R4: every kind of custody. Each scenario below reaches one more place that takes custody."""

    def rendering_preparation(self):
        source = self.capture_text("He fixed it yesterday.")
        with self.pausing(reads, "_text"):
            self.call(self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0, declarations=NONE,
                      edits=[{"insert_at": 2, "text": " [Bob Lee]", "link_ref": source, "basis": "a synthetic basis"}])

    def redaction_preparation(self):
        source = self.capture_text("He fixed it yesterday.")
        with self.pausing(reads, "_text"):
            self.call(self.owner, "redact", request_id=new_id(), event_revision=source,
                      remove_spans=[{"byte_start": 0, "byte_end": 3}])

    def read_for_an_answer(self):
        source = self.capture_text("He fixed it yesterday.")
        with self.pausing(reads, "_text"):
            self.call(self.mcp, "expand", revision=source, detail="full")

    def opening_of_a_replacement(self):
        with mock.patch.object(opening, "LIMIT", 3):
            source, _ = test_opening.Opening.source(self)
            revision = test_opening.Opening.remove(self, source)["result"]["revision_id"]
            with self.pausing(opening, "check"):
                for _ in range(9):
                    with self.inst.committer.key_cache.attempt():
                        opening.step(self.inst, revision)

    def language_step(self):
        note = self.put("The synthetic note was written in plain English for this fixture.")
        self.sql("UPDATE canonical.span SET language = 'und', language_confidence = NULL, language_deferred = 'fixture'"
                 " WHERE revision_id = %s", (note,))
        # A language is found later only after a restore's review.
        if not self.sql("SELECT 1 FROM canonical.restore_record"):
            self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
                "restore_id": "fixture", "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven"}))
        self.sql("UPDATE canonical.scope_config SET reviewed_language_binding = %s, restore_ref = 'fixture',"
                 " eligible_processors = eligible_processors || %s", (Jsonb(lang.binding()), Jsonb(["upms.lang"])))
        with self.pausing(language_worker, "call_each"):
            deferred_language.run_once(self.jobs, self.d.processing, lambda _: None)

    def proof_of_a_rebuild(self):
        self.put("a note to index " + new_id())
        job = self.jobs.begin(self.scope, index_jobs.REBUILD, "E1")
        with self.pausing(self.jobs, "_rebuild_missing"):
            self.jobs.publish(job, failed=[(*ref, "index_input") for ref in job.selected])

    def look_before_a_due_deletion(self):
        plan = {"plan": {"logical_id": self.logical(self.put("a note that is due"))}}
        identity = self.drop(plan)["deletion_id"]
        self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second' WHERE deletion_id = %s",
                 (identity,))
        with self.pausing(deletion, "_fresh"):
            self.inst.purge._execute(identity)

    def reply_to_a_worker(self):
        self.put("a note to index")
        frames = [self.worker_greeting()]
        frames += [{"id": n, "op": op, "args": args} for n, (op, args) in enumerate((
            ("index_begin", {"scope": self.scope, "mode": index_jobs.REBUILD, "tier": "E1", "attempt": new_id()}),
            ("index_key", {})))]
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()),
                                 _process_id=f"{os.getpid()}:0:exited")
        with self.pausing(self.jobs, "_lease"):
            self.d.serve(conn, io.BytesIO(b"".join(json.dumps(frame).encode() + b"\n" for frame in frames)), io.BytesIO())

    def withdraw(self):
        """A removal's fence, committed, and the barriers that it set."""
        cutoff = {}
        self.inst.committer.internal(lambda txn: cutoff.update(
            deletion.fence_removal(txn, {self.scope}, self.ids["owner"], [self.target])[0]))
        return cutoff, [self.inst.committer.barriers[barrier] for barrier in cutoff.items()]

    def confirmable(self, cutoff):
        """What every confirmation asks before it answers (§13.2)."""
        try:
            release.wait_for_senders(self.inst.committer, cutoff, 0.1)
        except UpmsError as error:
            self.assertEqual(error.code, "barrier_deadline_failed")
            return False
        return True

    def false_claims(self):
        """While a reader still holds what it has, others say that it is gone. Returns what then stands."""
        committer = self.inst.committer
        self.cutoff, barriers = self.withdraw()
        holders = [reader for barrier in barriers for reader in barrier.readers if reader.ended is None]
        said = {"nothing": self.confirmable(self.cutoff)}
        for reader in holders:                      # a part of the same work lets go
            with committer.holding(reader.scopes, reader.attempt):
                pass
        said["partial discard"] = self.confirmable(self.cutoff)
        with committer.holding():                   # one that began after the removal lets go
            pass
        said["wrong epoch"] = self.confirmable(self.cutoff)
        for claim in (lambda: release.end_worker(committer, new_id(), "another process"),
                      lambda: release.worker_dropped(committer, new_id(), "another process",
                                                     epoch=self.cutoff[self.scope], leases=0)):
            try:                                    # somebody else says that it let go
                claim()
            except UpmsError:
                pass
        said["wrong holder"] = self.confirmable(self.cutoff)
        return said, {self.places[id(reader)] for reader in holders if reader.ended is None}

    def send_owner(self):
        peer, committer = self.session(), self.inst.committer
        source, self.target = self.capture_text("He fixed it yesterday."), self.put("a note that goes")
        right, others = (self.ok(conn, "expand", revision=source)["right_id"] for conn in (self.mcp, peer))
        self.ok(self.mcp, "begin_send", right_id=right)
        cutoff, _ = self.withdraw()
        self.assertFalse(self.confirmable(cutoff))
        self.assertEqual(self.call(peer, "end_send", right_id=right)["error"], "not_found_or_unauthorized")
        self.assertFalse(self.confirmable(cutoff), "wrong holder")
        self.assertEqual(self.call(peer, "begin_send", right_id=others)["error"], "release_revoked")
        # A right of a later epoch cannot answer for it: none is given while this one stands.
        self.assertEqual(self.call(self.mcp, "expand", revision=source)["error"], "release_unavailable")
        self.assertFalse(self.confirmable(cutoff), "wrong epoch")
        release.cancel(committer, right)            # nothing went out, says one that already writes
        self.assertFalse(self.confirmable(cutoff), "partial discard")
        self.ok(self.mcp, "end_send", right_id=right)
        self.assertTrue(self.confirmable(cutoff))

    def kinds(self):
        """The scenario of each place that registers a reader."""
        return {
            "capture._capture": self.rendering_preparation,
            "coordination._record_prepared": self.offer_preparation,
            "coordination.offer_result": self.offer_at_first,
            "daemon.Connection._dispatch": self.plan_by_reference,
            "daemon.Daemon._project_hubs": self.backfill,
            "daemon.Daemon.serve": self.reply_to_a_worker,
            "deletion.preview_page": self.preview_of_a_confirmation,
            "delivery.Delivery.read": self.read_for_an_answer,
            "index_jobs.IndexJobs.input_fields": self.index_fields,
            "index_jobs.IndexJobs.lease": self.index_key,
            "index_jobs.IndexJobs.publish": self.proof_of_a_rebuild,
            "index_jobs.IndexJobs.refresh_segments": self.refresh,
            "label_index.run_once": self.label,
            "lifecycle.Barrier.reading": self.redaction_preparation,
            "opening._check_payload": self.opening_of_a_replacement,
            "purge.Controller._execute": self.look_before_a_due_deletion,
            "deferred_language._outputs": self.language_step,       # the last: it changes the configuration
        }


class Custody(CustodyKinds):
    """Who cannot end a custody."""

    def test_W90_R4_only_the_holder_itself_ends_each_kind_of_custody(self):
        """No acknowledgement ends a reader's custody, only its own end does. The kinds come from the code: a new place
        fails here until it has a row."""
        readers = self.kinds()
        rights = {
            "release.hold.fn": self.send_owner,
            # The worker's acknowledgement has a case of its own, over real processes.
            "release.register_worker": test_worker_leases_db.LeaseAuthority
                .test_ENC_1_i_an_acknowledgement_binds_the_process_the_epoch_and_the_leases,
        }
        expected = dict.fromkeys((*readers, *rights), 1)
        self.assertEqual(custody(), expected, "each function's custody registration count needs a matching row")
        with self.subTest("release.hold.fn"):
            self.send_owner()
        entered = {"lifecycle.Barrier.reading": "logged.LoggedOperations._run"}      # it hands its custody to its caller
        reader, self.places, kept = committing.Reader, {}, []

        def registered(*args):
            made, frame = reader(*args), sys._getframe(1)
            while Path(frame.f_code.co_filename).name in ("committer.py", "contextlib.py"):
                frame = frame.f_back
            self.places[id(made)] = f"{Path(frame.f_code.co_filename).stem}.{frame.f_code.co_qualname}"
            kept.append(made)                       # so that no identity is used twice
            return made

        for place, holder in readers.items():
            with self.subTest(place), mock.patch.object(committing, "Reader", registered), \
                    mock.patch.object(self, "confirmed", self.false_claims):
                self.answers, self.target = [], self.put("a note that goes " + new_id())
                try:
                    holder()
                except UpmsError:
                    pass                            # its work may be refused after the removal
                self.assertEqual(len(self.answers), 1, "the holder was not reached")
                (said, places), = self.answers
                self.assertEqual(said, dict.fromkeys(("nothing", "partial discard", "wrong epoch", "wrong holder"), False))
                self.assertIn(entered.get(place, place), places)
                self.assertTrue(self.confirmable(self.cutoff), "the holder itself has let go")
            self.settle()


class Registration(CustodyKinds):
    """W-90 R4: "Race registration and receipt or opening for a holder without a lease"."""

    # What the act of these opens under the key of a record's text. The others open an index or a stored result only.
    OPEN_A_TEXT = {
        "capture._capture", "coordination._record_prepared", "daemon.Connection._dispatch",
        "daemon.Daemon._project_hubs", "delivery.Delivery.read", "index_jobs.IndexJobs.input_fields", "label_index.run_once",
        "lifecycle.Barrier.reading", "opening._check_payload", "deferred_language._outputs"}

    def texts(self, conn=None):
        """The records whose text is there and not removed."""
        query = ("SELECT k.subject_ref FROM canonical.key_inventory k JOIN canonical.record r ON r.revision_id = k.subject_ref"
                 " WHERE k.key_kind = 'unit_data' AND k.state = 'live' AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
                 " WHERE t.logical_or_revision_id = r.revision_id)")
        return [ref for ref, in (self.sql(query) if conn is None else conn.execute(query))]

    def remove_all(self):
        """A removal of every text, committed."""
        def apply(txn):
            self.removed = self.texts(txn.conn)
            for ref in self.removed:
                txn.insert("tombstone", {"logical_or_revision_id": ref, "unit_kind": "event", "deleted_at": txn.committed_at,
                                         "request_id": new_id()})
            self.cutoff = deletion.fence_removal(txn, {self.scope}, self.ids["owner"], self.removed)[0]
        self.inst.committer.internal(apply)

    @contextmanager
    def pausing(self, _owner, _name, *, after=True):
        """The scenario begins its act here. Watches its first registration at the place, and whose keys it gets then."""
        committer, cache = self.inst.committer, self.inst.committer.key_cache
        holding, self.there = committer.holding, set(self.texts())

        @contextmanager
        def registering(*args, **kwargs):
            frame = sys._getframe(1)
            while Path(frame.f_code.co_filename).name in ("committer.py", "contextlib.py"):
                frame = frame.f_back
            here = not self.reached and self.place == f"{Path(frame.f_code.co_filename).stem}.{frame.f_code.co_qualname}"
            if here and self.removal == "before":
                self.pool.submit(self.remove_all).result(20)
            with holding(*args, **kwargs) as reader:
                if here:
                    self.reached.append(reader)
                    if self.removal == "after":
                        self.pool.submit(self.remove_all).result(20)
                        self.waited = not self.pool.submit(self.confirmable, self.cutoff).result(20)
                yield reader

        def watched(get, at):
            def got(*args):
                key = get(*args)
                if self.reached:
                    self.got.add(args[at])
                return key
            return got

        with (mock.patch.object(committer, "holding", registering),
              mock.patch.object(cache, "get_with_time", watched(cache.get_with_time, 2)),
              mock.patch.object(cache, "unwrap_uncached", watched(cache.unwrap_uncached, 0))):
            yield

    def test_W90_R4_a_removal_beside_a_registration_is_waited_for_and_opens_nothing_later(self):
        """"Show either registered custody included in the fence or refusal before any material becomes usable." The removal
        commits just before the holder registers, or just after it."""
        for place, holder in self.kinds().items():
            self.place = {"lifecycle.Barrier.reading": "logged.LoggedOperations._run"}.get(place, place)
            for self.removal in ("never", "before", "after"):
                if (place, self.removal) == ("daemon.Daemon._project_hubs", "before"):
                    continue                        # F-T164-01, the test below
                with self.subTest(place, removal=self.removal):
                    self.reached, self.got, self.removed, self.waited = [], set(), [], False
                    try:
                        holder()
                    except UpmsError:
                        self.assertNotEqual(self.removal, "never")      # its work may be refused after the removal
                    self.assertEqual(len(self.reached), 1, "the registration was not reached")
                    if self.removal == "never":
                        self.assertEqual(not self.got.isdisjoint(self.there), place in self.OPEN_A_TEXT)
                        continue
                    self.assertEqual(self.got & set(self.removed), set(), "a removed text was opened")
                    # An answer names the scopes that it holds only with its right, and opens nothing before that.
                    self.assertEqual(self.waited, self.removal == "after" and place != "delivery.Delivery.read")
                    self.assertTrue(self.confirmable(self.cutoff), "the holder has let go")
                self.settle()

    def test_W90_R4_the_backfill_of_mentions_opens_no_deleted_note(self):
        """Core §9.4: a removal refuses each new use. The note is deleted, and its purge has not come yet."""
        self.place, self.removal, self.reached, self.got = "daemon.Daemon._project_hubs", "never", [], set()
        real = self.sql

        def deleted_first(query, params=()):
            out = real(query, params)
            if query.startswith("UPDATE canonical.declaration SET mention_key = NULL"):
                self.drop(list(params))
            return out

        with mock.patch.object(self, "sql", deleted_first), mock.patch.object(self.inst.purge, "tick"):
            self.backfill()
        note, = real("SELECT logical_or_revision_id FROM canonical.tombstone ORDER BY commit_position DESC LIMIT 1")[0]
        self.assertEqual(len(self.reached), 1)
        self.assertNotIn(note, self.got, "a deleted note was opened")


class Senders(HolderCase):
    """W-90 R4: "a sender that holds only the fixed bytes, then one that also holds source text"."""

    def withdraw(self):
        """A removal of the source, committed; and whether it can be confirmed at once."""
        cutoff = {}

        def apply(txn):
            txn.insert("tombstone", {"logical_or_revision_id": self.source, "unit_kind": "event",
                                     "deleted_at": txn.committed_at, "request_id": new_id()})
            cutoff.update(deletion.fence_removal(txn, {self.scope}, self.ids["owner"], [self.source])[0])
        self.inst.committer.internal(apply)
        return cutoff, Custody.confirmable(self, cutoff)

    def test_W90_R4_fixed_bytes_are_excused_with_their_right_and_a_source_text_is_not(self):
        commit = release.commit
        for holds in ("the fixed bytes", "the source too"):
            with self.subTest(holds):
                self.source, seen = self.capture_text("He fixed it yesterday."), []

                def committed(*args, seen=seen, holds=holds, **kwargs):
                    out = commit(*args, **kwargs)
                    if holds == "the source too" and not seen:      # the answer is finished, and its page is still here
                        seen.append(self.pool.submit(self.withdraw).result(20))
                    return out

                with mock.patch.object(release, "commit", committed):
                    answer = self.ok(self.mcp, "expand", revision=self.source, detail="full")
                self.assertIn("He fixed it yesterday.", answer["content"])
                if not seen:
                    seen.append(self.withdraw())
                (cutoff, confirmed), = seen
                self.assertEqual(confirmed, holds == "the fixed bytes")
                self.assertEqual(self.state(answer["right_id"]), "fenced")
                self.assertTrue(Custody.confirmable(self, cutoff), "the reader has let go of its source")
                self.assertEqual(self.call(self.mcp, "begin_send", right_id=answer["right_id"])["error"], "release_revoked",
                                 "the clearance is no right to send")

    def test_W90_R4_a_key_reply_that_the_removal_overtakes_is_dropped_before_the_confirmation(self):
        """"Release a late reply and prove it is neither accepted nor installed. Observe disposal … then lawful confirmation"."""
        self.source, alive, seen = self.capture_text("He fixed it yesterday."), [0], []
        cache, unwrap, opened = self.inst.committer.key_cache, self.inst.kms.unwrap, crypto.open_sealed

        class Key(bytes):
            def __init__(self, _):
                alive[0] += 1

            def __del__(self):
                alive[0] -= 1

        def late(wrapper, wrapped, context):
            key = unwrap(wrapper, wrapped, context)
            if self.source.encode() not in context:
                return key
            if not seen:
                seen.append(self.pool.submit(self.withdraw).result(20))
            return Key(key)

        def observed(key, tenant, unit, *args):
            self.assertNotIsInstance(key, Key, "the late key was used")
            return opened(key, tenant, unit, *args)

        def ends(_reader):
            gc.collect()
            left.append(alive[0])

        cache.drop_subject(self.source)
        left = []
        with (mock.patch.object(self.inst.kms, "unwrap", late), mock.patch.object(crypto, "open_sealed", observed),
              mock.patch.object(self.inst.committer, "readers", Watched(ends))):
            reply = self.call(self.mcp, "expand", revision=self.source, detail="full")
        (cutoff, confirmed), = seen
        self.assertFalse(confirmed, "the reader that waits for the key was not waited for")
        self.assertNotIn("He fixed it yesterday.", json.dumps(reply))
        self.assertEqual([key for key, (subject, _) in cache._entries.items() if subject == self.source], [])
        self.assertEqual((left[-1], alive), (0, [0]), "the reader ended with the key in hand")
        self.assertTrue(Custody.confirmable(self, cutoff))


class HolderWithAChild(CustodyKinds):
    """W-90 R4: "a parent's exit counted for its child". The daemon gives a text to one kind of child, which finds its
    language."""

    @contextmanager
    def pausing(self, _owner, _name, *, after=True):
        """The scenario begins its act here. Looks at the child once the whole text is in its pipe."""
        write, popen, committer = language_worker._write, language_worker.subprocess.Popen, self.inst.committer
        self.ended, children = [], []
        ours, theirs = os.pipe()
        os.set_inheritable(ours, True)              # a file of the daemon that a careless start would pass on
        self.addCleanup(os.close, ours)
        self.addCleanup(os.close, theirs)

        def started(*args, **kwargs):
            children.append(popen(*args, **kwargs))
            its = Path(f"/proc/{children[-1].pid}/fd/{ours}")       # later the child does not let us look
            self.inherited = its.is_symlink() and os.readlink(its) == os.readlink(f"/proc/self/fd/{ours}")
            return children[-1]

        def written(pipe, text, deadline):
            write(pipe, text, deadline)
            child, = children
            self.assertIsNone(child.poll())
            self.cutoff, _ = self.pool.submit(self.withdraw).result(20)
            self.confirmed = self.pool.submit(self.confirmable, self.cutoff).result(20)

        def ends(_reader):
            self.ended += [child.returncode is not None for child in children]

        with (mock.patch.object(language_worker.subprocess, "Popen", started),
              mock.patch.object(language_worker, "_write", written), mock.patch.object(committer, "readers", Watched(ends))):
            yield

    def test_W90_R4_a_child_inherits_no_file_and_its_text_is_held_until_it_has_ended(self):
        self.target = self.put("a note that goes")
        self.language_step()
        self.assertFalse(self.inherited, "the child has a file of the daemon")
        self.assertFalse(self.confirmed, "a removal was confirmed while the child had the text")
        self.assertEqual(self.ended, [True], "the custody ended before the child")
        self.assertTrue(self.confirmable(self.cutoff))
