#!/usr/bin/env python3
"""Gate 0 probe P-13, stage 1: an archive round trip at the corpus envelope (profile 0.58 §6).

P-13 needs restore (D4 0.48 §14.4 steps 2 to 5), which is not built yet. Stage 1 runs every
part that is built, at the envelope, through the bound cloud target, and records sizes and
times. It does **not** destroy and restore the instance, prove a log position, acknowledge an
unproven restore or open under containment; those wait for restore and the full P-13 run.

Steps:
  1. A throwaway PostgreSQL 16 cluster, tenant, key store, object store and local recovery log,
     all inside a new private work directory. Synthetic data only, never the owner's memory.
  2. F-ENV (evidence 1.50 §1.2: a seeded synthetic corpus of 100,000 event revisions and
     10 GiB of payloads), through the real capture path. The first ``--tagged`` events (small)
     go through the language identifier; then the scope's configuration stops binding it, by a
     configuration row written as the tests write one (no operation changes it yet), and the
     rest are captured with every span tagged ``und``. A few logged permission revisions give
     the recovery log entries.
  3. Archives are enabled with a probe recovery kit (for this synthetic instance only, never the
     owner's), single-copy, to one remote target: a probe folder on the owner's rclone remote,
     which must be absent or empty. Each canonical table's rows are digested before the build.
  4. The archive writer runs once: build, then publication under the partial name, verification,
     the server-side move to the final name and the inventory record (D4 §14.5). Each step is
     timed.
  5. With only the kit and the target, as on a new machine: discovery fetches and validates the
     archive (§14.4 step 1), the test restore loads it into an empty scratch database, every
     payload and sealed record is decrypted, and every table in the manifest is compared with
     the digest taken before the build, row for row.
  6. After a pass, the probe folder is removed with hard delete (``--keep-remote`` keeps it);
     after any other outcome it is kept for inspection. The work directory is removed unless
     ``--keep-work``.

Output: one JSON document on stdout; progress lines on stderr. Neither carries a token, the
rclone configuration's contents or a path of this machine. Exit status: 0 pass, 1 fail, 2 error.
"""
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for p in (os.path.join(ROOT, "src"), ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)

import psycopg  # noqa: E402

from upms import archive, backup, bootstrap, crypto, recovery_log as rl  # noqa: E402
from upms.capture import MAX_INLINE_BYTES, capture_direct  # noqa: E402
from upms.committer import Committer  # noqa: E402
from upms.db import migrate  # noqa: E402
from upms.ids import new_id  # noqa: E402
from upms.logged import LoggedOperations, PermissionRevision  # noqa: E402
from upms.objectstore import ObjectStore  # noqa: E402

GiB = 1 << 30
PROBE = "P-13 stage 1"


