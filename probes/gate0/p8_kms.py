#!/usr/bin/env python3
"""Gate 0 probe P-8: the KMS (profile 0.60 §6), on the bound key store of archive mode.

Profile 0.60 §6, P-8: "Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable;
completeness of the key inventory." Procedure: run the bound KMS (the local key store in archive
mode); search the archives too; exercise the D4 key-inventory operations; then search every store,
mirror, backup and cache for each test unit's wrapped-key identifier and ciphertext header, and
compare with the inventory. Pass: unwrap denied when the KMS is down, with barriers still enforced;
every copy found is in the inventory, and none is missing from the search.

This is a **library-level** run of increment 7 (`src/upms/keys.py`) over the earlier increments.
The KMS is `crypto.LocalKeyStore`, profile option (c), which is **not a qualifying KMS**: per-unit
erasure is not claimed (profile §3.6; reading I-11). Archives go to the two target classes profile
§3.5 binds: a ``local`` target and a ``remote`` one reached through rclone. The remote stands in for
Google Drive with rclone's ``local`` backend, in a configuration file the probe writes in its work
directory: the rclone code path and the provider-held state of a replaced remote copy are exercised,
the provider itself is not. Nothing leaves the machine and no credential is read.

Steps:
  1. A throwaway PostgreSQL 16 cluster and instance in a new private work directory, provisioned as
     ``upms init`` provisions it; archives enabled on a single-copy local target and a single-copy
     remote target. The probe records **every wrap the KMS performs** (its scope-key version and
     output), independently of the inventory, and observes each unit's committed wrapped form after
     every step that can change it; a recorded form never observed committed is an aborted one.
  2. **Test units:** ``--events`` captures through the real capture path.
  3. **Wrap and unwrap:** every unit's data key unwraps through the KMS (a fresh cache) and opens
     its payload.
  4. **A1** on both targets, cut while version 1 is live.
  5. **Rotate** to version 2: every key version rewrapped; every payload still opens; ``--after``
     further captures wrap under version 2.
  6. **Destruction deferred while any copy may exist:** version 1 is deferred by both A1 copies;
     **A2** replaces them, the local copy leaving and the remote one ``provider_held``; version 1 is
     still deferred, by the remote copy alone (no exit from ``provider_held`` is built: F-I7-02).
  7. **An aborted rotation:** a rotation stopped after rewriting every row, before its commit, so
     each unit's aborted form reaches PostgreSQL's files; nothing changes but an abandoned
     candidate, which the KMS no longer holds; every payload opens.
  8. **Destroy:** two rotations with no archive between them leave a version cut into no archive;
     its destruction commits while the KMS removal fails, ``complete_destructions`` removes it, a
     form wrapped under it no longer unwraps, and every payload opens. **A3**, cut after, restores
     in a test restore with no scope key missing.
  9. **KMS down:** with a fresh cache, every unwrap is refused ``payload_unavailable{kms}``; a key
     cached before the outage is dropped by a barrier on its unit and then refused; a release
     barrier still advances its epoch and fences an older right, whose send is then refused; a
     rotation is refused and changes nothing. Reads resume after.
 10. A last rotation leaves a retired version that two current archive copies hold.
 11. **Inventory completeness:** two units are unwrapped into a key cache whose clock then passes
     one copy's expiry, so the cache holds an expired copy and a fresh one. For every test unit the
     probe searches the live database (every table of every UPMS schema, as text), PostgreSQL's
     files (classed by validated name: relation files, write-ahead-log segments, and every other
     file by its own path, which explains no copy; F-I7R-03), every other file
     of the instance (object store, staging, key store, recovery log, credential files, the rclone
     configuration), every archive file on both targets decrypted with the kit (its database parts
     as text, its other parts as bytes), and the key cache (its entries, read directly), for the
     unit's ``key_id``, **every form the probe recorded** for it, each form's ciphertext header
     (format byte and nonce) and its body after the format byte (what a write-ahead-log update
     record keeps of it). A checkpoint first writes every page PostgreSQL holds in memory to its
     files. It then compares, copy by copy and in both directions, with ``keys.inventory_copies``
     (``compare``). The archives expected to hold a unit's key version come from the probe's own
     record of what it wrote after the unit's capture (a local copy until its file is gone, a remote
     one always, since the provider may keep a replaced copy the stand-in no longer shows); each
     must be listed exactly once before any is classed accessible or inaccessible (F-I7R-02).
 12. Cleanup: the cluster stopped, then the work directory removed.

Output: one JSON document on stdout; progress on stderr; no key material, secret or path of this
machine. Exit status: 0 pass, 1 fail, 2 error.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for p in (os.path.join(ROOT, "src"), ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import psycopg  # noqa: E402

import p13_stage1_round_trip as s1  # noqa: E402
from upms import archive, backup, credentials, crypto, keys, recovery_log as rl, release  # noqa: E402
from upms.capture import capture_direct, parse_payload_ref  # noqa: E402
from upms.committer import Committer, derive_request_key  # noqa: E402
from upms.db import migrate  # noqa: E402
from upms.errors import UpmsError  # noqa: E402
from upms.ids import new_id  # noqa: E402
from upms.logged import LoggedOperations  # noqa: E402
from upms.objectstore import ObjectStore  # noqa: E402

PROBE = "P-8"
MARKER = "p8-unit"
HEADER_BYTES = 1 + crypto.NONCE_BYTES          # a wrapped form's format byte and nonce
SCHEMAS = ("canonical", "upms_meta", "serving", "upms_migration")
REMOTE = "p8remote"


# What a run of this probe does not establish, saved with every result (F-I7S-02, F-I7S-03).
LIMITS = {
    "remote_target": "rclone's local backend in the work directory, a stand-in for Google Drive: nothing leaves"
                     " the machine, and no provider's retention, trash or versions are exercised",
    "provider_held": "replaced remote copies are listed but cannot be searched (the provider may keep them);"
                     " none_missing_from_the_search excludes them, counted in listed_but_inaccessible, so it is"
                     " not an unqualified profile 0.60 section 6 completeness verdict",
    "search_method": "exact substring search for each recorded form's bytes, header and body after the format"
                     " byte, and the unit's key_id; not a write-ahead-log or page decoder",
    "snapshot": "a checkpoint precedes the search; PostgreSQL's files are not a frozen physical snapshot, and"
                " representations overwritten before the search are not shown to have existed",
    "file_classes": "PostgreSQL files are classed by pathname syntax only (relation file, log segment), not by"
                    " catalog membership, page structure or log provenance; files so named in the fresh"
                    " cluster are assumed to be PostgreSQL's",
    "concurrency": "races between a rotation's activation, its abandonment and complete_destructions are argued"
                   " from source, not executed",
    "staging": "the run exercises the writer's ordinary staging lifecycle, not crashed, relocated or"
               " uninspectable staging (tested in tests/test_keys.py, not here)",
    "destruction": "F-I7-02: no exit from provider_held is implemented, so a version represented in a remote"
                   " archive stays deferred; only a version cut into no archive is destroyed here",
}


def log(msg: str) -> None:
    s1.log(msg)


# ------------------------------------------------------------------ the instance

def start_instance(work: str, res: dict) -> dict:
    os.environ.setdefault("UPMS_PG_TCP", "1")
    os.environ.setdefault("UPMS_PG_BIN", os.path.join(ROOT, ".dev", "env", "bin"))
    from tests.pgcluster import Cluster
    saved, tempfile.tempdir = tempfile.tempdir, work
    try:
        cl = Cluster()
    finally:
        tempfile.tempdir = saved
    res["cluster"] = cl
    s1.start_cluster(cl)
    cl.create_database("upms")
    super_dsn = cl.conninfo("upms")
    migrate.migrate(super_dsn)
    inst = os.path.join(work, "instance")
    data = os.path.join(inst, "data")
    os.makedirs(data, 0o700)
    os.mkdir(os.path.join(inst, "keys"), 0o700)
    kms = crypto.LocalKeyStore(os.path.join(inst, "keys", "scope_keys.json"))
    wraps: list[tuple[bytes, str, bytes]] = []
    real_wrap = kms.wrap

    def recording_wrap(ref, key, context):          # step 1: every wrap, as the KMS performs it
        out = real_wrap(ref, key, context)
        wraps.append((context, ref, out))
        return out

    kms.wrap = recording_wrap
    tenant = "p8-" + new_id()[:8]
    log_key = os.urandom(32)
    com = Committer(cl.conninfo("upms", "upms_core"), tenant, kms, derive_request_key(log_key))
    res["committer"] = com
    com.acquire()
    places = credentials.CredentialPlaces(os.path.join(inst, "home", "owner"), os.path.join(inst, "home", "services"))
    ids = credentials.provision(com, kms, places, quota_bytes=1 << 30)
    store = ObjectStore(os.path.join(data, "objects"))
    res["store"] = store
    rlog = rl.RecoveryLog(log_key, rl.FileLogCopy(os.path.join(inst, "local.log")), None)
    ops = LoggedOperations(com, rlog, backup.handlers(tenant))
    staging = os.path.join(data, "staging")
    os.mkdir(staging, 0o700)
    local_dir = os.path.join(inst, "target-local")
    remote_dir = os.path.join(inst, "target-remote")
    for d in (local_dir, remote_dir):
        os.mkdir(d, 0o700)
    rclone_conf = os.path.join(inst, "rclone.conf")      # the stand-in remote: no credential
    fd = os.open(rclone_conf, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.write(fd, f"[{REMOTE}]\ntype = local\n".encode())
    os.close(fd)
    targets = [{"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": local_dir}},
               {"target_id": new_id(), "class": "remote", "policy": "single",
                "locator": {"remote": REMOTE, "path": remote_dir, "backend": "local", "can_move": True}}]
    instance = "p8-" + new_id()[:8]
    offer = backup.offer_kit(kms, instance)
    offer.activate(ops, owner=ids["owner"], typed_code=offer.code, targets=targets)
    return {"cluster": cl, "super_dsn": super_dsn, "kms": kms, "tenant": tenant, "log_key": log_key,
            "committer": com, "ids": ids, "store": store, "ops": ops, "data": data, "staging": staging,
            "instance_dir": inst, "kit": offer.kit, "instance": instance, "pg_bin": cl.bin,
            "scope": ids["scope"], "rclone_conf": rclone_conf, "wraps": wraps, "observed": {},
            "captured": [], "written": [],
            "targets": {targets[0]["target_id"]: ("local", local_dir), targets[1]["target_id"]: ("remote", remote_dir)},
            "local_target": targets[0]["target_id"], "remote_target": targets[1]["target_id"]}


def writer(env: dict) -> backup.Writer:
    return backup.Writer(ops=env["ops"], store=env["store"], kms=env["kms"], log_key=env["log_key"],
                         instance=env["instance"], data_dir=env["data"], staging_root=env["staging"],
                         pg_bin=env["pg_bin"], recovery_principal=env["ids"]["services"]["recovery"],
                         rclone_config=env["rclone_conf"])


def archive_once(env: dict) -> dict[str, str]:
    """One writer run to both targets; returns each target's archive name."""
    out = writer(env).run()
    if sorted(o.state for o in out) != ["current", "current"]:
        raise RuntimeError("archive not current on both targets")
    # The probe's own record of what it wrote, and which units each archive's cut includes: the
    # expected holders come from this record, never from the inventory (F-I7R-02).
    units = frozenset(env["captured"])
    env["written"] += [{"target_id": o.target_id, "name": o.name, "units": units} for o in out]
    return {o.target_id: o.name for o in out}


