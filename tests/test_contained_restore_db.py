"""BK-4 (evidence 1.89 §4.13; D4 0.85 §14.6, §7.2, §14.4) on the trajectory of BK-3's acknowledged
restore: archive A, later restrictions, machine and log lost, A restored without a log, and the
owner's acknowledgement. The restored instance is a real ``upmsd`` with all its background loops,
driven through its connections; only the socket is missing."""
from __future__ import annotations

from contextlib import contextmanager, suppress
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import time
import unittest
from unittest.mock import patch

import psycopg

from upms import archive, backup, bootstrap, credentials, crypto, daemon, embedding, index, lang, reads, restore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD

from .base import cluster
from .key_cache_build import snapshot
from .test_backup import PG_BIN, Crash
from .test_daemon import use_synchronous_disk_sample
from .test_increment11a_db import word
from .test_increment11e_db import RetrievalFixture
from .test_restore import perm_args
from .test_session_capture import NONE, fields

OPAQUE = {"error": "not_found_or_unauthorized"}
# D4 §12.6 "Surfaces": what a deletion on one node without a replica has to clean.
LIVE_SURFACES = {"payload", "staging", "canonical_fields", "result_records", "E1", "E2", "A", "caches", "hubs"}


@contextmanager
def processor_calls():
    """Every use of a model-based processor in this process, with the text it was given: language
    identification, and the embedding model's load, passages (stored content) and queries."""
    calls = []

    def watched(owner, name, text):
        real = getattr(owner, name)

        def call(*args, **kwargs):
            calls.append((name, args[text] if text is not None else None))
            return real(*args, **kwargs)

        return patch.object(owner, name, call)

    with (watched(lang, "tag", 0), watched(embedding.LocalModel, "get", None),
          watched(embedding.Model, "passage", 1), watched(embedding.Model, "query", 1)):
        yield calls


