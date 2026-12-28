"""The upgrade of an existing instance in one PostgreSQL transaction (D4 §5.4, Amendment 8, D-219).

``upgrade.py`` holds the locks and the private server; this module works on its sessions:

1. ``settle_mark``: an earlier attempt's mark is decided first (point 5).
2. ``plan``: the table admits the registry, every pending step is declared, and none can move a
   sequence (point 2).
3. ``fallback``: the newest proved publication and the store's view of the log, for the
   programs that hold the keys (``upgrade_fallback.py``), and what the owner is shown (point 3).
4. ``apply``: the mark, the steps, the comparison of the whole store and the commit (points 4 and 5).

The comparison reads every table outside ``serving`` twice. It keeps one count and one sum of row
digests per table, so it holds no rows in memory and needs no sort and no space on disk; its time grows
with the size of the store.
"""
from __future__ import annotations

import hashlib
import re

import psycopg

from . import backup, reconcile, upgrade_mark
from .db import migrate, schema_record
from .errors import UpmsError

FALLBACK_WARNING = (
    "A restore can lose work done after this time: records that the recovery log does not hold, and results,"
    " contents or keys of work that it does hold. A scope with an undecided operation can stay closed, and"
    " credentials are replaced. The archive opens with your recovery key. This does not show that the log is"
    " complete, and it does not prove that a restore succeeds.")
WAY = "Restore an archive whose steps this code admits (upms restore)."
_REGISTRY = "upms_migration.record"
_NAMED = 20                                             # differences named in one refusal


def refuse(reason: str, **fields) -> UpmsError:
    return UpmsError("schema_unsupported", reason=reason, **fields)


# ------------------------------------------------------------------ the mark (point 5)

def settle_mark(conn, cfg, cluster: str, *, give_up: bool = False, hook=lambda name: None) -> str | None:
    """Decide an earlier attempt's mark against the registry: ``completed``, ``given_up`` or ``old``
    (an attempt that never happened; its mark stands until a new one replaces it). None without a mark."""
    mark = upgrade_mark.read(cfg)
    if mark is None:
        if give_up:
            raise refuse("no_mark")
        return None
    if (mark["instance"], mark["cluster"]) != (cfg.tenant, cluster):
        raise refuse("mark_of_another_instance")
    recorded = migrate._recorded(conn)
    registry = {version: digest for version, (digest, *_) in recorded.items()}
    if any(state != "applied" for _, state, *_ in recorded.values()) or registry not in (mark["old"], mark["new"]):
        raise refuse("mark_mismatch")
    # The mark holds no names. A step of a later code is unknown here, and ``plan`` refuses it.
    if any(step.version in recorded and migrate.changed(step, recorded[step.version]) for step in migrate.MIGRATIONS):
        raise refuse("migration_definition_changed")
    if registry == mark["new"]:
        if give_up:
            raise refuse("upgrade_complete")
        upgrade_mark.remove(cfg, hook)
        return "completed"
    if give_up:
        upgrade_mark.remove(cfg, hook)
        return "given_up"
    return "old"


# ------------------------------------------------------------------ which plans (point 2)

def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z_][a-z0-9_$]*", text.lower()))


def _can_move(text: str, movers: set[str]) -> bool:
    # A statement built at run time can do anything.
    return bool(_words(text) & movers or re.search(r"\bexecute\b(?!\s+(function|procedure|on)\b)", text.lower()))


def _movers(conn) -> set[str]:
    """Words by which a step can move a sequence: the sequence functions, every sequence, the tables that
    draw from one, and the functions and triggers that lead to them."""
    movers = {"nextval", "setval", "restart"}
    movers.update(name for name, in conn.execute(
        "SELECT relname FROM pg_class WHERE relkind = 'S'"
        " UNION SELECT c.relname FROM pg_depend JOIN pg_class s ON s.oid = objid AND s.relkind = 'S'"
        " JOIN pg_class c ON c.oid = refobjid AND c.relkind IN ('r', 'p')"
        " WHERE classid = 'pg_class'::regclass AND refclassid = 'pg_class'::regclass"
        " UNION SELECT c.relname FROM pg_attrdef JOIN pg_class c ON c.oid = adrelid"
        " WHERE pg_get_expr(adbin, adrelid) LIKE '%nextval%'"))
    functions = conn.execute("SELECT proname, prosrc FROM pg_proc p JOIN pg_namespace n ON n.oid = pronamespace"
                             " WHERE nspname NOT IN ('pg_catalog', 'information_schema') AND prolang <> 13").fetchall()
    triggers = conn.execute("SELECT relname, proname FROM pg_trigger JOIN pg_class c ON c.oid = tgrelid"
                            " JOIN pg_proc p ON p.oid = tgfoid WHERE NOT tgisinternal").fetchall()
    while True:
        grown = ({name for name, source in functions if _can_move(source, movers)}
                 | {table for table, function in triggers if function in movers}) - movers
        if not grown:
            return movers
        movers |= grown


