"""``upms upgrade`` as a child process of a test, with what the test arranges (JSON in ``UPGRADE_CASE``):

- ``hold``: [name, n]: print ``held`` and wait at the n-th time that the command reaches the point ``name``;
- ``pause``: a name: print ``held`` at that point and go on at SIGCONT;
- ``steps``: {version: SQL}: another definition of a step, declared harmless; ``undeclared``: versions without
  their declaration; ``maintenance``: versions that need work outside the transaction;
- ``later``: the description file of a schema with one more step;
- ``forget``: the last applied step is gone from the registry at the check before the commit;
- ``unread``: the process that looks at the fallback is not started.

With ``UPMS_PG_TCP=1``, for a sandbox without Unix sockets, the private server listens on 127.0.0.1 at a
free port, and only the transport of ``upgrade.Server`` differs.
"""
from contextlib import contextmanager, nullcontext
import functools
import json
import os
import signal
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from unittest import mock

import psycopg

from upms import cli, upgrade, upgrade_in_place
from upms.db import migrate, schema_record

from .pgcluster import _free_port

LATER = "SET LOCAL ROLE upms_owner; CREATE INDEX event_later ON canonical.event (tenant_id, channel); RESET ROLE;"


@contextmanager
def predecessor_looks():
    """Fixture drivers impersonating a pre-48 writer have no observation journal."""
    from upms import archive_ops, backup

    def reads_well(writer, cfg_target, target, kept, signing_public):
        # Keep the retention byte check when simulating the writer before
        # Amendment 23's durable observations.
        return writer._verify_present(target, kept.copy, kept.witness, signing_public)

    journal = mock.Mock()
    journal.transaction.side_effect = lambda *_: nullcontext()
    journal.files.return_value = journal.proved.return_value = {}
    journal.epoch.return_value = None
    with (mock.patch.object(backup, "archive_looks", journal),
          mock.patch.object(archive_ops, "archive_looks", journal),
          mock.patch.object(backup.Writer, "_reads_well", reads_well)):
        yield


def earlier_columns(lines):
    """Compare old columns and expose any unexpected values in newly added columns."""
    defaults = {
        b"upms_meta.restore_state": (b", proved_secondary)", b"\t\\N"),
        b"canonical.key_inventory": (b", destruction_checked_position)", b"\t\\N"),
        b"canonical.restore_record": (b", replacements_not_recovered)", b"\t[]"),
        b"canonical.span": (b", checkpoint_part)", b"\t\\N"),
        b"upms_meta.archive_staging": (b", cut_history)", b"\t\\N"),
    }
    added = b""
    for line in lines:
        if line.startswith(b"COPY "):
            table = line.split()[1]
            columns, added = defaults.get(table, (b"", b""))
            if table == b"canonical.backup_inventory":
                columns, added = b", cut_history, may_have_written)", b"\t\\N\tt"
                if b", secondary_target)" in line:
                    columns, added = b", cut_history, may_have_written, secondary_target)", b"\t\\N\tt\t\\N"
            if columns and columns in line:
                line = line.replace(columns, b")")
            else:
                added = b""
        elif line == b"\\.":
            added = b""
        elif added:
            line = line.removesuffix(added)
        yield line


def earlier_relations(conn):
    """Ignore newly added empty relations when comparing data across registries."""
    options = []
    if conn.execute("SELECT to_regclass('upms_meta.archive_look')").fetchone()[0] is not None:
        if not conn.execute("SELECT 1 FROM upms_meta.archive_look LIMIT 1").fetchone():
            options.append("--exclude-table=upms_meta.archive_look")
        if not conn.execute("SELECT is_called OR last_value <> 1 FROM upms_meta.archive_look_order").fetchone()[0]:
            options.append("--exclude-table=upms_meta.archive_look_order")
    for table in ("canonical.opening", "canonical.secondary_binding"):
        if conn.execute("SELECT to_regclass(%s)", (table,)).fetchone()[0] is not None:
            if not conn.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone():
                options.append(f"--exclude-table={table}")
    return options


@dataclass(frozen=True)
class Sql(migrate.Migration):
    text: str = ""

    def definition(self):
        return self.text.encode()


class TcpServer(upgrade.Server):
    def _listen(self):
        self.tcp = _free_port()
        return ({"listen_addresses": "127.0.0.1", "unix_socket_directories": "", "port": str(self.tcp)},
                f'host all "{self.user}" 127.0.0.1/32 trust')

    def _open(self, options):
        return psycopg.connect(host="127.0.0.1", port=self.tcp, dbname=self.cfg.database, user=self.user,
                               autocommit=True, options=options)

    def _peer(self, conn):
        backend = Path(f"/proc/{conn.info.backend_pid}/stat").read_text()
        return int(backend.rpartition(")")[2].split()[1])


def with_step(migrations, version, text, name="fixture"):
    old = next((m for m in migrations if m.version == version), None)
    step = Sql(version, old.name if old else name, "ddl", text=text)
    return tuple(sorted([m for m in migrations if m.version != version] + [step], key=lambda m: m.version))


def patches(case):
    if os.environ.get("UPMS_PG_TCP") == "1":
        yield mock.patch.object(upgrade, "Server", TcpServer)
    steps, declared = migrate.MIGRATIONS, dict(migrate.ONE_TRANSACTION)
    objects = json.loads((Path(schema_record.__file__).parent / schema_record.FILE).read_text())["objects"]
    for version, text in case.get("steps", {}).items():
        steps = with_step(steps, int(version), text)
        declared[int(version)] = next(m.digest() for m in steps if m.version == int(version))
    for version in case.get("undeclared", ()):
        del declared[version]
    for version in case.get("maintenance", ()):
        steps = tuple(replace(m, maintenance_sql="VACUUM") if m.version == version else m for m in steps)
    if "later" in case:
        yield mock.patch.object(migrate, "UPGRADE_FROM", migrate.UPGRADE_FROM | {frozenset(m.version for m in steps)})
        later_version = steps[-1].version + 1
        steps = with_step(steps, later_version, LATER)
        declared[later_version] = steps[-1].digest()
        objects = json.loads(Path(case["later"]).read_text())
        yield mock.patch.object(migrate, "CODE_VERSION", later_version)
    yield mock.patch.object(migrate, "MIGRATIONS", steps)
    yield mock.patch.object(migrate, "ONE_TRANSACTION", declared)
    yield mock.patch.object(schema_record, "recorded", lambda conn: objects)
    if case.get("forget"):
        real = upgrade_in_place.check

        def forgetful(conn, *args):
            conn.execute("DELETE FROM upms_migration.record WHERE version = %s", (migrate.CODE_VERSION,))
            return real(conn, *args)
        yield mock.patch.object(upgrade_in_place, "check", forgetful)
    if case.get("unread"):
        yield mock.patch("upms.upgrade_fallback.spawn", lambda *args: None)


def main():
    case = json.loads(os.environ.get("UPGRADE_CASE", "{}"))
    for patch in patches(case):
        patch.start()
    if "pause" in case:
        case["hold"] = [case["pause"], 1]
        signal.signal(signal.SIGCONT, lambda *_: None)
    if "hold" in case:
        name, number = case["hold"]
        times = iter(range(1, 1000))

        def hold(reached):
            if reached == name and next(times) == number:
                print("held", file=sys.stderr, flush=True)
                signal.pause()
        real = upgrade.upgrade
        upgrade.upgrade = functools.partial(lambda *args, hook, **options: real(*args, hook=hold, **options))
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
