"""Gate 0 probe P-9 (proxy): single-segment purge rewrite rate.

The D4 segment format does not exist before implementation, so this probe
measures a proxy: a PostgreSQL table of positional postings
(term, span, positions[], offsets[]) for one synthetic segment of SPANS spans,
rewritten into a new table without 1% of its spans (the purge targets), with
its index rebuilt, while a second connection ingests one event per second.

Reports postings rows, segment bytes, rewrite seconds and the implied rewrite
rate, from which the largest segment one rewrite can handle within the 24 h
live-surface target with a margin can be bounded. Synthetic data only.

Usage: python -I p9_purge_proxy.py PG_BIN_DIR WORK_DIR SOCKET_DIR [SPANS]
"""
import json, os, random, subprocess, sys, threading, time

import psycopg

BIN, WORK, SOCK = sys.argv[1], sys.argv[2], sys.argv[3]
SPANS = int(sys.argv[4]) if len(sys.argv) > 4 else 200_000
DATA = os.path.join(WORK, "pgdata")
VOCAB = ["w%05d" % i for i in range(30_000)]


def pg(*a):
    subprocess.run([os.path.join(BIN, a[0])] + list(a[1:]), check=True, capture_output=True, text=True)


def conn():
    return psycopg.connect(host=SOCK, dbname="postgres", user=os.environ.get("USER", "postgres"), autocommit=True)


def main():
    os.makedirs(WORK, exist_ok=True); os.makedirs(SOCK, mode=0o700, exist_ok=True)
    pg("initdb", "-D", DATA, "--data-checksums", "-E", "UTF8", "--locale=C.UTF-8", "-A", "peer")
    with open(os.path.join(DATA, "postgresql.conf"), "a") as f:
        f.write("\nlisten_addresses = ''\nunix_socket_directories = '%s'\nsynchronous_commit = on\nmaintenance_work_mem = '512MB'\nmax_wal_size = '4GB'\n" % SOCK)
    pg("pg_ctl", "-D", DATA, "-l", os.path.join(WORK, "pg.log"), "-w", "start")
    rnd = random.Random(1)
    rep = {"spans": SPANS}
    with conn() as c:
        c.execute("create table seg_old(term text, span bigint, positions int[], offsets int[])")
        c.execute("create table events(id bigserial primary key, body text)")
        t = time.perf_counter()
        with c.cursor().copy("copy seg_old(term, span, positions, offsets) from stdin") as cp:
            for s in range(SPANS):
                words = [VOCAB[min(int(rnd.paretovariate(1.1)) - 1, len(VOCAB) - 1)] for _ in range(60)]
                pos = {}
                for i, w in enumerate(words):
                    pos.setdefault(w, []).append(i)
                for w, ps in pos.items():
                    cp.write_row((w, s, ps, [p * 6 for p in ps]))
        c.execute("create index on seg_old(term, span)")
        rep["build_s"] = round(time.perf_counter() - t, 1)
        rows, size = c.execute("select count(*), pg_total_relation_size('seg_old') from seg_old").fetchone()
        rep["postings_rows"], rep["segment_bytes"] = rows, size
        targets = rnd.sample(range(SPANS), SPANS // 100)
        c.execute("create table purge_targets(span bigint primary key)")
        with c.cursor().copy("copy purge_targets(span) from stdin") as cp:
            for x in targets:
                cp.write_row((x,))
        c.execute("analyze")

    stop = threading.Event(); ingested = [0]; ing_lat = []

    def ingest():
        with conn() as ci:
            while not stop.is_set():
                t0 = time.perf_counter()
                ci.execute("insert into events(body) values (%s)", ("synthetic event " * 20,))
                ing_lat.append((time.perf_counter() - t0) * 1000)
                ingested[0] += 1
                stop.wait(1.0)

    th = threading.Thread(target=ingest); th.start()
    with conn() as c:
        t = time.perf_counter()
        with c.transaction():
            c.execute("create table seg_new as select o.* from seg_old o where not exists (select 1 from purge_targets p where p.span = o.span)")
            c.execute("create index on seg_new(term, span)")
            c.execute("alter table seg_old rename to seg_retired")
            c.execute("alter table seg_new rename to seg_old")
        c.execute("drop table seg_retired")
        rew = time.perf_counter() - t
        left = c.execute("select count(*) from seg_old o join purge_targets p on p.span = o.span").fetchone()[0]
    stop.set(); th.join()
    ing_lat.sort()
    rep.update({"rewrite_s": round(rew, 2), "rewrite_bytes_per_s": int(size / rew), "rewrite_spans_per_s": int(SPANS / rew),
                "target_postings_left": left, "ingested_during_rewrite": ingested[0],
                "ingest_latency_ms_max": round(ing_lat[-1], 2) if ing_lat else None,
                "spans_rewritable_in_2h_at_this_rate": int(SPANS / rew * 7200)})
    pg("pg_ctl", "-D", DATA, "-w", "-m", "fast", "stop")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
