"""Provisional Amendment 23 evidence, with one record per live archive."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import time

from psycopg.types.json import Jsonb

from .db.serving import connect

LIST_AGE = 300
READ_AGE = 30 * 86400
INTERVAL = 60
BOOT = Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def elapsed():
    return time.clock_gettime(time.CLOCK_BOOTTIME)


def age(stamp, now, basis):
    if not stamp or now is None or (at := datetime.fromisoformat(stamp[1])) > now:
        return float("inf")
    if stamp[2] == BOOT:
        seconds = elapsed() - stamp[3]
    elif basis and basis[0] == BOOT and basis[1]:
        first_wall = datetime.fromisoformat(basis[1])
        since_start = elapsed() - basis[2]
        if at > first_wall or since_start < 0:
            return float("inf")
        seconds = (first_wall - at).total_seconds() + since_start
    else:
        return float("inf")
    return seconds if seconds >= 0 else float("inf")


def epoch(conn, tenant, settings):
    """The current uninterrupted configuration of this place."""
    from .backup import _binding

    binding = _binding(settings)
    start = None
    for rev, targets in conn.execute(
        "SELECT revision_no, targets FROM canonical.backup_config WHERE tenant_id=%s ORDER BY revision_no DESC",
        (tenant,),
    ):
        if not any(t["target_id"] == settings["target_id"] and _binding(t) == binding for t in targets):
            break
        start = rev
    if start is None:
        return None
    restored = conn.execute("SELECT restore_id FROM canonical.restore_record WHERE tenant_id=%s"
                            " ORDER BY commit_position DESC LIMIT 1", (tenant,)).fetchone()
    return [start, restored[0] if restored else None]


def doubt_time(conn, tenant, generation, reason):
    if reason == "instance_restored":
        sql, key = "SELECT committed_at FROM canonical.restore_record WHERE tenant_id=%s AND restore_id=%s", generation[1]
    else:
        sql, key = "SELECT committed_at FROM canonical.backup_config WHERE tenant_id=%s AND revision_no=%s", generation[0]
    at, = conn.execute(sql, (tenant, key)).fetchone()
    return at.astimezone(timezone.utc).isoformat()


@contextmanager
def transaction(dsn, tenant):
    # This instance-local evidence must be durable even while the standby is away.
    with connect(dsn, options="-c synchronous_commit=local") as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", ("archive-looks:" + tenant,))
        yield conn


def files(conn, tenant, ids):
    return dict(conn.execute("SELECT subject,data FROM upms_meta.archive_look"
                             " WHERE tenant=%s AND subject=ANY(%s)", (tenant, list(ids)))) if ids else {}


def update(conn, tenant, bid, delta):
    conn.execute("UPDATE upms_meta.archive_look SET data=data || %s WHERE tenant=%s AND subject=%s",
                 (Jsonb(delta), tenant, bid))


def proved(conn, writer, copies, records, *, head=None):
    """Authenticate only the recorded operation and decision for each candidate."""
    from .backup import Publication, _same_archive_cut
    from .recovery_log import CopyUnavailable, LogError

    log = writer.ops.log
    frontier = log.frontier
    if head is None:
        if frontier is None:
            return {}
        head = frontier[0]
    result = {}
    for copy in copies:
        bid = copy["backup_id"]
        saved = records.get(bid, {}).get("proof")
        if not saved or copy["current_at"] is None:
            continue
        op, op_hash, decision, decision_hash, result_id, seal = saved
        if decision > head:
            continue
        try:
            publication, commit = log.entry(op), log.entry(decision)
            if publication is None or commit is None or (publication.digest, commit.digest) != (op_hash, decision_hash):
                continue
        except (LogError, CopyUnavailable):
            continue
        state = publication.body["replayable_state"]
        if not _same_archive_cut(state, copy):
            continue
        if conn.execute(
            "SELECT 1 FROM canonical.idempotency i JOIN canonical.result_record r ON r.result_id=i.result_ref"
            " WHERE i.tenant_id=%s AND i.log_position=%s AND r.result_id=%s"
            " AND i.commit_position=r.commit_position AND i.outcome='committed' AND r.outcome='committed'"
            " AND r.missing_since_restore IS NULL AND encode(sha256(r.sealed),'hex')=%s",
            (writer.tenant_id, op, result_id, seal),
        ).fetchone():
            result[bid] = Publication(copy, datetime.fromisoformat(state["time"]), state.get("publication"))
    return result


def register(conn, tenant, bid, name, place, witness, origin=None, *, landed=False, proof=None):
    conn.execute("INSERT INTO upms_meta.archive_look VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                 (tenant, bid, Jsonb(dict(name=name, place=place, witness=witness, origin=origin,
                                         landed=landed, proof=proof))))


def order(conn):
    return conn.execute("SELECT nextval('upms_meta.archive_look_order')").fetchone()[0]


def enter(conn, tenant, kind, target, generation, scope, now):
    slot = {"read": "open", "kept": "kept"}.get(kind)
    if slot:
        bid, = scope
        if files(conn, tenant, scope)[bid].get(slot):
            return None
    look = [kind, target, generation, [order(conn), now.isoformat(), BOOT, elapsed()], scope]
    if slot:
        update(conn, tenant, bid, {slot: look})
    return look


def start(dsn, tenant, wall_clock):
    """Persist the first basis before settling reads, even if settlement later rolls back."""
    try:
        wall = wall_clock()
    except (OSError, OverflowError):
        wall = None
    began = [BOOT, wall.isoformat() if wall is not None else None, elapsed()]
    with transaction(dsn, tenant) as conn:
        basis = files(conn, tenant, [""]).get("", {}).get("basis")
        if not basis or basis[0] != BOOT:
            basis = began
        conn.execute("INSERT INTO upms_meta.archive_look VALUES (%s,'',%s)"
                     " ON CONFLICT (tenant,subject) DO UPDATE SET data=excluded.data",
                     (tenant, Jsonb({"floor": order(conn), "basis": basis})))


def settle(conn, tenant, now):
    for opened, kept in conn.execute("SELECT data->'open', data->'kept' FROM upms_meta.archive_look WHERE tenant=%s"
                                     " AND (data->>'open' IS NOT NULL OR data->>'kept' IS NOT NULL)", (tenant,)):
        for look in (opened, kept):
            if look:
                close(conn, tenant, look, {"status": "given_up"}, now)


def prune(conn, tenant):
    conn.execute("DELETE FROM upms_meta.archive_look a WHERE tenant=%s AND subject<>'' AND NOT EXISTS ("
                 " SELECT 1 FROM canonical.backup_inventory i WHERE i.tenant_id=a.tenant AND i.backup_id=a.subject"
                 " AND i.exit_basis IS NULL AND i.attempt IS DISTINCT FROM 'failed')", (tenant,))


def _epoch_ids(saved):
    return saved[::2] if saved and len(saved) == 4 else saved


def state(data, generation):
    if _epoch_ids(data.get("epoch")) == generation:
        return data.get("checks", {})
    prior = _epoch_ids(data.get("epoch", data.get("origin")))
    if prior != generation and (prior or generation[1]):
        reset = generation[1] and (not prior or prior[1] != generation[1])
        return {"doubt": [0, None,
                          "instance_restored" if reset else "target_reconfigured"]}
    return {}


def close(conn, tenant, look, outcome, now):
    from .backup import current_config

    kind, target, generation, stamp, scope = look
    generation = _epoch_ids(generation)
    if kind == "list" and stamp[0] <= files(conn, tenant, [""]).get("", {}).get("floor", 0):
        return
    cfg = current_config(conn, tenant) or {}
    settings = next((t for t in cfg.get("targets", []) if t["target_id"] == target), None)
    current = settings is not None and epoch(conn, tenant, settings) == generation
    closed = order(conn)
    for bid, data in files(conn, tenant, scope).items():
        slot = {"read": "open", "kept": "kept"}.get(kind)
        delta = {slot: None} if slot else {}
        if slot and data.get(slot) != look:
            continue
        if not current:
            if delta:
                update(conn, tenant, bid, delta)
            continue
        checks = state(data, generation)
        if kind == "list":
            if stamp[0] <= checks.get("last_list", 0):
                continue
            checks["last_list"] = stamp[0]
        compared = outcome
        if outcome.get("folder_missing") and settings["class"] != "remote" and (data["place"] or (None,))[0] == "inode":
            compared = {**outcome, "place": data["place"]}
        result, reason, listed = compare(kind, compared, data, scope[bid])
        doubt = checks.get("doubt")
        if result in ("bad", "given_up"):
            checks.pop("read", None)
            checks.pop("list", None)
            checks["doubt"] = [closed, now.isoformat() if now is not None else None, reason]
            if result == "bad":
                checks["bad"] = [now.isoformat(), reason]
        elif result == "failed":
            checks["failed"] = [stamp[1], reason]
        elif result == "good":
            fact = "read" if kind == "kept" and reason == "stream" else kind
            if (fact != "kept" and (not doubt or stamp[0] > doubt[0])
                    and stamp[0] > checks.get(fact, [[0]])[0][0]):
                checks[fact] = [stamp, reason]
                if fact == "read":
                    checks.pop("retry", None)
        if listed is not None and listed != checks.get("listed"):
            checks["listed"] = listed
            checks.pop("retry", None)
        if kind != "list" and result in ("bad", "failed"):
            delay = checks.get("retry", [None, None, INTERVAL])[2]
            checks["retry"] = [BOOT, elapsed(), min(86400, 2 * delay)]
        if "read" in checks and "list" in checks:
            checks.pop("doubt", None)
            checks.pop("bad", None)
        update(conn, tenant, bid, {**delta, "epoch": generation, "checks": checks})


def compare(kind, outcome, data, definite):
    if outcome.get("status") == "given_up":
        return "given_up", "interrupted", None
    if not definite:
        return "failed", "final_name_order_unclear", None
    if "error" in outcome:
        return "failed", outcome["error"], None
    if (not data["place"] or data["place"][0] == "unresolved"
            or tuple(data["place"]) != tuple(outcome["place"] or ())):
        return "failed", "publication_place_unproved", None
    witness = data["witness"]
    if kind != "list":
        if not witness:
            return "failed", "publication_digest_unavailable", None
        status = outcome["status"]
        return ("good", status, None) if status in ("stream", "digest") else (
            ("bad", status, None) if status in ("missing", "mismatch") else ("failed", status, None)
        )
    facts = outcome["listing"].get(data["name"], [])
    if facts is None:
        return "failed", "listing_incomplete", None
    if not facts:
        return "bad", "missing", facts
    if not witness:
        return "failed", "publication_digest_unavailable", None
    size, digest = facts
    if size != witness["size"]:
        return "bad", "size_mismatch", facts
    if digest is not None and digest != witness["sha256"]:
        return "bad", "sha256_mismatch", facts
    return "good", "listed", facts


def view(checks, expected, now, basis=None):
    read, listed = (checks.get(kind, [None, None]) for kind in ("read", "list"))
    checks_out = {"read_at": read[0][1] if expected and read[0] else None,
                  "read_kind": read[1] if expected else None,
                  "listed_at": listed[0][1] if expected and listed[0] else None,
                  "doubt": checks["doubt"][1:] if "doubt" in checks else None,
                  "last_failed_look": checks.get("failed"),
                  "last_bad_look": checks.get("bad"),
                  "check_reason": None if expected else "publication_digest_unavailable"}
    verified = expected and age(read[0], now, basis) <= READ_AGE and age(listed[0], now, basis) <= LIST_AGE
    status = "verified" if verified else "found_bad" if checks.get("bad") else "could_not_check"
    return {**checks_out, "check_state": status}


def due(checks, now, basis=None):
    read = checks.get("read", [None])[0]
    retry = checks.get("retry")
    if retry and retry[0] == BOOT and elapsed() - retry[1] < min(86400, retry[2]):
        return False
    return age(read, now, basis) >= READ_AGE - 86400
