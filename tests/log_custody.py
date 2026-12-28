"""W-4 (evidence 1.90, scan S-6): no log or stderr of UPMS holds payload.

``python -m tests`` uses it for every run. ``start`` taps the launcher and, through the fixture's
``sitecustomize`` copy, every Python child. A tapped process records, as it runs:

* logs: what UPMS writes to standard error, and every PostgreSQL server log before it is removed;
* texts: every string a client sends to a daemon and every text the daemon seals.

``finish`` compares the two. A log may hold a word, or three words in a row, of a fixture text only if
the product's own source holds them too; and never an unkeyed hash of a text or of one of its words."""
from __future__ import annotations

import base64
import builtins
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

WORD = re.compile(r"\w+")
IDENTITY = re.compile(r"[a-z2-7]{26}|[0-9_]+")      # UPMS identities and numbers are not payload
HASHES = ("md5", "sha1", "sha256", "sha512", "blake2b")
HASH_CHARS = 12


class Tap:
    """The recorder of one process. It keeps digests of what it wrote, never a text."""

    def __init__(self, directory):
        self.directory, self.name, self.written = Path(directory), os.urandom(8).hex(), set()

    def _write(self, kind, data):
        # Not kept open: Q4-6 scans every open file of its process for the texts recorded here.
        name = f"{kind}-{os.getpid()}-{self.name}"           # a forked child writes its own files
        with open(self.directory / name, "ab", buffering=0) as file:
            file.write(data)

    def log(self, text):
        self._write("stderr", text.encode("utf-8", "surrogatepass"))

    def text(self, value):
        """Every string in ``value``: a request's arguments, or a sealed document."""
        if isinstance(value, dict):
            value = list(value.values())
        if isinstance(value, (list, tuple)):
            for item in value:
                self.text(item)
        elif isinstance(value, str) and value:
            raw = json.dumps(value).encode()
            digest = hashlib.sha256(raw).digest()[:12]
            if digest not in self.written:
                self.written.add(digest)
                self._write("texts", raw + b"\n")

    def sealed(self, plaintext):
        try:
            text = bytes(plaintext).decode()
        except UnicodeDecodeError:
            return                                   # postings and vectors
        try:
            self.text(json.loads(text))
        except ValueError:
            self.text(text)

    def server_logs(self, root):
        """Keep the logs of the servers below ``root``, which any process of the run started."""
        for path in self.directory.glob("servers-*"):
            for log in set(path.read_text().splitlines()):
                if Path(log).is_relative_to(os.path.abspath(root)) and os.path.isfile(log):
                    self._write("postgres", Path(log).read_bytes() + b"\n")

    def audit(self, event, args):
        if event == "subprocess.Popen" and isinstance(args[1], (list, tuple)):
            command = [os.fsdecode(part) for part in args[1]]
            if os.path.basename(command[0]) == "pg_ctl" and "-l" in command and "start" in command:
                log = os.path.join(args[2] or os.getcwd(), command[command.index("-l") + 1])
                self._write("servers", log.encode() + b"\n")
        elif event == "shutil.rmtree":
            self.server_logs(os.fsdecode(args[0]))


def _from_upms(depth):
    return sys._getframe(depth + 1).f_globals.get("__name__", "").split(".")[0] == "upms"


def _kit_display():
    """Whether the caller of the tap is the one call that shows the owner a new kit (D4 §15). The kit's lines count
    everywhere else."""
    frame = sys._getframe(2)
    return frame.f_globals.get("__name__") == "upms.cli" and frame.f_code.co_name == "_show_recovery_kit"


def _tap_stderr(tap, test_process):
    write, show = sys.stderr.write, builtins.print

    def tapped_write(text):
        # A test runner's own output quotes fixtures; only what UPMS code writes there is a log.
        if (not test_process or _from_upms(1)) and not _kit_display():
            tap.log(text)
        return write(text)

    def tapped_print(*values, sep=" ", end="\n", file=None, flush=False):
        if file is not None and file is sys.stderr and _from_upms(1) and not _kit_display():     # redirected or not
            tap.log((sep or "").join(map(str, values)) + (end or ""))
        show(*values, sep=sep, end=end, file=file, flush=flush)

    sys.stderr.write = tapped_write
    if test_process:
        builtins.print = tapped_print


def _patch_crypto(tap, module):
    seal = module.seal

    def sealed(key, tenant, unit, purpose, plaintext):
        tap.sealed(plaintext)
        return seal(key, tenant, unit, purpose, plaintext)

    module.seal = sealed


def _patch_daemon(tap, module):
    handle = module.Connection.handle

    def handled(connection, frame):
        if isinstance(frame, dict):
            tap.text(frame.get("args"))
        return handle(connection, frame)

    module.Connection.handle = handled


def _patch_mcp(tap, module):
    log = module._log

    def logged(line):
        tap.log(f"upms-mcp: {line}\n")               # also when a test has replaced sys.stderr
        log(line)

    module._log = logged


