"""D4 0.86 §§6.2, 10.5, 12.1, 12.6, 14.4 and 15, core 6.34 §§10.4.2 and 12.7 (findings F-CI-01, F-CI-03 and F-CI-04)."""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psycopg

from upms import archive, cli, coordination, crypto, daemon, reads, restore_command
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_archive_ops, test_contained_restore_db, test_deletion
from .test_daemon import make_config

WITHOUT = "Without it no archive under its recovery key can be restored."
DELETED = "result_content_deleted"


def holders(case, word):
    """(table, identity) of each row of the store that holds ``word``: in the clear, or sealed under its unit's key."""
    found, sealed = set(), (("result_record", "result_id", "result"), ("key_registry_entry", "revision_id", "registry"),
                            ("coordination", "revision_id", "coordination"), ("plan", "plan_id", "plan"))
    with psycopg.connect(case.super_dsn, autocommit=True) as conn:
        for schema, table in conn.execute("SELECT schemaname, tablename FROM pg_tables"
                                          " WHERE schemaname IN ('canonical', 'serving', 'upms_meta')").fetchall():
            if conn.execute(f"SELECT 1 FROM {schema}.{table} x WHERE to_jsonb(x)::text ~ %s LIMIT 1",
                            (f"{word}|{word.encode().hex()}",)).fetchone():
                found.add((table, None))
        for table, column, purpose in sealed:
            for unit, data, key, version, wrapped, wrapper in conn.execute(
                    f"SELECT t.{column}, t.sealed, i.key_id, i.key_version, i.wrapped_key, i.scope_key_ref"
                    f" FROM canonical.{table} t JOIN canonical.key_inventory i ON i.subject_ref = t.{column}"
                    " AND i.key_kind = 'unit_data' WHERE t.sealed IS NOT NULL AND length(i.wrapped_key) > 0").fetchall():
                opened = crypto.open_sealed(case.inst.committer.unwrap(key, version, unit, bytes(wrapped), wrapper),
                                            case.tenant, unit, purpose, bytes(data))
                if word in opened.decode():
                    found.add((table, unit))
    return found


