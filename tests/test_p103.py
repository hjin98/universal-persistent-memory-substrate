"""D-249 W-115 through W-117, through the served operations."""
import json
import os
import tempfile
import time
from contextlib import nullcontext
from dataclasses import replace
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import psycopg

from upms import analyzer, authz, capture, checkpoint, embedding, eq, index, language_worker, overview, restore
from upms import config, credentials, crypto, daemon, lexical, search, similarity, worker
from upms.db import migrate, schema_record
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations

from . import test_coordination, test_increment10b_db, test_p91, test_restore
from .test_daemon import make_config, use_synchronous_disk_sample
from .test_index import LocalIndexer
from .test_session_capture import NONE, fields
from .test_skeleton import SIZER


def legacy_checkpoint_values():
    return {**fields("p109-checkpoint"), **test_p91.EMPTY, "declarations": NONE,
            "objective": "bluefin", "decision_refs": ["zebrafish"]}


def checkpoint_call(case, connection, operation, **args):
    answer = connection.handle({"id": 1, "op": operation, "args": args})
    case.assertIn("result", answer, answer)
    payload = answer["result"]
    case.assertIsNone(json.loads(payload["envelope"])["error"], payload)
    result = payload["result"]
    return json.loads(result) if isinstance(result, str) else result


def check_checkpoint_reads(case, connection, tenant, scope, rev, core, worker_dsn):
    """The served result and the two index-input roles agree on a retained checkpoint."""
    d = connection.daemon
    indexer = LocalIndexer(SimpleNamespace(d=d, secret={"indexer": credentials.read_credential(
        d.instance.places.path("indexer"))}))
    case.assertIsNotNone(worker.Worker(tenant, worker_dsn, d.instance.store, indexer).build(scope, "rebuild"))
    for term, hit in (("bluefin", True), ("zebrafish", False)):
        searched = checkpoint_call(case, connection, "search", query_text=term, consequence_class="recall",
                                   filters={"channels": ["task_checkpoint"]}, routes={"lexical": term})
        case.assertEqual(rev in searched["groups"]["exact"], hit, searched)
    expanded = checkpoint_call(case, connection, "expand", revision=rev, detail="full")
    projected, = expanded["items"]
    case.assertEqual(projected["checkpoint"]["objective"], "bluefin")
    case.assertEqual(projected["checkpoint"]["decision_refs"], ["zebrafish"])
    with psycopg.connect(core) as conn:
        logical, = conn.execute("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (rev,)).fetchone()
    history = checkpoint_call(case, connection, "get_history", logical_id=logical, detail="full")
    tags = {(control["language_tag"]["span"], control["language_tag"]["tag"])
            for control in history["revisions"][0]["controls"]}
    case.assertEqual(tags, {(1, "fr")})
    populations = []
    for dsn in (core, worker_dsn):
        with psycopg.connect(dsn) as conn:
            spans = lexical.spans(conn, tenant, scope, 1, 2**63 - 1, revision=rev)
        case.assertTrue(all(span.checkpoint for span in spans))
        case.assertGreater(len(spans), 1)
        case.assertGreater(spans[1].number, 1)
        case.assertEqual([span.number for span in spans if span.language == "fr"], [spans[1].number])
        populations.append([(span.number, span.start, span.end, span.language) for span in spans])
    case.assertEqual(*populations)
    return populations[0]


def checkpoint_with(case, refs=(), **overrides):
    values = {**fields(), **test_p91.EMPTY, "objective": "bluefin",
              "confirmed_work": [{"text": "treadwell", "evidence_refs": list(refs)}],
              **{name: list(refs) for name in checkpoint.REF_LISTS}, **overrides}
    request = new_id()
    first = case.checkpoint(values, conn=case.owner, declarations=NONE, request_id=request)["result"]
    retry = case.checkpoint(values, conn=case.owner, declarations=NONE, request_id=request)["result"]
    case.assertIsNone(first["spans"])
    case.assertIsNone(retry["spans"])
    case.assertEqual(first["revision_id"], retry["revision_id"])
    return first["revision_id"]


class CheckpointSearch(test_increment10b_db.EmbeddingCase):
    page = test_p91.Reads.page

    def search_checkpoints(self, query, **args):
        return self.page(self.owner, "search", query_text=query, consequence_class="recall",
                         filters={"channels": ["task_checkpoint"]}, **args)

    def test_W115_checkpoint_searches_retained_fields_and_cites_the_projection(self):
        self.put("Seed the published tiers with an earlier event.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        secret = "zebrafish and private sentinel"
        source = self.direct("readable checkpoint reference")
        cp = checkpoint_with(self, [source, secret])
        vector_versions = set()
        vector_inputs = similarity.vector_inputs

        def inspect_inputs(model, raw, revision, spans, channel, version, **options):
            for locator, text, headings in vector_inputs(model, raw, revision, spans, channel, version, **options):
                if revision == cp:
                    if version.number == 1:
                        self.assertIsNone(channel)
                    self.assertNotIn("zebrafish", text)
                    self.assertFalse("treadwell" in text and "bluefin" in text)
                    vector_versions.add(version.number)
                yield locator, text, headings

        for phase in ("delta", "rebuilt"):
            with self.subTest(phase=phase):
                body, text, env = self.search_checkpoints("bluefin")
                item, = [item for item in body["items"] if item["revision_ref"] == cp and "proposal_ref" not in item]
                self.assertEqual(item["excerpt_label"], "orientation")
                self.assertIsNone(item["selected_span"])
                self.assertNotIn("matched_spans", item)
                for route in item["exact_facts"]["route_matches"]:
                    self.assertFalse(route.keys() & {"span", "spans", "chunk", "bytes"})
                self.assertIn("Orientation:", text)
                ref, = self.sql("SELECT released_spans FROM canonical.release WHERE release_id=%s",
                                (env["release_record_ref"],))[0]
                self.assertFalse(ref)
                if phase == "delta":
                    pending = body["coverage"]["processing"]["unprocessed"]
                    self.assertGreater(pending["indexing"]["total"], 0)
                    for kind in ("indexing", "embedding"):
                        self.assertFalse(any(ref == cp for ref, _ in pending[kind]["spans"]))
                    # Even a waiting inventory that names a checkpoint cannot release stored byte coordinates.
                    waiting_stats = search._waiting_stats

                    def names_checkpoint(spans, evaluated_at):
                        count, age, names = waiting_stats(spans, evaluated_at)
                        span = next((s for s in spans if s.revision == cp), None)
                        return count, age, names if span is None else [(span.position, cp, span.number)]

                    with patch.object(search, "_waiting_stats", side_effect=names_checkpoint):
                        injected, _, receipt = self.search_checkpoints("bluefin")
                    self.assertTrue(injected["coverage"]["processing"]["unprocessed"]["indexing"]["spans"])
                    released, = self.sql("SELECT released_spans FROM canonical.release WHERE release_id=%s",
                                         (receipt["release_record_ref"],))[0]
                    self.assertFalse(released)
                for query in ("zebrafish", "treadwell AND bluefin"):
                    body, text, proposal_env = self.search_checkpoints(query, routes={"lexical": query})
                    self.assertNotIn(cp, body["groups"]["exact"])
                    if phase == "rebuilt" and query == "zebrafish":
                        self.assertIsNotNone(body["absence"], body["coverage"])
                        proposals = [item for item in body["items"] if item["revision_ref"] == cp]
                        self.assertTrue(proposals)
                        for proposal in proposals:
                            self.assertIn("proposal_ref", proposal)
                            self.assertIsNone(proposal["selected_span"])
                            self.assertEqual(proposal["excerpt_label"], "orientation")
                            self.assertFalse({"chunk", "spans"} & proposal.keys())
                            self.assertIn(source, proposal["excerpt"])
                        released, = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id=%s",
                                             (proposal_env["release_record_ref"],))[0]
                        self.assertIn(source, released)
                    if body["absence"] is not None:
                        self.assertEqual(body["checkpoint_absence_note"], "Reference lists of checkpoints are not searched.")
                        self.assertIn(body["checkpoint_absence_note"], text)
                formula = "bluefin AND NOT zebrafish"
                body, _, _ = self.search_checkpoints(formula, routes={"lexical": formula})
                self.assertIn(cp, body["groups"]["exact"])
            if phase == "delta":
                for tier in ("E1", "E2"):
                    self.build(tier=tier)
                with patch.object(similarity, "vector_inputs", side_effect=inspect_inputs):
                    for number in (1, 2):
                        self.build(tier="A", embedding_version=number)
        self.assertEqual(vector_versions, {1, 2})
        rule = self.direct("review the measured pressure rule")
        second = checkpoint_with(self, [rule, "BUG-4242"], objective="bluefin BUG-1234")
        self.build(tier="E2")
        for term, expected in (("issue:BUG-4242", False), ("issue:BUG-1234", True)):
            result, _, _ = self.search_checkpoints(term, routes={"structural": [term]})
            self.assertEqual(second in result["groups"]["exact"], expected)
        pending = self.ok(self.mcp, "search", query_text=second, consequence_class="recall")
        self.assertIn(rule, pending["result"])
        self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=rule, tag="embargo")
        with self.assertRaisesRegex(UpmsError, "release_revoked"):
            self.mcp.op_begin_send({"right_id": pending["right_id"]})
        checkpoint_with(self, task_ref="current")
        found, args = [], {"detail": "excerpt", "task_ref": "current"}
        while args:
            ctx, ctx_text, _ = self.page(self.mcp, "get_context", **args)
            self.assertNotIn(rule, json.dumps(ctx) + ctx_text)
            found.extend(item for item in ctx["retrieval"]["items"] if item["revision_ref"] == second)
            args = {**args, "continuation_token": ctx["continuation_token"]} if ctx["continuation_token"] else None
        self.assertTrue(found)
        self.assertTrue(all(item["excerpt_label"] == "orientation" and "selected_span" not in item for item in found))
        for field, table in (("analyzer_version", "E1"), ("extractor_version", "E2"), ("embedding_version", "A")):
            self.sql(f"UPDATE canonical.segment SET {field}=%s WHERE tier=%s", ("obsolete", table))
        with patch.object(index, "decode", side_effect=AssertionError("read a legacy index")) as decoded:
            old, _, _ = self.search_checkpoints("bluefin")
        decoded.assert_not_called()
        self.assertNotEqual(old["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertEqual(old["projection_versions"]["analyzer"], analyzer.VERSION)
        self.assertEqual(old["projection_versions"]["extractor"], eq.VERSION)
        self.assertEqual(old["projection_versions"]["embedding"], embedding.SERVED.identity)


class Amendment7(test_p91.Reads):
    decision = test_coordination.DecisionIntegrity.decision
    record_decision = test_coordination.DecisionIntegrity.record_decision

    def test_p109_native_checkpoint_reads(self):
        values = legacy_checkpoint_values()
        del values["declarations"]
        revision = checkpoint_with(self, **values)
        self.applied("correct", revision, conn=self.owner, language_tag={"span": 1, "tag": "fr"})
        check_checkpoint_reads(self, self.owner, self.tenant, self.scope, revision, self.core_dsn, self.worker_dsn)

    def test_W115_checkpoint_part_after_capture_and_correction(self):
        values = {**fields(), **test_p91.EMPTY, "objective": "first objective",
                  "confirmed_work": [{"text": "first result", "evidence_refs": ["withheld"]}],
                  "decision_refs": ["withheld"]}
        original = checkpoint_with(self, **values)
        replacement = self.applied("correct", original, conn=self.owner,
                                   replacement={**values, "objective": "revised objective"})["revision_id"]
        for revision in (original, replacement):
            with self.subTest(revision=revision):
                rows = self.sql("SELECT checkpoint_part, notation FROM canonical.span"
                                " WHERE revision_id=%s ORDER BY span_no", (revision,))
                self.assertEqual({part for part, _ in rows}, {"retained", "reference_list"})
                self.assertEqual(rows.count(("reference_list", None)), 4)
                self.assertTrue(all(notation is None for _, notation in rows))
                self.assertEqual(rows[0], ("retained", None))
                self.assertEqual(rows[-1], ("retained", None))
        plain = self.direct("ordinary note")
        self.assertEqual(self.sql("SELECT DISTINCT checkpoint_part, notation FROM canonical.span"
                                  " WHERE revision_id=%s", (plain,)), [(None, None)])

    def test_RP103_01_reissue_uses_the_original_retrieval_ordinal(self):
        revision = checkpoint_with(self)
        self.applied("correct", revision, conn=self.owner, language_tag={"span": 1, "tag": "fr"})
        sql = ("SELECT span_no, analysis_generation FROM canonical.span"
               " WHERE revision_id=%s AND language='fr' ORDER BY span_no")
        first, = self.sql(sql, (revision,))
        self.assertNotEqual(first[0], 1)  # The fixture must cross an omitted reference member.
        log = self.inst.logged.log
        entries = (log.entry(position).body for position in range(log.head, 0, -1))
        old = next(entry for entry in entries if entry.get("replayable_state", {}).get("mode") == "language_tag")
        result = restore._reissue(self.inst.logged, old, new_id())
        self.assertEqual(result.result.get("status"), "applied")
        self.assertEqual(self.sql(sql, (revision,)), [(first[0], first[1] + 1)])

    def test_RP103_03_checkpoint_uses_one_language_process(self):
        work = [{"text": f"step {index} finished in the workshop", "evidence_refs": ["private sentinel"]}
                for index in range(30)]
        real = language_worker._call

        def inspect(given, *args, **kwargs):
            raw = given()
            self.assertNotIn(b"private sentinel", raw)
            return real(lambda: raw, *args, **kwargs)

        with (
            patch.object(language_worker, "_call", side_effect=inspect),
            patch.object(language_worker.subprocess, "Popen", wraps=language_worker.subprocess.Popen) as spawn,
        ):
            checkpoint_with(self, confirmed_work=work)
        children = [call for call in spawn.call_args_list if "upms.language_worker" in call.args[0]]
        self.assertEqual(len(children), 1)

    def test_RP103_05_projects_checkpoint_references_with_one_batch(self):
        refs = [self.direct("restricted evidence") for _ in range(3)]
        for ref in refs:
            self.hide(ref)
        revision = checkpoint_with(self, refs * 12)
        with patch.object(authz, "readable_revisions", wraps=authz.readable_revisions) as batch:
            body, _, _ = self.page(self.mcp, "expand", revision=revision, detail="full")
        self.assertEqual(body["items"][0]["checkpoint"]["decision_refs"], [])
        checked = [set(call.args[2]) for call in batch.call_args_list if set(call.args[2]).intersection(refs)]
        self.assertEqual(checked, [set(refs)])

    def test_RP103_07_hidden_and_absent_references_keep_the_context_line(self):
        hidden = [self.direct("restricted evidence") for _ in range(3)]
        for ref in hidden:
            self.hide(ref)
        cost = 0
        deleted_link = authz.deleted_link

        def scalar_lookup(conn, caller, ref, **kwargs):
            nonlocal cost
            if ref in hidden:
                cost += 0.1
            return deleted_link(conn, caller, ref, **kwargs)

        clock = SimpleNamespace(monotonic=lambda: time.monotonic() + cost)
        for refs in ([new_id() for _ in range(120)], hidden * 40):
            task = new_id()
            revision = checkpoint_with(self, task_ref=task, decision_refs=refs)
            self.inst.projection.drain_ready(1024)
            with patch.object(overview, "time", clock), patch.object(authz, "deleted_link", scalar_lookup):
                body, _, _ = self.page(self.session(), "get_context", task_ref=task, detail="excerpt")
            lines = [line for line in body["lines"] if line.get("revision_id") == revision]
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0]["checkpoint"]["decision_refs"], [])

    def test_W115_reference_variants_leave_the_same_retrieval_spans_and_read_geometry(self):
        hidden, deleted, absent = self.direct("hidden reference"), self.direct("deleted reference"), new_id()
        for ref in (hidden, deleted):
            self.hide(ref)
        task = new_id()
        revisions = [checkpoint_with(self, refs, task_ref=task) for refs in ([], [hidden, hidden], [absent], [deleted])]
        token, _, _ = self.preview([deleted], self.owner)
        self.assertIsNone(self.envelope(self.confirm(token, self.owner))["error"])
        deletion_id, = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s", (deleted,))[0]
        self.finish_purge(deletion_id)
        prior = None
        for revision in revisions:
            expanded, _, _ = self.page(self.mcp, "expand", revision=revision, detail="full",
                                       chunk=999, span=999, neighbors=0)
            retrieval = [s for s in self.snap().spans if s.revision == revision]
            self.assertTrue(retrieval)
            geometry = [(s.end - s.start, s.language, s.script, s.confidence) for s in retrieval][:-1]
            shown = dict(expanded["items"][0]["checkpoint"])
            shown.pop("task_ref")
            evidence, _, _ = self.page(self.mcp, "get_evidence", item=revision)
            evidence_rows = [{k: v for k, v in row.items() if k != "revision_ref"} for row in evidence["evidence"]]
            at, = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id=%s", (revision,))[0]
            window = {"axis": "commit", "from": at.isoformat(), "to": at.isoformat()}
            filters = {"channels": ["task_checkpoint"], "time": window}
            search, _, _ = self.page(self.mcp, "search", query_text=revision, filters=filters)
            languages = search["coverage"]["processing"]
            discover, _, _ = self.page(self.mcp, "discover", filters=filters)
            history, _, _ = self.page(self.mcp, "get_history", logical_id=self.logical(revision), detail="full")
            preview, _, _ = self.page(self.owner, "delete_preview", targets=[revision], request_id=new_id())
            counts = (languages["confidence_range"], languages["und_share"],
                      search["coverage"]["execution"]["population"], discover["unknown_structure"])
            item, = search["items"]
            preview_item, = preview["items"]
            self.assertNotIn("spans", preview_item)
            public = json.dumps([geometry, shown, evidence_rows, counts, item["excerpt"],
                                 history["revisions"][0]["text"]], sort_keys=True)
            if prior is not None:
                self.assertEqual(public, prior)
            prior = public
            self.assertEqual(self.mutate("correct", revision, conn=self.owner, request_id=new_id(),
                                         language_tag={"span": len(retrieval), "tag": "fr"})["error"],
                             {"error": "capture_rejected", "reason": "language_span"})
        self.applied("correct", revisions[-1], conn=self.owner, language_tag={"span": 1, "tag": "fr"})
        history, _, _ = self.page(self.owner, "get_history", logical_id=self.logical(revisions[-1]), detail="full")
        correction, = history["revisions"][0]["controls"]
        self.assertEqual((correction["language_tag"]["span"], correction["language_tag"]["tag"]), (1, "fr"))

    def test_W116_authority_is_rechecked_in_data_text_release_and_at_send(self):
        kept, hidden, deleted, absent = self.direct("rule kept"), self.direct("rule hidden"), self.direct("rule gone"), new_id()

        def decide(rule):
            return self.record_decision(self.decision(authority_basis_ref=rule))["result"]["revision_id"]

        decisions = [decide(ref) for ref in (kept, hidden, deleted, absent, new_id(), new_id())]
        self.hide(hidden)
        self.gone(deleted)
        legacy, outside = "external charter", new_id()
        self.sql("UPDATE canonical.coordination SET authority_basis_ref=%s WHERE revision_id=%s", (legacy, decisions[-1]))
        self.sql("UPDATE canonical.coordination SET authority_basis_ref=%s WHERE revision_id=%s", (outside, decisions[-2]))
        self.inst.projection.drain_ready(1024)
        revision = decisions[0]
        sent, text, env = self.page(self.mcp, "expand", revision=revision, detail="index")
        self.assertEqual(sent["lines"][0]["decision"]["authority_basis_ref"], kept)
        self.assertIn(kept, text)
        full, _, _ = self.page(self.mcp, "expand", revision=revision, detail="full")
        self.assertIn(f'under {kept} for "schedule the change", effective ',
                      full["lines"][0]["decision"]["display"])
        released, = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id=%s",
                             (env["release_record_ref"],))[0]
        self.assertIn(kept, released)
        pending = self.ok(self.mcp, "expand", revision=revision, detail="index")
        self.assertIn(kept, pending["result"])
        self.hide(kept)
        with self.assertRaisesRegex(UpmsError, "release_revoked"):
            self.mcp.op_begin_send({"right_id": pending["right_id"]})
        for revision in decisions:
            for op, args, group in (
                    ("expand", {"revision": revision, "detail": "index"}, "lines"),
                    ("get_history", {"logical_id": self.logical(revision), "detail": "full"}, "revisions")):
                body, text, _ = self.page(self.mcp, op, **args)
                self.assertEqual(body[group][0]["decision"]["authority_basis_ref"], "authority basis unavailable")
                self.assertIn("authority basis unavailable", text)
                if op == "get_history":
                    self.assertIn('under authority basis unavailable for "schedule the change", effective ',
                                  body[group][0]["decision"]["display"])
                for ref in (kept, hidden, deleted, absent, outside, legacy):
                    self.assertNotIn(ref, json.dumps(body) + text)

    def test_W117_every_decision_evidence_gives_the_same_basis_direction(self):
        kept, hidden = self.direct("basis kept"), self.direct("basis hidden")
        revisions = [self.record_decision(self.decision(basis))["result"]["revision_id"]
                     for basis in ([], [kept], [hidden])]
        self.hide(hidden)
        direction = "not listed here; upms_expand with detail excerpt or full lists those you may read"
        for revision, expected in zip(revisions, ([], [kept], []), strict=True):
            body, text, _ = self.page(self.mcp, "get_evidence", item=revision)
            self.assertEqual(body.get("basis_records"), direction)
            self.assertIn(direction, text)
            expanded, _, _ = self.page(self.mcp, "expand", revision=revision, detail="excerpt")
            self.assertEqual(expanded["lines"][0]["decision"].get("basis_records", []), expected)
            self.assertNotIn(hidden, json.dumps(expanded))


