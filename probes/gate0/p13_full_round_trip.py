#!/usr/bin/env python3
"""Gate 0 probe P-13: the archive round trip with restore, at the corpus envelope (profile 0.60 §6).

Profile 0.60 §6: load F-ENV-like synthetic data at the §14.2 envelope; archive it to the cloud
target and record the archive's size, build time and upload time; destroy the instance's data
directory, local log and local key store; restore from the cloud target with the kit; repeat
with a surviving local log. Pass: the restored instance matches the cut record for record, with
D-173's exception (every principal's ``credential_hmac`` differs, every other principal field
matches, and the owner and every service principal authenticate with their replacement secrets),
and every payload decrypts; the unproven restore stays closed until acknowledged, then opens
contained; the restore with the local log is proven; total restore time within 4 h (a proposed
instance target); sizes and times recorded.

This is a **library-level** run of increments 6 and 6a (`src/upms/restore.py`,
`src/upms/credentials.py`). The instance is provisioned as ``upms init`` provisions it (the
server key in the key store, each secret in its own file); every restore replaces every
credential (D4 §14.7), and the owner's acknowledgment authenticates with the replacement owner
credential through the restored instance's start-up gate. The probe still gives the prompts'
answers itself, and it states that the surviving log is the live writer's log in place; there is
no daemon, socket or front end in this slice.

Steps (stage 1's corpus, kit, publication and cleanup are reused unchanged from
``p13_stage1_round_trip.py``, which Astra passed):
  1. A throwaway PostgreSQL 16 cluster and instance, inside a new private work directory, with
     its request key derived from its log key as a restored instance derives it (I-13).
  2. F-ENV through the real capture path, as stage 1 does.
  3. The kit; each canonical table digested **at the cut** (the rows a restore must reproduce,
     less the columns restore itself writes, probe reading PR-1); then one archive published to the
     probe folder on the owner's remote.
  4. **After the archive**: logged permission revisions (in the log, not the archive) and two
     captures (in neither: captures are not logged, so every restore of this archive loses them
     by design, core 6.29 §12.7).
  5. **Destruction**: the committer is closed, the instance's database is dropped and its object
     store, staging, key store and credential files are deleted (their secrets are kept in the
     probe's memory only, to show they no longer authenticate). The local log file is kept at its path for
     step 8 alone (probe reading PR-2).
  6. **Discovery** from the target with only the kit, once (its time counts towards both
     restores' totals).
  7. **Restore A, the log lost**: into a fresh database and data directory, with no surviving
     log, and credential places of a new machine. It must be closed (`restore_unproven`, the
     committer refusing it) until acknowledged by the replacement owner credential, then open
     with every scope contained. Record for record at the cut; every payload
     decrypts with the restored keys; the post-archive revisions are absent.
  8. **Restore B, the local log surviving in place**: into another fresh database and data
     directory. It must be proven and open without containment, with no unresolved entry and
     the post-archive revisions replayed with their exact entries. Record for record at the
     cut; every payload decrypts.
  9. Cleanup as in stage 1: the probe folder is purged only after a pass, only if admitted
     empty and holding only this archive; the kit is kept while an archive may remain; the
     work directory goes once PostgreSQL is confirmed stopped; the configuration copy goes in
     a ``finally``; signals are held during cleanup. The restored instances' committers are
     closed first, each attempt reported.

Output: one JSON document on stdout; progress on stderr; no token, configuration content or
path of this machine. Exit status: 0 pass, 1 fail, 2 error.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import signal
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for p in (os.path.join(ROOT, "src"), ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import psycopg  # noqa: E402

import p13_stage1_round_trip as s1  # noqa: E402
from upms import archive, backup, bootstrap, credentials, crypto, recovery_log as rl, restore  # noqa: E402
from upms.capture import capture_direct, parse_payload_ref  # noqa: E402
from upms.committer import Committer, derive_request_key  # noqa: E402
from upms.db import migrate  # noqa: E402
from upms.errors import UpmsError  # noqa: E402
from upms.ids import new_id  # noqa: E402
from upms.logged import LoggedOperations, PermissionRevision  # noqa: E402
from upms.objectstore import ObjectStore  # noqa: E402

GiB = s1.GiB
PROBE = "P-13"
RESTORE_TARGET_S = 4 * 3600                        # profile 0.60 §6: a proposed instance target
# Columns a restore writes on rows it did not create (§14.6 containment, ended sessions): left
# out of the comparison at the cut (probe reading PR-1).
RESTORE_COLUMNS = {("scope", "containment"), ("session", "ended_by_restore"),
                   # D-173: replaced in every row by design; checked separately (credential_check).
                   ("principal", "credential_hmac")}
# Rows a restore updates in place by design: the epochs advance with every barrier (§14.6).
NOT_COMPARED = {"epoch"}
POST_ARCHIVE_REVISIONS = 3
POST_ARCHIVE_CAPTURES = 2
TRUSTED_CALLER = [
    "the probe answers the restore's prompts itself; the owner's acknowledgment authenticates with "
    "the replacement owner credential (D4 §14.7), and there is no daemon, socket or front end",
    "the surviving log is stated to be the live writer's log in place (reading I-45); the probe "
    "kept the file at its path, which is the in-place case, not a copy",
    "resolution calls, if any, use one shared operations object (I-50)",
]


# ------------------------------------------------------------------ the instance

def start_instance(work: str, res: dict) -> dict:
    """Stage 1's instance, with the request key derived from the log key (I-13) and the local log
    in its own file beside the data it protects."""
    os.environ.setdefault("UPMS_PG_TCP", "1")
    os.environ.setdefault("UPMS_PG_BIN", os.path.join(ROOT, ".dev", "env", "bin"))
    import tempfile
    from tests.pgcluster import Cluster
    saved, tempfile.tempdir = tempfile.tempdir, work
    try:
        cl = Cluster()
    finally:
        tempfile.tempdir = saved
    res["cluster"] = cl                                 # registered before it can run (F-P13S1R-02)
    s1.start_cluster(cl)
    cl.create_database("upms")
    super_dsn = cl.conninfo("upms")
    migrate.migrate(super_dsn)
    data = os.path.join(work, "data")
    os.mkdir(data, 0o700)
    os.mkdir(os.path.join(work, "keys"), 0o700)
    kms = crypto.LocalKeyStore(os.path.join(work, "keys", "scope_keys.json"))
    tenant = "p13-" + new_id()[:8]
    log_key = os.urandom(32)
    com = Committer(cl.conninfo("upms", "upms_core"), tenant, kms, derive_request_key(log_key))
    res["committer"] = com
    com.acquire()
    places = credentials.CredentialPlaces(os.path.join(work, "home", "owner"), os.path.join(work, "home", "services"))
    ids = credentials.provision(com, kms, places, quota_bytes=64 * GiB)
    store = ObjectStore(os.path.join(data, "objects"))
    log_path = os.path.join(work, "local.log")
    rlog = rl.RecoveryLog(log_key, rl.FileLogCopy(log_path), None)
    ops = LoggedOperations(com, rlog, {**backup.handlers(tenant), "permission_revision": PermissionRevision()})
    staging = os.path.join(data, "staging")
    os.mkdir(staging, 0o700)
    return {"cluster": cl, "super_dsn": super_dsn, "kms": kms, "tenant": tenant, "log_key": log_key,
            "committer": com, "ids": ids, "store": store, "ops": ops, "data": data, "staging": staging,
            "log_path": log_path, "keys": os.path.join(work, "keys"),
            "instance": "p13-" + new_id()[:8], "pg_bin": cl.bin, "places": places,
            "secrets": {p: credentials.read_credential(places.path(p)) for p in places.places()}}


# ------------------------------------------------------------------ comparison at the cut

def cut_digests(dsn: str, tables: list[str], cut: int) -> dict[str, list]:
    """Per table: count and the MD5 of the sorted MD5s of each row at or before the cut, over every
    column except those a restore writes on rows it did not create (PR-1)."""
    out = {}
    with psycopg.connect(dsn, autocommit=True) as c:
        for t in tables:
            cols = [r[0] for r in c.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_schema = 'canonical'"
                " AND table_name = %s ORDER BY ordinal_position", (t,))
                if (t, r[0]) not in RESTORE_COLUMNS]
            where = " WHERE commit_position <= %s" if "commit_position" in cols else ""
            sel = ", ".join(f'"{x}"' for x in cols)
            n, d = c.execute(f"SELECT count(*), md5(coalesce(string_agg(h, '' ORDER BY h), '')) FROM"
                             f' (SELECT md5(row({sel})::text) h FROM canonical."{t}"{where}) s',
                             (cut,) if where else ()).fetchone()
            out[t] = [n, d]
    return out


def principal_hashes(dsn: str, tenant: str) -> dict[str, bytes]:
    with psycopg.connect(dsn, autocommit=True) as c:
        return {r[0]: bytes(r[1]) for r in c.execute(
            "SELECT principal_id, credential_hmac FROM canonical.principal WHERE tenant_id = %s", (tenant,))}


def credential_check(core_dsn: str, data_dir: str, places, restore_id: str, tenant: str, ids: dict,
                     old_hashes: dict, old_secrets: dict) -> dict:
    """Profile 0.60's P-13 exception (D-173): every principal's hash differs from the archive's;
    the owner and every service authenticate with their replacement secrets as their principals;
    the earlier secrets are refused; the restore record names every principal."""
    auth = credentials.Authenticator(core_dsn, crypto.LocalKeyStore(restore.Places(data_dir).keys))
    auth.start(places)
    new = principal_hashes(core_dsn, tenant)
    expected = {"owner": ids["owner"], **ids["services"]}
    authenticated = refused = 0
    for p in places.places():
        try:
            if auth.authenticate(credentials.read_credential(places.path(p))) == expected[p]:
                authenticated += 1
        except UpmsError:
            pass
        try:
            auth.authenticate(old_secrets[p])
        except UpmsError as e:
            refused += e.code == "unauthenticated"
    with psycopg.connect(core_dsn, autocommit=True) as c:
        rec = c.execute("SELECT credentials_replaced FROM canonical.restore_record WHERE restore_id = %s",
                        (restore_id,)).fetchone()
    named = rec is not None and rec[0] is not None and sorted(rec[0]["principals"]) == sorted(expected.values())
    return {"principals": len(new), "hash_differs_in_every_row": set(new) == set(old_hashes)
            and all(new[k] != old_hashes[k] for k in new),
            "authenticated_with_replacement": authenticated, "earlier_refused": refused,
            "record_names_every_principal": named}


def credentials_ok(c: dict) -> bool:
    n = 1 + len(bootstrap.SERVICES)
    return c["principals"] == n and c["hash_differs_in_every_row"] and c["authenticated_with_replacement"] == n \
        and c["earlier_refused"] == n and c["record_names_every_principal"]


def compared_tables(dsn: str) -> list[str]:
    return [t for t in s1.canonical_tables(dsn) if t not in NOT_COMPARED]


def payloads_decrypt(core_dsn: str, data_dir: str, committer: Committer, tenant: str) -> dict:
    """Every event payload of the restored instance, read from its store and opened with its keys."""
    store = ObjectStore(restore.Places(data_dir).objects)
    bad = n = 0
    try:
        with psycopg.connect(core_dsn, autocommit=True) as c:
            rows = c.execute(
                "SELECT e.payload_ref, k.key_id, k.key_version, k.wrapped_key, k.scope_key_ref"
                " FROM canonical.event e JOIN canonical.key_inventory k ON k.key_kind = 'unit_data'"
                "  AND k.state = 'live' AND k.subject_ref = split_part(e.payload_ref, ':', 1)"
                " WHERE e.tenant_id = %s AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
                "  WHERE t.tenant_id = e.tenant_id AND t.logical_or_revision_id = e.revision_id)",
                (tenant,)).fetchall()
        for ref, key_id, ver, wrapped, sref in rows:
            n += 1
            unit, digest, _ = parse_payload_ref(ref)
            try:
                key = committer.unwrap(key_id, ver, unit, bytes(wrapped), sref)
                crypto.open_sealed(key, tenant, unit, "payload", store.get(unit, digest))
            except Exception:
                bad += 1
    finally:
        store.close()
    return {"checked": n, "undecryptable": bad}


def present(dsn: str, revision_ids: list[str]) -> int:
    with psycopg.connect(dsn, autocommit=True) as c:
        return c.execute("SELECT count(*) FROM canonical.record WHERE revision_id = ANY(%s)",
                         (revision_ids,)).fetchone()[0]


def revisions(dsn: str, scope: str) -> dict[int, list]:
    with psycopg.connect(dsn, autocommit=True) as c:
        return {r[0]: r[1] for r in c.execute("SELECT revision_no, entries FROM canonical.permission_revision"
                                              " WHERE scope_id = %s", (scope,))}


# ------------------------------------------------------------------ the run

def run(args, result: dict, clock: s1.Clock) -> int:
    st = {"admitted": False, "published": False, "success": False}
    res: dict = {"restored_committers": []}
    try:
        return body(args, result, clock, st, res)
    finally:
        try:
            try:                                       # the restored instances' committers first
                closed = []
                for name, c in res["restored_committers"]:
                    try:
                        c.close()
                        closed.append([name, True])
                    except BaseException as e:
                        closed.append([name, f"error_{type(e).__name__}"])
                result["cleanup_restored"] = closed
            finally:
                s1.cleanup(args, result, st, res)       # stage 1's reviewed cleanup, unchanged
        finally:
            result["times_s"] = {"spans": dict(clock.spans), "points": dict(clock.points),
                                 "events": list(clock.events)}


def admit(args, result: dict, st: dict, res: dict):
    """Stage 1's admission: disk, work directory, target, one configuration copy, the empty folder."""
    reasons = result.setdefault("reasons", [])
    config = None
    if args.local_target is None:
        config = args.config or subprocess.run(["rclone", "config", "file"], capture_output=True, text=True,
                                               env={"PATH": os.environ.get("PATH", "")}).stdout.strip().splitlines()[-1]
    if os.path.lexists(args.workdir):
        raise SystemExit("--workdir must not exist; the probe creates it")
    # The source instance, the archive's staging and download, two restored instances (PR-3).
    need = 5 * args.payload_bytes + 20 * GiB
    free = shutil.disk_usage(os.path.dirname(os.path.abspath(args.workdir))).free
    result["disk"] = {"free_bytes": free, "needed_bytes": need}
    if free < need:
        reasons.append("not_enough_disk")
        return None
    os.mkdir(args.workdir, 0o700)
    res["work"] = os.path.abspath(args.workdir)
    if args.local_target is not None:
        target = {"target_id": new_id(), "class": "local", "policy": "single",
                  "locator": {"path": os.path.abspath(args.local_target)}}
        result["target"] = {"class": "local"}
        return target
    remote, folder = args.remote.rstrip(":"), args.folder
    target = {"target_id": new_id(), "class": "remote", "policy": "single",
              "locator": {"remote": remote, "path": folder, "backend": args.backend}}
    result["target"] = {"class": "remote", "remote": remote + ":", "backend": args.backend,
                        "folder": folder if args.backend != "local" else "(local path)"}
    snap, snap_dir = backup._snapshot_config(config, "p13-probe")
    res["snap_dir"] = snap_dir
    if snap is None:
        reasons.append("rclone_config_refused")
        return None
    res["snap"] = snap
    p = s1.rclone_run(snap, "lsf", f"{remote}:{folder}", timeout=600)
    if p.returncode == 0 and p.stdout.strip():
        reasons.append("probe_folder_not_empty")
        return None
    if p.returncode != 0 and "directory not found" not in p.stderr:
        reasons.append("probe_folder_unlistable")
        return None
    st["admitted"] = True
    return target


