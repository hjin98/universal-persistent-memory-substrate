"""The instance configuration file (D4 0.51 §17; reading I-70).

One TOML file, validated against a versioned schema when ``upmsd`` starts; an invalid file
stops the start. The file holds locations and settings, never a secret: the credentials
live in their own files (§4.2) and the target credentials in rclone's (§14.5).

Schema version 1::

    schema = 1
    tenant = "…"                      # the tenant this instance serves
    data_dir = "/abs/…"               # mode 0700: keys, objects, the local log, staging
    allocation_bytes = 68719476736   # optional; 64 GiB default (profile §3.4)
    socket = "/abs/…/upmsd.sock"      # upmsd's socket; its directory is mode 0700
    pg_socket_dir = "/abs/…"          # PostgreSQL listens only here (no TCP listener)
    database = "upms"
    pg_bin = "/abs/…"                 # PostgreSQL 16's binaries (the pinned environment's bin)
    owner_dir = "/abs/…"              # the owner's credential (§4.2)
    service_dir = "/abs/…"            # the service principals' credentials

    # Optional, with their defaults:
    # embedding_model_dir = "/abs/…/onnx" # pinned local model; none
    # segment_cache_bytes = 4294967296  # opened index segments kept in memory
    # retrieval_configuration = 1       # 1 or 2
    # retrieval_ordering = 1            # 1 or 2
    # task_engine_ms = 30000            # engine time of one task
    # task_content_ref = 50000          # reference tokens of content for one task

    [sessions]
    binding = "conservative"          # profile 0.60 §3.2 (D-177)
    # capture_adapter_principal = "…" # omitted in profile 0.60 (D-141)

Every effective configuration is stored as an instance configuration revision, attributed
and committed (``canonical.instance_config``). ``upmsd`` serves only when the file's digest
is the newest revision's; a changed file is applied by restarting ``upmsd`` with it and the
owner's direct entry (``upms config apply``), which names the digest of the file the owner
supplied and is refused unless it is the file ``upmsd`` loaded (F-I8A-02). Schema version 1
holds locations and bindings for sessions and capture, none of which narrows existing memory
exposure, so none needs a recovery-log entry; a later schema that adds an exposure-narrowing setting must
log its narrowing as §17 requires (reading I-70).

**Paths** are absolute, normalized and drawn from a restricted alphabet (letters, digits and
``. _ - + @ /``), so no path can carry PostgreSQL options or connection keywords (F-I8A-01);
connection strings are built with libpq's own quoting.
"""
from __future__ import annotations

import hashlib
import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from psycopg.conninfo import make_conninfo

from . import sessions
from .ids import is_id
from .segment_cache import DEFAULT_BYTES as DEFAULT_SEGMENT_CACHE_BYTES

SCHEMA = 1
DEFAULT_SCOPE_QUOTA = 10 << 30        # core 6.29 §14.2, protected payloads
DEFAULT_ALLOCATION = 64 << 30  # profile 0.60 §3.4, D-127
DEFAULT_TASK_ENGINE_MS = 30_000
DEFAULT_TASK_CONTENT_REF = 50_000
SOCKET_PATH_MAX = 107               # sun_path, including its terminating byte
_TOP = {"schema", "tenant", "data_dir", "socket", "pg_socket_dir", "database", "pg_bin", "owner_dir",
        "service_dir", "sessions", "allocation_bytes", "segment_cache_bytes", "embedding_model_dir",
        "retrieval_configuration", "retrieval_ordering", "task_engine_ms", "task_content_ref"}
RETRIEVAL_CONFIGURATIONS = (1, 2)    # D4 §9.7 item 6; any other value is refused at start
RETRIEVAL_ORDERINGS = (1, 2)         # D4 §10.3 item 6: version 2 for evaluation until the bench adopts it
_PATHS = ("data_dir", "socket", "pg_socket_dir", "pg_bin", "owner_dir", "service_dir")
_PATH_CHARS = re.compile(r"/[A-Za-z0-9._+@/-]*")


def local_log_path(data_dir: str) -> str:
    return os.path.join(data_dir, "log", "local.log")


def pg_data_path(data_dir: str) -> str:
    return os.path.join(data_dir, "pg")


