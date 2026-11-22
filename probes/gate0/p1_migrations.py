"""Gate 0 probe P-1, migration step (profile 0.60 §6, P-1 row; written for profile 0.42).

The first P-1 run (results/p1.json) showed acknowledged commits survive
postmaster kills on a synthetic table, and could not run D4 schema migrations,
which did not exist. This probe runs the implementation's own schema
(src/upms/db/migrations) and committer on the profile's cluster settings:

1. **Migrate** an empty database; record the time and the resulting version.
2. **Interrupted migration**: in fresh databases, SIGKILL the postmaster at a
   random moment while the migrations run. Each DDL migration commits with its
   record row in one transaction, so after restart the database must be at
   some version k from 0 to the code's version, with exactly versions 1..k
   recorded as applied under their current digests, and its catalog must equal
   that of a reference database migrated to exactly k (relations, columns,
   constraints, indexes, functions, triggers, privileges and row counts; at
   k = 0 either an empty database or one holding only the migration record).
   Migrating again must reach the code's version with the catalog of a clean
   migration. Which versions the kills reach is recorded, not required.
3. **Acknowledged commits**: a writer commits synthetic notes through the
   committer and records each acknowledged request (after ``commit`` returns)
   with its result identity, result and commit position in an fsync'ed side
   file; the postmaster is killed mid-load. After restart, for every
   acknowledged request: its idempotency row names the acknowledged result
   record, that record decrypts to the acknowledged result, its event exists,
   and commit positions increase in acknowledgement order.

Synthetic data only; everything is written under WORK_DIR. The cluster listens
only on a Unix-domain socket (SOCKET_DIR must be short: 107-byte limit).

Usage: python -I p1_migrations.py PG_BIN_DIR WORK_DIR SOCKET_DIR REPO_SRC [ROUNDS]
"""
import getpass, hashlib, json, os, random, signal, subprocess, sys, time

BIN, WORK, SOCK, SRC = sys.argv[1:5]
ROUNDS = int(sys.argv[5]) if len(sys.argv) > 5 else 5
sys.path.insert(0, SRC)

import psycopg  # noqa: E402
import psycopg.sql  # noqa: E402

from upms import bootstrap, crypto  # noqa: E402
from upms.db import migrate  # noqa: E402

DATA = os.path.join(WORK, "pgdata")
USER = getpass.getuser()


