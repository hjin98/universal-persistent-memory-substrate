"""``upms``: the owner's direct-entry front end (D4 0.51 §20).

The command line authenticates the owner's direct entry (§4). File captures
use the separate 10 MiB declared-file limit and source class R. Inline text
with unknown input mode also uses R (reading I-72). Read commands preserve their
continuation tokens, and deletion displays the complete preview before asking
for confirmation at a terminal.

Live commands reach their operation owners on upmsd's socket. Initialization
and offline restore start the corresponding upmsd job. Bootstrap's canonical
and key-store work runs in the core process (§3.1, §3.2; F-I8A-03).

**``upms init``** (§4.2, §3.2, §5.4; reading I-72):

1. Create the data directory, the owner's configuration directory and the runtime directory,
   each new and of mode 0700.
2. Initialize a PostgreSQL 16 cluster with data checksums, local connections only, and peer
   authentication mapping this operating-system user to the bootstrap superuser and to the
   service roles (``upms_core``, ``upms_worker``, ``upms_backup``): no database password
   exists. It listens on the runtime directory's socket only.
3. Create the database and apply the schema migrations as the bootstrap superuser (§5.4).
4. Write the configuration file (mode 0600).
5. Run ``upmsd --config <file> --bootstrap``, which creates the key store with the recovery-log key,
   the tenant with its credentials (the server key in the key store, each secret in a file of mode
   0600) and commits the file as configuration revision 1, attributed to the owner through
   ``cli``; then exits.
6. Stop the cluster. ``upmsd --config <file>`` starts it again.

**``upms --config PATH upgrade``** (§5.4; the migration and serving contract, proposal 0.3, M1 to
M3, M7 to M9). With ``upmsd`` and every ``upms-worker`` stopped and the cluster stopped:

1. Refuse at once, before opening a database session, starting or stopping a server, or writing anything
   but the runtime lock's lease file: ``instance_busy`` (the runtime lock is held), ``cluster_running`` (a
   server runs that no launch record owns, the service server or one still starting included),
   ``cluster_status_unknown`` (``pg_ctl status`` gives no run state), ``synchronous_replica`` (the
   configuration names a synchronous standby; M9) or ``configuration_unreadable``.
2. A server owned by a launch record (an interrupted upgrade's) is stopped and the stop verified; a
   verified-stopped attempt's private files and record are removed.
3. Write the launch record, then start the cluster isolated: on a new private socket directory, with an
   ``hba_file`` that admits only the bootstrap superuser. The record gains the server's PID and start
   time.
4. Apply the pending migrations as the bootstrap superuser (resuming an interrupted one), then check the
   registry is exactly this code's.
5. Stop that server, verify it stopped (``pg_ctl status`` 3 only), remove the private files and the
   record, and print the report. A failure after step 1 stops only a server the record owns, removes the
   private files only after a verified stop, and reports its stage with ``maintenance`` ``stopped`` or
   ``unverified``; running the command again recovers.
"""
from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import re
import stat
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone

import psycopg

from . import bootstrap, capture, config, credentials, egress, hostcheck
from .client import Client
from .db import migrate
from .errors import UpmsError
from .ids import new_id
from .process import disable_dumps

GRANTED_ROLES = ("upms_core", "upms_worker", "upms_backup")


def _new_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    os.mkdir(path, 0o700)            # refuses an existing directory: init never reuses one