def log(msg: str) -> None:
    print(f"[{dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


class Clock:
    """Named durations and the writer's hook points, in seconds since the run started."""

    def __init__(self) -> None:
        self.t0 = time.monotonic()
        self.points: dict[str, float] = {}
        self.spans: dict[str, float] = {}

    def at(self, name: str) -> None:
        self.points[name] = round(time.monotonic() - self.t0, 3)

    @contextlib.contextmanager
    def span(self, name: str):
        start = time.monotonic()
        try:
            yield
        finally:
            self.spans[name] = round(self.spans.get(name, 0.0) + time.monotonic() - start, 3)


@contextlib.contextmanager
def timed_methods(clock: Clock, cls, names: list[str], prefix: str):
    """Time a target class's transfer methods without changing what they do."""
    saved = {n: getattr(cls, n) for n in names}

    def wrap(n, f):
        def g(self, *a, **k):
            with clock.span(f"{prefix}.{n}"):
                return f(self, *a, **k)
        return g
    for n in names:
        setattr(cls, n, wrap(n, saved[n]))
    try:
        yield
    finally:
        for n, f in saved.items():
            setattr(cls, n, f)


# ------------------------------------------------------------------ synthetic corpus

def vocabulary(rnd: random.Random) -> list[str]:
    letters = "abcdefghijklmnopqrstuvwxyz"
    return ["".join(rnd.choice(letters) for _ in range(rnd.randint(2, 9))) for _ in range(6000)]


def sentences(rnd: random.Random, words: list[str], size: int) -> str:
    out, n = [], 0
    while n < size:
        k = rnd.randint(6, 18)
        s = " ".join(rnd.choice(words) for _ in range(k))
        if k > 10:
            s = s.replace(" ", ", ", 1)
        s = s[0].upper() + s[1:] + "."
        out.append(s)
        n += len(s) + 1
    return " ".join(out)


def bulk_sizes(rnd: random.Random, n: int, total: int) -> list[int]:
    """``n`` sizes summing to ``total``, each between half and one and a half times the mean,
    and within the capture limit."""
    if n <= 0:
        return []
    mean = total / n
    if mean > MAX_INLINE_BYTES / 1.5:
        raise SystemExit("payload bytes per event exceed the capture limit")
    sizes = [max(64, int(rnd.uniform(0.5, 1.5) * mean)) for _ in range(n)]
    scale = total / sum(sizes)
    sizes = [max(64, int(s * scale)) for s in sizes]
    sizes[-1] += total - sum(sizes)
    return [min(max(64, s), MAX_INLINE_BYTES - 64) for s in sizes]


def generate(env: dict, args, clock: Clock) -> dict:
    rnd = random.Random(args.seed)
    words = vocabulary(rnd)
    block = sentences(rnd, words, 4 << 20)               # 4 MiB of sentence-shaped text
    com, store, ids = env["committer"], env["store"], env["ids"]
    tagged = min(args.tagged, args.events)
    tagged_bytes = 0

    def cap(i: int, size: int) -> int:
        head = f"Probe event {i}, seed {args.seed}. "
        off = rnd.randrange(0, len(block) - size) if len(block) > size else 0
        text = (head + block[off:off + max(0, size - len(head))]).encode("ascii")
        r = capture_direct(com, store, principal=ids["owner"], request_id=new_id(), scope=ids["scope"], text=text)
        if r.outcome != "committed":
            raise RuntimeError(f"capture {i} not committed: {r.result.get('error')}")
        return len(text)

    with clock.span("generate.tagged"):
        for i in range(tagged):
            tagged_bytes += cap(i, 2048)
    # The scope stops binding the language identifier, as the tests change a configuration.
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        c.execute("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                  " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                  " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at, '[]'::jsonb,"
                  " narrative_language, quota_bytes, default_session_grant FROM canonical.scope_config"
                  " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (ids["scope"],))
    sizes = bulk_sizes(rnd, args.events - tagged, max(0, args.payload_bytes - tagged_bytes))
    bulk_bytes = 0
    with clock.span("generate.bulk"):
        for k, size in enumerate(sizes):
            bulk_bytes += cap(tagged + k, size)
            if (k + 1) % 5000 == 0:
                log(f"captured {tagged + k + 1} of {args.events}")
    rights = ["rwcm", "rwc-", "rwcm"]
    with clock.span("generate.logged"):
        for no, r in enumerate(rights, start=1):
            res = env["ops"].run(principal=ids["owner"], request_id=new_id(), operation="permission_revision",
                                 args={"scope_id": ids["scope"], "expected_revision": no,
                                       "entries": [{"who": "owner", "rights": "rwcm"},
                                                   {"who": "other", "rights": "r---" if r == "rwc-" else "----"}]})
            if res.outcome != "committed":
                raise RuntimeError("permission revision not committed")
    return {"events": args.events, "events_tagged": tagged, "payload_bytes": tagged_bytes + bulk_bytes,
            "payload_bytes_tagged": tagged_bytes, "logged_operations": len(rights), "seed": args.seed}


# ------------------------------------------------------------------ comparison

def canonical_tables(dsn: str) -> list[str]:
    with psycopg.connect(dsn, autocommit=True) as c:
        return [r[0] for r in c.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'canonical'"
                                        " ORDER BY tablename")]


def digests(dsn: str, tables: list[str]) -> dict[str, list]:
    """Per table: row count and the MD5 of the sorted MD5s of every row's text form."""
    out = {}
    with psycopg.connect(dsn, autocommit=True) as c:
        for t in tables:
            n, d = c.execute(f'SELECT count(*), md5(coalesce(string_agg(h, \'\' ORDER BY h), \'\')) FROM'
                             f' (SELECT md5(x::text) h FROM canonical."{t}" x) s').fetchone()
            out[t] = [n, d]
    return out


# ------------------------------------------------------------------ the instance

def start_instance(work: str) -> dict:
    os.environ.setdefault("UPMS_PG_TCP", "1")           # no socket path under a long work directory
    os.environ.setdefault("UPMS_PG_BIN", os.path.join(ROOT, ".dev", "env", "bin"))
    from tests.pgcluster import Cluster
    saved, tempfile.tempdir = tempfile.tempdir, work    # the cluster lives in the work directory
    try:
        cl = Cluster()
    finally:
        tempfile.tempdir = saved
    cl.start()
    cl.create_database("upms")
    super_dsn = cl.conninfo("upms")
    migrate.migrate(super_dsn)
    data = os.path.join(work, "data")
    os.mkdir(data, 0o700)
    os.mkdir(os.path.join(work, "keys"), 0o700)
    kms = crypto.LocalKeyStore(os.path.join(work, "keys", "scope_keys.json"))
    tenant = "p13-" + new_id()[:8]
    log_key = os.urandom(32)
    com = Committer(cl.conninfo("upms", "upms_core"), tenant, kms, os.urandom(32))
    com.acquire()
    ids = bootstrap.init_tenant(com, server_key=os.urandom(32), owner_credential=os.urandom(32),
                                service_credentials={s: os.urandom(32) for s in bootstrap.SERVICES},
                                quota_bytes=64 * GiB)
    store = ObjectStore(os.path.join(data, "objects"))
    rlog = rl.RecoveryLog(log_key, rl.FileLogCopy(os.path.join(data, "local.log")), None)
    ops = LoggedOperations(com, rlog, {**backup.handlers(tenant), "permission_revision": PermissionRevision()})
    staging = os.path.join(data, "staging")
    os.mkdir(staging, 0o700)
    return {"cluster": cl, "super_dsn": super_dsn, "kms": kms, "tenant": tenant, "log_key": log_key,
            "committer": com, "ids": ids, "store": store, "ops": ops, "data": data, "staging": staging,
            "instance": "p13-" + new_id()[:8], "pg_bin": cl.bin}


def tree_bytes(path: str) -> int:
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(path) for f in fs)


