"""SSDP 7.2.1 Slice 1a-core 16c-6b real-owner branches."""
from dataclasses import replace
import os
from random import Random
from threading import Event
from unittest import skipUnless
from unittest.mock import patch

import psycopg
from psycopg.types.json import Jsonb

from upms import (authz, capture, config, crypto, deferred_language, embedding, index, lang, language_worker, lexical, lifecycle,
                  reads, restore, sessions)
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, IndexJobs
from upms.objectstore import ObjectStore
from upms.resources import Processing

from . import test_contained_restore_db
from .base import offline_for_upgrade
from .test_backup import PG_BIN
from .test_increment11a_db import SearchCase
from .test_restore import RestoreCase


class Correction(SearchCase):
    def correct_tag(self, revision, tag, *, span=0, request=None):
        result = self.mutate("correct", revision, conn=self.owner, request_id=request or new_id(),
                             language_tag={"span": span, "tag": tag})
        self.assertIsNone(result["error"])
        return result["result"]

    def test_ML1_Q4_5_language_history_reanalysis_and_citation(self):
        text = "配置缓存"
        revision = self.put(text + " other", [(text, "en", "Hans"), (" other", "en", "Latn")])
        self.build()
        prior = self.snap()
        rendered = self.applied_rendering(revision, conn=self.mcp)
        request = new_id()
        first = self.correct_tag(revision, "zh-Hans", request=request)
        self.assertTrue(self.correct_tag(revision, "zh-Hans", request=request)["replayed"])
        malformed = self.mutate("correct", revision, conn=self.owner, language_tag={"span": True, "tag": "?"})
        self.assertIsNotNone(malformed["error"])
        malformed = self.mutate("correct", revision, conn=self.owner, language_tag={"span": 200, "tag": "en"})
        self.assertIsNotNone(malformed["error"])
        malformed = self.mutate("correct", revision, conn=self.owner, retraction=True,
                                language_tag={"span": 0, "tag": "en"})
        self.assertIsNotNone(malformed["error"])

        latest = self.snap()
        changed = {span.ref: span for span in latest.spans}[(revision, 0)]
        self.assertEqual((changed.language, changed.generation, changed.confidence), ("zh-Hans", 1, None))
        self.assertIn((revision, 0), {span.ref for span in index.coverage(latest.spans, latest.segments)[1]})
        self.assertNotIn((revision, 1), {span.ref for span in index.coverage(latest.spans, latest.segments)[1]})
        self.assertEqual({span.ref: span for span in prior.spans}[(revision, 0)].language, "en")
        self.assertIn((rendered, 0), {span.ref for span in latest.spans})
        filtered = self.snap({(revision, 0), (revision, 1)})
        stats = filtered.term_statistics({"配置", "other"}, "original", {(revision, 0), (revision, 1)},
                                         index_key=self.jobs.index_key, read=self.jobs.read, clock=self.jobs.clock)
        self.assertEqual((stats.documents, stats.df), (2, {"配置": 1, "other": 1}))

        def matches(language):
            envelope, result, _ = self.search(query_text="配置", filters={"languages": [language]})
            self.assertIsNone(envelope["error"])
            return result["groups"]["exact"]

        self.assertIn(revision, matches("zh-Hans"))
        self.assertNotIn(revision, matches("en"))
        self.build(APPEND)
        self.assertIn(revision, matches("zh-Hans"))
        self.correct_tag(revision, "und")
        self.assertNotIn(revision, matches("zh-Hans"))
        self.correct_tag(revision, "zh-Hans")
        self.assertIn(revision, matches("zh-Hans"))
        self.assertEqual(self.jobs.read(latest.conn, changed)[changed.start:changed.end], text.encode())
        history = self.revisions(revision, conn=self.owner)[0]
        controls = [item["language_tag"] for item in history["controls"] if item["mode"] == "language_tag"]
        self.assertEqual([(item["tag"], item["generation"]) for item in controls],
                         [("zh-Hans", 1), ("und", 2), ("zh-Hans", 3)])
        self.assertEqual(controls[0]["detected"], {"tag": "en", "script": "Hans", "confidence": "0.900"})
        self.assertEqual(first["control_id"], history["controls"][0]["control_id"])
        self.assertEqual(controls[0]["source"], self.ids["owner"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE prior_revision=%s", (revision,)), [(0,)])

    def test_L6_bare_zh_correction_resolves_simplified_script_from_original(self):
        text = "配置缓存"
        revision = self.put(text, [(text, "und", "Zyyy")])
        self.build()
        self.correct_tag(revision, "zh")
        with reads.read_snapshot(self.core_dsn) as conn:
            snapshot = index.Snapshot(conn, self.tenant, self.scope, {(revision, 0)})
            span, = snapshot.spans
            self.assertEqual((span.language, span.script, span.generation), ("zh", "Hans", 1))
            self.assertEqual(self.jobs.read(conn, span), text.encode())
        self.build(APPEND)
        _, result, _ = self.search(query_text="配置", filters={"languages": ["zh"]})
        self.assertIn(revision, result["groups"]["exact"])

    def logged(self, revision):
        """The ``language_tag`` of each correction of the note in the recovery log."""
        return [entry.body["replayable_state"]["language_tag"] for entry in self.inst.logged.log.entries()
                if entry.body["kind"] == "correction" and entry.body["replayable_state"]["target"] == revision]

    def recorded(self, revision):
        return self.sql("SELECT language, script, analysis_generation FROM canonical.span WHERE revision_id = %s", (revision,))

    def controls(self, revision):
        return [c["language_tag"] for c in self.revisions(revision, conn=self.owner)[0]["controls"]]

    def test_W58_a_correction_to_bare_zh_chooses_or_keeps_the_script(self):
        """D4 §§12.3, 14.1 with Amendment 13 (D-225)."""
        classify, read = lang.chinese_script, reads._text
        for text, saved, expected in (
                ("部署", "Zyyy", "Hani"), ("网络部署", "Zyyy", "Hans"), ("後續部署", "Zyyy", "Hant"), ("2026", "Zyyy", "Zyyy"),
                ("络續部署", "Zyyy", "Hani"), ("deployment", "Latn", "Latn"), ("deployment 部署", "Latn", "Hani"),
                ("部署", "Hant", "Hant"), ("网络部署", "Hant", "Hant"), ("後續部署", "Hans", "Hans")):
            with self.subTest(text=text, saved=saved):
                revision, request = self.put(text, [(text, "und", saved)]), new_id()
                with patch.object(lang, "chinese_script", side_effect=classify) as classified, \
                        patch.object(reads, "_text", side_effect=read) as opened:
                    first = self.correct_tag(revision, "zh", request=request)
                # The classifier is the one of capture, and only for a text with Han whose script is not told yet.
                self.assertEqual(opened.call_count, int(saved not in ("Hans", "Hant")))
                self.assertEqual(classified.call_count, int(saved not in ("Hans", "Hant") and "部" in text))
                state = {"span": 0, "tag": "zh", "generation": 1, "script": expected}
                again = self.correct_tag(revision, "zh", request=request)
                self.assertTrue(again["replayed"])
                self.assertEqual(again["control_id"], first["control_id"])
                self.assertEqual(self.recorded(revision), [("zh", expected, 1)])
                self.assertEqual(self.logged(revision), [state])
                control, = self.controls(revision)
                self.assertEqual({key: control[key] for key in state}, state)
                self.assertEqual((control["detected"]["tag"], control["detected"]["script"]), ("und", saved))

    def test_W58_admission_comes_before_the_text_is_read(self):
        text = "部署"
        revision, request = self.put(text, [(text, "und", "Zyyy")]), new_id()
        blind = self.session()
        _, source = self.sql("SELECT revision_no, default_session_grant FROM canonical.scope_config"
                             " WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0]
        self.assertEqual(self.ok(self.owner, "set_session_grant", session_id=blind.session_id, request_id=new_id(),
                                 expected_revision=0, grant={**source, "read": False})["outcome"], "committed")
        head = self.inst.logged.log.head

        def refused(conn):
            return self.mutate("correct", revision, conn=conn, request_id=new_id(),
                               language_tag={"span": 0, "tag": "zh"})["error"]

        jobs = "SELECT (SELECT count(*) FROM canonical.processing), (SELECT count(*) FROM canonical.input_manifest)"
        before = self.sql(jobs)
        with patch.object(reads, "_text", side_effect=AssertionError("the text was read before the request was admitted")):
            with patch.dict(self.inst.logged.contained, {self.scope: 1}):       # as after a restore, D4 §14.4
                self.assertEqual(refused(self.owner), {"error": "restore_unresolved", "scope": self.scope})
            restore_id = new_id()
            self.sql("INSERT INTO canonical.restore_record (restore_id, tenant_id, commit_position, committed_at,"
                     " fault_class, log_position_applied, proof, unproven_interval, acknowledged_at)"
                     " VALUES (%s, %s, 0, now(), 'process_failure', 0, 'unproven_acknowledged',"
                     " tstzrange(now() - interval '1 hour', now()), now())", (restore_id, self.tenant))
            self.sql("UPDATE canonical.scope SET containment = %s WHERE scope_id = %s", (restore_id, self.scope))
            self.addCleanup(self.sql, "UPDATE canonical.scope SET containment = NULL WHERE scope_id = %s", (self.scope,))
            self.assertEqual(refused(self.mcp), {"error": "scope_contained", "restore_id": restore_id})
            self.assertEqual(refused(blind)["error"], "not_found_or_unauthorized")
        self.assertEqual((self.recorded(revision), self.inst.logged.log.head), ([("und", "Zyyy", 0)], head))
        with patch.object(lang, "tag", side_effect=AssertionError("the identifier ran in containment")):
            self.correct_tag(revision, "zh", request=request)                   # §14.6: the owner's direct entry
        self.assertEqual(self.recorded(revision), [("zh", "Hani", 1)])
        self.assertEqual(self.sql(jobs), before, "a processor ran or was queued")

    def test_p37r3_an_outage_does_not_decide_the_script_of_a_correction_to_zh(self):
        """D4 §§9.1, 12.3, 15 (F-B29-06): while the text cannot be read for now, the correction is refused and nothing of
        it is kept. Its repeat finds the script. A text that is lost still gets its tag."""
        def rows():
            return [self.sql(f"SELECT count(*) FROM canonical.{table}") for table in ("control", "idempotency")]

        store, kms = self.inst.store, self.inst.kms
        get, unwrap, open_copy = store.get, kms.unwrap, lexical.open_copy
        text = "配置缓存"
        for name, reason in (("kms", "kms"), ("disk", "payload_io"), ("late", "key_deadline"), ("lost", None)):
            with self.subTest(name):
                revision, request = self.put(text, [(text, "und", "Zyyy")]), new_id()
                self.inst.committer.key_cache.drop_subject(revision)

                fired = []

                def got(unit, digest, name=name, revision=revision):
                    if unit == revision and name in ("disk", "lost"):
                        fired.append(name)
                        if name == "disk":
                            raise OSError(5, "input/output error")
                    return get(unit, digest)

                def unwrapped(ref, wrapped, context, name=name, revision=revision):
                    if name == "kms" and context.endswith(revision.encode()):
                        fired.append(name)
                        raise crypto.KmsUnavailable()
                    return unwrap(ref, wrapped, context)

                if name == "lost":
                    self.assertTrue(store.remove(revision))
                before, head = rows(), self.inst.logged.log.head
                def opened(*args, name=name, **options):
                    if name == "late":                      # the key ended twice while the text was opened
                        fired.append(name)
                        raise lexical.LeaseEnded("key_deadline")
                    return open_copy(*args, **options)

                with patch.object(store, "get", got), patch.object(kms, "unwrap", unwrapped), \
                        patch.object(lexical, "open_copy", opened):
                    out = self.mutate("correct", revision, conn=self.owner, request_id=request,
                                      language_tag={"span": 0, "tag": "zh"})
                self.assertIn(name, fired)
                if reason is not None:
                    self.assertEqual(out["error"], {"error": "payload_unavailable", "reason": reason},
                                     "the correction was decided without its text")
                    self.assertEqual((rows(), self.inst.logged.log.head), (before, head))
                    self.assertEqual(self.recorded(revision), [("und", "Zyyy", 0)])
                    self.correct_tag(revision, "zh", request=request)
                script = "Zyyy" if reason is None else "Hans"
                self.assertEqual(self.recorded(revision), [("zh", script, 1)])
                self.assertEqual([(tag["generation"], tag["script"]) for tag in self.logged(revision)], [(1, script)])
                once = rows(), self.inst.logged.log.head
                self.assertTrue(self.correct_tag(revision, "zh", request=request)["replayed"])
                self.assertEqual((rows(), self.inst.logged.log.head), once)
                if name == "lost":                      # the text itself is lost too, not only hidden from the correction
                    with reads.read_snapshot(self.core_dsn) as conn, self.assertRaises(UpmsError) as gone:
                        reads._text(self.inst.committer, store, reads.target(
                            conn, authz.Caller(self.ids["owner"]), self.tenant, revision))
                    self.assertEqual(gone.exception.to_dict(), {"error": "payload_unavailable", "reason": "not_published"})

    def test_Q4_5_stale_E1_E2_merge_and_rebuild_cannot_publish(self):
        for tier, mode in (("E1", APPEND), ("E2", APPEND), ("E1", MERGE), ("E1", REBUILD)):
            with self.subTest(tier=tier, mode=mode):
                self.build(tier=tier)
                revision = self.put("配置缓存 and BUG-123")
                if mode == MERGE:
                    self.build(APPEND, tier=tier)
                frozen = self.snap()
                before = [span for span in frozen.spans if span.ref == (revision, 0)][0]
                self.assertEqual(before.generation, 0)

                def fence(_):
                    self.correct_tag(revision, "zh-Hans")
                    cut = self.snap()
                    segments = index.published(cut.conn, self.tenant, self.scope, tier)
                    self.assertIn((revision, 0), {span.ref for span in index.coverage(cut.spans, segments)[1]})

                with self.assertRaisesRegex(UpmsError, "revision_conflict"):
                    self.build(mode, tier=tier, before_publish=fence)
                current = self.build(APPEND, tier=tier)
                self.assertEqual(current.analysis_generations[revision], {"0": 1})
                cut = self.snap()
                segments = index.published(cut.conn, self.tenant, self.scope, tier)
                assigned, delta = index.coverage(cut.spans, segments)
                self.assertNotIn((revision, 0), {span.ref for span in delta})
                self.assertEqual(sum(s.ref == (revision, 0) for rows in assigned.values() for s in rows), 1)


class Recovery(RestoreCase):
    def record(self, committer, store, text):
        result = capture.capture_direct(committer, store, principal=self.owner, scope=self.ids["scope"],
                                        request_id=new_id(), text=text.encode(),
                                        input_modes=[capture.ClassRun(0, len(text.encode()), "A")])
        self.assertEqual(result.outcome, "committed")
        return result.result["revision_id"]

    def test_Q4_5_archive_replays_logged_tag_corrections(self):
        text = "配置缓存"
        with patch.object(lang, "tag", return_value=[lang.TaggedSpan(0, len(text.encode()), "und", "Zyyy", None)]):
            revision, new, old = (self.record(self.committer, self.store, words) for words in (text, "部署", "部署"))
        old_cut = self.archive_cls()
        ops = restore.LoggedOperations(self.committer, self.log,
                                       restore.handlers(self.tenant, committer=self.committer, store=self.store))
        for tag in ("zh-Hans", "und", "zh"):
            args = {"target_revision": revision, "language_tag": {"span": 0, "tag": tag}}
            result = ops.run(principal=self.owner, request_id=new_id(), operation="correction", args=args)
            self.assertEqual(result.outcome, "committed")
        # An entry from before Amendment 13 has no script. It keeps its own rule: the recorded one stays.
        decide = lifecycle.Barrier.stage
        for target in (new, old):
            def stage(barrier, prepared, target=target):
                decide(barrier, prepared)
                if target == old:
                    del prepared.replayable_state["language_tag"]["script"]

            with patch.object(lifecycle.Barrier, "stage", stage):
                self.assertEqual(ops.run(principal=self.owner, request_id=new_id(), operation="correction", args={
                    "target_revision": target, "language_tag": {"span": 0, "tag": "zh"}}).outcome, "committed")
        corrections = [entry.body["replayable_state"] for entry in self.log.entries()
                       if entry.body["kind"] == "correction" and entry.body["replayable_state"]["target"] == revision]
        self.assertEqual([state["language_tag"]["generation"] for state in corrections], [1, 2, 3])
        self.assertEqual(corrections[-1]["language_tag"]["script"], "Hans")
        with patch.object(lang, "has_han", side_effect=AssertionError("replay classified a text")):
            out = self.restore(old_cut, surviving=self.local_log.raw(), in_place=True)
        for target, expected in ((revision, ("Hans", 3)), (new, ("Hani", 1)), (old, ("Zyyy", 1))):
            current = self.q(out["core"], "SELECT language,script,analysis_generation,language_corrected"
                             " FROM canonical.span WHERE revision_id=%s", (target,))
            self.assertEqual(current, [("zh", *expected, True)])

    def reviewed(self, out, committer, ops):
        scope = self.ids["scope"]
        binding = restore.review_items(committer._connection(), scope)
        result = restore.review(ops, **self.entry(out), scope_id=scope, restore_id=out["restore_id"],
                                eligible_processors=["upms.lang"], entries=binding["permission_entries"],
                                default_session_grant=binding["default_session_grant"],
                                language_binding=binding["language_binding"])
        self.assertEqual(result.outcome, "committed")

    def restored_jobs(self, out):
        committer, _, log, _ = self.opened(out)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        ops = restore.LoggedOperations(committer, log,
                                       restore.handlers(self.tenant, committer=committer, store=store))
        return IndexJobs(committer, store), ops

    def test_L1_later_real_restore_review_resumes_earlier_capture(self):
        first = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(first)
        ref = self.record(jobs.committer, jobs.store, "The cache remains available in this fixture.")
        self.reviewed(first, jobs.committer, ops)
        staging = os.path.join(first["data"], "staging-fixture")
        os.mkdir(staging, 0o700)
        writer = self.writer(ops=ops, store=jobs.store, kms=jobs.committer.kms,
                             data_dir=first["data"], staging_root=staging)
        copy, = writer.run()
        self.assertEqual(copy.state, "current")
        second = self.restore(os.path.join(self.target["locator"]["path"], copy.name))
        self.assertNotEqual(first["restore_id"], second["restore_id"])
        pending = self.q(second["core"], "SELECT language,language_deferred FROM canonical.span WHERE revision_id=%s",
                         (ref,))
        self.assertTrue(pending == [("und", first["restore_id"])], "the second archive changed the original deferral")
        restored, second_ops = self.restored_jobs(second)
        processing = Processing()
        self.assertFalse(deferred_language.run_once(restored, processing, lambda _: None))
        self.reviewed(second, restored.committer, second_ops)
        self.assertTrue(deferred_language.run_once(restored, processing, lambda _: None))
        self.assertEqual(self.q(second["core"], "SELECT language,analysis_generation,language_deferred"
                               " FROM canonical.span WHERE revision_id=%s", (ref,)), [("en", 1, None)])

    def test_L2_redaction_retains_deferral_for_surviving_bytes(self):
        out = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(out)
        ref = self.record(jobs.committer, jobs.store, "Old words. The cache remains available in this fixture.")
        result = ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                         args={"event_revision": ref, "remove_spans": [{"byte_start": 0, "byte_end": 11}]})
        self.assertEqual(result.outcome, "committed")
        ops.handlers["redaction"].finish(result)            # as the daemon does; it publishes the new text
        retained = result.result["revision_id"]
        pending = self.q(out["core"], "SELECT language,language_deferred IS NOT NULL"
                         " FROM canonical.span WHERE revision_id=%s", (retained,))
        self.assertEqual(pending, [("und", True)])
        self.reviewed(out, jobs.committer, ops)
        self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation,language_deferred"
                               " FROM canonical.span WHERE revision_id=%s", (retained,)), [("en", 1, None)])

    def test_L3_unreadable_payload_stops_retrying_and_does_not_block_other_spans(self):
        out = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(out)
        missing = self.record(jobs.committer, jobs.store, "This retained object will be missing.")
        good = self.record(jobs.committer, jobs.store, "The cache remains available in this fixture.")
        self.assertTrue(jobs.store.remove(missing))
        self.reviewed(out, jobs.committer, ops)
        processing = Processing()

        def run():
            return deferred_language.run_once(jobs, processing, lambda _: None)

        self.assertTrue(run())  # authenticated object unavailable
        cutoff, = self.q(out["core"], "SELECT language_retry_at='infinity'::timestamptz"
                         " FROM canonical.span WHERE revision_id=%s", (missing,))
        self.assertEqual(cutoff, (True,))
        self.assertTrue(run())
        self.assertFalse(run())
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                               " WHERE revision_id=%s", (good,)), [("en", 1)])

    def test_F16C6B_R2_01_transient_failures_keep_retrying_until_detection_succeeds(self):
        out = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(out)
        ref = self.record(jobs.committer, jobs.store, "The cache remains available in this fixture.")
        self.reviewed(out, jobs.committer, ops)
        processing = Processing()

        def run():
            return deferred_language.run_once(jobs, processing, lambda _: None)

        with psycopg.connect(out["admin"], autocommit=True) as conn:
            for reason in ("kms", "payload_io", "key_deadline"):
                with patch.object(lexical, "open_payload", side_effect=UpmsError("payload_unavailable", reason=reason)):
                    self.assertTrue(run())
                    self.assertFalse(run(), "a retry ran before its scheduled time")
                advanced = conn.execute(
                    "UPDATE canonical.span SET language_retry_at='-infinity'"
                    " WHERE revision_id=%s AND isfinite(language_retry_at)"
                    " AND language_retry_at > statement_timestamp()", (ref,))
                self.assertEqual(advanced.rowcount, 1, "the transient failure did not schedule a finite retry")
            # D4 §15 (Amendment 15): the time ends before the publication. Nothing is published, and the failure is
            # recorded in a time of its own.
            # Nor is an answer used that the end of the identifier's process held up (F-B62-05).
            cache, call_each = jobs.committer.key_cache, language_worker.call_each
            clock = cache.clock
            for failures, where in ((4, "language.before_publish"), (5, "answer")):
                shift = [0.0]

                def pause(point, where=where, shift=shift):
                    shift[0] += 60 * (point == where)

                def answered(*args, pause=pause, **options):
                    found = call_each(*args, **options)
                    pause("answer")
                    return found

                with self.subTest(where), patch.object(cache, "clock", lambda shift=shift: clock() + shift[0]), \
                        patch.object(language_worker, "call_each", answered), cache.attempt(), \
                        patch.object(deferred_language, "_tag", side_effect=deferred_language._tag) as used:
                    try:
                        self.assertTrue(deferred_language.run_once(jobs, processing, pause))
                    except UpmsError as error:
                        self.fail(f"the late step ended without a record: {error.to_dict()}")
                    self.assertEqual(used.called, where != "answer")
                self.assertEqual(conn.execute(
                    "SELECT analysis_generation, isfinite(language_retry_at) AND language_retry_at > statement_timestamp()"
                    " FROM canonical.span WHERE revision_id=%s", (ref,)).fetchall(), [(0, True)])
                self.assertEqual(conn.execute(
                    "SELECT count(*) FROM canonical.processing WHERE outcome = 'failed'").fetchone(), (failures,))
                conn.execute("UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s", (ref,))
        self.assertTrue(run())
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation,language_deferred,language_retry_at"
                               " FROM canonical.span WHERE revision_id=%s", (ref,)), [("en", 1, None, None)])
        self.assertFalse(run())

    def test_BK3_deferred_detection_fences_fallback_and_keeps_corrected_tag(self):
        out = self.restore(self.archive_cls())
        committer, _, _, ops = self.opened(out)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        jobs = IndexJobs(committer, store)
        processing = Processing()
        scope = self.ids["scope"]
        revision = self.record(committer, store, "An English sentence about caching.")
        corrected = self.record(committer, store, "An English sentence about something else.")
        tagged = self.record(committer, store, "An English sentence with a restriction.")
        racer = self.record(committer, store, "An English sentence committed before review.")
        binding = restore.review_items(committer._connection(), scope)
        during = sessions.session_open(committer, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                       request_id=new_id(), integration_name="fixture", integration_build="1",
                                       binding="conservative").result["session_id"]
        caller = authz.Caller(self.owner, during)
        for tested in (authz.Caller(self.owner), caller):
            with reads.read_snapshot(out["core"]) as conn:
                expected = {ref for ref in (revision, corrected, tagged) if authz.readable(conn, tested, ref)}
                self.assertEqual(authz.readable_revisions(conn, tested, (revision, corrected, tagged)), expected)
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        result = ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                         args={"target_revision": corrected, "language_tag": {"span": 0, "tag": "zh-Hans"}})
        self.assertEqual(result.outcome, "committed")
        result = ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                         args={"target": tagged, "tag": "embargo"})
        self.assertEqual(result.outcome, "committed")
        job = jobs.begin(scope, APPEND)
        review = dict(scope_id=scope, restore_id=out["restore_id"], eligible_processors=["upms.lang"],
                      entries=binding["permission_entries"], default_session_grant=binding["default_session_grant"])
        refused = restore.review(ops, **self.entry(out), **review, request_id=new_id(),
                                 language_binding={**binding["language_binding"], "endpoint": "other"})
        self.assertEqual(refused.outcome, "void")
        refused = restore.review(ops, **self.entry(out), **review, request_id=new_id(),
                                 language_binding={**binding["language_binding"], "version": lang.DETECTOR})
        self.assertEqual(refused.outcome, "void")
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        self.assertEqual(restore.review(ops, **self.entry(out), **review,
                                        language_binding=binding["language_binding"]).outcome, "committed")
        with reads.read_snapshot(out["core"]) as conn:
            self.assertFalse(authz.readable(conn, caller, revision))
            self.assertFalse(authz.readable_revisions(conn, caller, [revision]))

        def at_input(_):
            manifests = self.q(out["core"], "SELECT count(*) FROM canonical.processing WHERE outcome='uncertain'"
                               " AND processing_kind='language_tags' AND invoker='indexer'")
            self.assertEqual(manifests, [(1,)])

        with patch.object(language_worker, "call_each", wraps=language_worker.call_each) as detect:
            self.assertTrue(deferred_language.run_once(jobs, processing, at_input))
            self.assertEqual(detect.call_count, 1)
            self.assertTrue(deferred_language.run_once(jobs, processing, at_input))  # tagged exclusion only
            self.assertEqual(detect.call_count, 1)

        def race(point):
            if point == "language.before_publish":
                correction = ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                                     args={"target_revision": racer, "language_tag": {"span": 0, "tag": "zh-Hans"}})
                self.assertEqual(correction.outcome, "committed")

        with self.assertRaisesRegex(UpmsError, "revision_conflict"):
            deferred_language.run_once(jobs, processing, race)
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (racer,)), [("zh-Hans", 1)])
        with self.assertRaisesRegex(UpmsError, "revision_conflict"):
            jobs.publish(job)
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (revision,)), [("en", 1)])
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (corrected,)), [("zh-Hans", 1)])
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (tagged,)), [("und", 0)])


@skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class DetectionRace(test_contained_restore_db.ContainedRestore):
    """Q4-5 with Amendment 6 point 6 (D-216): a correction commits while the daemon's own deferred
    detection, which has admitted and read the span, is still at work on it."""

    direct_capture = test_contained_restore_db.AcknowledgedRestore.direct_capture

    def test_Q4_5_a_correction_survives_the_detection_that_had_already_admitted_its_span(self):
        path = self.archived(self.enable_archives())
        self.lose_and_restore(path)
        self.start_restored()
        self.acknowledge()
        self.build(REBUILD)                         # a restored instance has no exact index of its own
        text = "配置缓存"
        raced = self.direct_capture(self.owner, text)
        peer = self.direct_capture(self.owner, "The cache remains available in this fixture.")
        real, admitted, resume, seen = language_worker.call_each, Event(), Event(), []

        def detector(texts, **options):
            given = texts()
            if given != [text]:
                return real(lambda: given, **options)
            seen.extend(given)
            admitted.set()
            self.assertTrue(resume.wait(60))
            return [[lang.TaggedSpan(0, len(text.encode()), "en", "Latn", 0.95)]]

        with patch.object(language_worker, "call_each", detector):
            try:
                self.review(self.scope)
                self.assertTrue(admitted.wait(60), "the daemon did not start the deferred detection")
                self.assertEqual(self.sql("SELECT p.outcome FROM canonical.processing p JOIN canonical.input_manifest m"
                                          " ON m.manifest_id = p.input_manifest_ref"
                                          " WHERE p.processing_kind = 'language_tags' AND m.input_revisions @> %s",
                                          (Jsonb([{"revision_id": raced}]),)), [("uncertain",)])
                self.assertEqual(self.tag_of(raced), ("und", 0, False))
                self.applied("correct", raced, conn=self.owner, language_tag={"span": 0, "tag": "zh-Hans"})
                self.assertEqual(self.tag_of(raced), ("zh-Hans", 1, True))
            finally:
                resume.set()
            # The worker's next span shows that it has finished with this one.
            self.eventually(lambda: self.tag_of(peer) == ("en", 1, False), "the uncorrected span was not detected")
            self.assert_corrected(raced)            # found through the delta
            self.build(APPEND)
            self.d._stop.set()
            self.inst.close()
            self.start_restored()
            later = self.sql("SELECT count(*) FROM canonical.span WHERE language_deferred IS NOT NULL")
            self.assertEqual(later, [(0,)])
            self.assert_corrected(raced)
        self.assertEqual(seen, [text])                              # and it is not detected again

    def tag_of(self, revision):
        return self.sql("SELECT language, analysis_generation, language_corrected FROM canonical.span"
                        " WHERE revision_id = %s", (revision,))[0]

    def assert_corrected(self, revision):
        self.assertEqual(self.tag_of(revision), ("zh-Hans", 1, True))
        controls = self.revisions(revision, conn=self.owner)[0]["controls"]
        self.assertEqual([(c["language_tag"]["tag"], c["language_tag"]["generation"], c["language_tag"]["detected"]["tag"])
                          for c in controls], [("zh-Hans", 1, "und")])
        for language, found in (("zh-Hans", [revision]), ("en", [])):
            envelope, result, _ = self.search(self.owner, query_text="配置", filters={"languages": [language]})
            self.assertIsNone(envelope["error"])
            self.assertEqual(result["groups"]["exact"], found)


