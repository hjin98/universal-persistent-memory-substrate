"""Amendment 18 redactions with the opening limit lowered for the witnesses."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, nullcontext
import json
from pathlib import Path
from threading import Event
import time
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from upms import authz, capture, crypto, daemon, deletion, delivery, lang, lexical, lifecycle, logged, mirror, opening, reads, restore, search
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from .test_lifecycle import LifecycleCase
from .test_replica import ReplicaFixture, UNIX
from .test_restore import RestoreCase


class Opening(LifecycleCase):
    def setUp(self):
        super().setUp()
        self.enterContext(patch.object(opening, "LIMIT", 3))

    def source(self, count=4, *, connection=None):
        parts = ["remove and keep. ", "An ordinary sentence. ", "Évidence. ", "Final line. ",
                 "Another line. ", "Last line. ", "Seventh line. "][:count]
        raw = "".join(parts)
        spans, start = [], 0
        for part in parts:
            end = start + len(part.encode())
            spans.append((start, end, "M" if connection else "R", lang.TaggedSpan(start, end, "en", "Latn", .99)))
            start = end
        with patch.object(capture, "spans_for", return_value=spans):
            return (self.own(raw, conn=connection) if connection else self.direct(raw)), raw[6:]

    def remove(self, target, *, request=None, connection=None):
        wire = self.send(connection or self.connection("cli"), "redact", event_revision=target,
                         request_id=request or new_id(), remove_spans=[{"byte_start": 0, "byte_end": 6}])
        return self.envelope(wire)

    def count(self, revision, relation="span"):
        return self.sql(f"SELECT count(*) FROM canonical.{relation} WHERE revision_id=%s", (revision,))[0][0]

    def status(self, revision, at=None):
        with reads.read_snapshot(self.core_dsn) as conn:
            return opening.state(conn, self.tenant, revision, at)

    def run_batch(self, revision):
        with self.inst.committer.key_cache.attempt():
            return opening.step(self.inst, revision)

    def finish(self, revision):
        for _ in range(9):
            if self.status(revision) == {"state": "open"}:
                return
            self.run_batch(revision)
        self.fail(self.status(revision))

    def test_W93a_T112_first_commit_boundary(self):
        for count in (3, 4):
            with self.subTest(count=count):
                original, _ = self.source(count)
                request = new_id()
                result = self.remove(original, request=request)["result"]
                revision = result["revision_id"]
                self.assertEqual(self.count(revision), count if count == 3 else 0)
                self.assertEqual(self.count(revision, "opening"), int(count > 3))
                if count > 3:
                    self.assertEqual(self.sql(
                        "SELECT o.commit_position=e.commit_position FROM canonical.opening o"
                        " JOIN canonical.event e USING (tenant_id, revision_id) WHERE o.revision_id=%s",
                        (revision,)), [(True,)])
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                          (original,)), [(1,)])
                self.assertEqual(self.sql("SELECT deletion_id FROM canonical.deletion WHERE deletion_id=%s",
                                          (result["control_id"],)), [(result["control_id"],)])
                self.assertEqual("opening" in result, count > 3)
                entries = [e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "redaction"
                           and e.body["replayable_state"]["target"] == original]
                self.assertEqual(len(entries), 1)
                self.assertNotIn("span_plan", entries[0]["replayable_state"])

    def test_W93b_receipt_names_replacement_and_retry_reads_current_state(self):
        original, _ = self.source()
        request = new_id()
        envelope = self.remove(original, request=request)
        self.assertIsNone(envelope["error"], envelope)
        first = envelope["result"]
        revision = first["revision_id"]
        self.assertEqual(first["opening"]["state"], "waiting")
        self.assertEqual(self.sql("SELECT released_revisions FROM canonical.release WHERE release_id=%s",
                                  (envelope["release_record_ref"],)), [([revision],)])
        self.assertEqual(self.envelope(self.expand(revision=original))["error"]["error"], "not_found_or_unauthorized")
        self.finish(revision)
        retry = self.remove(original, request=request)["result"]
        self.assertEqual(retry["opening"], {"state": "open"})
        self.assertEqual(retry["control_id"], first["control_id"])

    def test_p73_a_waiting_redaction_receipt_needs_current_write_rights(self):
        original, _ = self.source(connection=self.mcp)
        request = new_id()
        acknowledge, waiting = self.inst.delivery.acknowledge, []

        def withdraw(**named):
            if named.get("result") is not None and not waiting:
                revision = named["opening_ref"]
                self.assertEqual(self.status(revision)["state"], "waiting")
                waiting.append(revision)
                self.assertEqual(self.revise(write_own=False)["result"]["outcome"], "committed")
            return acknowledge(**named)

        with patch.object(self.inst.delivery, "acknowledge", side_effect=withdraw):
            answer = self.remove(original, request=request, connection=self.mcp)
        self.assertEqual((answer["status"], answer["error"], answer["result"]),
                         ("refused", {"error": "forbidden"}, None))
        revision, = waiting
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'redact'"
                                  " AND released_revisions @> jsonb_build_array(%s::text)", (revision,)), [(0,)])
        self.assertEqual(self.revise(current=1)["result"]["outcome"], "committed")
        replay = self.remove(original, request=request, connection=self.mcp)["result"]
        self.assertTrue(replay["replayed"])
        self.assertEqual(replay["revision_id"], revision)

    def test_W93b_no_acknowledgement_past_a_held_sender(self):
        original, _ = self.source()
        sender = self.mcp
        held = self.ok(sender, "expand", revision=original)["right_id"]
        self.ok(sender, "begin_send", right_id=held)
        request = new_id()
        try:
            response = self.call(self.connection("cli"), "redact", event_revision=original, request_id=request,
                                 remove_spans=[{"byte_start": 0, "byte_end": 6}])
            self.assertEqual(response.get("error"), "barrier_deadline_failed")
            self.assertEqual(self.envelope(self.expand(revision=original))["error"]["error"],
                             "not_found_or_unauthorized")
        finally:
            self.ok(sender, "end_send", right_id=held)
        self.assertEqual(self.remove(original, request=request)["result"]["opening"]["state"], "waiting")

    def test_W93b_read_withdrawal_before_retry_and_before_release(self):
        writer = self.mcp
        original, _ = self.source(connection=writer)
        request = new_id()
        first = self.remove(original, request=request, connection=writer)
        self.assertEqual(first["result"]["opening"]["state"], "waiting")
        ready, resume = Event(), Event()
        point = "release.after_assemble_before_commit"

        def hit(name):
            if name == point:
                ready.set()
                self.assertTrue(resume.wait(8))

        with ThreadPoolExecutor(max_workers=1) as pool, patch.object(self.inst.delivery.failpoints, "hit", hit):
            answer = pool.submit(self.remove, original, request=request, connection=writer)
            try:
                self.assertTrue(ready.wait(8))
                self.assertEqual(self.revise(read=False)["result"]["outcome"], "committed")
            finally:
                resume.set()
            self.assertNotIn("opening", answer.result(8).get("result") or {})
        retry = self.remove(original, request=request, connection=writer)
        self.assertNotIn("opening", retry.get("result") or {})

    def test_W93b_plan_tracks_a_changed_source_generation(self):
        original, _ = self.source()
        native = self.inst.failpoints.hit

        def changed_source(point):
            if point == "redact.after_stage":
                self.sql("UPDATE canonical.span SET language='fr', analysis_generation=1"
                         " WHERE revision_id=%s AND span_no=0", (original,))
                self.sql("UPDATE canonical.epoch SET evidence_epoch=evidence_epoch+1 WHERE scope_id=%s",
                         (self.ids["scope"],))
            native(point)

        with patch.object(self.inst.failpoints, "hit", changed_source):
            revision = self.remove(original)["result"]["revision_id"]
        self.finish(revision)
        self.assertEqual(self.sql("SELECT language, analysis_generation FROM canonical.span"
                                  " WHERE revision_id=%s AND span_no=0", (revision,)), [("fr", 1)])

    def test_p71r_patched_plan_equals_full_projection(self):
        project = opening.project
        for change in ("tag", "class", "neighbour", "none"):
            with self.subTest(change=change):
                original, retained = self.source()
                neighbour = self.direct("Unrelated note.")
                raw = b"remove" + retained.encode()
                payload, offsets = lifecycle.retain(raw, [(2, 4), (6, 7)])
                full = []

                def staged(point):
                    if point != "redact.after_stage":
                        return
                    if change in ("tag", "class"):
                        field, value = ("language", "fr") if change == "tag" else ("source_class", "A")
                        self.sql(f"UPDATE canonical.span SET {field}=%s, analysis_generation=analysis_generation+1"
                                 " WHERE revision_id=%s AND span_no=0", (value, original))
                    elif change == "neighbour":
                        self.applied("suppress", neighbour, conn=self.connection("cli"))
                    with reads.read_snapshot(self.core_dsn) as conn:
                        full.extend(project(conn, self.tenant, original, payload, offsets)[0])

                with (patch.object(self.inst.failpoints, "hit", staged),
                      patch.object(opening, "project", wraps=project) as planned):
                    reply = self.envelope(self.send(
                        self.connection("cli"), "redact", event_revision=original, request_id=new_id(),
                        remove_spans=[{"byte_start": 2, "byte_end": 4}, {"byte_start": 6, "byte_end": 7}]))
                self.assertIsNone(reply["error"], reply)
                revision = reply["result"]["revision_id"]
                packed, = self.sql("SELECT span_plan FROM canonical.opening WHERE revision_id=%s", (revision,))[0]
                self.assertEqual(opening.unpack(packed), full)
                self.assertEqual(planned.call_count, 1)

    def test_p76_a_lost_plan_is_made_again_and_a_damaged_copy_is_refused(self):
        """§12.5 (Amendment 18): after a crash the first commit makes the plan again, from the spans and the offset map.
        The prepared text is still compared with its digest."""
        handler, committer = self.inst.logged.handlers["redaction"], self.inst.committer
        commit, find, project = committer.commit_bound, ObjectStore.find_staged, opening.project
        for damaged in (False, True):
            with self.subTest(damaged=damaged):
                original, retained = self.source()
                source = self.sql("SELECT span_no, byte_start, byte_end, language FROM canonical.span WHERE revision_id=%s"
                                  " ORDER BY span_no", (original,))

                def lost(*args, **options):
                    handler.prepared_plan = None
                    return commit(*args, **options)

                kept = {}

                def damage(store, run, unit, digest):
                    for path in Path(f"/proc/self/fd/{store._staging}").glob(f"*{unit}*"):
                        kept[path] = path.read_bytes()
                        path.write_bytes(bytes([kept[path][0] ^ 1]) + kept[path][1:])
                    return find(store, run, unit, digest)

                with (patch.object(committer, "commit_bound", lost),
                      patch.object(opening, "project", wraps=project) as planned,
                      patch.object(ObjectStore, "find_staged", damage) if damaged else nullcontext()):
                    reply = self.remove(original, request=(request := new_id()))
                if damaged:
                    self.assertTrue(kept)
                    self.assertEqual(reply["error"]["error"], "payload_unavailable", reply)
                    for path, raw in kept.items():
                        path.write_bytes(raw)
                    with patch.object(committer, "commit_bound", lost):
                        reply = self.remove(original, request=request)
                    self.assertIsNone(reply["error"], reply)
                else:
                    self.assertEqual(planned.call_count, 2)
                self.finish(reply["result"]["revision_id"])
                self.assertEqual(self.sql(
                    "SELECT span_no, byte_start, byte_end, language FROM canonical.span WHERE revision_id=%s ORDER BY span_no",
                    (reply["result"]["revision_id"],)),
                    [(no, max(0, a - 6), b - 6, tag) for no, a, b, tag in source])

    def test_p71r_removal_waits_for_the_opening_holder(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        self.assertTrue(self.run_batch(revision))
        held, resume = Event(), Event()
        native = opening.check

        def check(rows, raw):
            held.set()
            self.assertTrue(resume.wait(8))
            native(rows, raw)

        cli = self.connection("cli")
        with ThreadPoolExecutor(2) as pool, patch.object(opening, "check", check):
            worker = pool.submit(self.run_batch, revision)
            try:
                self.assertTrue(held.wait(8))
                barrier = pool.submit(self.remove, revision, connection=cli)
                until = time.monotonic() + 8
                while self.status(revision)["state"] != "removed" and time.monotonic() < until:
                    time.sleep(0.01)
                self.assertEqual(self.status(revision), {"state": "removed"})
                self.assertTrue(any(reader.scopes == {self.ids["scope"]}
                                    for cut in self.inst.committer.barriers.values() for reader in cut.readers))
                self.assertFalse(barrier.done())
            finally:
                resume.set()
            self.assertFalse(worker.result(8))
            self.assertIsNone(barrier.result(8)["error"])

    def test_p71r_retry_clears_the_disk_reason_in_its_batch(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        with patch.object(self.inst.committer.disk, "require", side_effect=UpmsError("disk_reserve")):
            self.assertFalse(self.run_batch(revision))
        self.assertEqual(self.status(revision)["reason"], "disk_reserve")
        self.assertTrue(self.run_batch(revision))
        self.assertEqual(self.status(revision)["reason"], "queued")
        self.assertEqual(self.count(revision), 3)

    def test_p71r_opening_that_overtakes_a_refusal_is_retryable(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        native = self.inst.delivery.acknowledge

        def acknowledge(**kwargs):
            if kwargs.get("opening_ref") == revision and kwargs.get("error"):
                self.finish(revision)
            return native(**kwargs)

        with patch.object(self.inst.delivery, "acknowledge", acknowledge):
            response = self.call(self.mcp, "expand", revision=revision, detail="full")
        self.assertEqual(response.get("error"), "release_unavailable", response)
        self.assertIsNone(self.envelope(self.expand(revision=revision))["error"])

    def test_p71r_stage_reaches_a_mirror_enabled_after_preparation(self):
        from tempfile import TemporaryDirectory

        original, _ = self.source()
        with TemporaryDirectory() as directory, closing(ObjectStore(directory)) as secondary:
            bound = None

            def failpoint(point):
                nonlocal bound
                if point == "redact.after_stage":
                    bound = secondary

            with (patch.object(mirror, "pending_copy", side_effect=lambda _: bound),
                  patch.object(self.inst.failpoints, "hit", failpoint)):
                result = self.remove(original)
            self.assertIsNone(result["error"], result)
            revision = result["result"]["revision_id"]
            ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (revision,))[0]
            unit, digest, _ = capture.parse_payload_ref(ref)
            self.assertEqual(secondary.get(unit, digest), self.inst.store.get(unit, digest))

    def test_W93c_reads_do_not_serve_partial_spans(self):
        original, expected = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        self.assertEqual(self.count(revision), 3)
        self.assertEqual(self.count(revision, "open_span"), 0)
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertFalse(lexical.spans(conn, self.tenant, self.ids["scope"], 1, 2**63-1, revision=revision))
        answer = self.send(self.mcp, "expand", revision=revision, detail="full")
        self.assertNotIn(expected, json.dumps(answer))
        envelope = self.envelope(answer)
        self.assertEqual(envelope["error"]["reason"], "opening")
        self.assertEqual(envelope["error"]["opening"]["state"], "waiting")
        self.assertEqual(self.sql("SELECT released_revisions FROM canonical.release WHERE release_id=%s",
                                  (envelope["release_record_ref"],)), [([revision],)])
        full = self.revisions(revision, detail="full")
        self.assertEqual(full[-1]["opening"]["state"], "waiting")
        self.assertNotIn(expected, json.dumps(full))

    def test_W93c_openings_are_unevaluated_and_hidden_records_do_not_count(self):
        original, _ = self.source()
        replacement = self.remove(original)["result"]["revision_id"]
        owner = authz.Caller(self.ids["owner"])
        excluded = {r for r, in self.sql("SELECT revision_id FROM canonical.opening WHERE revision_id<>%s",
                                         (replacement,))}
        with reads.read_snapshot(self.core_dsn) as conn:
            count = lambda caller, filters: search.opening_population(
                conn, self.tenant, caller, self.ids["scope"], 2**63-1, filters, lambda: False, excluded)
            self.assertEqual([row[0] for row in count(owner, {})[0]], [replacement])
            self.assertEqual(count(owner, {"languages": ["fr"]}), ([], True))
            self.assertEqual(count(authz.Caller(new_id()), {}), ([], True))
        def run(request, budget=10):
            with reads.read_snapshot(self.core_dsn) as conn:
                return search.execute(conn, self.inst.committer, self.inst.index_jobs, owner, request,
                                      search.compile_request(request, owner), (None, "embedding_model", 0),
                                      budget=budget, excluded=excluded, waiting_coverage=True)

        for term, formula in (("remove", None), ("keep", None), ("absentword", None),
                              ("absentword", "NOT absentword")):
            with self.subTest(term=term, formula=formula):
                outcome = run(search.Request(term, formula=formula))
                self.assertFalse(outcome.complete)
                self.assertEqual(search._total(outcome)["status"], "unknown")
                census = outcome.waiting["opening"]
                self.assertEqual(census["total"], 1)
                self.assertEqual(census["records"], [replacement])
                self.assertGreaterEqual(census["oldest_seconds"], 0)
        filtered = run(search.Request("keep", filters={"languages": ["fr"]}))
        self.assertEqual(filtered.waiting["opening"]["total"], 0)
        stopped = run(search.Request("keep"), budget=0)
        self.assertFalse(stopped.complete)
        self.assertEqual(stopped.waiting["opening"]["status"], "unknown")

    def test_V12_long_replacement_and_barrier_are_atomic(self):
        original, _ = self.source()
        openings_before = self.sql("SELECT count(*) FROM canonical.opening")
        request = new_id()
        self.inst.failpoints = delivery.Failpoints({"commit.mid_canonical_transaction": "fail"})
        envelope = self.remove(original, request=request)
        self.assertEqual(envelope["error"]["reason"], "interrupted")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.opening"), openings_before)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE prior_revision=%s", (original,)), [(0,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                  (original,)), [(0,)])
        self.restart()
        self.mcp = self.session()
        result = self.remove(original, request=request)["result"]
        self.assertEqual(self.count(result["revision_id"], "opening"), 1)
        self.assertEqual(self.count(result["revision_id"]), 0)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                  (original,)), [(1,)])

    def test_W93d_open_position_survives_restart_and_original_rows(self):
        original, expected = self.source(7)
        result = self.remove(original)["result"]
        replacement = result["revision_id"]
        first, saved = self.sql("SELECT commit_position, committed_at FROM canonical.opening WHERE revision_id=%s",
                                (replacement,))[0]
        live_step = self.inst.purge._live_step

        def purge_first(*args):
            self.assertTrue(self.inst.committer.barrier_pending())
            return live_step(*args)

        with patch.object(self.inst.purge, "_live_step", purge_first):
            for _ in range(8):
                if not self.count(original):
                    break
                pending, = self.sql("SELECT deletion_id, state, barrier_ack_at FROM canonical.deletion"
                                    " WHERE deletion_id=%s", (result["control_id"],))
                self.inst.purge._live(*pending)
        self.assertEqual(self.count(original), 0)
        self.assertEqual(self.count(replacement), 0)
        self.restart()
        self.mcp = self.session()
        self.assertTrue(self.run_batch(replacement))
        self.restart()
        self.mcp = self.session()
        self.assertEqual(self.count(replacement), 3)
        self.assertEqual(self.count(replacement, "open_span"), 0)
        batch_cut, = self.sql("SELECT max(commit_position) FROM canonical.span WHERE revision_id=%s",
                              (replacement,))[0]
        self.assertTrue(self.run_batch(replacement))
        self.assertTrue(self.run_batch(replacement))
        self.inst.failpoints = delivery.Failpoints({"opening.before_open": "fail"})
        with self.assertRaises(delivery._Injected):
            self.run_batch(replacement)
        self.assertEqual(self.status(replacement)["state"], "waiting")
        self.restart()
        self.mcp = self.session()
        self.finish(replacement)
        self.assertEqual(self.status(replacement, first)["state"], "waiting")
        positions = self.sql("SELECT DISTINCT commit_position, committed_at FROM canonical.open_span"
                             " WHERE revision_id=%s", (replacement,))
        self.assertEqual(len(positions), 1)
        self.assertGreater(positions[0][0], first)
        self.assertEqual(positions[0][1], saved)
        scope, caller = self.ids["scope"], authz.Caller(self.ids["owner"])
        filters = {"languages": ["en"], "time": {"axis": "commit", "to": saved.isoformat()}}
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertFalse(lexical.spans(conn, self.tenant, scope, 1, batch_cut, revision=replacement))
            self.assertEqual([ref for ref, *_ in search.opening_population(
                conn, self.tenant, caller, scope, first, filters, lambda: False)[0] if ref == replacement],
                [replacement])
            spans = lexical.spans(conn, self.tenant, scope, 1, positions[0][0], revision=replacement, confidence=True)
            self.assertEqual(len(search._filter_spans(conn, self.tenant, spans, filters)), 7)
        self.assertIn(expected, self.expand(revision=replacement, detail="full")["content"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.outbox WHERE event_kind='replacement_opened'"
                                  " AND refs @> jsonb_build_array(%s::text)", (replacement,)), [(1,)])

    def test_W93d_waiting_barrier_gets_the_next_commit(self):
        original, _ = self.source()
        replacement = self.remove(original)["result"]["revision_id"]
        with self.inst.committer.barrier_request():
            self.assertFalse(self.run_batch(replacement))
        self.assertEqual(self.count(replacement), 0)
        self.assertTrue(self.run_batch(replacement))

    def test_W93d_alternates_while_both_commit_queues_have_work(self):
        turns = opening.Turns()
        admitted, queued = [], Event()
        wait_for = turns.changed.wait_for

        def wait(predicate):
            if turns.pending == {"capture": 2, "opening": 2}:
                queued.set()
            return wait_for(predicate, timeout=8)

        def enter(kind):
            with turns(kind):
                admitted.append(kind)

        with ThreadPoolExecutor(4) as pool, patch.object(turns.changed, "wait_for", wait):
            with turns("opening"):
                admitted.append("opening")
                futures = [pool.submit(enter, kind) for kind in ("opening", "opening", "capture", "capture")]
                self.assertTrue(queued.wait(8))
            for future in futures:
                future.result(8)
        self.assertEqual(admitted, ["opening", "capture", "opening", "capture", "opening"])

    def test_W93d_wrong_origin_and_boundary_aligned_shift_refused_before_log(self):
        mapped = opening._mapped
        for field in (1, 8):
            with self.subTest(field=field):
                original, _ = self.source()
                before = len(self.inst.logged.log.entries())

                def corrupt(*args):
                    row = list(mapped(*args))
                    row[field] = row[field] + 1 if field == 1 else new_id() + ":0"
                    return tuple(row)

                with patch.object(opening, "_mapped", corrupt):
                    outcome = self.remove(original)
                self.assertEqual(outcome["error"]["reason"], "check_failed")
                self.assertEqual(len(self.inst.logged.log.entries()), before)

    def test_W93e_redact_again_and_refuse_language_tag(self):
        original, _ = self.source(7)
        first = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(first))
        refused = self.mutate("correct", first, conn=self.connection("cli"), language_tag={"span": 0, "tag": "fr"})
        self.assertEqual(refused["error"]["reason"], "opening")
        second = self.remove(first)["result"]["revision_id"]
        self.assertFalse(self.run_batch(first))
        self.finish(second)
        self.assertEqual(self.status(second), {"state": "open"})

    def test_W93e_restore_can_prepare_reissuing_a_redaction_of_a_waiting_note(self):
        original, _ = self.source()
        replacement = self.remove(original)["result"]["revision_id"]
        resolution = restore.RestoreResolution()
        resolution.ops = self.inst.logged
        old = {"kind": "redaction", "request_binding": {"principal": self.ids["owner"]},
               "replayable_state": {"target": replacement, "scope_id": self.ids["scope"], "actor_session": None}}
        with patch.object(resolution, "_old", return_value=old), reads.read_snapshot(self.core_dsn) as conn:
            prepared = resolution.prepare(conn, self.ids["owner"], {"position": 1, "choice": "reissue"})
        self.assertEqual(prepared.replayable_state["old_scope"], self.ids["scope"])
        self.assertEqual(self.status(replacement)["state"], "waiting")

    def test_W93e_effective_removal_wins_before_last_commit(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        self.assertTrue(self.run_batch(revision))
        committer = self.inst.committer
        internal = committer.internal
        removed = []

        def before(apply, **options):
            if not removed:
                removed.append(None)
                removed[0] = self.remove(revision)["result"]["revision_id"]
            return internal(apply, **options)

        with patch.object(committer, "internal", before):
            self.assertFalse(self.run_batch(revision))
        self.assertEqual(self.status(revision), {"state": "removed"})
        self.assertIsNone(self.sql("SELECT opened_position FROM canonical.opening WHERE revision_id=%s",
                                   (revision,))[0][0])

    def test_W93e_suppression_correction_and_rendering_while_waiting(self):
        original, _ = self.source(connection=self.mcp)
        revision = self.remove(original, connection=self.mcp)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        refused = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=revision, of_span=0,
                            edits=[{"insert_at": 0, "text": "Context.", "link_ref": revision, "basis": "note"}],
                            declarations=[{"kind": "none"}])
        self.assertEqual(self.envelope(refused)["error"]["reason"], "opening")
        self.applied("suppress", revision)
        self.applied("correct", revision, replacement="A separate correction.")
        self.finish(revision)

    def test_W93f_rebuild_written_rows_and_refuse_a_damaged_plan(self):
        original, _ = self.source(7)
        result = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(result))
        self.sql("UPDATE canonical.span SET language='fr' WHERE revision_id=%s AND span_no=0", (result,))
        self.finish(result)
        self.assertEqual(self.sql("SELECT DISTINCT language FROM canonical.span WHERE revision_id=%s", (result,)),
                         [("en",)])
        original, _ = self.source()
        result = self.remove(original)["result"]["revision_id"]
        self.sql("UPDATE canonical.opening SET span_plan=substring(span_plan FOR 2) WHERE revision_id=%s", (result,))
        self.assertFalse(self.run_batch(result))
        self.assertEqual(self.status(result)["reason"], "check_failed")
        self.assertEqual(self.count(result, "open_span"), 0)

    def test_W93f_final_check_refuses_incomplete_payload_coverage(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        blob, = self.sql("SELECT span_plan FROM canonical.opening WHERE revision_id=%s", (revision,))[0]
        rows = opening.unpack(blob)
        last = list(rows[-1])
        last[2] -= 1
        rows[-1] = last
        self.sql("UPDATE canonical.opening SET span_plan=%s WHERE revision_id=%s", (opening.pack(rows), revision))
        self.assertTrue(self.run_batch(revision))
        self.assertTrue(self.run_batch(revision))
        self.assertFalse(self.run_batch(revision))
        self.assertEqual(self.status(revision)["reason"], "check_failed")

    def test_W93f_missing_and_damaged_payload_wait_for_repair(self):
        for damage in (False, True):
            with self.subTest(damage=damage):
                original, _ = self.source()
                revision = self.remove(original)["result"]["revision_id"]
                self.assertTrue(self.run_batch(revision))
                self.assertTrue(self.run_batch(revision))
                store = self.inst.store
                ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (revision,))[0]
                unit, digest, _ = capture.parse_payload_ref(ref)
                sealed = store.get(unit, digest)
                if damage:
                    Path(store.objects, unit[:2], unit).write_bytes(b"bad")
                else:
                    self.assertTrue(store.remove(unit))
                self.assertFalse(self.run_batch(revision))
                self.assertEqual(self.status(revision)["reason"], "payload")
                self.assertEqual(self.count(revision, "open_span"), 0)
                store.put(unit, digest, sealed, repair=True)
                self.finish(revision)

    def test_p55e_U11_a_check_whose_time_ends_judges_neither_text_nor_key(self):
        """D4 §15 (Amendment 26, part A), §12.5: "Expiry leaves an unfinished item unchecked." The replacement waits on,
        with the one reason of the list that blames nothing, and the next look opens it."""
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        self.assertTrue(self.run_batch(revision))
        down = patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable)
        for name, faults, reason in (("the key", self.late(self.inst.kms, "unwrap"), "unknown"),
                                     ("the text", self.late(opening, "check"), "unknown"),
                                     ("an outage", (down, nullcontext()), "kms"),
                                     ("the commit", self.late(self.inst.committer, "_finish"), "kms")):
            with self.subTest(name), faults[0], faults[1]:
                try:
                    self.assertFalse(self.run_batch(revision))
                except UpmsError as error:
                    self.fail(f"the step ended with {error.to_dict()}")
                self.assertEqual(self.status(revision)["reason"], reason)
                self.assertEqual(self.count(revision, "open_span"), 0)
        self.finish(revision)

    def test_p55e_U2_a_kept_plan_ends_with_the_time_of_its_text(self):
        """D4 §15 (Amendment 15): "Finishing or recording a staging effect renews no input." The plan that the request
        made is used while its time lasts. After it the change makes the plan anew, from the saved text."""
        for waited in (0, 40, 61):
            original, _ = self.source()
            request, hook, made = new_id(), self.inst.logged.log.hook, []
            cache, shift, project = self.inst.committer.key_cache, [0.0], opening.project
            clock = cache.clock

            def pause(point):
                hook(point)
                if point == "log.after_local_append":
                    shift[0] = waited
                    with cache._lock:           # no other key that the change uses is as old as the plan
                        cache._entries.clear()

            finish = self.inst.committer._finish

            def last(txn):
                finish(txn)
                shift[0] = 61 if shift[0] else 0

            with self.subTest(waited=waited), patch.object(self.inst.committer, "_finish", last), patch.object(cache, "clock", lambda: clock() + shift[0]), \
                    patch.object(self.inst.logged.log, "hook", pause), \
                    patch.object(opening, "project", lambda *args: (made.append(shift[0]), project(*args))[1]):
                answer = self.remove(original, request=request)
            self.assertEqual([at for at in made if at], [61] if waited == 61 else [])
            if waited == 40:                    # it was taken in time and ends before the change is accepted
                self.assertEqual(answer["error"], {"error": "payload_unavailable", "reason": "key_deadline",
                                                   "pending": True, "request_id": request})
                answer = self.remove(original, request=request)
            self.assertIsNone(answer["error"], answer)
            revision = answer["result"]["revision_id"]
            self.finish(revision)
            self.assertEqual(self.count(revision), 4)

    def test_W93f_replayed_tag_updates_written_and_unwritten_spans(self):
        original, _ = self.source()
        revision = self.remove(original)["result"]["revision_id"]
        self.assertTrue(self.run_batch(revision))
        handler = self.inst.logged.handlers["correction"]
        for number, language in ((0, "fr"), (3, "de")):
            state = {"target": revision, "scope_id": self.ids["scope"], "mode": "language_tag",
                     "language_tag": {"span": number, "tag": language, "generation": 1}}
            entry = {"replayable_state": state, "request_binding": {"principal": self.ids["owner"]},
                     "allocated_ids": [new_id()]}
            self.inst.committer.internal(lambda txn: handler.apply_decided(txn, entry))
        self.finish(revision)
        self.assertEqual(self.sql("SELECT span_no, language FROM canonical.span WHERE revision_id=%s"
                                  " AND analysis_generation=1 ORDER BY span_no", (revision,)), [(0, "fr"), (3, "de")])


class OpeningPolling(unittest.TestCase):
    def test_p71r_backoff_is_per_note_and_changes_bypass_it(self):
        commit = Mock(contained=set(), barrier_pending=Mock(return_value=False))
        commit.key_cache.attempt.side_effect = nullcontext
        commit.disk.status.return_value = {"state": "disk_reserve"}
        inst = SimpleNamespace(committer=commit)
        lanes, retries = Mock(capture=Mock(side_effect=nullcontext)), {}
        first = (1, "first", "scope", "disk_reserve", "1", 1)
        second = (2, "second", "scope", "queued", "1", 1)
        newest = (3, "newest", "scope", "queued", "1", 1)
        with (patch.object(reads, "read_snapshot", side_effect=lambda _: nullcontext()),
              patch.object(opening, "_pending", return_value=[first, second]) as pending,
              patch.object(opening.time, "monotonic", return_value=0) as now,
              patch.object(opening, "step", return_value=False) as step):
            self.assertEqual(opening.poll(inst, lanes, retries, 0), (1, True))
            self.assertEqual(opening.poll(inst, lanes, retries, 1), (2, True))
            self.assertEqual(opening.poll(inst, lanes, retries, 2), (2, False))
            pending.return_value = [newest, first]
            for delay in (1, 2, 4, 8, 16, 32, 60, 60):
                now.return_value = retries["first"][2]
                self.assertEqual(opening.poll(inst, lanes, retries, 2), (1, True))
                self.assertEqual(retries["first"][2] - now.return_value, delay)
            commit.disk.status.return_value = {"state": "available"}
            self.assertEqual(opening.poll(inst, lanes, retries, 1), (1, True))
            commit.barrier_pending.return_value = True
            pending.return_value = [(*first[:-1], 2)]
            self.assertEqual(opening.poll(inst, lanes, retries, 1), (1, False))
            commit.barrier_pending.return_value = False
            self.assertEqual(opening.poll(inst, lanes, retries, 1), (1, True))
            self.assertEqual(step.call_count, 12)
            self.assertEqual(lanes.capture.call_count, step.call_count)

    def test_rt154_the_daemon_goes_on_opening_and_rests_when_nothing_is_due(self):
        """D4 §12.5: "`upmsd` writes the span rows from the plan". Its thread polls until nothing was tried."""
        stop = Mock(is_set=Mock(side_effect=[False, False, False, True]))
        service = SimpleNamespace(_stop=stop, instance=Mock(), processing=Mock())
        with patch.object(daemon.gateb_entry, "admit", return_value=nullcontext()), \
                patch.object(opening, "poll", side_effect=[(1, True), (2, True), (2, False)]) as poll:
            daemon.Daemon._open_replacements(service)
        self.assertEqual([call.args[3] for call in poll.call_args_list], [0, 1, 2])
        stop.wait.assert_called_once_with(0.5)


class OpeningRestore(RestoreCase):
    def test_W93f_T04_U4_archive_cuts_and_replayed_deletion(self):
        self.enterContext(patch.object(opening, "LIMIT", 3))
        scope = self.ids["scope"]
        raw = b"erase keep. " * 4
        spans = [(n, n+12, "R", lang.TaggedSpan(n, n+12, "en", "Latn", .99)) for n in range(0, len(raw), 12)]
        with patch.object(capture, "spans_for", return_value=spans):
            original = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                              scope=scope, text=raw).result["revision_id"]
        capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                               scope=scope, text=b"Independent fixture record.")
        before = self.archive_cls()
        ops = logged.LoggedOperations(self.committer, self.log,
                                      restore.handlers(self.tenant, committer=self.committer, store=self.store))
        result = ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                         args={"event_revision": original, "remove_spans": [{"byte_start": 0, "byte_end": 6}]})
        self.assertEqual(result.outcome, "committed", result.result)
        ops.handlers["redaction"].finish(result)
        revision = result.result["revision_id"]
        live = SimpleNamespace(committer=self.committer, store=self.store, failpoints=delivery.Failpoints())
        self.assertTrue(opening.step(live, revision))
        path = self.archive_cls()
        self.assertTrue(opening.step(live, revision))
        self.assertTrue(opening.step(live, revision))
        after = self.archive_cls()
        for number, tag in ((0, "fr"), (3, "de")):
            change = ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                             args={"target_revision": revision, "language_tag": {"span": number, "tag": tag}})
            self.assertEqual(change.outcome, "committed", change.result)
        surviving = self.log.local.raw()
        lost = self.restore(before, surviving=surviving, in_place=True)
        gaps, = self.q(lost["core"], "SELECT replacements_not_recovered FROM canonical.restore_record")[0]
        self.assertEqual([gap["ref"] for gap in gaps], [revision])
        self.assertEqual(self.q(lost["core"], "SELECT 1 FROM canonical.opening WHERE revision_id=%s", (revision,)), [])
        out = self.restore(path, surviving=surviving, in_place=True)
        self.assertEqual(self.q(out["core"], "SELECT replacements_not_recovered FROM canonical.restore_record"), [([],)])
        committer, _, _, _ = self.opened(out)
        with closing(ObjectStore(restore.Places(out["data"]).objects)) as store:
            restored = SimpleNamespace(committer=committer, store=store, failpoints=delivery.Failpoints())
            with reads.read_snapshot(out["core"]) as conn:
                self.assertEqual(opening.state(conn, self.tenant, revision)["state"], "waiting")
            committer.contained[scope] = 1
            self.assertFalse(opening.step(restored, revision))
            with reads.read_snapshot(out["core"]) as conn:
                self.assertEqual(opening.state(conn, self.tenant, revision)["reason"], "restore_unresolved")
            del committer.contained[scope]
            self.assertTrue(opening.step(restored, revision))
            self.assertTrue(opening.step(restored, revision))
            with reads.read_snapshot(out["core"]) as conn:
                target = reads.target(conn, authz.Caller(self.owner), self.tenant, revision)
                self.assertEqual(reads._text(committer, store, target), raw[6:])
                self.assertEqual([span[-1] for span in target.spans], ["fr", "en", "en", "de"])

        opened = self.restore(after, surviving=surviving, in_place=True)
        committer, _, _, _ = self.opened(opened)
        with (closing(ObjectStore(restore.Places(opened["data"]).objects)) as store,
              reads.read_snapshot(opened["core"]) as conn):
            target = reads.target(conn, authz.Caller(self.owner), self.tenant, revision)
            self.assertEqual(reads._text(committer, store, target), raw[6:])
            self.assertEqual([span[-1] for span in target.spans], ["fr", "en", "en", "de"])

        preview = deletion.preview(self.committer, authz.Caller(self.owner), scope, new_id(), {"targets": [revision]})
        self.assertFalse(self.committer.open_result(self.committer._connection(), preview.result_id)["preview"]["bulk"])
        barrier = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_barrier",
                          args={"preview_id": preview.result_id, "scope_id": scope})
        self.assertEqual(barrier.outcome, "committed", barrier.result)
        removed = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        committer, _, _, _ = self.opened(removed)
        with closing(ObjectStore(restore.Places(removed["data"]).objects)) as store:
            restored = SimpleNamespace(committer=committer, store=store, failpoints=delivery.Failpoints())
            self.assertFalse(opening.step(restored, revision))
        with reads.read_snapshot(removed["core"]) as conn:
            self.assertEqual(opening.state(conn, self.tenant, revision, expected=True), {"state": "removed"})


@unittest.skipUnless(UNIX, "the required log-copy fixture uses a Unix socket")
class OpeningReplica(ReplicaFixture):
    mirror_enabled = True

    def test_W93b_required_copies_before_and_after_canonical_commit(self):
        self.enterContext(patch.object(opening, "LIMIT", 3))
        self.enable()
        raw = "erase keep. " * 4
        spans = [(n, n + 12, "R", lang.TaggedSpan(n, n + 12, "en", "Latn", .99))
                 for n in range(0, len(raw), 12)]
        for service in ("log", "data"):
            for committed in (False, True):
                with self.subTest(service=service, committed=committed):
                    with patch.object(capture, "spans_for", return_value=spans):
                        captured = self.call("capture_direct", request_id=new_id(), text=raw)
                    original = captured["result"]["result"]["revision_id"]
                    request = new_id()
                    args = {"request_id": request, "event_revision": original,
                            "remove_spans": [{"byte_start": 0, "byte_end": 6}]}
                    head = self.inst.logged.log.head
                    point = "replica.before_decision" if committed else "replica.before_canonical"
                    fired = []

                    def kill_data(name):
                        if name == point and not fired:
                            fired.append(name)
                            self.halt_standby()

                    def fail_log():
                        fired.append("log")
                        if len(fired) == (2 if committed else 1):
                            raise OSError("fixture log reply lost")

                    if service == "log":
                        fault = patch.object(self.service, "after_append", fail_log)
                    else:
                        fault = patch.object(self.inst.replica, "hook", kill_data)
                    with fault:
                        reply = self.call("redact", **args)
                    self.assertTrue(fired, reply)
                    error = reply["error"] if "error" in reply else json.loads(reply["result"]["envelope"])["error"]
                    if service == "log":
                        self.assertEqual(error, {"error": "recovery_log_unavailable", "pending": True,
                                                 "request_id": request})
                    else:
                        self.assertEqual(error, "release_unavailable")
                    self.assertEqual(self.sql(
                        "SELECT count(*) FROM canonical.opening o JOIN canonical.record r USING (revision_id)"
                        " WHERE r.prior_revision=%s", (original,)), [(int(committed),)])
                    with reads.read_snapshot(self.core_dsn) as conn:
                        self.assertEqual(authz.readable(conn, authz.Caller(self.ids["owner"]), original),
                                         not committed)
                    if service == "data":
                        self.resume_standby()
                    self.inst.retry_replica()
                    retry = self.call("redact", **args)
                    envelope = json.loads(retry["result"]["envelope"])
                    self.assertIsNone(envelope["error"], envelope)
                    self.assertEqual(envelope["result"]["opening"]["state"], "waiting")
                    self.call("begin_send", right_id=retry["result"]["right_id"])
                    self.call("end_send", right_id=retry["result"]["right_id"])
                    self.assertEqual(self.inst.logged.log.head, head + 2)