def init(*, data_dir: str, config_dir: str, runtime_dir: str, pg_bin: str, database: str = "upms",
         quota_bytes: int = config.DEFAULT_SCOPE_QUOTA, binding: str = "conservative",
         allocation_bytes: int = config.DEFAULT_ALLOCATION, embedding_model_dir: str | None = None) -> str:
    """Provision a new instance; returns the configuration file's path."""
    data_dir, config_dir, runtime_dir = (os.path.abspath(p) for p in (data_dir, config_dir, runtime_dir))
    for p in (data_dir, config_dir, runtime_dir):
        _new_dir(p)
    os.mkdir(os.path.join(config_dir, "backup"), 0o700)
    for sub in ("keys", "objects", "log", "credentials"):
        os.mkdir(os.path.join(data_dir, sub), 0o700)
    pg_sock = os.path.join(runtime_dir, "pg")
    os.mkdir(pg_sock, 0o700)
    tenant = "t" + new_id()[:16]
    raw = config.render(tenant=tenant, data_dir=data_dir, socket=os.path.join(runtime_dir, "upmsd.sock"),
                        pg_socket_dir=pg_sock, pg_bin=os.path.abspath(pg_bin), database=database,
                        owner_dir=config_dir, service_dir=os.path.join(data_dir, "credentials"),
                        binding=binding, allocation_bytes=allocation_bytes, embedding_model_dir=embedding_model_dir)
    cfg = config.parse(raw)
    user = getpass.getuser()

    def pg(*args: str) -> None:
        subprocess.run([os.path.join(cfg.pg_bin, args[0]), *args[1:]], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    pg("initdb", "-D", cfg.pg_data, "--data-checksums", "-A", "peer", "-E", "UTF8", "--locale=C", "-U", user)
    with open(os.path.join(cfg.pg_data, "pg_hba.conf"), "w") as f:
        f.write("# upms init: local connections only, by peer identity (D4 §3.2)\n"
                "local all all peer map=upms\n")
    with open(os.path.join(cfg.pg_data, "pg_ident.conf"), "w") as f:
        f.write("# upms init: this operating-system user, as the bootstrap superuser or a service role\n")
        for role in (user, *GRANTED_ROLES):
            f.write(f"upms {user} {role}\n")
    from .daemon import pg_start, pg_stop
    try:                                          # a start that failed or timed out is stopped too (F-I8AR-02)
        pg_start(cfg)
        with psycopg.connect(cfg.super_conninfo(user, "postgres"), autocommit=True) as c:
            c.execute(f'CREATE DATABASE "{cfg.database}"')
        migrate.migrate(cfg.super_conninfo(user))
        path = os.path.join(config_dir, "config.toml")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        _bootstrap(path, quota_bytes)
    finally:
        pg_stop(cfg)
    return path


def upgrade(cfg: config.Config, *, hook=None) -> migrate.Report:
    """``upms upgrade``: migrate this instance's database on an isolated server it owns (contract
    0.3); see the module text."""
    import tempfile
    from contextlib import ExitStack

    from psycopg.conninfo import make_conninfo

    from . import daemon as d

    hit = hook or (lambda name: None)
    user = getpass.getuser()
    with ExitStack() as stack:
        # Admission (M2): the runtime lock, the run state, postmaster.pid, the launch record and the
        # configuration files only. Nothing but the lease file is written before this decides.
        try:
            stack.enter_context(d.runtime_lock(cfg))
        except UpmsError as error:
            if error.fields.get("reason") != "instance_running":
                raise
            raise UpmsError("unsupported_in_slice", reason="instance_busy") from None
        record = d.read_launch_record(cfg)
        owned = False
        if d.pg_status(cfg, timeout=UPGRADE_STATUS_SECONDS) == "running":
            if not d.owns_server(cfg, record, d.postmaster_identity(cfg)):
                raise UpmsError("unsupported_in_slice", reason="cluster_running")
            owned = True                                     # an interrupted upgrade's server (M7)
        if d.pg_config_value(cfg, "synchronous_standby_names").strip("'\" "):
            raise UpmsError("unsupported_in_slice", reason="synchronous_replica")      # M9
        port = d.pg_config_value(cfg, "port")
        runtime = os.path.dirname(cfg.socket)
        # The private socket's path, ``<runtime>/upgrade-XXXXXXXX/.s.PGSQL.<port>``, within the limit.
        if len(os.fsencode(os.path.join(runtime, "upgrade-" + "x" * 8, f".s.PGSQL.{port}"))) > UNIX_PATH_MAX:
            raise UpmsError("unsupported_in_slice", reason="socket_path")

        stage, launched = "recover", record is not None
        try:
            if owned and not d.pg_stop_verified(cfg):
                raise UpmsError("schema_unsupported", reason="upgrade_interrupted", stage=stage,
                                maintenance="unverified")
            if record is not None:
                _remove_private(cfg, record)                 # verified stopped: its files go, record last
                launched = False
            stage = "start"
            # The runtime directory is the owner's, mode 0700 (checked by runtime_lock).
            socket_dir = tempfile.mkdtemp(prefix="upgrade-", dir=runtime)
            record = {"pg_data": os.path.realpath(cfg.pg_data), "socket_dir": socket_dir,
                      "hba_file": os.path.join(socket_dir, "pg_hba.conf")}
            d.write_launch_record(cfg, record)
            launched = True
            hit("upgrade.after_launch_record")
            d.pg_start_maintenance(cfg, socket_dir, user)
            ident = d.postmaster_identity(cfg)
            if not d.owns_server(cfg, record, ident):
                raise UpmsError("schema_unsupported", reason="upgrade_interrupted", stage=stage,
                                maintenance="unverified")
            record = {**record, "pid": ident["pid"], "start": ident["start"]}
            d.write_launch_record(cfg, record)
            hit("upgrade.after_maintenance_start")
            conninfo = make_conninfo(host=socket_dir, dbname=cfg.database, user=user, connect_timeout=10)
            stage = "migrate"
            report = migrate.migrate(conninfo, hook=hook)
            stage = "validate"
            with psycopg.connect(conninfo, autocommit=True) as c:
                migrate.require_current(c)              # publication only on this code's registry (M3)
            hit("upgrade.after_validation")
            stage = "stop"
            if not d.pg_stop_verified(cfg):
                raise UpmsError("schema_unsupported", reason="upgrade_interrupted", stage=stage,
                                maintenance="unverified")
            _remove_private(cfg, record)
            launched = False
        except UpmsError as error:
            if launched and "maintenance" not in error.fields:
                error.fields["maintenance"] = _stop_owned(cfg, record)
            error.fields.setdefault("stage", stage)
            raise
        except (OSError, subprocess.SubprocessError, psycopg.Error) as error:
            # Typed, content-free: the stage reached, the server's state and the failure's class (M3).
            maintenance = _stop_owned(cfg, record) if launched else "stopped"
            raise UpmsError("schema_unsupported", reason="upgrade_interrupted", stage=stage,
                            maintenance=maintenance, cause=type(error).__name__) from None
    return report


UPGRADE_STATUS_SECONDS = 30
UNIX_PATH_MAX = 107                 # sun_path holds 108 bytes, the terminating NUL included


def _stop_owned(cfg: config.Config, record: dict | None) -> str:
    """After a failure: stop the server only if the launch record owns it, and remove the attempt's
    private files only after a verified stop (M3). ``stopped`` or ``unverified``."""
    from . import daemon as d

    try:
        if d.pg_status(cfg, timeout=UPGRADE_STATUS_SECONDS) == "running":
            if not d.owns_server(cfg, record, d.postmaster_identity(cfg)):
                return "unverified"                         # not proven ours: nothing is stopped
            if not d.pg_stop_verified(cfg):
                return "unverified"
    except UpmsError:
        return "unverified"
    _remove_private(cfg, record)
    return "stopped"


def _remove_private(cfg: config.Config, record: dict | None) -> None:
    """A verified-stopped attempt's private socket directory, then its launch record (M3). Only a
    directory named ``upgrade-*`` directly under the runtime directory is removed."""
    import shutil

    from . import daemon as d

    socket_dir = (record or {}).get("socket_dir")
    if (isinstance(socket_dir, str) and os.path.dirname(socket_dir) == os.path.dirname(cfg.socket)
            and os.path.basename(socket_dir).startswith("upgrade-")):
        shutil.rmtree(socket_dir, ignore_errors=True)
    d.remove_launch_record(cfg)


def _bootstrap(path: str, quota_bytes: int) -> None:
    """Run the core process's bootstrap mode on the new instance (F-I8A-03)."""
    package_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in (package_root, os.environ.get("PYTHONPATH")) if p)}
    r = subprocess.run([sys.executable, "-P", "-m", "upms.daemon", "--config", path, "--bootstrap",
                        "--quota-bytes", str(quota_bytes)], env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, cwd=os.path.dirname(path))
    if r.returncode != 0 or r.stdout.strip() != b"upmsd: bootstrapped":
        raise RuntimeError("upmsd's bootstrap failed: " + r.stderr.decode("utf-8", "replace").strip()[-500:])


