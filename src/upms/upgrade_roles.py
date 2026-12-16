"""Credential-free PostgreSQL 16 observations for the staged capture profile."""
from hashlib import sha256

from . import canonical, upgrade


def role_database_digest(conn) -> str:
    """Observe global role and database fields omitted by the native database dump.

    The caller supplies the reference state. Observe password presence only.
    These observations never install roles, settings or memberships.
    """
    roles = conn.execute(
        "SELECT rolname, rolsuper, rolinherit, rolcreaterole, rolcreatedb, rolcanlogin,"
        " rolreplication, rolconnlimit, rolbypassrls, rolvaliduntil::text, rolpassword IS NOT NULL"
        ' FROM pg_catalog.pg_authid ORDER BY rolname COLLATE "C"'
    ).fetchall()
    # Read file assignments independently of the session's formatting and
    # the private postmaster's command-line overrides.
    file_settings = conn.execute(
        "SELECT name, setting FROM pg_catalog.pg_file_settings"
        " WHERE applied AND name <> ALL(%s)"
        ' ORDER BY name COLLATE "C"', (list(upgrade._MAINTENANCE_SETTINGS),),
    ).fetchall()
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
    encoded = canonical.dumps({"rules": "postgresql-16-role-and-database/v2", "roles": roles,
                               "grants": grants, "settings": settings, "file_settings": file_settings,
                               "database": database})
    return sha256(encoded).hexdigest()