def capture(env: dict, n: int, label: str) -> list[str]:
    revs = []
    for i in range(n):
        r = capture_direct(env["committer"], env["store"], principal=env["ids"]["owner"], request_id=new_id(),
                           scope=env["scope"], text=f"{MARKER} {label} {i} {new_id()}".encode())
        if r.outcome != "committed":
            raise RuntimeError("capture refused")
        revs.append(r.result["revision_id"])
        env["captured"].append(r.result["revision_id"])
    observe(env, revs)
    return revs


def q(env: dict, sql: str, params=()):
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        return c.execute(sql, params).fetchall()


def unit_keys(env: dict, revs: list[str]) -> dict[str, tuple]:
    """unit -> (key_id, key_version, wrapped form, scope_key_ref, payload_ref)."""
    out = {}
    for rev in revs:
        key_id, ver, wrapped, sref = q(env, "SELECT key_id, key_version, wrapped_key, scope_key_ref"
                                       " FROM canonical.key_inventory WHERE subject_ref = %s AND key_kind = 'unit_data'",
                                       (rev,))[0]
        ref = q(env, "SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (rev,))[0][0]
        out[rev] = (key_id, ver, bytes(wrapped), sref, ref)
    return out


def observe(env: dict, revs: list[str]) -> None:
    """Record each unit's committed wrapped form now (step 1)."""
    for rev, k in unit_keys(env, revs).items():
        env["observed"].setdefault(rev, set()).add(k[2])


def recorded_forms(env: dict, rev: str) -> dict[str, dict]:
    """Every form the KMS wrapped for one unit's key version: ``w<n>`` -> its wrapper, bytes and
    whether it was observed committed."""
    key_id, ver = q(env, "SELECT key_id, key_version FROM canonical.key_inventory WHERE subject_ref = %s"
                    " AND key_kind = 'unit_data'", (rev,))[0]
    context = crypto.wrap_context(env["tenant"], key_id, ver, rev)
    seen = env["observed"].get(rev, set())
    return {f"w{i}": {"wrapper": ref, "bytes": out, "committed": out in seen}
            for i, (ctx, ref, out) in enumerate(env["wraps"]) if ctx == context}


def open_all(env: dict, revs: list[str]) -> dict:
    """Every unit's key unwrapped through the KMS (a fresh cache) and its payload opened."""
    com, ok, bad = env["committer"], 0, 0
    for rev, (key_id, ver, wrapped, sref, ref) in unit_keys(env, revs).items():
        com.key_cache = crypto.KeyCache()
        try:
            key = com.unwrap(key_id, ver, rev, wrapped, sref)
            unit, digest, _ = parse_payload_ref(ref)
            data = crypto.open_sealed(key, env["tenant"], unit, "payload", env["store"].get(unit, digest))
            ok += MARKER.encode() in data
            bad += MARKER.encode() not in data
        except Exception:
            bad += 1
    return {"checked": len(revs), "opened": ok, "failed": bad}


def versions(env: dict) -> list[dict]:
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        return keys.versions(c, env["tenant"], env["scope"])


def rotate(env: dict, revs: list[str], **kw) -> dict:
    r = keys.rotate_scope_key(env["committer"], env["scope"], **kw)
    observe(env, revs)
    return r


def copy_states(env: dict, backup_ids: list[str]) -> list[tuple]:
    if not backup_ids:
        return []
    return [("remote" if r[0] == env["remote_target"] else "local", r[1]) for r in q(
        env, "SELECT target, state FROM canonical.backup_inventory WHERE backup_id = ANY(%s) ORDER BY target",
        (backup_ids,))]


# ------------------------------------------------------------------ steps 6 to 9

def aborted_rotation(env: dict, revs: list[str]) -> dict:
    """Step 7: a rotation stopped after rewriting every row, before its commit."""
    before = (q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (env["scope"],)),
              q(env, "SELECT key_id, wrapped_key, scope_key_ref, copies::text FROM canonical.key_inventory ORDER BY key_id"))
    known = {v["scope_key_ref"] for v in versions(env)}
    rows = q(env, "SELECT count(*) FROM canonical.key_inventory k JOIN canonical.scope s"
             " ON s.scope_key_ref = k.scope_key_ref WHERE s.scope_id = %s AND k.state <> 'destroyed'",
             (env["scope"],))[0][0]
    calls = []

    def stop(point):                       # after the last row is rewritten, before the commit
        calls.append(point)
        if len(calls) == rows:
            raise RuntimeError("stopped")

    try:
        keys.rotate_scope_key(env["committer"], env["scope"], hook=stop)
        stopped = False
    except RuntimeError:
        stopped = True
    observe(env, revs)
    added = [v for v in versions(env) if v["scope_key_ref"] not in known]
    after = (q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (env["scope"],)),
             q(env, "SELECT key_id, wrapped_key, scope_key_ref, copies::text FROM canonical.key_inventory ORDER BY key_id"))
    cand = added[0]["scope_key_ref"] if len(added) == 1 else None
    wrapped_under = sum(1 for _, ref, _ in env["wraps"] if ref == cand)
    return {"stopped_after_every_row_rewritten": stopped and calls == ["rotation.after_update"] * rows,
            "rows": rows,
            "forms_wrapped_under_the_candidate": wrapped_under,
            "candidate": [v["state"] for v in added],
            "candidate_in_kms": cand is not None and env["kms"].has_scope_key(cand),
            "keys_and_scope_unchanged": before == after,
            "opened": open_all(env, revs)}


