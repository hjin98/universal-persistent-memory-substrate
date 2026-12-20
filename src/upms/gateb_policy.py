"""Shared read-only parser for Gate B kernel memory-policy files."""

import re
from enum import Enum
from pathlib import Path


_MOUNT_ESCAPE = {"040": " ", "011": "\t", "012": "\n", "134": "\\"}
_CORE_FILE = re.compile(r"/?(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+(?:/(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+)*")


class Status(str, Enum):
    __str__ = str.__str__

    OK = "OK"
    VIOLATION = "VIOLATION"
    UNKNOWN = "UNKNOWN"


class HostUnknown(RuntimeError):
    """A required host fact could not be established. Refuse this sample."""

    status = Status.UNKNOWN


def _require(condition: bool, detail: str) -> None:
    if not condition:
        raise HostUnknown(detail)


def _lines(raw: bytes, source: str) -> list[str]:
    try:
        body = raw.decode("utf-8")
    except UnicodeError as error:
        raise HostUnknown(f"{source}: invalid UTF-8") from error
    _require(body.endswith("\n") and all(c in "\n\t" or c.isprintable() for c in body),
             f"{source}: incomplete or malformed text")
    lines = body[:-1].split("\n")
    _require(all(lines), f"{source}: empty line")
    return lines


def _single_line(path: Path) -> str:
    lines = _lines(path.read_bytes(), path.name)
    _require(len(lines) == 1, f"{path.name}: expected one line")
    return lines[0]


def _number(value: str) -> int:
    _require(re.fullmatch(r"[0-9]{1,20}", value) is not None, "expected ASCII decimal number")
    return int(value)


def _positive_number(value: str) -> int:
    number = _number(value)
    _require(number > 0, "expected a positive number")
    return number


def _device(value: str) -> tuple[int, int]:
    fields = value.split(":")
    _require(len(fields) == 2, "malformed device number")
    return _number(fields[0]), _number(fields[1])


def _absolute_path(value: str) -> str:
    _require(value == "/" or (value.startswith("/") and all(
        part not in ("", ".", "..") for part in value[1:].split("/")
    )), "expected a canonical absolute path")
    return value


def _decode_mount_field(value: str, *, strict: bool = True) -> str:
    def decode(match: re.Match[str]) -> str:
        code = match[0][1:]
        if strict:
            _require(code in _MOUNT_ESCAPE, "invalid mount table escape")
        return _MOUNT_ESCAPE.get(code, match[0])

    return re.sub(r"\\.{0,3}", decode, value)


def _swap_enabled(proc: Path) -> bool:
    header, *rows = _lines((proc / "swaps").read_bytes(), "swaps")
    _require(header.split() == ["Filename", "Type", "Size", "Used", "Priority"], "swaps: malformed header")
    for row in rows:
        fields = row.split()
        _require(len(fields) == 5, "swaps: wrong field count")
        filename, kind, size, used, priority = fields
        _absolute_path(_decode_mount_field(filename))
        _require(kind in ("file", "partition") and _number(used) <= _positive_number(size)
                 and re.fullmatch(r"-?[0-9]{1,20}", priority) is not None, "swaps: malformed row")
    return bool(rows)


def _hibernation_enabled(sys: Path) -> bool:
    states = _single_line(sys / "power/state").split()
    _require(bool(states) and len(states) == len(set(states)) and
             set(states) <= {"freeze", "standby", "mem", "disk"}, "power/state: unexpected states")
    if "disk" not in states:
        return False
    modes = _single_line(sys / "power/disk").split()
    if modes == ["[disabled]"]:
        return False
    plain = [mode.removeprefix("[").removesuffix("]") for mode in modes]
    _require(len(plain) == len(set(plain)) and set(plain) <= {"platform", "shutdown", "reboot", "suspend", "test_resume"}
             and sum(mode == f"[{value}]" for mode, value in zip(modes, plain)) == 1
             and all(mode in (value, f"[{value}]") for mode, value in zip(modes, plain)),
             "power/disk: unexpected modes")
    return True


def _crash_kernel_loaded(sys: Path) -> bool:
    loaded = _single_line(sys / "kernel/kexec_crash_loaded")
    _require(loaded in ("0", "1"), "kexec_crash_loaded: expected 0 or 1")
    return loaded == "1"


def _core_pattern_is_non_file(proc: Path) -> bool:
    raw = (proc / "sys/kernel/core_pattern").read_bytes()
    _require(raw.endswith(b"\n"), "core_pattern: incomplete input")
    pattern = raw[:-1].decode("ascii", errors="replace")
    return (_CORE_FILE.fullmatch(pattern) is None
            or "/" in pattern and not pattern.startswith("/")
            or pattern.rsplit("/", 1)[-1] in (".", ".."))


def sample_memory_policy(proc: Path, sys: Path, *, local_checks=()) -> dict[str, Status]:
    checks = {
        "swap": lambda: _swap_enabled(proc),
        "resume": lambda: _device(_single_line(sys / "power/resume")) != (0, 0),
        "hibernation": lambda: _hibernation_enabled(sys),
        "crash_kernel": lambda: _crash_kernel_loaded(sys),
        "core_pattern": lambda: _core_pattern_is_non_file(proc),
    }
    checks.update(local_checks)
    result = {}
    for name, check in checks.items():
        try:
            result[name] = Status.VIOLATION if check() else Status.OK
        except (OSError, HostUnknown, AttributeError, ValueError):
            result[name] = Status.UNKNOWN
    return result