def plan(conn, cfg) -> dict | None:
    """The registry that this upgrade starts from, or None if there is nothing to do."""
    recorded = migrate._recorded(conn)
    verdict = migrate.admission(recorded, "upgrade")
    if verdict == migrate.REJECT:
        try:
            migrate._check_known(recorded, migrate.MIGRATIONS)
        except UpmsError as error:
            raise refuse(error.fields.get("reason", "unknown_step"), way=WAY,
                         schema_version=error.fields["schema_version"]) from None
        unfinished = [version for version, (_, state, *_) in recorded.items() if state != "applied"]
        raise refuse("registry_missing" if not recorded else "step_unfinished" if unfinished
                     else "registry_not_admitted", way=WAY)
    if conn.execute("SELECT 1 FROM upms_meta.tenant WHERE tenant_id = %s", (cfg.tenant,)).fetchone() is None:
        raise refuse("instance_mismatch")
    current = backup.current_config(conn, cfg.tenant)
    if current is not None and current["replica_enabled"]:
        # Resynchronizing is a state of an enabled replica.
        raise refuse("online_replica")
    if verdict == migrate.READ:
        return None
    movers = _movers(conn)
    for step in migrate.MIGRATIONS:
        if step.version in recorded:
            continue
        if step.kind != "ddl" or step.maintenance_sql is not None:
            raise refuse("step_outside_transaction", migration_version=step.version, way=WAY)
        if _can_move(step.definition().decode("utf-8"), movers):
            raise refuse("step_moves_sequence", migration_version=step.version, way=WAY)
        if migrate.ONE_TRANSACTION.get(step.version) != step.digest():
            raise refuse("step_not_declared", migration_version=step.version, way=WAY)
    return recorded


# ------------------------------------------------------------------ the fallback (point 3)

def fallback_log(conn, cfg) -> dict:
    outcomes = conn.execute(
        "SELECT log_position, outcome, result_ref, principal, encode(request_ref, 'hex'), encode(request_digest, 'hex'),"
        " operation FROM canonical.idempotency WHERE tenant_id = %s AND log_position IS NOT NULL"
        " ORDER BY log_position", (cfg.tenant,)).fetchall()
    operations = conn.execute("SELECT log_position FROM canonical.deletion WHERE tenant_id = %s"
                              " AND log_position IS NOT NULL ORDER BY 1", (cfg.tenant,)).fetchall()
    # A finished restore names the position it applied; one that waits names the head of the log it placed.
    applied, = conn.execute("SELECT coalesce(max(position), 0) FROM (SELECT log_position_applied AS position FROM"
                            " canonical.restore_record WHERE tenant_id = %(tenant)s UNION ALL SELECT log_head FROM"
                            " upms_meta.restore_state WHERE tenant_id = %(tenant)s) named", {"tenant": cfg.tenant}).fetchone()
    return {"outcomes": [list(r) for r in outcomes], "operations": [p for p, in operations], "head": applied}


def fallback_request(conn, cfg, entries, reader) -> dict:
    copies = backup.archive_copies(conn, cfg.tenant)
    proved = backup.publications(conn, cfg.tenant, copies, entries, reader, local_head=len(entries))
    eligible = [p for p in proved.values() if p.eligible]
    if not eligible:
        raise refuse("no_verified_archive")
    targets = reconcile.target_history(conn, cfg.tenant)
    newest = max(eligible, key=lambda p: (p.copy["cut"], p.copy["archive_id"])).copy
    archive_id, cut = newest["archive_id"], newest["cut"]
    return {"archive": {"archive_id": archive_id, "cut": cut, "cut_at": newest["cut_at"]},
            "copies": [[targets[c["target_id"]], c["name"], p.witness] for p in eligible
                       if (c := p.copy)["target_id"] in targets and (c["archive_id"], c["cut"]) == (archive_id, cut)]}


def offer(conn, cfg, request: dict) -> dict:
    """What the owner sees before confirming."""
    archive = request["archive"]
    last, = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (cfg.tenant,)).fetchone()
    if last < archive["cut"]:
        raise refuse("archive_ahead_of_store")
    return {"archive_id": archive["archive_id"], "time": archive["cut_at"], "cut": archive["cut"],
            "positions_after_cut": last - archive["cut"], "warning": FALLBACK_WARNING}


# ------------------------------------------------------------------ check, then commit (point 4)

def _pin(conn) -> None:
    """The session's own identity and output, whatever a step left behind; no policy hides a row."""
    conn.execute("SET SESSION AUTHORIZATION DEFAULT")
    conn.execute("RESET ROLE")
    for setting in ("row_security = off", "search_path = pg_catalog", "session_replication_role = origin",
                    "synchronous_commit = local", "TimeZone = 'UTC'", "DateStyle = 'ISO, YMD'", "IntervalStyle = postgres",
                    "extra_float_digits = 3", "bytea_output = hex"):
        conn.execute("SET LOCAL " + setting)


