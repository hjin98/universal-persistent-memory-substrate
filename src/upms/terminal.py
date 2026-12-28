"""What the owner enters at the command line, and how the answer is written there (D4 §§8.1, 8.2, 13.2, 20).

**Line mode loses text.** In its line mode the kernel keeps at most 4,095 bytes of a line and drops the rest
without an error: about 1,360 Chinese characters. ``read`` therefore turns line mode off while it reads a
text, does the echo and the erasing itself, and puts the terminal back. A second process does that if this
one is killed. What could not be read whole is refused (``incomplete_input``), and what still arrives of a
refused text is discarded, so that no shell runs it.

**Encodings.** A text is UTF-8. A terminal, a pipe or an argument of another locale is read in the
encoding of that locale, unless its bytes are UTF-8 as well: then nothing tells which was meant, and the
text is refused. ``escape_unencodable`` lets every answer be written whole in any encoding.
"""
from __future__ import annotations

import argparse
import array
import codecs
import contextlib
import fcntl
import os
import re
import select
import signal
import subprocess
import sys
import termios
import unicodedata

from .canonical import escape as visible
from .errors import UpmsError

LINE_BYTES = 4095           # what the kernel keeps of a line (N_TTY_BUF_SIZE less one)
ANSWER_CHARACTERS = 255     # far below it: a longer line is no answer
ANSWER_ENCODING = "The answer is not valid text in this terminal's encoding. Use a UTF-8 locale."
SETTLE = 0.1                # how long the rest of a paste may take when the terminal does not mark pastes
QUIET = 0.3                 # a refused paste has ended when nothing came for so long
_PASTE_START, _PASTE_END = b"\x1b[200~", b"\x1b[201~"
_PASTE_ENABLED = (b"\x1b[?2004;1$y", b"\x1b[?2004;3$y")
_MARKS = (_PASTE_START, _PASTE_END, *(b"\x1b[?2004;%d$y" % state for state in range(5)))
_MARK = re.compile(b"(" + b"|".join(map(re.escape, _MARKS)) + b")")
# Runs until the reader says that it is done, or is gone. A shell that has already taken the terminal back is left alone.
_GUARD = """import ast, os, sys, termios
saved, unlined = map(ast.literal_eval, sys.argv[1:])
if not os.read(0, 1) and termios.tcgetattr(1) == unlined:
    termios.tcsetattr(1, termios.TCSANOW, saved)
    try:
        os.write(1, b"\\x1b[?2004l")
    except OSError:
        pass
"""


# ------------------------------------------------------------------ output

def _json_escapes(error):
    if not isinstance(error, UnicodeEncodeError):
        raise error
    units = error.object[error.start:error.end].encode("utf-16-be", "surrogatepass")
    return "".join(f"\\u{units[i:i + 2].hex()}" for i in range(0, len(units), 2)), error.end


codecs.register_error("upms.json", _json_escapes)


def escape_unencodable(stream) -> None:
    """Write as a JSON escape what the stream's encoding does not have. The memory text of an answer is
    always inside JSON strings, so it still decodes to the same value."""
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(errors="upms.json")


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        super().error(visible(message))


# ------------------------------------------------------------------ input

def _codec(raw: bytes, encoding: str) -> str:
    """The encoding of entered bytes, or ``UnicodeError`` if that is not certain."""
    if raw.isascii() or codecs.lookup(encoding).name in ("utf-8", "ascii"):
        return "utf-8"
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError:
        return encoding
    raise UnicodeError("the bytes are valid in two encodings")


def argument(text: str) -> str:
    """A text argument, or ``UnicodeError`` if its bytes are no text or can mean two texts."""
    raw = os.fsencode(text)
    return raw.decode(_codec(raw, sys.getfilesystemencoding()))


class AbandonedQuestion(EOFError):
    """The owner pressed the terminal's end key at a question."""


def _terminal_fd(stream):
    try:
        fd = stream.fileno()
    except (AttributeError, OSError, ValueError):
        return None
    return fd if os.isatty(fd) else None


def answer_line(prompt: str) -> str:
    """Read a confirmation with the same visible echo as a captured line."""
    stream = sys.stdin
    fd = _terminal_fd(stream)
    if fd is None:
        return input(prompt)
    stdout, stderr = _terminal_fd(sys.stdout), _terminal_fd(sys.stderr)
    device = os.fstat(fd).st_rdev
    # An inherited terminal can be usable even when its device name cannot be reopened.
    output = next((out for out in (stdout, fd, stderr) if out is not None and os.fstat(out).st_rdev == device
                   and fcntl.fcntl(out, fcntl.F_GETFL) & os.O_ACCMODE != os.O_RDONLY), fd)
    same_terminal = output == stdout
    entry = _Entry(fd, None, stream.encoding, prompt if same_terminal else "", LINE_BYTES, False, output_fd=output)
    try:
        entry.read(on_ready=None if same_terminal else lambda: print(prompt, end="", flush=True), abandon_on_eof=True)
        return entry.result()[0]
    finally:
        entry.close()