def destroy_unarchived(env: dict, revs: list[str]) -> dict:
    """Step 8: a version cut into no archive, destroyed while the KMS removal fails, then completed."""
    com, kms = env["committer"], env["kms"]
    rotate(env, revs)
    target = keys.rotate_scope_key(com, env["scope"])["retired"]     # in use between two rotations only
    observe(env, revs)
    real = kms.destroy_scope_key

    def failing(ref):
        raise crypto.KmsUnavailable(ref)

    kms.destroy_scope_key = failing
    try:
        out = keys.destroy_scope_key(com, target)
    finally:
        kms.destroy_scope_key = real
    present_after_commit = kms.has_scope_key(target)
    completed = keys.complete_destructions(com)
    rev = revs[0]
    form = next(f["bytes"] for f in recorded_forms(env, rev).values() if f["wrapper"] == target and f["committed"])
    k = unit_keys(env, [rev])[rev]
    try:
        kms.unwrap(target, form, crypto.wrap_context(env["tenant"], k[0], k[1], rev))
        old_unwraps = True
    except crypto.ScopeKeyAbsent:
        old_unwraps = False
    return {"state": out["state"], "deferred": out.get("deferred"), "kms_removed": out.get("kms_removed"),
            "present_after_commit": present_after_commit, "completed": completed == [target],
            "absent_after": not kms.has_scope_key(target), "old_form_unwraps": old_unwraps,
            "opened": open_all(env, revs)}


