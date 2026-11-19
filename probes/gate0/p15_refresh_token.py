#!/usr/bin/env python3
"""Gate 0 probe P-15: the refresh token under the per-run copy (profile 0.58 §6).

Reading I-38 gives each archive run its own copy of the rclone configuration
(``upms.backup._snapshot_config``); a refresh rclone makes during the run is written to
that copy and dropped with it. That is safe only if the provider keeps the refresh token
when rclone uses it (D-172). This probe looks for a replacement in two exchanges.

``run`` (the default):
  1. Read the original configuration once: its SHA-256, the remote's ``token`` and its
     refresh token R0, kept in memory only.
  2. Make two private copies, A and B, with the archive writer's own function, record in each
     copy's directory which configuration and remote the run used, and set the access-token
     expiry in both copies in the past.
  3. List the remote with A, then with B, each with ``--config`` and the writer's
     environment (``PATH`` only), so R0 is exchanged twice.
  4. Reread every copy that exists and the original, even after a failure or an interrupt
     (F-P15-02), and decide exactly one outcome, in this order: **fail** (a copy's refresh
     token differs from R0), **inconclusive** (any listing, write-back, parse or comparison
     failed, the original changed, or the run stopped early), **pass**.
  5. After a pass, remove both copies. After any other outcome, keep them, private and
     unchanged, until the owner has working access again (``cleanup``).

``cleanup`` removes only the copies of a run that used this configuration and this remote
(F-P15-03). Where that run started an exchange, a listing proves nothing (a cached access
token can serve it after its refresh token stopped working, F-P15-01), so cleanup also
requires the owner's ``--reconnected`` (they signed in again with ``rclone config reconnect``
on this configuration) and that the configuration has changed since the run; then a listing
with it must succeed. Copies of a run that stopped before any exchange go without that.

Output: one JSON document on stdout, credential-free, also after a failure or an interrupt
that Python can catch from the start of ``main`` until the document is printed (F-P15-04,
F-P15-R02). Not covered: an interrupt while Python loads its standard library before ``main``,
or while the document is being printed; invalid arguments, which argparse reports as text;
SIGKILL, power loss and an unwritable stdout. A replacement already observed stays a fail
whatever is interrupted later (F-P15-R01). An interrupted rclone is killed and waited for;
if its end cannot be confirmed, the result says so (F-P15-R03). No token, no token digest,
no exception text and no subprocess output is printed; each listing's stderr is kept in a
private file in its own copy's directory, for the owner only, and goes with it. The
configuration's path is not printed either (it names the owner's home directory). A run
refuses to start while copies of an earlier run are kept (no rerun before recovery).

Exit status: 0 pass or cleanup done, 1 fail, 2 inconclusive, 3 cleanup not done.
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

import importlib

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")
UNCONFIRMED: list[str] = []                       # rclone processes whose end was not confirmed


def writer_snapshot():
    """The archive writer's own copy function, imported inside the guarded run (F-P15-R02)."""
    if SRC not in sys.path:
        sys.path.insert(0, SRC)
    try:
        return importlib.import_module("upms.backup")._snapshot_config
    except Exception:
        raise Stop("archive_writer_unavailable") from None

PROBE = "P-15"
COPIES = ("p15-probe-a", "p15-probe-b")          # the tenant ids naming the two copies
PAST = "2000-01-01T00:00:00Z"
LIST_TIMEOUT_S = 300
ENCRYPTED = b"# Encrypted rclone configuration File"
RUN_FILE = "probe-run.json"                       # private: which configuration and remote, digest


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