def answer(prompt: str) -> str:
    """One short answer. A line that the terminal may have cut, or that is no text, is an empty answer."""
    try:
        line = answer_line(prompt)
    except UnicodeError:
        print(ANSWER_ENCODING, file=sys.stderr)
        return ""
    except UpmsError as error:
        if error.code != "capture_rejected":
            raise
        return ""
    return line if len(line) <= ANSWER_CHARACTERS else ""


def read(prompt: str = "", limit: int | None = None, *, document: bool = False) -> tuple[str, list | None]:
    """The text entered at the prompt or piped in, and what is known of how each part was entered: runs of
    ``[start, end, "A" typed or "R" pasted]`` in UTF-8 bytes, or None. At a terminal a line ends the text,
    except inside a marked paste. A ``document`` ends with Ctrl-D, as does any text if standard error, where
    prompts belong, is not the same terminal."""
    stream = sys.stdin
    if stream is None:
        return "", None
    if not stream.isatty():
        if not hasattr(stream, "buffer"):
            return stream.read() if limit is None else stream.read(limit + 1), None
        raw = stream.buffer.read() if limit is None else stream.buffer.read(limit + 1)
        if limit is not None and len(raw) > limit:
            raise UpmsError("capture_rejected", reason="too_large")
        return raw.decode(_codec(raw, stream.encoding)), None
    name = os.ttyname(stream.fileno())
    prompted = sys.stderr is not None and sys.stderr.isatty() and os.ttyname(sys.stderr.fileno()) == name
    entry = _Entry(stream.fileno(), name, stream.encoding, prompt if prompted else "", limit,
                   document or not prompted)
    try:
        entry.read()
    finally:
        entry.close()
    text, runs = entry.result()
    return text, runs if prompted else None


def _columns(text: str, column: int) -> int:
    """The column that the cursor reaches when ``text`` is echoed from ``column`` on."""
    for character in visible(text, "\t"):
        if character == "\t":
            column += 8 - column % 8
        elif unicodedata.category(character) == "Cs":
            column += 6                        # undecodable bytes echo as a visible surrogate escape
        elif unicodedata.category(character) not in ("Mn", "Me", "Cf"):
            column += 2 if unicodedata.east_asian_width(character) in "WF" else 1
    return column


def _begun(data: bytes) -> tuple[bytes, bytes]:
    """The data without, and then the beginning of, a mark whose rest has not arrived yet."""
    at = data.rfind(b"\x1b")
    if at >= 0 and any(mark != data[at:] and mark.startswith(data[at:]) for mark in _MARKS):
        return data[:at], data[at:]
    return data, b""


@contextlib.contextmanager
def _undisturbed():
    """No stop, continuation or interrupt between two steps of a change of the terminal's state."""
    known = signal.pthread_sigmask(signal.SIG_BLOCK, (signal.SIGTSTP, signal.SIGCONT, signal.SIGINT))
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, known)