class CheckpointPartRestore(test_restore.RestoreCase):
    def test_p109_schema_50_archive_migrates_then_replays_the_old_ordinal(self):
        scope = self.ids["scope"]
        values = legacy_checkpoint_values()
        saved = capture.save_checkpoint(self.committer, self.store, principal=self.owner, session_id=None,
                                        request_id=new_id(), scope=scope, arguments=values)
        revision = saved.result["revision_id"]
        span_query = ("SELECT span_no, byte_start, byte_end, checkpoint_part, notation FROM canonical.open_span"
                      " WHERE revision_id=%s ORDER BY span_no")
        expected = self.q(self.core_dsn, span_query, (revision,))
        retained = [number for number, _, _, part, _ in expected if part == "retained"]
        passage = retained[1]
        self.assertNotEqual(passage, 1)
        (math,), = self.q(self.core_dsn, "SELECT revision_id FROM canonical.event"
                         " WHERE channel <> 'task_checkpoint' ORDER BY revision_id LIMIT 1")
        # older_archive copies common table columns. Carry the outbox sequence too for replay.
        (outbox, called), = self.q(self.super_dsn, "SELECT last_value, is_called FROM canonical.outbox_outbox_position_seq")
        validated, older = self.older_archive(50,
            "UPDATE canonical.span SET notation=CASE WHEN span_no=ANY(%(retained)s)"
            " THEN 'checkpoint_retrieval_v1' ELSE 'checkpoint_reference_list_v1' END"
            " WHERE revision_id=%(revision)s",
            "UPDATE canonical.span SET notation='latex' WHERE revision_id=%(math)s",
            "SELECT setval('canonical.outbox_outbox_position_seq', %(outbox)s, %(called)s)",
            params={"revision": revision, "retained": retained, "math": math, "outbox": outbox, "called": called})
        raw = "SELECT span_no, notation FROM canonical.span WHERE revision_id=%s ORDER BY span_no"
        old_marks = self.q(older, raw, (revision,))

        correction = LoggedOperations(self.committer, self.log,
                                      restore.handlers(self.tenant, committer=self.committer, store=self.store))
        result = correction.run(principal=self.owner, request_id=new_id(), operation="correction",
                                args={"target_revision": revision, "language_tag": {"span": 1, "tag": "fr"}})
        self.assertEqual(result.outcome, "committed")
        entries = (self.log.entry(position).body for position in range(self.log.head, 0, -1))
        entry = next(e["replayable_state"] for e in entries if e["kind"] == "correction")
        self.assertEqual(entry["named_span"], 1)
        self.assertEqual(entry["language_tag"]["span"], passage)
        self.assertNotIn("checkpoint_part", json.dumps(entry))
        with patch.object(self, "validated", return_value=validated):
            out = self.restore(None, surviving=self.local_log.raw(), in_place=True)

        self.assertEqual(out["proof"], "proven")
        self.assertEqual(self.q(out["core"], span_query, (revision,)), expected)
        self.assertEqual(self.q(out["core"], raw, (revision,)), old_marks)
        self.assertEqual(self.q(out["core"], "SELECT DISTINCT notation, checkpoint_part FROM canonical.open_span"
                                " WHERE revision_id=%s", (math,)), [("latex", None)])
        self.assertEqual(self.q(out["core"], "SELECT span_no FROM canonical.span WHERE revision_id=%s AND language='fr'",
                                (revision,)), [(passage,)])
        with psycopg.connect(out["admin"]) as conn:
            migrate.require_current(conn)
            self.assertEqual(schema_record.describe(conn), schema_record.recorded(conn))
        places = out["places"]
        runtime = tempfile.TemporaryDirectory()
        self.addCleanup(runtime.cleanup)
        cfg = replace(make_config(runtime.name, self.tenant), data_dir=out["data"],
                      owner_dir=places.owner_dir, service_dir=places.service_dir, allocation_bytes=4 << 30)
        kms = crypto.LocalKeyStore(restore.Places(out["data"]).keys, create=False)
        inst = daemon.Instance(cfg, core_conninfo=out["core"], kms=kms, sizer=SIZER)
        self.addCleanup(inst.close)
        use_synchronous_disk_sample(inst)
        inst.start()
        config.apply(inst.committer, cfg, owner=self.owner, transmitter=self.ids["services"]["cli"], request_id=new_id())
        d = daemon.Daemon(inst)
        d.recheck_configuration()
        owner = daemon.Connection(d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
        owner.hello({"op": "hello", "owner_credential": credentials.read_credential(places.path("owner")).hex(),
                     "transmitter_credential": credentials.read_credential(places.path("cli")).hex()})
        worker = psycopg.conninfo.make_conninfo(out["core"], user="upms_worker")
        checkpoint_call(self, owner, "correct", target_revision=revision, request_id=new_id(),
                        language_tag={"span": 1, "tag": "fr"})
        check_checkpoint_reads(self, owner, self.tenant, scope, revision, out["core"], worker)

    def test_p109_worker_and_core_exclude_unmarked_checkpoint_spans(self):
        values = {**fields(), **test_p91.EMPTY, "declarations": NONE}
        scope = self.ids["scope"]
        saved = capture.save_checkpoint(self.committer, self.store, principal=self.owner, session_id=None,
                                        request_id=new_id(), scope=scope, arguments=values)
        revision = saved.result["revision_id"]
        self.q(self.super_dsn, "UPDATE canonical.span SET checkpoint_part=NULL WHERE revision_id=%s AND span_no=0"
               " RETURNING span_no", (revision,))
        expected = self.q(self.super_dsn, "SELECT span_no FROM canonical.span WHERE revision_id=%s"
                          " AND checkpoint_part='retained' ORDER BY span_no", (revision,))
        self.assertTrue(expected)
        for dsn in (self.core_dsn, self.worker_dsn):
            with psycopg.connect(dsn) as conn:
                rows = lexical.spans(conn, self.tenant, scope, 1, 2**63 - 1, revision=revision)
                self.assertEqual([(span.number,) for span in rows], expected)


class CheckpointRestore(test_restore.RestoreCase):
    def test_RP103_01_restored_pending_correction_reissues_the_same_passage(self):
        scope = self.ids["scope"]
        values = {**fields(), **test_p91.EMPTY, "declarations": NONE}
        saved = capture.save_checkpoint(self.committer, self.store, principal=self.owner, session_id=None,
                                        request_id=new_id(), scope=scope, arguments=values)
        revision = saved.result["revision_id"]
        passage, = self.q(self.core_dsn, "SELECT span_no FROM canonical.open_span WHERE revision_id=%s AND checkpoint_part=%s"
                         " ORDER BY span_no OFFSET 1 LIMIT 1", (revision, checkpoint.RETAINED))
        self.assertNotEqual(passage[0], 1)
        path = self.archive_cls()
        correction = LoggedOperations(self.committer, self.log,
                                      restore.handlers(self.tenant, committer=self.committer, store=self.store))
        with (patch.object(self.committer, "commit_bound", side_effect=test_restore.Crash("before_commit")),
              self.assertRaises(test_restore.Crash)):
            correction.run(principal=self.owner, request_id=new_id(), operation="correction",
                           args={"target_revision": revision, "language_tag": {"span": 1, "tag": "fr"}})
        position = self.log.head
        out = self.restore(path, surviving=self.local_log.raw(), in_place=True)
        self.assertIn(position, out["unresolved_entries"])
        _, _, _, ops = self.opened(out)
        result = restore.resolve(ops, **self.entry(out), position=position, choice="reissue")
        self.assertEqual(result["reissue"].result.get("status"), "applied")
        self.assertEqual(self.q(out["core"], "SELECT span_no FROM canonical.span WHERE revision_id=%s AND language='fr'",
                                (revision,)), [passage])


class ExcerptBudget(TestCase):
    def test_RP103_05_drops_orientation_after_its_budget(self):
        clock = [0.0]
        hit = SimpleNamespace(revision="checkpoint")
        meta = {hit.revision: {"channel": "task_checkpoint"}}
        jobs = SimpleNamespace(committer=None, store=None)
        sizer = SimpleNamespace(count=len)

        def projection(*args, check):
            clock[0] = 2.0
            check()
            return 1, {"objective": "budget witness"}, ["support"]

        with (
            patch.object(search, "accounting_clock", side_effect=lambda: clock[0]),
            patch.object(search, "_metadata_window", return_value=nullcontext()),
            patch.object(checkpoint, "project", side_effect=projection),
        ):
            texts, _ = search._page_texts(None, jobs, None, [hit], [], sizer, meta=meta, deadline=1.0)
        self.assertIsNone(texts[hit.revision])
        self.assertEqual(meta[hit.revision]["checkpoint_excerpt_omitted"], "work_budget")
        self.assertNotIn("checkpoint_sources", meta[hit.revision])