# ------------------------------------------------------------------ commands through upmsd

def _client(cfg: config.Config) -> Client:
    return Client.from_places(cfg.socket, credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir),
                              "cli")


def _init_directories() -> tuple[str, str, str]:
    home = os.path.expanduser("~")
    config_home = os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    data_home = os.environ.get("XDG_DATA_HOME") or os.path.join(home, ".local", "share")
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    runtime_dir = os.path.join(runtime, "upms") if runtime else f"/tmp/upms-{os.geteuid()}"
    return os.path.join(data_home, "upms"), os.path.join(config_home, "upms"), runtime_dir


def _default_config() -> str:
    return os.environ.get("UPMS_CONFIG") or os.path.join(_init_directories()[1], "config.toml")


_TERMINAL_MARK = re.compile(rb"(\x1b\[(?:200~|201~|\?2004;[0-4]\$y))")
_PASTE_START = b"\x1b[200~"
_PASTE_END = b"\x1b[201~"
_PASTE_ENABLED = (b"\x1b[?2004;1$y", b"\x1b[?2004;3$y")


def _prompt_input(prompt: str) -> tuple[str, list | None]:
    """Read a terminal line, including embedded newlines in bracketed paste."""
    limit = capture.MAX_INLINE_BYTES
    if not (sys.stdin.isatty() and sys.stderr.isatty()
            and os.ttyname(sys.stdin.fileno()) == os.ttyname(sys.stderr.fileno())):
        return sys.stdin.read(limit + 1), None

    parts = bytearray()
    runs = []
    confirming = True
    confirmed = pasted = seen_paste = ambiguous = False
    remaining = limit + 1
    sys.stderr.write(prompt + "\x1b[?2004h\x1b[?2004$p")
    sys.stderr.flush()
    try:
        while remaining > 0:
            line = sys.stdin.buffer.readline(remaining)
            if not line:
                break
            remaining -= len(line)
            for field in _TERMINAL_MARK.split(line):
                if not field:
                    continue
                if field == _PASTE_START:
                    ambiguous |= pasted
                    pasted = seen_paste = True
                    confirming = False
                elif field == _PASTE_END:
                    ambiguous |= not pasted
                    pasted, confirming = False, False
                elif _TERMINAL_MARK.fullmatch(field):
                    confirmed = confirming and field in _PASTE_ENABLED
                    ambiguous |= not confirming
                    confirming = False
                else:
                    confirming = False
                    if not pasted:
                        field = field.removesuffix(b"\n")
                    if not field:
                        continue
                    # An end marker could itself be clipboard text.
                    mode = "R" if seen_paste else "A"
                    start = len(parts)
                    parts.extend(field)
                    if runs and runs[-1][2] == mode:
                        runs[-1][1] = len(parts)
                    else:
                        runs.append([start, len(parts), mode])
            if not pasted:
                break
    finally:
        sys.stderr.write("\x1b[?2004l")
        sys.stderr.flush()
    if remaining == 0:
        raise UpmsError("capture_rejected", reason="too_large")
    # An unsupported terminal, incomplete paste or altered control sequence
    # cannot establish direct input.
    trusted = confirmed and not (pasted or ambiguous or b"\x1b" in parts)
    return bytes(parts).decode("utf-8"), runs if trusted and runs else None


def _print_released(client, reply, *, as_json=False):
    envelope = json.loads(reply["envelope"])
    right = reply.get("right_id")
    if right is None and as_json:
        print(json.dumps({"envelope": envelope, "result": None, "rendering": None}, ensure_ascii=False))
        return int(envelope["error"] is not None)
    if envelope["error"] is not None and right is None:
        print(f"upms: refused: {envelope['error']['error']}", file=sys.stderr)
        return 1
    if right is None:
        print(json.dumps(envelope, sort_keys=True))
        return 0
    client.call("begin_send", right_id=right)
    # A connection lost during a bounded write must take its send owner with it.
    timer = threading.Timer(1.0, os._exit, (3,))
    timer.start()
    try:
        if as_json:
            print(json.dumps({"envelope": envelope, "result": json.loads(reply["result"]),
                              "rendering": reply["content"]}, ensure_ascii=False), flush=True)
        else:
            print(reply["envelope"], reply["result"], reply["content"], sep="\n", flush=True)
    finally:
        timer.cancel()
    client.call("end_send", right_id=right)
    return int(envelope["error"] is not None)


