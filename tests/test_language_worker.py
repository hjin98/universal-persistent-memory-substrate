"""The language identifier in its own process (D4 §8.3, §9.6; F-CT2-02).

``Equality``: batches change nothing. The expected spans are those of the frozen serial identifier in
``reference_language``. ``Process``: what the process may hold and show, and how it ends. These run the real
process; none needs a database."""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path
import random
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from upms import lang, language_worker
from upms.errors import UpmsError
from upms.process import elapsed

from . import reference_language
from .child_environment import ChildEnvironments
from .test_lang import EVALUATION

WORDS = {
    "en": "the recovery log keeps every record before a commit so that its owner reads later notes about storage",
    "fr": "le journal de récupération garde chaque note avant la validation donc le propriétaire peut lire",
    "de": "das protokoll speichert jeden eintrag vor dem abschluss damit der besitzer später lesen kann",
    "es": "el registro guarda cada nota antes de confirmar para que la persona dueña pueda leer más tarde",
    "ru": "журнал хранит каждую запись перед фиксацией чтобы владелец мог прочитать позже вопрос о системе",
    "uk": "журнал зберігає кожен запис перед фіксацією щоб власник міг прочитати пізніше питання про систему",
    "ar": "السجل يحفظ كل ملاحظة قبل التأكيد حتى يتمكن المالك من القراءة لاحقا سؤال عن النظام",
    "el": "το ημερολόγιο κρατά κάθε σημείωση πριν από την επιβεβαίωση ώστε ο ιδιοκτήτης να διαβάσει",
    "ko": "기록은 모든 메모를 저장하고 소유자는 나중에 읽을 수 있다 질문 시스템",
    "hi": "यह लॉग हर नोट को रखता है ताकि मालिक बाद में पढ़ सके सवाल प्रणाली",
}
UNSPACED = ("恢复日志先于规范存储写入因此已确认的提交在崩溃后仍然保留", "恢復日誌先於規範存儲寫入因此已確認的提交仍然保留",
            "復元ログは正準ストアより先に書き込まれます。このメモは後で読みます。")
ODD = " .,;:!?\n\t0123456789-_()[]😀\u0301\u200d。！？、abcéжк漢かカ한ا𐌰"


def sentence(rng, language=None):
    words = WORDS[language or rng.choice(sorted(WORDS))].split()
    chosen = [rng.choice(words) + (rng.choice(",;:") if rng.random() < 0.12 else "") for _ in range(rng.randint(1, 16))]
    return " ".join(chosen)


def prose(rng, size, languages=("en",)):
    """At least ``size`` bytes of sentences."""
    out, length = [], 0
    while length < size:
        out.append(sentence(rng, rng.choice(languages)).capitalize() + rng.choice(". ") + " ")
        length += len(out[-1].encode())
    return "".join(out)


def generated(rng):
    """One short text of a random kind: sentences of several scripts, a switch inside a sentence, clauses
    without a sentence end, characters without order, and marks or spaces alone."""
    kind = rng.randrange(6)
    if kind == 0:
        return "".join(rng.choice((sentence(rng), rng.choice(UNSPACED)[:rng.randint(1, 30)]))
                       + rng.choice(". |? |。|\n| |".split("|")) for _ in range(rng.randint(1, 7)))
    if kind == 1:
        return sentence(rng) + rng.choice((", ", "; ", ": ", " ", " - ")) + sentence(rng)
    if kind == 2:
        return "".join(f'"{rng.choice(WORDS["en"].split())}": "{sentence(rng)}",\n' for _ in range(rng.randint(1, 5)))
    if kind == 3:
        return "".join(rng.choice(ODD) for _ in range(rng.randint(0, 50)))
    if kind == 4:
        return "".join(rng.choice(" .,\n42!") for _ in range(rng.randint(0, 9)))
    return prose(rng, rng.randint(40, 700), rng.sample(sorted(WORDS), rng.randint(1, 3)))