class OfferEnds(test_deletion.DeletionFixture):
    """§6.2: deleting content that a result record shows deletes it from the record too."""

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        self.word = "quagga" + new_id()
        self.direct("a record that stays")

    def used(self, key=None, choice=None, **fields):
        """One offer and the write that used it: (offer, revision, key)."""
        label = f"stable of the {self.word}"
        args, offer = self.offer(self.owner, key=key or label, **fields)
        env = self.write(args, offer, choice or {"new": {"label": label, "language": "en"}}, self.owner)
        self.assertIsNone(env["error"], env)
        return offer["offer_id"], env["result"]["revision_id"], env["result"]["key_id"]

    def gone(self, *refs):
        """Deletes ``refs`` and returns the status once the purge has ended."""
        identity = self.drop(list(refs), self.owner)["deletion_id"]
        self.finish_purge(identity)
        status = self.status(identity, self.owner)
        self.assertEqual(status["state"], "managed_complete")
        self.assertIn(("result_records", "complete"), [(s["surface"], s["state"]) for s in status["surfaces"]])
        return status

    def related(self, offer):
        (refs, sealed), = self.sql("SELECT related_revisions, sealed IS NOT NULL FROM canonical.result_record"
                                   " WHERE result_id = %s", (offer,))
        return set(refs), sealed

    def test_p90_the_offer_of_a_write_goes_with_its_record(self):
        offer, record, key = self.used()
        self.assertEqual(holders(self, self.word), {("result_record", offer), ("key_registry_entry", key)})
        self.gone(record)
        self.assertEqual(holders(self, self.word), {("key_registry_entry", key)})
        self.gone(key)
        self.assertEqual(holders(self, self.word), set())

    def test_p90_the_offers_of_a_key_go_with_the_key(self):
        """Several offers and records for one key; the later ones name the key in each way that §12.1 has."""
        first, record, key = self.used()
        by_label, second, _ = self.used(choice={"reuse": key})
        by_id, third, _ = self.used(key={"key_id": key}, choice={"reuse": key})
        again = self.used(choice={"supersede": third})
        offers = {("result_record", ref) for ref in (first, by_label, by_id, again[0])}
        self.assertEqual({row for row in holders(self, self.word) if row[0] == "result_record"},
                         offers - {("result_record", by_id)})       # that one holds the key's identity, not its text
        self.gone(key)
        self.assertEqual({ref for ref in offers if self.related(ref[1])[1]}, set())
        self.assertEqual(holders(self, self.word), set())

    def test_p90_an_offer_that_reused_a_key_without_open_records_goes_with_the_key(self):
        """Such an offer names no similar key, so only its write says which key it is about."""
        _, record, key = self.used()
        self.assertIsNone(self.close_record(record, conn=self.owner)["error"])
        offer, second, _ = self.used(choice={"reuse": key})
        self.assertIn(("result_record", offer), holders(self, self.word))
        self.gone(key)
        self.assertEqual(self.related(offer), (set(), False))
        self.assertEqual(holders(self, self.word), set())

    def test_p90_an_offer_that_only_names_a_similar_key_goes_with_that_key(self):
        _, record, key = self.used()
        _, other = self.offer(self.owner, key=f"stables of the {self.word}")
        self.assertIn(record, [row["revision_id"] for row in other["similar_open_records"]])
        self.gone(key)
        self.assertEqual(self.related(other["offer_id"]), (set(), False))
        self.assertEqual(holders(self, self.word), set())

    def test_p90_a_refused_write_changes_nothing_and_a_second_write_counts_too(self):
        label = f"stable of the {self.word}"
        args, offer = self.offer(self.owner, key=label)
        offer_id, before = offer["offer_id"], self.related(offer["offer_id"])
        refused = self.write(args, offer, {"new": {"label": label, "language": "no language"}}, self.owner)
        self.assertEqual(refused["error"]["error"], "plan_invalid")
        self.assertEqual(self.related(offer_id), before)
        new = {"new": {"label": label, "language": "en"}}
        first = self.write(args, offer, new, self.owner)["result"]
        second = self.write(args, offer, {"reuse": first["key_id"]}, self.owner)
        self.assertIsNone(second["error"], second)
        second = second["result"]
        self.assertNotEqual(first["revision_id"], second["revision_id"])
        self.assertLessEqual({first["revision_id"], second["revision_id"], first["key_id"]}, self.related(offer_id)[0])
        self.gone(second["revision_id"])
        self.assertEqual(self.related(offer_id), (set(), False))
        self.assertEqual(holders(self, self.word), {("key_registry_entry", first["key_id"])})

    def test_p90_a_repeated_request_shows_no_deleted_label(self):
        label = f"stable of the {self.word}"
        request = {"request_id": new_id(), "kind": "commitment", "key": label, "value": "v",
                   "declarations": [{"kind": "none"}]}
        offer = json.loads(self.send(self.mcp, "record_coordination", **request)["result"])["key_offer"]
        released = self.sql("SELECT to_jsonb(r)::text FROM canonical.release r WHERE key_offer_ref = %s",
                            (offer["offer_id"],))
        self.assertTrue(released)
        self.assertNotIn(self.word, str(released))                  # an agent's receipt names identities only
        written = {**request, "request_id": new_id(), "key_offer_ref": offer["offer_id"],
                   "key_choice": {"new": {"label": label, "language": "en"}}}
        first = self.envelope(self.send(self.mcp, "record_coordination", **written))["result"]
        repeated = self.envelope(self.send(self.mcp, "record_coordination", **written))["result"]
        self.assertEqual(repeated["revision_id"], first["revision_id"])
        self.gone(first["revision_id"], first["key_id"])
        for name, wire in (("offer", request), ("write", written),
                           ("page", {"offer_ref": offer["offer_id"]})):
            with self.subTest(name):
                self.assertNotIn(self.word, json.dumps(self.send(self.mcp, "record_coordination", **wire)))
        self.assertEqual(holders(self, self.word), set())

    def test_p90_the_first_write_takes_the_reserved_identities(self):
        label = f"stable of the {self.word}"
        args, offer = self.offer(self.owner, key=label)
        before, _ = self.related(offer["offer_id"])
        written = self.write(args, offer, {"new": {"label": label, "language": "en"}}, self.owner)["result"]
        self.assertIn(written["revision_id"], before)       # an archive from before the write names what it created
        self.assertIn(written["key_id"], before)

    def test_p90_an_older_offer_without_reserved_identities_still_takes_its_write(self):
        self.assertTrue(coordination._reserved(None, {}, "record"))
        with psycopg.connect(self.super_dsn) as conn:
            _, record, key = self.used()
            fresh = new_id()
            offer = {"reserved": {"record": record, "key": fresh}}
            self.assertNotEqual(coordination._reserved(conn, offer, "record"), record)
            self.assertEqual(coordination._reserved(conn, offer, "key"), fresh)


