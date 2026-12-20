"""Credential-free PostgreSQL 16 observations for the staged capture profile."""
from contextlib import ExitStack
from hashlib import sha256
import os

from . import canonical, upgrade
from .errors import UpmsError


def _file_settings(conn, cfg, data_fd: int | None, parse=None) -> dict[str, str]:
    # In PostgreSQL 16 the same message covers a pending restart and an invalid
    # value. Read it in a fixed locale and check ambiguous postmaster rows with
    # PostgreSQL's startup parser, without the maintenance GUC overrides.
    conn.execute("SET LOCAL lc_messages = 'C'")
    rows = conn.execute(
        'SELECT lower(f.name COLLATE "C"), f.setting, f.error, s.context'
        ' FROM pg_catalog.pg_file_settings f LEFT JOIN pg_catalog.pg_settings s'
        ' ON s.name = lower(f.name COLLATE "C") ORDER BY f.seqno'
    ).fetchall()
    assignments = {}
    needs_startup_check = False
    for name, setting, error, context in rows:
        if error is not None:
            if error != "setting could not be applied" or context != "postmaster":
                raise ValueError("invalid server configuration")
            needs_startup_check = True
        if name not in upgrade._MAINTENANCE_SETTINGS:
            assignments[name] = setting
    if needs_startup_check and parse is not None:
        parse()
    elif needs_startup_check:
        data, config_file = conn.execute(
            "SELECT current_setting('data_directory'), current_setting('config_file')"
        ).fetchone()
        with ExitStack() as opened:
            # The private source's paths refer to the supervisor's original fd
            # by number via /proc/self/fd. Pass that pin to the parser as-is.
            if data_fd is None:
                data_fd = os.open(data, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                opened.callback(os.close, data_fd)
            try:
                upgrade.config_value(cfg, data, "data_directory", data_fd=data_fd, config_file=config_file)
            except UpmsError:
                raise ValueError("invalid server configuration") from None
    return assignments


def role_database_digest(conn, cfg, *, data_fd: int | None = None, parse=None) -> str:
    """Observe global role and database fields omitted by the native database dump.

    The caller supplies the reference state. Observe password presence only.
    These observations never install roles, settings or memberships.
    """
    roles = conn.execute(
        "SELECT rolname, rolsuper, rolinherit, rolcreaterole, rolcreatedb, rolcanlogin,"
        " rolreplication, rolconnlimit, rolbypassrls, rolvaliduntil::text, rolpassword IS NOT NULL"
        ' FROM pg_catalog.pg_authid ORDER BY rolname COLLATE "C"'
    ).fetchall()
    # Compare the last file assignment per case-folded name, including a
    # validated postmaster assignment masked by a command-line setting.
    file_settings = _file_settings(conn, cfg, data_fd, parse=parse)
    grants = conn.execute(
        "SELECT parent.rolname, member.rolname, grantor.rolname,"
        " g.admin_option, g.inherit_option, g.set_option"
        " FROM pg_catalog.pg_auth_members g"
        " JOIN pg_catalog.pg_roles parent ON parent.oid=g.roleid"
        " JOIN pg_catalog.pg_roles member ON member.oid=g.member"
        " JOIN pg_catalog.pg_roles grantor ON grantor.oid=g.grantor"
        ' ORDER BY parent.rolname COLLATE "C", member.rolname COLLATE "C", grantor.rolname COLLATE "C"'
    ).fetchall()
    settings = conn.execute(
        "SELECT s.setdatabase = 0, r.rolname, s.setconfig"
        " FROM pg_catalog.pg_db_role_setting s"
        " LEFT JOIN pg_catalog.pg_roles r ON r.oid=s.setrole"
        " LEFT JOIN pg_catalog.pg_database d ON d.oid=s.setdatabase"
        " WHERE s.setdatabase = 0 OR d.datname = pg_catalog.current_database()"
        ' ORDER BY 1, r.rolname COLLATE "C" NULLS FIRST'
    ).fetchall()
    database = conn.execute(
        "SELECT r.rolname, pg_catalog.pg_encoding_to_char(d.encoding), d.datlocprovider, d.datistemplate,"
        " d.datallowconn, d.datconnlimit, t.spcname, d.datcollate, d.datctype, d.daticulocale,"
        " d.daticurules, d.datcollversion, d.datacl::text[]"
        " FROM pg_catalog.pg_database d"
        " JOIN pg_catalog.pg_roles r ON r.oid=d.datdba"
        " JOIN pg_catalog.pg_tablespace t ON t.oid=d.dattablespace"
        " WHERE d.datname=pg_catalog.current_database()"
    ).fetchone()
    if database is None:
        raise ValueError("database identity unavailable")
    encoded = canonical.dumps({"rules": "postgresql-16-role-and-database/v3", "roles": roles,
                               "grants": grants, "settings": settings, "file_settings": file_settings,
                               "database": database})
    return sha256(encoded).hexdigest()