class ContainedRestore(RetrievalFixture):
    """A source instance that is archived and lost, and the instance restored from its archive.
    After ``lose_and_restore`` every helper of the fixture acts on the restored instance."""

    def enable_archives(self):
        root = os.path.join(self.root, "target-" + new_id()[:6])
        os.mkdir(root, 0o700)
        target = {"target_id": new_id(), "class": "local", "policy": "dated", "keep_latest": 9,
                  "locator": {"path": root}}
        offer = backup.offer_kit(self.kms, self.tenant)
        offer.activate(self.inst.logged, owner=self.ids["owner"], typed_code=offer.code, targets=[target])
        self.kit = offer.kit
        return root

    def archived(self, root):
        outcome, = self.ok(self.owner, "backup_run")["outcomes"]
        self.assertEqual(outcome["state"], "current")
        return os.path.join(root, outcome["name"])

    def lose_and_restore(self, path, *, copied_log=None):
        """The machine is gone; restore ``path`` and start ``upmsd`` on it, still closed."""
        work = Path(self.root, "restore-" + new_id()[:6])
        work.mkdir(mode=0o700)
        self.inst.close()
        shutil.rmtree(self.cfg.data_dir)
        surviving = None
        if copied_log is not None:
            surviving = str(work / "copied.log")
            Path(surviving).write_bytes(copied_log)
        name = "restored_" + new_id()[:10]
        cluster().create_database(name)
        self.super_dsn, self.core_dsn, self.worker_dsn = (
            cluster().conninfo(name, *role) for role in ((), ("upms_core",), ("upms_worker",)))
        data = str(work / "data")
        places = credentials.CredentialPlaces(str(work / "owner"), str(work / "services"))
        self.cfg = replace(self.cfg, data_dir=data, owner_dir=places.owner_dir, service_dir=places.service_dir)
        staged = restore.begin(archive.validate(path, self.kit, str(work / "validated"), pg_bin=PG_BIN),
                               admin_conninfo=self.super_dsn, core_conninfo=self.core_dsn, data_dir=data,
                               pg_bin=PG_BIN, confirm=lambda info: True, credentials=places,
                               surviving_log=surviving, surviving_log_in_place=False, cfg=self.cfg)
        self.assertEqual(staged["state"], "restore_unproven")
        self.restore_id = staged["restore_id"]
        self.kms = crypto.LocalKeyStore(self.cfg.key_store)

    def start_restored(self):
        self.inst = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms, sizer=self.sizer)
        use_synchronous_disk_sample(self.inst)
        self.inst.start()
        self.d = daemon.Daemon(self.inst)
        self.addCleanup(self.inst.close)
        self.addCleanup(self.d._stop.set)
        self.model_binding = self.inst.committer.label_model
        self.secret = {p: credentials.read_credential(self.inst.places.path(p)) for p in self.inst.places.places()}
        if self.inst.restore_pending is None:
            self.d.start_workers()
        self.owner = self.connection("cli")

    def authorization(self):
        return {"credential": self.secret["owner"].hex(), "reason": "synthetic fixture"}

    def acknowledge(self):
        closed = self.call(self.owner, "capture_direct", request_id=new_id(), text="Synthetic closed capture.")
        self.assertEqual(closed["error"], "restore_unproven")
        opened = self.ok(self.owner, "restore_acknowledge", restore_id=self.restore_id, confirmed=True,
                         **self.authorization())
        self.assertEqual(opened["proof"], "unproven_acknowledged")

    def review(self, scope):
        """``upms restore review``: every restored item is confirmed as shown."""
        items = self.ok(self.owner, "restore_review", scope=scope, **self.authorization())
        out = self.ok(self.owner, "restore_review", scope=scope, request_id=new_id(), restore_id=self.restore_id,
                      eligible_processors=items["eligible_processors"], entries=items["permission_entries"],
                      default_session_grant=items["default_session_grant"],
                      language_binding=items["language_binding"], **self.authorization())
        self.assertEqual(out["outcome"], "committed", out)

    def contained(self):
        return dict(self.sql("SELECT scope_id, containment FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)))

    def tool_expand(self, session, revision):
        """The answer of the real MCP server, without what the release's own identity decides."""
        server, out = session
        reply = self.rpc(server, out, "tools/call", {"name": "upms_expand", "arguments": {
            "revision": revision, "detail": "full"}})
        envelope, *content = [part["text"] for part in reply["result"]["content"]]
        envelope = json.loads(envelope)
        for own in (envelope, "release_record_ref"), (envelope.get("sizes", {}), "envelope_ref"):
            own[0].pop(own[1], None)            # this release's random identity, and the size it gives
        return envelope, content

    def eventually(self, reached, message):
        for _ in range(240):
            if reached():
                return
            time.sleep(0.25)
        self.fail(message)

    def members(self, tier):
        """The revisions that the published segments of ``tier`` hold, from their decrypted bodies."""
        found = set()
        with reads.read_snapshot(self.core_dsn) as conn:
            for segment in index.published(conn, self.tenant, self.scope, tier):
                packed, = conn.execute(f"SELECT postings FROM serving.{tier.lower()}_body WHERE segment_id = %s",
                                       (segment.identity,)).fetchone()
                key = self.jobs.index_key(conn, segment.scope, segment.key_version).use(self.jobs.clock)
                postings = index.decode(self.tenant, segment, index.POSTINGS, key, packed)
                found |= {entry[0] for entries in postings.values() for entry in entries}
        return found


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class AcknowledgedRestore(ContainedRestore):
    SECOND = "z" * 26           # sorts after the owner's scope, which stays the tenant's personal scope

    def second_person(self):
        """F-MULTI: a second human with a personal scope, through the canonical tables."""
        with psycopg.connect(self.super_dsn, autocommit=True) as admin:
            admin.execute("DROP INDEX canonical.principal_one_human")
        fixture, _, _, _ = restore.instance(self.core_dsn, self.cfg.data_dir, self.tenant, restoring=True,
                                            cfg=self.cfg)
        human, secret, key = new_id(), os.urandom(32), fixture.kms.create_scope_key()

        def provision(txn):
            txn.insert("principal", {"principal_id": human, "principal_kind": "human", "credential_hmac":
                                     bootstrap.credential_hmac(credentials.server_key(fixture.kms), secret)})
            txn.insert("scope", {"scope_id": self.SECOND, "scope_type": "personal", "owner": human,
                                 "config_revision": 1, "scope_key_ref": key})
            txn.insert("scope_key_version", {"scope_key_ref": key, "scope_id": self.SECOND, "version": 1,
                                             "state": "live"})
            txn.insert("permission_revision", {"scope_id": self.SECOND, "revision_no": 1, "entries": [
                {"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}]})
            txn.insert("scope_config", {"scope_id": self.SECOND, "revision_no": 1, "eligible_processors": [],
                                        "narrative_language": "en", "quota_bytes": 1 << 30,
                                        "default_session_grant": dict(bootstrap.DEFAULT_SESSION_GRANT)})
            txn.insert("epoch", {"scope_id": self.SECOND})

        fixture.internal(provision)
        fixture.close()
        return secret

    def as_person(self, secret):
        """The MCP and command-line sessions of the human who holds ``secret``."""
        own = self.secret["owner"]
        self.secret["owner"] = secret
        try:
            return self.mcp_server()[:2], self.connection("cli")
        finally:
            self.secret["owner"] = own

    def where(self, target):
        """The live surfaces that hold ``target`` now, each looked up in its own store."""
        def rows(table, column="revision_id"):
            return self.sql(f"SELECT 1 FROM {table} WHERE {column} = %s LIMIT 1", (target,))

        keys = self.sql("SELECT key_id, key_version FROM canonical.key_inventory WHERE subject_ref = %s", (target,))
        cached = {(item["key_id"], item["version"]) for item in snapshot(self.inst.committer.key_cache, {})}
        staging = Path(self.inst.store.root) / "staging"
        held = {
            "payload": self.inst.store.exists(target),
            "staging": any(target in str(path) for path in staging.rglob("*")),
            "canonical_fields": any(rows(f"canonical.{name}") for name in ("event", "span", "context_frame")),
            "result_records": self.sql("SELECT 1 FROM canonical.result_record WHERE related_revisions ? %s"
                                       " AND sealed IS NOT NULL LIMIT 1", (target,)),
            "E1": target in self.members("E1"), "E2": target in self.members("E2"),
            "hubs": rows("serving.hub_line", "handle"),
            "caches": bool(cached & set(keys)),
            "keys": self.sql("SELECT 1 FROM canonical.key_inventory WHERE subject_ref = %s"
                             " AND length(wrapped_key) > 0", (target,)),
        }
        return {name for name, value in held.items() if value}

    def processing_state(self):
        """What the processor gate and the job queues have recorded. An exact index's rule-based build is
        recorded too, but runs no model (§14.6)."""
        return [self.sql(f"SELECT count(*) FROM {table}")[0][0] for table in (
            "canonical.processing WHERE processing_kind NOT IN ('e1_segment', 'e2_rule_extraction')", "serving.a_rebuild", "serving.a_body", "serving.a_label", "serving.a_unprocessed")]

    def test_BK4_contained_instance_serves_the_owner_only_purges_and_opens_one_reviewed_scope(self):
        subject, lost = word("subject"), word("lost")
        with processor_calls() as calls:
            readable = self.capture_text(f"Synthetic readable note about {subject}.")
            returning = self.capture_text(f"Synthetic returning note about {lost} in issue #4711.")
            tagged = self.capture_text("Synthetic note that gets a restriction tag.")
            self.build(REBUILD, tier="A")
        self.assertEqual({name for name, _ in calls}, {"tag", "get", "passage"})          # the observer works
        path = self.archived(self.enable_archives())

        # BK-3 after A: a deletion, a revocation, a tag, and no processor eligible any more.
        self.finish_purge(self.drop([returning], self.owner)["deletion_id"])
        revoked = self.ok(self.owner, "set_session_grant", request_id=new_id(), session_id=self.mcp.session_id,
                          expected_revision=0, grant={**bootstrap.DEFAULT_SESSION_GRANT, "read": False})
        self.assertEqual(revoked["outcome"], "committed", revoked)
        self.embargo(tagged)
        self.policy([])

        self.lose_and_restore(path)
        secret = self.second_person()
        with processor_calls() as calls:
            self.start_restored()
            self.acknowledge()
            before = self.processing_state()
            self.assertEqual(self.contained(), {self.scope: self.restore_id, self.SECOND: self.restore_id})

            # The owner's direct entry captures and searches. E0 serves the capture before and after
            # there is an exact index, which does not cover it in either case.
            early = self.direct_capture(self.owner, f"Synthetic early capture about {subject}.")
            self.build(REBUILD, tier="E1")
            self.build(REBUILD, tier="E2")
            late = self.direct_capture(self.owner, f"Synthetic late capture about {subject}.")
            self.assertNotIn(late, self.members("E1"))
            envelope, found, _ = self.search(self.owner, query_text=subject, consequence_class="explanation")
            self.assertIsNone(envelope["error"], envelope)
            self.assertEqual(set(found["groups"]["exact"]), {readable, early, late})
            # A request's own text is not the scope's content (§9.2 "Request content"). Whether a
            # contained scope may still embed it is open (report); nothing else may reach a model.
            self.assertLessEqual(set(calls), {("get", None), ("query", subject)})
            calls.clear()

            other, others_own = self.assert_refusals(secret, readable, tagged)

            # The record deleted after A has returned. It is deleted again and leaves every surface.
            self.inst.store.stage(new_id(), returning, b"synthetic additional staging copy")
            self.assertIn(lost, self.expand(self.owner, revision=returning, detail="full")["content"])
            token, _, _ = self.preview([returning], self.owner)
            self.assertEqual(self.where(returning), LIVE_SURFACES - {"A"} | {"keys"})
            receipt = self.envelope(self.confirm(token, self.owner))["result"]
            self.eventually(lambda: self.state_of(receipt["deletion_id"]) in ("purged_live", "managed_complete"),
                            "the purge did not finish in the contained scope")
            self.assertEqual(self.where(returning), set())
            surfaces = {item["surface"]: item["state"] for item in
                        self.status(receipt["deletion_id"], self.owner)["surfaces"]}
            self.assertEqual(surfaces, {**dict.fromkeys(LIVE_SURFACES, "complete"), "keys": "destroy_pending",
                                        "logs": "content_free"})

            self.assertEqual((calls, self.processing_state()), ([], before))

            # Every other way to start a processor is tried; none is admitted.
            queued = self.call(self.owner, "rebuild", tier="A", request_id=new_id())
            self.assertEqual(queued.get("error"), "processor_ineligible", queued)
            with suppress(UpmsError):
                self.build(APPEND, tier="A")
            self.d._embed_labels_once()
            self.assertEqual((calls, self.processing_state()), ([], before))

        # One scope is reviewed. The other stays contained, and so does the first for older sessions.
        older = self.mcp_server()[:2]
        self.review(self.scope)
        self.assertEqual(self.contained(), {self.scope: None, self.SECOND: self.restore_id})
        contained = {"error": "scope_contained", "restore_id": self.restore_id}
        self.assertEqual(self.tool_expand(older, readable)[0]["error"], contained)
        self.assertEqual(self.tool_expand(other, others_own)[0]["error"], contained)
        # The review lets the waiting language detection run. Its barrier revokes an unsent answer (§13.2).
        self.eventually(lambda: not self.sql("SELECT 1 FROM canonical.span WHERE revision_id = ANY(%s)"
                                             " AND language_deferred IS NOT NULL", ([early, late],)),
                        "the waiting language detection did not finish")
        envelope, content = self.tool_expand(self.mcp_server()[:2], readable)
        self.assertIsNone(envelope["error"])
        self.assertIn(subject, "".join(content))

    def assert_refusals(self, secret, readable, tagged):
        """Visibility comes before containment (§14.6): only who could read the target learns of it."""
        self.embargo(tagged)
        absent = new_id()
        other, other_direct = self.as_person(secret)
        others_own = self.direct_capture(other_direct, "Synthetic note of the second person.")
        session, unreadable = self.mcp_server(), self.mcp_server()
        for (_, _, conn), read in ((session, True), (unreadable, False)):
            granted = self.ok(self.owner, "set_session_grant", request_id=new_id(), session_id=conn.session_id,
                              expected_revision=0, grant={**bootstrap.DEFAULT_SESSION_GRANT, "read": read})
            self.assertEqual(granted["outcome"], "committed", granted)
        for reader, targets in ((other, (readable, tagged, absent)), (session[:2], (tagged, absent, others_own)),
                                (unreadable[:2], (readable, tagged, absent))):
            answers = [self.tool_expand(reader, target) for target in targets]
            self.assertEqual((answers[0][0]["error"], answers[0][1]), (OPAQUE, []))
            self.assertEqual(answers, answers[:1] * 3)                       # indistinguishable
        refused = self.call(other_direct, "expand", revision=readable, detail="full")
        self.assertEqual(self.envelope(refused["result"])["error"], OPAQUE)
        envelope, content = self.tool_expand(session[:2], readable)
        self.assertEqual((envelope["error"], content),
                         ({"error": "scope_contained", "restore_id": self.restore_id}, []))
        return other, others_own

    def direct_capture(self, conn, text):
        out = self.ok(conn, "capture_direct", request_id=new_id(), text=text)
        self.assertEqual((out["outcome"], out["result"].get("language_tags")), ("committed", "deferred_contained"))
        revision = out["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT DISTINCT language FROM canonical.span WHERE revision_id = %s", (revision,)),
                         [("und",)])
        self.assertIn(text, self.expand(conn, revision=revision, detail="full")["content"])
        return revision


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class UnresolvedReview(ContainedRestore):
    """BK-4 with BK-10 (c): the crash falls between an operation's log entry and its commit, and a
    copy of that log is restored over an older archive."""

    def test_BK4_review_leaves_a_restore_unresolved_scope_contained(self):
        self.archived_note = self.capture_text("Synthetic note before the archive.")
        path = self.archived(self.enable_archives())
        with (patch.object(self.inst.committer, "commit_bound", side_effect=Crash("before the commit")),
              self.assertRaises(Crash)):
            self.inst.logged.run(principal=self.ids["owner"], request_id=new_id(), operation="permission_revision",
                                 args=perm_args(self.scope, 1, "r---"))
        pending = self.inst.logged.log.head
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        unresolved = [{"scope_id": self.scope, "position": pending}]
        self.assertEqual(self.ok(self.owner, "status")["restore_unresolved"], unresolved)

        self.review(self.scope)
        self.assertEqual(self.contained(), {self.scope: None})               # §14.6's containment only
        self.assert_closed(unresolved)
        self.d._stop.set()
        self.inst.close()
        self.start_restored()
        self.assert_closed(unresolved)

        # Only the owner's disposition of the entry opens the scope.
        self.ok(self.owner, "restore_resolve", position=pending, choice="set_aside", request_id=new_id(),
                **self.authorization())
        self.assertFalse(self.ok(self.owner, "status").get("restore_unresolved"))
        self.capture_text("Synthetic note after the disposition.")

    def assert_closed(self, unresolved):
        self.assertEqual(self.ok(self.owner, "status")["restore_unresolved"], unresolved)
        refused = self.call(self.owner, "capture_direct", request_id=new_id(), text="Synthetic refused note.")
        self.assertEqual((refused["error"], refused["scope"]), ("restore_unresolved", self.scope))
        envelope, content = self.tool_expand(self.mcp_server()[:2], self.archived_note)
        self.assertEqual((envelope["error"], content), ({"error": "restore_unresolved", "scope": self.scope}, []))


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ArchiveRoundTrip(ContainedRestore):
    """TE-02 with Amendment 4 point 8 (D-214): a real archive, a lost machine and the restored instance."""

    def assert_marks(self):
        server, out = self.reader
        env, body, text = self.tool(server, out, "search", query_text=self.needle)
        self.assertIsNone(env["error"])
        items = {item["revision_ref"]: item for item in body["items"]}
        item = items[self.commitment]
        self.assertEqual((item["modality"], item["act_state"]), ("commitment", "fulfilled"))
        self.assertIn(f"[record {self.commitment} commitment fulfilled", text)
        item = items[self.rendered]
        self.assertEqual((item["modality"], item["interpretation"]), ("interpretation", "interpretation, unconfirmed"))
        header, = [row for row in text.splitlines() if "via rendering_insertion" in row]
        self.assertTrue(header.startswith(f"[record {self.source} span 0;"), header)
        self.assertTrue(header.endswith("; interpretation unconfirmed]"), header)
        item = items[self.decided]
        self.assertEqual((item["modality"], item["act_state"], item["decision"]["status"]),
                         ("decision", "open", "recorded"))
        self.assertIn(f"[record {self.decided} decision open", text)
        self.assertIn("Decision status: recorded.", text)
        for operation, args in (("expand", {"revision": self.decided}), ("get_overview", {"level": "L1"})):
            with self.subTest(operation=operation):
                _, body, text = self.tool(server, out, operation, **args)
                line, = [line for line in body["lines"] if line.get("revision_id") == self.decided]
                self.assertEqual((line["kind"], line["status"], line["recorded"], line["decision"]["status"]),
                                 ("decision", "open", True, "recorded"))
                self.assertIn(self.author, line["author"])
                rendered, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
                self.assertIn("] recorded · decided by " + self.ids["owner"], rendered)
                self.assertIn('"kind":"decision"', rendered)
                self.assertIn(self.author, rendered)
        _, body, text = self.tool(server, out, "get_context", task_ref=self.task)
        line, = [line for line in body["lines"] if line["title"] == "Task checkpoint"]
        work, = line["checkpoint"]["confirmed_work"]
        self.assertIn(self.author, json.dumps(work))
        self.assertIn("claimed by", json.dumps(work))

    def test_TE_02_every_mark_survives_an_archive_and_its_restore_at_two_bounds(self):
        self.needle, self.task = word(), word("task")
        self.author = self.mcp.session_id
        self.source = self.own("He fixed it yesterday.")
        out = self.ok(self.mcp, "add_rendering", request_id=new_id(), of_revision=self.source, of_span=0,
                      declarations=NONE, edits=[{"insert_at": 0, "text": self.needle + " ", "link_ref": self.source,
                                                 "basis": "Synthetic interpretation."}])
        self.rendered = self.envelope(out)["result"]["revision_id"]
        self.commitment = self.create(value=self.needle + " delivery")["revision_id"]
        self.assertIsNone(self.close_record(self.commitment)["error"])
        self.expand(revision=self.source)                          # what the decider saw (check 4)
        self.decided = self.create(kind="decision", value=self.needle + " chosen",
                                   decision=self.decision([self.source], status="recorded"))["revision_id"]
        saved = self.checkpoint({**fields(self.task), "confirmed_work": [{"text": "reported progress"}],
                                 "decision_refs": [], "obligation_refs": [], "artifact_refs": []}, declarations=NONE)
        self.assertIsNone(saved["error"])

        for restored in (False, True):
            if restored:
                self.lose_and_restore(self.archived(self.enable_archives()))
                self.start_restored()
                self.acknowledge()
                self.review(self.scope)
            for tier in ("E1", "E2"):
                self.build(REBUILD, tier=tier)
            self.inst.projection.run()
            self.reader = self.mcp_server()[:2]
            with self.subTest(restored=restored):
                self.assert_marks()
        self.assert_bounds()

    def assert_bounds(self):
        """On the restored instance: the bound that fits, and one just too small."""
        server, out = self.reader
        marks = {self.commitment: ("commitment", "fulfilled"), self.decided: ("decision", "open"),
                 self.rendered: ("interpretation", "unconfirmed")}
        env, _, _ = self.tool(server, out, "search", query_text=self.needle)
        for bound in (env["sizes"]["content_ref"], env["sizes"]["content_ref"] - 1):
            fits, found, args = bound == env["sizes"]["content_ref"], [], {"query_text": self.needle}
            with self.subTest(operation="search", fits=fits):
                while args:                                        # its rule: a smaller page and a continuation
                    self.assertLess(len(found), 4, "the search does not end")
                    page, body, _ = self.tool(server, out, "search", max_content=bound, **args)
                    self.assertLessEqual(page["sizes"]["content_ref"], bound)
                    found.append({item["revision_ref"]: (item["modality"], item["act_state"]) for item in body["items"]})
                    args = {"continuation_token": body["continuation_token"]} if body["continuation_token"] else None
                self.assertEqual((found[0] == marks, len(found) == 1), (fits, fits))
                self.assertEqual({ref: mark for page in found for ref, mark in page.items()}, marks)
        # An answer's tokens are random, so its size varies by a few. One line has no smaller form.
        env, _, _ = self.tool(server, out, "expand", revision=self.decided)
        for change in (64, -64):
            with self.subTest(operation="expand", change=change):
                page, body, text = self.tool(server, out, "expand", revision=self.decided,
                                             max_content=env["sizes"]["content_ref"] + change)
                self.assertIsNone(page["error"])
                if change > 0:
                    line, = body["lines"]
                    self.assertEqual((line["status"], line["recorded"], line["decision"]["status"]),
                                     ("open", True, "recorded"))
                    self.assertIn("] recorded · decided by", text)
                else:
                    self.assertEqual((page["status"], body, text), ("budget_limited", None, None))
                    call, = page["next_calls"]
                    self.assertEqual((call["tool"], call["args"]["revision"]), ("upms_expand", self.decided))