def write_private(path: str, data: bytes) -> None:
    """Replace ``path`` atomically with ``data``, mode 0600."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".write-")
    try:
        try:
            os.fchmod(fd, 0o600)
            rest = memoryview(data)
            while rest:
                rest = rest[os.write(fd, rest):]
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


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
    write_private(path, "".join(lines).encode("utf-8"))


def kept(config: str) -> list[str] | None:
    """Copy directories of probe runs beside the configuration; ``None`` when the directory
    cannot be listed (unknown, not empty)."""
    parent = os.path.dirname(os.path.abspath(config))
    pat = re.compile(r"^\.upms-run-(%s)-[A-Za-z0-9_]{8}$" % "|".join(map(re.escape, COPIES)))
    try:
        return sorted(os.path.join(parent, n) for n in os.listdir(parent) if pat.fullmatch(n))
    except OSError:
        return None


def record(d: str, ident: dict) -> None:
    write_private(os.path.join(d, RUN_FILE), json.dumps(ident, sort_keys=True).encode("utf-8"))


def identity(d: str) -> dict | None:
    try:
        v = json.loads(read_bytes(os.path.join(d, RUN_FILE)))
    except (OSError, ValueError):
        return None
    return v if isinstance(v, dict) else None


def end(p: subprocess.Popen, name: str) -> None:
    """Kill rclone and wait for it; record it when its end cannot be confirmed (F-P15-R03)."""
    try:
        p.kill()
        p.wait(timeout=30)
    except BaseException:
        if p.poll() is None:
            UNCONFIRMED.append(name)


def listing(rclone: str, config: str, remote: str, err_path: str | None, name: str = "listing") -> bool:
    """One listing of the remote's top level; True when rclone exits 0. Output is never printed.
    On a timeout or an interrupt rclone is killed and waited for before this returns or raises."""
    try:
        with open(err_path or os.devnull, "wb") as err:
            if err_path:
                os.fchmod(err.fileno(), 0o600)
            p = subprocess.Popen([rclone, "--config", config, "lsjson", "--max-depth", "1", remote],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err, env=env())
    except OSError:
        return False
    try:
        return p.wait(timeout=LIST_TIMEOUT_S) == 0
    except subprocess.TimeoutExpired:
        end(p, name)
        return False
    except BaseException:
        end(p, name)
        raise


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


def observe(copies, per, section, r0, a0, config, digest0, reasons) -> bool | None:
    """Read-only final observation of every copy that exists and of the original. Runs after
    any outcome of the exchanges, so a replacement already persisted is seen (F-P15-02).
    Returns whether the original is unchanged (``None`` when unknown)."""
    checked = now()
    for (path, _), name in zip(copies, "AB"):
        entry = per.setdefault(name, {})
        entry.setdefault("listing_ok", None)
        for k in ("parsed", "written_back", "refresh_token_equals_r0"):
            entry.setdefault(k, None)
        try:
            try:
                tok = token_of(read_bytes(path), section)
            except (OSError, Stop):
                entry["parsed"] = False
                continue
            entry["parsed"] = True
            entry["refresh_token_equals_r0"] = same(tok["refresh_token"], r0)   # first: nothing can hide it
            exp, acc = expiry_of(tok), tok.get("access_token")
            entry["written_back"] = bool(exp is not None and exp > checked and isinstance(acc, str) and acc
                                         and not same(acc, a0))
        except BaseException as e:                 # what was observed so far is kept
            reasons.append(f"observation_error_{type(e).__name__}")
    if config is None or digest0 is None:
        return None
    try:
        return hashlib.sha256(read_bytes(config)).hexdigest() == digest0
    except BaseException:
        return None


def run(args, result: dict) -> tuple[dict, int]:
    """Fills ``result`` in place, so ``main``'s last boundary still holds every observation."""
    per: dict = {}
    reasons: list[str] = []
    result.update(probe=PROBE, profile="0.58", remote=args.remote, started_utc=stamp(now()),
                  copies=per, reasons=reasons)
    section = args.remote.rstrip(":")
    copies: list[tuple[str, str]] = []            # (path, directory) of A and B
    config = digest0 = r0 = None
    a0 = ""
    try:
        result["rclone"] = rclone_version(args.rclone)
        snapshot = writer_snapshot()
        config = args.config or default_config(args.rclone)
        if config is None:
            raise Stop("config_path_unknown")
        found = kept(config)
        if found is None:
            raise Stop("config_directory_unlistable")
        if found:
            raise Stop("copies_of_an_earlier_run_kept_run_cleanup_first")
        try:
            original = read_bytes(config)
        except OSError:
            raise Stop("config_unreadable") from None
        digest0 = hashlib.sha256(original).hexdigest()
        tok0 = token_of(original, section)
        r0 = tok0["refresh_token"]
        a0 = tok0.get("access_token") if isinstance(tok0.get("access_token"), str) else ""
        ident = {"config": os.path.realpath(config), "remote": args.remote, "digest0": digest0,
                 "exchanges_started": False}
        for tenant in COPIES:
            path, d = snapshot(config, tenant)
            if path is None:
                raise Stop("copy_refused")          # not a private regular file of this user, or changed
            copies.append((path, d))
            record(d, ident)
            if hashlib.sha256(read_bytes(path)).hexdigest() != digest0:
                raise Stop("original_changed_during_copy")
            expire(path, section)
            if expiry_of(token_of(read_bytes(path), section)) != expiry_of({"expiry": PAST}):
                raise Stop("expiry_not_set")
        ident["exchanges_started"] = True          # recorded before the first exchange can begin
        for _, d in copies:
            record(d, ident)
        for (path, d), name in zip(copies, "AB"):
            per[name] = {"listing_ok": None}
            per[name]["listing_ok"] = listing(args.rclone, path, args.remote, os.path.join(d, "stderr.txt"),
                                              name)
    except Stop as s:
        reasons.append(str(s))
    except BaseException as e:                     # interrupted or unexpected: never a pass
        reasons.append(f"error_{type(e).__name__}")
    if UNCONFIRMED:
        result["rclone_end_unconfirmed"] = list(UNCONFIRMED)
        reasons.append("rclone_end_unconfirmed")
    if copies and r0 is not None:
        try:
            result["original_unchanged"] = observe(copies, per, section, r0, a0, config, digest0, reasons)
        except BaseException as e:
            reasons.append(f"observation_error_{type(e).__name__}")
    outcome = decide(per, result.get("original_unchanged"), reasons)
    result["outcome"] = outcome
    if not reasons:
        del result["reasons"]
    if outcome == "pass":
        try:
            for _, d in copies:
                shutil.rmtree(d, ignore_errors=True)
            result["copies_removed"] = not any(os.path.lexists(d) for _, d in copies)
        except BaseException as e:
            result["copies_removed"] = False
            result.setdefault("reasons", reasons).append(f"removal_error_{type(e).__name__}")
        if not result["copies_removed"]:
            result["next"] = ("The pass stands, but a copy holding credentials is left beside the configuration "
                              "(a directory named .upms-run-p15-probe-*); remove it by hand.")
    else:
        result["copies_kept"] = len(copies)
        if copies:
            result["recovery"] = ("The original may no longer work. Keep the copies; do not rerun. Sign in again "
                                  f"with `rclone config reconnect {args.remote}` on this configuration, then run "
                                  "this script with `cleanup --reconnected`.")
    result["finished_utc"] = stamp(now())
    return result, {"pass": 0, "fail": 1}.get(outcome, 2)


