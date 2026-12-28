"""D-245 and D-247 amendment witnesses for P96."""
import json
from contextlib import ExitStack, contextmanager, nullcontext, redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from psycopg.types.json import Jsonb

from upms import analyzer, archive, authz, capture, cli, crypto, deletion, lexical, mcp, protocol, reads, release, rendering, resources
from upms import restore
from upms import restore_command, sessions
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations

from . import test_bulk_delay_db, test_deletion, test_increment11e_db, test_increment16c7_db, test_p82, test_restore, test_session_capture
from . import test_skeleton


WARNING = "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back."
RESTRICTED = "restricted: text not shown"
SEARCH_WORDS = ("UPMS also stores the words of searches. They may repeat this content, and nothing clears them yet. "
                "Names once proposed for coordination records, and old task names, may stay too. Backups may hold all of these.")
PILOT_WARNING = ("This store is beyond its pilot limit. Searches may be slower or incomplete, "
                 "and a restore may take longer. Have UPMS tested for this size before it grows further.")


class Owner(TestCase):
    def test_p99_agent_tool_schema_offers_no_restriction_tags(self):
        # W-111 1d: every tagged agent write is refused.
        for tool in mcp.TOOLS:
            with self.subTest(tool=tool["name"]):
                self.assertNotIn("restriction_tags", tool["inputSchema"]["properties"])

    def test_W111_cli_requires_yes(self):
        data = {"target": new_id(), "tag": "fixture"}
        question = {**data, "warning": WARNING + " You can still delete the record.",
                    "confirmation_token": "example token"}
        for tty, answer, flag, commits in (
                (True, "yes", [], True), (True, "no", [], False), (True, EOFError(), [], False),
                (False, "", [], False), (False, "", ["--yes"], True)):
            with self.subTest(tty=tty, answer=answer, flag=flag):
                client = Mock(hello={})
                client.call.side_effect = [question, {"outcome": "committed"}]
                output = StringIO()
                prompt = {"side_effect": answer} if isinstance(answer, Exception) else {"return_value": answer}
                with (patch.object(cli.config, "load"), patch.object(cli, "_client", return_value=nullcontext(client)),
                      patch.object(cli.terminal, "read", return_value=(json.dumps(data), None)),
                      patch.object(cli.terminal, "answer", **prompt) as ask,
                      redirect_stderr(output), redirect_stdout(StringIO()),
                      patch.object(cli.sys.stdin, "isatty", return_value=tty),
                      patch.object(cli.sys.stdout, "isatty", return_value=tty)):
                    cli.main(["--config", "fixture", "add-restriction-tag", *flag])
                self.assertIn(WARNING, output.getvalue())
                self.assertIn(data["target"], output.getvalue())
                self.assertIn(data["tag"], output.getvalue())
                self.assertEqual(client.call.call_count, 1 + commits)
                self.assertEqual(ask.call_count, int(tty))
                self.assertEqual(client.call.call_args_list[0].args, ("restriction_tag_question",))
                if commits:
                    self.assertEqual(client.call.call_args.kwargs["confirmation_token"], "example token")

    def test_W42_W100_remote_folder_and_fixed_warning(self):
        cases = {
            "upms-test-20261227T201000Z-11111111.upmsarc": (4, "2026-12-27T20:10:00+00:00"),
            "upms-test-20261227T200500Z-22222222.upmsarc": (5, "2026-12-27T20:05:00+00:00"),
            "upms-test-20261227T200300Z-33333333.upmsarc": (5, "2026-12-27T20:03:00+00:00"),
        }
        damaged = "upms-test-20261227T202000Z-44444444.upmsarc"
        fetched = []

        def fetch(name, path):
            fetched.append(name)
            Path(path).write_text(name)

        def validate(local, kit, opened, *, pg_bin):
            from upms.errors import UpmsError
            name = Path(local).read_text()
            if name == damaged:
                raise UpmsError("archive_failed")
            cut, created_at = cases[name]
            root = Path(opened) / "members"
            root.mkdir(parents=True)
            return SimpleNamespace(root=str(root), manifest={"cut": cut, "created_at": created_at})

        from tempfile import TemporaryDirectory
        target = SimpleNamespace(names=lambda: [*cases, damaged, "another-file"], fetch=fetch)
        folder = "fixture:archive-folder"
        cfg = SimpleNamespace(pg_bin="fixture")
        self.assertTrue(restore_command._is_folder(folder))
        with (TemporaryDirectory() as work, redirect_stdout(StringIO()) as output,
              patch.object(restore_command, "_offer_work", return_value=nullcontext(work)),
              patch.object(restore_command, "_read_kit"),
              patch.object(restore_command, "_remote_folder", return_value=nullcontext(target)) as remote,
              patch.object(archive, "validate", side_effect=validate)):
            found = restore_command._discover(cfg, SimpleNamespace(archive=folder))
        self.assertEqual(found, folder + "/upms-test-20261227T200500Z-22222222.upmsarc")
        self.assertEqual(json.loads(output.getvalue())["rejected"], {damaged: "archive_failed"})
        self.assertEqual(set(fetched), {*cases, damaged})
        remote.assert_called_once_with(cfg, folder, work)
        self.assertIn("No other backup was searched for cleaned notes or removals.", restore.ARCHIVE_WARNING)


