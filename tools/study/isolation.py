"""Fail-closed Linux input isolation and leaked-key preflight (§6.3)."""
from __future__ import annotations

import base64
import binascii
import ctypes
import json
import os
import platform
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote_plus


def _overlaps(first, second):
    return first == second or first in second.parents or second in first.parents


def separate(product, oracle):
    product, oracle = Path(product).resolve(), Path(oracle).resolve()
    if _overlaps(product, oracle):
        raise ValueError("product and oracle stores must be disjoint")
    return product, oracle


def _normalized(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def _payloads(public):
    """Text-bearing leaves and explicit grading objects, never routine IDs joined to prose."""
    def walk(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, list):
            for item in value:
                yield from walk(item)
        elif isinstance(value, dict):
            if {"verdict", "parts"} <= value.keys():
                yield json.dumps(value, ensure_ascii=False)
            for item in value.values():
                if isinstance(item, (dict, list, str)):
                    yield from walk(item)

    return list(dict.fromkeys(walk(public)))


def _decodings(text):
    if "%" in text:
        yield "percent", unquote_plus(text)
    for run in re.findall(r"[A-Za-z0-9_+/=-]{20,}", text):
        try:
            padded = run.rstrip("=")
            yield "base64", base64.b64decode(
                padded + "=" * (-len(padded) % 4), altchars=b"-_", validate=True).decode()
        except (ValueError, UnicodeError, binascii.Error):
            pass
        if len(run) % 2 == 0 and re.fullmatch(r"[a-fA-F0-9]+", run):
            try:
                yield "hex", bytes.fromhex(run).decode()
            except UnicodeError:
                pass


def _split_hits(texts, needle):
    """Match a two-way split with surrounding prose, independent of capture order."""
    minimum = 12  # avoid treating incidental tiny fragments as a leak
    if len(needle) < 2 * minimum:
        return
    prefixes = []
    anchor = needle[:minimum]
    for index, text in texts:
        start = text.find(anchor)
        while start != -1:
            end = minimum
            while end < min(len(text) - start, len(needle)) and text[start + end] == needle[end]:
                end += 1
            if end < len(needle):
                prefixes.append((index, end))
            start = text.find(anchor, start + 1)
    for first, longest in prefixes:
        for second, text in texts:
            if first == second:
                continue
            for size in range(min(longest, len(needle) - minimum), minimum - 1, -1):
                if needle[size:] in text:
                    yield first, second
                    break


def _structured_key(text, key):
    """Decode key objects inside prose. Dict equality is independent of field order."""
    if key["question"] not in text:
        return False
    decoder = json.JSONDecoder()
    for opening in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text, opening.start())
        except json.JSONDecodeError:
            continue
        if (isinstance(value, dict) and value.get("question") == key["question"]
                and value.get("parts") == key["parts"]):
            return True
    return False


def check_leaks(public, oracle):
    """Detect private key representations in saves, dialogue, and other input text."""
    from .records import canonical, digest, unique_index

    sources = _payloads(public)
    originals = [(index, _normalized(text)) for index, text in enumerate(sources)]
    raw_decoded = [(index, encoding, value)
                   for index, text in enumerate(sources) for encoding, value in _decodings(text)]
    decoded = [(index, encoding, _normalized(value)) for index, encoding, value in raw_decoded]
    stream = originals + [(index, value) for index, _, value in decoded]
    questions = unique_index([*public.get("questions", []), *public.get("commands", [])],
                             lambda row: row.get("id"), "public leak-check question")
    keys = unique_index([*oracle["answers"], *oracle.get("command_keys", [])],
                        lambda row: row.get("question"), "private leak-check key")
    query_text = {identity: _normalized(q["text"]) for identity, q in questions.items()}
    hits = set()

    def hit(identity, index, mode):
        hits.add((identity, tuple(index) if isinstance(index, tuple) else (index,), mode))

    for key in keys.values():
        identity = digest(key)
        raw = canonical(key)
        representations = {
            raw.decode(), repr(key), json.dumps(key, ensure_ascii=False),
            json.dumps(key, ensure_ascii=True), json.dumps(key, ensure_ascii=True, sort_keys=True),
        }
        # Encoded fragments can split at positions that are not complete encoding units.
        split_forms = representations | {
            base64.b64encode(raw).decode().rstrip("="),
            base64.urlsafe_b64encode(raw).decode().rstrip("="),
            raw.hex(), raw.hex().upper(),
        }
        normalized = {_normalized(form) for form in representations}
        private_parts = _normalized(canonical(key["parts"]).decode())
        qid = key["question"]
        values = {_normalized(str(part["value"])) for part in key["parts"] if part["value"] is not None}
        verdict = key["verdict"]
        markers = values | ({verdict, "None", "null"} if verdict == "absent" else {verdict})
        qa = query_text.get(qid)
        near_key = re.compile(re.escape(qid) + r".{0,100}(?:" +
                              "|".join(map(re.escape, sorted(markers))) + ")", re.I)
        reverse_key = re.compile("(?:" + "|".join(map(re.escape, sorted(markers))) +
                                 r").{0,100}" + re.escape(qid), re.I)
        for index, mode, text in [*((i, "verbatim", t) for i, t in originals), *decoded]:
            if (any(form in text for form in normalized) or private_parts in text or
                    near_key.search(text) or reverse_key.search(text) or
                    qa and any(qa + "A:" + marker in text for marker in markers)):
                hit(identity, index, mode)
        for index, mode, text in [*((i, "structured_json", t) for i, t in enumerate(sources)), *raw_decoded]:
            if _structured_key(text, key):
                hit(identity, index, mode)
        for target in sorted(split_forms):
            for first, second in _split_hits(stream, _normalized(target)):
                hit(identity, (first, second), "split")
    # Manifests and full-sized private seeds are also oracle references.
    extra = [canonical(fact).decode() for fact in oracle.get("facts", [])]
    if len(str(oracle.get("seed", ""))) >= 24:
        extra.append(str(oracle["seed"]))
    for reference in extra:
        needle = _normalized(reference)
        for index, text in stream:
            if needle in text:
                hit(digest(reference), index, "private_reference")
    return {"detector": "key-leak/2", "public_digest": digest(public), "void": bool(hits),
            "hits": [{"key_digest": identity, "location": list(location), "encoding": mode}
                     for identity, location, mode in sorted(hits)]}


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


def launch(role, argv, *, public, protected, readable, writable, env, cwd, allow_public=False):
    """Start a component with a role-specific allowlist and the full custody inventory."""
    if role not in {"upmsd", "scripted_agent", "answer_model"}:
        raise ValueError("unrecognized study component")
    protected = [Path(path).resolve(strict=True) for path in protected]
    if not protected:
        raise ValueError("the protected input inventory is required")
    public = Path(public).resolve(strict=True) if public is not None else None
    if allow_public and (public is None or role == "answer_model"):
        raise ValueError("this role cannot receive the public corpus")
    cwd = Path(cwd).resolve(strict=True)
    executable = Path(argv[0])
    if not executable.is_absolute():
        raise ValueError("component executable must be absolute")
    readable = [*(Path(path).resolve(strict=True) for path in readable), executable.resolve(strict=True)]
    if allow_public:
        readable.append(public)
    writable = [Path(path).resolve(strict=True) for path in writable]
    accessible = [*readable, *writable, cwd]
    if any(_overlaps(root, private) for root in accessible for private in protected):
        raise ValueError("an input root overlaps protected evidence")
    if public is not None and any(_overlaps(root, public) for root in
                                  (writable if allow_public else accessible)):
        raise ValueError("public corpus access is outside the declared role")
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