def test_restore_local(env: dict, work: str, name: str) -> dict:
    scratch = "scratch_" + new_id()[:8]
    env["cluster"].create_database(scratch)
    vdir = os.path.join(work, "validate")
    try:
        tr = archive.test_restore(archive.validate(os.path.join(env["targets"][env["local_target"]][1], name),
                                                   env["kit"], vdir, pg_bin=env["pg_bin"]),
                                  scratch_conninfo=env["cluster"].conninfo(scratch), pg_bin=env["pg_bin"])
    finally:
        shutil.rmtree(vdir, ignore_errors=True)
        with psycopg.connect(env["cluster"].conninfo("postgres"), autocommit=True) as c:
            c.execute(f'DROP DATABASE "{scratch}" WITH (FORCE)')     # the probe's own copy, not a store
    return {"ok": tr["ok"], "scope_keys_missing": tr["scope_keys_missing"]}


def kms_down(env: dict, revs: list[str]) -> dict:
    com, kms, scope = env["committer"], env["kms"], env["scope"]
    out: dict = {}
    sample = unit_keys(env, revs)
    # A key cached before the outage, then a barrier on its unit.
    cached_rev = revs[0]
    kid, ver, wrapped, sref, _ = sample[cached_rev]
    com.key_cache = crypto.KeyCache()
    com.unwrap(kid, ver, cached_rev, wrapped, sref)
    held = release.hold(com, scopes=[scope], connection_id="p8", process_id="p8")
    epoch = q(env, "SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (scope,))[0][0]
    state_before = (q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (scope,)),
                    q(env, "SELECT key_id, wrapped_key, scope_key_ref FROM canonical.key_inventory ORDER BY key_id"),
                    q(env, "SELECT * FROM canonical.scope_key_version ORDER BY scope_key_ref"))
    kms.available = False
    try:
        out["cached_served_before_barrier"] = com.key_cache.held(kid, ver) is not None
        com.key_cache.drop_subject(cached_rev)            # the barrier's invalidation (§15; core §14.2)
        refused = 0
        try:
            com.unwrap(kid, ver, cached_rev, wrapped, sref)
        except UpmsError as e:
            refused = int((e.code, e.fields) == ("payload_unavailable", {"reason": "kms"}))
        out["cached_refused_after_barrier"] = bool(refused)
        denied = 0
        for rev, (key_id, v, w, r, _) in sample.items():
            com.key_cache = crypto.KeyCache()
            try:
                com.unwrap(key_id, v, rev, w, r)
            except UpmsError as e:
                denied += (e.code, e.fields) == ("payload_unavailable", {"reason": "kms"})
        out["unwraps"] = {"attempted": len(sample), "denied_payload_unavailable_kms": denied}
        fenced = com.internal(lambda t: release.fence(t, [scope])).fenced
        out["barrier"] = {
            "epoch_advanced": q(env, "SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                                (scope,))[0][0] == epoch + 1,
            "older_right_fenced": held.right_id in fenced}
        try:
            release.begin_send(com, held.right_id)
            out["barrier"]["send_refused"] = None
        except UpmsError as e:
            out["barrier"]["send_refused"] = e.code
        try:
            keys.rotate_scope_key(com, scope)
            out["rotation_refused"] = False
        except crypto.KmsUnavailable:
            out["rotation_refused"] = True
    finally:
        kms.available = True
    out["rotation_changed_nothing"] = state_before == (
        q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (scope,)),
        q(env, "SELECT key_id, wrapped_key, scope_key_ref FROM canonical.key_inventory ORDER BY key_id"),
        q(env, "SELECT * FROM canonical.scope_key_version ORDER BY scope_key_ref"))
    out["reads_resume"] = open_all(env, revs)
    return out


