#!/usr/bin/env python3
"""Gate 0 probe P-15: the refresh token under the per-run copy (profile 0.58 §6).

Reading I-38 gives each archive run its own copy of the rclone configuration
(``upms.backup._snapshot_config``); a refresh rclone makes during the run is written to
that copy and dropped with it. That is safe only if the provider keeps the refresh token
when rclone uses it (D-172). This probe looks for a replacement in two exchanges.

``run`` (the default):
  1. Read the original configuration once: its SHA-256, the remote's ``token`` and its
     refresh token R0, kept in memory only.
  2. Make two private copies, A and B, with the archive writer's own function, and set the
     access-token expiry in both in the past.
  3. List the remote with A, then with B, each with ``--config`` and the writer's
     environment (``PATH`` only), so R0 is exchanged twice.
  4. Reread both copies and the original, and decide exactly one outcome, in this order:
     **fail** (either copy's refresh token differs from R0), **inconclusive** (any listing,
     write-back, parse or comparison failed, or the original changed), **pass**.
  5. After a pass, remove both copies. After any other outcome, keep them, private and
     unchanged, until the owner has working access again (``cleanup``).

``cleanup``: lists the remote with the original configuration. If that works, it removes
the kept copies; if not, it says to sign in again with ``rclone config reconnect`` first.

Output: one JSON document on stdout, credential-free. No token, no token digest and no
subprocess output is printed; each listing's stderr is kept in a private file in its own
copy's directory, for the owner only, and goes with it. The configuration's path is not
printed either (it names the owner's home directory). A run refuses to start while copies
of an earlier run are kept (no rerun before recovery).

Exit status: 0 pass, 1 fail, 2 inconclusive, 3 cleanup not done.
"""
import argparse
import configparser
import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from upms.backup import _snapshot_config  # noqa: E402  the archive writer's own copy

PROBE = "P-15"
COPIES = ("p15-probe-a", "p15-probe-b")          # the tenant ids naming the two copies
PAST = "2000-01-01T00:00:00Z"
LIST_TIMEOUT_S = 300
ENCRYPTED = b"# Encrypted rclone configuration File"


class Stop(Exception):
    """Ends the run as inconclusive with a fixed, credential-free reason."""


def now() -> datetime:
    return datetime.now(timezone.utc)


def stamp(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def env() -> dict:
    return {"PATH": os.environ.get("PATH", "")}   # the writer's environment


def rclone_version(rclone: str) -> str:
    try:
        p = subprocess.run([rclone, "version"], capture_output=True, text=True, timeout=60, env=env())
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    first = p.stdout.splitlines()[0].strip() if p.returncode == 0 and p.stdout else ""
    return first if re.fullmatch(r"rclone v[0-9A-Za-z.\-+]+", first) else "unknown"


def default_config(rclone: str) -> str | None:
    try:
        p = subprocess.run([rclone, "config", "file"], capture_output=True, text=True, timeout=60, env=env())
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = [ln.strip() for ln in p.stdout.splitlines() if ln.strip()]
    return lines[-1] if p.returncode == 0 and lines and os.path.isabs(lines[-1]) else None


def read_bytes(path: str) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY)
    try:
        chunks = []
        while chunk := os.read(fd, 1 << 16):
            chunks.append(chunk)
    finally:
        os.close(fd)
    return b"".join(chunks)


def token_of(data: bytes, section: str) -> dict:
    """The remote's token object; raises ``Stop`` with a fixed reason when it cannot be read."""
    if data.startswith(ENCRYPTED):
        raise Stop("config_encrypted")
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        cp.read_string(data.decode("utf-8"))
    except (UnicodeDecodeError, configparser.Error):
        raise Stop("config_unparsable") from None
    if not cp.has_section(section):
        raise Stop("remote_not_found")
    if cp.get(section, "type", fallback=None) != "drive":
        raise Stop("remote_not_drive")
    raw = cp.get(section, "token", fallback=None)
    try:
        tok = json.loads(raw) if raw else None
    except ValueError:
        tok = None
    if not isinstance(tok, dict) or not isinstance(tok.get("refresh_token"), str) or not tok["refresh_token"]:
        raise Stop("token_unparsable")
    return tok


