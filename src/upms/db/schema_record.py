"""The schema outside ``serving`` that this code records for a new instance (D4 §5.4 point 4).

``INVENTORY`` lists every property that is compared, and ``describe`` reads exactly that from a database's
catalogue. One digest per object, so a difference can be named. Not compared: comments, security labels,
passwords, an extension's own objects, who granted a right, what PUBLIC may do with PostgreSQL's own
objects, and the database's encoding, locale and connection limit.

``recorded_schema.json`` holds the description of a new instance. ``tools/record_schema.py`` writes it;
``tests/test_upgrade_one_transaction.py`` compares it with a new database, so it cannot go stale.
"""
from __future__ import annotations

import hashlib
import json
from importlib import resources

import psycopg

from ..errors import UpmsError
from . import migrate

FILE = "recorded_schema.json"


def _who(oid: str) -> str:
    """A role's name. The bootstrap superuser (always OID 10) has another name on every machine."""
    return f"(CASE {oid} WHEN 0 THEN 'PUBLIC' WHEN 10 THEN '<admin>' ELSE pg_get_userbyid({oid})::text END)"


def _acl(acl: str, default: str) -> str:
    return (f"to_jsonb(ARRAY(SELECT {_who('a.grantee')} || ':' || a.privilege_type || CASE WHEN a.is_grantable"
            f" THEN '*' ELSE '' END COLLATE \"C\" FROM aclexplode(coalesce({acl}, {default})) a ORDER BY 1))")


def _outside(namespace: str) -> str:
    return (f"({namespace}.nspname NOT IN ('serving', 'information_schema')"
            f" AND {namespace}.nspname NOT LIKE 'pg\\_%')")


def _own(catalogue: str, oid: str) -> str:
    if catalogue != "d.classid":
        catalogue = f"'{catalogue}'::regclass"
    return (f"NOT EXISTS (SELECT FROM pg_depend x WHERE x.classid = {catalogue} AND x.objid = {oid}"
            " AND x.deptype = 'e')")


# The UPMS roles; every role whose rights a chain of memberships gives to one of them; and every role to which
# such a chain gives the rights of one of them.
_ROLES = (r"(WITH RECURSIVE ours AS (SELECT oid FROM pg_roles WHERE rolname IN ('upms_owner','upms_core','upms_worker','upms_backup')),"
          " gives(oid) AS (TABLE ours UNION SELECT roleid FROM gives JOIN pg_auth_members ON member = gives.oid),"
          " gets(oid) AS (TABLE ours UNION SELECT member FROM gets JOIN pg_auth_members ON roleid = gets.oid)"
          " SELECT r.* FROM pg_roles r WHERE oid IN (TABLE gives UNION TABLE gets))")


def _settings(role: str) -> str:
    return (f"ARRAY(SELECT CASE setdatabase WHEN 0 THEN '' ELSE 'here: ' END || unnest(setconfig) FROM pg_db_role_setting"
            f" WHERE setrole = {role} AND setdatabase IN (0, (SELECT oid FROM pg_database WHERE datname = current_database()))"
            " ORDER BY 1)")


_RELATION = "pg_class c JOIN pg_namespace n ON n.oid = relnamespace"

