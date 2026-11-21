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
erasure is not claimed (profile §3.6; reading I-11). The archives go to a local target inside the
work directory (profile §3.5 binds a local target beside the cloud one); nothing leaves the machine.

Steps:
  1. A throwaway PostgreSQL 16 cluster and instance in a new private work directory, provisioned as
     ``upms init`` provisions it; archives enabled on a single-copy local target.
  2. **Test units:** ``--events`` captures through the real capture path.
  3. **Wrap and unwrap:** every unit's data key unwraps through the KMS (a fresh cache) and opens
     its payload.
  4. **Archive A1**, cut while the scope's first key version is live.
  5. **Rotate:** every key version rewrapped under the new version; every payload still opens;
     ``--after`` further captures wrap under the new version.
  6. **Destroy:** the retired version is deferred while A1 may exist; archive A2 replaces A1; the
     version is then destroyed and leaves the KMS; a form wrapped under it no longer unwraps; every
     payload still opens; A2's test restore misses no key.
  7. **KMS down:** with a fresh cache, every unwrap is refused ``payload_unavailable{kms}``; a key
     cached before the outage is dropped by a barrier on its unit and then refused; a release
     barrier still advances its epoch and fences an older right, whose send is then refused; a
     rotation is refused and changes nothing; a destruction whose KMS removal fails completes once
     the KMS is back. Reads resume after.
  8. **Inventory completeness:** for every test unit's key version, the probe searches the live
     database (every table of every UPMS schema, rendered as text), PostgreSQL's files (heap and
     write-ahead log), every other file of the instance (object store, staging, key store, recovery
     log, credential files, the target), every archive copy on the target decrypted with the kit
     (its database part rendered as text, and its other parts as bytes), and the key cache, for the
     version's identifier (``key_id``), every wrapped form it has had and each form's ciphertext
     header (format byte and nonce). Each place found is compared with
     ``keys.inventory_copies``: every copy found must be listed, and every listed copy must be found.
  9. Cleanup: the cluster stopped, then the work directory removed.