class Deletion(test_deletion.DeletionFixture):
    def tag_question(self, owner, revision, tag):
        return self.ok(owner, "restriction_tag_question", target=revision, tag=tag)

    def tag(self, owner, revision, tag="fixture", question=None):
        question = question or self.tag_question(owner, revision, tag)
        return self.call(owner, "add_restriction_tag", request_id=new_id(), target=revision, tag=tag,
                         confirmation_token=question["confirmation_token"])

    def preview_reply(self, owner, targets, **args):
        return self.send(owner, "delete_preview", request_id=new_id(), targets=targets, **args)

    def test_p99_owner_receipts_keep_surviving_links(self):
        # D4 §12.6 and W-99. Restrict only after all links are admitted.
        owner = self.connection("cli")
        target, source = self.direct("restricted link destination"), self.direct("retained source")
        linked = self.applied_rendering(source, link=target)
        declaring = self.own("declared reference", declarations=[
            {"kind": "referent", "mention": "destination", "referent_ref": target}])
        values = test_session_capture.fields()
        values.update(confirmed_work=[{"text": "work", "evidence_refs": [target]}],
                      decision_refs=[target], obligation_refs=[target], artifact_refs=[target])
        checkpoint = self.checkpoint(values, conn=owner)["result"]["revision_id"]
        basis = self.create(conn=owner, kind="decision", decision={
            "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
            "authority_basis_ref": new_id(), "purpose": "report", "effective_interval": [None, None],
            "basis_records": [target]})["revision_id"]
        for ref in (target, checkpoint, basis):
            self.assertEqual(self.tag(owner, ref)["result"]["outcome"], "committed")
        expected = {target: "event", linked: "rendering", checkpoint: "checkpoint", basis: "coordination"}

        def metadata(items):
            return {item["revision_id"]: item["kind"] for item in items if item.get("notice") == RESTRICTED}

        draft = json.loads(self.preview_reply(owner, [target])["result"])
        self.assertEqual(metadata(draft["items"]), expected)
        self.assertIn(declaring, {item["revision_id"] for item in draft["items"]})
        self.tag(owner, target, "second")
        replay = self.inspect("delete_preview", owner, preview_ref=draft["result_id"])
        self.assertEqual(metadata(replay["items"]), expected)
        token, req = replay["confirmation_token"], new_id()
        answer = self.confirm(token, owner, req)
        self.assertIsNone(self.envelope(answer)["error"], answer)
        receipt = json.loads(answer["result"])
        self.assertEqual(metadata(receipt["restricted_records"]), expected)
        identity = receipt["deletion_id"]
        for phase in ("blocked", "purged", "restarted"):
            with self.subTest(phase=phase):
                if phase == "purged":
                    self.finish_purge(identity)
                if phase == "restarted":
                    self.restart()
                    owner = self.connection("cli")
                status = self.inspect("deletion_status", owner, deletion_id=identity)
                self.assertEqual(metadata(status["restricted_records"]), expected)
                self.assertIn(declaring, {item["revision_id"] for item in status["items"]})
                retried = self.confirm(token, owner, req)
                self.assertTrue(json.loads(retried["result"])["replayed"])
                self.assertEqual(metadata(json.loads(retried["result"])["restricted_records"]), expected)
                for connection in (self.connection("mcp"), self.connection("cli")):
                    if connection.transmitter_name == "cli":
                        connection.owner = self.ids["services"]["cli"]
                    else:
                        self.ok(connection, "session_open", request_id=new_id(),
                                integration={"name": "codex", "build": "fixture"})
                    refused = self.send(connection, "deletion_status", deletion_id=identity)
                    self.assertEqual(self.envelope(refused)["error"], {"error": "not_found_or_unauthorized"})
                self.assertEqual(self.envelope(self.send(owner, "expand", revision=linked))["error"],
                                 {"error": "not_found_or_unauthorized"})
        token, items, _ = self.preview([source], owner)
        self.assertEqual(metadata(items), {linked: "rendering"})
        removed_copy = json.loads(self.confirm(token, owner)["result"])["deletion_id"]
        if self.state_of(removed_copy) == "scheduled":
            self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() WHERE deletion_id = %s",
                     (removed_copy,))
        self.finish_purge(removed_copy)
        status = self.inspect("deletion_status", owner, deletion_id=removed_copy)
        self.assertEqual(metadata(status["restricted_records"]), {linked: "rendering"})
        self.assertNotIn(linked, {item["revision_id"] for item in status["items"]})

    def test_W125_tagged_effects_and_disclosed_counts_on_preview_receipt_and_status(self):
        owner = self.connection("cli")
        target = self.direct("tagged target")
        survivor = self.own("tagged survivor", declarations=[
            {"kind": "referent", "mention": "target", "referent_ref": target}])
        unrelated = self.direct("unrelated tagged record")
        for ref in (target, survivor, unrelated):
            self.assertEqual(self.tag(owner, ref)["result"]["outcome"], "committed")
        expected = {target: "target", survivor: "authored_descendant"}

        def check(reply, name):
            self.assertIsNone(self.envelope(reply)["error"], reply)
            data = json.loads(reply["result"])
            self.assertEqual({r["revision_id"]: r.get("effect") for r in data[name]}, expected)
            self.assertIn("Restricted records on this page: 1 go, 1 stay.", reply["content"])
            self.assertNotIn(unrelated, reply["result"])
            return data

        preview = check(self.preview_reply(owner, [target]), "items")
        req = new_id()
        for attempt in range(2):
            receipt = check(self.confirm(preview["confirmation_token"], owner, req), "restricted_records")
            self.assertEqual(receipt["replayed"], bool(attempt))
        identity = receipt["deletion_id"]
        check(self.send(owner, "deletion_status", deletion_id=identity), "restricted_records")
        saved, = self.sql("SELECT selection->'shown_restricted' FROM canonical.deletion WHERE deletion_id = %s",
                          (identity,))
        self.assertEqual({tuple(row) for row in saved[0]}, {(target, self.scope, "event"),
                                                          (survivor, self.scope, "event")})
        denied = self.send(self.mcp, "deletion_status", deletion_id=identity)
        self.assertEqual(self.envelope(denied)["error"], {"error": "not_found_or_unauthorized"})

    def _purged_survivor_fixture(self, *, scheduled):
        owner = self.connection("cli")
        target, source = self.direct("disposal target"), self.direct("surviving source")
        copy = self.applied_rendering(target)
        linked = self.applied_rendering(source, link=target)
        declaration = {"kind": "referent", "mention": "target", "referent_ref": target}
        note, late = (self.own(text, declarations=[declaration]) for text in ("earlier tag", "later tag"))
        decision = self.create(conn=owner, kind="decision", decision={
            "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
            "authority_basis_ref": new_id(), "purpose": "report", "effective_interval": [None, None],
            "basis_records": [target]})["revision_id"]
        expected = {target: "target", copy: "derived", linked: "authored_descendant",
                    note: "authored_descendant", decision: "decision_basis"}
        for ref in expected:
            self.assertEqual(self.tag(owner, ref)["result"]["outcome"], "committed")
        fillers = [self.direct(f"scheduled fixture target {index}") for index in range(100)] if scheduled else []
        selection = [target, *fillers]
        token, _, _ = self.preview(selection, owner)
        request = new_id()
        receipt = json.loads(self.confirm(token, owner, request)["result"])
        self.assertEqual(receipt["status"], "scheduled" if scheduled else "serving_blocked")
        self.assertEqual(self.tag(owner, late)["result"]["outcome"], "committed")
        return owner, receipt["deletion_id"], token, request, expected, [linked, note, decision], late

    def _purge_survivors(self, owner, survivors):
        token, _, _ = self.preview(survivors, owner)
        gone = json.loads(self.confirm(token, owner)["result"])["deletion_id"]
        if self.state_of(gone) == "scheduled":
            test_deletion.DeletionCase.due(self, gone)
        self.finish_purge(gone, states=("managed_complete",))
        for ref in survivors:
            self.assertFalse(self.inst.store.exists(ref))

    @staticmethod
    def _named_effects(body):
        return {row["revision_id"]: row["effect"] for row in body.get("restricted_records", ())}

    def test_RP104_scheduled_and_cancelled_answers_keep_proved_effects_after_purge(self):
        owner, identity, token, request, expected, survivors, late = self._purged_survivor_fixture(scheduled=True)
        before = self.inspect("deletion_status", owner, deletion_id=identity)
        self.assertEqual(self._named_effects(before), {**expected, late: "authored_descendant"})
        self._purge_survivors(owner, [*survivors, late])
        item, = (item for item in self.ok(owner, "status")["scheduled_deletions"] if item["deletion_id"] == identity)
        self.assertEqual(self._named_effects(item), expected)
        self.assertEqual(item["restricted_counts"], {"go": 2, "stay": 3})
        for state in ("scheduled", "cancelled"):
            if state == "cancelled":
                self.assertEqual(self._named_effects(self.inspect(
                    "cancel_deletion", owner, deletion_id=identity, request_id=new_id())), expected)
            status = self.inspect("deletion_status", owner, deletion_id=identity)
            self.assertEqual(status["state"], state)
            self.assertEqual(self._named_effects(status), expected)
            self.assertEqual(self._named_effects(json.loads(self.confirm(token, owner, request)["result"])), expected)

        # With neither a saved role nor a surviving link, only evidenced effects can be shown.
        self.sql("UPDATE canonical.deletion SET selection = selection - 'restricted_effects' WHERE deletion_id = %s",
                 (identity,))
        known = {ref: effect for ref, effect in expected.items() if effect in ("target", "derived")}
        self.assertEqual(self._named_effects(self.inspect("deletion_status", owner, deletion_id=identity)), known)
        self.assertEqual(self._named_effects(json.loads(self.confirm(token, owner, request)["result"])), known)

    def test_RP104_blocked_purged_and_complete_answers_keep_proved_effects(self):
        owner, identity, token, request, expected, survivors, late = self._purged_survivor_fixture(scheduled=False)
        before = self.inspect("deletion_status", owner, deletion_id=identity)
        self.assertEqual(self._named_effects(before), {**expected, late: "authored_descendant"})
        controller = self.inst.purge
        cooling = controller._cooling
        with patch.object(controller, "_cooling", side_effect=lambda queue: [*cooling(queue), identity]):
            self._purge_survivors(owner, [*survivors, late])
        for state in ("serving_blocked", "purged_live", "managed_complete", "complete"):
            if state == "purged_live":
                with patch.object(controller, "_retire"):
                    self.finish_purge(identity, states=(state,))
            elif state == "managed_complete":
                self.finish_purge(identity, states=(state,))
            if state == "complete":
                self.attest_outside(identity, owner)
            status = self.inspect("deletion_status", owner, deletion_id=identity)
            self.assertEqual(status["state"], state)
            self.assertEqual(self._named_effects(status), expected)
            self.assertEqual(self._named_effects(json.loads(self.confirm(token, owner, request)["result"])), expected)

    def test_RP104_deletion_status_omits_the_release_of_a_now_hidden_target(self):
        owner = self.connection("cli")
        hidden, visible = self.direct("later withheld"), self.direct("readable target")
        self.direct("kept")
        sent = [self.envelope(self.send(owner, "expand", revision=ref))["release_record_ref"]
                for ref in (hidden, visible)]
        self.assertEqual(self.tag(owner, hidden)["result"]["outcome"], "committed")
        token, _, _ = self.preview([hidden, visible], owner)
        identity = json.loads(self.confirm(token, owner)["result"])["deletion_id"]
        for purged in (False, True):
            if purged:
                self.finish_purge(identity)
            releases = {row["release_id"] for row in self.inspect("deletion_status", owner, deletion_id=identity)["releases"]}
            self.assertNotIn(sent[0], releases)
            self.assertIn(sent[1], releases)

    def test_p99_selector_reports_restricted_effects_without_choosing_them(self):
        # D4 §12.6. The tag selector can choose only ordinarily readable records.
        owner = self.connection("cli")
        for field in ("logical_id", "tag"):
            with self.subTest(field=field):
                target = self.direct("readable selector target")
                rendered = self.applied_rendering(target)
                dependent = self.own("surviving restricted declarer", declarations=[
                    {"kind": "referent", "mention": "target", "referent_ref": target}])
                for ref in (rendered, dependent):
                    self.tag(owner, ref)
                # The installed slice has no admitted tags. A test-only readable tag
                # makes the tag selector reach the same effects as logical identity.
                selection = self.logical(target) if field == "logical_id" else "selectable"
                if field == "tag":
                    self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s",
                             (selection, target))
                expected = {rendered: "rendering", dependent: "event"}
                with patch.dict(authz.TAG_SEMANTICS, {"selectable": lambda caller: True}):
                    token, items, _ = self.preview({field: selection}, owner)
                    self.assertEqual({i["revision_id"]: i["kind"] for i in items if i.get("notice") == RESTRICTED},
                                     expected)
                    receipt = json.loads(self.confirm(token, owner)["result"])
                    identity = receipt["deletion_id"]
                    self.assertEqual({i["revision_id"]: i["kind"] for i in receipt["restricted_records"]}, expected)
                    self.assertEqual(self.sql("SELECT target_revisions FROM canonical.deletion WHERE deletion_id = %s",
                                              (identity,)), [([target],)])
                    if field == "logical_id":
                        request = new_id()
                        for _ in range(2):
                            cancelled = self.inspect("cancel_deletion", owner, deletion_id=identity, request_id=request)
                            self.assertEqual(cancelled["status"], "cancelled")
                            self.assertEqual({i["revision_id"]: i["kind"]
                                              for i in cancelled["restricted_records"]}, expected)
                        token, _, _ = self.preview({field: selection}, owner)
                        identity = json.loads(self.confirm(token, owner)["result"])["deletion_id"]
                    self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() WHERE deletion_id = %s",
                             (identity,))
                    self.finish_purge(identity)
                    status = self.inspect("deletion_status", owner, deletion_id=identity)
                    self.assertEqual({i["revision_id"]: i["kind"] for i in status["restricted_records"]}, expected)
                    self.assertFalse(self.inst.store.exists(rendered))
                    self.assertTrue(self.inst.store.exists(dependent))

    def test_rp100_the_status_names_what_a_later_tag_withholds(self):
        """D4 §12.6: status names every record that only tags withhold, also one that is tagged after the confirmation."""
        owner = self.connection("cli")
        target, other = self.direct("a target that goes"), self.direct("a second target")
        linked, declaring = self.applied_rendering(target, link=target), self.own("declared reference", declarations=[
            {"kind": "referent", "mention": "destination", "referent_ref": target}])
        token, _, _ = self.preview({"scope": self.scope}, owner)
        reply = self.confirm(token, owner)                          # with records tagged before, the names come with it
        receipt = self.envelope(reply)["result"] or json.loads(reply["result"])
        self.assertEqual(receipt["status"], "scheduled")

        def status(identity):
            body = self.inspect("deletion_status", owner, deletion_id=identity)
            return ({item["revision_id"] for item in body["items"]},
                    {item["revision_id"]: item["effect"] for item in body.get("restricted_records", ())})

        shown, before = status(receipt["deletion_id"])
        self.assertLessEqual({target, other, linked, declaring}, shown)
        self.assertEqual(self.tag(owner, other)["result"]["outcome"], "committed")
        shown, restricted = status(receipt["deletion_id"])
        self.assertNotIn(other, shown)
        self.assertEqual(restricted, {**before, other: "target"})
        listed, = (row for row in self.ok(owner, "status")["scheduled_deletions"]
                   if row["deletion_id"] == receipt["deletion_id"])
        self.assertEqual({item["revision_id"]: item["effect"] for item in listed["restricted_records"]}, restricted)
        going = sum(effect in ("target", "derived") for effect in restricted.values())
        self.assertEqual(listed.get("restricted_counts"), {"go": going, "stay": len(restricted) - going})

        token, _, _ = self.preview([target], owner)
        identity = self.envelope(self.confirm(token, owner))["result"]["deletion_id"]
        self.assertIn(declaring, status(identity)[0])
        self.assertEqual(self.tag(owner, declaring)["result"]["outcome"], "committed")
        elsewhere = self.other_scope()     # a link may lead out of the scope of the deletion
        self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (elsewhere, declaring))
        for phase in ("blocked", "purged"):
            with self.subTest(phase=phase):
                if phase == "purged":
                    self.finish_purge(identity)
                with patch.object(authz, "_target", wraps=authz._target) as point:
                    shown, restricted = status(identity)
                self.assertLessEqual({call.args[1] for call in point.call_args_list}, {declaring})
                self.assertNotIn(declaring, shown)
                self.assertEqual(restricted, {declaring: "authored_descendant"})

    def other_scope(self):
        """The one personal scope of another principal, made by the first test that needs it."""
        made = self.sql("SELECT scope_id FROM canonical.scope WHERE owner = %s", (self.ids["services"]["recovery"],))
        return made[0][0] if made else test_bulk_delay_db.WholeScopeBoundary.second_scope(self)

    def scheduled_again(self, identities):
        """Put these deletions back into the hour that a bulk deletion waits."""
        self.sql("UPDATE canonical.deletion SET state = 'scheduled', execute_at = clock_timestamp() + interval '1 hour'"
                 " WHERE deletion_id = ANY(%s)", (identities,))
        self.addCleanup(self.sql, "UPDATE canonical.deletion SET state = 'cancelled' WHERE deletion_id = ANY(%s)", (identities,))

    def scheduled_restricted_rows(self, target, count):
        """Real authorization rows for a stored selection whose payloads status never opens."""
        refs = [new_id() for _ in range(count)]
        self.sql("INSERT INTO canonical.record"
                 " (revision_id, tenant_id, commit_position, committed_at, logical_id, kind, home_scope, owner,"
                 "  schema_version, source_classes, restriction_tags)"
                 " SELECT ref, tenant_id, commit_position, committed_at, ref, 'coordination', home_scope, owner,"
                 "  schema_version, source_classes, ARRAY['fixture']"
                 " FROM canonical.record CROSS JOIN unnest(%s::text[]) AS refs(ref) WHERE revision_id = %s",
                 (refs, target))
        self.addCleanup(self.sql, "DELETE FROM canonical.record WHERE revision_id = ANY(%s)", (refs,))
        return refs

    @contextmanager
    def interleaved(self, owner_of, name, change):
        """Run ``change`` once, just before the first call of ``owner_of.name``."""
        native, left = getattr(owner_of, name), [change]

        def called(*args, **kwargs):
            if left:
                left.pop()()
            return native(*args, **kwargs)

        with patch.object(owner_of, name, called):
            yield
        self.assertFalse(left, "the change did not run")

    def test_b81_a_row_tagged_while_the_status_is_made_is_released_under_its_own_scope(self):
        """D4 §§12.6, 13.2 (F-B81-01): the answer names it, under a release right that holds its scope."""
        owner = self.connection("cli")
        elsewhere = self.other_scope()
        self.direct("a record that stays")
        delivery = self.inst.delivery
        for point in ((delivery, "read"), (release, "hold"), (delivery.failpoints, "hit")):
            with self.subTest(before=point[1]):
                target = self.direct("a record that goes")
                survivor = self.own("a reference that stays", declarations=[
                    {"kind": "referent", "mention": "destination", "referent_ref": target}])
                self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (elsewhere, survivor))
                identity = self.drop([target], owner)["deletion_id"]
                with self.interleaved(*point, lambda: self.sql(
                        "UPDATE canonical.record SET restriction_tags = ARRAY['fixture'] WHERE revision_id = %s", (survivor,))):
                    reply = self.send(owner, "deletion_status", deletion_id=identity)
                envelope = self.envelope(reply)
                self.assertIsNone(envelope["error"], envelope)
                self.assertEqual(self._named_effects(json.loads(reply["result"])), {survivor: "authored_descendant"})
                (scopes, released), = self.sql(
                    "SELECT rr.release_scope_set, r.released_revisions FROM canonical.release r"
                    " JOIN canonical.release_right rr USING (release_id) WHERE release_id = %s", (envelope["release_record_ref"],))
                self.assertEqual((set(scopes), released), ({self.scope, elsewhere}, [survivor]))

    def test_b81_a_row_tagged_after_the_confirmation_is_named_only_while_the_owner_may_write(self):
        """D4 §12.6 (F-B81-02): each step checks the entitlement, and that needs ``write`` on the home scope."""
        owner = self.connection("cli")
        target = self.direct("a scheduled record")
        self.direct("a record that stays")
        identity = self.drop([target], owner)["deletion_id"]
        self.scheduled_again([identity])
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['fixture'] WHERE revision_id = %s", (target,))
        revision = iter(range(1, 9))

        def rights(letters):
            self.ok(owner, "set_permissions", request_id=new_id(), scope_id=self.scope, expected_revision=next(revision),
                    entries=[{"who": "owner", "rights": letters}])

        def named():
            page = self.inspect("deletion_status", owner, deletion_id=identity)
            item, = (row for row in self.ok(owner, "status")["scheduled_deletions"] if row["deletion_id"] == identity)
            self.assertNotIn(target, [row["revision_id"] for row in page["items"]])
            return [target in json.dumps(answer) for answer in (page, item)]

        self.assertEqual(named(), [True, True])
        owned = "UPDATE canonical.record SET owner = %s WHERE revision_id = %s"
        self.sql(owned, (self.ids["services"]["recovery"], target))
        self.assertEqual(named(), [False, False])
        self.sql(owned, (self.ids["owner"], target))
        rights("r-cm")
        try:
            self.assertEqual(named(), [False, False])
            rights("rwcm")
            self.assertEqual(named(), [True, True])
            with self.interleaved(self.inst.delivery.failpoints, "hit", lambda: rights("r-cm")):
                self.assertNotIn(target, json.dumps(self.send(owner, "deletion_status", deletion_id=identity)))
        finally:
            rights("rwcm")

    def test_b81_a_long_list_of_scheduled_deletions_is_cut_and_says_what_shows_the_rest(self):
        """F-B81-03: the counts tell of the rows that are named here; the total tells of all."""
        owner = self.connection("cli")
        made = {}
        for number in (4, 3, 3):
            targets = [self.direct(f"scheduled record {len(made)} {n}") for n in range(number)]
            for ref in targets:
                self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['fixture'] WHERE revision_id = %s", (ref,))
            made[self.drop(targets, owner)["deletion_id"]] = targets
        self.scheduled_again(list(made))

        def listed():
            status = self.ok(owner, "status")
            return ({row["deletion_id"]: row for row in status["scheduled_deletions"] if row["deletion_id"] in made}, status)

        for row in listed()[0].values():
            self.assertEqual(row["restricted_counts"], {"go": len(made[row["deletion_id"]]), "stay": 0})
            self.assertFalse(row.keys() & {"restricted_total", "next_call"})
        with patch.multiple(deletion, NAMES_PER_DELETION=3, SCHEDULED_NAMES=8):
            rows, _ = listed()
        self.assertEqual(rows.keys(), made.keys())
        self.assertEqual([len(row["restricted_records"]) for row in rows.values()], [3, 3, 2])
        for identity, row in rows.items():
            named = [item["revision_id"] for item in row["restricted_records"]]
            self.assertLessEqual(set(named), set(made[identity]))
            self.assertEqual([item["effect"] for item in row["restricted_records"]], ["target"] * len(named))
            self.assertEqual(row["restricted_counts"], {"go": len(named), "stay": 0})
            cut = len(named) < len(made[identity])
            self.assertEqual(row.get("restricted_total"), len(made[identity]) if cut else None)
            if cut:
                call = row["next_call"]
                body = self.inspect(call["tool"].removeprefix("upms_"), owner, **call["args"])
                self.assertEqual({item["revision_id"] for item in body["restricted_records"]}, set(made[identity]))
        with patch.object(deletion, "SCHEDULED_DELETIONS", 1):
            _, status = listed()
            self.assertEqual(len(status["scheduled_deletions"]), 1)
            self.assertGreaterEqual(status["scheduled_deletions_total"], 3)
            first = status["scheduled_deletions"][0]["deletion_id"]
            self.assertIn(first, made)
            cancelled = self.envelope(self.send(owner, "cancel_deletion", request_id=new_id(), deletion_id=first))
            self.assertIsNone(cancelled["error"], cancelled)
            _, later = listed()
            self.assertEqual(later["scheduled_deletions_total"], status["scheduled_deletions_total"] - 1)
            self.assertIn(later["scheduled_deletions"][0]["deletion_id"], made.keys() - {first})

    def test_b81_the_longest_list_of_scheduled_deletions_fits_in_one_frame(self):
        """W-129: all three defaults with stored schedules, restricted effects and current authorization."""
        owner = self.connection("cli")
        self.direct("another live note keeps the template deletion immediate")
        target = self.direct("fixture schedule with restricted effects")
        template = self.drop([target], owner)["deletion_id"]
        hidden_scope = self.other_scope()
        prior = self.sql("SELECT entries, revision_no FROM canonical.permission_revision WHERE scope_id = %s"
                         " ORDER BY revision_no DESC LIMIT 1", (hidden_scope,))[0]
        self.sql("UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s",
                 (Jsonb([{"who": "owner", "rights": "rwcm"}]), hidden_scope, prior[1]))
        self.addCleanup(self.sql, "UPDATE canonical.permission_revision SET entries = %s"
                        " WHERE scope_id = %s AND revision_no = %s", (Jsonb(prior[0]), hidden_scope, prior[1]))
        ids = [new_id() for _ in range(10_003)]
        refs = self.scheduled_restricted_rows(target, 40)
        effects = ["authored_descendant", "decision_basis"]
        selection = {"shown_restricted": [[ref, self.scope, "coordination"] for ref in refs],
                     "restricted_effects": dict.fromkeys(refs[1::2], effects)}
        # Bulk-load reader state from one actual deletion. 158 selections with names are enough
        # to pass 5,000 and leave a subsequent deletion with zero names.
        self.sql("INSERT INTO canonical.deletion SELECT (jsonb_populate_record(d, jsonb_build_object("
                 " 'deletion_id', ref, 'request_ref', ref, 'preview_ref', null, 'state', 'scheduled', 'bulk', true,"
                 " 'scope_id', CASE WHEN n IN (1, 10003) THEN %s ELSE d.scope_id END,"
                 " 'execute_at', statement_timestamp() + interval '1 hour' + n * interval '1 second',"
                 " 'selection', CASE WHEN n BETWEEN 2 AND 159 THEN %s ELSE '{}'::jsonb END,"
                 " 'target_revisions', CASE WHEN n BETWEEN 2 AND 159 THEN to_jsonb(%s::text[]) ELSE '[]'::jsonb END,"
                 " 'units', '[]'::jsonb, 'barrier_at', null, 'barrier_position', null, 'barrier_ack_at', null))).*"
                 " FROM canonical.deletion d CROSS JOIN unnest(%s::text[]) WITH ORDINALITY AS copies(ref, n)"
                 " WHERE d.deletion_id = %s", (hidden_scope, Jsonb(selection), refs[::2], ids, template))
        self.addCleanup(self.sql, "DELETE FROM canonical.deletion WHERE deletion_id = ANY(%s)", (ids,))
        started = monotonic()
        listed = self.ok(owner, "status")
        self.assertEqual(listed["scheduled_deletions_total"], 10_001)
        listing = listed["scheduled_deletions"]
        self.assertEqual([item["deletion_id"] for item in listing], ids[1:-2])
        self.assertEqual(sum(len(item.get("restricted_records", ())) for item in listing), 5_000)
        for n, item in enumerate(listing):
            if n < 158:
                size = 32 if n < 156 else 8 if n == 156 else 0
                self.assertEqual(item["restricted_total"], 40)
                self.assertEqual(item["next_call"], {"tool": "upms_deletion_status", "args": {"deletion_id": ids[n + 1]}})
                self.assertEqual(item["restricted_counts"], {"go": size // 2, "stay": size // 2})
                self.assertEqual([(r["revision_id"], r["effect"], r.get("effects")) for r in item["restricted_records"]],
                                 [(ref, "target", None) if i % 2 == 0 else (ref, effects[0], effects)
                                  for i, ref in enumerate(refs[:size])])
            else:
                self.assertNotIn("restricted_total", item)
        print(f"\nW-129 scheduled summary: {len(protocol.encode_frame({'id': 1, 'result': listed}))} bytes"
              f" in {monotonic() - started:.2f}s", flush=True)

    def test_W129_the_summary_fits_when_every_schedule_needs_a_next_call(self):
        """Exercise frame size when the real-row case would need 400,000 authorized names."""
        caller = authz.Caller(self.ids["owner"])
        ids = [new_id() for _ in range(10_001)]
        records = [(["authored_descendant", "decision_basis"], new_id(), self.scope, "coordination")
                   for _ in range(40)]
        at, = self.sql("SELECT statement_timestamp()")[0]
        # The real-row case covers these three queries. Here every authorized schedule
        # returns a full set of candidates, including after all 5,000 displayed names are used.
        with (patch.object(deletion, "_row", side_effect=lambda _, tenant, identity: {"execute_at": at}),
              patch.object(deletion, "_status_access"),
              patch.object(deletion, "_restricted_now", return_value=records)):
            shown = deletion.scheduled(Mock(execute=lambda *_: [(identity,) for identity in ids]),
                                       self.tenant, caller)
        listing = shown["scheduled_deletions"]
        try:
            size = len(protocol.encode_frame({"id": 7, "result": shown}))
        except protocol.ProtocolError as error:
            self.fail(f"the complete scheduled summary does not fit a frame: {error}")
        self.assertEqual(len(listing), 10_000)
        self.assertTrue(all("next_call" in entry for entry in listing))
        print(f"\nW-129 summary with 10,000 next calls: {size} bytes", flush=True)

    def test_b81_a_survivor_with_two_roles_stands_once_with_both(self):
        """D4 §12.6 (F-B81-04): it is one record of the preview and of the status, and counts once."""
        owner = self.connection("cli")
        target = self.direct("input to a recorded decision")
        self.direct("a record that stays")
        child = self.create(conn=owner, kind="decision", decision={
            "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
            "authority_basis_ref": new_id(), "purpose": "report", "effective_interval": [None, None],
            "basis_records": [target]})["revision_id"]
        self.sql("INSERT INTO canonical.ancestry_edge"
                 " (child_revision, parent_ref, tenant_id, commit_position, committed_at, edge_kind)"
                 " SELECT revision_id, %s, tenant_id, commit_position, committed_at, 'observed_from'"
                 " FROM canonical.record WHERE revision_id = %s ON CONFLICT DO NOTHING", (target, child))
        both = ["authored_descendant", "decision_basis"]

        def shown(rows):
            named = [row for row in rows if row["revision_id"] == child]
            self.assertEqual([(row.get("effect"), row.get("effects")) for row in named], [(both[0], both)])
            self.assertEqual([row for row in rows if "effects" in row], named)

        for restricted in (False, True):
            with self.subTest(restricted=restricted):
                if restricted:
                    self.assertEqual(self.tag(owner, child)["result"]["outcome"], "committed")
                token, items, _ = self.preview([target], owner)
                shown(items)
                if restricted:
                    self.assertIn("Restricted records on this page: 0 go, 1 stay.",
                                  self.preview_reply(owner, [target])["content"])
        receipt = json.loads(self.confirm(token, owner)["result"])
        shown(receipt["restricted_records"])
        status = self.inspect("deletion_status", owner, deletion_id=receipt["deletion_id"])
        shown(status["restricted_records"])
        self.assertNotIn(child, [row["revision_id"] for row in status["items"]])

    def test_rp100_no_deletion_answer_lists_the_spans_of_a_checkpoint(self):
        """D4 §11.2: their number tells how many hidden records the checkpoint cites."""
        owner = self.connection("cli")
        kept = self.direct("evidence that stays")
        values = test_session_capture.fields()
        values.update(decision_refs=[kept], confirmed_work=[{"text": "work", "evidence_refs": [kept]}])
        checkpoint = self.checkpoint(values, conn=self.mcp, declarations=[{"kind": "none"}])["result"]["revision_id"]
        self.assertGreater(self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = %s", (checkpoint,))[0][0], 0)
        for conn, targets in ((self.mcp, [checkpoint]), (owner, [checkpoint]), (owner, [kept])):
            with self.subTest(conn=conn.transmitter_name, targets=targets):
                token, items, _ = self.preview(targets, conn)
                rows = {item["revision_id"]: item for item in items}
                self.assertNotIn("spans", rows[checkpoint])
                if kept in rows:
                    self.assertIn("spans", rows[kept])
        identity = self.envelope(self.confirm(token, owner))["result"]["deletion_id"]
        body = self.inspect("deletion_status", owner, deletion_id=identity)
        self.assertNotIn("spans", next(item for item in body["items"] if item["revision_id"] == checkpoint))

    def test_p99_status_batch_preserves_live_and_removed_items(self):
        owner = self.connection("cli")
        targets = [self.direct("status target") for _ in range(12)]
        self.direct("retained scope")
        token, _, _ = self.preview(targets, owner)
        identity = self.envelope(self.confirm(token, owner))["result"]["deletion_id"]
        for phase in ("blocked", "purged"):
            with self.subTest(phase=phase):
                if phase == "purged":
                    self.finish_purge(identity)
                with patch.object(authz, "_target", wraps=authz._target) as point:
                    status = self.inspect("deletion_status", owner, deletion_id=identity)
                self.assertEqual({row["revision_id"] for row in status["items"] if row["effect"] == "target"},
                                 set(targets))
                self.assertEqual(point.call_count, 0, "status authorization fell back to a query per record")

    def test_p99_no_tag_question_on_a_superseded_revision(self):
        owner = self.connection("cli")
        old = self.direct("first revision")
        new = self.applied("correct", old, conn=owner, replacement="current revision")["revision_id"]
        reply = self.call(owner, "restriction_tag_question", target=old, tag="fixture")
        self.assertEqual(reply.get("error"), "revision_conflict", reply)
        self.assertIn(WARNING, self.tag_question(owner, new, "fixture")["warning"])
        self.assertIsNone(self.envelope(self.send(owner, "expand", revision=new))["error"])

    def test_p99_selected_key_has_no_retained_key_notice(self):
        owner = self.connection("cli")
        record = self.create(conn=owner)
        revision, key = record["revision_id"], record["key_id"]
        body = self.inspect("delete_preview", owner, request_id=new_id(), targets=[revision, key])
        self.assertEqual({i["revision_id"] for i in body["items"] if i["effect"] == "target"}, {revision, key})
        self.assertFalse(body.get("retained_keys"), body)

    def test_W111_confirmation_is_bound(self):
        owner = self.connection("cli")
        target, other = self.direct("tag fixture"), self.direct("another tag fixture")
        question = self.tag_question(owner, target, "fixture")
        self.assertEqual(question["warning"], WARNING + " You can still delete the record.")
        bare = owner.handle({"id": 7, "op": "add_restriction_tag",
                             "args": {"request_id": new_id(), "target": target, "tag": "fixture"}})
        self.assertEqual(bare.get("reason"), "question_confirmation_required", bare)
        for revision, tag in ((target, "changed"), (other, "fixture")):
            bad = self.tag(owner, revision, tag, question)
            self.assertEqual(bad.get("reason") or bad["result"]["result"].get("reason"),
                             "question_confirmation_required", bad)
        self.applied("correct", target, conn=owner, replacement="revised tag fixture")
        stale = self.tag(owner, target, question=question)
        self.assertEqual(stale.get("error") or stale["result"]["result"].get("error"), "revision_conflict", stale)
        self.assertEqual(self.tag(owner, other)["result"]["outcome"], "committed")

    def test_W111_agent_calls_set_no_tag(self):
        fields = {"kind": "commitment", "key": "test " + new_id(), "value": "synthetic",
                  "declarations": [{"kind": "none"}], "restriction_tags": ["fixture"]}
        before, = self.sql("SELECT count(*) FROM canonical.coordination")
        result = self.envelope(self.send(self.mcp, "record_coordination", request_id=new_id(), **fields))
        self.assertEqual(result["error"], {"error": "plan_invalid", "reason": "restriction_tags"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination"), [before])
        target = self.create()["revision_id"]
        result = self.close_record(target, restriction_tags=["fixture"])
        self.assertEqual(result["error"], {"error": "plan_invalid", "reason": "restriction_tags"})
        self.tag(self.connection("cli"), target)
        self.assertEqual(self.close_record(target)["error"], {"error": "not_found_or_unauthorized"})

    def test_W111_manage_is_rechecked_at_commit(self):
        owner = self.connection("cli")
        target = self.direct("a tag cannot outlive manage")
        question = self.tag_question(owner, target, "fixture")
        row, = self.sql("SELECT revision_no, entries FROM canonical.permission_revision WHERE scope_id = %s"
                        " ORDER BY revision_no DESC LIMIT 1", (self.scope,))
        revision, prior = row
        handler = self.inst.logged.handlers["restriction_tag"]
        prepare = handler.prepare

        def change(entries):
            self.sql("UPDATE canonical.permission_revision SET entries = %s::jsonb"
                     " WHERE scope_id = %s AND revision_no = %s", (json.dumps(entries), self.scope, revision))

        def prepared(conn, actor, state):
            result = prepare(conn, actor, state)
            change([{"who": "owner", "rights": "rwc-"}])
            return result

        try:
            with patch.object(handler, "prepare", side_effect=prepared):
                answer = self.tag(owner, target, question=question)
            self.assertEqual(answer.get("error") or answer["result"]["result"].get("error"), "forbidden", answer)
            self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                      (target,)), [([],)])
        finally:
            change(prior)

    def test_W99_X11_X14_owner_sees_identity_kind_and_effect(self):
        owner = self.connection("cli")
        target = self.direct("hidden synthetic deletion text")
        self.direct("ordinary survivor")
        self.tag(owner, target)
        hidden = self.envelope(self.preview_reply(self.mcp, [target]))
        self.assertEqual(hidden["error"], {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.envelope(self.send(owner, "expand", revision=target))["error"],
                         {"error": "not_found_or_unauthorized"})
        for tag in ("fixture", "unused"):
            selected = self.envelope(self.preview_reply(owner, {"tag": tag}))
            self.assertEqual(selected["error"], {"error": "not_found_or_unauthorized"})
        token, items, _ = self.preview([target], owner)
        expected = {"revision_id": target, "kind": "event", "effect": "target", "notice": RESTRICTED}
        self.assertEqual(items, [expected])
        self.tag(owner, target, "second")
        confirmation = self.confirm(token, owner)
        self.assertIsNone(self.envelope(confirmation)["error"], confirmation)
        receipt = json.loads(confirmation["result"])
        self.assertEqual(receipt["restricted_records"], [expected])
        status = self.send(owner, "deletion_status", deletion_id=receipt["deletion_id"])
        self.assertEqual(json.loads(status["result"])["restricted_records"], [expected])

    def test_W99_first_tag_changes_a_preview(self):
        owner = self.connection("cli")
        target = self.direct("before the first tag")
        self.direct("ordinary survivor")
        token, _, _ = self.preview([target], owner)
        self.tag(owner, target)
        _, fresh = self.refreshed_preview(token, owner)
        self.assertEqual(fresh, [{"revision_id": target, "kind": "event", "effect": "target", "notice": RESTRICTED}])

    def test_W99_write_is_required_and_only_tags_get_the_exception(self):
        owner = self.connection("cli")
        target, plain = self.direct("tag with a write check"), self.direct("ordinary write check")
        self.tag(owner, target)
        scope_rights = authz.scope_rights

        def without(right):
            def scope(conn, principal, identity):
                rights = scope_rights(conn, principal, identity)
                return rights - {right} if rights is not None and identity == self.scope else rights
            return scope

        caller = authz.Caller(self.ids["owner"])
        leaving = [ref for ref, in self.sql("SELECT revision_id FROM canonical.record WHERE home_scope = %s",
                                            (self.scope,)) if ref != target]
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertTrue(deletion._remains(conn, self.tenant, caller, self.scope, leaving, own_deletion=True))
        with patch.object(authz, "scope_rights", side_effect=without("w")):
            answer = self.envelope(self.preview_reply(owner, [target]))
            self.assertEqual(answer["error"], {"error": "forbidden"})
            with reads.read_snapshot(self.core_dsn) as conn:
                self.assertFalse(deletion._remains(conn, self.tenant, caller, self.scope, leaving, own_deletion=True))
        with patch.object(authz, "scope_rights", side_effect=without("r")):
            _, items, _ = self.preview([target], owner)
            self.assertEqual(items, [{"revision_id": target, "kind": "event", "effect": "target", "notice": RESTRICTED}])
            answer = self.envelope(self.preview_reply(owner, [plain]))
            self.assertEqual(answer["error"], {"error": "forbidden"})

    def test_W99_checkpoint_and_rendering_keep_their_kind(self):
        owner = self.connection("cli")
        task = test_session_capture.fields()
        task.update(confirmed_work=[], decision_refs=[], obligation_refs=[], artifact_refs=[])
        checkpoint = self.checkpoint(task, conn=owner)["result"]["revision_id"]
        plain = self.direct("source for a synthetic restricted rendering")
        rendering = test_deletion.DeletionCase.applied_rendering(self, plain)
        dependent = self.own("synthetic restricted citation", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": plain}])
        for target in (checkpoint, rendering, dependent):
            self.tag(owner, target)
        _, items, _ = self.preview([checkpoint, rendering], owner)
        self.assertEqual({item["revision_id"]: item["kind"] for item in items},
                         {checkpoint: "checkpoint", rendering: "rendering"})
        _, items, _ = self.preview([plain], owner)
        self.assertIn({"revision_id": rendering, "kind": "rendering", "effect": "derived", "notice": RESTRICTED}, items)
        self.assertIn({"revision_id": dependent, "kind": "event", "effect": "authored_descendant", "notice": RESTRICTED}, items)

    def test_W99_W104_token_waits_for_the_final_authorized_page(self):
        owner = self.connection("cli")
        targets = [self.direct(f"restricted target {i}") for i in range(24)]
        for target in targets:
            self.tag(owner, target)
        args = {"targets": targets, "request_id": new_id(), "max_content": 720}
        seen = []
        for number in range(len(targets)):
            reply = self.send(owner, "delete_preview", **args)
            self.assertIsNone(self.envelope(reply)["error"], reply)
            self.assertIsNotNone(reply["result"], reply)
            page = json.loads(reply["result"])
            seen.extend(item["revision_id"] for item in page["items"])
            self.assertIn(f"items: {len(page['items'])}", reply["content"])
            self.assertIn(f"Restricted records on this page: {len(page['items'])} go, 0 stay.", reply["content"])
            if page.get("continuation_token") is None:
                self.assertIn("confirmation_token", page)
                self.assertGreater(number, 0)
                self.assertEqual(sorted(seen), sorted(targets))
                confirmation = page["confirmation_token"]
                break
            self.assertNotIn("confirmation_token", page)
            args["continuation_token"] = page["continuation_token"]
        else:
            self.fail("authorized preview pages did not finish")
        request = new_id()
        confirmed = self.confirm(confirmation, owner, request)
        self.assertIsNone(self.envelope(confirmed)["error"])
        identity = json.loads(confirmed["result"])["deletion_id"]
        arguments = {"max_content": self.c_ref(confirmed) - 80}
        receipt_rows = []
        for number in range(len(targets)):
            reply = self.confirm(confirmation, owner, request, **arguments)
            self.assertIsNone(self.envelope(reply)["error"], reply)
            page = json.loads(reply["result"])
            shown = page["restricted_records"]
            receipt_rows.extend(row["revision_id"] for row in shown)
            self.assertIn(f"Restricted records on this page: {len(shown)} go, 0 stay.", reply["content"])
            if not page.get("continuation_token"):
                self.assertGreater(number, 0)
                self.assertCountEqual(receipt_rows, targets)
                break
            arguments["continuation_token"] = page["continuation_token"]
        else:
            self.fail("authorized receipt pages did not finish")
        whole = self.send(owner, "deletion_status", deletion_id=identity)
        self.assertIsNotNone(whole["result"], whole)
        arguments = {"deletion_id": identity, "max_content": self.c_ref(whole) - 80}
        seen = []
        for number in range(30):
            reply = self.send(owner, "deletion_status", **arguments)
            self.assertIsNone(self.envelope(reply)["error"], reply)
            self.assertIsNotNone(reply["result"], reply)
            page = json.loads(reply["result"])
            seen.extend(item["revision_id"] for item in page["restricted_records"])
            if page["restricted_records"]:
                self.assertIn(f"Restricted records on this page: {len(page['restricted_records'])} go, 0 stay.",
                              reply["content"])
            if not page["continuation_token"]:
                self.assertGreater(number, 0)
                self.assertEqual(sorted(seen), sorted(targets))
                break
            arguments["continuation_token"] = page["continuation_token"]
        else:
            self.fail("authorized status pages did not finish")

    @contextmanager
    def second_human(self):
        # The shipped schema is single-human. Emulate admission on the disposable tenant.
        second = new_id()
        self.sql("DROP INDEX canonical.principal_one_human")
        try:
            self.sql("INSERT INTO canonical.principal (principal_id, tenant_id, commit_position, committed_at,"
                     " principal_kind, credential_hmac) VALUES (%s, %s, 1, clock_timestamp(), 'human', %s)",
                     (second, self.tenant, bytes(32)))
            yield second
        finally:
            self.sql("DELETE FROM canonical.principal WHERE principal_id = %s", (second,))
            self.sql("CREATE UNIQUE INDEX principal_one_human ON canonical.principal (tenant_id)"
                     " WHERE principal_kind = 'human'")

    def test_W99_admission_cancels_a_schedule_and_withholds_saved_metadata(self):
        owner = self.connection("cli")
        target = self.direct("restricted schedule before admission")
        self.tag(owner, target)
        # The metadata-only scope request is a bulk request even with an ordinary survivor.
        preview = self.preview_reply(owner, {"scope": self.scope})
        capability = json.loads(preview["result"])["confirmation_token"]
        request = new_id()
        first = self.confirm(capability, owner, request)
        receipt = json.loads(first["result"])
        identity = receipt["deletion_id"]
        self.assertEqual(receipt["status"], "scheduled")
        listed = self.ok(owner, "status")["scheduled_deletions"]
        self.assertIn(identity, [row["deletion_id"] for row in listed])
        with self.second_human():
            self.assertNotIn("live_inventory", self.ok(owner, "status"))
            listed = self.ok(owner, "status")["scheduled_deletions"]
            self.assertNotIn(identity, [row["deletion_id"] for row in listed])
            answer = self.envelope(self.send(owner, "deletion_status", deletion_id=identity))
            self.assertEqual(answer["error"], {"error": "not_found_or_unauthorized"})
            retry = self.envelope(self.confirm(capability, owner, request))
            self.assertEqual(retry["error"], {"error": "not_found_or_unauthorized"})
            self.inst.purge.tick()
            self.assertEqual(self.state_of(identity), "cancelled")
            self.assertEqual(self.sql("SELECT reason_class FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                             [("preview_changed",)])

    def test_W104_page_counts_and_W114_notice(self):
        owner = self.connection("cli")
        victim = self.direct("synthetic words for deletion")
        self.direct("survivor for deletion")
        preview = self.preview_reply(owner, [victim])
        body = json.loads(preview["result"])
        self.assertIn("Entries on this page are named in the data (items: 1).", preview["content"])
        self.assertEqual(body["items"][0]["spans"], [0])
        self.assertIn(SEARCH_WORDS, preview["content"])
        identity = self.envelope(self.confirm(body["confirmation_token"], owner))["result"]["deletion_id"]
        for _ in range(2):
            page = self.send(owner, "deletion_status", deletion_id=identity)
            self.assertIn("Entries on this page are named in the data", page["content"])
            self.assertIn(SEARCH_WORDS, page["content"])
            self.assertIn("search words, not cleared", json.loads(page["result"])["retained_exceptions"])
            self.finish_purge(identity)
        target = self.direct("synthetic words for redaction")
        request = new_id()
        for _ in range(2):
            page = self.send(owner, "redact", request_id=request, event_revision=target,
                             remove_spans=[{"byte_start": 0, "byte_end": 9}])
            envelope = self.envelope(page)
            self.assertIsNone(envelope["error"], envelope)
            self.assertEqual(envelope["result"].get("search_words_notice"), SEARCH_WORDS)

    def test_W102_readable_survivor_notice_is_advisory(self):
        owner = self.connection("cli")
        self.direct("ordinary survivor")
        record = self.create(conn=owner)
        revision = record["revision_id"]
        first = self.preview_reply(owner, [revision])
        page = json.loads(first["result"])
        keys, = page["retained_keys"]
        self.assertEqual(keys["notice"], "This key stays unless you delete it too. It may have records that you cannot see.")
        key = keys["key_id"]
        added = self.create(conn=owner, key={"key_id": key}, choice={"reuse": key})["revision_id"]
        shown = json.loads(self.preview_reply(owner, [revision])["result"])
        self.assertFalse(shown.get("retained_keys"))
        committed = self.envelope(self.confirm(page["confirmation_token"], owner))
        self.assertIsNone(committed["error"], (added, committed))

    def w114_target(self, reader, searched):
        marker = test_increment16c7_db.word("retained")
        text = f"{marker} synthetic note"
        target = self.own(text, reader) if reader is self.mcp else self.put(text)
        if searched:
            self.build("append")
            answer = self.inspect("search", reader, query_text=marker, consequence_class="explanation",
                                  task_ref=new_id())
            self.assertIn(target, answer["groups"]["exact"], answer["coverage"]["execution"])
        return target, marker

    def test_W114_search_notice_through_complete_and_cancelled(self):
        owner = self.connection("cli")
        self.direct("unrelated note keeps targeted deletion immediate")
        for reader in (owner, self.mcp):
            for end in ("complete", "cancelled"):
                for searched in (False, True):
                    with self.subTest(channel=reader.transmitter_name, end=end, searched=searched):
                        target, _ = self.w114_target(reader, searched)
                        targets = [target] if end == "complete" else {"logical_id": self.logical(target)}
                        args = {"targets": targets, "request_id": new_id(), "task_ref": new_id()}
                        for _ in range(2):
                            reply = self.send(reader, "delete_preview", **args)
                            self.assertIsNone(self.envelope(reply)["error"], reply)
                            preview = json.loads(reply["result"])
                            self.assertEqual(preview.get("search_words_notice"), SEARCH_WORDS)
                            self.assertEqual(reply["content"].count(SEARCH_WORDS), 1)
                        request = new_id()
                        token = preview["confirmation_token"]
                        receipt = self.envelope(self.confirm(token, reader, request))
                        self.assertIsNone(receipt["error"], receipt)
                        identity = receipt["result"]["deletion_id"]
                        before = receipt["result"]["status"]
                        self.assertIn(before, ("scheduled", "serving_blocked"))
                        for state in (before, end):
                            if state == "complete":
                                if before == "scheduled":
                                    self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp()"
                                             " - interval '1 second' WHERE deletion_id = %s", (identity,))
                                self.finish_purge(identity, states=("managed_complete", "complete"))
                                if self.state_of(identity) != "complete":
                                    self.attest_outside(identity, owner)
                            elif state == "cancelled":
                                cancelled = self.envelope(self.send(reader, "cancel_deletion", deletion_id=identity,
                                                                    request_id=new_id()))
                                self.assertIsNone(cancelled["error"], cancelled)
                                self.assertEqual(cancelled["result"]["status"], "cancelled")
                            retry = self.envelope(self.confirm(token, reader, request))
                            if reader is self.mcp and state == "complete":
                                # The old agent receipt can no longer be authorized. Status is still readable.
                                self.assertEqual(retry["error"], {"error": "not_found_or_unauthorized"})
                            else:
                                self.assertIsNone(retry["error"], retry)
                                self.assertEqual(retry["result"]["deletion_id"], identity)
                            for _ in range(2):
                                page = self.send(reader, "deletion_status", deletion_id=identity, task_ref=new_id())
                                self.assertIsNone(self.envelope(page)["error"], page)
                                body = json.loads(page["result"])
                                self.assertEqual(body["state"], state)
                                self.assertEqual(body.get("search_words_notice"), SEARCH_WORDS)
                                self.assertEqual(body["retained_exceptions"].count("search words, not cleared"), 1)
                                self.assertEqual(page["content"].count(SEARCH_WORDS), 1)

    def w114_redaction_args(self, reader, searched):
        target, marker = self.w114_target(reader, searched)
        return {"request_id": new_id(), "event_revision": target, "task_ref": new_id(),
                "remove_spans": [{"byte_start": 0, "byte_end": len(marker)}]}

    def test_W114_redaction_data_is_independent_of_search_and_retry(self):
        for reader in (self.connection("cli"), self.mcp):
            for searched in (False, True):
                with self.subTest(channel=reader.transmitter_name, searched=searched):
                    args = self.w114_redaction_args(reader, searched)
                    for replayed in (False, True):
                        envelope = self.envelope(self.send(reader, "redact", **args))
                        self.assertIsNone(envelope["error"], envelope)
                        self.assertEqual(envelope["result"]["replayed"], replayed)
                        self.assertEqual(envelope["result"].get("search_words_notice"), SEARCH_WORDS)

    def test_W114_redaction_text_is_independent_of_search_and_retry(self):
        notices = {}
        for reader in (self.connection("cli"), self.mcp):
            client = test_skeleton.FakeClient(self, reader)
            if reader is self.mcp:
                output = BytesIO()
                server = mcp.Server(client, output, exit=lambda code: self.fail(f"MCP exited with code {code}"))
                # The fixture has already opened this session, which also owns the notes it redacts.
                server.session_id = reader.session_id
            for searched in (False, True):
                args = self.w114_redaction_args(reader, searched)
                for replayed in (False, True):
                    if reader is self.mcp:
                        reply = test_skeleton.McpServer.rpc(self, server, output, "tools/call",
                                                           {"name": "upms_redact", "arguments": args})["result"]
                        self.assertFalse(reply["isError"], reply)
                        shown = "\n".join(part["text"] for part in reply["content"])
                    else:
                        reply = self.ok(reader, "redact", **args)
                        sink = StringIO()
                        with redirect_stdout(sink):
                            self.assertEqual(cli._print_released(client, reply), 0)
                        shown = sink.getvalue()
                    notices[reader.transmitter_name, searched, replayed] = shown.count(SEARCH_WORDS)
        self.assertEqual(notices, dict.fromkeys(notices, 1))

    def test_W112_warning_is_strict_and_owner_only(self):
        owner = self.connection("cli")
        target = self.direct("restricted payload counts too")
        self.tag(owner, target)
        baseline = self.ok(owner, "status")["live_inventory"]
        events, records = self.sql(
            "SELECT count(e.revision_id), count(*) FROM canonical.record r"
            " LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
            " WHERE r.tenant_id = %s AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
            " WHERE t.tenant_id = r.tenant_id AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))",
            (self.tenant,))[0]
        self.assertEqual(baseline.get("live_event_revisions"), {"count": events, "limit": 100_000})
        self.assertEqual(baseline.get("live_canonical_records"), {"count": records, "limit": 1_000_000})
        payload, = self.sql("SELECT coalesce(sum(payload_bytes), 0) FROM canonical.event WHERE tenant_id = %s",
                            (self.tenant,))[0]
        overhead = len(crypto.FORMAT) + crypto.NONCE_BYTES + 16
        tables = ("context_frame", "declaration", "rendering", "coordination",
                  "key_registry_entry", "control", "result_record", "plan")
        for table in tables:
            total, = self.sql(f"SELECT coalesce(sum(octet_length(sealed) - %s), 0) FROM canonical.{table}"
                              " WHERE tenant_id = %s", (overhead, self.tenant))[0]
            payload += total
        self.assertEqual(baseline.get("protected_payload_bytes"), {"bytes": payload, "limit": 10 << 30})
        for name, unit, bound in (("live_event_revisions", "count", "LIVE_EVENT_LIMIT"),
                                  ("live_canonical_records", "count", "LIVE_RECORD_LIMIT"),
                                  ("protected_payload_bytes", "bytes", "PROTECTED_BYTE_LIMIT")):
            count = baseline[name][unit]
            for limit in (count - 1, count, count + 1):
                with self.subTest(total=name, limit=limit), patch.object(resources, bound, limit):
                    result = self.ok(owner, "status")["live_inventory"]
                    self.assertEqual(result.get("warning"), PILOT_WARNING if limit < count else None)
        refusal = self.call(self.mcp, "status")
        self.assertEqual(self.envelope(refusal["result"])["error"]["error"], "forbidden")
        owner.owner = self.ids["services"]["cli"]
        self.assertNotIn("live_inventory", self.ok(owner, "status"))

    def w112_save(self, reader, text):
        if reader is self.mcp:
            return self.note(text=text, task_ref=new_id())
        answer = self.call(reader, "capture_direct", request_id=new_id(), text=text)
        receipt = answer.get("result")
        if receipt is not None and receipt["outcome"] == "committed":
            return receipt
        return {"error": receipt["result"] if receipt is not None else answer}

    def test_W112_both_entry_points_save_past_each_bound_until_quota_or_reserve(self):
        owner = self.connection("cli")
        tagged = self.direct("tagged inventory fixture")
        self.tag(owner, tagged)
        scope = self.scope
        quota, = self.sql("SELECT quota_bytes FROM canonical.scope_config WHERE scope_id = %s"
                          " ORDER BY revision_no DESC LIMIT 1", (scope,))[0]
        self.addCleanup(self.sql, "UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s",
                        (quota, scope))

        def inventory():
            return self.ok(owner, "status")["live_inventory"]

        def committed(reader, message):
            reply = self.w112_save(reader, message)
            self.assertFalse(reply.get("error"), reply)
            self.assertNotIn(PILOT_WARNING, json.dumps(reply))
            return reply["result"]["revision_id"]

        for field, unit, bound in (("live_event_revisions", "count", "LIVE_EVENT_LIMIT"),
                                   ("live_canonical_records", "count", "LIVE_RECORD_LIMIT"),
                                   ("protected_payload_bytes", "bytes", "PROTECTED_BYTE_LIMIT")):
            with self.subTest(total=field):
                subjects = [committed(reader, "inventory bound seed") for reader in (owner, self.mcp)]
                # Deletion leaves custody and receipt records of its own. Seed enough live
                # records and payload bytes for the measured total to fall after the purge.
                if field == "live_canonical_records":
                    subjects.extend(self.direct(f"canonical crossing seed {n}") for n in range(24))
                elif unit == "bytes":
                    subjects.append(self.direct("protected payload crossing seed " * 300))
                edge = inventory()[field][unit]
                with patch.object(resources, bound, edge):
                    self.assertEqual(inventory()[field], {unit: edge, "limit": edge})
                    self.assertNotIn("warning", inventory())
                    for reader in (owner, self.mcp):
                        subjects.append(committed(reader, "save crossing the exact bound"))
                    self.assertGreater(inventory()[field][unit], edge)
                    self.assertEqual(inventory()["warning"], PILOT_WARNING)
                    for reader in (owner, self.mcp):
                        subjects.append(committed(reader, "save already beyond the bound"))
                    self.sql("UPDATE canonical.scope_config SET quota_bytes = 1 WHERE scope_id = %s", (scope,))
                    try:
                        for reader in (owner, self.mcp):
                            refused = self.w112_save(reader, "scope quota fixture")
                            self.assertEqual((refused.get("error") or {}).get("error"),
                                             "quota_exceeded")
                    finally:
                        self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s",
                                 (quota, scope))
                    # Replace the capacity reading only. The real disk admission still decides.
                    with patch.object(self.inst.committer.disk.admission, "volume_headroom", return_value=0):
                        for reader in (owner, self.mcp):
                            refused = self.w112_save(reader, "disk reserve fixture")
                            self.assertEqual((refused.get("error") or {}).get("error"),
                                             "disk_reserve")
                    identity = self.drop(subjects, owner)["deletion_id"]
                    self.finish_purge(identity)
                    self.assertLess(inventory()[field][unit], edge)
                    self.assertNotIn("warning", inventory())
                    for reader in (owner, self.mcp):
                        committed(reader, "save from below the bound")

    def test_W112_tagged_record_moves_owner_warning_and_status_rechecks_entitlement(self):
        owner = self.connection("cli")
        control = self.direct("ordinary inventory control")
        tagged = self.direct("the only record added across the bound")
        self.tag(owner, tagged)
        message = {"id": 41, "op": "status", "args": {}}
        agent_status = self.ok(self.mcp, "status")
        self.assertIn("envelope", agent_status, "a session must receive a status refusal")
        agent_refusal = self.envelope(agent_status)["error"]
        self.assertEqual(agent_refusal["error"], "forbidden")
        inspected = self.inspect("expand", self.mcp, revision=control)
        # Use a canonical tombstone on the already saved and tagged note so that adding it
        # to the live set contributes exactly one row, without a save/tag receipt in the cut.
        self.sql("INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position,"
                 " committed_at, unit_kind, deleted_at, request_id)"
                 " SELECT tenant_id, revision_id, commit_position, committed_at, 'event', committed_at, %s"
                 " FROM canonical.record WHERE revision_id = %s", (new_id(), tagged))
        before = owner.handle(message)["result"]["live_inventory"]["live_canonical_records"]["count"]
        with patch.object(resources, "LIVE_RECORD_LIMIT", before):
            self.assertNotIn("warning", owner.handle(message)["result"]["live_inventory"])
            self.sql("DELETE FROM canonical.tombstone WHERE tenant_id = %s AND logical_or_revision_id = %s",
                     (self.tenant, tagged))
            saved = owner.handle(message)["result"]["live_inventory"]
            self.assertEqual(saved["live_canonical_records"], {"count": before + 1, "limit": before})
            self.assertEqual(saved["warning"], PILOT_WARNING)
            self.assertEqual(self.envelope(self.ok(self.mcp, "status"))["error"], agent_refusal)
            after = self.inspect("expand", self.mcp, revision=control)
            for answer in (inspected, after):
                answer.pop("release_record_ref", None)
                answer.pop("snapshot_position", None)
                for item in answer["items"]:
                    item["exact_facts"].pop("eligible_at", None)
            self.assertEqual(after, inspected)
            for principal in self.ids["services"].values():
                with self.subTest(service=principal):
                    connection = self.connection("cli")
                    connection.owner = principal
                    unentitled = connection.handle(message)
                    self.assertNotIn("live_inventory", unentitled.get("result", {}))
                    self.assertNotIn(PILOT_WARNING, json.dumps(unentitled))
            with self.second_human() as second:
                new_reader = self.connection("cli")
                new_reader.owner = second
                for reader in (owner, new_reader):
                    refreshed = reader.handle(message)
                    self.assertNotIn("live_inventory", refreshed.get("result", {}))
                    self.assertNotIn(PILOT_WARNING, json.dumps(refreshed))


class ScheduledWalk(test_deletion.DeletionFixture):
    scheduled_again = Deletion.scheduled_again
    scheduled_restricted_rows = Deletion.scheduled_restricted_rows

    def test_W129_direct_entry_pages_an_oversized_deletion_and_rechecks_entitlement(self):
        owner = self.connection("cli")
        target = self.direct("input to a scheduled deletion")
        identity = self.drop([target], owner)["deletion_id"]
        self.scheduled_again([identity])
        # Seed the stored selection and authorization rows in bulk. The real status, release and paging read them.
        refs = self.scheduled_restricted_rows(target, 41_000)
        effects = ["authored_descendant", "decision_basis"]
        self.sql("UPDATE canonical.deletion SET selection = selection || %s WHERE deletion_id = %s",
                 (Jsonb({"shown_restricted": [[ref, self.scope, "coordination"] for ref in refs],
                         "restricted_effects": dict.fromkeys(refs, effects)}), identity))
        row, = (item for item in self.ok(owner, "status")["scheduled_deletions"] if item["deletion_id"] == identity)
        self.assertEqual((row["restricted_total"], len(row["restricted_records"])), (len(refs), 32))
        call = row["next_call"]
        self.assertEqual(call, {"tool": "upms_deletion_status", "args": {"deletion_id": identity}})
        op, args = call["tool"].removeprefix("upms_"), dict(call["args"])
        returned, sizes = [], []
        for _ in range(8):
            reply = self.send(owner, op, **args)
            self.assertIsNone(self.envelope(reply)["error"])
            try:
                sizes.append(len(protocol.encode_frame({"id": 7, "result": reply})))
            except protocol.ProtocolError as error:
                self.fail(f"direct-entry page does not fit one frame: {error}")
            page = json.loads(reply["result"])
            for item in page["restricted_records"]:
                self.assertEqual((item["effect"], item["effects"], item["notice"]), (effects[0], effects, RESTRICTED))
                returned.append(item["revision_id"])
            token = page["continuation_token"]
            if len(sizes) == 1:
                self.assertTrue(token and 0 < len(returned) < len(refs), "the deletion exceeds the first frame")
                args["continuation_token"] = token
                self.ok(owner, "set_permissions", request_id=new_id(), scope_id=self.scope, expected_revision=1,
                        entries=[{"who": "owner", "rights": "r-cm"}])
                try:
                    refused = self.send(owner, op, **args)
                    self.assertEqual(self.envelope(refused)["error"], {"error": "forbidden"})
                    self.assertIsNone(refused.get("result"))
                    self.assertIsNone(refused.get("content"))
                    self.assertFalse(any(item["deletion_id"] == identity
                                         for item in self.ok(owner, "status")["scheduled_deletions"]))
                finally:
                    self.ok(owner, "set_permissions", request_id=new_id(), scope_id=self.scope, expected_revision=2,
                            entries=[{"who": "owner", "rights": "rwcm"}])
            if token is None:
                break
            args["continuation_token"] = token
        self.assertEqual(returned, refs, "the pages deliver every authorized record once")
        print(f"\nW-129 direct-entry frames: {sizes} bytes", flush=True)

class CaptureGap(test_increment11e_db.RetrievalFixture):
    turn = test_p82.SearchAnswers.turn

    def test_X31_expand_hidden_and_absent_predecessor_agree(self):
        omitted = new_id()
        target = self.turn("turn with a synthetic preceding gap", self.mcp, declarations=test_p82.NONE,
                           before=[omitted])
        absent = self.send(self.mcp, "expand", revision=target)
        previous = self.turn("the previous synthetic turn", self.mcp, declarations=test_p82.NONE, before=[])
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['fixture'] WHERE revision_id = %s", (previous,))
        self.sql("UPDATE canonical.context_frame SET preceding_turn_refs = %s::jsonb WHERE revision_id = %s",
                 (json.dumps([previous]), target))
        hidden = self.send(self.mcp, "expand", revision=target)
        sentence = "captured session turns name a preceding turn that UPMS does not hold or you may not read"
        for page in (absent, hidden):
            self.assertIn(sentence, page["content"])
            result = json.loads(page["result"])
            self.assertIn(sentence, result["coverage"]["capture"]["known_gaps"])
        self.assertEqual(absent["content"], hidden["content"])


class RebuildReview(test_increment16c7_db._SearchCase):
    def test_p99_X27_non_text_failure_cannot_complete_a_rebuild(self):
        self.put("readable rebuild peer")
        target = self.put("text whose indexing fails")
        self.build()
        request = new_id()
        self.jobs.queue(self.scope, request)
        target_ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (target,))[0]
        payload = lexical.payload

        def fail(store, tenant, ref, *args):
            if ref == target_ref:
                raise UpmsError("payload_unavailable", reason="index_input")
            return payload(store, tenant, ref, *args)

        with patch.object(lexical, "payload", side_effect=fail):
            for _ in range(4):
                self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
                self.build("rebuild")
        owner = self.connection("cli")
        self.assertGreaterEqual(self.ok(owner, "status")["queue_depth"]["explicit_rebuilds"], 1)
        self.assertEqual(self.ok(owner, "rebuild", tier="E1", request_id=request, status=True), {"state": "pending"})
        self.assertEqual(self.sql("SELECT reason, isolated FROM serving.index_retry WHERE revision_id = %s", (target,)),
                         [("index_input", False)])
        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
        self.build("rebuild")
        self.assertEqual(self.ok(owner, "status")["queue_depth"]["explicit_rebuilds"], 0)

    def test_p99_X27_unisolated_attempts_are_not_holes(self):
        target = self.put("text with two unisolated failures")
        self.put("readable peer for an unisolated failure")
        self.build()
        request = new_id()
        self.jobs.queue(self.scope, request)
        target_ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (target,))[0]
        payload = lexical.payload

        def fail(store, tenant, ref, *args):
            if ref == target_ref:
                raise UpmsError("payload_unavailable", reason="payload_integrity")
            return payload(store, tenant, ref, *args)

        with patch.object(lexical, "payload", side_effect=fail), patch.object(self.jobs, "batch_spans", 1):
            eligible, = self.sql("SELECT count(*) FROM canonical.span s JOIN canonical.record r USING (revision_id)"
                                 " WHERE r.home_scope = %s", (self.scope,))[0]
            for _ in range(eligible):
                self.build("rebuild")
                if self.sql("SELECT 1 FROM serving.index_retry WHERE revision_id = %s", (target,)):
                    break
            # The counter alone is insufficient when there is no isolation proof.
            # Keep the span in backoff so the attempt cannot create a fresh proof.
            self.sql("UPDATE serving.index_retry SET isolated = false, attempts = 2, retry_at = 'infinity'"
                     " WHERE revision_id = %s", (target,))
            self.assertEqual(self.sql("SELECT reason FROM serving.index_retry WHERE revision_id = %s", (target,)),
                             [("rebuild:payload_integrity",)])
            self.build("rebuild")
        self.assertEqual(self.jobs.request_status(self.scope, request), "pending")
        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
        self.build("rebuild")
        self.assertEqual(self.jobs.request_status(self.scope, request), "published")

    def test_p99_X27_peer_must_open_at_the_switch(self):
        self.put("the peer that will stop opening")
        target = self.put("a lost text in this rebuild")
        self.build()
        request = new_id()
        self.jobs.queue(self.scope, request)
        target_ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (target,))[0]
        payload = lexical.payload
        offline = False

        def fail(store, tenant, ref, *args):
            if offline or ref == target_ref:
                raise UpmsError("payload_unavailable", reason="payload_integrity")
            return payload(store, tenant, ref, *args)

        with patch.object(lexical, "payload", side_effect=fail):
            self.build("rebuild")    # the peer stages, the lost text fails once
            offline = True
            for _ in range(3):
                self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
                self.build("rebuild")
            self.assertEqual(self.jobs.request_status(self.scope, request), "pending",
                             "switched without a currently readable peer")
            offline = False
            self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
            self.build("rebuild")
        self.assertEqual(self.jobs.request_status(self.scope, request), "published")


class Rebuild(test_increment16c7_db._SearchCase):
    def test_X27_append_failures_cannot_qualify_a_rebuild_hole(self):
        self.put("readable text at the switch")
        lost = self.put("lost text with ordinary retry history")
        legacy = self.put("lost text with an older isolated retry")
        self.build()
        self.jobs.queue(self.scope, new_id())
        with ExitStack() as opened:
            for revision, isolated in ((lost, False), (legacy, True)):
                self.sql("INSERT INTO serving.index_retry (tenant_id, scope_id, tier, program, revision_id, span_no,"
                         " attempts, retry_at, reason, isolated)"
                         " VALUES (%s,%s,'E1',%s,%s,0,2,'-infinity','payload_integrity',%s)",
                         (self.tenant, self.scope, analyzer.VERSION, revision, isolated))
                file = Path(self.inst.store.objects) / revision[:2] / revision
                aside = file.with_name(file.name + ".held")
                file.rename(aside)
                opened.callback(aside.rename, file)
            self.build("rebuild")
            retries = dict(self.sql("SELECT revision_id, attempts FROM serving.index_retry"
                                    " WHERE revision_id = ANY(%s) AND tier = 'E1'", ([lost, legacy],)))
            self.assertEqual(retries.get(lost), 1)
            self.assertEqual(retries.get(legacy), 1)
            with reads.read_snapshot(self.core_dsn) as conn:
                self.assertEqual(self.jobs.pending_requests(conn), 1)


class RotationPeer(test_increment16c7_db._SearchCase):
    def test_X27_rotation_checks_the_other_tiers_hole_at_joint_switch(self):
        self.put("a readable peer for both exact tiers")
        lost = self.put("a payload restored after one tier is staged")
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        state = test_increment16c7_db.RotationWithAHole.rotate(self)
        file = Path(self.inst.store.objects) / lost[:2] / lost
        aside = file.with_name(file.name + ".held")
        file.rename(aside)
        try:
            for _ in range(5):
                self.sql("UPDATE serving.index_retry SET retry_at = to_timestamp(attempts)")
                self.build("rebuild", tier="E1")
                if self.sql("SELECT e1_done FROM canonical.index_rotation WHERE NOT published") == [(True,)]:
                    break
            else:
                self.fail("E1 did not stage beside the lost text")
        finally:
            aside.rename(file)
        self.build("rebuild", tier="E2")
        self.assertEqual(state(), "pending", "the joint switch took a stale hole from E1")
        self.sql("UPDATE serving.index_retry SET retry_at = to_timestamp(attempts)")
        self.build("rebuild", tier="E1")
        self.assertEqual(state(), "published")
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(self.jobs.unprocessed_spans(conn, "E1"), 0)


class Restore(test_restore.RestoreCase):
    def test_W99_three_restore_cuts_keep_the_tag_and_honour_proved_deletion(self):
        caller = authz.Caller(self.owner, route="inspection")
        scope = self.ids["scope"]
        refs = [capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                       scope=scope, text=text).result["revision_id"]
                for text in (b"synthetic restored restricted target", b"ordinary survivor of the restore")]
        target = refs[0]
        session = sessions.session_open(
            self.committer, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
            integration_name="fixture", integration_build="p99", binding="conservative").result["session_id"]
        edit = rendering.parse(refs[1], 0, [{"insert_at": 0, "text": "Topic ", "link_ref": target,
                                             "basis": "synthetic context"}], [])
        linked = capture.add_rendering(self.committer, self.store, principal=self.owner, session_id=session,
                                       request_id=new_id(), scope=scope, edit=edit, marks=[],
                                       declarations=[{"kind": "none"}]).result["revision_id"]
        before_tag = self.archive_cls()
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))
        handler = ops.handlers["restriction_tag"]
        fields = {"target": target, "tag": "fixture"}
        with reads.read_snapshot(self.core_dsn) as conn:
            consent, _ = handler.question(conn, self.tenant, self.owner, fields)
        tagged = ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                         args={**fields, "consent": consent})
        self.assertEqual(tagged.outcome, "committed")
        between = self.archive_cls()
        tag_only = self.log.local.raw()
        preview = test_deletion.ReplayDeletion.archive_preview(self, target)
        request = new_id()
        args = {"preview_id": preview, "scope_id": scope, "actor_session": None}
        confirmed = ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
        self.assertEqual(confirmed.outcome, "committed")
        identity = confirmed.result["deletion_id"]
        deletion.finish(ops, identity)
        both = self.log.local.raw()
        for path, proof, deleted in ((before_tag, both, True), (before_tag, tag_only, False),
                                     (between, None, False)):
            with self.subTest(deleted=deleted, proof=proof is not None):
                restored = self.restore(path, surviving=proof, in_place=proof is not None)
                committer, _, _, restored_ops = self.opened(restored)
                with reads.read_snapshot(restored["core"]) as conn:
                    self.assertFalse(authz.readable(conn, caller, target))
                    self.assertEqual(authz._target(conn, target)[2], ["fixture"])
                    if deleted:
                        rows = deletion.restricted_receipt(conn, self.tenant, caller, identity)
                        self.assertEqual(rows, [("target", target, scope, "event"),
                                                ("authored_descendant", linked, scope, "rendering")])
                        self.assertFalse(authz.readable(conn, caller, linked))
                        # A scope-level read is unnecessary for an own restricted deletion.
                        scope_rights = authz.scope_rights

                        def without_read(conn, principal, home):
                            rights = scope_rights(conn, principal, home)
                            return rights - {"r"} if rights is not None and home == scope else rights

                        with patch.object(authz, "scope_rights", side_effect=without_read):
                            try:
                                historical = deletion.historical_confirmation(conn, restored_ops, caller, request)
                            except UpmsError as error:
                                self.fail(f"the restored owner confirmation was withheld: {error.code}")
                        self.assertEqual(historical, {"preview_id": preview, "bulk": False, "scope_id": scope})
                    else:
                        fresh = deletion.snapshot(conn, committer, caller, scope, {"revisions": [target]})
                        self.assertEqual(fresh["visible"], [["target", target, scope, ["event"]],
                                                            ["authored_descendant", linked, scope, ["rendering"]]])