def run(*a):
    return subprocess.run([os.path.join(BIN, a[0]), *a[1:]], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def dsn(db="postgres", user=USER):
    return f"host={SOCK} dbname={db} user={user}"


def start():
    t = time.monotonic()
    run("pg_ctl", "-D", DATA, "-w", "-l", os.path.join(WORK, "pg.log"), "-o",
        f"-c listen_addresses='' -c unix_socket_directories={SOCK} -c wal_level=replica"
        " -c synchronous_commit=on -c fsync=on", "start")
    return round(time.monotonic() - t, 2)


def postmaster_pid():
    with open(os.path.join(DATA, "postmaster.pid")) as f:
        return int(f.readline())


def kill9():
    os.kill(postmaster_pid(), signal.SIGKILL)
    # Children of a killed postmaster exit on their own; give them time, then
    # restart (crash recovery replays the WAL), as p1_storage.py does.
    time.sleep(1.0)


def create_db(name):
    with psycopg.connect(dsn(), autocommit=True) as c:
        c.execute(f'CREATE DATABASE "{name}"')


def state(db):
    with psycopg.connect(dsn(db)) as c:
        ver = migrate.current_version(c)
        has_schema = c.execute("SELECT count(*) FROM pg_namespace WHERE nspname IN"
                               " ('canonical', 'serving', 'upms_meta')").fetchone()[0]
    return ver, has_schema


# The catalog of every non-system schema, as text, without object identifiers.
CATALOG_QUERIES = (
    ("relations", "SELECT n.nspname, c.relname, c.relkind, coalesce(c.relacl::text, '')"
                  " FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
                  " WHERE {ns} ORDER BY 1, 2"),
    ("columns", "SELECT table_schema, table_name, column_name, data_type, is_nullable,"
                " coalesce(column_default, '') FROM information_schema.columns"
                " WHERE table_schema IN (SELECT nspname FROM pg_namespace n WHERE {ns}) ORDER BY 1, 2, 3"),
    ("constraints", "SELECT n.nspname, t.relname, co.conname, pg_get_constraintdef(co.oid)"
                    " FROM pg_constraint co JOIN pg_class t ON t.oid = co.conrelid"
                    " JOIN pg_namespace n ON n.oid = t.relnamespace WHERE {ns} ORDER BY 1, 2, 3"),
    ("indexes", "SELECT schemaname, tablename, indexname, indexdef FROM pg_indexes"
                " WHERE schemaname IN (SELECT nspname FROM pg_namespace n WHERE {ns}) ORDER BY 1, 2, 3"),
    ("functions", "SELECT n.nspname, p.proname, md5(pg_get_functiondef(p.oid)), coalesce(p.proacl::text, '')"
                  " FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
                  " WHERE {ns} AND p.prokind IN ('f', 'p') ORDER BY 1, 2, 3"),
    ("column_privileges", "SELECT n.nspname, c.relname, a.attname, a.attacl::text"
                          " FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid"
                          " JOIN pg_namespace n ON n.oid = c.relnamespace"
                          " WHERE {ns} AND a.attacl IS NOT NULL AND NOT a.attisdropped ORDER BY 1, 2, 3"),
    ("triggers", "SELECT n.nspname, c.relname, t.tgname, pg_get_triggerdef(t.oid), t.tgenabled"
                 " FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid"
                 " JOIN pg_namespace n ON n.oid = c.relnamespace WHERE {ns} AND NOT t.tgisinternal ORDER BY 1, 2, 3"),
    # Internal (constraint enforcement) triggers are named by object identifiers, so they are
    # counted by table, function and enabled state instead of by name.
    ("internal_triggers", "SELECT n.nspname, c.relname, p.proname, t.tgenabled, count(*)"
                          " FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid"
                          " JOIN pg_namespace n ON n.oid = c.relnamespace JOIN pg_proc p ON p.oid = t.tgfoid"
                          " WHERE {ns} AND t.tgisinternal GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 3, 4"),
    ("schemas", "SELECT n.nspname, pg_get_userbyid(n.nspowner), coalesce(n.nspacl::text, '')"
                " FROM pg_namespace n WHERE {ns} ORDER BY 1"),
    ("default_privileges", "SELECT coalesce(n.nspname, ''), d.defaclobjtype, d.defaclacl::text"
                           " FROM pg_default_acl d LEFT JOIN pg_namespace n ON n.oid = d.defaclnamespace"
                           " ORDER BY 1, 2, 3"),
    ("extensions", "SELECT extname, extversion FROM pg_extension ORDER BY 1"),
)
SYSTEM_NS = "n.nspname NOT LIKE 'pg\\_%' AND n.nspname <> 'information_schema'"


def catalog(db):
    """A digest of a selected projection of the database's catalog (CATALOG_QUERIES) and of
    each table's row count. Equal digests mean equal projections, not equal databases."""
    parts = {}
    with psycopg.connect(dsn(db)) as c:
        for name, q in CATALOG_QUERIES:
            parts[name] = [list(map(str, r)) for r in c.execute(q.format(ns=SYSTEM_NS)).fetchall()]
        tables = [r for r in parts["relations"] if r[2] in ("r", "p")]
        parts["row_counts"] = [[sch, rel, str(c.execute(
            psycopg.sql.SQL("SELECT count(*) FROM {}.{}").format(
                psycopg.sql.Identifier(sch), psycopg.sql.Identifier(rel))).fetchone()[0])]
            for sch, rel, _k, _a in tables]
    blob = json.dumps(parts, sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()


def recorded_versions(db):
    """The versions recorded as applied, after checking every recorded digest is current."""
    with psycopg.connect(dsn(db)) as c:
        migrate.current_version(c)       # raises schema_unsupported on an unknown or changed step
        if not c.execute("SELECT to_regclass('upms_migration.record') IS NOT NULL").fetchone()[0]:
            return [], []
        rows = c.execute("SELECT version, state FROM upms_migration.record ORDER BY version").fetchall()
    return [v for v, s in rows if s == "applied"], [v for v, s in rows if s != "applied"]


MIGRATE_CHILD = """
import sys; sys.path.insert(0, sys.argv[1])
from upms.db import migrate
migrate.migrate(sys.argv[2])
"""

WRITER_CHILD = """
import json, os, sys; sys.path.insert(0, sys.argv[1])
from upms import crypto
from upms.committer import Committer
from upms.ids import new_id
dsn, ack_path, ids_path, keys = sys.argv[2:6]
ids = json.load(open(ids_path))
c = Committer(dsn, ids["tenant"], crypto.LocalKeyStore(keys), bytes.fromhex(ids["request_key"]),
              lease_seconds=2)
c.acquire()
def note(t):
    rev = new_id()
    t.insert("record", {"revision_id": rev, "logical_id": new_id(), "kind": "event",
             "home_scope": ids["scope"], "owner": ids["owner"], "schema_version": 1,
             "source_classes": ["A"]})
    t.insert("event", {"revision_id": rev, "channel": "direct_entry",
             "witness_principal": ids["owner"], "source_namespace": "p1",
             "observed_at": t.committed_at, "observed_precision": "exact",
             "payload_ref": "obj/" + rev, "payload_bytes": 0, "declarations_state": "not_required"})
    t.advance_epoch(ids["scope"]); t.outbox("event_committed", [rev])
    return {"revision_id": rev}
fd = os.open(ack_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
while True:
    rid = new_id()
    try:
        r = c.commit(principal=ids["owner"], request_id=rid, operation="capture_direct",
                     logical_args={"n": rid}, result_scope=ids["scope"],
                     authorize=lambda t: None, apply=note)
    except Exception as e:
        import psycopg
        kind = "server_gone" if isinstance(e, psycopg.OperationalError) else "other"
        print("writer_exit", kind, type(e).__name__); break
    os.write(fd, (json.dumps([rid, r.result["revision_id"], r.result_id, r.position, r.result])
                  + "\\n").encode()); os.fsync(fd)
"""


def main():
    os.makedirs(WORK, exist_ok=True)
    out = {"versions": {}, "migration": {}, "interrupted_migration": [], "crash_rounds": []}
    out["versions"]["postgres"] = run("postgres", "-V").stdout.strip()
    out["versions"]["psycopg"] = psycopg.__version__
    out["versions"]["code_schema_version"] = migrate.CODE_VERSION
    out["versions"]["migration_digests"] = {m.version: m.digest() for m in migrate.MIGRATIONS}
    t = time.monotonic()
    run("initdb", "-D", DATA, "--data-checksums", "-A", "peer", "-E", "UTF8", "--locale=C", "-U", USER)
    out["initdb_s"] = round(time.monotonic() - t, 2)
    out["start_s"] = start()
    with psycopg.connect(dsn()) as c:
        out["settings"] = {k: c.execute(f"SHOW {k}").fetchone()[0] for k in
                           ("data_checksums", "wal_level", "synchronous_commit", "fsync",
                            "listen_addresses")}

    # 1. migrate an empty database
    create_db("upms")
    t = time.monotonic()
    rep = migrate.migrate(dsn("upms"))
    out["migration"] = {"applied": rep.applied, "version": rep.version,
                        "seconds": round(time.monotonic() - t, 2),
                        "rerun_applied": migrate.migrate(dsn("upms")).applied}

    # Reference catalogs: an empty database, the migration record alone, and
    # each version k migrated from empty with exactly the first k migrations.
    create_db("ref_empty")
    refs = {0: {catalog("ref_empty")}}
    for k in range(0, migrate.CODE_VERSION + 1):
        create_db(f"ref{k}")
        migrate.migrate(dsn(f"ref{k}"), migrate.MIGRATIONS[:k])
        refs.setdefault(k, set()).add(catalog(f"ref{k}"))
    clean = catalog("upms")
    out["migration"]["clean_equals_reference"] = refs[migrate.CODE_VERSION] == {clean}
    # The comparison can tell the states apart: two forms at 0, one per version after.
    all_refs = [d for k in sorted(refs) for d in sorted(refs[k])]
    out["migration"]["reference_catalogs"] = {k: len(refs[k]) for k in sorted(refs)}
    out["migration"]["reference_catalogs_distinct"] = (len(set(all_refs)) == len(all_refs)
                                                      == migrate.CODE_VERSION + 2)

    # 2. interrupted migrations
    rng = random.Random(20261108)
    for i in range(ROUNDS):
        db = f"mig{i}"
        create_db(db)
        delay = rng.uniform(0.0, max(0.05, out["migration"]["seconds"]))
        child = subprocess.Popen([sys.executable, "-I", "-c", MIGRATE_CHILD, SRC, dsn(db)],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        time.sleep(delay)
        kill9()
        _o, err = child.communicate()
        # The exception's type only (its message could name local paths).
        last = err.strip().splitlines()[-1] if err.strip() else ""
        out_round = {"round": i, "kill_after_s": round(delay, 3), "child_rc": child.returncode,
                     "child_error": last.split(":", 1)[0] if last else ""}
        start()
        ver, schemas = state(db)
        applied, unfinished = recorded_versions(db)
        out_round["after_restart"] = {"version": ver, "upms_schemas": schemas,
                                      "applied": applied, "unfinished": unfinished}
        out_round["consistent"] = (0 <= ver <= migrate.CODE_VERSION and not unfinished
                                   and applied == list(range(1, ver + 1))
                                   and catalog(db) in refs[ver])
        out_round["remigrated_version"] = migrate.migrate(dsn(db)).version
        out_round["remigrated_equals_clean"] = catalog(db) == clean
        out["interrupted_migration"].append(out_round)

    # 3. acknowledged commits survive postmaster kills
    keys = os.path.join(WORK, "scope_keys.json")
    from upms.committer import Committer
    # Peer authentication maps only the OS user; the committer runs as that
    # user with its role set to upms_core, so its writes use upms_core's grants.
    with psycopg.connect(dsn("upms"), autocommit=True) as c:
        c.execute("GRANT upms_core TO CURRENT_USER")
    core = dsn("upms") + " options=-crole=upms_core"
    request_key = os.urandom(32)
    cm = Committer(core, "p1-tenant", crypto.LocalKeyStore(keys), request_key, lease_seconds=2)
    cm.acquire()
    ids = bootstrap.init_tenant(cm, server_key=os.urandom(32), owner_credential=os.urandom(32),
                                service_credentials={s: os.urandom(32) for s in bootstrap.SERVICES},
                                quota_bytes=1 << 30)
    cm.close()
    ids["tenant"] = "p1-tenant"
    ids["request_key"] = request_key.hex()      # synthetic, under WORK_DIR only
    ids_path = os.path.join(WORK, "ids.json")
    with open(ids_path, "w") as f:
        json.dump(ids, f)
    ack = os.path.join(WORK, "acked.jsonl")
    for i in range(ROUNDS):
        time.sleep(2.2)              # the previous writer's lease expires
        w = subprocess.Popen([sys.executable, "-I", "-c", WRITER_CHILD, SRC, core, ack, ids_path, keys],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        time.sleep(rng.uniform(1.0, 2.5))
        kill9()
        wout, _ = w.communicate(timeout=60)
        start()
        acked = [json.loads(line) for line in open(ack)]
        prev = out["crash_rounds"][-1]["acknowledged_total"] if out["crash_rounds"] else 0
        reader = Committer(core, "p1-tenant", crypto.LocalKeyStore(keys), request_key)
        with psycopg.connect(core) as c:
            rows = {bytes(r[0]).hex(): (r[1], r[2]) for r in c.execute(
                "SELECT request_ref, result_ref, commit_position FROM canonical.idempotency"
                " WHERE tenant_id = 'p1-tenant'").fetchall()}
            events = {r[0] for r in c.execute("SELECT revision_id FROM canonical.event").fetchall()}
            missing = wrong_result_ref = wrong_position = result_mismatch = 0
            for rid, rev, result_id, position, result in acked:
                row = rows.get(reader.binding(ids["owner"], rid, "capture_direct", {})["request_ref"])
                if row is None:
                    missing += 1
                    continue
                if row[0] != result_id:
                    wrong_result_ref += 1
                    continue
                if row[1] != position:
                    wrong_position += 1
                if reader.open_result(c, result_id) != result:
                    result_mismatch += 1
            acked_positions = [a[3] for a in acked]
        out["crash_rounds"].append({
            "round": i, "acknowledged_total": len(acked), "acknowledged_this_round": len(acked) - prev,
            "writer_exit": wout.strip().splitlines()[-1] if wout.strip() else "",
            "missing_after_recovery": missing,
            "result_ref_differs": wrong_result_ref,
            "position_differs": wrong_position,
            "result_differs_from_acknowledged": result_mismatch,
            "acked_event_missing": sum(1 for a in acked if a[1] not in events),
            "positions_increase_in_ack_order": all(x < y for x, y in zip(acked_positions,
                                                                          acked_positions[1:]))})
    run("pg_ctl", "-D", DATA, "-w", "-m", "fast", "stop")
    chk = subprocess.run([os.path.join(BIN, "pg_checksums"), "--check", "-D", DATA],
                         capture_output=True, text=True)
    out["checksums"] = {"rc": chk.returncode, "output": chk.stdout.strip()[-400:]}
    out["verdict"] = {
        # A crash round counts only if the writer made progress and stopped
        # because the server died, not because of its own error.
        "all_crash_rounds_valid": all(r["acknowledged_this_round"] > 0
                                      and r["writer_exit"].startswith("writer_exit server_gone")
                                      for r in out["crash_rounds"]),
        "checksums_ok": chk.returncode == 0,
        "migrations_apply": out["migration"]["version"] == migrate.CODE_VERSION,
        "clean_migration_equals_reference": out["migration"]["clean_equals_reference"],
        "reference_catalogs_distinct": out["migration"]["reference_catalogs_distinct"],
        "interrupted_migrations_consistent": all(r["consistent"]
                                                 and r["remigrated_version"] == migrate.CODE_VERSION
                                                 and r["remigrated_equals_clean"]
                                                 for r in out["interrupted_migration"]),
        "no_acknowledged_commit_lost": all(r["missing_after_recovery"] == 0 and r["acked_event_missing"] == 0
                                           for r in out["crash_rounds"]),
        "recovered_results_equal_acknowledged": all(
            r["result_ref_differs"] == 0 and r["position_differs"] == 0
            and r["result_differs_from_acknowledged"] == 0 for r in out["crash_rounds"]),
        "positions_increase_in_ack_order": all(r["positions_increase_in_ack_order"]
                                               for r in out["crash_rounds"]),
    }
    out["versions_reached_by_kills"] = sorted({r["after_restart"]["version"]
                                               for r in out["interrupted_migration"]})
    # Exit status alone does not show where a kill landed (F-G0P1-03). A round recovered below
    # the code's version shows that the kill came before the last migration committed.
    out["migration_children_nonzero_exit"] = sum(1 for r in out["interrupted_migration"] if r["child_rc"] != 0)
    out["rounds_recovered_below_code_version"] = sum(
        1 for r in out["interrupted_migration"] if r["after_restart"]["version"] < migrate.CODE_VERSION)
    out["limits"] = {
        "kills": "postmaster SIGKILL only: no power loss, operating-system crash or storage fault",
        "kill_points": "kill times are drawn at random over the clean migration's duration; which versions"
                       " they reach is recorded, not required, so a kill inside a given migration may not occur",
        "catalog": "equality is of a selected catalog projection and table row counts (relations with"
                   " their privileges, columns, column privileges, constraints, indexes, functions with their"
                   " privileges, named triggers with their enabled state, internal triggers counted by table,"
                   " function and enabled state, schemas, default privileges, extensions), not of the databases:"
                   " roles (cluster-wide), effective privileges through role membership, sequence and identity"
                   " state, row contents, statistics and physical layout are not compared. The references are"
                   " built by the same migrator under test",
        "interruption": "a nonzero child exit does not show that a kill landed inside a migration transaction"
                        " (it may land after the last commit, or the child may fail before migrating; only the"
                        " exception's type is kept). rounds_recovered_below_code_version counts the rounds that"
                        " show the kill came before the last migration committed; zero such rounds is a"
                        " coverage gap, not a pass of interruption",
        "allocation": "no allocated volume or quota is exercised (profile 3.4: upmsd's own disk admission)",
        "schema": "empty databases only: no migration of a populated earlier-version database",
        "oracle": "the catalog digest's power to tell states apart is checked only on the reference"
                  " databases (reference_catalogs_distinct), not by an injected partial migration",
    }
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
