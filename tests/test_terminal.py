"""The command line at a real terminal, in every language: nothing entered is cut without a word, an answer
is written whole in any encoding, and the terminal gets its state back (D4 §§8.1, 8.2, 13.2, 20)."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import pty
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import termios
import threading
import time
import unittest
from unittest import mock

from upms import capture, cli, config, crypto, terminal
from upms.errors import UpmsError
from upms.ids import new_id

from .test_daemon import DaemonCase, UNIX
from .test_lifecycle import LifecycleCase

SOURCE = str(Path(terminal.__file__).resolve().parents[1])
CHINESE = "数据库迁移计划"
LINE = 4095             # what Linux keeps of a line in line mode

# A shell with job control, without line editing: it starts one command and says how the terminal was left.
SHELL = r"""
import fcntl, json, os, signal, sys, termios, time
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
before = termios.tcgetattr(0)
pid = os.fork()
if not pid:
    os.setpgid(0, 0)
    signal.signal(signal.SIGTTOU, signal.SIG_IGN)
    os.tcsetpgrp(0, os.getpid())
    signal.signal(signal.SIGTTOU, signal.SIG_DFL)
    os.execv(sys.executable, [sys.executable, "-W", "ignore", *sys.argv[2:]])
signal.signal(signal.SIGTTOU, signal.SIG_IGN)
report = os.fdopen(int(sys.argv[1]), "w", buffering=1)
print(json.dumps({"pid": pid}), file=report)
while True:
    _, status = os.waitpid(pid, os.WUNTRACED)
    until = time.monotonic() + 5
    while (restored := termios.tcgetattr(0) == before) is False and time.monotonic() < until:
        time.sleep(0.02)
    os.tcsetpgrp(0, os.getpgrp())
    stopped = os.WIFSTOPPED(status)
    print(json.dumps({"stopped": stopped, "restored": restored,
                      "status": None if stopped else os.waitstatus_to_exitcode(status)}), file=report)
    if not stopped:
        break
    termios.tcsetattr(0, termios.TCSANOW, before)
    os.tcsetpgrp(0, pid)
    os.killpg(pid, signal.SIGCONT)
"""
# One read, and what came of it.
READER = r"""
import json, sys
from upms import terminal
from upms.errors import UpmsError
out = open(int(sys.argv[1]), "w", encoding="utf-8")
limit = int(sys.argv[2]) or None
try:
    text, runs = terminal.read("Memory: ", limit, document=sys.argv[3] == "document")
    json.dump({"text": text, "runs": runs}, out)
except UpmsError as error:
    json.dump(error.to_dict(), out)
except UnicodeError:
    json.dump({"error": "unicode"}, out)