def expiry_of(tok: dict) -> datetime | None:
    s = tok.get("expiry")
    if not isinstance(s, str):
        return None
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?(Z|[+-]\d\d:\d\d)", s)
    if not m:
        return None
    frac = (m.group(2) or "")[:7]                 # Go writes up to nanoseconds; keep microseconds
    zone = "+00:00" if m.group(3) == "Z" else m.group(3)
    try:
        return datetime.fromisoformat(m.group(1) + frac + zone)
    except ValueError:
        return None


def same(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def expire(path: str, section: str) -> None:
    """Rewrite the copy with the remote's token expiry in the past; nothing else changes."""
    data = read_bytes(path)
    tok = token_of(data, section)
    tok["expiry"] = PAST
    lines = data.decode("utf-8").splitlines(keepends=True)
    head = re.compile(r"^\s*\[(.*)\]\s*$")
    key = re.compile(r"^\s*token\s*[=:]")
    inside, hits = False, 0
    for i, ln in enumerate(lines):
        h = head.match(ln)
        if h:
            inside = h.group(1).strip() == section
            continue
        if inside and key.match(ln):
            end = "\n" if ln.endswith("\n") else ""
            lines[i] = "token = " + json.dumps(tok, separators=(",", ":")) + end
            hits += 1
    if hits != 1:
        raise Stop("token_line_not_unique")
    out = "".join(lines).encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".expire-")
    try:
        os.fchmod(fd, 0o600)
        rest = memoryview(out)
        while rest:
            rest = rest[os.write(fd, rest):]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)


def kept(config: str) -> list[str]:
    """Copy directories of earlier probe runs beside the configuration."""
    parent = os.path.dirname(os.path.abspath(config))
    pat = re.compile(r"^\.upms-run-(%s)-[A-Za-z0-9_]{8}$" % "|".join(map(re.escape, COPIES)))
    try:
        return sorted(os.path.join(parent, n) for n in os.listdir(parent) if pat.fullmatch(n))
    except OSError:
        return []


def listing(rclone: str, config: str, remote: str, err_path: str | None) -> bool:
    """One listing of the remote's top level; True when rclone exits 0. Output is never printed."""
    try:
        with open(err_path or os.devnull, "wb") as err:
            if err_path:
                os.fchmod(err.fileno(), 0o600)
            p = subprocess.run([rclone, "--config", config, "lsjson", "--max-depth", "1", remote],
                               stdout=subprocess.DEVNULL, stderr=err, timeout=LIST_TIMEOUT_S, env=env())
        return p.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def decide(per: dict, original_unchanged, reasons: list[str]) -> str:
    """Exactly one outcome, by precedence: fail, inconclusive, pass. ``reasons`` is extended with
    every unmet pass condition."""
    if any(e.get("refresh_token_equals_r0") is False for e in per.values()):
        return "fail"                              # a replacement was observed, whatever else failed
    for name in "AB":
        e = per.get(name, {})
        for k in ("listing_ok", "parsed", "written_back", "refresh_token_equals_r0"):
            if e.get(k) is not True:
                reasons.append(f"{name}_{k}")
    if original_unchanged is not True:
        reasons.append("original_unchanged")
    return "inconclusive" if reasons else "pass"