class ConfigError(ValueError):
    """The configuration file is invalid; the start stops (§17)."""


@dataclass(frozen=True)
class Config:
    tenant: str
    data_dir: str
    socket: str
    pg_socket_dir: str
    database: str
    pg_bin: str
    owner_dir: str
    service_dir: str
    binding: str
    digest: str                      # SHA-256 of the file's bytes
    capture_adapter_principal: str | None = None
    allocation_bytes: int = DEFAULT_ALLOCATION
    embedding_model_dir: str | None = None
    retrieval_configuration: int = 1
    retrieval_ordering: int = 1
    task_engine_ms: int = DEFAULT_TASK_ENGINE_MS
    task_content_ref: int = DEFAULT_TASK_CONTENT_REF
    segment_cache_bytes: int = DEFAULT_SEGMENT_CACHE_BYTES
    configured_data_dir: str | None = None   # lexical operand for Gate B's path checks
    configured_credentials: tuple[str, ...] = ()

    def settings(self) -> dict:
        """What a configuration revision records: every setting, and no secret."""
        out = {"schema": SCHEMA, "tenant": self.tenant, "data_dir": self.data_dir, "socket": self.socket,
                "pg_socket_dir": self.pg_socket_dir, "database": self.database, "pg_bin": self.pg_bin,
                "owner_dir": self.owner_dir, "service_dir": self.service_dir,
                "allocation_bytes": self.allocation_bytes,
                "sessions": {"binding": self.binding}}
        if self.segment_cache_bytes != DEFAULT_SEGMENT_CACHE_BYTES:
            out["segment_cache_bytes"] = self.segment_cache_bytes
        if self.embedding_model_dir is not None:
            out["embedding_model_dir"] = self.embedding_model_dir
        if self.retrieval_configuration != 1:
            out["retrieval_configuration"] = self.retrieval_configuration
        if self.retrieval_ordering != 1:
            out["retrieval_ordering"] = self.retrieval_ordering
        if self.task_engine_ms != DEFAULT_TASK_ENGINE_MS:
            out["task_engine_ms"] = self.task_engine_ms
        if self.task_content_ref != DEFAULT_TASK_CONTENT_REF:
            out["task_content_ref"] = self.task_content_ref
        if self.capture_adapter_principal is not None:
            out["sessions"]["capture_adapter_principal"] = self.capture_adapter_principal
        return out

    # Locations under the data directory (delegated layout, D4 §23).
    @property
    def key_store(self) -> str:
        return os.path.join(self.data_dir, "keys", "kms.json")

    @property
    def objects(self) -> str:
        return os.path.join(self.data_dir, "objects")

    @property
    def local_log(self) -> str:
        return local_log_path(self.data_dir)

    @property
    def pg_data(self) -> str:
        return pg_data_path(self.data_dir)

    def _conninfo(self, user: str, database: str | None = None) -> str:
        # Day intervals measure elapsed time even across a local clock change.
        return make_conninfo(host=self.pg_socket_dir, dbname=database or self.database, user=user,
                             options="-c timezone=UTC")

    def core_conninfo(self) -> str:
        return self._conninfo("upms_core")

    def worker_conninfo(self) -> str:
        return self._conninfo("upms_worker")

    def super_conninfo(self, superuser: str, database: str | None = None) -> str:
        return self._conninfo(superuser, database)