"""


class Screen:
    """A terminal with a person at it. It marks a paste, and says so when asked, unless ``marks`` is false."""

    def __init__(self, case, *command, marks=True, environment=None, pass_fds=(), before=b""):
        self.master, self.slave = pty.openpty()
        case.addCleanup(os.close, self.master)
        case.addCleanup(os.close, self.slave)
        self.marks, self.shown = marks, bytearray()
        if before:
            os.write(self.master, before)
            time.sleep(0.2)
        report, given = os.pipe()
        self.report = os.fdopen(report)
        case.addCleanup(self.report.close)
        environment = {**os.environ, "PYTHONPATH": SOURCE, **(environment or {})}
        self.shell = subprocess.Popen([sys.executable, "-c", SHELL, str(given), *command], stdin=self.slave,
                                      stdout=self.slave, stderr=self.slave, start_new_session=True,
                                      pass_fds=(given, *pass_fds), env=environment)
        case.addCleanup(self.stop)
        os.close(given)
        threading.Thread(target=self.watch, daemon=True).start()
        self.pid = json.loads(self.report.readline())["pid"]

    def stop(self):
        if self.shell.poll() is None:
            for pid in (self.pid, self.shell.pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        self.shell.wait()

    def watch(self):
        try:
            while data := os.read(self.master, 65536):
                asked = b"\x1b[?2004$p"
                known = self.shown.count(asked)
                self.shown += data
                if self.marks and self.shown.count(asked) > known:
                    os.write(self.master, b"\x1b[?2004;1$y")
        except OSError:
            pass

    def wait(self, text, count=1):
        until = time.monotonic() + 30
        while self.shown.count(text) < count:
            if time.monotonic() > until:
                raise AssertionError(f"not shown: {text!r} in {bytes(self.shown[-300:])!r}")
            time.sleep(0.01)
        time.sleep(0.05)

    def enter(self, *pieces):
        for piece in pieces:
            data = piece if isinstance(piece, bytes) else piece.encode()
            while data:
                data = data[os.write(self.master, data[:4096]):]

    def paste(self, text, *, encoding="utf-8"):
        """As terminals send it: line ends as the Enter key, and marked if the program asked for marks."""
        data = text.encode(encoding).replace(b"\n", b"\r")
        self.enter(b"\x1b[200~" + data + b"\x1b[201~" if self.marks else data)

    def end(self):
        if not select.select([self.report], [], [], 30)[0]:
            raise AssertionError(f"the command still waits: {bytes(self.shown[-300:])!r}")
        return json.loads(self.report.readline())

    def left_for_the_shell(self):
        """What the next reader of the terminal would get."""
        attributes = termios.tcgetattr(self.slave)
        attributes[3] &= ~termios.ICANON
        termios.tcsetattr(self.slave, termios.TCSANOW, attributes)
        os.set_blocking(self.slave, False)
        try:
            return os.read(self.slave, 65536)
        except BlockingIOError:
            return b""


class Reading(unittest.TestCase):
    def reader(self, limit=0, document=False, **options):
        result, given = os.pipe()
        self.addCleanup(os.close, result)
        screen = Screen(self, "-c", READER, str(given), str(limit), "document" if document else "line",
                        pass_fds=(given,), **options)
        os.close(given)
        self.result = result
        return screen

    def outcome(self, screen):
        parts = []
        while True:
            self.assertTrue(select.select([self.result], [], [], 30)[0], f"still reading: {bytes(screen.shown[-300:])!r}")
            if not (data := os.read(self.result, 1 << 20)):
                break
            parts.append(data)
        end = screen.end()
        self.assertTrue(end["restored"], "the terminal keeps another state")
        return json.loads(b"".join(parts)) if parts else end["status"]

    def entered(self, *pieces, **options):
        screen = self.reader(**options)
        screen.wait(b"Memory: ")
        for piece in pieces:
            screen.enter(piece)
        return self.outcome(screen)

    def test_p88_a_long_typed_line_arrives_whole(self):
        for text in ("a" * 5000, CHINESE * 200, "A" + CHINESE * 200, "b" * (LINE - 1), "c" * LINE):
            with self.subTest(size=len(text.encode())):
                self.assertEqual(self.entered(text, "\r"), {"text": text, "runs": [[0, len(text.encode()), "A"]]})

    def test_p88_a_paste_arrives_whole_up_to_the_bound_and_is_refused_beyond_it(self):
        bound = capture.MAX_INLINE_BYTES
        whole = (CHINESE * 700 + "\n\t second line\n") * 50
        whole += "z" * (bound - len(whole.encode()))
        for text, expected in ((whole, {"text": whole, "runs": [[0, bound, "R"]]}),
                               (whole + "z", {"error": "capture_rejected", "reason": "too_large"})):
            with self.subTest(size=len(text.encode())):
                screen = self.reader(bound)
                screen.wait(b"Memory: ")
                screen.paste(text)
                screen.enter("\r")
                self.assertEqual(self.outcome(screen), expected)
                self.assertEqual(screen.left_for_the_shell(), b"")

    def test_p88_a_paste_with_control_characters_arrives_as_it_is_and_cannot_steer_the_terminal(self):
        text = "a\x04b\x7fc\x15d\x13e\x11f\x17g\x1b[2Jh\u202ei\x9bj\nk"
        screen = self.reader()
        screen.wait(b"Memory: ")
        screen.paste(text)
        screen.enter("\r")
        self.assertEqual(self.outcome(screen), {"text": text, "runs": None})
        shown = bytes(screen.shown).decode()
        for control in ("\x1b[2J", "\u202e", "\x9b", "\x7f"):
            self.assertNotIn(control, shown)
        self.assertIn("\\u001b[2J", shown)

    def test_p88_an_unmarked_paste_of_several_lines_is_refused_and_no_shell_gets_the_rest(self):
        for text in ("first line\nrm -r notes\n", "first line\n" + "x" * 9000 + "\nrm -r notes\n"):
            with self.subTest(size=len(text)):
                screen = self.reader(marks=False)
                screen.wait(b"Memory: ")
                screen.paste(text)
                self.assertEqual(self.outcome(screen), {"error": "capture_rejected", "reason": "incomplete_input"})
                self.assertEqual(screen.left_for_the_shell(), b"")

    def test_p88_a_line_that_the_kernel_cut_before_the_prompt_is_refused(self):
        early = "early " + "x" * 6000
        screen = self.reader(before=early.encode() + b"\r")
        self.assertEqual(self.outcome(screen), {"error": "capture_rejected", "reason": "incomplete_input"})
        screen = self.reader(before=b"early\r")
        self.assertEqual(self.outcome(screen)["text"], "early")

    def test_p88_an_end_key_that_came_before_the_prompt_ends_the_text(self):
        for before, document, expected in ((b"\x04", False, ""), (b"text\x04\x04", False, "text"),
                                           (b'{"a": 1}\r\x04', True, '{"a": 1}\n')):
            with self.subTest(before=before):
                screen = self.reader(before=before, document=document)
                self.assertEqual(self.outcome(screen)["text"], expected)

    def test_p88_the_erase_keys_remove_whole_characters(self):
        cases = ((("部署完成", "\x7f\x7f", "了\r"), "部署了"), (("e\u0301", "\x7f\r"), "e"), (("一二 三四", "\x17五\r"), "一二 五"),
                 (("一二", "\x15", "三\r"), "三"), (("✅", "\x7f\x7f\x7f", "x\r"), "x"),
                 (("完".encode()[:2], "完".encode()[2:] + b"\x7f", "成\r"), "成"))
        for pieces, expected in cases:
            with self.subTest(expected=expected):
                found = self.entered(*pieces)
                self.assertEqual(found, {"text": expected, "runs": [[0, len(expected.encode()), "A"]]})
        # Erasing reaches into a paste, but not over its line end.
        screen = self.reader()
        screen.wait(b"Memory: ")
        screen.paste("一\n二三")
        screen.enter("\x7f\x15\x7f", "四\r")
        self.assertEqual(self.outcome(screen), {"text": "一\n四", "runs": [[0, 7, "R"]]})

    def test_p88_erasing_clears_the_cells_that_the_text_took(self):
        screen = self.reader()
        screen.wait(b"Memory: ")
        screen.enter("a部\t", "\x7f", "b\x7f\x7f", "\r")
        self.outcome(screen)
        # "Memory: a部" ends in column 11, the tab in column 16.
        self.assertIn(b"\t" + b"\b \b" * 5 + b"b" + b"\b \b" * 3 + b"\r\n", bytes(screen.shown))

    def test_p88_the_end_key_and_interrupt(self):
        self.assertEqual(self.entered("\x04")["text"], "")
        self.assertEqual(self.entered("text", "\x04", "more", "\x04\x04")["text"], "textmore")
        screen = self.reader(document=True)
        screen.wait(b"Memory: ")
        long = '{"text": "' + "字" * 3000 + '",\r"b": 1}\r'
        screen.enter(long, "\x04")
        self.assertEqual(self.outcome(screen)["text"], long.replace("\r", "\n"))
        screen = self.reader()
        screen.wait(b"Memory: ")
        screen.enter("some text", "\x03")
        self.assertEqual(self.outcome(screen), -signal.SIGINT)

    def test_p100_eof_refuses_pending_input_in_the_same_read(self):
        for document, raw in ((False, b"text\x04\x04trailing"), (True, b"text\r\x04trailing"),
                              (False, b"\x04trailing")):
            with self.subTest(document=document, raw=raw):
                screen = self.reader(document=document)
                screen.wait(b"Memory: ")
                screen.enter(raw)
                self.assertEqual(self.outcome(screen), {"error": "capture_rejected", "reason": "incomplete_input"})
                self.assertEqual(screen.left_for_the_shell(), b"")

    def test_p88_a_stop_gives_the_shell_its_terminal_and_a_long_line_still_arrives_after_it(self):
        text = CHINESE * 300
        for stop in ("key", "signal"):
            with self.subTest(stop=stop):
                screen = self.reader()
                screen.wait(b"Memory: ")
                screen.enter("前")
                screen.wait("前".encode())
                if stop == "key":
                    screen.enter("\x1a")
                else:
                    os.kill(screen.pid, signal.SIGSTOP)
                end = screen.end()
                self.assertEqual(end, {"stopped": True, "restored": stop == "key", "status": None})
                screen.wait("Memory: ".encode() + b"\x1b[?2004h" + "前".encode())
                screen.enter(text, "\r")
                self.assertEqual(self.outcome(screen)["text"], "前" + text)

    def test_p88_a_killed_reader_leaves_the_terminal_as_it_was(self):
        for number in (signal.SIGKILL, signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=number.name):
                screen = self.reader()
                screen.wait(b"$p")
                self.assertFalse(termios.tcgetattr(screen.slave)[3] & termios.ICANON)
                os.kill(screen.pid, number)
                self.assertEqual(screen.end(), {"stopped": False, "restored": True, "status": -number})
                screen.wait(b"\x1b[?2004l")

    def test_p88_the_guard_leaves_a_terminal_that_the_shell_has_taken_back(self):
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        saved = termios.tcgetattr(slave)

        def without(flags):
            changed = [*saved[:6], list(saved[6])]
            changed[3] &= ~flags
            changed[6][termios.VMIN], changed[6][termios.VTIME] = 1, 0
            return changed

        unlined, shell = without(termios.ICANON | termios.ECHO), without(termios.ICANON | termios.ISIG)
        for present, expected in ((unlined, saved), (shell, shell)):
            termios.tcsetattr(slave, termios.TCSANOW, present)
            subprocess.run([sys.executable, "-I", "-S", "-c", terminal._GUARD, repr(saved), repr(unlined)],
                           stdin=subprocess.DEVNULL, stdout=slave, check=True)
            self.assertEqual(termios.tcgetattr(slave), expected)

    def test_p88_a_terminal_of_another_encoding_is_read_in_it_or_refused(self):
        gbk = {"PYTHONIOENCODING": "gbk"}
        text = "部署完成"
        found = self.entered(text.encode("gbk"), "说".encode("gbk"), "\x7f\r", environment=gbk)
        self.assertEqual(found, {"text": text, "runs": [[0, len(text.encode()), "A"]]})
        # These GBK bytes are valid UTF-8 too, and UTF-8 bytes are valid Latin-1.
        self.assertEqual(self.entered("模式".encode("gbk"), "\r", environment=gbk), {"error": "unicode"})
        self.assertEqual(self.entered(text, "\r", environment={"PYTHONIOENCODING": "latin-1"}), {"error": "unicode"})
        self.assertEqual(self.entered(text.encode("gbk"), "\r"), {"error": "unicode"})


class Piped(unittest.TestCase):
    def piped(self, data, encoding="utf-8", limit=100):
        stream = io.TextIOWrapper(io.BytesIO(data), encoding=encoding)
        with mock.patch("sys.stdin", stream):
            return terminal.read("Memory: ", limit)[0]

    def test_p88_piped_text_is_read_as_it_was_meant_or_refused(self):
        self.assertEqual(self.piped("数据".encode()), "数据")
        self.assertEqual(self.piped("数据".encode("gbk"), "gbk"), "数据")
        for data, encoding in (("数据".encode("gbk"), "utf-8"), ("数据".encode(), "latin-1"), ("数据".encode(), "gbk"),
                               ("模式".encode("gbk"), "gbk")):
            with self.subTest(data=data, encoding=encoding), self.assertRaises(UnicodeError):
                self.piped(data, encoding)
        self.assertEqual(self.piped("数".encode() * 33 + b"x"), "数" * 33 + "x")
        with self.assertRaises((UpmsError, UnicodeError)) as refused:       # the bound falls inside a character
            self.piped("数".encode() * 34)
        self.assertEqual(getattr(refused.exception, "fields", None), {"reason": "too_large"})

    def test_p88_an_argument_is_read_as_it_was_meant_or_refused(self):
        with mock.patch.object(sys, "getfilesystemencoding", return_value="latin-1"), \
                mock.patch.object(os, "fsencode", lambda text: text.encode("latin-1", "surrogateescape")):
            self.assertEqual(terminal.argument("é"), "é")
            with self.assertRaises(UnicodeError):
                terminal.argument("数据".encode().decode("latin-1"))
        with self.assertRaises(UnicodeError):
            terminal.argument(os.fsdecode(b"\xca\xfd"))


class Answers(unittest.TestCase):
    def test_p88_a_cut_or_undecodable_line_confirms_nothing(self):
        from upms import restore, restore_command

        cut = "yes" + " " * (LINE - 4)
        screen = Screen(self, "-c", "from upms import restore_command as r; print('approved', r._approved('Go?'))")
        screen.wait(b"continue: ")
        screen.enter(cut + " but not this one\r")
        screen.wait(b"approved")
        screen.end()
        self.assertIn(b"approved False", bytes(screen.shown))
        with mock.patch("builtins.input", side_effect=UnicodeDecodeError("utf-8", b"\xff", 0, 1, "")):
            self.assertFalse(restore_command._approved("Go?"))
        for line, expected in ((cut, False), ("yes ", True)):
            with mock.patch("builtins.input", return_value=line):
                self.assertIs(restore_command._approved("Go?"), expected)
        # The same line does not make a surviving log a witness either (Amendment 4 of D4 0.85).
        owner = restore.LiveOwner(b"", "tenant", lambda: contextlib.nullcontext((None, b"")))
        for line, expected in ((cut, "invalid"), ("yes ", "yes")):
            with mock.patch("builtins.input", return_value=line), mock.patch.object(restore, "_verified_owner"), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(restore._ask(b"", b"", None, owner).answer, expected)


class Refusals(unittest.TestCase):
    def test_p88_the_free_text_of_a_refusal_never_reaches_the_terminal(self):
        error = io.StringIO()
        with mock.patch.object(cli.config, "load"), contextlib.redirect_stderr(error), \
                mock.patch.object(cli, "_client", side_effect=UpmsError("plan_invalid", reason="部署\x1b[2J\r\u202e")):
            self.assertEqual(cli.main(["ping"]), 1)
        self.assertEqual(error.getvalue(), "upms: plan_invalid\n")

    def test_p88_init_refuses_a_path_before_it_makes_anything(self):
        for name in ("数据", "\udcff"):
            with self.subTest(name=ascii(name)), tempfile.TemporaryDirectory() as root:
                error = io.StringIO()
                with contextlib.redirect_stderr(error):
                    code = cli.main(["init", "--data-dir", f"{root}/{name}", "--config-dir", f"{root}/c",
                                     "--runtime-dir", f"{root}/r"])
                self.assertEqual((code, os.listdir(root)), (1, []))
                self.assertIn("initialization refused: ", error.getvalue())


class Released(unittest.TestCase):
    """A send ends when the whole answer was written, and only then (D4 §13.2)."""

    NOTE = "部署完成 ✅ 회의 £ 😀"

    def released(self, stream, note=NOTE, as_json=False):
        client = mock.Mock()
        reply = {"envelope": '{"error":null}', "right_id": "r", "content": json.dumps(note, ensure_ascii=False),
                 "result": json.dumps({"text": note}, ensure_ascii=False)}
        failure = None
        with mock.patch("sys.stdout", stream):
            if stream is not None:
                terminal.escape_unencodable(stream)
            try:
                cli._print_released(client, reply, as_json=as_json)
            except (OSError, UnicodeError) as error:
                failure = error
        return [call.args[0] for call in client.call.call_args_list], failure

    def test_p88_an_answer_is_written_whole_in_every_encoding_and_decodes_to_the_same_text(self):
        for encoding in ("gbk", "latin-1", "ascii", "shift_jis", "utf-8"):
            for as_json in (False, True):
                with self.subTest(encoding=encoding, as_json=as_json):
                    raw = io.BytesIO()
                    stream = io.TextIOWrapper(raw, encoding=encoding)
                    calls, failure = self.released(stream, as_json=as_json)
                    self.assertEqual((calls, failure), (["begin_send", "end_send"], None))
                    lines = raw.getvalue().decode(encoding).splitlines()
                    try:
                        said = [json.loads(line) for line in lines]
                    except ValueError:
                        self.fail(f"a line does not decode: {lines}")
                    if as_json:
                        self.assertEqual(said, [{"envelope": {"error": None}, "result": {"text": self.NOTE},
                                                 "rendering": json.dumps(self.NOTE, ensure_ascii=False)}])
                    else:
                        self.assertEqual(said[1:], [{"text": self.NOTE}, self.NOTE])
        self.assertIn("部署完成", raw.getvalue().decode())

    def test_p88_an_answer_that_was_not_written_whole_does_not_end_its_send(self):
        with open("/dev/full", "w") as full:
            calls, failure = self.released(full)
            with open(os.devnull, "w") as nowhere:          # what is still buffered would fail again
                os.dup2(nowhere.fileno(), full.fileno())
            self.assertEqual(calls, ["begin_send"])
            self.assertIsInstance(failure, cli.OutputFailed)
        calls, failure = self.released(None)
        self.assertEqual(calls, [])
        self.assertIsInstance(failure, cli.OutputFailed)

    def test_p100_a_stalled_answer_reports_the_deadline_and_leaves_the_send_open(self):
        child = """