@unittest.skipUnless(test_contained_restore_db.PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class OfferInAnArchive(test_contained_restore_db.ContainedRestore):
    finish_purge, drop = test_deletion.DeletionFixture.finish_purge, test_deletion.DeletionFixture.drop

    def test_p90_an_archive_between_the_offer_and_the_write_loses_the_label_at_replay(self):
        """The archive holds the offer and neither the record nor the key, which the surviving log deletes."""
        word = "quagga" + new_id()
        label = f"stable of the {word}"
        args, offer = self.offer(self.owner, key=label)
        path = self.archived(self.enable_archives())
        written = self.write(args, offer, {"new": {"label": label, "language": "en"}}, self.owner)["result"]
        self.finish_purge(self.drop([written["revision_id"], written["key_id"]], self.owner)["deletion_id"])
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination"), [(0,)])
        self.eventually(lambda: self.sql("SELECT sealed IS NULL FROM canonical.result_record WHERE result_id = %s",
                                         (offer["offer_id"],)) == [(True,)], "the restored offer kept its text")
        self.assertEqual(holders(self, word), set())
        with psycopg.connect(self.super_dsn) as conn:               # and nothing takes a deleted identity again
            reserved = {"reserved": {"record": written["revision_id"]}}
            self.assertNotEqual(coordination._reserved(conn, reserved, "record"), written["revision_id"])


@unittest.skipUnless(test_contained_restore_db.PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class RetryAfterARestore(test_contained_restore_db.ContainedRestore):         # a restore ends the server of its class
    def test_p90_a_write_after_a_restore_takes_no_identity_of_the_lost_write(self):
        """RETRY-1: a retry after a cut before the write is a new request. D4 §5.1: no identity is used again."""
        label = f"stable of the quagga {new_id()}"
        args, offer = self.offer(self.owner, key=label)
        path = self.archived(self.enable_archives())
        choice = {"new": {"label": label, "language": "en"}}
        lost = self.write(args, offer, choice, self.owner)["result"]
        self.lose_and_restore(path, copied_log=Path(self.cfg.local_log).read_bytes())
        self.start_restored()
        self.acknowledge()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination"), [(0,)])
        again = self.write(args, offer, choice, self.owner)["result"]
        self.assertFalse({lost["revision_id"], lost["key_id"]} & {again["revision_id"], again["key_id"]})


class KeyInSearch(test_deletion.DeletionFixture):
    """Core §10.4.2 item 1: an item says why it matched. §12.1: the key is what a coordination record is about."""

    def test_p90_a_record_found_by_its_key_shows_the_key(self):
        word = "quagga" + new_id()
        record = self.create(self.mcp, key=f"{word} gate", value="closed until May")
        note = self.direct(f"the {word} was seen")
        public = {"key_id": record["key_id"], "labels": {"en": f"{word} gate"}}
        for detail in ("index", "excerpt", "full"):
            with self.subTest(detail):
                out = self.send(self.mcp, "search", query_text=f"{word} gate", detail=detail, consequence_class="recall")
                items = {item["revision_ref"]: item for item in json.loads(out["result"])["items"]}
                self.assertEqual(items[record["revision_id"]].get("key"), public)
                self.assertIn("Key: " + coordination.render({"labels": public["labels"]}), out["content"])
                self.assertNotIn("key", items.get(note, {}))
                shown, = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id = %s",
                                  (self.envelope(out)["release_record_ref"],))[0]
                self.assertIn(record["key_id"], shown)              # its revision: a barrier on the key revokes the answer

    def test_p90_answers_with_long_keys_keep_their_bounds(self):
        """§10.10: the excerpts are the memory text; the key is in the rest, which has its own limit. Every record comes."""
        word, count = "quagga" + new_id(), self.inst.delivery.sizer.count
        records = {self.create(self.mcp, key=f"{word} {number} ".ljust(256, "x"), value="closed")["revision_id"]
                   for number in range(3)}
        for cls in ("orientation", "recall"):
            with self.subTest(cls):         # one such item is over orientation's limit, so the answer offers a larger class
                found, args = [], {"query_text": word, "consequence_class": cls}
                while args:
                    out = self.send(self.mcp, "search", **args)
                    env, body = self.envelope(out), json.loads(out["result"])
                    items = body["items"]
                    memory = sum(2 * count(coordination.render(item["excerpt"])) for item in items)
                    self.assertEqual(env["sizes"]["content_ref"], memory)
                    self.assertEqual(env["sizes"]["structure_ref"], count(out["result"]) + count(out["content"]) - memory)
                    self.assertLessEqual(env["sizes"]["structure_ref"], env["bounds"]["structure_limit"])
                    self.assertTrue(all(item["key"]["labels"]["en"].startswith(word) for item in items))
                    found += [item["revision_ref"] for item in items]
                    args = (env["next_calls"][0]["args"] if not items else
                            {"continuation_token": body["continuation_token"]} if body["continuation_token"] else None)
                self.assertCountEqual(found, records)

    def test_p90_a_record_whose_key_the_caller_may_not_read_shows_no_key(self):
        word = "quagga" + new_id()
        record = self.create(self.mcp, key=f"{word} gate", value=f"{word} closed")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                 (record["key_id"],))
        out = self.send(self.mcp, "search", query_text=word, consequence_class="recall")
        self.assertEqual(json.loads(out["result"])["items"], [])
        self.assertNotIn(f"{word} gate", out["result"] + out["content"])