def _delete(client, targets=None, *, reissue=None):
    fields = ({"targets": targets, "request_id": new_id()} if reissue is None
              else {"preview_ref": reissue["preview_ref"]})
    first = reissue["page"] if reissue is not None else None
    while True:
        reply = first if first is not None else client.call("delete_preview", **fields)
        first = None
        if _print_released(client, reply):
            return 1
        if reply.get("result") is None:
            return 1
        document = json.loads(reply["result"])
        continuation = document.get("continuation_token")
        if continuation is None:
            break
        fields["continuation_token"] = continuation
    token = document.get("confirmation_token")
    if token is None:
        return 1
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise UpmsError("forbidden", reason="interactive_confirmation_required")
    if document.get("bulk"):
        estimate = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(timespec="seconds")
        print(f"Bulk deletion is cancellable for one hour after confirmation. "
              f"Estimated execute_at if confirmed now is {estimate}. The receipt gives the committed time.",
              flush=True)
    try:
        answer = input("Confirm deletion by typing yes: ")
    except EOFError:
        return 1
    if answer != "yes":
        return 0
    request = new_id() if reissue is None else reissue["request_id"]
    return _print_released(client, client.call("delete_confirm", confirmation_token=token, request_id=request))


def _backup_args(sub):
    backup = sub.add_parser("backup").add_subparsers(dest="action", required=True)
    backup.add_parser("status")
    inventory = backup.add_parser("inventory")
    inventory.add_argument("--rescan", action="store_true")
    run = backup.add_parser("run")
    run.add_argument("--target")
    reconcile = backup.add_parser("reconcile")
    reconcile.add_argument("restore_id")
    reconcile.add_argument("--reason", required=True)
    selection = reconcile.add_mutually_exclusive_group(required=True)
    selection.add_argument("--targets", nargs="+")
    selection.add_argument("--none", action="store_true")
    for action in ("enable", "new-recovery-key", "disable", "enable-replica", "disable-replica"):
        command = backup.add_parser(action)
        command.add_argument("--reason", required=True)
        if action == "enable":
            command.add_argument("--target-settings", action="append", default=[], help="one target as JSON")
    target = backup.add_parser("target").add_subparsers(dest="target_action", required=True)
    for action in ("add", "set", "remove"):
        command = target.add_parser(action)
        command.add_argument("--reason", required=True)
        if action == "remove":
            command.add_argument("target_id")
        else:
            command.add_argument("settings", help="one target as a JSON object")


def _backup_authorization(reason):
    if not sys.stdin.isatty() or not sys.stderr.isatty():
        raise UpmsError("forbidden", reason="interactive_reauthentication_required")
    return {"credential": getpass.getpass("Owner credential: ").strip(), "reason": reason}


def _backup(client, args):
    action = args.action
    if action in ("status", "inventory", "run", "reconcile"):
        fields = {}
        if action == "inventory":
            fields["rescan"] = args.rescan
        elif action == "run" and args.target is not None:
            fields["target"] = args.target
        elif action == "reconcile":
            fields = {**_backup_authorization(args.reason), "restore_id": args.restore_id,
                      "targets": args.targets or [], "none": args.none}
        result = client.call("backup_" + action, **fields)
        print(json.dumps(result, sort_keys=True))
        return int(any(out["state"] != "current" for out in result.get("outcomes", []))
                   or action == "reconcile" and result["state"] == "open")

    fields = {**_backup_authorization(args.reason), "request_id": new_id()}
    current = client.call("backup_status")["configuration"] or {"revision_no": 0, "targets": []}
    fields["expected_revision"] = current["revision_no"]
    if action in ("enable", "new-recovery-key"):
        if action == "enable" and current["revision_no"] > 0 and current["targets"]:
            raise UpmsError("revision_conflict", reason="archive_already_enabled")
        if action == "enable" and args.target_settings:
            try:
                fields["targets"] = [json.loads(item) for item in args.target_settings]
            except ValueError:
                raise UpmsError("plan_invalid", reason="backup_target") from None
        offer = client.call("backup_kit", credential=fields["credential"], reason=args.reason)
        print(offer["kit"], file=sys.stderr, flush=True)
        fields["confirmation"] = input("Enter the confirmation code from the saved kit: ").strip().lower()
    elif action == "disable":
        fields["targets"] = []
    elif action in ("enable-replica", "disable-replica"):
        fields["replica_enabled"] = action == "enable-replica"
    else:
        existing = {t["target_id"]: t for t in current["targets"]}
        if args.target_action == "remove":
            if existing.pop(args.target_id, None) is None:
                raise UpmsError("not_found_or_unauthorized")
        else:
            try:
                settings = json.loads(args.settings)
                identity = settings["target_id"]
                if not isinstance(identity, str):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                raise UpmsError("plan_invalid", reason="backup_target") from None
            if (identity in existing) != (args.target_action == "set"):
                raise UpmsError("revision_conflict", reason="backup_target")
            existing[identity] = settings
        fields["targets"] = list(existing.values())
    print(json.dumps(client.call("backup_config_set", **fields), sort_keys=True))
    return 0