# ------------------------------------------------------------------ the search (step 11)

def needles(forms: dict[str, dict], key_id: str) -> dict[str, list]:
    """What identifies one key version's copies: its identifier, each recorded form and each form's
    ciphertext header, as raw bytes and as the hex text PostgreSQL renders bytea in."""
    out = {"key_id": [key_id.encode()]}
    for fid, f in forms.items():
        w = f["bytes"]
        out[f"form:{fid}"] = [w, w.hex().encode()]
        out[f"header:{fid}"] = [w[:HEADER_BYTES], w[:HEADER_BYTES].hex().encode()]
        # The form after its format byte: a write-ahead-log update record omits the bytes the new
        # row shares with the old one on its page, which can end with the format byte.
        out[f"body:{fid}"] = [w[1:], w[1:].hex().encode()]
    return out


def hits(blob: bytes, ns: dict[str, list]) -> set[str]:
    return {name for name, vals in ns.items() if any(v in blob for v in vals)}


def database_text(env: dict) -> dict[str, bytes]:
    """Every table of every UPMS schema, one text blob per table (rows rendered as text)."""
    out = {}
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        tables = c.execute("SELECT table_schema, table_name FROM information_schema.tables"
                           " WHERE table_schema = ANY(%s) AND table_type = 'BASE TABLE'", (list(SCHEMAS),)).fetchall()
        for schema, table in tables:
            rows = c.execute(f'SELECT t::text FROM "{schema}"."{table}" t').fetchall()
            out[f"{schema}.{table}"] = "\n".join(r[0] for r in rows).encode()
    return out


def files_under(root: str, skip: tuple[str, ...] = ()) -> dict[str, bytes]:
    out = {}
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if os.path.join(d, x) not in skip]
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p) and not os.path.islink(p):
                with open(p, "rb") as f:
                    out[os.path.relpath(p, root)] = f.read()
    return out


_RELATION = re.compile(r"base/[0-9]+/[0-9]+(_fsm|_vm|_init)?(\.[0-9]+)?")
_SEGMENT = re.compile(r"pg_wal/[0-9A-F]{24}")


def pg_class(rel: str) -> str:
    """A PostgreSQL file's class, by its validated name (F-I7R-03): ``heap`` for a relation file
    (``base/<database>/<relfilenode>``, with its fork suffix and segment number), ``wal`` for a
    write-ahead-log segment (``pg_wal/`` and 24 hexadecimal digits), otherwise ``other:`` and the
    file's own relative path. Only ``heap`` and ``wal`` explain a copy; a file of another name, in
    ``base`` or ``pg_wal`` included, stays unexplained."""
    rel = rel.replace(os.sep, "/")
    if _RELATION.fullmatch(rel):
        return "heap"
    if _SEGMENT.fullmatch(rel):
        return "wal"
    return "other:" + rel


def archive_places(env: dict, work: str) -> dict[tuple[str, str], dict[str, bytes]]:
    """Each archive file on each target, decrypted with the kit: its database parts as text and
    every other part as bytes; keyed by (target, name)."""
    out = {}
    for tid, (_, tdir) in env["targets"].items():
        for name in sorted(os.listdir(tdir)):
            vdir = os.path.join(work, "search", tid, name)
            os.makedirs(os.path.dirname(vdir), exist_ok=True)
            v = archive.validate(os.path.join(tdir, name), env["kit"], vdir, pg_bin=env["pg_bin"])
            blobs = {}
            for part in ("db/canonical.dump", "db/tenant.dump"):
                p = subprocess.run([os.path.join(env["pg_bin"], "pg_restore"), "-f", "-", "--data-only", v.part(part)],
                                   capture_output=True)
                if p.returncode != 0:
                    raise RuntimeError("archive part unreadable")
                blobs[part + " (text)"] = p.stdout
            keys_part = v.keys()                              # decrypted in memory only
            blobs["keys (decrypted)"] = json.dumps(keys_part, sort_keys=True).encode()
            del keys_part
            for rel, data in files_under(v.root).items():
                if not rel.startswith("db/"):
                    blobs[rel] = data
            out[(tid, name)] = blobs
            shutil.rmtree(vdir, ignore_errors=True)
    return out


def warm_cache(env: dict, revs: list[str]) -> crypto.KeyCache:
    """A cache holding an expired copy (the first unit) and a fresh one (the last)."""
    now = [1_000_000.0]
    cache = crypto.KeyCache(clock=lambda: now[0])
    com = env["committer"]
    com.key_cache = cache
    for rev in (revs[0], revs[-1]):
        k = unit_keys(env, [rev])[rev]
        com.unwrap(k[0], k[1], rev, k[2], k[3])
        now[0] += crypto.KEY_CACHE_SECONDS + 1
    now[0] -= crypto.KEY_CACHE_SECONDS + 1                # the last copy fresh again
    return cache


