"""BK-4 (evidence 1.90 §4.13; D4 0.86 §14.6, §7.2, §14.4) on the trajectory of BK-3's acknowledged
restore: archive A, later restrictions, machine and log lost, A restored without a log, and the
owner's acknowledgement. The restored instance is a real ``upmsd`` with all its background loops,
driven through its connections; only the socket is missing."""
from __future__ import annotations

from contextlib import closing, contextmanager, suppress
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import threading
import time
import unittest
from unittest.mock import patch

import psycopg

from upms import (archive, authz, backup, bootstrap, capture, credentials, crypto, daemon, deletion, embedding, index,
                  lang, language_worker, logged, overview, reads, release, restore, restore_command)
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD
from upms.recovery_log import LogError, read_frames

from .base import cluster, database_outage
from .key_cache_build import snapshot
from .test_backup import PG_BIN, Crash
from .test_daemon import use_synchronous_disk_sample
from .test_increment11a_db import word
from .test_increment11e_db import RetrievalFixture
from .test_p47 import recorded_receipt, session_ended
from .test_restore import live_owner, perm_args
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

    with (watched(lang, "tag", 0), watched(language_worker, "call_each", None), watched(embedding.LocalModel, "get", None),
          watched(embedding.LocalModel, "count", 1),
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

    def lose_and_restore(self, path, *, copied_log=None, live=False):
        """The machine is gone; restore ``path`` and start ``upmsd`` on it, still closed. ``live``: its owner says
        that the copied log is the live one, which proves the restore."""
        work = Path(self.root, "restore-" + new_id()[:6])
        work.mkdir(mode=0o700)
        owner = live_owner(self.super_dsn, self.kms, self.secret["owner"], self.tenant) if live else None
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
                               surviving=surviving, owner=owner, cfg=self.cfg)
        self.assertEqual(staged["state"], "open" if live else "restore_unproven")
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

    def undecided(self, operation, **args):
        """The position of an operation that is in the log and never reached its commit."""
        if operation == "restriction_tag":           # its entry holds the owner's yes (D4 §7.1, W-111)
            args["consent"], _ = self.inst.logged.handlers[operation].question(
                self.inst.committer._connection(), self.tenant, self.ids["owner"], args)
        with (patch.object(self.inst.committer, "commit_bound", side_effect=Crash("before the commit")),
              self.assertRaises(Crash)):
            self.inst.logged.run(principal=self.ids["owner"], request_id=new_id(), operation=operation, args=args)
        return self.inst.logged.log.head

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
class MultipleScopes(ContainedRestore):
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
                {"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "rw--"}]})
            txn.insert("scope_config", {"scope_id": self.SECOND, "revision_no": 1, "eligible_processors": ["upms.lang"],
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

    def assert_contained_direct_entries(self, secret, capture_args=None):
        other, other_direct = self.as_person(secret)
        args = capture_args or {"request_id": new_id(), "text": "Synthetic note in the second scope.",
                                "scope": self.SECOND}
        note = args["text"]
        out = self.ok(self.owner, "capture_direct", **args)
        self.assertEqual((out["outcome"], out["result"].get("language_tags")), ("committed", "deferred_contained"))
        revision = out["result"]["revision_id"]
        self.assertIn(note, self.expand(self.owner, revision=revision, detail="full")["content"])
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        history = self.send(self.owner, "get_history", logical_id=logical, detail="full")
        self.assertIsNone(self.envelope(history)["error"])
        self.assertIn(note, history["content"])
        refused = self.call(other_direct, "expand", revision=revision, detail="full")
        self.assertEqual(self.envelope(refused["result"])["error"],
                         {"error": "scope_contained", "restore_id": self.restore_id})
        return other, other_direct, revision


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Paused(ContainedRestore):
    """W-68 at the daemon (D4 §§13.1, 14.4 step 3, 18; Amendment 17): what it answers while a restore is paused."""

    def blocked(self):
        return patch.object(release, "settle_exited", side_effect=database_outage())

    def releases(self):
        return self.sql("SELECT release_id, operation, c_ref, e_ref FROM canonical.release ORDER BY commit_position")

    def assert_paused(self, revision):
        """The write is refused; the memory request gets the accounted refusal, or none if its entry cannot commit."""
        paused = {"error": "restore_incomplete", "restore_id": self.restore_id}
        status = self.ok(self.owner, "status")
        self.assertEqual(status["restore_incomplete"], {"restore_id": self.restore_id, "state": "replaying"})
        self.assertNotIn("restore_unproven", status)
        refused = self.call(self.owner, "capture_direct", request_id=new_id(), text="Synthetic closed capture.")
        self.assertEqual({k: v for k, v in refused.items() if k != "id"}, paused)
        agent, before = self.connection("mcp"), self.releases()
        opened = self.call(agent, "session_open", request_id=new_id(), integration={"name": "codex", "build": "fixture"})
        self.assertEqual({k: v for k, v in opened.items() if k != "id"}, paused)
        self.assertEqual(self.call(agent, "expand", revision=revision, detail="full")["error"], "forbidden")
        for connection in (self.owner, agent):                      # no memory request, so no entry
            with self.subTest("ping", transmitter=connection.transmitter_name):
                answer = self.call(connection, "ping")
                self.assertEqual({k: v for k, v in answer.items() if k != "id"}, paused)
                self.assertEqual(self.releases(), before)
        with session_ended(self, "SELECT state, unproven_interval FROM upms_meta.restore_state"):
            envelope = self.envelope(self.call(self.owner, "get_overview")["result"])
        self.assertEqual((envelope["error"], envelope["status"], envelope["result"]), (paused, "refused", None))
        before = self.releases()
        for task_ref in ("\ud800", "a\x00b", "", "t" * 129, 7):     # refused like any other, for its own sizes only
            with self.subTest(task_ref=task_ref):
                envelope = self.envelope(self.call(self.owner, "expand", revision=revision, task_ref=task_ref)["result"])
                self.assertEqual((envelope["error"], envelope["result"]), (paused, None))
                before = self.releases()
                self.assertEqual(self.call(agent, "expand", task_ref=task_ref)["error"], "forbidden")   # no session
        for op, args in (("expand", {"revision": revision, "detail": "full"}), ("get_overview", {})):
            with self.subTest(op):
                answer = self.call(self.owner, op, **args)["result"]
                envelope = self.envelope(answer)
                self.assertEqual((envelope["error"], envelope["status"], envelope["result"]), (paused, "refused", None))
                self.assertEqual((answer.get("result"), answer["content"], answer["right_id"]), (None, None, None))
                self.assertEqual(self.releases(), [*before, (envelope["release_record_ref"], op, 0,
                                                             envelope["sizes"]["envelope_ref"])])
                before = self.releases()
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.restore_record"), [(0,)])
                with patch.object(self.inst.committer, "_finish", side_effect=psycopg.OperationalError("raw")):
                    failed = self.call(self.owner, op, **args)
                self.assertEqual({k: v for k, v in failed.items() if k != "id"}, {"error": "release_unavailable"})
                with patch.object(release, "BARRIER_DEADLINE_SECONDS", 0.1), self.d.restore_lock:      # a replay runs
                    failed = self.call(self.owner, op, **args)
                self.assertEqual({k: v for k, v in failed.items() if k != "id"}, {"error": "release_unavailable"})
                self.assertEqual(self.releases(), before)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class CapturedPausedRestore(Paused):
    def test_W68_closed_capture_refusal_is_recorded_for_its_owner_session(self):
        _, _, agent = self.mcp_server()
        session = agent.session_id
        self.lose_and_restore(self.archived(self.enable_archives()))
        self.start_restored()
        self.inst.cfg = replace(self.inst.cfg, capture_adapter_principal=self.ids["services"]["capture"])
        adapter = self.connection("capture")
        args = {"session_id": session, "request_id": new_id(), "role": "user", "text": "Synthetic paused turn"}
        refused = {"id": 7, "error": "restore_unproven", "restore_id": self.restore_id}
        before = self.releases()
        direct = self.call(self.owner, "capture_direct", request_id=new_id(), text="Synthetic paused input.")
        self.assertEqual({k: v for k, v in direct.items() if k != "interval"}, refused)
        self.assertEqual(self.releases(), before)
        with self.blocked():
            self.call(self.owner, "restore_acknowledge", restore_id=self.restore_id, confirmed=True,
                      **self.authorization())
        agent = self.connection("mcp")
        early = {"id": 7, "error": "restore_incomplete", "restore_id": self.restore_id}
        self.assertEqual(self.call(agent, "session_open", request_id=new_id(),
                                   integration={"name": "fixture", "build": "1"}), early)
        self.assertEqual(self.releases(), before)
        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(adapter, "capture_turn", **args), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.releases(), before)
        self.assertEqual(self.call(adapter, "capture_turn", **args), early)
        rows = self.sql("SELECT entry_kind, c_ref, session_id FROM canonical.release WHERE operation = 'capture_turn'")
        self.assertEqual(rows, [("size_only", 0, session)])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class PausedRestore(Paused):
    def test_W68_a_paused_restore_refuses_each_request_and_accounts_for_it(self):
        text = "Synthetic note before the archive."
        revision = self.capture_text(text)
        path = self.archived(self.enable_archives())
        self.lose_and_restore(path)
        self.start_restored()
        first = self.call(self.owner, "expand", revision=revision, detail="full")
        self.assertEqual((first["error"], first["restore_id"], len(first["interval"])),
                         ("restore_unproven", self.restore_id, 2))
        with self.blocked():
            answer = self.call(self.owner, "restore_acknowledge", restore_id=self.restore_id, confirmed=True,
                               **self.authorization())
        self.assertEqual({k: v for k, v in answer.items() if k != "id"},
                         {"error": "restore_incomplete", "restore_id": self.restore_id, "cause": "database"})
        self.assert_paused(revision)
        self.inst.close()
        with self.blocked():
            try:
                self.start_restored()                               # the next start meets the block, and stays up
            except UpmsError as stopped:
                self.fail(f"the block stopped the start: {stopped}")
        self.assertEqual(self.inst.restore_pending, self.restore_id)
        self.assert_paused(revision)
        opened = self.ok(self.owner, "restore_acknowledge", restore_id=self.restore_id, confirmed=True,
                         **self.authorization())
        self.assertEqual((opened["state"], opened["restore_id"]), ("open", self.restore_id))
        self.assertIn(text, self.expand(self.owner, revision=revision, detail="full")["content"])



class PermissionAfterTheArchive(ContainedRestore):
    """A committed ``set_permissions`` that only the log holds when the instance is restored (Amendment 26, D-237)."""

    def change_after_archive(self, *entries):
        """The request, the restored archive and a copy of the log with the decided change."""
        path = self.archived(self.enable_archives())
        (current,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s", (self.scope,))
        request = {"request_id": new_id(), "scope_id": self.scope, "expected_revision": current,
                   "entries": [{"who": who, "rights": rights} for who, rights in entries]}
        answer = self.ok(self.owner, "set_permissions", **request)
        self.assertEqual(answer["outcome"], "committed")
        return request, answer, path, Path(self.cfg.local_log).read_bytes()

    def revisions(self):
        return self.sql("SELECT revision_no, entries FROM canonical.permission_revision WHERE scope_id = %s"
                        " ORDER BY revision_no", (self.scope,))


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class UnappliedPermission(PermissionAfterTheArchive):
    def test_X17_a_failure_to_apply_a_known_commit_keeps_the_whole_restore_closed(self):
        """C-14.4-16, C-14.4-14: no blocked check, so no pause. The known outcome stands."""
        request, _, path, copied = self.change_after_archive(("owner", "rwcm"), ("other", "r---"))
        before = self.revisions()[:-1]
        position = len(read_frames(copied)[0]) - 1                          # the last entry is its decision
        refused = {"error": "unsupported_in_slice", "reason": "replay_cannot_apply", "position": position,
                   "kind": "permission_revision"}

        def closed():
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.restore_record"), [(0,)])
            self.assertEqual(self.sql("SELECT state FROM upms_meta.restore_state"), [("replaying",)])
            self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (position,)), [])
            self.assertEqual(self.revisions(), before)
            self.assertEqual(Path(self.cfg.local_log).read_bytes(), copied)     # no disposition, and no other decision

        fault = patch.object(logged.PermissionRevision, "apply_decided", side_effect=LogError("fixture"))
        with fault, patch("builtins.input", return_value="yes"), self.assertRaises(UpmsError) as stopped:
            self.lose_and_restore(path, copied_log=copied, live=True)
        self.assertEqual(stopped.exception.to_dict(), refused)
        closed()
        self.kms = crypto.LocalKeyStore(self.cfg.key_store)
        with self.subTest("a restart"), fault, self.assertRaises(UpmsError) as stopped:
            self.start_restored()
        self.assertEqual(stopped.exception.to_dict(), refused)
        closed()
        for failure in (psycopg.OperationalError("fixture driver send"),
                        psycopg.OperationalError("fixture deliberately closed session"),
                        psycopg.errors.DiskFull("fixture database write")):
            with self.subTest(database_failure=type(failure).__name__, detail=str(failure)), \
                    patch.object(logged.PermissionRevision, "apply_decided", side_effect=failure), \
                    self.assertRaises(UpmsError) as stopped:
                self.start_restored()
            self.assertEqual(stopped.exception.to_dict(), refused)
            closed()
        with self.subTest("an error of the program"), self.assertRaises(ValueError), \
                patch.object(logged.PermissionRevision, "apply_decided", side_effect=ValueError("fixture")):
            self.start_restored()
        closed()
        (restore_id,), = self.sql("SELECT restore_id FROM upms_meta.restore_state")
        self.start_restored()                                               # the right handler
        (record,), = [self.sql("SELECT restore_id, backup_position, log_position_applied, unresolved_entries"
                               " FROM canonical.restore_record")]
        cut, = self.sql("SELECT cut FROM upms_meta.restore_state")[0]
        self.assertEqual(record, (restore_id, cut, position + 1, []))
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (position,)),
                         [("committed",)])
        self.assertEqual(self.revisions(), [*before, (before[-1][0] + 1, sorted(request["entries"], key=lambda e: e["who"]))])
        self.ok(self.owner, "capture_direct", request_id=new_id(), text="Synthetic note after the restore.")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ReissuedManageRestored(PermissionAfterTheArchive):
    def test_p66r_a_restore_child_never_gets_the_bare_acknowledgment(self):
        path = self.archived(self.enable_archives())
        args = {"scope_id": self.scope, "expected_revision": self.revisions()[-1][0],
                "entries": [{"who": "owner", "rights": "rw--"}, {"who": "other", "rights": "----"}]}
        position = self.undecided("permission_revision", **args)
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        log, start = self.inst.logged.log, self.inst.logged.log.head
        resolve = self.call(self.owner, "restore_resolve", position=position, choice="reissue",
                            request_id=new_id(), **self.authorization())
        self.assertEqual(resolve, {"id": 7, "error": "forbidden"})
        child = log.entry(start + 1).body["replayable_state"]["reissue_request"]
        args["entries"].sort(key=lambda entry: entry["who"])      # reissue validates and orders them before binding
        before = self.revisions()
        self.assertEqual(self.call(self.owner, "set_permissions", request_id=child, **args),
                         {"id": 7, "error": "forbidden"})
        self.assertEqual(self.revisions(), before)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SurrenderedManageRestored(PermissionAfterTheArchive):
    def test_RETRY1_e_the_bare_acknowledgment_after_a_proven_restore_with_only_the_receipt(self):
        request, answer, path, copied = self.change_after_archive(("owner", "rw--"), ("other", "----"))
        self.assertEqual(answer, {"outcome": "committed"})
        before = self.revisions()
        with patch("builtins.input", return_value="yes"):
            self.lose_and_restore(path, copied_log=copied, live=True)
        self.start_restored()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record r JOIN canonical.idempotency i"
                                  " ON i.result_ref = r.result_id WHERE i.operation = 'permission_revision'"
                                  " AND r.sealed IS NULL AND r.missing_since_restore IS NOT NULL"), [(1,)])
        for _ in range(2):
            self.assertEqual(self.call(self.owner, "set_permissions", **request), {"id": 7, "result": {"outcome": "committed"}})
        self.assertEqual(self.revisions(), before)
        changed = {**request, "entries": [{"who": "owner", "rights": "r---"}]}
        self.assertEqual(self.call(self.owner, "set_permissions", **changed), {"id": 7, "error": "forbidden"})


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class PausedProvenRestore(Paused):
    def test_W68_a_proven_restore_is_paused_and_goes_on_at_the_next_start(self):
        """The daemon has no request that resumes it: §14.4 step 3 goes on when ``upmsd`` starts again."""
        text = "Synthetic note before the archive."
        revision = self.capture_text(text)
        path = self.archived(self.enable_archives())
        with self.blocked(), patch("builtins.input", return_value="yes"), self.assertRaises(UpmsError) as paused:
            self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes(), live=True)
        self.restore_id = paused.exception.fields.get("restore_id")
        self.assertEqual(paused.exception.to_dict(),
                         {"error": "restore_incomplete", "restore_id": self.restore_id, "cause": "database"})
        self.kms = crypto.LocalKeyStore(self.cfg.key_store)
        with self.blocked():
            self.start_restored()
        self.assertEqual(self.inst.restore_pending, self.restore_id)
        self.assert_paused(revision)
        self.inst.close()
        # The job of a restore over this instance starts it for an archive of it. It does not wait there: it ends.
        instance = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms, sizer=self.sizer)
        with (self.blocked(), patch.object(daemon, "pg_running", return_value=True),
              patch.object(daemon, "Instance", return_value=instance), self.assertRaises(UpmsError) as ended):
            restore_command._guard_stopped(self.cfg, None, self.secret["owner"].hex(), lambda point: None)
        self.assertEqual((ended.exception.code, ended.exception.fields["reason"]),
                         ("restore_incomplete", "live_instance_unreadable"))
        with patch.object(daemon.recovery, "_complete", side_effect=daemon.LogError("fixture")), \
                self.assertRaises(UpmsError) as damaged:            # damage does not pass: nothing waits for it
            self.start_restored()
        self.inst.close()
        self.assertEqual(damaged.exception.to_dict(), {"error": "recovery_log_unavailable", "reason": "invalid_chain"})
        self.start_restored()
        self.assertIsNone(self.inst.restore_pending)
        self.assertEqual(self.sql("SELECT restore_id, proof FROM canonical.restore_record"), [(self.restore_id, "proven")])
        self.assertIn(text, self.expand(self.owner, revision=revision, detail="full")["content"])