def body(args, result: dict, clock: s1.Clock, st: dict, res: dict) -> int:
    reasons = result.setdefault("reasons", [])
    result["trusted_caller"] = TRUSTED_CALLER
    target = admit(args, result, st, res)
    if target is None:
        return 2
    work = res["work"]
    s1.log("starting the throwaway instance")
    with clock.span("setup"):
        env = start_instance(work, res)
    result["rclone"] = (subprocess.run(["rclone", "version"], capture_output=True, text=True,
                                       env={"PATH": os.environ.get("PATH", "")}).stdout.splitlines() or [""])[0]
    s1.log(f"generating {args.events} events, {args.payload_bytes} payload bytes")
    result["corpus"] = s1.generate(env, args, clock)
    result["corpus"]["object_store_bytes"] = s1.tree_bytes(os.path.join(env["data"], "objects"))
    ids, scope = env["ids"], env["ids"]["scope"]

    offer = backup.offer_kit(env["kms"], env["instance"])
    offer.activate(env["ops"], owner=ids["owner"], typed_code=offer.code, targets=[target])
    res["kit_text"] = offer.kit.dumps()
    s1.retain_kit(work, res["kit_text"])               # before any copy can exist (F-P13S1R-03)
    res["kit_retained"] = True
    tables = compared_tables(env["super_dsn"])
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        cut_now = c.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                            (env["tenant"],)).fetchone()[0]
    with clock.span("digest.live"):
        live = cut_digests(env["super_dsn"], tables, cut_now)
    live_hashes = principal_hashes(env["super_dsn"], env["tenant"])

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
                           pg_bin=env["pg_bin"], recovery_principal=ids["services"]["recovery"],
                           rclone_config=res.get("snap"), hook=clock.at)
    s1.log("building and publishing the archive")
    st["published"] = True
    archive.build = build
    try:
        with s1.timed_methods(clock, backup.RcloneTarget, ["put", "verify", "move", "names"], "target"), \
                s1.timed_methods(clock, backup.LocalTarget, ["put", "verify", "move", "names"], "target"), \
                clock.span("writer.run"):
            outcomes = writer.run()
    finally:
        archive.build = orig_build
    out = [{"state": o.state, "failure": o.failure} for o in outcomes]
    result["publication"] = {"outcomes": out, "sequence": s1.publication_sequence(clock.events)}
    if [o["state"] for o in out] != ["current"]:
        reasons.append("publication_current")
        return 1
    b = built["b"]
    result["archive"] = {"size_bytes": b.size, "sha256": b.sha256, "cut": b.cut,
                         "manifest_payloads": b.manifest.get("payloads"),
                         "build_seconds": clock.spans.get("archive.build")}
    cut_ok = b.cut == cut_now                          # nothing committed between the digest and the cut

    # Step 4: after the archive.
    after = {}
    for k in range(POST_ARCHIVE_REVISIONS):
        cur = max(revisions(env["super_dsn"], scope))
        entries = [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": ["r---", "----", "rw--"][k % 3]}]
        r = env["ops"].run(principal=ids["owner"], request_id=new_id(), operation="permission_revision",
                           args={"scope_id": scope, "expected_revision": cur, "entries": entries})
        if r.outcome != "committed":
            raise RuntimeError("post-archive revision not committed")
        after[r.result["revision_no"]] = sorted(entries, key=lambda e: e["who"])
    lost = []
    for k in range(POST_ARCHIVE_CAPTURES):
        r = capture_direct(env["committer"], env["store"], principal=ids["owner"], request_id=new_id(), scope=scope,
                           text=f"Post-archive probe capture {k}.".encode())
        lost.append(r.result["revision_id"])
    result["after_archive"] = {"permission_revisions": sorted(after), "captures": len(lost)}

    # Step 5: destruction of the instance; the local log stays in place for restore B.
    s1.log("destroying the instance")
    env["committer"].close()
    env["store"].close()
    with psycopg.connect(env["cluster"].conninfo("postgres"), autocommit=True) as c:
        c.execute('DROP DATABASE "upms" WITH (FORCE)')
    for d in (os.path.join(env["data"], "objects"), env["staging"], env["keys"], os.path.join(work, "home")):
        shutil.rmtree(d)
    with psycopg.connect(env["cluster"].conninfo("postgres"), autocommit=True) as c:
        db_gone = c.execute("SELECT count(*) FROM pg_database WHERE datname = 'upms'").fetchone()[0] == 0
    destroyed = {"database": db_gone,
                 "object_store": not os.path.lexists(os.path.join(env["data"], "objects")),
                 "key_store": not os.path.lexists(env["keys"]),
                 "credential_files": not os.path.lexists(os.path.join(work, "home")),
                 "local_log_kept_in_place": os.path.isfile(env["log_path"])}
    result["destroyed"] = destroyed

    # Step 6: discovery, as on a new machine: only the kit and the target.
    kit = archive.Kit.parse(res["kit_text"])
    tgt = backup.open_target(backup._check_target(target), rclone_config=res.get("snap"))
    names = tgt.names()
    disc = os.path.join(work, "discover")
    os.mkdir(disc, 0o700)
    s1.log("discovering and validating from the target")
    with s1.timed_methods(clock, type(tgt), ["fetch"], "discover"), clock.span("discover.total"):
        best, seen = backup.discover(tgt, kit, disc, pg_bin=env["pg_bin"])
    result["discovery"] = {"candidates": len(seen), "rejected": [s.rejected for s in seen if s.rejected],
                           "selected_expected": best is not None and best.name == b.name}
    if best is None or best.name != b.name:
        reasons.append("discovery_exactly_one")
        return 1
    v = best.validated
    cl, tenant = env["cluster"], env["tenant"]

    def fresh(name):
        cl.create_database(name)
        return cl.conninfo(name), cl.conninfo(name, "upms_core"), os.path.join(work, f"instance-{name}")

    def machine(name):
        """The credential places of the new machine a restore runs on."""
        d = os.path.join(work, f"machine-{name}")
        return credentials.CredentialPlaces(os.path.join(d, "owner"), os.path.join(d, "services"))

    # Step 7: restore A, the log lost.
    s1.log("restore A: the archive alone")
    admin_a, core_a, data_a = fresh("restore_a")
    places_a = machine("a")
    shown = {}
    with clock.span("restore_a.begin"):
        a1 = restore.begin(v, admin_conninfo=admin_a, core_conninfo=core_a, data_dir=data_a, pg_bin=env["pg_bin"],
                           confirm=lambda info: shown.setdefault("archive", sorted(info)) is not None,
                           credentials=places_a, hook=clock.at)
    closed = {"state": a1["state"], "log_source": a1.get("log_source")}
    try:
        Committer(core_a, tenant, crypto.LocalKeyStore(restore.Places(data_a).keys), os.urandom(32)).acquire()
        closed["committer_refused"] = None
    except UpmsError as e:
        closed["committer_refused"] = e.code
    with clock.span("restore_a.acknowledge"):
        gate_a = credentials.Authenticator(core_a, crypto.LocalKeyStore(restore.Places(data_a).keys))
        gate_a.start(places_a)
        a2 = restore.acknowledge_unproven(a1["restore_id"], core_conninfo=core_a, data_dir=data_a,
                                          confirm_warning=lambda w: shown.setdefault("warning", "may return" in w),
                                          auth=gate_a, owner_credential=credentials.read_credential(
                                              places_a.path("owner")), hook=clock.at)
    ca, _, _, ops_a = restore.instance(core_a, data_a, tenant)
    res["restored_committers"].append(["restore_a", ca])
    with psycopg.connect(core_a, autocommit=True) as c:
        scopes = c.execute("SELECT count(*), count(*) FILTER (WHERE containment = %s) FROM canonical.scope"
                           " WHERE tenant_id = %s", (a1["restore_id"], tenant)).fetchone()
        status_a = restore.status(c, tenant, ops_a)
    with clock.span("restore_a.compare"):
        rows_a = cut_digests(core_a, tables, b.cut)
        cred_a = credential_check(core_a, data_a, places_a, a1["restore_id"], tenant, ids, live_hashes, env["secrets"])
    with clock.span("restore_a.payloads"):
        pay_a = payloads_decrypt(core_a, data_a, ca, tenant)
    rev_a = revisions(core_a, scope)
    result["restore_a"] = {
        "closed_before_acknowledgment": closed, "opened": a2["state"], "proof": a2["proof"],
        "warning_shown": shown.get("warning") is True, "scopes": {"total": scopes[0], "contained": scopes[1]},
        "unresolved_entries": a2["unresolved_entries"], "restore_lines": len(status_a["restore_lines"]),
        "differing_tables": [t for t in tables if rows_a[t] != live[t]],
        "credentials": cred_a,
        "payloads": pay_a, "post_archive_revisions_present": sorted(set(after) & set(rev_a)),
        "post_archive_captures_present": present(core_a, lost)}

    # Step 8: restore B, the local log surviving in place.
    s1.log("restore B: the archive and the surviving local log")
    admin_b, core_b, data_b = fresh("restore_b")
    places_b = machine("b")
    with clock.span("restore_b.begin"):
        b1 = restore.begin(v, admin_conninfo=admin_b, core_conninfo=core_b, data_dir=data_b, pg_bin=env["pg_bin"],
                           confirm=lambda info: True, credentials=places_b, surviving_log=env["log_path"],
                           surviving_log_in_place=True, hook=clock.at)
    cb, _, _, ops_b = restore.instance(core_b, data_b, tenant)
    res["restored_committers"].append(["restore_b", cb])
    with psycopg.connect(core_b, autocommit=True) as c:
        contained_b = c.execute("SELECT count(*) FROM canonical.scope WHERE tenant_id = %s"
                                " AND containment IS NOT NULL", (tenant,)).fetchone()[0]
    with clock.span("restore_b.compare"):
        rows_b = cut_digests(core_b, tables, b.cut)
        cred_b = credential_check(core_b, data_b, places_b, b1["restore_id"], tenant, ids, live_hashes, env["secrets"])
    with clock.span("restore_b.payloads"):
        pay_b = payloads_decrypt(core_b, data_b, cb, tenant)
    rev_b = revisions(core_b, scope)
    replayed = {n: sorted(rev_b.get(n) or [], key=lambda e: e["who"]) == entries for n, entries in after.items()}
    result["restore_b"] = {
        "state": b1["state"], "proof": b1.get("proof"), "contained_scopes": contained_b,
        "unresolved_entries": b1.get("unresolved_entries"), "differing_tables": [t for t in tables if rows_b[t] != live[t]],
        "credentials": cred_b,
        "payloads": pay_b, "post_archive_revisions_replayed": replayed,
        "post_archive_captures_present": present(core_b, lost)}

    spans = clock.spans
    total_a = spans.get("discover.total", 0) + spans.get("restore_a.begin", 0) + spans.get("restore_a.acknowledge", 0)
    total_b = spans.get("discover.total", 0) + spans.get("restore_b.begin", 0)
    result["restore_time_s"] = {"restore_a": round(total_a, 3), "restore_b": round(total_b, 3),
                                "target_s": RESTORE_TARGET_S, "counts": "discovery and validation once, plus each restore"}
    events = result["corpus"]["events"]
    ra, rb = result["restore_a"], result["restore_b"]
    checks = {
        "publication_current": True,
        "publication_sequence": result["publication"]["sequence"] == s1.EXPECTED_SEQUENCE,
        "only_the_archive_on_target": names == [b.name],
        "digest_at_the_cut": cut_ok,
        "post_archive_operations": len(after) == POST_ARCHIVE_REVISIONS and len(lost) == POST_ARCHIVE_CAPTURES,
        "destroyed": destroyed["database"] and destroyed["object_store"] and destroyed["key_store"]
        and destroyed["credential_files"] and destroyed["local_log_kept_in_place"],
        "discovery_exactly_one": len(seen) == 1 and not result["discovery"]["rejected"],
        "a_closed_until_acknowledged": closed["state"] == "restore_unproven"
        and closed["committer_refused"] == "restore_unproven" and ra["warning_shown"],
        "a_opens_contained": ra["opened"] == "open" and ra["proof"] == "unproven_acknowledged"
        and ra["scopes"]["total"] > 0 and ra["scopes"]["contained"] == ra["scopes"]["total"]
        and ra["restore_lines"] == 1,
        "a_record_for_record": bool(tables) and not ra["differing_tables"],
        "a_credentials_replaced": credentials_ok(ra["credentials"]),
        "a_every_payload_decrypts": ra["payloads"]["undecryptable"] == 0 and ra["payloads"]["checked"] == events,
        "a_post_archive_revisions_absent": ra["post_archive_revisions_present"] == [],
        "b_proven": rb["state"] == "open" and rb["proof"] == "proven" and rb["contained_scopes"] == 0
        and rb["unresolved_entries"] == [],
        "b_record_for_record": bool(tables) and not rb["differing_tables"],
        "b_credentials_replaced": credentials_ok(rb["credentials"]),
        "b_every_payload_decrypts": rb["payloads"]["undecryptable"] == 0 and rb["payloads"]["checked"] == events,
        "b_post_archive_revisions_replayed": bool(replayed) and all(replayed.values()),
        # Captures are not logged: every restore of this archive loses them (core 6.29 §12.7).
        "post_archive_captures_lost_as_specified": ra["post_archive_captures_present"] == 0
        and rb["post_archive_captures_present"] == 0,
        "restore_time_within_target": total_a <= RESTORE_TARGET_S and total_b <= RESTORE_TARGET_S,
    }
    result["checks"] = checks
    reasons.extend(k for k, v in checks.items() if not v)
    st["success"] = all(checks.values()) and not reasons
    return 0 if st["success"] else 1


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
    clock = s1.Clock()
    result: dict = {"probe": PROBE, "profile": "0.60", "level": "library (increments 6 and 6a)",
                    "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "parameters": {"events": args.events, "payload_bytes": args.payload_bytes,
                                   "tagged": args.tagged, "seed": args.seed}}
    try:
        code = run(args, result, clock)
    except BaseException as e:
        result.setdefault("reasons", []).append(f"error_{type(e).__name__}")
        if hasattr(e, "code") and isinstance(getattr(e, "code"), str):
            result["error_code"] = e.code
        s1.log(f"stopped: {type(e).__name__}")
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