def search(env: dict, work: str, revs: list[str]) -> dict:
    """Step 11: every place each test unit's key version appears, against the inventory."""
    cache = warm_cache(env, revs)
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        c.execute("CHECKPOINT")           # every page PostgreSQL buffers in memory reaches its files
    db = database_text(env)
    pg_files = files_under(env["cluster"].data)
    pg_by_class: dict[str, list[bytes]] = {}
    for rel, blob in pg_files.items():
        pg_by_class.setdefault(pg_class(rel), []).append(blob)
    pg_counts: dict[str, int] = {}
    for cls, blobs in pg_by_class.items():
        k = cls if cls in ("heap", "wal") else "other"
        pg_counts[k] = pg_counts.get(k, 0) + len(blobs)
    other = files_under(env["instance_dir"], skip=tuple(d for _, d in env["targets"].values()))
    archives = archive_places(env, work)
    entries = dict(cache._entries)        # the cache read directly, not through held() (F-I7P-03)
    present = {(tid, n) for tid, (_, d) in env["targets"].items() for n in os.listdir(d)}
    per_unit, unlisted, missing, inaccessible, expected_holders = [], 0, 0, 0, 0
    totals = {"aborted_forms_found": 0, "expired_cache_copies_found": 0}
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        for rev in revs:
            key_id, ver, wrapped, sref, _ = unit_keys(env, [rev])[rev]
            listed = keys.inventory_copies(c, env["tenant"], key_id, ver, cache, env["kms"])
            forms = recorded_forms(env, rev)
            current = [fid for fid, f in forms.items() if f["bytes"] == wrapped]
            ns = needles(forms, key_id)
            found: list[dict] = []
            for table, blob in db.items():
                h = hits(blob, ns)
                if h:
                    found.append({"place": "database", "where": table, "hits": sorted(h)})
            for cls, blobs in sorted(pg_by_class.items()):
                h = set().union(*(hits(b, ns) for b in blobs))
                if h:
                    found.append({"place": "database_files", "where": cls, "hits": sorted(h)})
            for rel, blob in other.items():
                h = hits(blob, ns)
                if h:
                    found.append({"place": "instance_file", "where": rel.split(os.sep)[0], "hits": sorted(h)})
            for (tid, name), blobs in archives.items():
                h = set().union(*(hits(b, ns) for b in blobs.values()))
                if h:
                    found.append({"place": "archive", "target_id": tid, "where": name, "hits": sorted(h)})
            hit = entries.get((key_id, ver))
            if hit is not None:
                expired = cache.clock() >= crypto.KeyCache.expires_at(hit[1].unwrapped_at)
                found.append({"place": "cache", "where": "upmsd", "hits": ["unwrapped"], "expired": expired})
                totals["expired_cache_copies_found"] += expired
            # Every archive the probe wrote after the unit's capture may hold its key version: a
            # local one until the probe sees its file gone; a remote one always, since the provider
            # may keep a replaced copy that the stand-in no longer shows (F-I7R-02).
            expected = {(w["target_id"], w["name"]) for w in env["written"] if rev in w["units"]
                        and (env["targets"][w["target_id"]][0] == "remote"
                             or (w["target_id"], w["name"]) in present)}
            expected_holders += len(expected)
            verdict = compare(found, listed, forms, current[0] if len(current) == 1 else None, expected)
            aborted = {fid for fid, f in forms.items() if not f["committed"]}
            totals["aborted_forms_found"] += any(
                h.split(":", 1)[-1] in aborted for f in found for h in f["hits"])
            unlisted += len(verdict["unlisted"])
            missing += len(verdict["missing"])
            inaccessible += len(verdict["inaccessible"])
            per_unit.append({"unit": rev, "forms_recorded": len(forms), "listed": len(listed),
                             "found": len(found), **verdict})
    return {"units": len(revs), "unlisted_copies": unlisted, "missing_from_search": missing,
            "listed_but_inaccessible": inaccessible, "expected_archive_holders": expected_holders, **totals,
            "places_searched": {"database_tables": len(db),
                                "postgresql_files": dict(sorted(pg_counts.items())),
                                "instance_files": len(other), "archive_files": len(archives),
                                "cache_entries": len(entries)},
            "failures": [u for u in per_unit if u["unlisted"] or u["missing"]][:20],
            "sample": per_unit[:3]}


