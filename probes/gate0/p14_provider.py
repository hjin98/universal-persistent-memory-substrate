#!/usr/bin/env python3
"""Gate 0 probe P-14: provider behaviour of the bound cloud target (profile 0.54 §6).

Runs against an rclone remote the owner has configured (default `upms-gdrive:`),
inside one probe folder. It uploads only random test bytes, never UPMS content.

Steps, following D4 0.48 §14.5's single-copy publication:
  1. publish a first copy under a unique name and verify it by provider hash and by download;
  2. three times: publish a new copy under a new unique name, verify it, then remove the
     previous copy with hard delete and verify the removal by listing (folder and trash);
  3. start a further publication and kill rclone with SIGKILL mid-upload, then check
     that the current copy is intact and whether anything of the interrupted upload is visible;
  4. record the provider's quota figures before and after, including trashed bytes.

The last current copy is left in place for the owner's look at the web view.
Output: one JSON document on stdout. No credential is read or printed.
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

REMOTE = sys.argv[1] if len(sys.argv) > 1 else "upms-gdrive:"
FOLDER = "upms-probe"
SMALL = 32 * 1024 * 1024   # above the 8 MiB chunked-upload cutoff: 4 chunks
LARGE = 512 * 1024 * 1024  # for the interrupted upload
KILL_AFTER_S = 10
HARD = ["--drive-use-trash=false"]


def rc(*args, check=True, timeout=1800):
    p = subprocess.run(["rclone", *args], capture_output=True, text=True, timeout=timeout)
    if check and p.returncode != 0:
        raise RuntimeError(f"rclone {args[0]} failed ({p.returncode}): {p.stderr.strip()[-400:]}")
    return p


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def name():
    return f"upms-probe-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{os.urandom(4).hex()}.upmsarc"


def make(path, size):
    h = hashlib.sha256()
    with open(path, "wb") as f:
        left = size
        while left:
            b = os.urandom(min(left, 4 * 1024 * 1024))
            h.update(b)
            f.write(b)
            left -= len(b)
    return h.hexdigest()


def listing(trashed=False):
    args = ["lsjson", "--hash", "--files-only", f"{REMOTE}{FOLDER}"]
    if trashed:
        args.insert(1, "--drive-trashed-only")
    p = rc(*args, check=False)
    if p.returncode != 0:
        return {"error": p.stderr.strip()[-300:]}
    return [{"name": e["Name"], "size": e["Size"], "hashes": sorted(e.get("Hashes", {}))} for e in json.loads(p.stdout)]


def remote_sha256(n):
    for e in json.loads(rc("lsjson", "--hash", "--files-only", f"{REMOTE}{FOLDER}").stdout):
        if e["Name"] == n:
            return e.get("Hashes", {}).get("sha256"), sorted(e.get("Hashes", {}))
    return None, []


def download_sha256(n):
    h = hashlib.sha256()
    with subprocess.Popen(["rclone", "cat", f"{REMOTE}{FOLDER}/{n}"], stdout=subprocess.PIPE) as p:
        for b in iter(lambda: p.stdout.read(1 << 20), b""):
            h.update(b)
    if p.returncode != 0:
        raise RuntimeError(f"rclone cat failed ({p.returncode})")
    return h.hexdigest()


def about():
    return json.loads(rc("about", "--json", REMOTE).stdout)


def publish(tmp, size):
    n = name()
    local = os.path.join(tmp, n)
    digest = make(local, size)
    t0 = time.monotonic()
    rc("copyto", local, f"{REMOTE}{FOLDER}/{n}")
    up = time.monotonic() - t0
    t0 = time.monotonic()
    prov, kinds = remote_sha256(n)
    hash_ok = prov == digest
    t1 = time.monotonic()
    dl_ok = download_sha256(n) == digest
    dl = time.monotonic() - t1
    os.remove(local)
    return {"name": n, "size": size, "sha256": digest, "upload_s": round(up, 2),
            "provider_hash_kinds": kinds, "provider_sha256_matches": hash_ok,
            "download_verify_matches": dl_ok, "download_verify_s": round(dl, 2),
            "verify_s": round(time.monotonic() - t0, 2)}


def main():
    out = {"probe": "P-14", "remote": REMOTE, "folder": FOLDER, "started": now(),
           "rclone": rc("version").stdout.splitlines()[0], "steps": []}
    out["about_before"] = about()
    rc("mkdir", f"{REMOTE}{FOLDER}")
    if listing():
        out["aborted"] = "probe folder not empty at start"
        print(json.dumps(out, indent=2))
        return 1
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        cur = publish(tmp, SMALL)
        out["steps"].append({"step": "first publication", "at": now(), **cur,
                             "listing_after": listing()})
        for i in range(3):
            new = publish(tmp, SMALL)
            t0 = time.monotonic()
            d = rc("deletefile", *HARD, f"{REMOTE}{FOLDER}/{cur['name']}", check=False)
            del_s = time.monotonic() - t0
            folder = listing()
            trash = listing(trashed=True)
            names = [e["name"] for e in folder] if isinstance(folder, list) else None
            tnames = [e["name"] for e in trash] if isinstance(trash, list) else None
            out["steps"].append({
                "step": f"replacement {i + 1}", "at": now(), **new,
                "removed": cur["name"], "hard_delete_exit": d.returncode, "delete_s": round(del_s, 2),
                "listing_after": folder, "trash_after": trash,
                "only_new_listed": names == [new["name"]],
                "removed_absent_from_trash": tnames is not None and cur["name"] not in tnames,
            })
            cur = new
        # Interrupted publication.
        n = name()
        local = os.path.join(tmp, n)
        make(local, LARGE)
        p = subprocess.Popen(["rclone", "copyto", local, f"{REMOTE}{FOLDER}/{n}"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p.wait(timeout=KILL_AFTER_S)
            finished_before_kill = True
        except subprocess.TimeoutExpired:
            p.send_signal(signal.SIGKILL)
            p.wait()
            finished_before_kill = False
        os.remove(local)
        time.sleep(5)
        folder = listing()
        trash = listing(trashed=True)
        prov, _ = remote_sha256(cur["name"])
        out["steps"].append({
            "step": "interrupted publication", "at": now(), "name": n, "size": LARGE,
            "killed_after_s": KILL_AFTER_S, "finished_before_kill": finished_before_kill,
            "listing_after": folder, "trash_after": trash,
            "interrupted_name_visible": isinstance(folder, list) and any(e["name"] == n for e in folder),
            "current_copy_provider_sha256_matches": prov == cur["sha256"],
            "current_copy_download_verify_matches": download_sha256(cur["name"]) == cur["sha256"],
        })
    out["about_after"] = about()
    out["left_in_place"] = cur["name"]
    out["finished"] = now()
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