def parse(raw: bytes) -> Config:
    """Validate ``raw`` against schema version 1, or raise ``ConfigError`` naming the field."""
    try:
        doc = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ConfigError(f"not a TOML file: {type(e).__name__}") from None
    unknown = set(doc) - _TOP
    if unknown:
        raise ConfigError(f"unknown setting: {sorted(unknown)[0]}")
    if type(doc.get("schema")) is not int or doc["schema"] != SCHEMA:      # not true, not 1.0 (F-I8A-06)
        raise ConfigError(f"schema must be {SCHEMA}")
    for key in ("tenant", "database", *_PATHS):
        if not isinstance(doc.get(key), str) or not doc[key]:
            raise ConfigError(f"{key} must be a non-empty string")
    for key in _PATHS:
        if not os.path.isabs(doc[key]) or os.path.normpath(doc[key]) != doc[key]:
            raise ConfigError(f"{key} must be an absolute, normalized path")
        if not _PATH_CHARS.fullmatch(doc[key]):
            raise ConfigError(f"{key} may hold only letters, digits and . _ - + @ /")
    if len(os.fsencode(doc["socket"])) >= SOCKET_PATH_MAX:
        raise ConfigError("socket path is too long for a Unix-domain socket")
    if len(os.fsencode(os.path.join(doc["pg_socket_dir"], ".s.PGSQL.5432"))) >= SOCKET_PATH_MAX:
        raise ConfigError("pg_socket_dir is too long for PostgreSQL's socket")
    if not doc["database"].replace("_", "").isalnum():
        raise ConfigError("database must be a plain identifier")
    s = doc.get("sessions")
    if (not isinstance(s, dict) or set(s) - {"binding", "capture_adapter_principal"}
            or s.get("binding") not in sessions.BINDINGS):
        raise ConfigError(f"sessions.binding must be one of {', '.join(sessions.BINDINGS)}")
    adapter = s.get("capture_adapter_principal")
    if "capture_adapter_principal" in s and not is_id(adapter):
        raise ConfigError("sessions.capture_adapter_principal must name a service principal")
    allocation = doc.get("allocation_bytes", DEFAULT_ALLOCATION)
    if type(allocation) is not int or not 0 < allocation < 2**63:
        raise ConfigError("allocation_bytes must be a positive 64-bit integer")
    segment_bytes = doc.get("segment_cache_bytes", DEFAULT_SEGMENT_CACHE_BYTES)
    if type(segment_bytes) is not int or not 0 <= segment_bytes < 2**63:
        raise ConfigError("segment_cache_bytes must be a non-negative 64-bit integer")
    model_dir = doc.get("embedding_model_dir")
    if "embedding_model_dir" in doc and (not isinstance(model_dir, str) or
            not _PATH_CHARS.fullmatch(model_dir) or os.path.normpath(model_dir) != model_dir):
        raise ConfigError("embedding_model_dir must be an absolute, normalized path")
    retrieval = doc.get("retrieval_configuration", 1)
    if type(retrieval) is not int or retrieval not in RETRIEVAL_CONFIGURATIONS:
        raise ConfigError("retrieval_configuration must be 1 or 2")
    ordering = doc.get("retrieval_ordering", 1)
    if type(ordering) is not int or ordering not in RETRIEVAL_ORDERINGS:
        raise ConfigError("retrieval_ordering must be 1 or 2")
    engine = doc.get("task_engine_ms", DEFAULT_TASK_ENGINE_MS)
    content = doc.get("task_content_ref", DEFAULT_TASK_CONTENT_REF)
    for field, value in (("task_engine_ms", engine), ("task_content_ref", content)):
        if type(value) is not int or not 0 <= value <= 9_999_999_999:
            raise ConfigError(f"{field} must be a non-negative integer of at most ten digits")
    configured = Path(doc["data_dir"])
    try:
        data = configured.parent.resolve() / configured.name
        if data.is_symlink():
            raise ConfigError("data_dir must name the directory itself, not a symbolic link")
    except (OSError, RuntimeError) as error:
        raise ConfigError("data_dir cannot be resolved") from error
    if not _PATH_CHARS.fullmatch(str(data)):
        raise ConfigError(f"resolved data_dir {str(data)!r} has unsupported characters."
                          " Choose a location whose resolved path uses supported characters.")
    configured_credentials = []
    for key in ("owner_dir", "service_dir"):
        path = Path(doc[key])
        try:
            resolved = path.parent.resolve() / path.name
        except (OSError, RuntimeError) as error:
            raise ConfigError(f"{key} parent cannot be resolved") from error
        if resolved != path and resolved.is_relative_to(data):
            configured_credentials.append(str(path))
            doc[key] = str(resolved)
    return Config(doc["tenant"], str(data), doc["socket"], doc["pg_socket_dir"], doc["database"],
                  doc["pg_bin"], doc["owner_dir"], doc["service_dir"], s["binding"],
                  hashlib.sha256(raw).hexdigest(), adapter, allocation, model_dir, retrieval, ordering,
                  engine, content, segment_bytes, str(configured) if configured != data else None,
                  tuple(configured_credentials))