class Equality(unittest.TestCase):
    def test_batches_give_the_spans_of_the_serial_identifier(self):
        rng = random.Random(20261224)
        texts = ["", " ", "。", "a", "a b", "\u0301", "42 !?", "A. B. C.", *(text for text, _ in EVALUATION),
                 *(generated(rng) for _ in range(500))]
        cut = 0
        for text in texts:
            expected = reference_language.tag(text)
            cut += len(expected) > 1
            # A batch's edge falls after every text, inside a sentence's cuts, or nowhere.
            for count, characters in ((1, 1 << 24), (3, 60), (4096, 1 << 24)):
                with self.subTest(text=text[:40], count=count), mock.patch.multiple(
                        lang, BATCH_TEXTS=count, BATCH_CHARACTERS=characters):
                    self.assertEqual(lang.identify(text), expected)
        self.assertGreater(cut, 150, "the texts do not exercise the boundaries")

    def test_the_process_returns_the_same_spans(self):
        rng = random.Random(7)
        for text in ("", "Codex 会话恢复以后，session_id 应该保持不变。😀", prose(rng, 20_000, tuple(WORDS))):
            with self.subTest(text=text[:40]):
                self.assertEqual(lang.tag(text), reference_language.tag(text))

    def test_checkpoint_parts_keep_their_independent_language_spans(self):
        mixed = f"{WORDS['en']}. {UNSPACED[0]}。{WORDS['ru']}."
        texts = ["", WORDS["fr"], UNSPACED[1], mixed]
        self.assertEqual(language_worker.call_parts(texts), [reference_language.tag(text) for text in texts])

    def test_an_early_end_only_shortens_a_text_of_several_tags(self):
        """The deferred path keeps ``und`` for a span of several tags, whatever follows the second one."""
        rng = random.Random(11)
        texts = [*(generated(rng) for _ in range(150)), *(["The commit survives the crash of its server. " * 9] * 2)]
        shorter = 0
        with mock.patch.object(lang, "BATCH_TEXTS", 2):
            for text in texts:
                whole, early = reference_language.tag(text), lang.identify(text, until_mixed=True)
                with self.subTest(text=text[:40]):
                    if len({(s.language, s.script) for s in whole}) > 1:
                        self.assertGreater(len({(s.language, s.script) for s in early}), 1)
                        shorter += early[-1].byte_end < len(text.encode())
                    else:
                        self.assertEqual(early, whole)
        self.assertGreater(shorter, 20)


def json_lines(rng, size, end="\n"):
    """English JSON of about ``size`` bytes: one member after another, and no sentence end."""
    words, out, length = WORDS["en"].split(), [], 0
    while length < size:
        out.append(f'  "{rng.choice(words)}_{len(out)}": "{" ".join(rng.choices(words, k=rng.randint(1, 12)))}",{end}')
        length += len(out[-1])
    return "{\n" + "".join(out)