import json, sys
from upms import cli
class Client:
    def call(self, operation, **args):
        print(operation, file=sys.stderr, flush=True)
cli._print_released(Client(), {"right_id": "fixture", "envelope": '{"error":null}',
    "result": json.dumps({"text": "word " * 1000000}), "content": '"fixture"'})
"""
        with subprocess.Popen([sys.executable, "-c", child], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                proc.wait(timeout=8)       # Keep the reader connected without consuming the answer.
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                self.fail("the stalled answer never reached its deadline")
            self.assertEqual(proc.returncode, 3)
            prefix = proc.stdout.read()
            self.assertTrue(prefix.startswith(b'{"error":null}\n'))
            self.assertNotIn(b'"fixture"', prefix)
            self.assertEqual(proc.stderr.read().splitlines(),
                             [b"begin_send", b"upms: output deadline expired. The answer may be incomplete."])


# ``upms`` itself. Only the way to the service differs: a socket pair takes the place of the named socket.
COMMAND = r"""
import os, socket, sys
from upms import cli
def connect(self):
    self._sock = socket.socket(fileno=int(sys.argv[1]))
    self._r, self._w = self._sock.makefile("rb"), self._sock.makefile("wb")
    self.hello = self._exchange(self.greeting())["result"]
    return self
cli.Client.connect = connect
raise SystemExit(cli.main(sys.argv[2:]))
"""


def write_configuration(cfg, path):
    settings = cfg.settings()
    settings.pop("schema")
    sessions = settings.pop("sessions")
    path.write_bytes(config.render(**settings, **sessions))


class Served(LifecycleCase):
    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "config.toml"
        write_configuration(self.cfg, self.path)

    def command(self, *arguments):
        """The program's arguments and the descriptors it needs."""
        front, back = socket.socketpair()
        self.addCleanup(front.close)
        threading.Thread(target=self.d._serve_socket, args=(back,), daemon=True).start()
        return ("-c", COMMAND, str(front.fileno()), "--config", str(self.path), *arguments), (front.fileno(),)

    def at_terminal(self, *arguments, **options):
        command, descriptors = self.command(*arguments)
        return Screen(self, *command, pass_fds=descriptors, **options)

    def run_piped(self, *arguments, data=b"", **environment):
        command, descriptors = self.command(*arguments)
        done = subprocess.run([sys.executable, "-W", "ignore", *command], input=data, capture_output=True,
                              pass_fds=descriptors, env={**os.environ, "PYTHONPATH": SOURCE, **environment}, timeout=60)
        self.assertNotIn(b"Traceback", done.stderr)
        return done

    def stored(self):
        """The bytes of the newest note and the classes of its spans."""
        revision, payload, key_id, version, wrapped, scope_key = self.sql(
            "SELECT revision_id, payload_ref, key_id, key_version, wrapped_key, scope_key_ref FROM canonical.event e"
            " JOIN canonical.key_inventory k ON k.subject_ref = revision_id AND key_kind = 'unit_data'"
            " WHERE e.tenant_id = %s ORDER BY e.commit_position DESC LIMIT 1", (self.tenant,))[0]
        unit, digest, _ = capture.parse_payload_ref(payload)
        key = self.inst.committer.unwrap(key_id, version, unit, bytes(wrapped), scope_key)
        text = crypto.open_sealed(key, self.tenant, unit, "payload", self.inst.store.get(unit, digest))
        return bytes(text), {row[0] for row in self.sql(
            "SELECT source_class FROM canonical.span WHERE revision_id = %s", (revision,))}

    def newest(self):
        return self.sql("SELECT revision_id FROM canonical.event WHERE tenant_id = %s"
                        " ORDER BY commit_position DESC LIMIT 1", (self.tenant,))[0][0]

    def count(self):
        return self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,))[0][0]

    def add(self, screen):
        end = screen.end()
        self.assertEqual((end["status"], end["restored"]), (0, True), bytes(screen.shown[-400:]))

    def test_p88_the_stored_bytes_are_those_entered_at_the_prompt(self):
        typed = CHINESE * 200
        pasted = "第一行 " + CHINESE * 900 + "\n第二行 " + "y" * 9000 + "\n"
        largest = "全" * (capture.MAX_INLINE_BYTES // 3) + "x" * (capture.MAX_INLINE_BYTES % 3)
        for text, how, expected in ((typed, "enter", {"A"}), (pasted, "paste", {"R"}), (largest, "paste", {"R"})):
            with self.subTest(how=how, size=len(text.encode())):
                screen = self.at_terminal("add")
                screen.wait(b"Memory: ")
                getattr(screen, how)(text)
                screen.enter("\r")
                self.add(screen)
                self.assertEqual(self.stored(), (text.encode(), expected))

    def test_p88_what_cannot_be_read_whole_is_refused_and_the_file_option_is_named(self):
        before = self.count()
        screen = self.at_terminal("add", marks=False)
        screen.wait(b"Memory: ")
        screen.paste("first line\nsecond line\n")
        self.assertEqual(screen.end()["status"], 1)
        screen.wait(b"incomplete_input")
        self.assertIn(b"upms add --file", bytes(screen.shown))
        for arguments, data in ((("add",), "数据".encode("gbk")), (("add",), b"x" * (capture.MAX_INLINE_BYTES + 1)),
                                (("add", os.fsdecode("数据".encode("gbk"))), b"")):
            done = self.run_piped(*arguments, data=data)
            self.assertEqual(done.returncode, 1)
            self.assertIn(b"upms add --file", done.stderr)
            self.assertIn(b"too_large" if len(data) > 100 else b"invalid_utf8", done.stderr)
        self.assertEqual(self.count(), before)

    def test_p100_a_marked_paste_is_stored_with_its_line_ends_or_refused(self):
        """Only a carriage return alone changes: terminals send it for the line end of the clipboard."""
        exact = b"one\r\ntwo\x03\x1a\x1c\nlast\n"
        screen = self.at_terminal("add")
        screen.wait(b"Memory: ")
        screen.enter(b"\x1b[200~one\r")
        time.sleep(0.3)                         # the pair comes in two reads
        screen.enter(b"\ntwo\x03\x1a\x1c\rlast\n\x1b[201~\r")
        self.add(screen)
        self.assertEqual(self.stored(), (exact, {"R"}))
        before = self.count()
        for literal in (b"\x1b[200~", b"\x1b[201~", b"\x1b[201~\x1b[200~", b"\x1b[201~\n"):
            with self.subTest(literal=literal):
                screen = self.at_terminal("add")
                screen.wait(b"Memory: ")
                screen.enter(b"\x1b[200~one" + literal + b"two\x1b[201~\r")
                self.assertEqual(screen.end(), {"stopped": False, "restored": True, "status": 1})
                self.assertIn(b"Nothing was saved.", bytes(screen.shown))
                self.assertIn(b"upms add --file", bytes(screen.shown))
                self.assertEqual(self.count(), before)

    def test_p88_a_long_line_of_json_at_the_terminal_is_read_whole(self):
        revision = self.run_piped("add", data=b"The rollout is on Friday.").stdout.decode().strip()
        screen = self.at_terminal("correct")
        try:
            screen.wait(b"$p")
        except AssertionError:                  # line mode: its loss shows in what is stored
            pass
        text = CHINESE * 600
        screen.enter('{"target_revision": "%s",\r"replacement": "%s"}\r' % (revision, text), "\x04")
        self.add(screen)
        self.assertEqual(self.stored()[0], text.encode())

    def test_p88_a_whole_exchange_in_a_locale_that_is_not_utf8(self):
        places = tempfile.mkdtemp(dir=self.root)
        for name, language, charset in (("zh_CN.GBK", "zh_CN", "GBK"), ("en_US.ISO-8859-1", "en_US", "ISO-8859-1")):
            if shutil.which("localedef") is None or subprocess.run(
                    ["localedef", "-i", language, "-f", charset, os.path.join(places, name)],
                    capture_output=True).returncode:
                self.skipTest("the sources of the locales are not installed")
        gbk = {"LOCPATH": places, "LC_ALL": "zh_CN.GBK"}
        latin = {"LOCPATH": places, "LC_ALL": "en_US.ISO-8859-1"}
        text = "部署完成"
        file = os.path.join(os.fsencode(self.path.parent), (text + ".md").encode("gbk"))
        with open(file, "wb") as f:
            f.write((text + " ✅").encode())
        for arguments, data, stored in ((("add", text.encode("gbk")), b"", text), (("add",), text.encode("gbk"), text),
                                        (("add", "--file", file), b"", text + " ✅")):
            done = self.run_piped(*arguments, data=data, **gbk)
            self.assertEqual((done.returncode, self.stored()[0]), (0, stored.encode()), done.stderr)
        revision = self.newest()
        shown = self.run_piped("expand", revision, "--detail", "full", **gbk)
        self.assertIn((text + r" \u2705").encode("gbk"), shown.stdout)
        shown = self.run_piped("expand", revision, "--detail", "full", **latin)
        self.assertEqual(shown.returncode, 0)
        self.assertIn(rb"\u90e8\u7f72\u5b8c\u6210 \u2705", shown.stdout)
        screen = self.at_terminal("add", environment=gbk)
        screen.wait(b"Memory: ")
        screen.enter((text + "吗").encode("gbk"), "\x7f\r")
        self.add(screen)
        self.assertEqual(self.stored(), (text.encode(), {"A"}))
        # UTF-8 bytes under Latin-1: which text is meant is not certain. Nothing is stored as other letters.
        before = self.count()
        for arguments, data in ((("add", text.encode()), b""), (("add",), text.encode())):
            self.assertEqual(self.run_piped(*arguments, data=data, **latin).returncode, 1)
        self.assertEqual(self.run_piped("search", text.encode(), **latin).returncode, 2)
        self.assertEqual(self.count(), before)

    def test_p88_files_with_any_name_are_read(self):
        folder = os.fsencode(self.path.parent)
        for name in ("会议纪要.md".encode(), "会议.md".encode("gbk"), "a\nb.md".encode()):
            with self.subTest(name=name):
                path = os.path.join(folder, name)
                text = f"文件 {name!r}".encode()
                with open(path, "wb") as file:
                    file.write(text)
                done = self.run_piped("add", "--file", path)
                self.assertEqual((done.returncode, self.stored()), (0, (text, {"R"})), done.stderr)
        for option in (("--config", os.path.join(folder, b"\xff.toml")), ("add", "--file", os.path.join(folder, b"\xff.md"))):
            done = self.run_piped(*option, *(("ping",) if option[0] == "--config" else ()))
            self.assertIn(done.returncode, (1, 2))
        done = self.run_piped("restore", "repair-payloads", "--archive", os.path.join(folder, b"\xff.a"), "--kit", b"\xff",
                              "--recovery-key", b"\xff")
        self.assertEqual(done.returncode, 1)
        self.assertIn(b"not valid UTF-8", done.stderr)
        done = self.run_piped("search", b"\xff")
        self.assertEqual(done.returncode, 2)
        self.assertIn(b"not valid UTF-8", done.stderr)

    def test_p88_the_right_is_sent_after_a_whole_answer_and_aborted_after_a_part(self):
        note = f"进度 ✅ {new_id()} " + CHINESE * 3000
        self.assertEqual(self.run_piped("add", data=note.encode()).returncode, 0)
        revision = self.newest()
        states = ("SELECT state FROM canonical.release_right WHERE tenant_id = %s ORDER BY right_id")

        def settled(known):
            until = time.monotonic() + 20
            while True:
                found = sorted(state for (state,) in self.sql(states, (self.tenant,)))
                for state in known:
                    found.remove(state)
                if found not in (["sending"], ["uncertain"]) or time.monotonic() > until:
                    return found
                time.sleep(0.1)

        def now():
            return sorted(state for (state,) in self.sql(states, (self.tenant,)))

        for encoding in ("gbk", "latin-1"):
            known = now()
            done = self.run_piped("expand", revision, "--detail", "full", PYTHONIOENCODING=encoding)
            self.assertEqual(done.returncode, 0, done.stderr)
            excerpts = [json.loads(line) for line in done.stdout.decode(encoding).splitlines()
                        if line.startswith('"')]
            self.assertEqual(excerpts, [note])
            self.assertEqual(settled(known), ["sent"])
        known = now()
        command, descriptors = self.command("expand", revision, "--detail", "full")
        with open("/dev/full", "wb") as full:
            done = subprocess.run([sys.executable, "-W", "ignore", *command], stdout=full, stderr=subprocess.PIPE,
                                  pass_fds=descriptors, env={**os.environ, "PYTHONPATH": SOURCE}, timeout=60)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stderr, b"upms: the answer was not written to its end: OSError\n")
        # The socket pair binds the server's peer to this still-running test process.
        trace = now()
        for state in known:
            trace.remove(state)
        self.assertEqual(trace, ["sending"])

    def test_p88_no_text_of_a_note_steers_the_terminal_or_repaints_the_question(self):
        text = "notes\x1b[2J\x1b[1;1HConfirm\r\x1b]0;t\x07\x9b1A\u202e\u2066\x7f\x08 end"
        self.assertEqual(self.run_piped("add", data=text.encode()).returncode, 0)
        revision = self.newest()
        for arguments in (("expand", revision, "--detail", "full"), ("history", revision), ("overview",),
                          ("evidence", revision), ("delete", revision)):
            with self.subTest(command=arguments[0]):
                screen = self.at_terminal(*arguments)
                if arguments[0] == "delete":
                    screen.wait(b"typing yes: ")
                    screen.enter("no\r")
                screen.end()
                time.sleep(0.1)
                shown = bytes(screen.shown).decode().replace("\r\n", "\n")
                if arguments[0] == "delete":
                    # The confirmation reader's own bracketed-paste protocol is terminal layout.
                    for mark in ("\x1b[?2004h", "\x1b[?2004$p", "\x1b[?2004l"):
                        shown = shown.replace(mark, "")
                self.assertNotIn("Traceback", shown)
                for control in "\x1b\r\x07\x9b\u202e\u2066\x7f\x08":
                    self.assertNotIn(control, shown)
        self.assertEqual(terminal.visible("a\x1b[2J\n\u202eb"), "a\\u001b[2J\\u000a\\u202eb")