def load(path: str) -> Config:
    with open(path, "rb") as f:
        return parse(f.read())


def render(*, tenant: str, data_dir: str, socket: str, pg_socket_dir: str, pg_bin: str, owner_dir: str,
           service_dir: str, database: str = "upms", binding: str = "conservative",
           capture_adapter_principal: str | None = None, allocation_bytes: int = DEFAULT_ALLOCATION,
           embedding_model_dir: str | None = None, retrieval_configuration: int | None = None,
           retrieval_ordering: int | None = None, task_engine_ms: int | None = None,
           task_content_ref: int | None = None, segment_cache_bytes: int | None = None) -> bytes:
    """The file ``upms init`` writes. Values are quoted as TOML basic strings."""
    def q(v: str) -> str:
        if any(ch in v for ch in '"\\\n\r'):
            raise ConfigError("a path may not hold quotes, backslashes or line breaks")
        return f'"{v}"'
    text = (f"schema = {SCHEMA}\nallocation_bytes = {allocation_bytes}\ntenant = {q(tenant)}\ndata_dir = {q(data_dir)}\nsocket = {q(socket)}\n"
            f"pg_socket_dir = {q(pg_socket_dir)}\ndatabase = {q(database)}\npg_bin = {q(pg_bin)}\nowner_dir = {q(owner_dir)}\n"
            f"service_dir = {q(service_dir)}\n\n[sessions]\nbinding = {q(binding)}\n")
    if capture_adapter_principal is not None:
        text += f"capture_adapter_principal = {q(capture_adapter_principal)}\n"
    if embedding_model_dir is not None:
        text = f"embedding_model_dir = {q(embedding_model_dir)}\n" + text
    if retrieval_configuration is not None:
        text = f"retrieval_configuration = {int(retrieval_configuration)}\n" + text
    if retrieval_ordering is not None:
        text = f"retrieval_ordering = {int(retrieval_ordering)}\n" + text
    for field, value in (("task_engine_ms", task_engine_ms), ("task_content_ref", task_content_ref),
                         ("segment_cache_bytes", segment_cache_bytes)):
        if value is not None:
            text = f"{field} = {value}\n" + text
    raw = text.encode("utf-8")
    parse(raw)
    return raw


# ------------------------------------------------------------------ revisions

def latest_revision(conn, tenant: str):
    """``(revision_no, digest)`` of the tenant's newest configuration revision, or None."""
    return conn.execute("SELECT revision_no, digest FROM canonical.instance_config WHERE tenant_id = %s"
                        " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone()


def apply(committer, cfg: Config, *, owner: str, transmitter: str, request_id: str):
    """Commit ``cfg`` as the next configuration revision, by the owner's direct entry."""
    from .errors import UpmsError

    def authorize(txn) -> None:
        row = txn.conn.execute(
            "SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s),"
            "       (SELECT service_name FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s)",
            (owner, txn.tenant_id, transmitter, txn.tenant_id)).fetchone()
        if row[0] != "human" or row[1] != "cli":       # the owner's direct entry only
            raise UpmsError("forbidden")
        if cfg.tenant != txn.tenant_id:
            raise UpmsError("forbidden")

    def apply_(txn) -> dict:
        prior = latest_revision(txn.conn, txn.tenant_id)
        if prior is not None and prior[1] == cfg.digest:
            return {"revision_no": prior[0], "unchanged": True}
        no = 1 if prior is None else prior[0] + 1
        txn.insert("instance_config", {"revision_no": no, "schema_version": SCHEMA, "digest": cfg.digest,
                                       "settings": cfg.settings(), "applied_by": owner,
                                       "transmitter": transmitter})
        return {"revision_no": no, "unchanged": False}

    from .db.serving import connect
    with connect(committer.conninfo, autocommit=True) as c:
        scope = committer.result_scope_for(c, owner, None)
    return committer.commit(principal=owner, request_id=request_id, operation="config_apply",
                            logical_args={"digest": cfg.digest}, result_scope=scope,
                            authorize=authorize, apply=apply_)