class _Entry:
    """One text read from a terminal outside its line mode."""

    def __init__(self, fd, name, encoding, prompt, limit, document, *, output_fd=None):
        self.fd, self.encoding, self.prompt, self.limit, self.document = fd, encoding, prompt, limit, document
        self.runs = []                          # [bytes, "A" or "R"]
        self.size = 0
        self.confirming = True                  # until the first input: is it the terminal's answer?
        self.confirmed = self.negotiated = self.pasted = self.seen_paste = self.early_input = False
        self.decoder = codecs.getincrementaldecoder(encoding)("surrogateescape")
        self.guard, self.handlers = None, {}
        self.out = os.open(name, os.O_WRONLY | os.O_NOCTTY) if output_fd is None else os.dup(output_fd)
        self.writable = fcntl.fcntl(self.out, fcntl.F_GETFL) & os.O_ACCMODE != os.O_RDONLY

    # -------------------------------------------------- the terminal's state
    @_undisturbed()
    def open(self) -> None:
        if self.guard is not None:              # a continuation came first
            return
        self.saved = termios.tcgetattr(self.fd)
        unlined = [*self.saved[:6], list(self.saved[6])]
        unlined[0] &= ~termios.IXON             # Ctrl-S and Ctrl-Q in a paste are text too
        unlined[0] &= ~(termios.ICRNL | termios.INLCR | termios.IGNCR | termios.ISTRIP | termios.PARMRK)
        unlined[3] &= ~(termios.ICANON | termios.ECHO | termios.ISIG)
        unlined[6][termios.VMIN], unlined[6][termios.VTIME] = 1, 0
        self.guard = subprocess.Popen([sys.executable, "-I", "-S", "-c", _GUARD, repr(self.saved), repr(unlined)],
                                      stdin=subprocess.PIPE, stdout=self.out, stderr=subprocess.DEVNULL,
                                      start_new_session=True)
        termios.tcsetattr(self.fd, termios.TCSANOW, unlined)
        waiting = array.array("i", [0])
        fcntl.ioctl(self.fd, termios.FIONREAD, waiting)
        self.early = waiting[0] if self.saved[3] & termios.ICANON else 0       # it came in line mode
        self.write(self.prompt.encode() + b"\x1b[?2004h")

    @_undisturbed()
    def restore(self) -> None:
        if self.guard is None:
            return
        guard, self.guard = self.guard, None
        try:
            termios.tcsetattr(self.fd, termios.TCSANOW, self.saved)
            self.write(b"\x1b[?2004l")
        except (OSError, termios.error):        # the terminal is gone
            pass
        finally:
            try:
                guard.communicate(b".")
            except BrokenPipeError:
                pass

    def close(self) -> None:
        for number, handler in self.handlers.items():
            signal.signal(number, handler)
        try:
            self.restore()
        finally:
            os.close(self.out)

    def suspend(self, number, frame) -> None:
        """Ctrl-Z: the shell gets the terminal as it was."""
        self.restore()
        signal.signal(number, signal.SIG_DFL)
        os.kill(os.getpid(), number)
        signal.signal(number, self.suspend)
        if self.guard is None:                  # nothing stopped it: no shell controls this process
            self.resume(number, frame)

    def resume(self, number, frame) -> None:
        """Also after a stop that no handler sees: the shell may have set line mode again."""
        self.restore()
        self.open()
        self.echo(self.bytes().decode(self.encoding, "surrogateescape"))

    # -------------------------------------------------- echo
    def write(self, data: bytes) -> None:
        if not self.writable:                  # only a read end survived, so keep echo off
            return
        while data:
            data = data[os.write(self.out, data):]

    def echo(self, text: str) -> None:
        self.write(visible(text, "\t\n").encode(self.encoding, "upms.json"))

    # -------------------------------------------------- the text
    def bytes(self) -> bytes:
        return b"".join(part for part, _ in self.runs)

    def line(self) -> str:
        """The part that can still be erased."""
        parts = []
        for part, _ in reversed(self.runs):
            parts.append(part[part.rfind(b"\n") + 1:])
            if b"\n" in part:
                break
        return b"".join(reversed(parts)).decode(self.encoding, "surrogateescape")

    def add(self, data: bytes) -> None:
        # An end marker could itself be clipboard text.
        mode = "R" if self.seen_paste else "A"
        if self.runs and self.runs[-1][1] == mode:
            self.runs[-1][0].extend(data)
        else:
            self.runs.append([bytearray(data), mode])
        self.size += len(data)
        if self.limit is not None and self.size > self.limit:
            self.refuse("too_large")
        self.echo(self.decoder.decode(data))

    def erase(self, kept) -> None:
        line = self.line()
        left = kept(line)
        cut = len(line[len(left):].encode(self.encoding, "surrogateescape"))
        self.size -= cut
        while cut:
            part = self.runs[-1][0]
            taken = min(cut, len(part))
            del part[-taken:]
            cut -= taken
            if not part:
                self.runs.pop()
        self.decoder.reset()
        start = 0 if any(b"\n" in part for part, _ in self.runs) else len(self.prompt)
        self.write(b"\b \b" * (_columns(line, start) - _columns(left, start)))

    def refuse(self, reason: str) -> None:
        while select.select([self.fd], [], [], QUIET)[0] and os.read(self.fd, 65536):
            pass
        raise UpmsError("capture_rejected", reason=reason)

    def read(self, *, on_ready=None, abandon_on_eof=False) -> None:
        for number, handler in ((signal.SIGTSTP, self.suspend), (signal.SIGCONT, self.resume)):
            self.handlers[number] = signal.signal(number, handler)
        self.open()
        if on_ready is not None:
            on_ready()
        self.write(b"\x1b[?2004$p")             # does the terminal mark a paste?
        keys = {self.saved[6][at]: kept for at, kept in (
            (termios.VERASE, lambda line: line[:-1]), (termios.VKILL, lambda line: ""),
            (termios.VWERASE, lambda line: re.sub(r"\S*\s*\Z", "", line)))}
        end = self.saved[6][termios.VEOF]
        keys.pop(b"\0", None)                   # a key that is switched off
        signals = {self.saved[6][key]: number for key, number in (
            (termios.VINTR, signal.SIGINT), (termios.VQUIT, signal.SIGQUIT), (termios.VSUSP, signal.SIGTSTP))}
        signals.pop(b"\0", None)
        enters = (b"\n", b"\r") if self.saved[0] & termios.ICRNL else (b"\n",)
        controls = re.compile(b"([" + re.escape(b"".join((*enters, *keys, *signals))
                                                + (b"" if end == b"\0" else end)) + b"])")
        held, ending = b"", False
        while True:
            new = os.read(self.fd, 65536)
            early, self.early = self.early, 0
            self.early_input |= bool(early)
            if early >= LINE_BYTES:
                self.refuse("incomplete_input")
            if early and self.seen_paste:       # the line discipline may have changed this paste's bytes
                self.refuse("incomplete_input")
            new = new[:early].replace(b"\0", end) + new[early:]     # line mode keeps the end key as a null byte
            if not new:                         # the terminal is gone, and with it the end of the text
                self.refuse("incomplete_input")
            data, held = _begun(held + new)
            fields = _MARK.split(data)
            for number, field in enumerate(fields):
                if not field:
                    continue
                confirming, self.confirming = self.confirming, False
                if field == _PASTE_START:
                    if self.seen_paste or self.early_input:
                        self.refuse("incomplete_input")
                    self.pasted = self.seen_paste = True
                elif field == _PASTE_END:
                    if not self.pasted:
                        self.refuse("incomplete_input")
                    self.pasted = False
                elif field in _MARKS:
                    if self.seen_paste or self.negotiated or not (confirming or self.early_input):
                        self.refuse("incomplete_input")
                    self.negotiated = True
                    self.confirmed = confirming and field in _PASTE_ENABLED
                elif self.pasted:
                    # Most terminals send a pasted line end as the Enter key does.
                    if field.endswith(b"\r") and number + 1 == len(fields):
                        field, held = field[:-1], b"\r" + held     # its line feed may still come
                    self.add(re.sub(rb"\r(?!\n)", b"\n", field))
                else:
                    pieces = controls.split(field)
                    for place, piece in enumerate(pieces):
                        if piece == end:
                            if abandon_on_eof or ending or not self.line():
                                try:
                                    self.finish(b"".join(pieces[place + 1:]) + b"".join(fields[number + 1:]) + held)
                                except UpmsError:
                                    if not abandon_on_eof:
                                        raise
                                if abandon_on_eof:
                                    raise AbandonedQuestion
                                return
                            ending = True       # as in line mode: a second one ends a line that has text
                        elif piece in keys:
                            self.erase(keys[piece])
                        elif piece in signals:
                            signal.raise_signal(signals[piece])
                        elif piece in enters:
                            if not self.document:
                                self.write(b"\n")
                                self.finish(b"".join(pieces[place + 1:]) + b"".join(fields[number + 1:]) + held)
                                return
                            ending = False
                            self.add(b"\n")
                        elif piece:
                            ending = False
                            self.add(piece)

    def finish(self, rest: bytes) -> None:
        """The line has ended. More text behind it is a paste that the terminal did not mark, or typed too early."""
        if not rest and select.select([self.fd], [], [], SETTLE if self.seen_paste or not self.confirmed else 0)[0]:
            rest = os.read(self.fd, 65536)
        if self.early_input and not self.seen_paste and not self.negotiated and rest in _MARKS[2:]:
            return                     # the reply to our query came after the already queued line
        if rest:
            self.refuse("incomplete_input")

    def result(self) -> tuple[str, list | None]:
        raw = self.bytes()
        codec = _codec(raw, self.encoding)
        parts, runs, at = [], [], 0
        for part, mode in self.runs:
            parts.append(part.decode(codec))
            size = len(parts[-1].encode("utf-8"))
            runs.append([at, at + size, mode])
            at += size
        # An unsupported terminal, incomplete paste or altered control sequence cannot establish direct input.
        trusted = self.confirmed and not (self.pasted or b"\x1b" in raw)
        return "".join(parts), runs if trusted and runs else None