def _restore_args(sub):
    from .restore_command import add_arguments

    parser = sub.add_parser("restore")
    parser.add_argument("action", nargs="?", choices=("test", "acknowledge-unproven", "attest-continuity",
                                                       "resolve", "review", "repair-payloads"))
    parser.add_argument("subject", nargs="?")
    parser.add_argument("--review-settings")
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--set-aside", action="store_true")
    choices.add_argument("--reissue", action="store_true")
    add_arguments(parser)


def _restore_job(config_path, args):
    command = [sys.executable, "-m", "upms.daemon", "--config", config_path, "--restore-job"]
    fields = ("archive", "kit", "recovery_key", "reason", "replica_log", "fault_class", "source", "kms",
              "mirror", "credentials_from", "physical_id")
    for field in fields:
        value = getattr(args, field)
        if value is not None:
            command += ["--from" if field == "source" else "--" + field.replace("_", "-"), value]
    if args.test or args.action == "test":
        command.append("--test")
    source = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in (source, os.environ.get("PYTHONPATH")) if p)}
    return subprocess.run(command, env=env, check=False, pass_fds=egress.backup_role_fds()).returncode


def _restore_owner(client, args):
    from .restore_command import _approved

    if args.action == "repair-payloads":
        if args.subject is not None or not all((args.archive, args.kit, args.recovery_key)):
            raise UpmsError("plan_invalid", reason="repair_arguments")
        archive_name = os.path.abspath(args.archive) if os.path.isfile(args.archive) else args.archive
        reply = client.call("restore_repair_payloads", archive=archive_name,
                            kit=os.path.abspath(args.kit), recovery_key=os.path.abspath(args.recovery_key))
        print(json.dumps(reply, sort_keys=True))
        return 0
    if not args.reason or args.subject is None:
        raise UpmsError("plan_invalid", reason="restore_subject_and_reason")
    if args.action in ("acknowledge-unproven", "attest-continuity"):
        status = client.call("status")
        waiting = status.get("restore_unproven") or status.get("restore_incomplete", {})
        if waiting.get("restore_id") != args.subject:
            raise UpmsError("plan_invalid", reason="no_unproven_restore")
        if args.action == "acknowledge-unproven":
            warning = status.get("acknowledgment_warning")
            if warning is None:
                raise UpmsError("plan_invalid", reason="no_unproven_archive_restore")
            if not _approved(warning):
                return 0
            reply = client.call("restore_acknowledge", restore_id=args.subject, confirmed=True,
                                **_backup_authorization(args.reason))
        else:
            candidate = status.get("continuity_candidate")
            if candidate is None:
                raise UpmsError("plan_invalid", reason="no_continuity_candidate")
            print(json.dumps(candidate, sort_keys=True), flush=True)
            choice = input("Was replication continuously enabled after the displayed head? Type yes or unknown: ")
            if choice not in ("yes", "unknown"):
                return 1
            reply = client.call("restore_attest_continuity", restore_id=args.subject,
                                candidate_digest=candidate["candidate_digest"], answer=choice,
                                **_backup_authorization(args.reason))
    else:
        fields = _backup_authorization(args.reason)
        if args.action == "resolve":
            try:
                position = int(args.subject)
            except ValueError:
                raise UpmsError("plan_invalid", reason="restore_position") from None
            if not (args.set_aside or args.reissue):
                raise UpmsError("plan_invalid", reason="restore_resolution_choice")
            offer = client.call("restore_resolve", position=position, **fields)
            kind = offer["kind"]
            print(json.dumps(offer, sort_keys=True), flush=True)
            while "target_offset" in offer:
                offer = client.call("restore_resolve", position=position, target_offset=offer["target_offset"],
                                    **fields)
                print(json.dumps(offer, sort_keys=True), flush=True)
            if args.set_aside and kind in ("correction", "redaction"):
                print("Setting this entry aside applies neither the correction nor the redaction. The original stays"
                      " in force, and its text can be served again once its payload is available. To change that,"
                      " correct, redact or delete it by a new request.", flush=True)
            if not _approved("Resolve this entry?"):
                return 0
            choice = "set_aside" if args.set_aside else "reissue"
            reply = client.call("restore_resolve", position=position, choice=choice,
                                request_id=f"resolve:{position}:{choice}", **fields)
            if "reissue_confirmation" in reply:
                return _delete(client, reissue=reply["reissue_confirmation"])
        else:
            offer = client.call("restore_review", scope=args.subject, **fields)
            print(json.dumps(offer, sort_keys=True), flush=True)
            bindings = {"eligible_processors": offer["eligible_processors"], "entries": offer["permission_entries"],
                        "default_session_grant": offer["default_session_grant"]}
            if args.review_settings is not None:
                with open(args.review_settings) as f:
                    changes = json.load(f)
                if not isinstance(changes, dict) or set(changes) - bindings.keys():
                    raise UpmsError("plan_invalid", reason="review_arguments")
                bindings.update(changes)
                print(json.dumps(bindings, sort_keys=True), flush=True)
            if not _approved("Approve the scope bindings?"):
                return 0
            processors = bindings["eligible_processors"]
            if isinstance(processors, list) and "upms.lang" in processors and offer.get("language_binding") is not None:
                bindings["language_binding"] = offer["language_binding"]
            reply = client.call("restore_review", scope=args.subject, request_id=new_id(),
                                restore_id=offer["restore_id"], **bindings, **fields)
    print(json.dumps(reply, sort_keys=True))
    return int(reply.get("outcome") == "void" or reply.get("resolution", {}).get("outcome") == "void")