# ------------------------------------------------------------------ the run

def run(args, result: dict, clock: Clock) -> int:
    reasons = result.setdefault("reasons", [])
    config = None
    if args.local_target is None:
        config = args.config or subprocess.run(["rclone", "config", "file"], capture_output=True, text=True,
                                               env={"PATH": os.environ.get("PATH", "")}).stdout.strip().splitlines()[-1]
    if os.path.lexists(args.workdir):
        raise SystemExit("--workdir must not exist; the probe creates it")
    need = 3 * args.payload_bytes + 20 * GiB
    free = shutil.disk_usage(os.path.dirname(os.path.abspath(args.workdir))).free
    result["disk"] = {"free_bytes": free, "needed_bytes": need}
    if free < need:
        reasons.append("not_enough_disk")
        return 2
    os.mkdir(args.workdir, 0o700)
    work = os.path.abspath(args.workdir)
    env = None
    snap = snap_dir = None
    try:
        if args.local_target is not None:
            target = {"target_id": new_id(), "class": "local", "policy": "single",
                      "locator": {"path": os.path.abspath(args.local_target)}}
            result["target"] = {"class": "local"}
        else:
            remote, folder = args.remote.rstrip(":"), args.folder
            target = {"target_id": new_id(), "class": "remote", "policy": "single",
                      "locator": {"remote": remote, "path": folder, "backend": args.backend}}
            result["target"] = {"class": "remote", "remote": remote + ":", "backend": args.backend,
                                # a local backend's folder is a path of this machine: not printed
                                "folder": folder if args.backend != "local" else "(local path)"}
            snap, snap_dir = backup._snapshot_config(config, "p13-probe")
            if snap is None:
                reasons.append("rclone_config_refused")
                return 2
            p = subprocess.run(["rclone", "--config", snap, "lsf", f"{remote}:{folder}"], capture_output=True,
                               text=True, timeout=600, env={"PATH": os.environ.get("PATH", "")})
            if p.returncode == 0 and p.stdout.strip():
                reasons.append("probe_folder_not_empty")
                return 2
            if p.returncode != 0 and "directory not found" not in p.stderr:
                reasons.append("probe_folder_unlistable")
                return 2
        log("starting the throwaway instance")
        with clock.span("setup"):
            env = start_instance(work)
        result["rclone"] = (subprocess.run(["rclone", "version"], capture_output=True, text=True,
                                           env={"PATH": os.environ.get("PATH", "")}).stdout.splitlines() or [""])[0]
        log(f"generating {args.events} events, {args.payload_bytes} payload bytes")
        result["corpus"] = generate(env, args, clock)
        result["corpus"]["object_store_bytes"] = tree_bytes(os.path.join(env["data"], "objects"))

        offer = backup.offer_kit(env["kms"], env["instance"])
        offer.activate(env["ops"], owner=env["ids"]["owner"], typed_code=offer.code, targets=[target])
        kit_text = offer.kit.dumps()                     # the probe kit: this synthetic instance's only
        tables = canonical_tables(env["super_dsn"])
        with clock.span("digest.live"):
            live = digests(env["super_dsn"], tables)
        result["corpus"]["canonical_rows"] = sum(v[0] for v in live.values())
        result["corpus"]["canonical_records"] = live.get("record", [0])[0]

        built: dict = {}
        orig_build = archive.build

        def build(**kw):
            with clock.span("archive.build"):
                b = orig_build(**kw)
            built["b"] = b
            return b
        writer = backup.Writer(ops=env["ops"], store=env["store"], kms=env["kms"], log_key=env["log_key"],
                               instance=env["instance"], data_dir=env["data"], staging_root=env["staging"],
                               pg_bin=env["pg_bin"], recovery_principal=env["ids"]["services"]["recovery"],
                               rclone_config=config, hook=clock.at)
        log("building and publishing the archive")
        archive.build = build
        try:
            with timed_methods(clock, backup.RcloneTarget, ["put", "verify", "move", "names"], "target"), \
                    timed_methods(clock, backup.LocalTarget, ["put", "verify", "move", "names"], "target"), \
                    clock.span("writer.run"):
                outcomes = writer.run()
        finally:
            archive.build = orig_build
        out = [{"state": o.state, "failure": o.failure} for o in outcomes]
        result["publication"] = {"outcomes": out}
        if [o["state"] for o in out] != ["current"]:
            reasons.append("publication_failed")
            return 1
        b = built["b"]
        result["archive"] = {"size_bytes": b.size, "sha256": b.sha256, "cut": b.cut,
                             "manifest_payloads": b.manifest.get("payloads"),
                             "within_pin_bound": clock.spans.get("archive.build", 0) <= archive.PIN_SECONDS}
        order = [p for p in ("archive.after_partial", "archive.after_verify", "archive.after_move",
                             "archive.after_record") if p in clock.points]
        result["publication"]["sequence"] = order
        result["publication"]["partial_then_move"] = order == ["archive.after_partial", "archive.after_verify",
                                                               "archive.after_move", "archive.after_record"]

        # As on a new machine: only the kit and the target.
        kit = archive.Kit.parse(kit_text)
        tgt = backup.open_target(backup._check_target(target), rclone_config=snap if snap_dir else None)
        names = tgt.names()
        result["publication"]["names_on_target"] = len(names)
        result["publication"]["partial_left"] = any(n.endswith(".partial") for n in names)
        disc = os.path.join(work, "discover")
        os.mkdir(disc, 0o700)
        log("discovering and validating from the target")
        with timed_methods(clock, type(tgt), ["fetch"], "discover"), clock.span("discover.total"):
            best, seen = backup.discover(tgt, kit, disc, pg_bin=env["pg_bin"])
        result["discovery"] = {"candidates": len(seen), "rejected": [s.rejected for s in seen if s.rejected],
                               "found": best is not None and best.name == b.name}
        if best is None or best.name != b.name:
            reasons.append("discovery_failed")
            return 1
        env["cluster"].create_database("scratch")
        scratch = env["cluster"].conninfo("scratch")
        log("test restore into a scratch database")
        with clock.span("test_restore"):
            report = archive.test_restore(best.validated, scratch_conninfo=scratch, pg_bin=env["pg_bin"])
        result["test_restore"] = {k: report[k] for k in ("ok", "row_counts_match", "payloads", "sealed_records",
                                                          "scope_keys_missing", "cut_matches", "log",
                                                          "signing_key_matches_kit")}
        manifest_tables = sorted(best.validated.manifest["row_counts"])
        with clock.span("digest.restored"):
            restored = digests(scratch, manifest_tables)
        differ = [t for t in manifest_tables if restored[t] != live.get(t)]
        result["record_for_record"] = {"tables": len(manifest_tables), "rows": sum(v[0] for v in restored.values()),
                                       "differing_tables": differ,
                                       "live_tables_not_in_archive": sorted(set(tables) - set(manifest_tables))}
        pay = report["payloads"]
        checks = {
            "publication_current": True,
            "partial_then_move": result["publication"]["partial_then_move"],
            "no_partial_left": not result["publication"]["partial_left"],
            "discovered_and_valid": True,
            "test_restore_ok": bool(report["ok"]),
            "record_for_record": not differ,
            "every_payload_decrypts": pay["undecryptable"] == 0 and pay["mismatched"] == 0
            and pay["referenced"] == result["corpus"]["events"],
        }
        result["checks"] = checks
        reasons.extend(k for k, v in checks.items() if not v)
        return 0 if all(checks.values()) else 1
    finally:
        result["times_s"] = {"spans": clock.spans, "points": clock.points}
        if env is not None:
            with contextlib.suppress(Exception):
                env["committer"].close()
            with contextlib.suppress(Exception):
                env["cluster"].stop()
        passed = not reasons
        if args.local_target is None and snap_dir is not None:
            if passed and not args.keep_remote:
                p = subprocess.run(["rclone", "--config", snap, "purge", *backup.HARD_DELETE[args.backend],
                                    f"{args.remote.rstrip(':')}:{args.folder}"], capture_output=True, text=True,
                                   timeout=3600, env={"PATH": os.environ.get("PATH", "")})
                result["remote_removed"] = p.returncode == 0
            else:
                result["remote_removed"] = False
            shutil.rmtree(snap_dir, ignore_errors=True)
        if not args.keep_work:
            shutil.rmtree(work, ignore_errors=True)
        result["work_removed"] = not os.path.lexists(work)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workdir", required=True, help="a new directory on the host volume; created and removed")
    ap.add_argument("--events", type=int, default=100_000)
    ap.add_argument("--payload-bytes", type=int, default=10 * GiB)
    ap.add_argument("--tagged", type=int, default=1000, help="events captured through the language identifier")
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--remote", default="upms-gdrive:")
    ap.add_argument("--folder", default="upms-probe-p13")
    ap.add_argument("--backend", default="drive", choices=sorted(backup.HARD_DELETE))
    ap.add_argument("--config", default=None, help="rclone configuration (default: `rclone config file`)")
    ap.add_argument("--local-target", default=None, help="a local target directory instead of the remote (tests)")
    ap.add_argument("--keep-remote", action="store_true")
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--debug", action="store_true", help="print a traceback on stderr (it names local paths)")
    args = ap.parse_args(argv)
    clock = Clock()
    result: dict = {"probe": PROBE, "profile": "0.58", "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(
        timespec="seconds"), "parameters": {"events": args.events, "payload_bytes": args.payload_bytes,
                                            "tagged": args.tagged, "seed": args.seed}}
    try:
        code = run(args, result, clock)
    except BaseException as e:
        result.setdefault("reasons", []).append(f"error_{type(e).__name__}")
        if hasattr(e, "code") and isinstance(getattr(e, "code"), str):
            result["error_code"] = e.code
        log(f"stopped: {type(e).__name__}")
        if args.debug:
            import traceback
            traceback.print_exc()
        code = 2
    result["outcome"] = {0: "pass", 1: "fail"}.get(code, "error")
    result["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    print(json.dumps(result, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