class Eligibility(SearchCase):
    def test_F16C6B02_L4_malformed_permissions_match_scalar_beside_good_scope(self):
        malformed_ref = self.put("First permission fixture.")
        good_ref = self.put("Second permission fixture.")
        good_scope = new_id()
        owner_entry = {"who": "owner", "rights": "rwcm"}
        other_entry = {"who": "other", "rights": "r---"}
        malformed = (
            None, 0, True, "rwcm", {}, [], [None], [1], [False], ["rwcm"], [[]], [{}],
            [{"who": "owner"}], [{"rights": "rwcm"}],
            [dict(owner_entry, extra=True)], [other_entry], [owner_entry, owner_entry],
            [owner_entry, other_entry, other_entry], [dict(owner_entry, who="invalid")],
            *([dict(owner_entry, who=value)] for value in (None, 0, True, [], {})),
            *([dict(owner_entry, rights=value)] for value in (None, 0, True, [], {}, "", "r", "wrcm", "rwcm-")),
            [owner_entry, dict(other_entry, rights="r")],
        )
        with psycopg.connect(self.super_dsn, autocommit=True) as conn, conn.transaction(force_rollback=True):
            # Exercise even imported shapes the ordinary DDL ingress rejects.
            conn.execute("ALTER TABLE canonical.permission_revision DROP CONSTRAINT permission_revision_entries_check")
            conn.execute("ALTER TABLE canonical.permission_revision ALTER COLUMN entries DROP NOT NULL")
            conn.execute("INSERT INTO canonical.scope SELECT (jsonb_populate_record(s, %s)).*"
                         " FROM canonical.scope s WHERE scope_id=%s",
                         (Jsonb({"scope_id": good_scope, "owner": self.ids["services"]["recovery"]}), self.scope))
            conn.execute("INSERT INTO canonical.permission_revision"
                         " (scope_id,revision_no,tenant_id,commit_position,committed_at,entries)"
                         " VALUES (%s,1,%s,1,now(),%s)", (good_scope, self.tenant, Jsonb([owner_entry, other_entry])))
            conn.execute("INSERT INTO canonical.scope_config SELECT (jsonb_populate_record(c, %s)).*"
                         " FROM canonical.scope_config c WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1",
                         (Jsonb({"scope_id": good_scope}), self.scope))
            conn.execute("UPDATE canonical.record SET home_scope=%s WHERE revision_id=%s", (good_scope, good_ref))
            conn.execute("INSERT INTO canonical.permission_revision"
                         " (scope_id,revision_no,tenant_id,commit_position,committed_at,entries)"
                         " VALUES (%s,1000,%s,1,now(),NULL)", (self.scope, self.tenant))
            refs = [malformed_ref, good_ref]
            for i, stored in enumerate([None, *(Jsonb(value) for value in malformed)]):
                with self.subTest(shape=i):
                    conn.execute("UPDATE canonical.permission_revision SET entries=%s"
                                 " WHERE scope_id=%s AND revision_no=1000", (stored, self.scope))
                    for session in (None, self.mcp.session_id):
                        for route in ("explicit", "proactive"):
                            caller = authz.Caller(self.ids["owner"], session, route)
                            expected = {ref for ref in refs if authz.readable(conn, caller, ref)}
                            self.assertTrue(expected == {good_ref}, "malformed scope or neighbor misclassified")
                            actual = authz.readable_revisions(conn, caller, refs)
                            self.assertTrue(actual == expected, "batch and scalar permissions diverged")

    def test_snapshot_set_matches_scalar_for_generated_and_adversarial_records(self):
        rng = Random(166)
        refs = [self.put("Eligibility fixture.") for _ in range(24)]
        live, withdrawn, hidden, deleted, ordinary = refs[:5]
        visible_rendering = self.applied_rendering(live, conn=self.mcp, link=deleted)
        retired_rendering = self.applied_rendering(withdrawn, conn=self.mcp, link=ordinary)
        hidden_rendering = self.applied_rendering(live, conn=self.mcp, link=hidden)
        links = [visible_rendering]
        for _ in range(3):
            links.append(self.applied_rendering(live, conn=self.mcp, link=links[-1]))
        cyclic = self.applied_rendering(live, conn=self.mcp)
        self.sql("UPDATE canonical.rendering SET edit_link_refs=%s WHERE revision_id=%s", (Jsonb([cyclic]), cyclic))
        tagged = {hidden, *[ref for ref in refs[5:] if rng.randrange(3) == 0]}
        for ref in sorted(tagged):
            self.embargo(ref)
        self.applied("correct", withdrawn, conn=self.owner, retraction=True)
        for ref in refs[5:]:
            suppress = rng.randrange(3) == 0
            if suppress and ref not in tagged:
                self.applied("suppress", ref, conn=self.owner)
            if rng.randrange(3) == 0:
                self.sql("UPDATE canonical.record SET archive_state='archived' WHERE revision_id=%s", (ref,))
        redacted = self.own("SECRET fixture")
        self.applied("redact", redacted, remove_spans=[{"byte_start": 0, "byte_end": 7}])
        refs.append(redacted)
        self.sql("""INSERT INTO canonical.tombstone
                    (tenant_id, logical_or_revision_id, commit_position, committed_at, unit_kind, deleted_at, request_id)
                    SELECT tenant_id, revision_id, commit_position, committed_at, 'event', committed_at, %s
                    FROM canonical.record WHERE revision_id=%s""", (new_id(), deleted))
        refs += [*links, retired_rendering, hidden_rendering, cyclic, new_id()]
        ungranted = self.session()
        _, source = self.sql("SELECT revision_no, default_session_grant FROM canonical.scope_config"
                             " WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0]
        result = self.ok(self.owner, "set_session_grant", session_id=ungranted.session_id, request_id=new_id(),
                         expected_revision=0, grant={**source, "read": False})
        self.assertEqual(result["outcome"], "committed")
        with reads.read_snapshot(self.core_dsn) as conn:
            for caller in (authz.Caller(self.ids["owner"]), authz.Caller(self.ids["owner"], self.mcp.session_id),
                           authz.Caller(self.ids["owner"], ungranted.session_id),
                           authz.Caller(self.ids["owner"], ""), authz.Caller(self.ids["owner"], new_id()),
                           authz.Caller(new_id())):
                for route in ("explicit", "proactive", "inspection", "history"):
                    caller = replace(caller, route=route)
                    expected = {ref for ref in refs if authz.readable(conn, caller, ref)}
                    expected_deleted = {ref for ref in refs if authz.deleted_link(conn, caller, ref)}
                    deleted_markers = set()
                    with patch.object(authz, "readable", wraps=authz.readable) as scalar:
                        actual = authz.readable_revisions(conn, caller, refs, deleted=deleted_markers)
                        self.assertEqual(scalar.call_count, 0, route)
                    self.assertEqual(actual == expected, True, "batch and scalar predicates diverged")
                    self.assertEqual(deleted_markers, expected_deleted, route)
                    if route in ("inspection", "history"):
                        continue
                    with patch.object(authz, "readable", wraps=authz.readable) as scalar:
                        snapshot = index.Snapshot(conn, self.tenant, self.scope, caller=caller)
                        self.assertEqual(scalar.call_count, 0)
                    self.assertEqual({s.revision for s in snapshot.spans} & set(refs) == expected,
                                     True, "snapshot population diverged")
            direct = authz.Caller(self.ids["owner"])
            delivered = iter((None, "work_budget"))
            partial = index.Snapshot(conn, self.tenant, self.scope, caller=direct, stop=lambda: next(delivered))
            self.assertEqual(partial.stopped, "work_budget")
            self.assertEqual(partial.spans, ())
            visible = authz.readable_revisions(conn, direct, refs)
            self.assertTrue(live in visible and visible_rendering in visible)
            self.assertFalse(bool(visible & {withdrawn, hidden, retired_rendering, hidden_rendering, deleted,
                                             links[-1], cyclic}))


class RenderingWindows(SearchCase):
    @classmethod
    def setUpClass(cls):
        render = config.render
        with patch.object(config, "render", lambda *a, **k: render(*a, **{**k, "retrieval_configuration": 2})):
            super().setUpClass()

    def test_CH3_B15_window_tail_and_continuation(self):
        version = embedding.VERSIONS[2]
        original = self.capture_text("He fixed it yesterday.")
        rendered_text = " the" * 600 + " unique tail"
        result = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=original, of_span=0,
            declarations=[{"kind": "none"}],
            edits=[{"insert_at": 2, "text": rendered_text, "link_ref": original, "basis": "Author context"}]))
        rendered = result["result"]["revision_id"]
        model = self.model_binding.get()
        seen = []
        import numpy as np

        query_vector = np.eye(1, embedding.DIMENSIONS, dtype=np.float32)[0]

        def traced(text, channel, headings, version):
            if len(text) > 100:
                seen.append((model.count(text), "unique tail" in text))
            return query_vector if "unique tail" in text else -query_vector

        with patch.object(model, "passage", side_effect=traced), patch.object(self.jobs, "body_cap", 2400):
            for _ in range(4):
                self.build(tier="A", embedding_version=2)
        self.build()
        with patch.object(model, "query", return_value=query_vector):
            _, result, _ = self.search(query_text="qzxwrapper", semantic_text="unique tail")
        proposal = next(item for item in result["items"] if item.get("rendering_ref") == rendered)
        self.assertEqual(proposal["modality"], "interpretation")
        self.assertEqual(proposal["exact_facts"]["route_matches"][0]["representation"], "rendering")
        locators = [loc for loc, _ in self.rows(version, physical=True) if loc.rendering == rendered]
        self.assertEqual(len(locators), 3)
        self.assertEqual(sorted(loc.window for loc in locators), [0, 1, 2])
        self.assertTrue(all(loc.revision == original and loc.chunk == 0 for loc in locators))
        self.assertEqual([tail for _, tail in seen], [False, False, True])
        self.assertEqual([count for count, _ in seen[:2]], [256, 256])
        self.assertLessEqual(seen[-1][0], 256)

    def test_search_reuses_the_canonical_embedding_version_identity(self):
        import numpy as np

        model = self.model_binding.get()
        vector = np.eye(1, embedding.DIMENSIONS, dtype=np.float32)[0]
        first = self.capture_text("He fixed it yesterday.")
        second = self.capture_text("The spare parts arrived this morning.")
        with patch.object(model, "passage", return_value=vector):
            self.build(tier="A", embedding_version=2)
        actual = {loc.revision for loc, _ in self.rows(embedding.VERSIONS[2], physical=True)}
        self.assertTrue({first, second} <= actual, "the search fixture must have multiple vectors")
        version = replace(embedding.VERSIONS[2])
        with (patch.dict(embedding.VERSIONS, {2: version}),
              patch.object(model, "query", return_value=vector),
              patch.object(embedding, "asdict", wraps=embedding.asdict) as serialize):
            _, result, _ = self.search(query_text="qzxwrapper", semantic_text="fixture")
        self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertEqual(sum(call.args == (version,) for call in serialize.call_args_list), 1)

    def test_CH3_legacy_renderings_are_requeued_without_losing_original_vectors(self):
        original = self.capture_text("He fixed it yesterday.")
        rendered = self.rendering(original)
        seg = self.build(tier="A", embedding_version=2)
        self.sql("UPDATE canonical.segment SET windowed_renderings=false,scan=NULL WHERE segment_id=%s",
                 (seg.identity,))
        version = embedding.VERSIONS[2]
        self.assertTrue(any(loc.revision == original and loc.rendering is None for loc, _ in self.rows(version)))
        self.assertFalse(any(loc.rendering == rendered for loc, _ in self.rows(version)))
        work = self.jobs.schedule(tier="A")
        self.assertEqual([job["mode"] for job in work], [APPEND])
        self.builder().run_scheduled(**work[0], lane="ordinary")
        self.assertTrue(any(loc.rendering == rendered for loc, _ in self.rows(version)))

    def test_F16C6B01_upgrade_keeps_partial_rendering_custody_until_each_purge(self):
        import numpy as np

        version = embedding.VERSIONS[2]
        model = self.model_binding.get()
        vector = np.eye(1, embedding.DIMENSIONS, dtype=np.float32)[0]
        survivor = self.capture_text("Independent original survives the barrier.")
        with patch.object(model, "passage", return_value=vector):
            self.build(tier="A", embedding_version=2)
            for operation in ("delete", "redact", "correct"):
                with self.subTest(operation=operation):
                    original = self.capture_text("He fixed it yesterday." + " The deployment continued as planned." * 180)
                    self.build(APPEND, tier="A", embedding_version=2)
                    rendered = self.rendering(original)
                    with patch.object(self.jobs, "body_cap", 2400):
                        part = self.build(APPEND, tier="A", embedding_version=2)
                    stored, = self.sql("SELECT continuation,span_ranges ? %s FROM canonical.segment WHERE segment_id=%s",
                                       (rendered, part.identity))
                    cursor = stored[0][:3]
                    self.assertTrue(cursor == [rendered, 0, 1] and not stored[1])
                    self.assertTrue(any(loc.rendering == rendered for loc, _ in self.rows(version, physical=True)))
                    # Put the fixture's real partial body in the predecessor catalogue, including its three-field cursor.
                    with offline_for_upgrade(self.inst, getattr(self, "committer", None)):   # the server stops for the upgrade (M1, M6)
                        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
                            with conn.transaction():
                                conn.execute("UPDATE canonical.segment SET continuation=%s WHERE segment_id=%s",
                                             (Jsonb(cursor), part.identity))
                                # A store without step 36 has no steps 49 and 51 either, whose views read the columns of 36.
                                conn.execute("DROP VIEW canonical.open_span")
                                conn.execute("DROP TABLE canonical.opening")
                                conn.execute("DROP FUNCTION upms_meta.backfill_deferred_language(text)")
                                conn.execute("ALTER TABLE canonical.span DROP COLUMN analysis_generation,"
                                             " DROP COLUMN language_detection, DROP COLUMN language_deferred,"
                                             " DROP COLUMN language_retry_at, DROP COLUMN language_corrected,"
                                             " DROP COLUMN checkpoint_part")
                                conn.execute("ALTER TABLE canonical.control DROP COLUMN language_tag")
                                conn.execute("ALTER TABLE canonical.segment DROP COLUMN analysis_generations,"
                                             " DROP COLUMN windowed_renderings")
                                conn.execute("ALTER TABLE canonical.scope_config DROP COLUMN reviewed_language_binding")
                                conn.execute("DELETE FROM upms_migration.record WHERE version = ANY(%s)",
                                             ([migrate.ANALYSIS_GENERATION_SCHEMA, 49, 51],))
                            self.assertEqual(migrate.migrate_connection(conn).applied,
                                             [migrate.ANALYSIS_GENERATION_SCHEMA, 49, 51])
                    self.assertFalse(any(loc.rendering == rendered for loc, _ in self.rows(version)))
                    if operation == "correct":
                        self.build(APPEND, tier="A", embedding_version=2)
                        self.assertTrue(any(loc.rendering == rendered and loc.chunk == 0 for loc, _ in self.rows(version)))
                        self.applied("correct", rendered, conn=self.owner, retraction=True)
                        for _ in range(8):
                            if not self.sql("SELECT 1 FROM serving.a_rewrite"):
                                break
                            self.inst.purge.tick()
                        self.assertFalse(self.sql("SELECT 1 FROM serving.a_rewrite"))
                    elif operation == "redact":
                        self.applied("redact", original, conn=self.owner,
                                     remove_spans=[{"byte_start": 0, "byte_end": 2}])
                        deletion, = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s",
                                             (original,))[0]
                        self.finish_purge(deletion)
                    else:
                        self.finish_purge(self.drop([rendered], self.owner)["deletion_id"])
                    stored_vectors = self.rows(version, physical=True)  # read and authenticate persisted A bodies
                    self.assertFalse(any(loc.rendering == rendered for loc, _ in stored_vectors))
                    self.assertFalse(self.sql("SELECT 1 FROM serving.a_body WHERE segment_id=%s", (part.identity,)))
                    self.assertTrue(any(loc.revision == survivor for loc, _ in stored_vectors))


