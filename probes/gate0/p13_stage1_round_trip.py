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
  6. Cleanup, each step attempted on its own and reported (F-P13S1-02): PostgreSQL is stopped;
     the probe folder is removed with hard delete only after a pass, only if it was absent or
     empty at admission and only if it then holds nothing but this run's archive (F-P13S1-01);
     after any other outcome, or an exception or interrupt, it is kept. The synthetic probe kit
     is written to ``<workdir>/retained/`` before publication and kept there whenever an archive
     may remain, so a kept archive can be opened again (F-P13S1R-03). The work directory is
     removed unless ``--keep-work`` (which keeps the stopped databases too), and never while
     PostgreSQL is not confirmed stopped. SIGINT, SIGTERM and SIGHUP are held during cleanup and
     delivered after it; the configuration copy is removed in a ``finally`` (F-P13S1R-04).

One configuration lineage (F-P13S1-03): the probe copies the rclone configuration once, checks
the folder with that copy, and gives the same copy to the writer (which makes its own per-run
copy of it), to discovery and to the purge.

Output: one JSON document on stdout; progress lines on stderr. Neither carries a token, the
rclone configuration's contents or a path of this machine. SIGTERM and SIGHUP end the run like
an interrupt, through the same cleanup; SIGKILL or a host failure leave the work directory, the
configuration copy, the probe folder and possibly a running PostgreSQL behind, with no output.
Exit status: 0 pass, 1 fail, 2 error.
"""
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import random
import shutil
import signal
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
EXPECTED_SEQUENCE = ["archive.after_partial", "archive.after_verify", "archive.after_move", "archive.after_record"]


def publication_sequence(events: list[str]) -> list[str]:
    """The publication hooks as they occurred, repeats included (F-P13S1-05)."""
    return [e for e in events if e in EXPECTED_SEQUENCE]


def log(msg: str) -> None:
    print(f"[{dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


class Clock:
    """Named durations and the writer's hook points, in seconds since the run started."""

    def __init__(self) -> None:
        self.t0 = time.monotonic()
        self.points: dict[str, float] = {}
        self.spans: dict[str, float] = {}
        self.events: list[str] = []                   # every hook occurrence, in order

    def at(self, name: str) -> None:
        self.events.append(name)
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

def start_instance(work: str, res: dict) -> dict:
    os.environ.setdefault("UPMS_PG_TCP", "1")           # no socket path under a long work directory
    os.environ.setdefault("UPMS_PG_BIN", os.path.join(ROOT, ".dev", "env", "bin"))
    from tests.pgcluster import Cluster
    saved, tempfile.tempdir = tempfile.tempdir, work    # the cluster lives in the work directory
    try:
        cl = Cluster()
    finally:
        tempfile.tempdir = saved
    res["cluster"] = cl                                 # registered before it can run (F-P13S1R-02)
    start_cluster(cl)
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
    res["committer"] = com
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

def start_cluster(cl) -> None:
    """``Cluster.start`` without its deletion of the files on a failed start: the cleanup stops
    the server, or confirms there is none, before anything is removed (F-P13S1R-02)."""
    cl._run("initdb", "-D", cl.data, "--data-checksums", "-A", "trust", "-E", "UTF8", "--locale=C",
            "-U", cl.superuser)
    if cl.tcp:
        listen = f"-c listen_addresses=127.0.0.1 -c port={cl.port} -c unix_socket_directories=''"
    else:
        listen = f"-c listen_addresses='' -c unix_socket_directories={cl.sock}"
    cl._run("pg_ctl", "-D", cl.data, "-w", "-l", os.path.join(cl.root, "log"),
            "-o", f"{listen} -c wal_level=replica -c synchronous_commit=on -c fsync=on", "start")


def stop_cluster(cl) -> bool:
    """Stop PostgreSQL without deleting its files; True only once it is confirmed stopped."""
    for mode in ("fast", "immediate"):
        try:
            subprocess.run([os.path.join(cl.bin, "pg_ctl"), "-D", cl.data, "-w", "-m", mode, "stop"],
                           check=True, capture_output=True, timeout=300)
            return True
        except BaseException:
            continue
    if not os.path.exists(os.path.join(cl.data, "PG_VERSION")):
        return True                                     # never initialized: no server can run from it
    st = subprocess.run([os.path.join(cl.bin, "pg_ctl"), "-D", cl.data, "status"], capture_output=True)
    return st.returncode == 3                           # 3: no server running