class TenantOwnerContained(MultipleScopes):
    def test_p46_contained_scope_serves_the_tenant_owner_not_the_scope_owner(self):
        path = self.archived(self.enable_archives())
        self.lose_and_restore(path)
        secret = self.second_person()
        self.start_restored()
        self.acknowledge()
        needle = word("containment")
        args = {"request_id": new_id(), "text": f"Synthetic note about {needle}.", "scope": self.SECOND}
        _, other, revision = self.assert_contained_direct_entries(secret, args)
        self.builder().build(self.SECOND, REBUILD)
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        refusal = {"error": "scope_contained", "restore_id": self.restore_id}
        for direct, visible in ((self.owner, True), (other, False)):
            caller = authz.Caller(direct.owner)
            with self.subTest(principal=direct.owner), reads.read_snapshot(self.core_dsn) as conn:
                self.assertEqual(authz.readable(conn, caller, revision), visible)
                self.assertEqual(authz.readable_revisions(conn, caller, [revision]), {revision} if visible else set())
            for operation, wire in (
                    ("search", {"query_text": needle, "consequence_class": "explanation"}),
                    ("expand", {"revision": revision, "detail": "full"}),
                    ("get_history", {"logical_id": logical, "detail": "full"}),
                    ("get_evidence", {"item": revision}),
                    ("get_context", {"scope": self.SECOND, "task_ref": needle, "detail": "index"})):
                with self.subTest(principal=direct.owner, operation=operation):
                    answer = self.send(direct, operation, **wire)
                    self.assertEqual(self.envelope(answer)["error"], None if visible else refusal)
                    if not visible:
                        self.assertIsNone(answer["result"])
                    elif operation == "search":
                        self.assertIn(revision, json.loads(answer["result"])["groups"]["exact"])
                    elif operation == "get_context":
                        items = json.loads(answer["result"])["retrieval"]["items"]
                        self.assertIn(revision, {row["revision_ref"] for row in items})
                    elif operation != "get_evidence":
                        self.assertIn(args["text"], answer["content"])
            # §§7.2, 14.6: what is not there gets the ordinary refusal, also where no scope is open to the caller.
            for operation, wire in (("get_history", {"logical_id": new_id()}), ("get_evidence", {"item": new_id()}),
                                    ("expand", {"revision": new_id()}), ("get_overview", {"scope": new_id()})):
                with self.subTest(principal=direct.owner, absent=operation):
                    self.assertEqual(self.envelope(self.send(direct, operation, **wire))["error"], OPAQUE)

        repeated = self.ok(self.owner, "capture_direct", **args)
        self.assertTrue(repeated["replayed"])
        self.assertEqual(repeated["result"]["revision_id"], revision)
        self.review(self.SECOND)
        self.assertIsNone(self.contained()[self.SECOND])
        self.assertIn(args["text"], self.expand(self.owner, revision=revision, detail="full")["content"])
        self.assertEqual(self.call(self.owner, "capture_direct", **args)["error"], "not_found_or_unauthorized")
        self.assertEqual(self.sql("SELECT revision_id FROM canonical.record WHERE home_scope = %s AND kind = 'event'",
                                  (self.SECOND,)),
                         [(revision,)])