class LongSentences(unittest.TestCase):
    """Reading I-12, F-P1-01: a sentence of more than 2000 characters is divided."""

    def test_a_long_sentence_ends_at_a_line_end_or_white_space(self):
        a, b, c = "a" * 999, "b" * 999, "c" * 999
        for text, expected in (
                (f"{a} {b}\n", [2000]),                          # the length itself: whole
                (f"{a}\n{b} {c}", [1000, 1000 + 1999]),          # the line end, though a space is nearer the limit
                (f"{a}\r\n  {b} {c}", [1003, 1003 + 1999]),      # with the white space that follows it
                (f"{a} {b} {c}", [2000, 2999]),                  # no line end: the last space within the length
                (f"{a} {b}b {c}", [1000, 1000 + 2000]),          # the space at 2001 is outside it
                ("w" * 5000, [5000]),                            # no white space: whole
                (f"{a} {'w' * 5000} {a}", [1000, 6001, 7000]),
                (f"{'w' * 5000}\n{'w' * 3000}", [5001, 8001]),
                (f"{a}. {b} {c}", [1001, 1001 + 1999]),          # each side of a sentence end by itself
        ):
            with self.subTest(text=len(text), expected=expected):
                segments, sentences = lang._undivided(text)
                self.assertEqual([end for _, end, _ in segments], expected)
                self.assertEqual([start for start, _, _ in segments], [0, *expected[:-1]])
                self.assertEqual({(start, end) for start, end, _ in segments}, sentences)

    def test_long_texts_have_the_spans_of_the_serial_identifier(self):
        rng = random.Random(29)
        texts = [json_lines(rng, 5000), json_lines(rng, 5000, " "), json_lines(rng, 5000, ""), "x" * 5000,
                 WORDS["fr"].replace(" ", "") * 60 + "\n",
                 " ".join(rng.choices(WORDS["ru"].split(), k=800)), sentence(rng, "en") + " " * 2500 + sentence(rng, "en")]
        for _ in range(12):
            texts.append(rng.choice((" ", "\n", ", ")).join(sentence(rng) for _ in range(rng.randint(30, 90))))
        for text in texts:
            with self.subTest(text=text[:40]):
                self.assertEqual(lang.identify(text), reference_language.tag(text))

    def test_the_work_grows_with_the_length_of_a_text_without_sentence_ends(self):
        """Counted in what the detector is handed, so that the host's load does not matter: a text costs its
        length, and a run without white space in it the square of its own."""
        def handed(text):
            total = 0

            def counted(texts):
                nonlocal total
                for batch in batches(texts):
                    total += sum(len(text) + max(map(len, text.split()), default=0) ** 2 // 2000 for text in batch)
                    yield batch

            batches = lang._batches
            with mock.patch.object(lang, "_batches", counted):
                lang.identify(text)
            return total

        words = WORDS["en"].split()
        for name, make in (
                ("JSON by lines", lambda rng, size: json_lines(rng, size)),
                ("JSON on one line", lambda rng, size: json_lines(rng, size, " ")),
                ("words", lambda rng, size: " ".join(rng.choices(words, k=size // 6))),
                ("one word", lambda rng, size: "w" * size)):
            with self.subTest(name):
                small, large = (handed(make(random.Random(3), size)) for size in (16 << 10, 64 << 10))
                self.assertLess(large, 5 * small)

    def test_a_long_english_json_stays_in_few_spans(self):
        text = json_lines(random.Random(5), 64 << 10)
        spans = lang.identify(text)
        self.assertLessEqual(len(spans), 10)
        self.assertGreater(sum(s.byte_end - s.byte_start for s in spans if s.language == "en"), 0.95 * len(text))


def workers(parent=None):
    """The process identifiers of the running language workers of ``parent``."""
    found = []
    for name in filter(str.isdigit, os.listdir("/proc")):
        try:
            args = Path("/proc", name, "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        if b"upms.language_worker" in args and str(parent or os.getpid()).encode() in args:
            found.append(int(name))
    return found


def soon(test, reached, message, seconds=30):
    until = time.monotonic() + seconds
    while not (value := reached()):
        test.assertLess(time.monotonic(), until, message)
        time.sleep(0.005)
    return value


class SmallSpans(unittest.TestCase):
    TEXTS = ["The log survives a crash. ", "Der Server schreibt das Protokoll. ", "恢复日志。"]

    def test_p17_each_text_is_identified_by_itself(self):
        self.assertEqual(language_worker.call_each(lambda: self.TEXTS, deadline=elapsed() + 60),
                         [lang.tag(text, until_mixed=True) for text in self.TEXTS])

    def test_p17_the_finished_answers_of_a_stopped_process_are_kept(self):
        answer = json.dumps([[0, 26, "en", "Latn", 0.9]])
        for lines, kept in ((f"{answer}\n{answer}\n{answer[:9]}", 2), (answer[:9], None)):
            with self.subTest(kept=kept), tempfile.TemporaryDirectory() as folder:
                stalled = Path(folder, "identifier")
                stalled.write_text(f"#!/bin/sh\nprintf '+'\ncat > /dev/null\nprintf '%s' '{lines}'\nexec sleep 60\n")
                stalled.chmod(0o700)
                with mock.patch.object(sys, "executable", str(stalled)):
                    try:
                        found = language_worker.call_each(lambda: self.TEXTS, deadline=elapsed() + 1.5)
                    except UpmsError as error:
                        found = error.fields["reason"]
                self.assertEqual(found, "language_identifier_timeout" if kept is None
                                 else [[lang.TaggedSpan(0, 26, "en", "Latn", 0.9)]] * kept)


class LeaseTests(unittest.TestCase):
    TEXTS = SmallSpans.TEXTS

    def test_p28_a_process_that_does_not_read_holds_the_text_here_no_longer_than_the_deadline(self):
        """D4 §9.6 (F-B17-01, F-B19-07): this one has no timer of its own, and the text is larger than a pipe. A
        second thread looks how long a frame here still has it."""
        words, here, held, over = "the log ", threading.get_ident(), [], threading.Event()

        def holds(frame):
            return any(words in bytes(value[:64]).decode(errors="replace") if isinstance(value, (bytes, memoryview))
                       else isinstance(value, (str, list)) and words in str(value[:1])[:64]
                       for value in list(frame.f_locals.values()))

        def look():
            while not over.wait(0.02):
                frame = sys._current_frames().get(here)
                while frame is not None:
                    if frame.f_code.co_filename != __file__ and holds(frame):
                        held.append(time.monotonic())
                        break
                    frame = frame.f_back

        watch = threading.Thread(target=look)
        with tempfile.TemporaryDirectory() as folder:
            deaf = Path(folder, "identifier")
            deaf.write_text("#!/bin/sh\nprintf '+'\nexec sleep 20\n")
            deaf.chmod(0o700)
            watch.start()
            began = time.monotonic()
            try:
                with mock.patch.object(sys, "executable", str(deaf)), self.assertRaises(UpmsError) as caught:
                    language_worker.call_each(lambda: [words * (1 << 17)], deadline=began + 3)
            finally:
                over.set()
                watch.join()
        self.assertEqual(caught.exception.fields["reason"], "language_identifier_timeout")
        self.assertLess(time.monotonic() - began, 15)
        self.assertGreater(len(held), 5, "the look itself saw nothing")
        self.assertLess(held[-1] - began, 3 + 1.5)

    def test_p55c_a_pipe_that_is_ready_too_late_gets_no_text(self):
        """D4 §15 (F-B62-05): one check for each act, and again after each wait."""
        now, wait = [0.0], [0.0]
        for wait[0], written in ((59.0, [b"text"]), (60.0, [])):
            now[0], sent = 0.0, []

            def ready(_, pipes, *rest):
                now[0] += wait[0]
                return [], pipes, []

            with self.subTest(wait=wait[0]), mock.patch.object(language_worker, "elapsed", lambda: now[0]), \
                    mock.patch.object(language_worker.select, "select", ready), \
                    mock.patch.object(language_worker.os, "set_blocking"), \
                    mock.patch.object(language_worker.os, "write", lambda _, text: sent.append(bytes(text)) or len(text)):
                if written:
                    language_worker._write(mock.Mock(), b"text", 60.0)
                else:
                    with self.assertRaises(UpmsError) as late:
                        language_worker._write(mock.Mock(), b"text", 60.0)
                    self.assertEqual(late.exception.fields["reason"], "language_identifier_timeout")
                self.assertEqual(sent, written)

    def test_p15_slow_encoding_never_spawns(self):
        class Slow(str):
            def encode(self, *args):
                time.sleep(0.1)
                return super().encode(*args)

        with mock.patch.object(subprocess, "Popen", wraps=subprocess.Popen) as spawn:
            with self.assertRaises(UpmsError):
                lang.tag(Slow("the log"), seconds=0.05)
            spawn.assert_not_called()

    def test_p15_slow_spawn_gets_no_bytes(self):
        launch = subprocess.Popen
        opened = []

        def delayed(*args, **kwargs):
            child = launch(*args, **kwargs)
            time.sleep(0.7)
            return child

        with mock.patch.object(subprocess, "Popen", delayed):
            with self.assertRaises(UpmsError) as caught:
                language_worker.call_each(lambda: opened.append(1) or self.TEXTS, deadline=elapsed() + 0.5)
            self.assertEqual(caught.exception.fields["reason"], "language_identifier_timeout")
            self.assertFalse(opened)
            self.assertFalse(workers())

    def test_p15_stalled_parent(self):
        code = ("from upms import lang\nfrom upms.errors import UpmsError\n"
                "try: lang.tag('The commit survives the crash. ' * 50000, seconds=2)\n"
                "except UpmsError as error: print(error.fields['reason'])")
        with subprocess.Popen([sys.executable, "-B", "-c", code], stdout=subprocess.PIPE) as parent:
            try:
                pid = soon(self, lambda: workers(parent.pid), "no child")[0]
                soon(self, lambda: Process.protected(pid), "no protection")
                time.sleep(0.1)
                os.kill(parent.pid, signal.SIGSTOP)
                time.sleep(2.1)
                self.assertFalse(workers(parent.pid))
            finally:
                os.kill(parent.pid, signal.SIGCONT)
                answer = parent.communicate(timeout=10)[0]
            self.assertEqual(answer.strip(), b"language_identifier_timeout")

    def test_p15_decode_past_deadline_cannot_return(self):
        now = elapsed()
        parse = json.loads
        clock = mock.Mock(return_value=now)

        def late(raw):
            spans = parse(raw)
            clock.return_value = now + 6
            return spans

        with mock.patch.object(language_worker, "elapsed", clock), mock.patch.object(json, "loads", late):
            with self.assertRaises(UpmsError) as caught:
                lang.tag("A completed commit remains durable.", seconds=5)
        self.assertEqual(caught.exception.fields["reason"], "language_identifier_timeout")
        self.assertFalse(workers())

    def test_p15_old_and_new_rule(self):
        self.assertIn("I-12", lang.binding()["version"])
        self.assertIn("2000", lang.binding()["version"])
        with mock.patch.object(lang, "THRESHOLD", 0.799):
            self.assertIn("0.799", lang.binding()["version"])
        for count, old, new in ((117, [1989, 2004], [1997, 2004]), (118, [2006, 2021], [2021])):
            text = "the recovery log " * count + "bonjour mon ami"
            with mock.patch.object(lang, "SENTENCE_LENGTH", len(text) + 1):
                self.assertEqual([part.byte_end for part in lang.identify(text)], old)
            self.assertEqual([part.byte_end for part in lang.tag(text)], new)


class Process(unittest.TestCase):
    LONG = 2 << 20                                              # far longer to identify than these tests wait

    def refused(self, act=None, **limits):
        """The typed refusal of a long text while ``act`` is done to its process."""
        seen = []

        def interfere():
            seen.append(soon(self, workers, "no process started")[0])
            act(seen[0])

        # Without a limit in the product a stopped process would hold this test for ever.
        backstop = threading.Timer(45, lambda: [os.kill(pid, signal.SIGKILL) for pid in workers()])
        backstop.start()
        self.addCleanup(backstop.cancel)
        thread = threading.Thread(target=interfere)
        if act is not None:
            thread.start()
        try:
            with mock.patch.multiple(language_worker, **{"SECONDS": 60, **limits}), self.assertRaises(UpmsError) as refusal:
                lang.tag(prose(random.Random(1), self.LONG))
        finally:
            if act is not None:
                thread.join()
        self.assertEqual(workers(), [], "a process outlived its request")
        return refusal.exception.to_dict()

    def test_a_process_that_dies_is_a_retryable_refusal(self):
        self.assertEqual(self.refused(lambda pid: os.kill(pid, signal.SIGKILL)),
                         {"error": "processing_deferred", "reason": "language_identifier_failed"})
        self.assertEqual(lang.tag("The commit survives a crash because the log is written first")[0].language, "en")

    def test_a_process_that_hangs_is_killed_after_its_time(self):
        started = time.monotonic()
        self.assertEqual(self.refused(lambda pid: os.kill(pid, signal.SIGSTOP), SECONDS=2, SECONDS_PER_MIB=0),
                         {"error": "processing_deferred", "reason": "language_identifier_timeout"})
        self.assertLess(time.monotonic() - started, 30)

    def test_a_caller_with_less_time_is_answered_within_it(self):
        started = time.monotonic()
        with self.assertRaises(UpmsError) as refusal:
            lang.tag(prose(random.Random(1), self.LONG), seconds=0.5)
        self.assertEqual(refusal.exception.fields, {"reason": "language_identifier_timeout"})
        self.assertLess(time.monotonic() - started, 20)
        self.assertEqual(workers(), [])

    def test_two_large_captures_are_admitted_at_a_time_and_small_ones_pass(self):
        def admitted(size, inside=lambda: None):
            try:
                with language_worker.admission(size):
                    return True, inside()
            except UpmsError as refusal:
                return refusal.fields["reason"]

        small, large = language_worker.LARGE, language_worker.LARGE + 1
        for _ in range(2):                                      # the turns come back, a failed one too
            self.assertEqual(admitted(large, lambda: admitted(large, lambda: (admitted(large), admitted(small)))),
                             (True, (True, ("worker_saturated", (True, None)))))
            with self.assertRaises(ZeroDivisionError):
                admitted(large, lambda: 1 / 0)

    def test_a_process_that_cannot_start_is_a_retryable_refusal(self):
        with mock.patch.object(sys, "executable", "/nonexistent/python"), self.assertRaises(UpmsError) as refusal:
            lang.tag("A short note.")
        self.assertEqual(refusal.exception.to_dict(),
                         {"error": "processing_deferred", "reason": "language_identifier_failed"})

    def test_a_process_that_is_refused_memory_is_a_retryable_refusal(self):
        """The caller's own hard limit is inherited, and the process does not raise it. 16 MiB are too little
        even for one thread."""
        for limit, expected in ((16 << 20, {"error": "processing_deferred", "reason": "language_identifier_failed"}),
                                (1 << 30, "en")):
            code = ("import resource\nfrom upms import lang\nfrom upms.errors import UpmsError\n"
                    f"resource.setrlimit(resource.RLIMIT_DATA, ({limit}, {limit}))\n"
                    "try:\n    print(lang.tag('The commit survives a crash of its server. ' * 200)[0].language)\n"
                    "except UpmsError as error:\n    print(error.to_dict())\n")
            with self.subTest(limit=limit):
                out = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=120)
                self.assertEqual((out.stdout.strip(), out.stderr), (str(expected), ""))

    def test_the_process_has_a_memory_limit_of_its_own(self):
        child = self.started()
        limit, = [line.split()[3:5] for line in Path(f"/proc/{child.pid}/limits").read_text().splitlines()
                  if line.startswith("Max data size")]
        self.assertEqual(limit, [str(4 << 30)] * 2)

    def test_the_process_ends_with_its_parent(self):
        code = ("from upms import lang\nfrom tests.test_language_worker import prose, random\n"
                f"lang.tag(prose(random.Random(1), {self.LONG}))")
        parent = subprocess.Popen([sys.executable, "-B", "-c", code])
        try:
            pid, = soon(self, lambda: workers(parent.pid), "no process started")
            soon(self, lambda: self.protected(pid), "the process did not reach its input")
        finally:
            parent.kill()
            parent.wait()
        soon(self, lambda: not workers(parent.pid), "the process outlived its parent", 5)

    def started(self):
        """A process that has been given no text yet."""
        child = subprocess.Popen([sys.executable, "-B", "-P", "-m", "upms.language_worker", "--parent",
                                  str(os.getpid())], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.addCleanup(child.stdout.close)
        self.addCleanup(child.stdin.close)
        soon(self, lambda: self.protected(child.pid), "the process awaits its text without dump protection")
        return child

    @staticmethod
    def protected(pid):
        """No core file, and not dumpable: another process of the same user may not read its memory."""
        try:
            limits = Path(f"/proc/{pid}/limits").read_text()
            with open(f"/proc/{pid}/mem", "rb"):
                return False
        except PermissionError:
            return ["0", "0"] in [line.split()[4:6] for line in limits.splitlines()
                                  if line.startswith("Max core file size")]
        except FileNotFoundError:
            return False

    def test_dumps_are_off_before_the_text_arrives(self):
        if ctypes.CDLL(None).geteuid() == 0:
            self.skipTest("root reads every process")
        with open("/proc/self/mem", "rb"):
            pass                                                # the check can tell a dumpable process
        child = self.started()
        out, _ = child.communicate("The commit survives a crash.".encode())
        self.assertEqual(json.loads(out)[0][2:4], ["en", "Latn"])

    def test_no_text_and_no_foreign_setting_is_in_arguments_environment_files_or_output(self):
        text = "The heliotrope ledger survives a crash because the log is written first."
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, UPMS_PLANTED="planted-secret"):
            children = ChildEnvironments(folder, os.environ.get("UPMS_PG_BIN", "/usr/bin"))
            before = sorted(Path(folder).rglob("*"))
            with children.observed():
                lang.tag(text)
            environments = [environment for _, _, environment in map(tuple, children.seen())]
            self.assertEqual(sorted(Path(folder).rglob("*")), before)
        self.assertEqual(len(environments), 1)
        names = {entry.partition(b"=")[0] for entry in environments[0].split(b"\0") if entry}
        # The last four are the shim's shell's own.
        self.assertLessEqual(names, {b"PYTHONPATH", b"RAYON_NUM_THREADS", b"PWD", b"SHLVL", b"_", b"OLDPWD"})
        self.assertNotIn(b"heliotrope", environments[0])

    def test_a_failing_process_writes_nothing_where_upmsd_logs(self):
        """These bytes are no UTF-8, so the process ends with an exception about its input."""
        code = ("from upms import language_worker\nfrom upms.errors import UpmsError\n"
                "class Broken(str):\n    def encode(self, *_):\n        return b'heliotrope \\xff'\n"
                "try:\n    language_worker.call(Broken('x'))\nexcept UpmsError as error:\n    print(error.fields)")
        out = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=120)
        self.assertEqual((out.stdout.strip(), out.stderr), (str({"reason": "language_identifier_failed"}), ""))


if __name__ == "__main__":
    unittest.main()
