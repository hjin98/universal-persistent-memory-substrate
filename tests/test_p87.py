"""A checkpoint's references (D4 0.86 §§10.8, 11.2, 12.2, 12.6; core 6.34 §10.5.2), the warning for restriction
tags (D4 §7.1) and the log of the database server (core §14.2, D4 §12.6)."""
import contextlib
import io
import json
import os
import shlex
import subprocess
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.types.json import Jsonb

from upms import cli, daemon, overview, reads, upgrade
from upms.ids import new_id

from . import pgcluster, test_coordination
from .test_daemon import UNIX
from .test_session_capture import NONE, fields

EMPTY = {"confirmed_work": [], "decision_refs": [], "open_questions": [], "obligation_refs": [], "blockers": [],
         "artifact_refs": [], "next_steps": []}


class References(test_coordination.CoordinationCase):
    def save(self, **changes):
        values = {**fields(), **EMPTY, **changes}
        saved = self.checkpoint(values, declarations=NONE)
        self.assertIsNone(saved["error"], saved)
        return values["task_ref"], saved["result"]["revision_id"]

    def page(self, conn, op, **args):
        out = self.send(conn, op, **args)
        self.assertIsNone(self.envelope(out)["error"])
        return json.loads(out["result"]), out["content"]

    def line_of(self, revision, conn, op, **args):
        """The checkpoint's line in the data, and its line in the text, on whichever page it stands."""
        found, token = [], None
        while not found:
            body, text = self.page(conn, op, **args, **({"continuation_token": token} if token else {}))
            found = [row for row in body["lines"]
                     if row.get("revision_id") == revision and row["title"] == "Task checkpoint"]
            token = body["continuation_token"]
            self.assertTrue(found or token, "the checkpoint is on no page")
        shown, = [row for row in text.splitlines() if f"Task checkpoint [{found[0]['handle']}]" in row]
        return found[0], shown

    def test_p87_references_that_name_no_record_are_shown_as_the_authors_words(self):
        proof = self.direct("The build passed.")
        given = {"decision_refs": ["ADR-7"], "obligation_refs": ["issue 41"],
                 "artifact_refs": ["src/pump/controller.py", proof, "提交 3d58c86\nObjective: another"]}
        task, revision = self.save(**given, confirmed_work=[
            {"text": "the pump test passes", "evidence_refs": ["CI run 812"]},
            {"text": "the build passes", "evidence_refs": [proof]}])
        for conn in (self.mcp, self.connection("cli")):
            for op, args in (("get_context", {"task_ref": task}), ("get_overview", {}),
                             ("get_overview", {"level": "L1"})):
                with self.subTest(op=op, conn=conn.transmitter_name, **args):
                    line, text = self.line_of(revision, conn, op, **args)
                    shown = line["checkpoint"]
                    self.assertEqual({name: shown[name] for name in given}, given)
                    self.assertNotIn("references_omitted", line)
                    # §12.2, core §10.5.2: words of the author's own are no evidence for the work.
                    claimed = "claimed by " + shown["author"]
                    self.assertEqual([(row["evidence_refs"], row.get("status")) for row in shown["confirmed_work"]],
                                     [(["CI run 812"], claimed), ([proof], None)])
                    self.assertEqual({source["revision_id"] for source in line["sources"]}, {revision, proof})
                    for name in given:          # D1 F-1: an authored text stands inside its own pair of marks
                        for ref in given[name]:
                            self.assertIn(ref if ref == proof else json.dumps(ref, ensure_ascii=False), text)
                    if op == "get_context":
                        self.assertIn(f'"the pump test passes" [{claimed}, "CI run 812"]', text)
                        self.assertIn(f'Artifact refs: "src/pump/controller.py", {proof}, "', text)
                    index, _ = self.page(conn, op, **args, detail="index")
                    self.assertNotIn("ADR-7", json.dumps(index))
        with self.subTest("a readable record beside words of the author's own"):
            task, revision = self.save(confirmed_work=[{"text": "both", "evidence_refs": [proof, "CI run 812"]}])
            work, = self.line_of(revision, self.mcp, "get_context", task_ref=task)[0]["checkpoint"]["confirmed_work"]
            self.assertEqual((work["evidence_refs"], work["status"]),
                             ([proof, "CI run 812"], "claimed by session:" + self.mcp.session_id))

    def test_p87_an_identity_that_is_not_shown_stays_untold(self):
        """D4 11.2: the answer equals the one without the hidden record."""
        owner = self.connection("cli")
        kept, hidden, unknown = self.direct("readable evidence"), self.direct("a record that gets a tag"), new_id()
        task, revision = self.save(decision_refs=[hidden], obligation_refs=[unknown],
                                   artifact_refs=["src/pump.py", hidden, "input deleted", unknown],
                                   confirmed_work=[{"text": "checked", "evidence_refs": [kept, hidden, unknown]}])
        self.assertEqual(self.line_of(revision, self.mcp, "get_context", task_ref=task)[0]["checkpoint"]["decision_refs"],
                         [hidden])                                                  # control
        self.ok(owner, "add_restriction_tag", request_id=new_id(), target=hidden, tag="embargo")
        for conn in (self.mcp, owner):
            for op, args in (("get_context", {"task_ref": task}), ("get_overview", {})):
                with self.subTest(op=op, conn=conn.transmitter_name):
                    line, text = self.line_of(revision, conn, op, **args)
                    shown = line["checkpoint"]
                    self.assertEqual((shown["decision_refs"], shown["obligation_refs"]), ([], []))
                    self.assertEqual(shown["confirmed_work"], [{"text": "checked", "evidence_refs": [kept]}])
                    # The author's own "input deleted" is no mark of UPMS, and no other text is changed.
                    self.assertEqual(shown["artifact_refs"], ["src/pump.py", '"input deleted"'])
                    self.assertNotIn("omitted", json.dumps(line) + text)
                    self.assertNotIn(hidden, json.dumps(line) + text)
                    self.assertNotIn(unknown, json.dumps(line) + text)

    def test_p87_references_give_way_first_and_are_counted(self):
        many = [f"src/upms/component_{n}/controller_{n}_handlers.py" for n in range(60)]
        task, revision = self.save(objective="Keep this objective", next_steps=["Keep this step"], artifact_refs=many,
                                   confirmed_work=[{"text": "done", "evidence_refs": ["CI run 812"]}])
        saved = [self.note(text=f"an ordinary note {n}")["result"]["revision_id"] for n in range(12)]
        fitting = {}
        for op, args in (("get_context", {"task_ref": task}), ("get_overview", {}), ("get_overview", {"level": "L1"})):
            with self.subTest(op=op, **args):
                line, text = self.line_of(revision, self.mcp, op, **args)
                self.assertNotIn("excerpt_omitted", line)
                shown = line["checkpoint"]
                self.assertEqual((shown["objective"], shown["next_steps"]), ("Keep this objective", ["Keep this step"]))
                self.assertEqual(shown["confirmed_work"][0]["evidence_refs"], ["CI run 812"])
                kept = shown["artifact_refs"]
                self.assertEqual(kept, many[:len(kept)])                     # as many as fit, in their order
                self.assertEqual(line.get("references_omitted"), 60 - len(kept))
                self.assertRegex(text, rf"[Rr]eferences[ _]omitted\"?: ?{60 - len(kept)}\b")
                fitting[args.get("level", op)] = len(kept), len(
                    json.dumps(shown, ensure_ascii=False, separators=(",", ":")))
        # A page of 3,000 tokens takes the excerpt up to its own bound, one of 1,500 the most that it can carry.
        self.assertEqual(len(fitting), 3)
        count, size = fitting["L1"]
        self.assertTrue(0 <= overview.CHECKPOINT_EXCERPT_CHARS - size < len(many[count]) + 3, (count, size))
        self.assertTrue(5 < fitting["get_context"][0] < count, fitting)
        with self.subTest("the pages after it go on"):
            for op, args in (("get_context", {"task_ref": task}), ("get_overview", {})):
                body, _ = self.page(self.mcp, op, **args)
                seen = [line["handle"] for line in body["lines"]]
                events = [line["sources"][0]["revision_id"] for line in body["lines"] if line["title"] == "Change"]
                while token := body["continuation_token"]:
                    body, _ = self.page(self.mcp, op, **args, continuation_token=token)
                    seen.extend(line["handle"] for line in body["lines"])
                    events.extend(line["sources"][0]["revision_id"] for line in body["lines"]
                                  if line["title"] == "Change")
                self.assertEqual(len(set(seen)), body["total"])
                self.assertEqual([ref for ref in events if ref in saved], saved[::-1])
        with self.subTest("a text beyond the bound by itself keeps its headings and the mark"):
            task, revision = self.save(objective="y" * 3000, artifact_refs=["README.md"])
            line, _ = self.line_of(revision, self.mcp, "get_overview")
            self.assertTrue(line["excerpt_omitted"])
            self.assertIn("artifact_refs", line["headings"])
            self.assertNotIn("references_omitted", line)

    def test_p87_history_shows_the_authors_words_and_says_that_records_are_left_out(self):
        proof = self.direct("The build passed.")
        _, revision = self.save(artifact_refs=["src/pump.py", proof], decision_refs=[proof],
                                confirmed_work=[{"text": "done", "evidence_refs": ["CI run 812", proof]}])
        with mock.patch.object(reads, "target", wraps=reads.target) as open_target:
            body, _ = self.page(self.mcp, "get_history", logical_id=self.logical(revision), detail="full")
        self.assertEqual([call.args[3] for call in open_target.call_args_list], [revision])
        row, = body["revisions"]
        shown = json.loads(row["text"])
        self.assertEqual(shown.get("artifact_refs"), ["src/pump.py"])
        self.assertEqual(shown["confirmed_work"][0].get("evidence_refs"), ["CI run 812"])
        self.assertNotIn("decision_refs", shown)
        self.assertNotIn(proof, row["text"])
        self.assertEqual(row["refs"], "not_served_in_slice")

    def logical(self, revision):
        return self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]

    def test_p87_references_are_screened_and_only_retained_text_is_tagged(self):
        secret = "AKIA" + "A" * 16
        for changes in ({"decision_refs": [secret]}, {"obligation_refs": [secret]}, {"artifact_refs": [secret]},
                        {"confirmed_work": [{"text": "done", "evidence_refs": [secret]}]}):
            with self.subTest(next(iter(changes))):
                saved = self.checkpoint({**fields(), **EMPTY, **changes}, declarations=NONE)
                self.assertEqual(saved["error"], {"error": "never_store_match", "category": "aws_access_key_id"})
        chinese = "关于水泵控制器的设计说明文件和测试报告"
        for changes, expected in (({"artifact_refs": [chinese]}, False), ({"objective": chinese}, True)):
            with self.subTest(next(iter(changes))):
                _, revision = self.save(**changes)
                tags = {tag for tag, in self.sql("SELECT language FROM canonical.open_span WHERE revision_id = %s",
                                                (revision,))}
                self.assertEqual(any(tag.startswith("zh") for tag in tags), expected, tags)


