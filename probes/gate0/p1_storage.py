"""Gate 0 probe P-1: PostgreSQL 16 storage feasibility (profile 0.7 §6).

Initializes a cluster with data checksums, `wal_level=replica`, synchronous
commit and fsync on, listening only on a Unix-domain socket in the data
directory. Then, repeatedly: a writer process commits one synthetic event per
transaction and records each acknowledged id (after COMMIT returns) in an
fsync'ed side file; the probe kills the postmaster with SIGKILL mid-load,
restarts the cluster and checks that every acknowledged id is present.

Also records: initdb/startup time, commit latency (p50/p95) with synchronous
commit, and the on-disk size per stored payload byte for the synthetic table
(heap + TOAST + WAL), as an input to the capacity estimate. It does not run D4
schema migrations, which do not exist before implementation.

Usage: python -I p1_storage.py PG_BIN_DIR WORK_DIR SOCKET_DIR [ROUNDS]
SOCKET_DIR must be short: a Unix-domain socket path is limited to 107 bytes.
Only synthetic data is written, all under WORK_DIR.
"""
import json, os, random, signal, statistics, subprocess, sys, time

import psycopg

BIN, WORK = sys.argv[1], sys.argv[2]
SOCK = sys.argv[3]
ROUNDS = int(sys.argv[4]) if len(sys.argv) > 4 else 5
DATA = os.path.join(WORK, "pgdata")
ACK = os.path.join(WORK, "acked.txt")


def run(*a, **kw):
    return subprocess.run([os.path.join(BIN, a[0])] + list(a[1:]), check=True, capture_output=True, text=True, **kw)


def start():
    t = time.perf_counter()
    run("pg_ctl", "-D", DATA, "-l", os.path.join(WORK, "pg.log"), "-w", "start")
    return time.perf_counter() - t


def conn():
    return psycopg.connect(host=SOCK, dbname="postgres", user=os.environ.get("USER", "postgres"), autocommit=False)


def postmaster_pid():
    with open(os.path.join(DATA, "postmaster.pid")) as f:
        return int(f.readline())


WRITER = r'''
import os, sys, random, psycopg
sock, ack, start = sys.argv[1], sys.argv[2], int(sys.argv[3])
c = psycopg.connect(host=sock, dbname="postgres", user=os.environ.get("USER","postgres"))
f = open(ack, "a")
i = start
rnd = random.Random(i)
# Acknowledgement boundary: an id counts as acknowledged once COMMIT has
# returned AND the id is durable in the side file. An id whose COMMIT returned
# but whose side-file write did not complete is not counted; the writer's exit
# reason and its last attempted id are recorded so that this interval is visible.
reason = "unknown"
while True:
    payload = "".join(rnd.choice("abcdefghij klmnopqrstuvwxyz") for _ in range(400)) + " 中文样本"
    try:
        with c.transaction():
            c.execute("insert into probe_event(id, body) values (%s, %s)", (i, payload))
    except Exception as ex:
        reason = "commit_failed:" + type(ex).__name__
        break
    try:
        f.write("%d\n" % i); f.flush(); os.fsync(f.fileno())
    except Exception as ex:
        reason = "ack_write_failed:" + type(ex).__name__
        break
    i += 1
open(ack + ".exit", "w").write("%s %d\n" % (reason, i))
'''