class KitText(unittest.TestCase):
    def test_p90_the_kit_states_both_facts_and_an_older_kit_still_reads(self):
        kit, _ = archive.generate_kit(new_id())
        text = kit.dumps()
        self.assertIn("With an archive of this instance it opens every record in it.", text)
        self.assertEqual(text.count(WITHOUT + "\n"), 1)
        self.assertEqual(archive.Kit.parse(text), kit)
        older = text.replace(WITHOUT + "\n", "")
        self.assertNotIn("Without", older)
        self.assertEqual(archive.Kit.parse(older), kit)


class StatementAfterChange(test_archive_ops.ArchiveDeletion):
    """Core §12.7: the protection statement comes with every enable or disable."""

    def run_backup(self, action, **fields):
        direct, out, err = self.connection("cli"), io.StringIO(), io.StringIO()
        client = SimpleNamespace(call=lambda op, **args: self.ok(direct, op, **args))
        auth = {"credential": self.secret["owner"].hex(), "reason": "fixture"}

        def code(_):
            return err.getvalue().rsplit("confirmation: ", 1)[1].split()[0]
        with patch.object(cli, "_backup_authorization", return_value=auth), patch("builtins.input", code), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(cli._backup(client, SimpleNamespace(action=action, reason="fixture", **fields)), 0)
        self.assertNotIn(auth["credential"], out.getvalue() + err.getvalue())
        return json.loads(out.getvalue()), err.getvalue(), self.ok(direct, "backup_status")

    def test_p90_enable_and_disable_print_the_statement_as_it_is_afterwards(self):
        self.addCleanup(self.clear_backup_targets)
        for action, fields in (("enable", {"target_settings": [json.dumps(self.local())]}),
                               ("disable-replica", {}), ("disable", {})):
            with self.subTest(action):
                printed, told, status = self.run_backup(action, **fields)
                self.assertIn("protection", printed)
                statement = printed["protection"]
                self.assertEqual(statement["configuration"], status["configuration"])
                self.assertEqual(statement["configuration"]["revision_no"], printed["revision_no"])
                self.assertEqual(bool(statement["configuration"]["targets"]), action != "disable")
                self.assertEqual((statement["mode"], statement["would_lose"]), (status["mode"], status["would_lose"]))
                self.assertEqual(WITHOUT in told, action == "enable")