class AuditBranches(SearchCase):
    def test_V10_V42_capture_offsets_and_confidence_threshold(self):
        # V-10's hard-coded English tag for the middle run is challenged.
        text = "我们用 Kubernetes 部署服务"
        ref = self.capture_text(text)
        spans = self.sql("SELECT byte_start,byte_end,script FROM canonical.span WHERE revision_id=%s"
                         " ORDER BY span_no", (ref,))
        self.assertEqual(spans, [(0, 10, "Hans"), (10, 21, "Latn"), (21, 33, "Hans")])
        for confidence, expected in ((0.75, "und"), (0.90, "es")):
            with patch.object(lang, "tag", lambda text, **_: lang.identify(text)), \
                    patch.object(lang, "_detect", lambda texts: [("es", confidence) for _ in texts]):
                ref = self.capture_text("Texto de prueba.")
            self.assertEqual(self.sql("SELECT language,language_confidence::float FROM canonical.span"
                                      " WHERE revision_id=%s", (ref,)), [(expected, confidence)])

    def test_T144_T163_rendering_delta_cites_original(self):
        revision = self.put("He fixed it yesterday.")
        self.build()
        rendered = self.rendering(revision)
        pinned = self.snap()
        self.same_as_reference(pinned, lexical.Term("Bob"), "en")
        _, result, text = self.search(query_text='"Bob Lee"')
        item = next(item for item in result["items"] if item.get("revision_ref") == rendered)
        self.assertEqual(item["selected_span"]["span"], [revision, 0])
        self.assertEqual(item["via"], "rendering_insertion")
        self.assertEqual(item["modality"], "interpretation")
        self.assertTrue("He fixed it yesterday." in text)
        self.assertTrue("Bob Lee" in text)

    def test_X27_poll_rebuilds_damaged_body_after_seek_is_current(self):
        self.put("One covered fixture.")
        seg = self.build()
        self.assertEqual(self.jobs.schedule(), [])
        self.sql("DELETE FROM serving.e1_body WHERE segment_id=%s", (seg.identity,))
        self.assertEqual([row["mode"] for row in self.jobs.schedule()], [REBUILD])