def main():
    report = {"versions": {"postgres": run("postgres", "--version").stdout.strip(), "psycopg": psycopg.__version__}}
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(SOCK, mode=0o700, exist_ok=True)
    t = time.perf_counter()
    run("initdb", "-D", DATA, "--data-checksums", "-E", "UTF8", "--locale=C.UTF-8", "-A", "peer")
    report["initdb_s"] = round(time.perf_counter() - t, 2)
    with open(os.path.join(DATA, "postgresql.conf"), "a") as f:
        f.write("\nlisten_addresses = ''\nunix_socket_directories = '%s'\nunix_socket_permissions = 0700\n"
                "wal_level = replica\nsynchronous_commit = on\nfsync = on\nfull_page_writes = on\n" % SOCK)
    report["start_s"] = round(start(), 2)
    with conn() as c:
        c.execute("create table probe_event(id bigint primary key, body text not null)")
        c.commit()
        settings = {k: c.execute("show " + k).fetchone()[0] for k in ("data_checksums", "wal_level", "synchronous_commit", "fsync", "listen_addresses")}
    report["settings"] = settings

    # Commit latency with synchronous commit, single connection.
    lat = []
    with conn() as c:
        c.autocommit = True
        for i in range(500):
            t = time.perf_counter()
            c.execute("insert into probe_event(id, body) values (%s, %s)", (10_000_000 + i, "x" * 400))
            lat.append((time.perf_counter() - t) * 1000)
        c.execute("delete from probe_event where id >= 10000000")
    lat.sort()
    report["commit_latency_ms"] = {"p50": round(statistics.median(lat), 3), "p95": round(lat[int(0.95 * len(lat))], 3), "max": round(lat[-1], 3)}

    # Crash rounds.
    open(ACK, "w").close()
    rounds = []
    next_id = 0
    rnd = random.Random(7)
    for r in range(ROUNDS):
        w = subprocess.Popen([sys.executable, "-I", "-c", WRITER, SOCK, ACK, str(next_id)])
        time.sleep(rnd.uniform(1.0, 3.0))
        os.kill(postmaster_pid(), signal.SIGKILL)
        w.wait(timeout=30)
        exit_reason, last_attempt = open(ACK + ".exit").read().split()
        # Children of a killed postmaster exit on their own; wait for the pid file's
        # owner to be gone, then restart (crash recovery replays the WAL).
        time.sleep(1.0)
        rs = start()
        acked = [int(x) for x in open(ACK).read().split()]
        with conn() as c:
            present = {row[0] for row in c.execute("select id from probe_event")}
        missing = [i for i in acked if i not in present]
        extra = len(present - set(acked))
        new_acks = len(acked) - (rounds[-1]["acknowledged_total"] if rounds else 0)
        rounds.append({"round": r, "acknowledged_total": len(acked), "acknowledged_this_round": new_acks,
                       "writer_exit": exit_reason, "writer_last_attempted_id": int(last_attempt),
                       "writer_returncode": w.returncode, "missing_after_recovery": len(missing),
                       "unacknowledged_but_present": extra, "recovery_start_s": round(rs, 2)})
        next_id = max(present | set(acked)) + 1 if (present or acked) else 0
    report["crash_rounds"] = rounds
    # A round is valid only if the writer made progress and stopped because the
    # server died (a failed commit), not because of its own error.
    report["all_rounds_valid"] = all(x["acknowledged_this_round"] > 0 and x["writer_exit"].startswith("commit_failed") for x in rounds)

    # Checksum verification of the whole cluster, offline.
    run("pg_ctl", "-D", DATA, "-w", "-m", "fast", "stop")
    chk = subprocess.run([os.path.join(BIN, "pg_checksums"), "--check", "-D", DATA], capture_output=True, text=True)
    report["pg_checksums_check"] = {"rc": chk.returncode, "out": chk.stdout.strip().splitlines()[-3:]}
    start()

    # Footprint per payload byte.
    with conn() as c:
        n, payload = c.execute("select count(*), coalesce(sum(octet_length(body)),0) from probe_event").fetchone()
        rel = c.execute("select pg_total_relation_size('probe_event')").fetchone()[0]
        db = c.execute("select pg_database_size('postgres')").fetchone()[0]
    wal = sum(os.path.getsize(os.path.join(DATA, "pg_wal", f)) for f in os.listdir(os.path.join(DATA, "pg_wal")) if len(f) == 24)
    report["footprint"] = {"rows": n, "payload_bytes": payload, "table_total_bytes": rel, "database_bytes": db,
                           "table_bytes_per_payload_byte": round(rel / payload, 2) if payload else None, "pg_wal_bytes": wal}
    run("pg_ctl", "-D", DATA, "-w", "-m", "fast", "stop")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