# What is compared: each kind of object, its name, its properties, and where they stand.
INVENTORY = (
    ("database", "''", {
        "owner": _who("datdba"), "rights": _acl("datacl", "acldefault('d', datdba)"), "settings": _settings("0")},
     "pg_database WHERE datname = current_database()"),
    ("schema", "nspname", {"owner": _who("nspowner"), "rights": _acl("nspacl", "acldefault('n', nspowner)")},
     f"pg_namespace n WHERE {_outside('n')}"),
    ("relation", "c.oid::regclass", {
        "kind": "relkind", "persistence": "relpersistence", "owner": _who("relowner"),
        "rights": _acl("relacl", "acldefault(CASE relkind WHEN 'S' THEN 's' ELSE 'r' END::\"char\", relowner)"),
        "row security": "relrowsecurity", "forced row security": "relforcerowsecurity", "replica identity": "relreplident",
        "options": "reloptions", "is a partition": "relispartition", "partition bound": "pg_get_expr(relpartbound, c.oid)",
        "view": "CASE WHEN relkind IN ('v', 'm') THEN pg_get_viewdef(c.oid) END",
        "parents": "ARRAY(SELECT inhparent::regclass::text FROM pg_inherits WHERE inhrelid = c.oid ORDER BY inhseqno)"},
     f"{_RELATION} WHERE relkind IN ('r', 'p', 'v', 'm', 'f', 'S') AND {_outside('n')} AND {_own('pg_class', 'c.oid')}"),
    ("column", "c.oid::regclass || '.' || quote_ident(attname)", {
        "type": "format_type(atttypid, atttypmod)", "not null": "attnotnull", "identity": "attidentity",
        "generated": "attgenerated", "default": "pg_get_expr(d.adbin, d.adrelid)",
        "collation": "CASE WHEN attcollation <> 0 THEN attcollation::regcollation::text END", "storage": "attstorage",
        "compression": "attcompression", "options": "attoptions", "rights": _acl("attacl", "NULL")},
     "pg_attribute a JOIN pg_class c ON c.oid = attrelid JOIN pg_namespace n ON n.oid = relnamespace"
     " LEFT JOIN pg_attrdef d ON adrelid = c.oid AND adnum = attnum WHERE relkind IN ('r', 'p', 'v', 'm', 'f', 'c')"
     f" AND attnum > 0 AND NOT attisdropped AND {_outside('n')} AND {_own('pg_class', 'c.oid')}"),
    ("sequence", "c.oid::regclass", {
        "type": "seqtypid::regtype::text", "start": "seqstart", "increment": "seqincrement", "least": "seqmin",
        "greatest": "seqmax", "cache": "seqcache", "cycle": "seqcycle"},
     f"pg_sequence JOIN {_RELATION.replace(' JOIN', ' ON c.oid = seqrelid JOIN', 1)} WHERE {_outside('n')}"),
    ("constraint", "CASE WHEN conrelid <> 0 THEN conrelid::regclass::text ELSE contypid::regtype::text END"
     " || '.' || quote_ident(conname)", {
        "type": "contype", "definition": "pg_get_constraintdef(o.oid)", "validated": "convalidated",
        "triggers enabled": "ARRAY(SELECT tgenabled::text FROM pg_trigger WHERE tgconstraint = o.oid"
                            " ORDER BY tgfoid::regproc::text, tgrelid::regclass::text)"},
     f"pg_constraint o JOIN pg_namespace n ON n.oid = connamespace WHERE {_outside('n')}"
     f" AND {_own('pg_constraint', 'o.oid')}"),
    ("index", "c.oid::regclass", {
        "definition": "pg_get_indexdef(c.oid)", "valid": "indisvalid", "ready": "indisready",
        "replica identity": "indisreplident", "clustered": "indisclustered", "options": "reloptions"},
     f"pg_index JOIN {_RELATION.replace(' JOIN', ' ON c.oid = indexrelid JOIN', 1)} WHERE {_outside('n')}"
     f" AND {_own('pg_class', 'c.oid')}"),
    ("function", "p.oid::regprocedure", {
        "kind": "prokind", "definition": "CASE WHEN prokind = 'a' THEN prosrc ELSE pg_get_functiondef(p.oid) END",
        "owner": _who("proowner"), "rights": _acl("proacl", "acldefault('f', proowner)")},
     f"pg_proc p JOIN pg_namespace n ON n.oid = pronamespace WHERE {_outside('n')} AND {_own('pg_proc', 'p.oid')}"),
    ("trigger", "tgrelid::regclass || '.' || quote_ident(tgname)", {
        "definition": "pg_get_triggerdef(t.oid)", "enabled": "tgenabled"},
     "pg_trigger t JOIN pg_class c ON c.oid = tgrelid JOIN pg_namespace n ON n.oid = relnamespace"
     f" WHERE NOT tgisinternal AND {_outside('n')}"),
    ("rule", "ev_class::regclass || '.' || quote_ident(rulename)", {
        "definition": "pg_get_ruledef(r.oid)", "enabled": "ev_enabled"},
     "pg_rewrite r JOIN pg_class c ON c.oid = ev_class JOIN pg_namespace n ON n.oid = relnamespace"
     f" WHERE {_outside('n')} AND {_own('pg_class', 'c.oid')}"),
    ("policy", "polrelid::regclass || '.' || quote_ident(polname)", {
        "command": "polcmd", "permissive": "polpermissive",
        "roles": f"ARRAY(SELECT {_who('role')} FROM unnest(polroles) role ORDER BY 1)",
        "using": "pg_get_expr(polqual, polrelid)", "with check": "pg_get_expr(polwithcheck, polrelid)"},
     "pg_policy JOIN pg_class c ON c.oid = polrelid JOIN pg_namespace n ON n.oid = relnamespace"
     f" WHERE {_outside('n')}"),
    ("type", "t.oid::regtype", {
        "kind": "typtype", "owner": _who("typowner"), "rights": _acl("typacl", "acldefault('T', typowner)"),
        "base": "CASE WHEN typbasetype <> 0 THEN format_type(typbasetype, typtypmod) END", "not null": "typnotnull",
        "default": "typdefault",
        "labels": "ARRAY(SELECT enumlabel::text FROM pg_enum WHERE enumtypid = t.oid ORDER BY enumsortorder)"},
     "pg_type t JOIN pg_namespace n ON n.oid = typnamespace LEFT JOIN pg_class c ON c.oid = typrelid"
     f" WHERE (typtype IN ('e', 'd', 'r') OR typtype = 'c' AND relkind = 'c') AND {_outside('n')}"
     f" AND {_own('pg_type', 't.oid')}"),
    ("statistics", "quote_ident(nspname) || '.' || quote_ident(stxname)", {
        "definition": "pg_get_statisticsobjdef(s.oid)", "owner": _who("stxowner")},
     f"pg_statistic_ext s JOIN pg_namespace n ON n.oid = stxnamespace WHERE {_outside('n')}"),
    ("default rights", _who("defaclrole") + " || ' ' || coalesce(nspname, '') || ' ' || defaclobjtype::text", {
        "rights": _acl("defaclacl", "NULL")},
     "pg_default_acl LEFT JOIN pg_namespace n ON n.oid = defaclnamespace WHERE nspname IS DISTINCT FROM 'serving'"),
    ("extension", "extname", {"schema": "nspname", "version": "extversion", "owner": _who("extowner")},
     "pg_extension JOIN pg_namespace n ON n.oid = extnamespace"),
    ("event trigger", "evtname", {
        "event": "evtevent", "function": "evtfoid::regproc::text", "enabled": "evtenabled", "tags": "evttags"},
     "pg_event_trigger"),
    ("publication", "pubname", {
        "all tables": "puballtables", "insert": "pubinsert", "update": "pubupdate", "delete": "pubdelete",
        "truncate": "pubtruncate",
        "tables": "ARRAY(SELECT prrelid::regclass::text FROM pg_publication_rel WHERE prpubid = p.oid ORDER BY 1)"},
     "pg_publication p"),
    ("role", _who("r.oid"), {
        "superuser": "rolsuper", "inherits": "rolinherit", "creates roles": "rolcreaterole", "creates databases":
        "rolcreatedb", "logs in": "rolcanlogin", "replicates": "rolreplication", "bypasses row security": "rolbypassrls",
        "connections": "rolconnlimit", "valid until": "rolvaliduntil", "settings": _settings("r.oid"),
        "member of": f"ARRAY(SELECT {_who('roleid')} || ':' || admin_option || inherit_option || set_option"
                     " FROM pg_auth_members WHERE member = r.oid ORDER BY 1)"},
     f"{_ROLES} r"),
    # A right that a UPMS role holds on something that is not the product's: a function or a table of PostgreSQL,
    # a language, a server parameter, a large object, a foreign server.
    ("unsupported", "o.type || ' ' || o.identity", {"kind": "o.type"},
     "pg_depend d JOIN pg_namespace n ON n.oid = refobjid, pg_identify_object(classid,objid,objsubid) o"
     f" WHERE refclassid = 'pg_namespace'::regclass AND {_outside('n')} AND {_own('d.classid', 'd.objid')}"
     " AND classid NOT IN ('pg_extension'::regclass, 'pg_class'::regclass, 'pg_proc'::regclass,"
     " 'pg_statistic_ext'::regclass, 'pg_default_acl'::regclass, 'pg_constraint'::regclass)"
     " AND NOT (classid = 'pg_type'::regclass AND EXISTS (SELECT FROM pg_type t WHERE t.oid = d.objid"
     " AND (typtype IN ('e','d','r','m','c') OR typelem <> 0 OR typrelid <> 0)))"),
    ("foreign right", _who("refobjid") + " || ' on ' || o.type || ' ' || o.identity", {
        "dependency": "deptype", "rights": "ARRAY(SELECT privilege_type || ':' || is_grantable FROM aclexplode("
        " CASE classid WHEN 'pg_proc'::regclass THEN (SELECT proacl FROM pg_proc WHERE oid = objid)"
        " WHEN 'pg_class'::regclass THEN CASE WHEN objsubid = 0 THEN (SELECT relacl FROM pg_class WHERE oid = objid)"
        " ELSE (SELECT attacl FROM pg_attribute WHERE attrelid = objid AND attnum = objsubid) END"
        " WHEN 'pg_namespace'::regclass THEN (SELECT nspacl FROM pg_namespace WHERE oid = objid)"
        " WHEN 'pg_type'::regclass THEN (SELECT typacl FROM pg_type WHERE oid = objid)"
        " WHEN 'pg_language'::regclass THEN (SELECT lanacl FROM pg_language WHERE oid = objid)"
        " WHEN 'pg_parameter_acl'::regclass THEN (SELECT paracl FROM pg_parameter_acl WHERE oid = objid)"
        " WHEN 'pg_tablespace'::regclass THEN (SELECT spcacl FROM pg_tablespace WHERE oid = objid)"
        " WHEN 'pg_foreign_server'::regclass THEN (SELECT srvacl FROM pg_foreign_server WHERE oid = objid)"
        " WHEN 'pg_foreign_data_wrapper'::regclass THEN (SELECT fdwacl FROM pg_foreign_data_wrapper WHERE oid = objid)"
        " WHEN 'pg_largeobject'::regclass THEN (SELECT lomacl FROM pg_largeobject_metadata WHERE oid = objid)"
        " END) WHERE grantee = refobjid ORDER BY 1)"},
     "pg_shdepend JOIN pg_roles r ON r.oid = refobjid, pg_identify_object(classid, objid, objsubid) o"
     f" WHERE refclassid = 'pg_authid'::regclass AND r.oid IN (SELECT oid FROM {_ROLES} roles) AND deptype IN ('a', 'o')"
     " AND dbid IN (0, (SELECT oid FROM pg_database WHERE datname = current_database()))"
     " AND o.type NOT IN ('database', 'default acl')"
     " AND NOT (o.type = 'schema' AND o.name <> 'information_schema' AND o.name NOT LIKE 'pg\\_%')"
     " AND (o.schema IS NULL OR o.schema = 'information_schema'"
     r" OR o.schema LIKE 'pg\_%')"),
)
_QUERIES = tuple(
    f"SELECT rtrim('{kind} ' || {name}), jsonb_build_object("
    + ", ".join(f"'{label}', {value}" for label, value in properties.items()) + f") FROM {source}"
    for kind, name, properties, source in INVENTORY)