def cleanup(args, result: dict) -> tuple[dict, int]:
    result.update(probe=PROBE, action="cleanup", remote=args.remote, at_utc=stamp(now()), done=False)
    try:
        config = args.config or default_config(args.rclone)
        if config is None:
            result["reason"] = "config_path_unknown"
            return result, 3
        dirs = kept(config)
        if dirs is None:
            result["reason"] = "config_directory_unlistable"
            return result, 3
        mine, unidentified, other = [], 0, 0
        for d in dirs:
            ident = identity(d)
            if ident is None:
                unidentified += 1
            elif ident.get("config") == os.path.realpath(config) and ident.get("remote") == args.remote:
                mine.append((d, ident))
            else:
                other += 1
        result.update(copies_found=len(mine), copies_unidentified=unidentified, copies_of_other_runs=other)
        if not mine:
            result["done"] = not unidentified and not other
            if not result["done"]:
                result["reason"] = "only_copies_this_cleanup_may_not_remove"
            return result, 0 if result["done"] else 3
        if any(i.get("exchanges_started") is not False for _, i in mine):
            if not args.reconnected:
                result.update(reason="reconnect_not_confirmed",
                              next=f"Sign in again with `rclone config reconnect {args.remote}` on this "
                                   "configuration, then run cleanup with --reconnected.")
                return result, 3
            try:
                current = hashlib.sha256(read_bytes(config)).hexdigest()
            except OSError:
                current = None
            if current is None or any(current == i.get("digest0") for _, i in mine):
                result.update(reason="config_unchanged_since_the_run",
                              next=f"The configuration is as the run left it; `rclone config reconnect "
                                   f"{args.remote}` rewrites it. Sign in again, then rerun cleanup.")
                return result, 3
            if not listing(args.rclone, config, args.remote, None):
                result.update(reason="original_does_not_list",
                              next=f"Sign in again with `rclone config reconnect {args.remote}`, then rerun cleanup.")
                return result, 3
        for d, _ in mine:
            shutil.rmtree(d, ignore_errors=True)
        left = sum(os.path.lexists(d) for d, _ in mine)
        result["copies_removed"] = len(mine) - left
        result["done"] = left == 0 and not unidentified and not other
        if left:
            result["reason"] = "removal_failed"
        elif not result["done"]:
            result["reason"] = "only_copies_this_cleanup_may_not_remove"
        return result, 0 if result["done"] else 3
    except BaseException as e:
        result["reason"] = f"error_{type(e).__name__}"
        return result, 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", nargs="?", choices=("run", "cleanup"), default="run")
    ap.add_argument("--remote", default="upms-gdrive:")
    ap.add_argument("--config", default=None, help="rclone configuration (default: `rclone config file`)")
    ap.add_argument("--rclone", default="rclone")
    ap.add_argument("--reconnected", action="store_true",
                    help="cleanup: you signed in again with `rclone config reconnect` on this configuration")
    args = ap.parse_args(argv)
    if not args.remote.endswith(":") or ":" in args.remote[:-1]:
        ap.error("--remote must be a remote name ending in ':'")
    result: dict = {}
    try:
        result, code = (run if args.action == "run" else cleanup)(args, result)
    except BaseException as e:                     # last boundary: a fixed reason, never a traceback
        result.setdefault("probe", PROBE)
        reason = f"error_{type(e).__name__}"
        if args.action == "run":
            result.setdefault("reasons", []).append(reason)
            failed = any(isinstance(v, dict) and v.get("refresh_token_equals_r0") is False
                         for v in result.get("copies", {}).values())
            result["outcome"] = "fail" if failed else "inconclusive"   # an observed replacement stays a fail
            result["recovery"] = ("Copies of this run may be kept beside the configuration. Keep them; do not rerun. "
                                  f"Sign in again with `rclone config reconnect {args.remote}` on this "
                                  "configuration, then run this script with `cleanup --reconnected`.")
            code = 1 if failed else 2
        else:
            result.update(done=False, reason=reason)
            code = 3
    print(json.dumps(result, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