class StatementWords(unittest.TestCase):
    def test_p90_a_change_stays_reported_when_the_statement_cannot_be_read(self):
        for lost in (UpmsError("payload_unavailable"), ConnectionError("gone"), cli.ProtocolError("cut")):
            with self.subTest(type(lost).__name__):
                client, out, err = Mock(), io.StringIO(), io.StringIO()
                client.call.side_effect = [{"revision_no": 4}, lost]
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    try:
                        code = cli._set_backup(client, new_id(), {"targets": []})
                    except (UpmsError, OSError) as error:
                        code = type(error).__name__
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(out.getvalue()), {"revision_no": 4})
                self.assertIn("The change is saved.", err.getvalue())
                self.assertNotIn("--request-id", err.getvalue())    # nothing of the change is open

    def restored(self, root, running, statement):
        """The order of the steps of a restore over an existing instance, up to its safety archive."""
        cfg, steps, out, err = make_config(root, "fixture"), [], io.StringIO(), io.StringIO()
        Path(cfg.data_dir).mkdir()

        def step(name, result=None):
            def call(*args, **kwargs):
                steps.append((name, bool(out.getvalue())))
                if isinstance(result, Exception):
                    raise result
                return result
            return call
        stopped = UpmsError("plan_invalid")
        lease = UpmsError("restore_incomplete", reason="instance_running") if running else None

        class Live:
            __enter__, __exit__ = lambda self: self, lambda *_: None
            call = staticmethod(lambda op, **_: step(op, stopped if op == "restore_prepare_live" else statement)())
        instance = Mock(core_conninfo="", protection=step("backup_status", statement))
        instance.committer.disk.monitoring = contextlib.nullcontext
        with contextlib.ExitStack() as stack:
            for patched in (
                    patch.object(restore_command, "restore_lease", side_effect=lease or (lambda _: contextlib.nullcontext())),
                    patch.object(restore_command.gateb_entry, "temporary_parent", return_value=root),
                    patch.object(restore_command, "_live_proof", step("credential", "00")),
                    patch.object(restore_command.Client, "from_places", return_value=Live()),
                    patch.object(daemon, "pg_running", return_value=True), patch.object(daemon, "Instance", return_value=instance),
                    patch.object(restore_command.credentials, "server_key"),
                    patch.object(restore_command.restore, "owner_entry"),
                    patch.object(reads, "read_snapshot", lambda _: contextlib.nullcontext()),
                    patch.object(restore_command, "guard_archive", step("safety archive", stopped)),
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
                stack.enter_context(patched)
            with self.assertRaises(UpmsError):
                restore_command._run_archive(cfg, SimpleNamespace(test=False, reason="fixture"), root, lambda _: None,
                                             source=Mock(manifest={"cut": 1}))
        return steps, out.getvalue(), err.getvalue()

    def test_p90_a_restore_over_an_instance_shows_its_statement_before_it_changes(self):
        statement = {"mode": "fixture", "would_lose": "fixture"}
        for running, order in ((True, ["backup_status", "credential", "restore_prepare_live"]),
                               (False, ["credential", "backup_status", "safety archive"])):
            for answer in (statement, UpmsError("payload_unavailable")):
                with self.subTest(running=running, readable=answer is statement), tempfile.TemporaryDirectory() as root:
                    steps, out, err = self.restored(root, running, answer)
                    self.assertEqual([name for name, _ in steps], order)
                    self.assertEqual(steps[-1][1], answer is statement)         # printed before the last step
                    if answer is statement:
                        self.assertEqual((json.loads(out), err), ({"protection": statement}, ""))
                    else:
                        self.assertIn("could not be read", err)


for case, base in ((OfferEnds, test_deletion.DeletionFixture), (KeyInSearch, test_deletion.DeletionFixture),
                   (StatementAfterChange, test_archive_ops.ArchiveDeletion)):
    for name in dir(base):
        if name.startswith("test"):
            setattr(case, name, None)               # the fixture's own tests run where they stand
del case, base, name                                # a module's names are searched for tests


if __name__ == "__main__":
    unittest.main()