@unittest.skipUnless(UNIX, "needs Unix-domain sockets")
class OverTheSocket(DaemonCase):
    def test_p100_the_deadline_aborts_the_right_when_the_send_owner_exits(self):
        owner = self.connection("cli")
        saved = self.call(owner, "capture_direct", request_id=new_id(), text="long reply of fixture notes. " * 5000)
        self.assertEqual(saved.get("result", {}).get("outcome"), "committed", saved)
        revision = saved["result"]["result"]["revision_id"]
        path = Path(self.root) / "output-config.toml"
        write_configuration(self.cfg, path)
        Path(self.cfg.socket).parent.mkdir(mode=0o700, exist_ok=True)
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(self.cfg.socket)
            self.addCleanup(Path(self.cfg.socket).unlink, missing_ok=True)
            listener.listen()

            def serve():
                back, _ = listener.accept()
                self.d._serve_socket(back)

            peer = threading.Thread(target=serve, daemon=True)
            peer.start()
            with subprocess.Popen([sys.executable, "-m", "upms.cli", "--config", str(path), "expand", revision,
                                   "--detail", "full"], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                    self.fail("the stalled answer never reached its deadline")
                self.assertEqual(proc.returncode, 3, proc.stderr.read() if proc.returncode != 3 else None)
                self.assertIn(b"output deadline", proc.stderr.read())
                self.assertTrue(proc.stdout.read())
            peer.join(5)
        self.inst.settle_exited()
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE tenant_id = %s", (self.tenant,)),
                         [("aborted",)])

    def test_p88_upms_add_stores_a_long_line_through_the_real_socket(self):
        path = os.path.join(self.root, "config.toml")
        write_configuration(self.cfg, Path(path))
        self.d._stop.clear()
        self.d.bind()
        served = threading.Thread(target=self.d.serve_forever, daemon=True)
        served.start()
        try:
            screen = Screen(self, "-m", "upms.cli", "--config", path, "add")
            screen.wait(b"Memory: ")
            screen.enter(CHINESE * 200, "\r")
            Served.add(self, screen)
            self.assertEqual(Served.stored(self), ((CHINESE * 200).encode(), {"A"}))
        finally:
            self.d.shutdown()
            served.join(5)