def describe(conn: psycopg.Connection) -> dict[str, str]:
    """Each object outside ``serving`` with the digest of what it is, in the caller's transaction."""
    # Every name and type is printed with its schema.
    conn.execute("SET LOCAL search_path = pg_catalog")
    found = {}
    for query in _QUERIES:
        for name, definition in conn.execute(query):
            if name in found:
                raise RuntimeError("two objects of one name in the schema description")
            found[name] = hashlib.sha256(json.dumps(definition, sort_keys=True).encode("utf-8")).hexdigest()
    return found


def server_version(conn: psycopg.Connection) -> int:
    return conn.info.server_version // 10000


def record(conn: psycopg.Connection) -> str:
    """The file for a new database at this code's schema."""
    with conn.transaction():
        migrate.require_current(conn)
        return json.dumps({"postgresql": server_version(conn),
                           "steps": [[m.version, m.digest()] for m in migrate.MIGRATIONS],
                           "objects": describe(conn)}, indent=0, sort_keys=True) + "\n"


def recorded(conn: psycopg.Connection) -> dict[str, str]:
    """The recorded description; refused unless it was made for exactly this code's steps and this
    server's major version, which prints some definitions in its own way."""
    record = json.loads(resources.files("upms.db").joinpath(FILE).read_text("utf-8"))
    if record["steps"] != [[m.version, m.digest()] for m in migrate.MIGRATIONS] \
            or record["postgresql"] != server_version(conn):
        raise UpmsError("schema_unsupported", reason="schema_record_missing")
    return record["objects"]


def differences(found: dict[str, str], expected: dict[str, str]) -> list[str]:
    return sorted(name for name in found.keys() | expected.keys() if found.get(name) != expected.get(name))