def _rows(conn, table: str, columns: list[str]) -> tuple[int, int]:
    """How many rows, and the sum of their digests: equal for the same rows in any order."""
    count = total = 0
    rest = b""
    with conn.cursor() as cursor, cursor.copy(f"COPY (SELECT {', '.join(columns)} FROM ONLY {table}) TO STDOUT") as copy:
        for block in copy:
            *lines, rest = (rest + bytes(block)).split(b"\n")      # COPY escapes a newline inside a value
            for line in lines:
                count += 1
                total += int.from_bytes(hashlib.sha256(line).digest())
    return count, total % (1 << 256)


def _relations(conn) -> tuple[dict[str, list[str]], list[str]]:
    """Every table outside ``serving`` but the registry, with its columns; and every sequence."""
    tables, sequences = {}, []
    for name, kind, columns in conn.execute(
            "SELECT c.oid::regclass::text, relkind::text, ARRAY(SELECT quote_ident(attname) FROM pg_attribute"
            " WHERE attrelid = c.oid AND attnum > 0 AND NOT attisdropped ORDER BY attnum)"
            " FROM pg_class c JOIN pg_namespace n ON n.oid = relnamespace WHERE relkind IN ('r', 'm', 'S')"
            " AND nspname NOT LIKE 'pg\\_%' AND nspname <> 'information_schema'"
            " AND (relkind = 'S' OR nspname <> 'serving') ORDER BY 1"):
        if kind == "S":
            sequences.append(name)
        elif name != _REGISTRY:
            tables[name] = columns
    return tables, sequences


def read_store(conn) -> dict:
    tables, sequences = _relations(conn)
    return {"tables": {name: (columns, _rows(conn, name, columns)) for name, columns in tables.items()},
            "sequences": {name: conn.execute(f"SELECT last_value, is_called FROM {name}").fetchone()
                          for name in sequences}}


def changed_tables(conn, before: dict) -> list[str]:
    """Tables with a row missing, new or changed in the columns that they had before."""
    tables, _ = _relations(conn)
    changed = [name for name, (columns, rows) in before["tables"].items()
               if name not in tables or not set(columns) <= set(tables[name]) or _rows(conn, name, columns) != rows]
    return sorted(changed + [name for name in tables.keys() - before["tables"].keys()
                             if conn.execute(f"SELECT 1 FROM ONLY {name} LIMIT 1").fetchone()])


def moved_sequences(conn, before: dict) -> list[str]:
    _, sequences = _relations(conn)
    return [name for name, position in before["sequences"].items() if name not in sequences
            or conn.execute(f"SELECT last_value, is_called FROM {name}").fetchone() != position]


def check(conn, before: dict, schema: dict[str, str]) -> None:
    """Point 4 after the last step. Each comparison ends the transaction by itself."""
    conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
    _pin(conn)
    registry = conn.execute(f"SELECT version, name, digest, state FROM {_REGISTRY} ORDER BY version").fetchall()
    if registry != [(m.version, m.name, m.digest(), "applied") for m in migrate.MIGRATIONS]:
        raise refuse("registry_not_current")
    if different := schema_record.differences(schema_record.describe(conn), schema):
        raise refuse("schema_difference", objects=different[:_NAMED], count=len(different))
    _pin(conn)
    if changed := changed_tables(conn, before):
        raise refuse("rows_changed", objects=changed[:_NAMED], count=len(changed))
    if moved := moved_sequences(conn, before):
        raise refuse("sequence_moved", objects=moved[:_NAMED], count=len(moved))


def _steps(conn, registry: dict, hook) -> migrate.Report:
    try:
        return migrate.migrate_connection(conn, hook=hook)
    except psycopg.Error as error:
        if conn.broken:
            raise
        done = migrate._recorded(conn)                  # the failed step was rolled back to its savepoint
        step = next(m.version for m in migrate.MIGRATIONS if m.version not in done)
        raise refuse("step_failed", migration_version=step, sqlstate=error.sqlstate) from None


def apply(conn, cfg, registry: dict, cluster: str, hook=lambda name: None) -> migrate.Report:
    """Write the mark, make every pending step, compare, commit and remove the mark.

    A failure before the commit leaves the old state and the mark: the owner gives the attempt up or
    runs the upgrade again."""
    schema = schema_record.recorded(conn)
    upgrade_mark.write(cfg, cluster=cluster, old={v: digest for v, (digest, *_) in registry.items()},
                       new={m.version: m.digest() for m in migrate.MIGRATIONS}, hook=hook)
    hook("upgrade.after_mark")
    with conn.transaction():
        _pin(conn)
        if migrate._recorded(conn) != registry:
            raise refuse("registry_changed")
        before = read_store(conn)
        report = _steps(conn, registry, hook)
        check(conn, before, schema)
        hook("upgrade.before_commit")
    hook("upgrade.after_commit")
    upgrade_mark.remove(cfg, hook)
    return report