Output: one JSON document on stdout; progress on stderr; no key material, secret or path of this
machine. Exit status: 0 pass, 1 fail, 2 error.
"""
import argparse
import datetime as dt
import json
import os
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
    target_dir = os.path.join(inst, "target")
    os.mkdir(target_dir, 0o700)
    target = {"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": target_dir}}
    instance = "p8-" + new_id()[:8]
    offer = backup.offer_kit(kms, instance)
    offer.activate(ops, owner=ids["owner"], typed_code=offer.code, targets=[target])
    return {"cluster": cl, "super_dsn": super_dsn, "kms": kms, "tenant": tenant, "log_key": log_key,
            "committer": com, "ids": ids, "store": store, "ops": ops, "data": data, "staging": staging,
            "instance_dir": inst, "target_dir": target_dir, "kit": offer.kit, "instance": instance,
            "pg_bin": cl.bin, "scope": ids["scope"]}


def writer(env: dict) -> backup.Writer:
    return backup.Writer(ops=env["ops"], store=env["store"], kms=env["kms"], log_key=env["log_key"],
                         instance=env["instance"], data_dir=env["data"], staging_root=env["staging"],
                         pg_bin=env["pg_bin"], recovery_principal=env["ids"]["services"]["recovery"])


def archive_once(env: dict) -> str:
    out = writer(env).run()
    if [o.state for o in out] != ["current"]:
        raise RuntimeError("archive not current")
    return out[0].name


def capture(env: dict, n: int, label: str) -> list[str]:
    revs = []
    for i in range(n):
        r = capture_direct(env["committer"], env["store"], principal=env["ids"]["owner"], request_id=new_id(),
                           scope=env["scope"], text=f"{MARKER} {label} {i} {new_id()}".encode())
        if r.outcome != "committed":
            raise RuntimeError("capture refused")
        revs.append(r.result["revision_id"])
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


# ------------------------------------------------------------------ the KMS down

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


def destroy_with_kms_failing(env: dict) -> dict:
    """A rotation, then a destruction whose KMS removal fails, completed once the KMS is back."""
    com, kms = env["committer"], env["kms"]
    r = keys.rotate_scope_key(com, env["scope"])
    archive_once(env)                                    # replaces the copy cut before this rotation
    real = kms.destroy_scope_key

    def failing(ref):
        raise crypto.KmsUnavailable(ref)

    kms.destroy_scope_key = failing
    try:
        out = keys.destroy_scope_key(com, r["retired"])
    finally:
        kms.destroy_scope_key = real
    present_after_commit = kms.has_scope_key(r["retired"])
    completed = keys.complete_destructions(com)
    return {"state": out["state"], "kms_removed": out.get("kms_removed"),
            "present_after_commit": present_after_commit, "completed": completed == [r["retired"]],
            "absent_after": not kms.has_scope_key(r["retired"]), "rotation": r}


# ------------------------------------------------------------------ the search (step 8)

def needles(forms: dict[str, bytes], key_id: str) -> dict[str, list]:
    """What identifies one key version's copies: its identifier, each wrapped form and each form's
    ciphertext header, as raw bytes and as the hex text PostgreSQL renders bytea in."""
    out = {"key_id": [key_id.encode()]}
    for ident, w in forms.items():
        out[f"form:{ident}"] = [w, w.hex().encode()]
        out[f"header:{ident}"] = [w[:HEADER_BYTES], w[:HEADER_BYTES].hex().encode()]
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


def archive_places(env: dict, work: str) -> dict[str, dict[str, bytes]]:
    """Each archive copy on the target, decrypted with the kit: its database part as text and every
    other part as bytes."""
    out = {}
    for name in sorted(os.listdir(env["target_dir"])):
        vdir = os.path.join(work, "search", name)
        os.makedirs(os.path.dirname(vdir), exist_ok=True)
        v = archive.validate(os.path.join(env["target_dir"], name), env["kit"], vdir, pg_bin=env["pg_bin"])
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
        out[name] = blobs
        shutil.rmtree(vdir, ignore_errors=True)
    return out


def search(env: dict, work: str, revs: list[str], forms_by_unit: dict[str, dict[str, bytes]]) -> dict:
    """Step 8: every place each test unit's key version appears, against the inventory's listing."""
    com = env["committer"]
    cache = com.key_cache
    # Warm the cache with one unit, so the cache is a place to find.
    warm = revs[-1]
    k = unit_keys(env, [warm])[warm]
    com.unwrap(k[0], k[1], warm, k[2], k[3])
    db = database_text(env)
    pg_files = files_under(env["cluster"].data)
    other = files_under(env["instance_dir"], skip=(env["target_dir"],))
    archives = archive_places(env, work)
    per_unit, unlisted, missing = [], 0, 0
    with psycopg.connect(env["super_dsn"], autocommit=True) as c:
        for rev in revs:
            key_id, ver, wrapped, sref, _ = unit_keys(env, [rev])[rev]
            listed = keys.inventory_copies(c, env["tenant"], key_id, ver, cache)
            forms = forms_by_unit[rev]
            ns = needles(forms, key_id)
            found: list[dict] = []
            for table, blob in db.items():
                h = hits(blob, ns)
                if h:
                    found.append({"place": "database", "where": table, "hits": sorted(h)})
            pg_h = set()
            for _, blob in pg_files.items():
                pg_h |= hits(blob, ns)
            if pg_h:
                found.append({"place": "database_files", "where": "PostgreSQL data directory", "hits": sorted(pg_h)})
            for rel, blob in other.items():
                h = hits(blob, ns)
                if h:
                    found.append({"place": "instance_file", "where": rel.split(os.sep)[0], "hits": sorted(h)})
            for name, blobs in archives.items():
                h = set()
                for _, blob in blobs.items():
                    h |= hits(blob, ns)
                if h:
                    found.append({"place": "archive", "where": name, "hits": sorted(h)})
            if cache.held(key_id, ver) is not None:
                found.append({"place": "cache", "where": "upmsd", "hits": ["unwrapped"]})
            verdict = compare(found, listed, forms, sref)
            unlisted += len(verdict["unlisted"])
            missing += len(verdict["missing"])
            per_unit.append({"unit": rev, "listed": len(listed), "found": len(found), **verdict})
    return {"units": len(revs), "unlisted_copies": unlisted, "missing_from_search": missing,
            "places_searched": {"database_tables": len(db), "postgresql_files": len(pg_files),
                                "instance_files": len(other), "archives": len(archives)},
            "failures": [u for u in per_unit if u["unlisted"] or u["missing"]][:20],
            "sample": per_unit[:3]}


def compare(found: list[dict], listed: list[dict], forms: dict[str, bytes], current_ref: str) -> dict:
    """Every place found is a listed copy; every listed copy is found.

    - ``database`` ``canonical.key_inventory``: the current wrapped form (listed ``wrapped``,
      ``current``); the identifier and forms must appear in no other table.
    - ``database_files``: PostgreSQL's own files hold the rows' current and superseded versions
      (dead tuples, the write-ahead log); each form found there must be a listed wrapped form.
    - ``archive``: a listed archive copy of that name whose wrapper's form was found in it.
    - ``cache``: the listed cache copy.
    Anything else (another table, an instance file, an unlisted archive) is an unlisted copy.
    """
    listed_forms = {x["identity"] for x in listed if x["kind"] == "wrapped"}
    listed_archives = {x["name"]: x["wrapper"] for x in listed if x["kind"] == "archive"}
    listed_cache = any(x["kind"] == "cache" for x in listed)
    current = [x for x in listed if x["kind"] == "wrapped" and x["current"]]
    unlisted, seen_archives, seen_current, seen_cache = [], set(), False, False
    for f in found:
        forms_hit = {h.split(":", 1)[1] for h in f["hits"] if h.startswith("form:")}
        if f["place"] == "database":
            if f["where"] == "canonical.key_inventory" and forms_hit <= {current_ref}:
                seen_current = current_ref in forms_hit
            else:
                unlisted.append(f)
        elif f["place"] == "database_files":
            if not forms_hit <= listed_forms:
                unlisted.append(f)
        elif f["place"] == "archive":
            wrapper = listed_archives.get(f["where"])
            if wrapper is None or wrapper not in forms_hit:
                unlisted.append(f)
            else:
                seen_archives.add(f["where"])
        elif f["place"] == "cache":
            seen_cache = listed_cache
            if not listed_cache:
                unlisted.append(f)
        else:
            unlisted.append(f)
    missing = []
    if not (current and seen_current):
        missing.append("current wrapped form")
    missing += [f"archive {n}" for n in sorted(set(listed_archives) - seen_archives)]
    if listed_cache and not seen_cache:
        missing.append("cache")
    if set(forms) - listed_forms:
        missing.append("a wrapped form the probe recorded is not listed")
    return {"unlisted": unlisted, "missing": missing}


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
    forms: dict[str, dict[str, bytes]] = {}

    log(f"capturing {args.events} test units")
    revs = capture(env, args.events, "before")
    for rev, k in unit_keys(env, revs).items():
        forms[rev] = {k[3]: k[2]}
    first = q(env, "SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (scope,))[0][0]

    log("wrap and unwrap")
    o = open_all(env, revs)
    result["wrap_unwrap"] = o
    checks["wrap_unwrap"] = o["opened"] == len(revs) and o["failed"] == 0

    log("archive A1")
    a1 = archive_once(env)

    log("rotating the scope key")
    r = keys.rotate_scope_key(env["committer"], scope)
    after = capture(env, args.after, "after")
    ks = unit_keys(env, revs + after)
    for rev in revs + after:
        forms.setdefault(rev, {})[ks[rev][3]] = ks[rev][2]
    o = open_all(env, revs + after)
    vs = {v["scope_key_ref"]: v for v in versions(env)}
    result["rotation"] = {"rewrapped": r["rewrapped"], "version": r["version"], "opened": o,
                          "old": vs[first]["state"], "new": vs[r["live"]]["state"]}
    checks["rotate"] = (r["retired"] == first and all(ks[x][3] == r["live"] for x in revs + after)
                        and all(ks[x][2] != forms[x][first] for x in revs)
                        and o["opened"] == len(revs + after) and vs[first]["state"] == "retired"
                        and vs[r["live"]]["state"] == "live")

    log("destroying the retired version")
    d1 = keys.destroy_scope_key(env["committer"], first)
    a2 = archive_once(env)                                # replaces A1 on the single-copy target
    d2 = keys.destroy_scope_key(env["committer"], first)
    old_form = forms[revs[0]][first]
    k0 = ks[revs[0]]
    try:
        env["kms"].unwrap(first, old_form, crypto.wrap_context(env["tenant"], k0[0], k0[1], revs[0]))
        old_unwraps = True
    except crypto.ScopeKeyAbsent:
        old_unwraps = False
    o = open_all(env, revs + after)
    scratch = "scratch_" + new_id()[:8]
    env["cluster"].create_database(scratch)
    vdir = os.path.join(work, "validate-a2")
    tr = archive.test_restore(archive.validate(os.path.join(env["target_dir"], a2), env["kit"], vdir,
                                               pg_bin=env["pg_bin"]),
                              scratch_conninfo=env["cluster"].conninfo(scratch), pg_bin=env["pg_bin"])
    shutil.rmtree(vdir, ignore_errors=True)
    with psycopg.connect(env["cluster"].conninfo("postgres"), autocommit=True) as c:
        c.execute(f'DROP DATABASE "{scratch}" WITH (FORCE)')     # the probe's own copy, not a store
    result["destruction"] = {"first_attempt": {"state": d1["state"], "deferred": d1.get("deferred")},
                             "after_a1_replaced": {"state": d2["state"], "kms_removed": d2.get("kms_removed")},
                             "old_form_unwraps": old_unwraps, "opened": o,
                             "a2_scope_keys_missing": tr["scope_keys_missing"]}
    checks["destroy"] = (d1.get("deferred") == ["archive_copies"] and d2["state"] == "destroyed"
                         and d2.get("kms_removed") is True and not env["kms"].has_scope_key(first)
                         and not old_unwraps and o["opened"] == len(revs + after)
                         and tr["scope_keys_missing"] == [])

    log("the KMS down")
    down = kms_down(env, revs + after)
    result["kms_down"] = down
    checks["unwrap_denied_when_down"] = down["unwraps"]["denied_payload_unavailable_kms"] == down["unwraps"]["attempted"]
    checks["barriers_enforced_when_down"] = (down["cached_served_before_barrier"] and down["cached_refused_after_barrier"]
                                             and down["barrier"]["epoch_advanced"] and down["barrier"]["older_right_fenced"]
                                             and down["barrier"]["send_refused"] == "release_revoked")
    checks["rotation_refused_when_down"] = down["rotation_refused"] and down["rotation_changed_nothing"]
    checks["reads_resume"] = down["reads_resume"]["opened"] == len(revs + after)
    f = destroy_with_kms_failing(env)
    ks = unit_keys(env, revs + after)
    for rev in revs + after:
        forms[rev][ks[rev][3]] = ks[rev][2]
    result["destruction_kms_failing"] = {k: v for k, v in f.items() if k != "rotation"}
    checks["destruction_completes"] = (f["state"] == "destroyed" and f["kms_removed"] is False
                                       and f["present_after_commit"] and f["completed"] and f["absent_after"])

    log("searching every store, backup and cache")
    s = search(env, work, revs + after, forms)
    result["inventory"] = s
    checks["every_copy_found_is_listed"] = s["unlisted_copies"] == 0
    checks["none_missing_from_the_search"] = s["missing_from_search"] == 0
    result["archives"] = {"written": 3, "on_target_at_search": len(os.listdir(env["target_dir"]))}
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
                    "parameters": {"events": args.events, "after": args.after}}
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