def retain_kit(work: str, text: str) -> None:
    """The synthetic probe kit, private, beside nothing else in ``<workdir>/retained/``."""
    d = os.path.join(work, "retained")
    os.mkdir(d, 0o700)
    fd = os.open(os.path.join(d, "probe-kit.txt"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


def rclone_run(snap: str, *args: str, timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(["rclone", "--config", snap, *args], capture_output=True, text=True, timeout=timeout,
                          env={"PATH": os.environ.get("PATH", "")})


def run(args, result: dict, clock: Clock) -> int:
    st = {"admitted": False, "published": False, "success": False}
    res: dict = {}
    try:
        return body(args, result, clock, st, res)
    finally:
        try:
            cleanup(args, result, st, res)
        finally:
            result["times_s"] = {"spans": dict(clock.spans), "points": dict(clock.points),
                                 "events": list(clock.events)}                 # F-P13S1R-01


def body(args, result: dict, clock: Clock, st: dict, res: dict) -> int:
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
    work = res["work"] = os.path.abspath(args.workdir)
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
        res["snap_dir"] = snap_dir
        if snap is None:
            reasons.append("rclone_config_refused")
            return 2
        res["snap"] = snap
        p = rclone_run(snap, "lsf", f"{remote}:{folder}", timeout=600)
        if p.returncode == 0 and p.stdout.strip():
            reasons.append("probe_folder_not_empty")
            return 2
        if p.returncode != 0 and "directory not found" not in p.stderr:
            reasons.append("probe_folder_unlistable")
            return 2
        st["admitted"] = True                           # absent or empty, seen through this copy
    log("starting the throwaway instance")
    with clock.span("setup"):
        env = start_instance(work, res)
    result["rclone"] = (subprocess.run(["rclone", "version"], capture_output=True, text=True,
                                       env={"PATH": os.environ.get("PATH", "")}).stdout.splitlines() or [""])[0]
    log(f"generating {args.events} events, {args.payload_bytes} payload bytes")
    result["corpus"] = generate(env, args, clock)
    result["corpus"]["object_store_bytes"] = tree_bytes(os.path.join(env["data"], "objects"))

    offer = backup.offer_kit(env["kms"], env["instance"])
    offer.activate(env["ops"], owner=env["ids"]["owner"], typed_code=offer.code, targets=[target])
    res["kit_text"] = offer.kit.dumps()                 # the probe kit: this synthetic instance's only
    retain_kit(work, res["kit_text"])                   # before any copy can exist (F-P13S1R-03)
    res["kit_retained"] = True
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
        res["archive_name"] = b.name
        return b
    writer = backup.Writer(ops=env["ops"], store=env["store"], kms=env["kms"], log_key=env["log_key"],
                           instance=env["instance"], data_dir=env["data"], staging_root=env["staging"],
                           pg_bin=env["pg_bin"], recovery_principal=env["ids"]["services"]["recovery"],
                           rclone_config=res.get("snap"), hook=clock.at)
    log("building and publishing the archive")
    st["published"] = True                              # from here a copy may exist on the target
    archive.build = build
    try:
        with timed_methods(clock, backup.RcloneTarget, ["put", "verify", "move", "names"], "target"), \
                timed_methods(clock, backup.LocalTarget, ["put", "verify", "move", "names"], "target"), \
                clock.span("writer.run"):
            outcomes = writer.run()
    finally:
        archive.build = orig_build
    out = [{"state": o.state, "failure": o.failure} for o in outcomes]
    result["publication"] = {"outcomes": out, "sequence": publication_sequence(clock.events)}
    if [o["state"] for o in out] != ["current"]:
        reasons.append("publication_current")
        return 1
    b = built["b"]
    result["archive"] = {"size_bytes": b.size, "sha256": b.sha256, "cut": b.cut,
                         "manifest_payloads": b.manifest.get("payloads"),
                         "build_seconds": clock.spans.get("archive.build"), "pin_seconds": archive.PIN_SECONDS}

    # As on a new machine: only the kit and the target.
    kit = archive.Kit.parse(res["kit_text"])
    tgt = backup.open_target(backup._check_target(target), rclone_config=res.get("snap"))
    names = tgt.names()
    result["publication"]["names_on_target"] = len(names)
    disc = os.path.join(work, "discover")
    os.mkdir(disc, 0o700)
    log("discovering and validating from the target")
    with timed_methods(clock, type(tgt), ["fetch"], "discover"), clock.span("discover.total"):
        best, seen = backup.discover(tgt, kit, disc, pg_bin=env["pg_bin"])
    result["discovery"] = {"candidates": len(seen), "rejected": [s.rejected for s in seen if s.rejected],
                           "selected_expected": best is not None and best.name == b.name}
    if best is None or best.name != b.name:
        reasons.append("discovery_exactly_one")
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
                                   "live_tables_not_in_archive": sorted(set(tables) - set(manifest_tables)),
                                   "archive_tables_not_live": sorted(set(manifest_tables) - set(tables))}
    pay = report["payloads"]
    population = set(manifest_tables) == set(tables) and bool(tables)       # F-P13S1-04
    checks = {
        "publication_current": True,
        "publication_sequence": result["publication"]["sequence"] == EXPECTED_SEQUENCE,
        "only_the_archive_on_target": names == [b.name],
        "discovery_exactly_one": len(seen) == 1 and not result["discovery"]["rejected"],
        "test_restore_ok": bool(report["ok"]),
        "table_population": population,
        "record_for_record": population and not differ,
        "every_payload_decrypts": pay["undecryptable"] == 0 and pay["mismatched"] == 0
        and pay["referenced"] == result["corpus"]["events"],
        "build_within_pin_bound": (clock.spans.get("archive.build") or 0) <= archive.PIN_SECONDS,
    }
    result["checks"] = checks
    reasons.extend(k for k, v in checks.items() if not v)
    st["success"] = all(checks.values()) and not reasons
    return 0 if st["success"] else 1


SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


def cleanup(args, result: dict, st: dict, res: dict) -> None:
    """Each step attempted on its own; its outcome reported, never assumed (F-P13S1-02). SIGINT,
    SIGTERM and SIGHUP are held until the cleanup ends, then delivered (F-P13S1R-04); the
    configuration copy is removed in a ``finally`` in any case."""
    c = result["cleanup"] = {}
    held = signal.pthread_sigmask(signal.SIG_BLOCK, SIGNALS)

    def attempt(name, f):
        try:
            c[name] = f()
        except BaseException as e:
            c[name] = f"error_{type(e).__name__}"

    try:
        if res.get("committer") is not None:
            attempt("committer_closed", lambda: (res["committer"].close(), True)[1])
        if res.get("cluster") is not None:
            attempt("cluster_stopped", lambda: stop_cluster(res["cluster"]))
        if res.get("snap") is not None:
            target = f"{args.remote.rstrip(':')}:{args.folder}"

            def purge():
                if not (st["success"] and st["admitted"]) or args.keep_remote:
                    return "kept" if st["published"] else "untouched"
                listed = rclone_run(res["snap"], "lsf", target, timeout=600)
                if listed.returncode != 0 or listed.stdout.split() != [res.get("archive_name")]:
                    return "kept_not_only_this_archive"
                rclone_run(res["snap"], "purge", *backup.HARD_DELETE[args.backend], target, timeout=3600)
                after = rclone_run(res["snap"], "lsf", target, timeout=600)
                return "removed" if after.returncode != 0 and "directory not found" in after.stderr \
                    else "purge_failed"
            attempt("remote", purge)
        # The kit stays while an archive may remain: anything published and not confirmed removed
        # (a local target is never removed by the probe).
        archive_may_remain = st["published"] and c.get("remote") != "removed"
        if res.get("kit_retained"):
            c["probe_kit_retained"] = archive_may_remain
        if res.get("work") is not None:
            def remove_work():
                if args.keep_work:
                    return "kept"
                if res.get("cluster") is not None and c.get("cluster_stopped") is not True:
                    return "kept_postgresql_not_confirmed_stopped"
                keep = {"retained"} if res.get("kit_retained") and archive_may_remain else set()
                for n in os.listdir(res["work"]):
                    if n not in keep:
                        pth = os.path.join(res["work"], n)
                        shutil.rmtree(pth, ignore_errors=True) if os.path.isdir(pth) else os.unlink(pth)
                if not keep:
                    os.rmdir(res["work"])
                left = sorted(os.listdir(res["work"])) if os.path.lexists(res["work"]) else []
                return "removed" if not os.path.lexists(res["work"]) else (
                    "removed_except_retained" if left == ["retained"] else "partly_removed")
            attempt("work", remove_work)
    finally:
        try:
            if res.get("snap_dir") is not None:
                def remove_copy():
                    shutil.rmtree(res["snap_dir"], ignore_errors=True)
                    return not os.path.lexists(res["snap_dir"])
                attempt("config_copy_removed", remove_copy)
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, held)    # a held signal is delivered now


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
    def stop(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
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