def run(args) -> tuple[dict, int]:
    started = now()
    result = {"probe": PROBE, "profile": "0.58", "remote": args.remote, "rclone": rclone_version(args.rclone),
              "started_utc": stamp(started)}
    section = args.remote.rstrip(":")
    copies: list[tuple[str, str]] = []            # (path, directory) of A and B
    per = {}
    reasons: list[str] = []
    try:
        config = args.config or default_config(args.rclone)
        if config is None:
            raise Stop("config_path_unknown")
        if kept(config):
            raise Stop("copies_of_an_earlier_run_kept_run_cleanup_first")
        try:
            original = read_bytes(config)
        except OSError:
            raise Stop("config_unreadable") from None
        digest0 = hashlib.sha256(original).hexdigest()
        tok0 = token_of(original, section)
        r0 = tok0["refresh_token"]
        a0 = tok0.get("access_token") if isinstance(tok0.get("access_token"), str) else ""
        for tenant in COPIES:
            path, d = _snapshot_config(config, tenant)
            if path is None:
                raise Stop("copy_refused")          # not a private regular file of this user, or changed
            copies.append((path, d))
            if hashlib.sha256(read_bytes(path)).hexdigest() != digest0:
                raise Stop("original_changed_during_copy")
            expire(path, section)
            if expiry_of(token_of(read_bytes(path), section)) != expiry_of({"expiry": PAST}):
                raise Stop("expiry_not_set")
        for (path, d), name in zip(copies, "AB"):
            per[name] = {"listing_ok": listing(args.rclone, path, args.remote, os.path.join(d, "stderr.txt"))}
        checked = now()
        for (path, _), name in zip(copies, "AB"):
            entry = per[name]
            try:
                tok = token_of(read_bytes(path), section)
            except (OSError, Stop):
                entry.update(parsed=False, written_back=False, refresh_token_equals_r0=None)
                continue
            exp = expiry_of(tok)
            acc = tok.get("access_token")
            entry["parsed"] = True
            entry["written_back"] = bool(exp is not None and exp > checked and isinstance(acc, str) and acc
                                         and not same(acc, a0))
            entry["refresh_token_equals_r0"] = same(tok["refresh_token"], r0)
        try:
            result["original_unchanged"] = hashlib.sha256(read_bytes(config)).hexdigest() == digest0
        except OSError:
            result["original_unchanged"] = None
    except Stop as s:
        reasons.append(str(s))
    except BaseException as e:                     # interrupted or unexpected: never a pass
        reasons.append(f"error_{type(e).__name__}")
    outcome = decide(per, result.get("original_unchanged"), reasons)
    result["copies"] = per
    result["outcome"] = outcome
    if reasons:
        result["reasons"] = reasons
    if outcome == "pass":
        for _, d in copies:
            shutil.rmtree(d, ignore_errors=True)
        left = [d for _, d in copies if os.path.lexists(d)]
        result["copies_removed"] = not left
    else:
        result["copies_kept"] = len(copies)
        if copies:
            result["recovery"] = ("The original may no longer work. Keep the copies; do not rerun. Restore access "
                                  "(a configuration that still lists, or `rclone config reconnect "
                                  f"{args.remote}`), then run this script with `cleanup`.")
    result["finished_utc"] = stamp(now())
    return result, {"pass": 0, "fail": 1}.get(outcome, 2)


def cleanup(args) -> tuple[dict, int]:
    result = {"probe": PROBE, "action": "cleanup", "remote": args.remote, "at_utc": stamp(now())}
    config = args.config or default_config(args.rclone)
    if config is None:
        result.update(done=False, reason="config_path_unknown")
        return result, 3
    dirs = kept(config)
    result["copies_found"] = len(dirs)
    if not dirs:
        result["done"] = True
        return result, 0
    if not listing(args.rclone, config, args.remote, None):
        result.update(done=False, reason="original_does_not_list",
                      next=f"Sign in again with `rclone config reconnect {args.remote}`, then rerun cleanup.")
        return result, 3
    for d in dirs:
        shutil.rmtree(d, ignore_errors=True)
    result["done"] = not kept(config)
    return result, 0 if result["done"] else 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", nargs="?", choices=("run", "cleanup"), default="run")
    ap.add_argument("--remote", default="upms-gdrive:")
    ap.add_argument("--config", default=None, help="rclone configuration (default: `rclone config file`)")
    ap.add_argument("--rclone", default="rclone")
    args = ap.parse_args(argv)
    if not args.remote.endswith(":") or ":" in args.remote[:-1]:
        ap.error("--remote must be a remote name ending in ':'")
    result, code = (run if args.action == "run" else cleanup)(args)
    print(json.dumps(result, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