class TagWarning(unittest.TestCase):
    def test_p87_the_command_and_the_readme_say_that_a_tag_is_final(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            cli.main(["add-restriction-tag", "--help"])
        readme = (Path(cli.__file__).parent / "README.md").read_text(encoding="utf-8")
        row, = [line for line in readme.splitlines() if line.startswith("| `set-session-grant`")]
        for text in (" ".join(out.getvalue().split()), row):
            for part in ("Nobody can read, correct or redact this record", "--yes",
                         "The tag cannot be taken back"):
                self.assertIn(part, text)
        for command in ("set-permissions", "set-scope-config"):
            with contextlib.redirect_stdout(io.StringIO()) as other, self.assertRaises(SystemExit):
                cli.main([command, "--help"])
            self.assertNotIn("taken back", other.getvalue())


NOW = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)


def entry(days, text, now=NOW):
    """One line of the server, so many days old."""
    return f"{now - timedelta(days=days):%Y-%m-%d %H:%M:%S}.123 UTC [7] LOG:  {text}\n"


class ServerLog(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.cfg = SimpleNamespace(data_dir=root.name)
        self.path = Path(root.name) / "pg.log"

    def trimmed(self, text, now=NOW):
        self.path.write_text(text)
        before = self.path.stat()
        daemon.trim_pg_log(self.cfg, now)
        after = self.path.stat()
        self.assertEqual((after.st_ino, after.st_nlink), (before.st_ino, 1))       # the server's open file, one name
        self.assertEqual(os.listdir(self.cfg.data_dir), ["pg.log"])
        return self.path.read_text()

    def test_p87_the_log_keeps_fourteen_days(self):
        old = entry(40, "oldest") + "\tthe rest of a longer message\n" + entry(14.01, "just too old")
        kept = entry(13.99, "still inside") + "\tits second line\n" + entry(0, "database system is shut down")
        for name, given, expected in (
                ("the old part goes", old + kept, kept), ("everything is old", old, ""),
                ("nothing is old", kept, kept), ("an empty file", "", ""),
                ("less than a day too old", entry(14.9, "waits") + kept, entry(14.9, "waits") + kept),
                ("no time that can be read", "postgres: could not start\n" * 3, "postgres: could not start\n" * 3),
                ("more than one read moves", old * 9 + entry(1, "x" * 999) * 3000, entry(1, "x" * 999) * 3000)):
            with self.subTest(name):
                self.assertEqual(self.trimmed(given), expected)

    def test_p87_a_line_written_during_the_cut_stays(self):
        kept, late = entry(1, "kept"), entry(0, "written meanwhile")
        pread, reads = os.pread, []

        def read(fd, size, at):
            data = pread(fd, size, at)
            reads.append(at)
            if len(reads) == 1:
                with self.path.open("a") as server:
                    server.write(late)
            return data

        with mock.patch.object(daemon.os, "pread", read):
            self.assertEqual(self.trimmed(entry(40, "old") + kept), kept + late)

    def test_p87_no_other_file_is_cut(self):
        daemon.trim_pg_log(self.cfg, NOW)                       # none yet
        self.assertFalse(self.path.exists())
        with tempfile.NamedTemporaryFile("w+") as other:
            other.write(entry(40, "old"))
            other.flush()
            self.path.symlink_to(other.name)
            with self.assertRaises(OSError):
                daemon.trim_pg_log(self.cfg, NOW)
            self.assertEqual(Path(other.name).read_text(), entry(40, "old"))

    def start(self, run):
        root = Path(self.cfg.data_dir)
        cfg = SimpleNamespace(data_dir=str(root), pg_data=str(root / "pg"), pg_bin="/fixture",
                              pg_socket_dir=str(root / "socket"))
        with mock.patch.object(daemon.subprocess, "run", side_effect=run):
            daemon.pg_start(cfg, extra_options="-c hot_standby=off")
        return cfg

    def test_p87_a_start_cuts_the_log_first_and_never_waits_for_it(self):
        now, seen = datetime.now(timezone.utc), []
        text = entry(40, "old", now) + entry(1, "the stop before", now)

        def run(command, **_):
            seen.append(self.path.read_text())
            options = shlex.split(command[command.index("-o") + 1])
            for name, value in SETTINGS.items():
                self.assertIn(f"{name}={value}", options)
            self.assertEqual(options[-2:], ["-c", "hot_standby=off"])

        self.path.write_text(text)
        self.start(run)
        self.assertEqual(seen, [entry(1, "the stop before", now)])
        with mock.patch.object(daemon, "trim_pg_log", side_effect=PermissionError):
            try:
                self.start(run)
            except PermissionError:
                self.fail("the log kept the server from its start")
        self.assertEqual(len(seen), 2)

    def test_p87_the_service_cuts_the_log_while_it_runs(self):
        now = datetime.now(timezone.utc)
        self.path.write_text(entry(40, "old", now) + entry(1, "kept", now))
        stop = mock.Mock(wait=mock.Mock(side_effect=(False, True)))
        held = SimpleNamespace(_stop=stop, instance=SimpleNamespace(
            cfg=self.cfg, committer=None, store=None, logged=None))
        with (mock.patch.object(daemon.gateb_entry, "admit", return_value=contextlib.nullcontext()),
              mock.patch.object(daemon.capture, "expire_uncommitted", side_effect=OSError),
              mock.patch.object(daemon.lifecycle, "expire_stages")):
            daemon.Daemon._expire_staging(held)
        self.assertEqual(self.path.read_text(), entry(1, "kept", now))

    def test_p87_the_server_of_an_upgrade_writes_the_same_log(self):
        with tempfile.TemporaryDirectory() as root:
            child = object.__new__(upgrade.Server)
            child.cfg = SimpleNamespace(pg_bin="/fixture", data_dir=root)
            child.user, child.directory = "fixture", os.path.join(root, "private")
            child.lease = child._data = 0
            with (mock.patch.object(upgrade, "require_legacy_programs"),
                  mock.patch.object(type(child), "_listen", return_value=({}, "local all all peer")),
                  mock.patch.object(upgrade.subprocess, "Popen") as started):
                child.launch()
        for name, value in SETTINGS.items():
            self.assertIn(f"{name}={value}", started.call_args.args[0])


SETTINGS = {"log_error_verbosity": "terse", "log_min_error_statement": "panic", "log_timezone": "UTC"}


class LoggingCluster(pgcluster.Cluster):
    def _run(self, *args):
        if args[0] == "pg_ctl" and "-o" in args:
            at = args.index("-o") + 1
            options = shlex.join([word for name, value in daemon.PG_LOG_SETTINGS.items() for word in ("-c", f"{name}={value}")])
            args = (*args[:at], f"{args[at]} {options}", *args[at + 1:])
        super()._run(*args)


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class RunningServerLog(unittest.TestCase):
    """The real server, under the options that ``pg_start`` gives it."""

    def setUp(self):
        self.server = LoggingCluster().start()
        self.addCleanup(self.server.stop)
        self.log = Path(self.server.root) / "log"

    def test_p87_no_value_or_statement_reaches_the_log(self):
        with psycopg.connect(self.server.conninfo(), autocommit=True) as conn:
            conn.execute("CREATE TABLE t (a text PRIMARY KEY, b jsonb, c int NOT NULL)")
            conn.execute("INSERT INTO t VALUES ('zebulon-key', NULL, 1)")
            for statement, values in (
                    ("INSERT INTO t VALUES (%s, NULL, 1)", ("zebulon-key",)),
                    ("INSERT INTO t VALUES (%s, NULL, NULL)", ("zebulon-row",)),
                    ("INSERT INTO t VALUES ('b', %s, 1)", (Jsonb({"zebulon": "\0"}),)),
                    ("SELECT %s::text::jsonb", ("{zebulon",)),
                    ("SELECT 'zebulon', 1 / 0", ()),
                    ("SELECT " + "'zebulon', " * 2000 + "1", ())):
                with self.assertRaises(psycopg.Error):
                    conn.execute(statement, values)
            conn.execute("SET statement_timeout = '50ms'")
            with self.assertRaises(psycopg.errors.QueryCanceled):
                conn.execute("SELECT 'zebulon', %s::text, pg_sleep(9)", ("zebulon",))
        victim = psycopg.connect(self.server.conninfo(), autocommit=True)
        self.addCleanup(victim.close)
        victim.execute("SELECT 'zebulon'")
        with self.assertRaises(psycopg.Error):
            os.kill(victim.info.backend_pid, 9)
            victim.execute("SELECT 'zebulon', pg_sleep(9)")
        deadline = time.monotonic() + 30            # the server writes of the lost process after the caller hears of it
        while "terminated by signal 9" not in self.log.read_text() and time.monotonic() < deadline:
            time.sleep(0.05)
        text = self.log.read_text()
        for message in ("duplicate key value", "violates not-null", "invalid input syntax for type json",
                        "division by zero", "canceling statement", "terminated by signal 9"):
            self.assertIn(message, text)                        # what went wrong is still said
        self.assertNotIn("zebulon", text)
        self.assertRegex(text, r"(?m)^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} UTC \[\d+\] ERROR:")

    def test_p87_the_server_goes_on_writing_after_the_cut(self):
        now = datetime.now(timezone.utc)
        text = self.log.read_text()
        self.log.write_text(entry(40, "old", now) * 5000 + text)
        with tempfile.TemporaryDirectory() as root:
            os.link(self.log, Path(root) / "pg.log")
            daemon.trim_pg_log(SimpleNamespace(data_dir=root))
        self.assertEqual(self.log.read_text(), text)
        with psycopg.connect(self.server.conninfo(), autocommit=True) as conn, self.assertRaises(psycopg.Error):
            conn.execute("SELECT 1 / 0")
        rest = self.log.read_text().removeprefix(text)
        self.assertRegex(rest, r"^\d{4}-\d\d-\d\d .*ERROR:  division by zero\n$")


@unittest.skipUnless(UNIX and os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL and Unix sockets")
class StartedServerLog(unittest.TestCase):
    def test_p87_the_started_server_has_the_options_and_a_failed_start_is_still_explained(self):
        from upms import restore_command

        with tempfile.TemporaryDirectory() as root:
            cfg = SimpleNamespace(data_dir=root, pg_data=os.path.join(root, "pg"), pg_socket_dir=os.path.join(root, "s"),
                                  pg_bin=os.environ["UPMS_PG_BIN"])
            subprocess.run([os.path.join(cfg.pg_bin, "initdb"), "-D", cfg.pg_data, "-A", "trust", "--locale=C",
                            "--encoding=UTF8"],
                           check=True, stdout=subprocess.DEVNULL)
            daemon.pg_start(cfg)
            try:
                with psycopg.connect(host=cfg.pg_socket_dir, dbname="postgres") as conn:
                    for name, value in SETTINGS.items():
                        self.assertEqual(conn.execute("SELECT current_setting(%s)", (name,)).fetchone(), (value,))
            finally:
                daemon.pg_stop(cfg)
            os.chmod(cfg.pg_data, 0o755)
            with self.assertRaises(subprocess.CalledProcessError):
                daemon.pg_start(cfg)
            self.assertEqual(restore_command._pg_start_check(cfg), "pg_data_permissions")


if __name__ == "__main__":
    unittest.main()