def main(argv: list[str] | None = None) -> int:
    try:
        disable_dumps()
    except (OSError, RuntimeError, ValueError, AttributeError):
        print("upms: crash_dump_protection_unavailable", file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(prog="upms")
    ap.add_argument("--config", default=None, help="the instance's configuration file")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--data-dir")
    p.add_argument("--config-dir")
    p.add_argument("--runtime-dir")
    p.add_argument("--pg-bin", default=os.path.dirname(sys.executable))
    p.add_argument("--embedding-model-dir")
    sub.add_parser("upgrade", help="apply pending schema migrations with the instance stopped")
    p = sub.add_parser("add")
    p.add_argument("text", nargs="?")
    p.add_argument("--file")
    sub.add_parser("save-checkpoint", help="enter a structured checkpoint directly from standard input")
    sub.add_parser("record-coordination", help="read a key offer or record coordination from JSON on stdin")
    sub.add_parser("close-coordination", help="close coordination with JSON on stdin")
    for command in ("correct", "suppress", "lift-suppression", "redact"):
        sub.add_parser(command, help="apply a lifecycle operation from JSON on standard input")
    p = sub.add_parser("delete")
    p.add_argument("revisions", nargs="*")
    p.add_argument("--scope")
    p.add_argument("--tag")
    p.add_argument("--logical-id")
    p = sub.add_parser("cancel-deletion")
    p.add_argument("deletion_id")
    p = sub.add_parser("deletion-status")
    p.add_argument("deletion_id")
    p.add_argument("--fresh-preview", action="store_true")
    p.add_argument("--continuation-token")
    p = sub.add_parser("deletion")
    acts = p.add_subparsers(dest="action", required=True)
    for action in ("attest-copy", "attest-no-outside-copies"):
        attest = acts.add_parser(action)
        attest.add_argument("deletion_id")
        if action == "attest-copy":
            attest.add_argument("copy")
            attest.add_argument("--reason", required=True)
    for command in ("overview", "context", "history", "evidence", "expand"):
        p = sub.add_parser(command)
        if command == "overview":
            p.add_argument("--level", choices=("L0", "L1"), default="L0")
            p.add_argument("--scope")
        if command == "history":
            p.add_argument("logical_id")
        if command == "evidence":
            p.add_argument("item")
        if command == "expand":
            p.add_argument("revision", nargs="?")
            p.add_argument("--span", type=int)
            p.add_argument("--neighbors", type=int)
        p.add_argument("--task-ref")
        p.add_argument("--detail", choices=("index", "excerpt", "full"))
        p.add_argument("--max-content", type=int)
        p.add_argument("--continuation-token")
    for command in ("search", "discover"):
        p = sub.add_parser(command)
        p.add_argument("--json", action="store_true")
        p.add_argument("--filters", type=json.loads)
        p.add_argument("--plan-ref")
        p.add_argument("--continuation-token")
        p.add_argument("--detail", choices=("index", "excerpt", "full"))
        p.add_argument("--task-ref")
        if command == "search":
            p.add_argument("query_text", nargs="?")
            p.add_argument("--semantic-text")
            p.add_argument("--alternative", dest="alternatives", action="append")
            p.add_argument("--routes", type=json.loads)
            p.add_argument("--page-size", type=int)
            p.add_argument("--intent")
            p.add_argument("--consequence-class")
            p.add_argument("--min-position")
    p = sub.add_parser("approve")
    p.add_argument("approval_ref")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("set-session-grant")
    p.add_argument("session_id")
    p.add_argument("--expected-revision", type=int, required=True, help="0 selects the configured default")
    p.add_argument("--allow", nargs="*", default=[], choices=sorted(bootstrap.DEFAULT_SESSION_GRANT),
                   help="the complete set of allowed rights")
    for command in ("set-permissions", "set-scope-config", "add-restriction-tag"):
        sub.add_parser(command, help="read the owner's control arguments from JSON on standard input")
    p = sub.add_parser("explain-access")
    p.add_argument("target", nargs="?")
    p.add_argument("--session")
    p.add_argument("--detail", choices=["index", "full"], default="full")
    p = sub.add_parser("config")
    p.add_argument("action", choices=["apply"])
    sub.add_parser("ping")
    sub.add_parser("status")
    sub.add_parser("explain-capture")
    sub.add_parser("hostcheck").add_argument("--json", action="store_true")
    _backup_args(sub)
    _restore_args(sub)
    keys = sub.add_parser("keys").add_subparsers(dest="action", required=True)
    keys.add_parser("rotate-scope").add_argument("--scope")
    rotate = keys.add_parser("rotate-index")
    rotate.add_argument("--scope")
    rotate.add_argument("--request-id")
    p = sub.add_parser("rebuild")
    p.add_argument("--tier", choices=["E1", "E2", "A"], required=True)
    a = ap.parse_args(argv)

    if a.cmd == "init":
        data_dir, config_dir, runtime_dir = _init_directories()
        model = {"embedding_model_dir": a.embedding_model_dir} if a.embedding_model_dir is not None else {}
        try:
            path = init(data_dir=a.data_dir or data_dir, config_dir=a.config_dir or config_dir,
                        runtime_dir=a.runtime_dir or runtime_dir, pg_bin=a.pg_bin, **model)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            print(f"upms: initialization failed: {type(error).__name__}", file=sys.stderr)
            return 1
        print(f"initialized; configuration: {path}")
        print(f"start the memory core with: upmsd --config {path}")
        return 0
    try:
        config_path = a.config or _default_config()
        cfg = config.load(config_path)
    except (OSError, config.ConfigError) as e:
        print(f"upms: invalid configuration: {e}", file=sys.stderr)
        return 2
    if a.cmd == "upgrade":
        hook = None
        if armed := os.environ.get("UPMS_TEST_FAILPOINTS"):
            from .delivery import Failpoints

            hook = Failpoints.parse(armed, log=lambda name: print(f"upms: failpoint {name}", file=sys.stderr,
                                                                  flush=True)).hit
        try:
            report = upgrade(cfg, hook=hook)
        except UpmsError as error:
            verb = "failed" if "stage" in error.fields else "refused"
            print(f"upms: upgrade {verb}: {json.dumps(error.to_dict(), sort_keys=True)}", file=sys.stderr)
            return 3
        except (OSError, RuntimeError, subprocess.SubprocessError, psycopg.Error) as error:
            print(f"upms: upgrade failed: {type(error).__name__}", file=sys.stderr)
            return 1
        print(json.dumps({"applied": report.applied, "resumed": report.resumed, "version": report.version},
                         sort_keys=True))
        return 0
    try:
        if a.cmd == "restore" and a.action in (None, "test"):
            return _restore_job(config_path, a)
        with _client(cfg) as cl:
            greeting = getattr(cl, "hello", None)
            if isinstance(greeting, dict):
                for finding in greeting.get("hostcheck_notices", []):
                    print(f"upms hostcheck: {finding['level']} {finding['check']}: {finding['summary']}",
                          file=sys.stderr)
            if a.cmd == "ping":
                print(cl.call("ping"))
            elif a.cmd == "status":
                print(json.dumps(cl.call("status"), sort_keys=True))
            elif a.cmd == "hostcheck":
                report = cl.call("hostcheck")
                if a.json:
                    print(json.dumps(report, sort_keys=True))
                else:
                    hostcheck.checker.print_findings(report["findings"])
            elif a.cmd == "explain-capture":
                print(json.dumps(cl.call("explain_capture"), sort_keys=True))
            elif a.cmd == "backup":
                return _backup(cl, a)
            elif a.cmd == "restore":
                return _restore_owner(cl, a)
            elif a.cmd == "keys":
                scope = {"scope": a.scope} if a.scope is not None else {}
                if a.action == "rotate-index":
                    request = a.request_id or new_id()
                    result = {"request_id": request, **cl.call("index_key_rotate", request_id=request, **scope)}
                else:
                    result = cl.call("scope_key_rotate", **scope)
                print(json.dumps(result, sort_keys=True))
            elif a.cmd == "save-checkpoint":
                try:
                    entered, modes = _prompt_input("Checkpoint JSON: ")
                    fields = json.loads(entered)
                    if not isinstance(fields, dict) or set(fields) & {
                            "request_id", "marks", "input_mode", "typed_at_prompt"}:
                        raise ValueError
                    if modes and all(mode == "A" for _, _, mode in modes):
                        fields["typed_at_prompt"] = True
                except (ValueError, UnicodeError):
                    print("upms: invalid checkpoint input", file=sys.stderr)
                    return 2
                r = cl.call("save_checkpoint", request_id=new_id(), **fields)
                envelope = json.loads(r["envelope"])
                if envelope["error"] is not None:
                    print(f"upms: refused: {envelope['error']['error']}", file=sys.stderr)
                    return 1
                print(envelope["result"]["revision_id"])
            elif a.cmd in ("record-coordination", "close-coordination", "correct", "suppress",
                           "lift-suppression", "redact"):
                try:
                    fields = json.load(sys.stdin)
                    if not isinstance(fields, dict):
                        raise ValueError
                except (ValueError, UnicodeError):
                    print("upms: invalid operation input", file=sys.stderr)
                    return 2
                fields.setdefault("request_id", new_id())
                return _print_released(cl, cl.call(a.cmd.replace("-", "_"), **fields))
            elif a.cmd == "delete":
                plan = {name: value for name, value in
                        (("scope", a.scope), ("tag", a.tag), ("logical_id", a.logical_id)) if value is not None}
                if bool(a.revisions) == bool(plan):
                    ap.error("delete needs either revision identities or a plan")
                return _delete(cl, a.revisions or {"plan": plan})
            elif a.cmd == "cancel-deletion":
                return _print_released(cl, cl.call("cancel_deletion", deletion_id=a.deletion_id, request_id=new_id()))
            elif a.cmd == "deletion-status":
                fields = {"deletion_id": a.deletion_id, "fresh_preview": a.fresh_preview}
                if a.continuation_token is not None:
                    fields["continuation_token"] = a.continuation_token
                return _print_released(cl, cl.call("deletion_status", **fields))
            elif a.cmd == "deletion":
                fields = {"copy": a.copy, **_backup_authorization(a.reason)} if a.action == "attest-copy" else {}
                return _print_released(cl, cl.call("deletion_attest", deletion_id=a.deletion_id, request_id=new_id(),
                                                    kind=a.action.replace("-", "_"), **fields))
            elif a.cmd in ("overview", "context", "history", "evidence", "expand"):
                fields = {k: getattr(a, k) for k in ("task_ref", "detail", "max_content", "continuation_token")
                          if getattr(a, k) is not None}
                if a.cmd == "overview":
                    fields.update(level=a.level)
                    if a.scope is not None:
                        fields["scope"] = a.scope
                if a.cmd == "history":
                    fields["logical_id"] = a.logical_id
                if a.cmd == "evidence":
                    fields["item"] = a.item
                if a.cmd == "expand":
                    for key in ("revision", "span", "neighbors"):
                        if (value := getattr(a, key)) is not None:
                            fields[key] = value
                    if "continuation_token" in fields:
                        fields["continuation"] = fields.pop("continuation_token")
                    return _print_released(cl, cl.call("expand", **fields))
                return _print_released(cl, cl.call("get_" + a.cmd, **fields))
            elif a.cmd in ("search", "discover", "approve"):
                fields = {k: v for k, v in vars(a).items()
                          if k not in ("cmd", "config", "json") and v is not None}
                if a.cmd == "approve":
                    result = cl.call("approve", **fields)
                    print(json.dumps(result, sort_keys=True))
                    return 0
                if a.cmd == "search":
                    fields["request_id"] = new_id()
                return _print_released(cl, cl.call(a.cmd, **fields), as_json=a.json)
            elif a.cmd == "set-session-grant":
                grant = {right: right in a.allow for right in bootstrap.DEFAULT_SESSION_GRANT}
                r = cl.call("set_session_grant", session_id=a.session_id, request_id=new_id(),
                            expected_revision=a.expected_revision, grant=grant)
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {r['result'].get('error')}", file=sys.stderr)
                    return 1
                print(r["result"]["revision_no"])
            elif a.cmd in ("set-permissions", "set-scope-config", "add-restriction-tag"):
                fields = json.load(sys.stdin)
                if not isinstance(fields, dict):
                    raise UpmsError("plan_invalid", reason="argument")
                fields.setdefault("request_id", new_id())
                result = cl.call(a.cmd.replace("-", "_"), **fields)
                print(json.dumps(result, sort_keys=True))
                return int(result["outcome"] != "committed")
            elif a.cmd == "explain-access":
                reply = cl.call("explain_access", target=a.target, detail=a.detail, session_id=a.session)
                envelope = json.loads(reply["envelope"])
                if envelope["error"] is not None:
                    print(f"upms: {envelope['error']['error']}", file=sys.stderr)
                    return 1
                print(json.dumps(envelope["result"], sort_keys=True))
            elif a.cmd == "config":
                r = cl.call("config_apply", request_id=new_id(), digest=cfg.digest)
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {r['result'].get('error')}", file=sys.stderr)
                    return 1
                state = "unchanged" if r["result"].get("unchanged") else "applied"
                print(f"configuration revision {r['result'].get('revision_no')} {state}; digest {cfg.digest}")
            elif a.cmd == "rebuild":
                rid = new_id()
                reply = cl.call("rebuild", tier=a.tier, request_id=rid)
                deadline = time.monotonic() + 60
                while reply["state"] == "pending" and time.monotonic() < deadline:
                    time.sleep(0.5)
                    reply = cl.call("rebuild", tier=a.tier, request_id=rid, status=True)
                print(f"{a.tier} rebuild {reply['state']}")
                return 0 if reply["state"] == "published" else 1
            elif a.cmd == "add":
                if a.file is not None and a.text is not None:
                    print("upms: give text or --file, not both", file=sys.stderr)
                    return 2
                if a.file is not None:
                    suffix = os.path.splitext(a.file)[1].lower()
                    kind = capture.FILE_SUFFIXES.get(suffix)
                    if kind is None:
                        raise UpmsError("capture_rejected", reason="file_type")
                    try:
                        fd = os.open(a.file, os.O_RDONLY | os.O_NONBLOCK)
                        with os.fdopen(fd, "rb") as f:
                            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                                raise UpmsError("capture_rejected", reason="file_type")
                            raw = f.read(capture.MAX_FILE_BYTES + 1)
                    except OSError:
                        raise UpmsError("capture_rejected", reason="file_unavailable") from None
                    if len(raw) > capture.MAX_FILE_BYTES:
                        raise UpmsError("capture_rejected", reason="too_large")
                    r = cl.call("capture_direct", request_id=new_id(), file_type=kind,
                                file_bytes=base64.b64encode(raw).decode("ascii"))
                else:
                    modes = None
                    try:
                        text = a.text
                        if text is None:
                            text, modes = _prompt_input("Memory: ")
                        size = len(text.encode("utf-8"))
                    except UnicodeError:
                        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
                    if size > capture.MAX_INLINE_BYTES:
                        raise UpmsError("capture_rejected", reason="too_large")
                    r = cl.call("capture_direct", request_id=new_id(), text=text, input_modes=modes)
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {r['result'].get('error')}", file=sys.stderr)
                    return 1
                print(r["result"]["revision_id"])
    except UpmsError as e:
        if e.code in ("recovery_log_unavailable", "restore_incomplete"):
            from .errors import restore_diagnostic

            print(f"upms: {restore_diagnostic(e)}", file=sys.stderr)
        else:
            print(f"upms: {e.code}" + "".join(f" {k}={v}" for k, v in e.fields.items()), file=sys.stderr)
        return 1
    except (OSError, ConnectionError) as e:
        print(f"upms: cannot reach upmsd: {type(e).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