def compare(found: list[dict], listed: list[dict], forms: dict[str, dict], current: str | None,
            expected_archives: set[tuple[str, str]]) -> dict:
    """Copy by copy, both ways (step 11). ``forms`` is the probe's own record of every form wrapped
    for the unit (``committed``: observed in the inventory row); ``current`` the one the row holds;
    ``expected_archives`` the (target, name) of every archive the probe's own record says may hold
    the unit's key version.

    The listing against the record:
    - each committed form is listed exactly once as a ``wrapped`` copy under its wrapper, and every
      listed ``wrapped`` copy is a recorded committed form; the ``current`` one is the row's;
    - a form never committed (an aborted rotation's) may lie only in PostgreSQL's files, and only
      under a listed ``candidate``;
    - each expected archive is listed exactly once, and every listed archive is expected, before
      any is classed accessible or not (F-I7R-02).
    Each place found (a form counts by its bytes, its header or its body after the format byte):
    - ``database`` ``canonical.key_inventory``: the current form and nothing else; any other table
      holds nothing;
    - ``database_files``: only files named as relation files (``heap``) or log segments (``wal``),
      and only listed forms (committed, or aborted under a listed candidate);
    - ``archive``: a listed archive copy on that target holding exactly the form of the wrapper its
      listing names;
    - ``cache``: the listed cache copy;
    - anything else (an instance file, an unlisted archive) is unlisted.
    Every listed copy is found: the current form; every form whose wrapper can still unwrap it
    (``recoverable`` not ``False``), in at least one place; every listed archive copy, unless it is
    ``provider_held`` (it may exist at the provider, which the search cannot reach: reported
    ``inaccessible``); the cache copy; an archive in staging, which a search with no writer
    running never expects.
    """
    unlisted, missing, inaccessible = [], [], []
    committed = {fid: f for fid, f in forms.items() if f["committed"]}
    aborted = {fid: f for fid, f in forms.items() if not f["committed"]}
    by_wrapper: dict[str, list[str]] = {}
    for fid, f in committed.items():
        by_wrapper.setdefault(f["wrapper"], []).append(fid)
    wrapped = [x for x in listed if x["kind"] == "wrapped"]
    listed_wrappers = [x["identity"] for x in wrapped]
    for w, fids in sorted(by_wrapper.items()):
        if listed_wrappers.count(w) != 1 or len(fids) != 1:
            unlisted.append({"listing": "committed form not listed once", "wrapper": w})
    for x in wrapped:
        if x["identity"] not in by_wrapper:
            missing.append({"listing": "listed form the KMS never wrapped", "wrapper": x["identity"]})
    cur = [x for x in wrapped if x["current"]]
    if current is None or len(cur) != 1 or cur[0]["identity"] != forms[current]["wrapper"]:
        missing.append({"listing": "current form"})
    candidates = {x["identity"]: x for x in listed if x["kind"] == "candidate"}
    allowed_files = set(committed) | {fid for fid, f in aborted.items() if f["wrapper"] in candidates}
    archives = {(x["target_id"], x["name"]): x for x in listed if x["kind"] == "archive"}
    keys_listed = [(x["target_id"], x["name"]) for x in listed if x["kind"] == "archive"]
    for key in sorted(expected_archives):
        if keys_listed.count(key) != 1:
            unlisted.append({"listing": "expected archive holder not listed once", "target_id": key[0], "name": key[1]})
    for key in sorted(set(keys_listed) - set(expected_archives)):
        missing.append({"listing": "listed archive the probe did not write, or saw gone", "target_id": key[0],
                        "name": key[1]})
    seen: set[str] = set()
    seen_archives: set[tuple] = set()
    seen_current = seen_cache = False
    for f in found:
        fids = {h.split(":", 1)[1] for h in f["hits"] if h.split(":", 1)[0] in ("form", "header", "body")}
        if f["place"] == "database":
            if f["where"] == "canonical.key_inventory" and current is not None and fids == {current}:
                seen_current = True
                seen |= fids
            else:
                unlisted.append(f)
        elif f["place"] == "database_files":
            if f["where"] in ("heap", "wal") and fids <= allowed_files:
                seen |= fids
            else:
                unlisted.append(f)
        elif f["place"] == "archive":
            x = archives.get((f.get("target_id"), f["where"]))
            want = set(by_wrapper.get(x["wrapper"], [])) if x is not None else set()
            if x is not None and want and fids == want:
                seen_archives.add((f["target_id"], f["where"]))
                seen |= fids
            else:
                unlisted.append(f)
        elif f["place"] == "cache":
            if any(x["kind"] == "cache" for x in listed):
                seen_cache = True
            else:
                unlisted.append(f)
        else:
            unlisted.append(f)
    if not seen_current:
        missing.append({"copy": "current form in canonical.key_inventory"})
    for x in wrapped:
        fids = set(by_wrapper.get(x["identity"], []))
        if x["recoverable"] is not False and fids and not fids & seen:
            missing.append({"copy": "recoverable form", "wrapper": x["identity"]})
    for key, x in sorted(archives.items()):
        if key in seen_archives:
            continue
        if x["state"] == "provider_held":
            inaccessible.append({"copy": "archive", "target_id": key[0], "name": key[1], "state": x["state"]})
        else:
            missing.append({"copy": "archive", "target_id": key[0], "name": key[1], "state": x["state"]})
    for ref, x in sorted(candidates.items()):
        fids = {fid for fid, f in aborted.items() if f["wrapper"] == ref}
        if x["recoverable"] is not False and fids and not fids & seen:
            missing.append({"copy": "candidate form", "wrapper": ref})
    if any(x["kind"] == "cache" for x in listed) and not seen_cache:
        missing.append({"copy": "cache"})
    missing += [{"copy": "staging", "archive_id": x["archive_id"]} for x in listed if x["kind"] == "staging"]
    return {"unlisted": unlisted, "missing": missing, "inaccessible": inaccessible}


# ------------------------------------------------------------------ the run

def run(args, result: dict) -> int:
    res: dict = {}
    work = os.path.abspath(args.workdir)
    if os.path.lexists(work):
        result["reasons"] = ["workdir_exists"]
        return 2
    os.mkdir(work, 0o700)
    try:
        return body(args, result, work, res)
    finally:
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, signal.SIG_IGN)
        cleanup(result, work, res, args.keep_work)


