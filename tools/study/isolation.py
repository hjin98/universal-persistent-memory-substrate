"""Fail-closed Linux input isolation and leaked-key preflight (§6.3)."""
from __future__ import annotations

import base64
import ctypes
import json
import os
import platform
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote


def _overlaps(first, second):
    return first == second or first in second.parents or second in first.parents


def separate(product, oracle):
    product, oracle = Path(product).resolve(), Path(oracle).resolve()
    if _overlaps(product, oracle):
        raise ValueError("product and oracle stores must be disjoint")
    return product, oracle


def _normalized(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def check_leaks(public, oracle):
    """Search grading representations and two ordered event fragments."""
    from .records import canonical, digest

    keys = []
    for key in oracle["answers"]:
        raw = canonical(key)
        forms = {
            "verbatim": raw.decode(),
            "json_escape": json.dumps(key, ensure_ascii=True, sort_keys=True, separators=(",", ":")),
            "base64": base64.b64encode(raw).decode().rstrip("="),
            "base64url": base64.urlsafe_b64encode(raw).decode().rstrip("="),
            "hex": raw.hex(),
            "url": quote(raw, safe=""),
        }
        for part in key["parts"]:
            if part["value"] is not None:
                # A bare value is evidence and can also occur in another workstream.
                forms[f"answer_field_{part['part']}"] = (
                    f"answer:{key['question']}:{part['part']}:{part['value']}")
        keys.append((key, forms))

    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, list):
            for item in value:
                yield from strings(item)
        elif isinstance(value, dict):
            yield canonical(value).decode()
            for name in sorted(value):
                yield from strings(value[name])

    events = public["events"]
    other = {name: value for name, value in public.items() if name != "events"}
    pieces = [("metadata", list(strings(other)))]
    for index, event in enumerate(events):
        pieces.append((index, list(strings(event))))
    normalized = [(where, [_normalized(piece) for piece in group]) for where, group in pieces]
    stream = []
    for event in events:
        if "prelude" in event:
            stream.append(_normalized(event["prelude"]["arguments"]["text"]))
        stream.append(_normalized(event["arguments"].get("text", "")))
    hits = []
    for key, forms in keys:
        for mode, target in forms.items():
            needle = _normalized(target)
            for where, group in normalized:
                if any(needle in piece for piece in group):
                    hits.append({"key_digest": digest(key), "location": where, "encoding": mode})
            for i, j in _split_hits(stream, needle):
                hits.append({"key_digest": digest(key), "location": [i, j], "encoding": mode})
    return {"detector": "key-leak/1", "public_digest": digest(public), "void": bool(hits),
            "hits": hits}


def _split_hits(events, needle):
    prefixes = {}
    for index, text in enumerate(events):
        # A split starts at a suffix of one event and finishes at a prefix of a later event.
        for size, earlier in prefixes.items():
            if text.startswith(needle[size:]):
                for previous in earlier:
                    yield previous, index
        start = text.find(needle[0], max(0, len(text) - len(needle) + 1))
        while start != -1:
            fragment = text[start:]
            if needle.startswith(fragment):
                prefixes.setdefault(len(fragment), []).append(index)
            start = text.find(needle[0], start + 1)


# Linux Landlock filesystem access rights. Receiving an already-open FD bypasses
# filesystem open checks, so the launcher supplies only pipes and closes other FDs.
_FS_EXECUTE = 1 << 0
_FS_WRITE_FILE = 1 << 1
_FS_READ_FILE = 1 << 2
_FS_READ_DIR = 1 << 3
_FS_READ = _FS_EXECUTE | _FS_READ_FILE | _FS_READ_DIR


class _Ruleset(ctypes.Structure):
    _fields_ = [("handled_access_fs", ctypes.c_uint64)]


class _PathRule(ctypes.Structure):
    _pack_ = 1
    _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int)]


def _restrict(readable, writable):
    """Apply an inherited allowlist before exec. No permissive fallback."""
    if sys.platform != "linux" or platform.machine() not in {"x86_64", "aarch64"}:
        raise OSError("Landlock launcher requires supported Linux")
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype = ctypes.c_long

    def checked(result):
        if result < 0:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))
        return result

    abi = checked(libc.syscall(444, 0, 0, 1))  # LANDLOCK_CREATE_RULESET_VERSION
    # ABI 3 handles truncation as well as read, write, creation, deletion and rename.
    if abi < 3:
        raise OSError("Landlock ABI 3 or higher required")
    directory_write = ((1 << 13) - 1) & ~_FS_READ
    directory_write |= (1 << 13) | (1 << 14)  # REFER, TRUNCATE
    ruleset = _Ruleset(_FS_READ | directory_write)
    ruleset_fd = checked(libc.syscall(444, ctypes.byref(ruleset), ctypes.sizeof(ruleset), 0))
    try:
        for roots, rights in ((readable, _FS_READ), (writable, _FS_READ | directory_write)):
            for root in roots:
                fd = os.open(root, os.O_PATH | os.O_CLOEXEC)
                try:
                    access = rights
                    if not os.path.isdir(root):
                        access &= _FS_READ_FILE | _FS_EXECUTE | _FS_WRITE_FILE | (1 << 14)
                    rule = _PathRule(access, fd)
                    checked(libc.syscall(445, ruleset_fd, 1, ctypes.byref(rule), 0))
                finally:
                    os.close(fd)
        checked(libc.prctl(38, 1, 0, 0, 0))  # PR_SET_NO_NEW_PRIVS
        checked(libc.syscall(446, ruleset_fd, 0))
    finally:
        os.close(ruleset_fd)


def launch(role, argv, *, public, oracle, readable, writable, env, cwd):
    """Start one unprivileged component. Caller owns its IPC and approved runtime inputs."""
    if role not in {"upmsd", "scripted_agent", "answer_model"}:
        raise ValueError("unrecognized study component")
    public, oracle = separate(public, oracle)
    cwd = Path(cwd).resolve(strict=True)
    executable = Path(argv[0])
    if not executable.is_absolute():
        raise ValueError("component executable must be absolute")
    readable = [public, *(Path(path).resolve(strict=True) for path in readable),
                executable.resolve(strict=True)]
    writable = [Path(path).resolve(strict=True) for path in writable]
    if any(_overlaps(root, oracle) for root in [*readable, *writable, cwd]):
        raise ValueError("an input root overlaps the oracle")
    if any(_overlaps(root, public) for root in writable):
        raise ValueError("the public input store is read-only")
    config = json.dumps([[str(path) for path in readable], [str(path) for path in writable]])
    return subprocess.Popen(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), config, *argv],
        cwd=cwd, env={**env, "ORT_DISABLE_TELEMETRY": "1"}, close_fds=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )


if __name__ == "__main__":
    # The trusted trampoline only reads its configuration and execs the component.
    # A refusal and any other startup failure terminate before a component can run.
    try:
        _restrict(*json.loads(sys.argv[1]))
        os.execve(sys.argv[2], sys.argv[2:], os.environ)
    except (OSError, ValueError):
        sys.exit(125)