class _Patches(importlib.abc.MetaPathFinder):
    """Patches a module when the process first imports it, so the tap itself imports nothing."""

    def __init__(self, tap):
        self.tap, self.todo = tap, {"upms.crypto": _patch_crypto, "upms.daemon": _patch_daemon,
                                    "upms.mcp": _patch_mcp}
        for name in [name for name in self.todo if name in sys.modules]:
            self.todo.pop(name)(tap, sys.modules[name])

    def find_spec(self, name, path=None, target=None):
        patch = self.todo.pop(name, None)
        spec = importlib.util.find_spec(name) if patch else None
        if spec is None:
            return None
        execute = spec.loader.exec_module

        def exec_module(module):
            execute(module)
            patch(self.tap, module)

        spec.loader.exec_module = exec_module
        return spec


def install(directory):
    tap = Tap(directory)
    _tap_stderr(tap, any(name in sys.orig_argv for name in ("unittest", "tests")))
    sys.meta_path.insert(0, _Patches(tap))
    sys.addaudithook(tap.audit)
    return tap


def start(site):
    """Tap this process and every child that loads the fixture's ``sitecustomize`` in ``site``."""
    directory = Path(site).parent / "logs"
    directory.mkdir(mode=0o700)
    with open(Path(site) / "sitecustomize.py", "a") as custom:
        custom.write(f"\nimport runpy as _runpy\n_runpy.run_path({os.path.abspath(__file__)!r},"
                     f" init_globals={{'DIRECTORY': {str(directory)!r}}}, run_name='upms_log_custody')\n")
    install(directory)
    return directory


# -------------------------------------------------------------------- the comparison

def _words(text):
    return [word.casefold() for word in WORD.findall(text)]


def _runs(words):
    """Three words in a row, of which one at least is neither a number nor an identity."""
    return [run for run in zip(words, words[1:], words[2:]) if not all(map(IDENTITY.fullmatch, run))]


def _hashes(text):
    for name in HASHES:
        digest = hashlib.new(name, text.encode("utf-8", "surrogatepass")).digest()
        yield digest.hex()[:HASH_CHARS]
        yield base64.b64encode(digest).decode()[:HASH_CHARS]


def source_words():
    """The product's own words, and its runs of three."""
    words, runs = set(), set()
    for path in Path(importlib.util.find_spec("upms").origin).parent.rglob("*"):
        if path.suffix in (".py", ".sql"):
            found = _words(path.read_text())
            words.update(found)
            runs.update(_runs(found))
    return words, runs


class Report:
    def __init__(self, directory):
        directory = Path(directory)
        known, known_runs = source_words()
        # A server names its own directories in its log. A test may have sent them as arguments too.
        own = set()
        for path in directory.glob("servers-*"):
            own.update(_words(path.read_text()))
        words, runs, hashes, spelled, self.texts = set(), set(), set(), set(), 0
        for path in directory.glob("texts-*"):
            for line in path.read_text().splitlines():
                text = json.loads(line)
                self.texts += 1
                found = _words(text)
                words.update(found)
                runs.update(_runs(found))
                hashes.update(_hashes(text))
                spelled.update(WORD.findall(text))
        for word in spelled | {word.casefold() for word in spelled}:
            hashes.update(_hashes(word))
        # Whole words of three characters or fewer count only in a run: they are in every log.
        words = {word for word in words - known - own if not IDENTITY.fullmatch(word)
                 and (len(word) > 3 or not word.isascii())}
        runs = {run for run in runs - known_runs if not own.issuperset(run)}
        self.logs, self.lines, self.hits = {}, 0, []
        for path in sorted((*directory.glob("stderr-*"), *directory.glob("postgres-*"))):
            kind = path.name.split("-")[0]
            self.logs[kind] = self.logs.get(kind, 0) + 1
            for line in path.read_text("utf-8", "replace").splitlines():
                self.lines += 1
                found = _words(line)
                reasons = [f"word {word!r}" for word in sorted(words.intersection(found))]
                reasons += [f"words {' '.join(run)!r}" for run in _runs(found) if run in runs]
                reasons += [f"hash {token[:HASH_CHARS]}" for token in re.findall(r"[A-Za-z0-9+/]{12,}", line)
                            if token[:HASH_CHARS] in hashes or token[:HASH_CHARS].lower() in hashes]
                if reasons:
                    self.hits.append((kind, line[:300], reasons))

    def __str__(self):
        logs = ", ".join(f"{count} {kind}" for kind, count in self.logs.items()) or "none"
        out = [f"W-4 content-free logs: {self.lines} lines ({logs}) against {self.texts} fixture texts;"
               f" {len(self.hits)} lines hold payload"]
        out += [f"  {kind}: {', '.join(reasons)}: {line}" for kind, line, reasons in self.hits[:50]]
        return "\n".join(out)


if __name__ == "upms_log_custody":
    install(DIRECTORY)                              # noqa: F821  (given by the sitecustomize copy)