def body(args, result: dict, work: str, res: dict) -> int:
    checks: dict = {}
    log("starting the throwaway instance")
    env = start_instance(work, res)
    scope = env["scope"]
    loc, rem = env["local_target"], env["remote_target"]

    log(f"capturing {args.events} test units")
    revs = capture(env, args.events, "before")
    first = q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (scope,))[0][0]

    log("wrap and unwrap")
    o = open_all(env, revs)
    result["wrap_unwrap"] = o
    checks["wrap_unwrap"] = o["opened"] == len(revs) and o["failed"] == 0

    log("archive A1")
    a1 = archive_once(env)

    log("rotating the scope key")
    r = rotate(env, revs)
    after = capture(env, args.after, "after")
    units = revs + after
    ks = unit_keys(env, units)
    o = open_all(env, units)
    vs = {v["scope_key_ref"]: v for v in versions(env)}
    result["rotation"] = {"rewrapped": r["rewrapped"], "version": r["version"], "opened": o,
                          "old": vs[first]["state"], "new": vs[r["live"]]["state"]}
    checks["rotate"] = (r["retired"] == first and all(ks[x][3] == r["live"] for x in units)
                        and all(len(env["observed"][x]) == 2 for x in revs)
                        and o["opened"] == len(units) and vs[first]["state"] == "retired"
                        and vs[r["live"]]["state"] == "live")

    log("destruction while archive copies may exist")
    d1 = keys.destroy_scope_key(env["committer"], first)
    a2 = archive_once(env)                  # replaces A1: the local copy leaves, the remote one is held
    d2 = keys.destroy_scope_key(env["committer"], first)
    result["destruction_deferred"] = {
        "with_both_a1_copies": {"deferred": d1.get("deferred"), "holders": copy_states(env, d1.get("archive_copies", []))},
        "after_a2": {"deferred": d2.get("deferred"), "holders": copy_states(env, d2.get("archive_copies", []))}}
    checks["destruction_deferred_while_a_copy_may_exist"] = (
        d1.get("deferred") == ["archive_copies"]
        and sorted(t for t, _ in copy_states(env, d1["archive_copies"])) == ["local", "remote"]
        and d2.get("deferred") == ["archive_copies"]
        and copy_states(env, d2["archive_copies"]) == [("remote", "provider_held")]
        and env["kms"].has_scope_key(first))

    log("an aborted rotation")
    ab = aborted_rotation(env, units)
    result["aborted_rotation"] = ab
    checks["aborted_rotation_leaves_no_usable_candidate"] = (
        ab["stopped_after_every_row_rewritten"] and ab["forms_wrapped_under_the_candidate"] == ab["rows"] >= len(units)
        and ab["candidate"] == ["abandoned"] and not ab["candidate_in_kms"] and ab["keys_and_scope_unchanged"]
        and ab["opened"]["opened"] == len(units))

    log("destroying a version cut into no archive")
    f = destroy_unarchived(env, units)
    result["destruction"] = f
    a3 = archive_once(env)
    tr = test_restore_local(env, work, a3[loc])
    result["a3_test_restore"] = tr
    checks["destroy"] = (f["state"] == "destroyed" and f["deferred"] is None and f["kms_removed"] is False
                         and f["present_after_commit"] and f["completed"] and f["absent_after"]
                         and not f["old_form_unwraps"] and f["opened"]["opened"] == len(units))
    checks["archive_after_rotations_restores_every_key"] = tr["ok"] and tr["scope_keys_missing"] == []

    log("the KMS down")
    down = kms_down(env, units)
    result["kms_down"] = down
    checks["unwrap_denied_when_down"] = down["unwraps"]["denied_payload_unavailable_kms"] == down["unwraps"]["attempted"]
    checks["barriers_enforced_when_down"] = (down["cached_served_before_barrier"] and down["cached_refused_after_barrier"]
                                             and down["barrier"]["epoch_advanced"] and down["barrier"]["older_right_fenced"]
                                             and down["barrier"]["send_refused"] == "release_revoked")
    checks["rotation_refused_when_down"] = down["rotation_refused"] and down["rotation_changed_nothing"]
    checks["reads_resume"] = down["reads_resume"]["opened"] == len(units)

    log("a last rotation")
    rotate(env, units)

    log("searching every store, backup and cache")
    s = search(env, work, units)
    result["inventory"] = s
    checks["every_copy_found_is_listed"] = s["unlisted_copies"] == 0
    checks["none_missing_from_the_search"] = s["missing_from_search"] == 0
    checks["search_reached_each_kind_of_copy"] = (s["expired_cache_copies_found"] == 1
                                                  and s["places_searched"]["archive_files"] == 2
                                                  and s["places_searched"]["cache_entries"] == 2)
    result["archives"] = {"runs": 3, "names": {"a1": len(a1), "a2": len(a2), "a3": len(a3)},
                          "files_at_search": {env["targets"][t][0]: len(os.listdir(d)) for t, (_, d) in env["targets"].items()}}
    result["versions"] = [{k: v for k, v in x.items() if k != "scope_key_ref"} for x in versions(env)]
    result["checks"] = checks
    result.setdefault("reasons", []).extend(k for k, v in checks.items() if not v)
    return 0 if all(checks.values()) else 1


def cleanup(result: dict, work: str, res: dict, keep: bool) -> None:
    out: dict = {}
    try:
        if res.get("store") is not None:
            res["store"].close()
    except Exception:
        pass
    try:
        if res.get("committer") is not None:
            res["committer"].close()
        out["committer_closed"] = True
    except Exception:
        out["committer_closed"] = False
    stopped = True
    if res.get("cluster") is not None:
        stopped = s1.stop_cluster(res["cluster"])
    out["cluster_stopped"] = stopped
    if keep:
        out["work"] = "kept"
    elif stopped:
        shutil.rmtree(work, ignore_errors=True)
        out["work"] = "removed" if not os.path.lexists(work) else "partly removed"
    else:
        out["work"] = "kept: PostgreSQL not confirmed stopped"
    result["cleanup"] = out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workdir", required=True, help="a new directory on the host volume; created and removed")
    ap.add_argument("--events", type=int, default=200, help="test units captured before the rotation")
    ap.add_argument("--after", type=int, default=20, help="test units captured after the rotation")
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--debug", action="store_true", help="print a traceback on stderr (it names local paths)")
    args = ap.parse_args(argv)

    def stop(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
    result: dict = {"probe": PROBE, "profile": "0.60", "level": "library (increment 7)",
                    "kms": "LocalKeyStore (profile option c; not a qualifying KMS)",
                    "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "parameters": {"events": args.events, "after": args.after}, "limits": LIMITS}
    try:
        code = run(args, result)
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
    print(json.dumps(result, indent=2, sort_keys=True, default=str))
    return code


if __name__ == "__main__":
    sys.exit(main())