class AcknowledgedRestore(MultipleScopes):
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
            self.assertLessEqual(set(calls), {("get", None)})      # upmsd opens the model's files at its start
            calls.clear()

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
            # No scope that the search reads can use a query vector, so no model runs, and tier A is named (§14.6).
            self.assertEqual(calls, [])
            execution = found["coverage"]["execution"]
            self.assertEqual((execution["similarity"]["status"], execution["similarity"]["reason"],
                              found["budget"]["internal_tokens"]["value"], found["absence"]), ("partial", None, 0, None))
            self.assertEqual([(part["scope"], part["part"], part["reason"]) for part in execution["skipped"]
                              if part["route"] == "similarity"],
                             [(scope, "A", "processor_ineligible") for scope in (self.scope, self.SECOND)])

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
        other, other_direct, second = self.assert_contained_direct_entries(secret)
        session, unreadable = self.mcp_server(), self.mcp_server()
        for (_, _, conn), read in ((session, True), (unreadable, False)):
            granted = self.ok(self.owner, "set_session_grant", request_id=new_id(), session_id=conn.session_id,
                              expected_revision=0, grant={**bootstrap.DEFAULT_SESSION_GRANT, "read": read})
            self.assertEqual(granted["outcome"], "committed", granted)

        # The tenant owner cannot set a session grant on the second person's scope through the API.
        self.inst.committer.internal(lambda txn: txn.insert("session_grant", {
            "scope_id": self.SECOND, "session_id": session[2].session_id, "revision_no": 1,
            "grant_rights": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}}))
        for reader, targets in ((other, (readable, tagged, absent)), (session[:2], (tagged, absent, second)),
                                (unreadable[:2], (readable, tagged, absent))):
            answers = [self.tool_expand(reader, target) for target in targets]
            self.assertEqual((answers[0][0]["error"], answers[0][1]), (OPAQUE, []))
            self.assertEqual(answers, answers[:1] * 3)                       # indistinguishable
        refused = self.call(other_direct, "expand", revision=readable, detail="full")
        self.assertEqual(self.envelope(refused["result"])["error"], OPAQUE)
        envelope, content = self.tool_expand(session[:2], readable)
        self.assertEqual((envelope["error"], content),
                         ({"error": "scope_contained", "restore_id": self.restore_id}, []))
        return other, second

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
        pending = self.undecided("permission_revision", **perm_args(self.scope, 1, "r---"))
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
class RecordedRescan(ContainedRestore):
    def test_CM8_rescan_effect_survives_failed_reply_entry(self):
        root = self.enable_archives()
        path = Path(self.archived(root))
        path.rename(path.with_suffix(".away"))
        rows = "SELECT state FROM canonical.backup_inventory"
        entries = "SELECT entry_kind, c_ref FROM canonical.release WHERE operation = 'backup_inventory'"
        frame = {"id": 7, "op": "backup_inventory", "args": {"rescan": True}}
        self.assertEqual(self.sql(rows), [("current",)])
        stopped = UpmsError("archive_failed", reason="target_unavailable")
        with patch.object(backup.Writer, "mark_unreachable", side_effect=stopped) as cut:
            self.assertEqual(self.d.dispatch(self.owner, frame), {"id": 7, **stopped.to_dict()})
        cut.assert_called_once()
        self.assertEqual((self.sql(rows), self.sql(entries)), ([("current",)], []))
        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            answer = self.d.dispatch(self.owner, frame)
            self.assertEqual(answer, {"id": 7, "error": "release_unavailable"})
        self.assertEqual((self.sql(rows), self.sql(entries)), ([("unreachable",)], []))
        answer = self.d.dispatch(self.owner, frame)
        self.assertEqual(answer["result"]["copies"][0]["state"], "unreachable")
        self.assertEqual(self.sql(entries), [("size_only", 0)])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ReconciliationReceipt(ContainedRestore):
    def test_W11_reconciliation_stands_and_the_repeat_returns_its_state(self):
        from upms import reconcile

        root = self.enable_archives()
        target, = self.sql("SELECT targets->0->>'target_id' FROM canonical.backup_config"
                           " ORDER BY revision_no DESC LIMIT 1")[0]
        self.capture_text("Synthetic reconciliation fixture.")
        self.lose_and_restore(self.archived(root))
        self.start_restored()
        self.acknowledge()
        state = "SELECT state FROM canonical.unresolved_copy WHERE restore_id = %s"
        parameters = (self.restore_id,)
        frame = {"id": 7, "op": "backup_reconcile", "args": {
            **self.authorization(), "restore_id": self.restore_id, "targets": [target]}}
        self.assertEqual(self.sql(state, parameters), [("open",)])
        stopped = UpmsError("archive_failed", reason="target_unavailable")
        with patch.object(reconcile, "_record", side_effect=stopped) as cut:
            self.assertEqual(self.d.dispatch(self.owner, frame), {"id": 7, **stopped.to_dict()})
        cut.assert_called_once()
        self.assertEqual(self.sql(state, parameters), [("open",)])

        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.d.dispatch(self.owner, frame), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.sql(state, parameters), [("reconciled",)])
        head = self.inst.logged.log.head
        self.assertEqual(self.d.dispatch(self.owner, frame),
                         {"id": 7, "result": {"restore_id": self.restore_id, "state": "reconciled"}})
        self.assertEqual(self.inst.logged.log.head, head)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class PayloadRepairReceipt(ContainedRestore):
    def test_W11_payload_repair_stands_and_the_repeat_finds_no_missing_object(self):
        from upms.objectstore import ObjectUnavailable

        revision = self.capture_text("Synthetic repair fixture.")
        path = self.archived(self.enable_archives())
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0]
        unit, digest, _ = capture.parse_payload_ref(ref)
        stored = self.inst.store.get(unit, digest)
        self.assertTrue(self.inst.store.remove(unit))
        self.inst.repairs.scan(lambda: {revision: ref})
        key, kit = (Path(self.root) / name for name in ("fixture-repair-key", "fixture-repair-kit"))
        archive._write_file(str(key), self.kit.recovery_identity.encode())
        archive._write_file(str(kit), self.kit.dumps().encode())
        frame = {"id": 7, "op": "restore_repair_payloads", "args": {
            "archive": path, "kit": str(kit), "recovery_key": str(key)}}
        with patch.object(self.inst.store, "put", side_effect=OSError("Synthetic pre-publication fault")) as cut:
            self.assertEqual(self.d.dispatch(self.owner, frame),
                             {"id": 7, "error": "payload_unavailable", "reason": "payload_io"})
        cut.assert_called_once()
        with self.assertRaises(ObjectUnavailable):
            self.inst.store.get(unit, digest)

        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.d.dispatch(self.owner, frame), {"id": 7, "error": "release_unavailable"})
        self.assertTrue(self.inst.store.get(unit, digest) == stored)
        self.assertNotIn(revision, self.inst.payload_repairs)
        self.assertEqual(self.d.dispatch(self.owner, frame), {"id": 7, "result": {"repaired": 0}})


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class RecordedOwnerReceipts(ContainedRestore):
    def test_CM8_a_resolution_a_review_and_a_backup_configuration_wait_for_their_entries(self):
        tagged, other = (self.capture_text(f"Synthetic note {n} to restrict.") for n in (1, 2))
        root = self.enable_archives()
        inventory = "SELECT state FROM canonical.backup_inventory"
        stopped = UpmsError("archive_failed", reason="target_unavailable")
        with patch.object(backup.Writer, "run", side_effect=stopped) as cut:
            self.assertEqual(self.call(self.owner, "backup_run"), {"id": 7, **stopped.to_dict()})
        cut.assert_called_once()
        self.assertEqual(self.sql(inventory), [])
        unrecorded = patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"})
        with unrecorded:                                    # the archive stands, and the next run is one of its own
            self.assertEqual(self.call(self.owner, "backup_run"), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'backup_run'"), [(0,)])
        self.assertEqual(self.sql(inventory), [("current",)])
        path = self.archived(root)
        self.assertEqual(self.sql(inventory), [("current",), ("current",)])
        aside, reissued = (self.undecided("restriction_tag", target=target, tag="restricted") for target in (tagged, other))
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        opening = "SELECT entry_kind FROM canonical.release WHERE operation = 'restore_acknowledge'"
        state = "SELECT state FROM upms_meta.restore_state WHERE restore_id = %s"
        stopped = UpmsError("forbidden", reason="reauthentication_required")
        acknowledge = {"restore_id": self.restore_id, "confirmed": True, **self.authorization()}
        with patch.object(restore, "owner_entry", side_effect=stopped) as cut:
            self.assertEqual(self.call(self.owner, "restore_acknowledge", **acknowledge), {"id": 7, **stopped.to_dict()})
        cut.assert_called_once()
        self.assertEqual(self.sql(state, (self.restore_id,)), [("closed_unproven",)])
        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(self.owner, "restore_acknowledge", **acknowledge),
                             {"id": 7, "error": "release_unavailable"})
        self.assertEqual((self.inst.restore_pending, self.sql(opening)), (None, []))         # it is open
        self.assertEqual(self.call(self.owner, "restore_acknowledge", **acknowledge),
                         {"id": 7, "error": "plan_invalid", "reason": "no_unproven_restore"})
        self.assertEqual(self.sql(state, (self.restore_id,)), [("open",)])

        def recorded(op, args, operation):
            kept = "SELECT count(*) FROM canonical.idempotency WHERE operation = %s"
            return recorded_receipt(self, lambda: self.connection("cli"), op, {**args, **self.authorization()},
                                    lambda: self.sql(kept, (operation,))[0][0])

        entries = "SELECT count(*) FROM canonical.release WHERE operation = 'restore_resolve'"
        with patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(self.owner, "restore_resolve", position=aside, **self.authorization()),
                             {"id": 7, "error": "release_unavailable"})
        self.assertIn(aside, self.inst.logged.unresolved)
        self.assertEqual(self.sql(entries), [(0,)])
        shown = self.ok(self.owner, "restore_resolve", position=aside, **self.authorization())
        self.assertEqual((shown["targets"], self.sql(entries)), ([tagged], [(1,)]))
        for position, choice in ((aside, "set_aside"), (reissued, "reissue")):
            with self.subTest("restore_resolve", choice=choice):
                with self.barrier_lines() as lines:
                    first, again = recorded("restore_resolve", {"position": position, "choice": choice, "request_id": new_id()},
                                            "restore_resolution")
                # §13.2 (Amendment 10): what is issued again is a barrier and has its times; what is set aside is none.
                self.assertEqual([(line[1], None not in line[2:]) for line in lines], [("release_unavailable", False)]
                                 if choice == "set_aside" else [("release_unavailable", True), *[("acknowledged", False)] * 2])
                self.assertEqual((first["resolution"]["outcome"], first), ("committed", again))
        self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = ANY(%s)"
                                  " ORDER BY restriction_tags", ([tagged, other],)), [([],), (["restricted"],)])
        with self.subTest("restore_review"):
            items = self.ok(self.owner, "restore_review", scope=self.scope, **self.authorization())
            first, again = recorded("restore_review", {
                "scope": self.scope, "request_id": new_id(), "restore_id": self.restore_id,
                "entries": items["permission_entries"], "language_binding": items["language_binding"],
                **{name: items[name] for name in ("eligible_processors", "default_session_grant")}}, "restore_review")
            self.assertEqual((first["outcome"], first), ("committed", again))
        with self.subTest("backup_config_set"):
            first, again = recorded("backup_config_set", {"request_id": new_id(), "targets": []}, "backup_config")
            self.assertEqual(first, again)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class UnresolvedAndContained(ContainedRestore):
    """W-38 (D4 §14.6 with Amendment 9, A8)."""

    def test_W38_a_scope_unresolved_and_contained_opens_to_the_owner_after_its_last_entry(self):
        """Two undecided entries of one scope and a committed purge."""
        text = "Synthetic note that both rules keep."
        kept, tagged, corrected, removed = (self.capture_text(text) for text in (
            text, "Synthetic note to restrict.", "Synthetic note to correct.", "Synthetic note to remove."))
        path = self.archived(self.enable_archives())
        deletion = self.drop([removed], self.owner)["deletion_id"]            # committed in the log, not yet purged
        first, second = (self.undecided(operation, **args) for operation, args in (
            ("restriction_tag", {"target": tagged, "tag": "restricted"}),
            ("correction", {"target_revision": corrected, "replacement": "Synthetic corrected note.",
                            "actor_session": None})))
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        tags = "SELECT restriction_tags FROM canonical.record WHERE revision_id = %s"

        def owner_is_refused(*positions):
            shown = self.ok(self.owner, "status").get("restore_unresolved")    # it names one entry of each scope
            self.assertIn(shown, [[{"scope_id": self.scope, "position": position}] for position in positions])
            for operation, args in (
                    ("expand", {"revision": kept, "detail": "full"}),
                    ("capture_direct", {"request_id": new_id(), "text": "Synthetic refused note."}),
                    ("correct", {"request_id": new_id(), "target_revision": kept, "replacement": "Refused."})):
                with self.subTest(operation=operation, open=positions):
                    answer = self.call(self.owner, operation, **args)
                    if "envelope" in answer.get("result", {}):
                        answer = self.envelope(answer["result"])["error"] or answer
                    self.assertEqual((answer.get("error"), answer.get("scope")), ("restore_unresolved", self.scope))

        self.assertEqual(self.contained(), {self.scope: self.restore_id})
        owner_is_refused(first, second)
        self.eventually(lambda: self.state_of(deletion) in ("purged_live", "managed_complete"),
                        "the committed purge did not finish in the closed scope")
        self.assertFalse(self.inst.store.exists(removed))

        def resolve(position, choice):
            return self.ok(self.owner, "restore_resolve", position=position, choice=choice, request_id=new_id(),
                           **self.authorization())

        self.assertEqual(self.sql(tags, (tagged,)), [([],)])
        self.assertEqual(resolve(first, "reissue")["reissue"]["outcome"], "committed")
        self.assertEqual(self.sql(tags, (tagged,)), [(["restricted"],)])
        owner_is_refused(second)

        resolve(second, "set_aside")
        self.assertFalse(self.ok(self.owner, "status").get("restore_unresolved"))
        self.assertIn(text, self.expand(self.owner, revision=kept, detail="full")["content"])
        session = self.mcp_server()[:2]
        envelope, content = self.tool_expand(session, kept)
        self.assertEqual((envelope["error"], content), ({"error": "scope_contained", "restore_id": self.restore_id}, []))
        self.review(self.scope)
        self.assertEqual(self.tool_expand(session, kept)[0]["error"]["error"], "scope_contained")
        envelope, content = self.tool_expand(self.mcp_server()[:2], kept)
        self.assertIsNone(envelope["error"])
        self.assertIn(text, "".join(content))


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class BlockedReissue(ContainedRestore):
    def test_C18_37_a_reissue_names_the_outage_at_each_step_and_goes_on(self):
        """Amendment 26 (D-237): the server ends the session of one step, and the next session opens."""
        tagged = self.capture_text("Synthetic note to restrict.")
        path = self.archived(self.enable_archives())
        position = self.undecided("restriction_tag", target=tagged, tag="restricted")
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        log, start = self.inst.logged.log, self.inst.logged.log.head
        args = {"position": position, "choice": "reissue", "request_id": new_id(), **self.authorization()}

        def child():
            return next((e.position for e in log.entries() if e.position > start and e.body["kind"] == "restriction_tag"), None)

        def applied():
            return self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s", (tagged,))[0][0]

        for name, place, reached, fields in (
                ("before its entry", "", lambda: True, {}),
                ("before its decision", "UPDATE canonical.record", child, {"pending": True}),
                ("at delivery", "SELECT split_part(b.key", child,          # the fence of what is committed
                 {"outcome": "committed", "result_available": False})):
            with self.subTest(name):
                with session_ended(self, place, reached=reached):
                    refused = self.call(self.owner, "restore_resolve", **args)
                if fields:          # the identity that the resolution gave the new request
                    fields["request_id"] = log.entry(start + 1).body["replayable_state"]["reissue_request"]
                self.assertEqual(refused, {"id": 7, "error": "payload_unavailable", "reason": "database", **fields})
                if "outcome" in fields:     # its worker completes the log without the reply
                    self.eventually(lambda: child() in log.resolved(), "the log was never completed")
                self.assertEqual((child() is not None, child() in log.resolved()), (bool(fields), "outcome" in fields))
        self.assertEqual(self.ok(self.owner, "restore_resolve", **args)["reissue"]["outcome"], "committed")
        self.assertEqual(applied(), ["restricted"])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class UnresolvedDeletionAndContained(ContainedRestore):
    """W-38 for a deletion, whose new request needs a confirmation (D4 §14.6 with Amendment 9, A8)."""

    def test_W38_a_reissued_deletion_goes_on_beside_another_open_entry(self):
        """Its preview, read again and in parts, and its confirmation pass while another entry keeps the scope closed.
        Nothing else passes (F-P36-03, F-B24-12)."""
        kept = self.capture_text("Synthetic note to keep.")
        removed = [self.capture_text(f"Synthetic note {n} to remove.") for n in range(8)]
        tagged = self.capture_text("Synthetic note to restrict.")
        path = self.archived(self.enable_archives())
        caller, committer = authz.Caller(self.ids["owner"]), self.inst.committer
        draft = deletion.preview(committer, caller, self.scope, new_id(), {"targets": removed})
        page = deletion.preview_page(self.inst.delivery, self.inst.server_key, caller, self.scope, new_id(), "fixture", {},
                                     "delete_preview", draft.result_id)
        release.begin_send(committer, page.right_id)
        release.end_send(committer, page.right_id)
        first = self.undecided("deletion_barrier", preview_id=draft.result_id, scope_id=self.scope, actor_session=None)
        second = self.undecided("restriction_tag", target=tagged, tag="restricted")
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        tag = {"target": tagged, "tag": "restricted"}

        def resolve(position, choice, request):
            return self.ok(self.owner, "restore_resolve", position=position, choice=choice, request_id=request,
                           **self.authorization())

        def refused(reply):
            if "envelope" in reply.get("result", {}):
                reply = self.envelope(reply["result"])["error"] or {}
            self.assertEqual((reply.get("error"), reply.get("scope")), ("restore_unresolved", self.scope))

        def nothing_else(request, own="restore_unresolved"):
            for operation, args in (
                    ("expand", {"revision": kept, "detail": "full"}),
                    ("capture_direct", {"request_id": new_id(), "text": "Synthetic refused note."}),
                    ("correct", {"request_id": new_id(), "target_revision": kept, "replacement": "Refused."}),
                    ("delete_preview", {"request_id": new_id(), "targets": [kept]}),
                    ("add_restriction_tag", {"request_id": new_id(), **tag}),
                    ("add_restriction_tag", {"request_id": request, **tag})):       # another kind under its identity
                with self.subTest(operation=operation):
                    refused(self.call(self.owner, operation, **args))
            ordinary = deletion.preview(self.inst.committer, caller, self.scope, new_id(), {"targets": [kept]})
            for identity, preview, code in ((request, ordinary.result_id, own),
                                            (new_id(), offer["preview_ref"], "restore_unresolved")):
                with self.subTest(preview=preview), self.assertRaises(UpmsError) as error:
                    self.inst.logged.run(principal=self.ids["owner"], request_id=identity, operation="deletion_barrier",
                                         args={"preview_id": preview, "scope_id": self.scope, "actor_session": None})
                self.assertEqual(error.exception.code, code)

        offer = resolve(first, "reissue", new_id())["reissue_confirmation"]
        self.assertEqual({item["revision_id"] for item in json.loads(offer["page"]["result"])["items"]}, set(removed))
        for step in ("begin_send", "end_send"):
            self.ok(self.owner, step, right_id=offer["page"]["right_id"])
        nothing_else(offer["request_id"])
        session = self.connection("mcp")
        self.ok(session, "session_open", request_id=new_id(), integration={"name": "codex", "build": "t"})
        self.assertEqual(self.envelope(self.ok(session, "delete_preview", preview_ref=offer["preview_ref"]))["error"], OPAQUE)
        with self.subTest("the binding"), closing(psycopg.connect(self.inst.core_conninfo)) as conn:
            logged, committer = self.inst.logged, self.inst.committer
            reference, request = offer["preview_ref"], offer["request_id"]
            self.assertEqual(logged._reissued(caller.principal, request, "deletion_barrier"), self.scope)
            self.assertIsNone(logged._reissued(new_id(), request, "deletion_barrier"))
            self.assertEqual(logged.reissued_preview(conn, reference, caller), self.scope)
            self.assertIsNone(logged.reissued_preview(conn, reference, authz.Caller(caller.principal, session.session_id)))
            other = new_id()
            with patch.dict(committer.contained, {other: second}), self.assertRaises(UpmsError) as error:
                release._check_open(conn, committer, [self.scope, other], caller, reference)
            self.assertEqual(error.exception.fields["scope"], other)
            conn.execute("UPDATE canonical.result_record SET operation = 'deletion_cancel' WHERE result_id = %s", (reference,))
            self.assertIsNone(logged.reissued_preview(conn, reference, caller))        # and nothing is kept

        pages, more = [], {}
        while not pages or "continuation_token" in pages[-1]:
            out = self.send(self.owner, "delete_preview", preview_ref=offer["preview_ref"], max_content=600, **more)
            self.assertIsNone(self.envelope(out)["error"])
            pages.append(json.loads(out["result"]))
            more = {"continuation_token": pages[-1].get("continuation_token")}
        self.assertGreater(len(pages), 1)
        self.assertEqual({item["revision_id"] for page in pages for item in page["items"]}, set(removed))
        done = self.envelope(self.ok(self.owner, "delete_confirm", request_id=offer["request_id"],
                                     confirmation_token=pages[-1]["confirmation_token"]))
        self.assertIsNone(done["error"])
        self.assertEqual(done["result"]["status"], "serving_blocked")
        self.assertEqual({ref for ref, in self.sql("SELECT logical_or_revision_id FROM canonical.tombstone WHERE request_id = %s",
                                                   (done["result"]["deletion_id"],))}, set(removed))
        self.eventually(lambda: self.state_of(done["result"]["deletion_id"]) in ("purged_live", "managed_complete"),
                        "the reissued deletion was not purged in the closed scope")
        nothing_else(offer["request_id"], "idempotency_conflict")        # its identity is used now
        self.assertEqual(self.ok(self.owner, "status")["restore_unresolved"], [{"scope_id": self.scope, "position": second}])

        with self.subTest("a resolution without its disposition opens nothing"):
            logged, again = self.inst.logged, new_id()
            with (patch.object(logged.committer, "commit_bound", side_effect=Crash("before the commit")),
                  self.assertRaises(Crash)):
                logged.run(principal=self.ids["owner"], request_id=again, operation="restore_resolution",
                           args={"position": second, "choice": "reissue"})
            allocated = logged.log.entry(logged.log.head).body["replayable_state"]["reissue_request"]
            refused(self.call(self.owner, "add_restriction_tag", request_id=allocated, **tag))
            self.assertEqual(resolve(second, "reissue", again)["reissue"]["outcome"], "committed")
        self.assertFalse(self.ok(self.owner, "status").get("restore_unresolved"))
        self.assertIn("Synthetic note to keep.", self.expand(self.owner, revision=kept, detail="full")["content"])
        self.assertEqual(self.envelope(self.ok(self.owner, "expand", revision=removed[0], detail="full"))["error"], OPAQUE)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ArchiveRoundTrip(ContainedRestore):
    """TE-02 with Amendment 4 point 8 (D-214): a real archive, a lost machine and the restored instance."""

    def answered(self, server, out, operation, **args):
        """The same call again while a busy host's read is cut, or its continuation is refused with the
        token kept (D4 §11.3): neither names another way on."""
        for _ in range(40):
            env, body, text = self.tool(server, out, operation, **args)
            if args.get("continuation_token") and (env["error"] or {}).get("reason") == "incomplete":
                time.sleep(0.25)
                continue
            if body is None or not body["partial"]:
                return env, body, text
            self.assertTrue(body["stale"])      # each answer that is thrown away said what it was (D4 §11.3)
            self.assertEqual((body["consistency_token"], body["continuation_token"]), (None, None))
            self.assertTrue(all(line["stale"] and line["partial"] for line in body["lines"]))
            time.sleep(0.25)
        self.fail("every read was cut")

    def whole(self, *call, **args):
        return self.answered(*call, **args)[1:]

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
                # A read whose 200 ms ran out is partial, with no current token and no next page (D4 §11.3).
                with patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
                    _, cut, _ = self.tool(server, out, operation, **args)
                self.assertEqual((cut["stale"], cut["partial"], cut["lines"], cut["consistency_token"],
                                  cut["continuation_token"]), (True, True, [], None, None))
                found = []
                while not found:                                    # the hub can take more than one page
                    body, text = self.whole(server, out, operation, **args)
                    found = [line for line in body["lines"] if line.get("revision_id") == self.decided]
                    args = {"level": "L1", "continuation_token": body["continuation_token"]}
                    self.assertTrue(found or body["continuation_token"], "no page has the decision")
                line, = found
                self.assertEqual((line["kind"], line["status"], line["recorded"], line["decision"]["status"]),
                                 ("decision", "open", True, "recorded"))
                self.assertIn(self.author, line["author"])
                rendered, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
                self.assertIn("] recorded · decided by " + self.ids["owner"], rendered)
                self.assertIn('"kind":"decision"', rendered)
                self.assertIn(self.author, rendered)
        body, text = self.whole(server, out, "get_context", task_ref=self.task)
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

    def counted_search(self, **args):
        server, wire = self.reader
        reply = self.rpc(server, wire, "tools/call", {"name": "upms_search", "arguments": args})
        header, payload, text = [part["text"] for part in reply["result"]["content"]]
        env, body = json.loads(header), json.loads(payload)
        size = sum(2 * self.sizer.count(json.dumps(value, ensure_ascii=False))     # quoted in both parts
                   for item in body["items"] for value in (item["excerpt"], item.get("original_excerpt"))
                   if value is not None)
        self.assertEqual(env["sizes"]["content_ref"], size)
        self.assertEqual(env["sizes"]["structure_ref"], self.sizer.count(payload) + self.sizer.count(text) - size)
        return size, body, text

    def assert_bounds(self):
        """On the restored instance: the bound that fits, and one just too small."""
        server, out = self.reader
        marks = {self.commitment: ("commitment", "fulfilled"), self.decided: ("decision", "open"),
                 self.rendered: ("interpretation", "unconfirmed")}
        size, _, _ = self.counted_search(query_text=self.needle)
        for bound in (size, size - 1):
            fits, found, args = bound == size, [], {"query_text": self.needle}
            with self.subTest(operation="search", fits=fits):
                while args:                                        # its rule: a smaller page and a continuation
                    self.assertLess(len(found), 4, "the search does not end")
                    cost, body, text = self.counted_search(max_content=bound, **args)
                    self.assertLessEqual(cost, bound)
                    for item in body["items"]:
                        ref = item["revision_ref"]
                        if ref == self.rendered:
                            self.assertEqual(item["interpretation"], "interpretation, unconfirmed")
                            self.assertIn(f"[record {self.source} span 0;", text)
                            self.assertIn("via rendering_insertion", text)
                            self.assertIn("; interpretation unconfirmed]", text)
                        else:
                            self.assertIn(f"[record {ref} {' '.join(marks[ref])}", text)
                            if ref == self.decided:
                                self.assertEqual(item["decision"]["status"], "recorded")
                                self.assertIn("Decision status: recorded.", text)
                    self.assertEqual(len(body["items"]), len({item["revision_ref"] for item in body["items"]}))
                    self.assertEqual(text.count("[record "), len(body["items"]))
                    found.append({item["revision_ref"]: (item["modality"], item["act_state"]) for item in body["items"]})
                    args = {"continuation_token": body["continuation_token"]} if body["continuation_token"] else None
                self.assertEqual((found[0] == marks, len(found) == 1), (fits, fits))
                self.assertCountEqual([ref for page in found for ref in page], marks.keys())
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
                    self.assert_notice_alone(page, body, text)
                    call, = page["next_calls"]
                    self.assertEqual((call["tool"], call["args"]["revision"]), ("upms_expand", self.decided))
        self.assert_hub_bounds()

    def assert_notice_alone(self, env, body, text):
        """No line fits: the notice and the way on, and nothing of the line (Amendment 16, Text C)."""
        self.assertEqual((env["status"], body["lines"], body["continuation_token"]), ("budget_limited", [], None))
        for form in (body["notice"], text):
            self.assertIn("A status change or conflict that you cannot read may also exist.", form)
        for hidden in (self.decided, "reported progress", "decided by", "[record "):
            self.assertNotIn(hidden, json.dumps(body) + text)

    def assert_hub_bounds(self):
        """Each next bound is just below what the last first page took, until the marked line leaves that page.
        The overview's own rule is then the next page, the checkpoint's the notice alone with a way on."""
        server, out = self.reader

        def checked(line, text):
            shown, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
            if line.get("revision_id") == self.decided:
                self.assertEqual((line["kind"], line["status"], line.get("recorded"), line["decision"]["status"]),
                                 ("decision", "open", True, "recorded"))
                self.assertIn(self.author, line["author"])
                self.assertIn("] recorded · decided by " + self.ids["owner"], shown)
                self.assertIn('"kind":"decision"', shown)
                self.assertIn('"status":"open"', shown)
                self.assertIn(self.author, shown)
            else:
                self.assertEqual((line["kind"], line["status"]), ("task_checkpoint", "open"))
                work, = line["checkpoint"]["confirmed_work"]
                self.assertEqual((work["text"], work["status"]), ("reported progress", "claimed by session:" + self.author))
                self.assertIn("reported progress", shown)
                self.assertIn("claimed by session:" + self.author, shown)

        bound, handles, onfirst = None, None, True
        while onfirst:
            pages, args = [], {"level": "L1", "task_ref": f"bounds {bound} {self.task}", "max_content": bound}
            while args:
                self.assertLess(len(pages), 8, "the overview does not end")
                env, body, text = self.answered(server, out, "get_overview", **args)
                self.assertIsNone(env["error"])
                self.assertIsNotNone(body, "a page holds no line")
                self.assertLessEqual(env["sizes"]["content_ref"], bound or env["bounds"]["class_limit"])
                for line in body["lines"]:
                    if line["kind"] in ("decision", "task_checkpoint"):
                        checked(line, text)
                pages.append((env["sizes"]["content_ref"], body["lines"]))
                args = body["continuation_token"] and {**args, "continuation_token": body["continuation_token"]}
            served = [line["handle"] for _, lines in pages for line in lines]
            onfirst = self.decided in [line.get("revision_id") for line in pages[0][1]]
            if handles is None:
                handles = served
                self.assertTrue(onfirst, "the class limit holds the marked line")
            self.assertEqual(served, handles)
            bound = pages[0][0] - 64                               # its tokens are random, by a few
        self.assertIn(self.decided, [line.get("revision_id") for _, lines in pages[1:] for line in lines])

        bound, fitted = None, 0
        while True:
            env, body, text = self.answered(server, out, "get_context", task_ref=self.task, max_content=bound)
            self.assertIsNone(env["error"])
            if not body["lines"]:
                break
            fitted += 1
            self.assertLess(fitted, 12, "no bound is too small")
            self.assertLessEqual(env["sizes"]["content_ref"], bound or env["bounds"]["class_limit"])
            checked(body["lines"][0], text)                         # first and whole (D4 §10.8, Amendment 2)
            bound = (bound or env["bounds"]["class_limit"]) - 64
        self.assertGreater(fitted, 1)
        self.assert_notice_alone(env, body, text)
        call, = env["next_calls"]
        self.assertEqual((call["tool"], call["args"]["task_ref"]), ("upms_get_context", self.task))
        # The smaller layer is titles and headings (D4 §10.8). It names no author, in the JSON or in the text;
        # whether TE-02's "a shorter form keeps the same marks" asks for one there is reported, not decided here.
        _, body, text = self.answered(server, out, "get_context", **call["args"])
        line = body["lines"][0]
        self.assertEqual((line["kind"], line["status"]), ("task_checkpoint", "open"))
        self.assertIn("confirmed_work", line["headings"])
        shown, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
        self.assertIn('"status":"open"', shown)
