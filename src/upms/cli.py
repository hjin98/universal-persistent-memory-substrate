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
5. Run ``python -m upms.daemon --config <file> --bootstrap``, which creates the key store with the recovery-log key,
   the tenant with its credentials (the server key in the key store, each secret in a file of mode
   0600) and commits the file as configuration revision 1, attributed to the owner through
   ``cli``; then exits.
6. Stop the cluster. ``python -m upms.daemon --config <file>`` starts it again.

**``upms --config PATH upgrade``**: see ``upgrade.py`` (§5.4).
"""
from __future__ import annotations

import base64
import functools
import getpass
import json
import os
import stat
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import psycopg

from . import bootstrap, capture, config, credentials, egress, gateb_entry, hostcheck, terminal
from .client import Client, RequestEncodingError
from .db import migrate
from .errors import UpmsError, refusal
from .ids import is_id, new_id
from .process import disable_dumps
from .protocol import ProtocolError

GRANTED_ROLES = ("upms_core", "upms_worker", "upms_backup")
_CHECK_STATE = "If the reply is lost or refused, check the state before repeating this command."
_RETRY_ERRORS = ("release_unavailable", "release_revoked", "fenced", "pending",
                 "barrier_deadline_failed", "recovery_log_unavailable", "replica_unavailable",
                 "payload_unavailable")


def _new_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    os.mkdir(path, 0o700)            # refuses an existing directory: init never reuses one


def init(*, data_dir: str, config_dir: str, runtime_dir: str, pg_bin: str, database: str = "upms",
         quota_bytes: int = config.DEFAULT_SCOPE_QUOTA, binding: str = "conservative",
         allocation_bytes: int = config.DEFAULT_ALLOCATION, embedding_model_dir: str | None = None) -> str:
    """Provision a new instance; returns the configuration file's path."""
    data_dir, config_dir, runtime_dir = (os.path.abspath(p) for p in (data_dir, config_dir, runtime_dir))
    endpoint = SimpleNamespace(data_dir=data_dir, socket=os.path.join(runtime_dir, "upmsd.sock"))
    with gateb_entry.admit_direct(endpoint, gateb_entry.Transaction.LAUNCH,
                                 extra=(config_dir, runtime_dir), new_runtime=True):
        return _initialize(data_dir=data_dir, config_dir=config_dir, runtime_dir=runtime_dir, pg_bin=pg_bin,
                           database=database, quota_bytes=quota_bytes, binding=binding,
                           allocation_bytes=allocation_bytes, embedding_model_dir=embedding_model_dir)


def _initialize(*, data_dir, config_dir, runtime_dir, pg_bin, database, quota_bytes, binding,
                allocation_bytes, embedding_model_dir):
    pg_sock = os.path.join(runtime_dir, "pg")
    tenant = "t" + new_id()[:16]
    raw = config.render(tenant=tenant, data_dir=data_dir, socket=os.path.join(runtime_dir, "upmsd.sock"),
                        pg_socket_dir=pg_sock, pg_bin=os.path.abspath(pg_bin), database=database,
                        owner_dir=config_dir, service_dir=os.path.join(data_dir, "credentials"),
                        binding=binding, allocation_bytes=allocation_bytes, embedding_model_dir=embedding_model_dir)
    cfg = config.parse(raw)                   # a path that the file cannot name is refused before anything is made
    for p in (data_dir, config_dir, runtime_dir):
        _new_dir(p)
    os.mkdir(os.path.join(config_dir, "backup"), 0o700)
    for sub in ("keys", "objects", "log", "credentials"):
        os.mkdir(os.path.join(data_dir, sub), 0o700)
    os.mkdir(pg_sock, 0o700)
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


class OutputFailed(OSError):
    """An answer that was not written to its end."""


def _write_released(*texts) -> None:
    try:
        print(*texts, sep="\n", flush=True)
    except OSError as error:
        raise OutputFailed(type(error).__name__) from None


def _send_deadline():
    try:
        fd = sys.stderr.fileno()
        blocking = os.get_blocking(fd)
        os.set_blocking(fd, False)
        try:
            os.write(fd, b"upms: output deadline expired. The answer may be incomplete.\n")
        finally:
            os.set_blocking(fd, blocking)
    except (AttributeError, OSError, ValueError):
        pass
    finally:
        os._exit(3)


def _print_released(client, reply, *, as_json=False):
    from .delivery import render

    envelope = json.loads(reply["envelope"])
    right = reply.get("right_id")
    if right is None and as_json:
        print(render({"envelope": envelope, "result": None, "rendering": None}))
        return int(envelope["error"] is not None)
    if envelope["error"] is not None and right is None:
        print(f"upms: refused: {refusal(envelope['error'])}", file=sys.stderr)
        return 1
    if right is None:
        print(json.dumps(envelope, sort_keys=True))
        return 0
    if sys.stdout is None:                    # closed by the caller: nothing would be shown
        raise OutputFailed("closed")
    client.call("begin_send", right_id=right)
    # A connection lost during a bounded write must take its send owner with it.
    timer = threading.Timer(1.0, _send_deadline)
    timer.start()
    try:
        result = reply.get("result")
        if as_json:
            _write_released(render({"envelope": envelope, "result": json.loads(result) if result is not None else None,
                                    "rendering": reply.get("content")}))
        elif result is None:
            _write_released(reply["envelope"])
        else:
            _write_released(reply["envelope"], result, reply["content"])
    finally:
        timer.cancel()
    # Only a whole write ends the send. After a part of one this process exits, and upmsd settles the right (§13.2).
    client.call("end_send", right_id=right)
    return int(envelope["error"] is not None)


def _request_option(parser):
    parser.add_argument("--request-id", help="repeat a request with its original ID and input")


def _request_for(args, fields=None):
    fields = {} if fields is None else fields
    supplied = getattr(args, "request_id", None)
    if supplied is not None and "request_id" in fields and fields["request_id"] != supplied:
        raise UpmsError("plan_invalid", reason="request_id_conflict")
    request = supplied if supplied is not None else fields.get("request_id", None)
    if request is None and "request_id" not in fields:
        return new_id()
    if not is_id(request):
        raise UpmsError("plan_invalid", reason="request_id")
    return request


def _needs_retry(answer):
    return isinstance(answer, dict) and (
        answer.get("error") in _RETRY_ERRORS or answer.get("pending") is True
        or answer.get("result_available") is False)


def _retry_hint(command, request):
    if callable(command):
        command(request)
    elif command == "delete --retry-confirmation":
        print(f"upms: Run upms {command} --request-id {request} and paste the token from the original preview.",
              file=sys.stderr, flush=True)
    else:
        print(f"upms: Repeat upms {command} with the same arguments and input. Use --request-id {request}.",
              file=sys.stderr, flush=True)


def _settings_hint(command, fields, request):
    # The owner already supplied these settings. Reauthentication and kit codes are entered separately.
    settings = {key: value for key, value in fields.items() if key not in {"credential", "reason", "confirmation"}}
    if "confirmation" in fields:
        settings["confirm_kit"] = True
    print(f"upms: Run upms {command} --request-id {request} with the same --reason and instance. "
          "Paste these original settings when asked:", file=sys.stderr)
    print(json.dumps(settings, sort_keys=True), file=sys.stderr, flush=True)


def _retry_settings(allowed):
    try:
        settings = json.loads(terminal.read("Original request settings (JSON): ")[0])
    except ValueError:
        raise UpmsError("plan_invalid", reason="retry_settings") from None
    if not isinstance(settings, dict) or set(settings) - allowed:
        raise UpmsError("plan_invalid", reason="retry_settings")
    return settings


def _bound_call(client, operation, arguments=None, /, *, request_id, retry, render=None, **fields):
    if arguments is not None:
        fields = {**arguments, **fields}
    try:
        reply = client.call(operation, request_id=request_id, **fields)
        error = json.loads(reply["envelope"])["error"] if "envelope" in reply else reply.get("result")
        result = render(client, reply) if render is not None else reply
    except UpmsError as error:
        if _needs_retry(error.to_dict()):
            _retry_hint(retry, request_id)
        raise
    except (OSError, ProtocolError, KeyboardInterrupt):
        _retry_hint(retry, request_id)
        raise
    if _needs_retry(error) or _needs_retry(reply) or reply.get("outcome") == "pending":
        _retry_hint(retry, request_id)
    return result


def _confirm_delete(client, token, request):
    return _deletion_receipt(client, "delete_confirm", request, "delete --retry-confirmation",
                             confirmation_token=token)


def _deletion_receipt(client, operation, request, retry, **fields):
    def shown(client, reply):
        refused = _print_released(client, reply)
        result = json.loads(reply["result"]) if reply.get("result") else {}
        return refused, result.get("continuation_token")

    while True:
        refused, token = _bound_call(client, operation, request_id=request, retry=retry, render=shown, **fields)
        if refused or token is None:
            return refused
        fields["continuation_token"] = token


def _delete(client, targets=None, *, request=None, reissue=None):
    fields = ({"targets": targets, "request_id": request or new_id()} if reissue is None
              else {"preview_ref": reissue["preview_ref"]})
    first = reissue["page"] if reissue is not None else None
    while True:
        if reissue is None:
            def page(client, reply):
                return _print_released(client, reply), reply

            refused, reply = _bound_call(client, "delete_preview", retry="delete", render=page, **fields)
        else:
            reply = first if first is not None else client.call("delete_preview", **fields)
            refused = _print_released(client, reply)
        first = None
        if refused:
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
        answer = terminal.answer("Confirm deletion by typing yes: ")
    except EOFError:
        return 1
    if answer != "yes":
        return 0
    return _confirm_delete(client, token, new_id() if reissue is None else reissue["request_id"])


def _attest_outside(client, args):
    token = args.retry
    answer = "retry"
    if token is None:
        fields = {"waiting": True} if args.waiting else {"deletion_id": args.deletion_id}
        offered = client.call("deletion_outside_question", **fields)
        if not offered["questions"]:
            print("No deletions are ready for the outside-copy answer.")
            return 0
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            raise UpmsError("forbidden", reason="interactive_confirmation_required")
        for question in offered["questions"]:
            print(json.dumps(question, ensure_ascii=True, indent=2), flush=True)
        try:
            answer = terminal.answer("Confirm the outside-copy claim for the deletions shown by typing yes: ")
        except EOFError:
            return 1
        if answer != "yes":
            return 0
        token = offered["confirmation_token"]
        print(f"To recover results after interruption, use --retry {token}", file=sys.stderr, flush=True)
    results = client.call("deletion_outside_answer", confirmation_token=token, answer=answer)["items"]
    for item in results:
        print(json.dumps(item, sort_keys=True), flush=True)
    return int(any("error" in item for item in results))


def _backup_args(sub):
    backup = sub.add_parser("backup", help="make archives and choose where they go")
    backup = backup.add_subparsers(dest="action", required=True)
    backup.add_parser("status", help="show the backup settings, the copies and the warnings")
    inventory = backup.add_parser("inventory", help="list the known copies",
                                  epilog="A rescan can change state. " + _CHECK_STATE)
    inventory.add_argument("--rescan", action="store_true")
    run = backup.add_parser("run", help="make an archive now", epilog=_CHECK_STATE)
    run.add_argument("--target")
    reconcile = backup.add_parser("reconcile", help="after a restore, say which targets hold earlier copies",
                                  epilog=_CHECK_STATE)
    reconcile.add_argument("restore_id")
    reconcile.add_argument("--reason", required=True)
    selection = reconcile.add_mutually_exclusive_group(required=True)
    selection.add_argument("--targets", nargs="+")
    selection.add_argument("--none", action="store_true")
    retry = backup.add_parser("retry", help="repeat a backup settings request with the original settings")
    retry.add_argument("--request-id", required=True)
    retry.add_argument("--reason", required=True)
    for action, about in (("enable", "start archives, with a new recovery kit"),
                          ("new-recovery-key", "make a new recovery kit for later archives"),
                          ("disable", "stop archives"), ("enable-replica", "start use of the online replica"),
                          ("disable-replica", "stop use of the online replica")):
        command = backup.add_parser(action, help=about, epilog=("A recovery kit offer can change state. " + _CHECK_STATE
                                                     if action in ("enable", "new-recovery-key") else None))
        command.add_argument("--reason", required=True)
        if action == "enable":
            command.add_argument("--target-settings", action="append", default=[], help="one target as JSON")
    target = backup.add_parser("target", help="change where archives go")
    target = target.add_subparsers(dest="target_action", required=True)
    for action, about in (("add", "add a target"), ("set", "change a target"), ("remove", "remove a target")):
        command = target.add_parser(action, help=about)
        command.add_argument("--reason", required=True)
        if action == "remove":
            command.add_argument("target_id")
        else:
            command.add_argument("settings", help="one target as a JSON object")


def _backup_authorization(reason):
    if not sys.stdin.isatty() or not sys.stderr.isatty():
        raise UpmsError("forbidden", reason="interactive_reauthentication_required")
    return {"credential": getpass.getpass("Owner credential: ").strip(), "reason": reason}


def _show_recovery_kit(kit):
    print(kit, file=sys.stderr, flush=True)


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
        try:
            result = client.call("backup_" + action, **fields)
        except UpmsError as error:
            if action == "run" and (outcomes := error.fields.pop("outcomes", None)):
                print(json.dumps({"outcomes": outcomes}, sort_keys=True))
            raise
        print(json.dumps(result, sort_keys=True))
        return int(any(out["state"] != "current" for out in result.get("outcomes", []))
                   or action == "reconcile" and result["state"] == "open")

    fields = _backup_authorization(args.reason)
    if action == "retry":
        request = _request_for(args)
        settings = _retry_settings({"expected_revision", "targets", "replica_enabled", "confirm_kit"})
        if type(settings.get("expected_revision")) is not int or type(settings.get("confirm_kit", False)) is not bool:
            raise UpmsError("plan_invalid", reason="retry_settings")
        if settings.pop("confirm_kit", False):
            settings["confirmation"] = getpass.getpass("Original kit confirmation code: ").strip().lower()
        fields.update(settings)
        try:
            return _set_backup(client, request, fields)
        except UpmsError as error:
            if error.fields.get("reason") == "kit_not_confirmed":
                print("upms: The original kit offer is no longer active. Check backup status before asking for a kit.",
                      file=sys.stderr)
            raise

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
        _show_recovery_kit(offer["kit"])
        fields["confirmation"] = terminal.answer("Enter the confirmation code from the saved kit: ").strip().lower()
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
    return _set_backup(client, new_id(), fields)


def _set_backup(client, request, fields):
    retry = functools.partial(_settings_hint, "backup retry", fields)
    result = _bound_call(client, "backup_config_set", request_id=request, retry=retry, **fields)
    try:
        result = {**result, "protection": client.call("backup_status")}     # core §12.7, as it is after the change
    except (UpmsError, OSError, ProtocolError):
        print("upms: The change is saved. Its protection statement could not be read: run \"upms backup status\".",
              file=sys.stderr)
    print(json.dumps(result, sort_keys=True))
    return 0


def _restore_args(sub):
    from .restore_command import add_arguments

    parser = sub.add_parser(
        "restore", help="restore an instance, test an archive or finish a restore",
        epilog="Acknowledge-unproven, attest-continuity, repair-payloads and live preparation can change state. "
        + _CHECK_STATE)
    parser.add_argument("action", nargs="?", choices=("test", "acknowledge-unproven", "attest-continuity",
                                                       "resolve", "review", "repair-payloads"))
    parser.add_argument("subject", nargs="?")
    parser.add_argument("--review-settings")
    parser.add_argument("--renew-binding", action="store_true", help="renew the reviewed language processor binding")
    parser.add_argument("--request-id", help="for resolve and review, repeat with the original ID")
    parser.add_argument("--retry-settings", action="store_true",
                        help="for review, paste the settings from the interrupted request")
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--set-aside", action="store_true")
    choices.add_argument("--reissue", action="store_true")
    add_arguments(parser)


def _confirm_upgrade(offer) -> bool:
    """D4 §5.4 point 3: what the owner sees before an upgrade, and the owner's yes."""
    from .restore_command import _approved

    print(f"The newest verified archive: {offer['archive_id']}\n"
          f"Its time: {offer['time']}\nIts cut: {offer['cut']}\n"
          f"Commit positions in the store after the cut: {offer['positions_after_cut']}\n\n{offer['warning']}\n", flush=True)
    return _approved("A completed upgrade cannot be undone. Upgrade this instance?")


_WAY_BACK = ("The way back is a restore into another data directory; this one stays as it is. See"
             " \"A way back without the mark\" in src/upms/README.md.")
_UPGRADE_HELP = {
    "instance_busy": "Stop upmsd, every worker, upms-backup and the instance's PostgreSQL first.",
    "cluster_target_unverified": "Check that the configured data directory is the stopped instance's own PostgreSQL cluster.",
    "cluster_status_unknown": "Check the PostgreSQL data directory and pg_ctl diagnostics, then verify the cluster is stopped.",
    "runtime_directory": "Check that the instance's socket directory exists, is private and is owned by the instance user.",
    "child_reaping_unavailable": "Rerun upms upgrade as a standalone command so it can wait for its PostgreSQL child.",
    "configuration_unreadable": "Check that PostgreSQL can read its settings and that postmaster.opts is valid.",
    "maintenance_profile": (
        "Set archive_mode=off and clear archive_command, archive_library, restore_command, primary_conninfo, "
        "primary_slot_name, archive_cleanup_command, recovery_end_command, shared_preload_libraries, "
        "session_preload_libraries and local_preload_libraries. "
        "Use the stopped primary with local WAL, no alternate tablespaces, recovery signals, logical WAL or enabled subscriptions. "
        "Apply these settings also to the last PostgreSQL start, then stop it and retry."),
    "socket_path": "Use a shorter configured socket directory and keep it private to the instance.",
    "superuser_name": "Run as the instance's bootstrap administrator with a PostgreSQL-compatible account name.",
    "recovery_key_required": "A pending upgrade needs the recovery key: name your kit with --kit PATH.",
    "not_confirmed": "Nothing was changed. Rerun the command and confirm if you accept the displayed fallback.",
    "no_verified_archive": "There is no verified archive. Start the instance with its present code and run a backup.",
    "recovery_key_mismatch": "Supply the kit and recovery key that open this instance's newest archive.",
    "archive_failed": "Make a verified copy of the newest archive available at its recorded target, then retry.",
    "archive_signature_invalid": "Check the archive against this instance's kit and make a valid copy available at its target.",
    "archive_identity_mismatch": "Use this instance's kit and check that the file at the recorded target is the named archive.",
    "plan_invalid": "Check the recorded archive target and backup settings with the current serving build before retrying.",
    "archive_schema_not_admitted": "Use code that admits the newest archive, or make a verified archive with the store's present code.",
    "archive_selection_changed": "Run upms upgrade again and review the newly selected archive before confirming.",
    "archive_ahead_of_store": "Check that the selected archive and the stopped store belong to the same instance and history.",
    "fallback_not_checked": "Check the upgrade diagnostics, the kit and the archive target, then rerun the fallback check.",
    "fallback_store_unavailable": "Check the private PostgreSQL server's diagnostics and retry with the instance stopped.",
    "test_restore_running": "Wait for the archive check or test restore to finish before retrying.",
    "test_restore_directory": "Check ownership and permissions on the private archive-check working directory.",
    "restore_staging_cleanup": "Have the maintainer check the unfinished restore staging directory before retrying.",
    "recovery_log_unavailable": "The local recovery log or its key cannot be read. Check the file, its owner and its disk. " + _WAY_BACK,
    "log_too_short": "The local recovery log ends before the last position that the store names. " + _WAY_BACK,
    "log_contradicts_store": "The local recovery log contradicts the store at the named position. " + _WAY_BACK,
    "key_deadline": "The key's time expired during the fallback check. Retry with the archive target available and responsive.",
    "online_replica": "Disable the online replica first.",
    "synchronous_replica": "The cluster names a synchronous standby. Remove it first.",
    "instance_mismatch": "Check that the configuration names the tenant of this stopped store.",
    "registry_changed": "Keep the instance stopped and rerun upms upgrade to check its current registry.",
    "registry_not_admitted": "Use a build that admits this registry for upgrade, or restore an admitted archive into a separate directory.",
    "unknown_step": "This instance records a step that this code does not know. Use the code that made it.",
    "migration_definition_changed": "Use the build that recorded the step or an upgrade build that recognizes its definition.",
    "step_recorded_twice": "This instance records one step twice. " + _WAY_BACK,
    "step_unfinished": "Use the earlier build's recovery procedure for the unfinished step before retrying.",
    "registry_missing": "Check that the configuration points to an initialized UPMS store.",
    "schema_record_missing": "Check the stored schema record with the build that initialized this instance.",
    "step_failed": "The store is as it was. Check the named step and PostgreSQL error code before retrying.",
    "observed_precision": "Step 43 refused a row. The store is as it was. Ask the maintainer for a supported correction.",
    "registry_not_current": "The registry check failed and the store is as it was. Give the result to the upgrade maintainer.",
    "schema_difference": "The schema check failed and the store is as it was. Give the named objects to the upgrade maintainer.",
    "rows_changed": "The row check failed and the store is as it was. Give the named objects to the upgrade maintainer.",
    "sequence_moved": "A sequence moved. Give the named sequences to the upgrade maintainer before retrying.",
    "step_moves_sequence": "A pending step could move a sequence. " + _WAY_BACK,
    "step_outside_transaction": "A pending step needs work outside the transaction. " + _WAY_BACK,
    "step_not_declared": "A pending step is not declared safe in one transaction. " + _WAY_BACK,
    "mark_of_another_instance": "Check the configuration and cluster against the instance named by the existing mark.",
    "mark_mismatch": "The registry is neither the old nor the new one of the interrupted attempt. The mark stays. "
                     + _WAY_BACK,
    "mark_unreadable": "The mark of an interrupted attempt cannot be read. It stays. " + _WAY_BACK,
    "upgrade_complete": "The interrupted upgrade is complete and cannot be given up. Run: upms upgrade",
    "no_mark": "There is no interrupted upgrade to give up. Omit --give-up to check or start an upgrade.",
    "upgrade_interrupted": "If shutdown is unverified, check that PostgreSQL has stopped, then rerun upms upgrade to establish the outcome.",
    "maintenance": "Check for a pending maintenance attempt and use that build's recovery procedure before retrying.",
    "maintenance_journal_invalid": "Use the build that wrote the maintenance record to check the stopped instance and its recovery options.",
    "maintenance_journal_unverified": "Check the maintenance record and data directory before retrying.",
    "recovery_profile_unavailable": "Use the build and recovery profile that started the pending migration.",
    "no_prepared_attempt": "Check that the configuration points to the instance with the preparation you intend to retire.",
    "migration_already_started": "Use the original migration's recovery procedure to establish its outcome.",
    "retirement_uncertain": "Keep the instance stopped and have the maintainer check retirement before you retry.",
    "gate_b": "Use the Gate B procedure for this enrolled instance.",
    "protected_transaction_held_by_b0d": "Use the owning Gate B procedure to resolve the protected transaction.",
    "target_allocation_unproved": "Verify the placement of the store, runtime and backup paths under the host's allocation policy.",
    "scratch_target_unadmitted": "Use admitted storage for the upgrade inputs and working files.",
    "gate_b_enablement_closed": "Ask the Gate B operator to verify the host's enablement state.",
    "gate_b_observation_unproved": "Have the Gate B operator verify the host observations required for this action.",
    "lifecycle_lock_unavailable": "Have the host operator restore the Gate B lifecycle lock before retrying.",
    "owner_enrollment_line_missing": "Have the Gate B operator reconcile the enrollment against the ledger.",
    "no_owner_authorization": "Obtain the owner authorization required by the Gate B procedure.",
    "stopped_source_unproved": "Have the Gate B operator verify the stopped instance and its source binding.",
}
_UPGRADE_UNMAPPED = "Keep the instance stopped and give the reason above to the maintainer before retrying."


def _explain_upgrade(cfg, error=None) -> None:
    """The refusal in plain words, and what an attempt's mark asks of the owner."""
    from . import upgrade_mark

    reason = error.fields.get("reason") if error is not None else None
    if error is not None:
        # Gate B can forward a reason from the installed host or ledger protocol.
        help_line = _UPGRADE_HELP.get(reason, _UPGRADE_UNMAPPED) if isinstance(reason, str) else _UPGRADE_UNMAPPED
        print("upms: " + help_line, file=sys.stderr)
    if error is not None and "way" in error.fields:
        print("upms: " + error.fields["way"], file=sys.stderr)
    try:
        upgrade_mark.require_none(cfg)
    except UpmsError:
        if reason not in ("instance_busy", "upgrade_complete"):
            print("upms: The mark of an attempt stands, and nothing serves while it does. Run upms upgrade again,"
                  " or give an attempt up that changed nothing: upms upgrade --give-up", file=sys.stderr)


_TEXT_ARGUMENTS = ("query_text", "semantic_text", "alternatives", "reason", "task_ref", "tag", "settings",
                   "target_settings")
_NOT_UTF8 = "A text or a name is not valid UTF-8, or its encoding is not certain. Use a UTF-8 locale."


def _restore_job(config_path, args):
    from .restore_command import configured_inputs

    cfg = config.load(config_path)
    extra = configured_inputs(args)
    with gateb_entry.admit_direct(cfg, gateb_entry.Transaction.LAUNCH, extra=extra):
        # The child re-admits before its first restore effect, using its own locks.
        return _spawn_restore_job(config_path, args)


def _spawn_restore_job(config_path, args):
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
            choice = terminal.answer("Was replication continuously enabled after the displayed head? Type yes or unknown: ")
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
            original = f"resolve:{position}:{choice}"
            request = original if getattr(args, "request_id", None) in (None, original) else _request_for(args)
            reply = _bound_call(client, "restore_resolve", position=position, choice=choice,
                                request_id=request, retry="restore resolve", **fields)
            if "reissue_confirmation" in reply:
                return _delete(client, reissue=reply["reissue_confirmation"])
        elif getattr(args, "renew_binding", False):
            request = _request_for(args)
            if args.retry_settings:
                bindings = _retry_settings({"scope", "review_ref", "expected_revision", "language_binding"})
            else:
                bindings = client.call("restore_review", scope=args.subject, renew_binding=True, **fields)
                print(json.dumps(bindings, sort_keys=True), flush=True)
            if bindings.get("scope") != args.subject:
                raise UpmsError("plan_invalid", reason="retry_scope")
            if not _approved("Approve this processor binding?"):
                return 0
            reply = _review_scope(client, request, {**fields, **bindings})
        elif getattr(args, "retry_settings", False):
            request = _request_for(args)
            offer = client.call("restore_review", scope=args.subject, **fields)
            print(json.dumps(offer, sort_keys=True), flush=True)
            bindings = _retry_settings(
                {"scope", "restore_id", "eligible_processors", "entries", "default_session_grant", "language_binding"})
            if bindings.get("scope") != args.subject:
                raise UpmsError("plan_invalid", reason="retry_scope")
            if not _approved("Repeat approval of these scope bindings?"):
                return 0
            reply = _review_scope(client, request, {**fields, **bindings})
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
            reply = _review_scope(client, _request_for(args),
                                  {**fields, **bindings, "scope": args.subject, "restore_id": offer["restore_id"]})
    print(json.dumps(reply, sort_keys=True))
    return int(reply.get("outcome") == "void" or reply.get("resolution", {}).get("outcome") == "void")


def _review_scope(client, request, fields):
    mode = " --renew-binding" if "review_ref" in fields else ""
    retry = functools.partial(_settings_hint, f"restore review {fields['scope']}{mode} --retry-settings", fields)
    return _bound_call(client, "restore_review", request_id=request, retry=retry, **fields)


def main(argv: list[str] | None = None) -> int:
    try:
        disable_dumps()
    except (OSError, RuntimeError, ValueError, AttributeError):
        print("upms: crash_dump_protection_unavailable", file=sys.stderr)
        return 2
    terminal.escape_unencodable(sys.stdout)
    ap = terminal.ArgumentParser(
        prog="upms",
        epilog=("Mutating service requests carry a request ID where the service requires one. "
                "Owner controls exempt from client request IDs are approve, keys rotate-scope, backup run, "
                "backup reconcile, restore acknowledge-unproven, restore attest-continuity, restore repair-payloads, "
                "live preparation by archive restore, backup inventory --rescan, and recovery-kit offers. "
                "Inspect state before repeating an exempt control after a lost or refused reply. "
                "Outside-copy answers retry with their confirmation token."))
    ap.add_argument("--config", default=None, help="the instance's configuration file")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="create a new instance and its owner")
    p.add_argument("--data-dir")
    p.add_argument("--config-dir")
    p.add_argument("--runtime-dir")
    p.add_argument("--pg-bin", default=os.path.dirname(sys.executable))
    p.add_argument("--embedding-model-dir")
    upgrade_parser = sub.add_parser("upgrade", help="apply pending schema migrations with the instance stopped")
    upgrade_action = upgrade_parser.add_mutually_exclusive_group()
    upgrade_action.add_argument("--enroll", action="store_true", help="record a pending owner-authorized enrollment")
    upgrade_action.add_argument("--reconcile-gate-b", action="store_true",
                                help="reconcile one permitted Gate B preparation projection")
    upgrade_action.add_argument("--abandon-prepared", action="store_true",
                                help="retire an interrupted attempt that never enabled migration writes")
    upgrade_action.add_argument("--give-up", action="store_true",
                                help="give up an interrupted upgrade that changed nothing")
    upgrade_parser.add_argument("--kit", help="the recovery kit, to look at the newest archive before a pending upgrade")
    upgrade_parser.add_argument("--recovery-key", help="a file with the recovery key, if the kit does not hold it")
    p = sub.add_parser("add", help="save a note, from the argument, a file or standard input")
    p.add_argument("text", nargs="?")
    p.add_argument("--file")
    _request_option(p)
    _request_option(sub.add_parser("save-checkpoint", help="enter a structured checkpoint directly from standard input"))
    _request_option(sub.add_parser("record-coordination", help="read a key offer or record coordination from JSON on stdin"))
    _request_option(sub.add_parser("close-coordination", help="close coordination with JSON on stdin"))
    for command in ("correct", "suppress", "lift-suppression", "redact"):
        _request_option(sub.add_parser(command, help="apply a lifecycle operation from JSON on standard input"))
    p = sub.add_parser("delete", help="preview a deletion and, after your yes, request it")
    _request_option(p)
    p.add_argument("--retry-confirmation", action="store_true",
                   help="repeat confirmation with its request ID and the token from the original preview")
    p.add_argument("revisions", nargs="*")
    p.add_argument("--scope")
    p.add_argument("--tag")
    p.add_argument("--logical-id")
    p = sub.add_parser("cancel-deletion", help="stop a deletion that is still waiting for its time")
    _request_option(p)
    p.add_argument("deletion_id")
    p = sub.add_parser("deletion-status", help="show how far a deletion is and which copies remain")
    p.add_argument("deletion_id")
    p.add_argument("--fresh-preview", action="store_true")
    p.add_argument("--continuation-token")
    p = sub.add_parser("deletion", help="state what became of copies outside this service")
    acts = p.add_subparsers(dest="action", required=True)
    attest = acts.add_parser("attest-copy", help="state that one listed copy is destroyed")
    _request_option(attest)
    attest.add_argument("deletion_id")
    attest.add_argument("copy")
    attest.add_argument("--reason", required=True)
    attest = acts.add_parser("attest-no-outside-copies", help="answer whether other copies of deleted text exist",
                             description="Show the claim and coverage before the owner's final deletion answer.")
    offered = attest.add_mutually_exclusive_group(required=True)
    offered.add_argument("deletion_id", nargs="?", help="show the question for one managed-complete deletion")
    offered.add_argument("--waiting", action="store_true", help="show every deletion ready for the answer")
    offered.add_argument("--retry", metavar="TOKEN", help="recover results for the original requests")
    for command, about in (("overview", "show the hub: what is there and what is open"),
                           ("context", "show what a task needs to continue"),
                           ("history", "show the revisions of one record"),
                           ("evidence", "show what one item rests on"),
                           ("expand", "show one record in more detail")):
        p = sub.add_parser(command, help=about)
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
            p.add_argument("--min-position")
        p.add_argument("--task-ref")
        p.add_argument("--detail", choices=("index", "excerpt", "full"))
        p.add_argument("--max-content", type=int)
        p.add_argument("--continuation-token")
    for command, about in (("search", "find records by words and by meaning"),
                           ("discover", "count what is stored, by scope, month and kind")):
        p = sub.add_parser(command, help=about)
        p.add_argument("--json", action="store_true")
        p.add_argument("--filters", type=json.loads)
        p.add_argument("--plan-ref")
        p.add_argument("--continuation-token")
        p.add_argument("--detail", choices=("index", "excerpt", "full"))
        p.add_argument("--task-ref")
        if command == "search":
            _request_option(p)
            p.add_argument("query_text", nargs="?")
            p.add_argument("--semantic-text")
            p.add_argument("--alternative", dest="alternatives", action="append")
            p.add_argument("--routes", type=json.loads)
            p.add_argument("--page-size", type=int)
            p.add_argument("--intent")
            p.add_argument("--consequence-class")
            p.add_argument("--min-position")
    p = sub.add_parser("approve", help="allow a search or a page beyond the allowance of its task", epilog=_CHECK_STATE)
    p.add_argument("approval_ref")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("set-session-grant", help="set what one agent session may do")
    _request_option(p)
    p.add_argument("session_id")
    p.add_argument("--expected-revision", type=int, required=True, help="0 selects the configured default")
    p.add_argument("--allow", nargs="*", default=[], choices=sorted(bootstrap.DEFAULT_SESSION_GRANT),
                   help="the complete set of allowed rights")
    for command in ("set-permissions", "set-scope-config", "add-restriction-tag"):
        about = "read the owner's control arguments from JSON on standard input"
        warning = None if command != "add-restriction-tag" else (
            "Nobody can read, correct or redact this record afterwards, you included. The tag cannot be taken back.")
        control = sub.add_parser(command, help=about if warning is None else f"{about}. {warning}", description=warning)
        _request_option(control)
        if command == "add-restriction-tag":
            control.add_argument("--yes", action="store_true", help="confirm when standard input is not a terminal")
    p = sub.add_parser("explain-access", help="show who may read a record or a scope, and why")
    p.add_argument("target", nargs="?")
    p.add_argument("--session")
    p.add_argument("--detail", choices=["index", "full"], default="full")
    p = sub.add_parser("config", help="put the edited configuration file in force")
    _request_option(p)
    p.add_argument("action", choices=["apply"])
    sub.add_parser("ping", help="ask whether the service answers")
    sub.add_parser("status", help="show the state of the service, its work and its warnings")
    sub.add_parser("explain-capture", help="show which kinds of secrets are never stored")
    sub.add_parser("hostcheck", help="check the protection of this computer").add_argument("--json", action="store_true")
    _backup_args(sub)
    _restore_args(sub)
    keys = sub.add_parser("keys", help="replace keys").add_subparsers(dest="action", required=True)
    keys.add_parser("rotate-scope", help="use a new key for new text of a scope",
                    epilog=_CHECK_STATE).add_argument("--scope")
    rotate = keys.add_parser("rotate-index", help="build the index of a scope again under a new key")
    rotate.add_argument("--scope")
    _request_option(rotate)
    p = sub.add_parser("rebuild", help="build one tier of the search index again")
    _request_option(p)
    p.add_argument("--tier", choices=["E1", "E2", "A"], required=True)
    a = ap.parse_args(argv)
    for name in _TEXT_ARGUMENTS:
        given = getattr(a, name, None)
        try:
            if isinstance(given, str):
                setattr(a, name, terminal.argument(given))
            elif isinstance(given, list):
                setattr(a, name, [terminal.argument(item) for item in given])
        except UnicodeError:
            ap.error(f"{name}: {_NOT_UTF8}")
    if a.cmd == "restore":
        if a.request_id is not None and (a.action not in ("resolve", "review") or a.archive is not None):
            ap.error("restore accepts --request-id only for resolve and review")
        if a.renew_binding and (a.action != "review" or a.review_settings is not None or a.archive is not None):
            ap.error("--renew-binding needs restore review without an archive or review settings")
        if a.retry_settings and (a.action != "review" or a.request_id is None or a.review_settings is not None):
            ap.error("--retry-settings needs restore review and the original --request-id")

    if a.cmd == "init":
        data_dir, config_dir, runtime_dir = _init_directories()
        model = {"embedding_model_dir": a.embedding_model_dir} if a.embedding_model_dir is not None else {}
        try:
            path = init(data_dir=a.data_dir or data_dir, config_dir=a.config_dir or config_dir,
                        runtime_dir=a.runtime_dir or runtime_dir, pg_bin=a.pg_bin, **model)
        except UpmsError as error:
            print(f"upms: initialization refused: {json.dumps(error.to_dict(), sort_keys=True)}", file=sys.stderr)
            return 1
        except (UnicodeError, config.ConfigError) as error:
            reason = terminal.visible(str(error)) if isinstance(error, config.ConfigError) else _NOT_UTF8
            print(f"upms: initialization refused: {reason}", file=sys.stderr)
            return 1
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            print(f"upms: initialization failed: {type(error).__name__}", file=sys.stderr)
            return 1
        shown = terminal.visible(path)
        print(f"initialized; configuration: {shown}")
        print(f"start the memory core with: python -m upms.daemon --config {shown}")
        return 0
    try:
        config_path = a.config or _default_config()
        cfg = config.load(config_path)
    except (OSError, UnicodeError, config.ConfigError) as e:
        print(f"upms: invalid configuration: {terminal.visible(str(e))}", file=sys.stderr)
        return 2
    if a.cmd == "upgrade":
        from . import upgrade

        hook = None
        if armed := os.environ.get("UPMS_TEST_FAILPOINTS"):
            from .delivery import Failpoints

            hook = Failpoints.parse(armed, log=lambda name: print(f"upms: failpoint {name}", file=sys.stderr,
                                                                  flush=True)).hit
        try:
            if a.enroll:
                upgrade.enroll(cfg, hook=hook)
                print(json.dumps({"state": "enrollment_recorded"}))
                return 0
            if a.reconcile_gate_b:
                print(json.dumps({"state": upgrade.reconcile_gate_b(cfg, hook=hook)}))
                return 0
            if a.abandon_prepared:
                upgrade.abandon_prepared(cfg)
                print(json.dumps({"state": "prepared_retired"}))
                return 0
            look = None
            if a.kit is not None:
                from .upgrade_fallback import spawn

                look = functools.partial(spawn, config_path, a.kit, a.recovery_key)
            report = upgrade.upgrade(cfg, look=look, confirm=_confirm_upgrade, give_up=a.give_up, hook=hook)
        except terminal.AbandonedQuestion:
            return 1
        except UpmsError as error:
            verb = "failed" if error.fields.get("reason") == "upgrade_interrupted" or "done" in error.fields else "refused"
            print(f"upms: upgrade {verb}: {json.dumps(error.to_dict(), sort_keys=True)}", file=sys.stderr)
            _explain_upgrade(cfg, error)
            return 3
        except KeyboardInterrupt:
            print("upms: upgrade interrupted", file=sys.stderr)
            _explain_upgrade(cfg, UpmsError("schema_unsupported", reason="upgrade_interrupted"))
            return 130
        except (OSError, RuntimeError, subprocess.SubprocessError, psycopg.Error) as error:
            print(f"upms: upgrade failed: {type(error).__name__}", file=sys.stderr)
            _explain_upgrade(cfg, UpmsError("schema_unsupported", reason="upgrade_interrupted"))
            return 1
        print(json.dumps({"applied": report.applied, "resumed": report.resumed, "version": report.version,
                          **({"state": report.state} if report.state else {})}, sort_keys=True))
        return 0
    try:
        if a.cmd == "restore" and a.action in (None, "test"):
            return _restore_job(config_path, a)
        if a.cmd in ("set-permissions", "set-scope-config", "add-restriction-tag"):
            try:
                fields = json.loads(terminal.read(document=True)[0])
            except ValueError:
                raise UpmsError("plan_invalid", reason="argument") from None
            if not isinstance(fields, dict):
                raise UpmsError("plan_invalid", reason="argument")
            fields["request_id"] = _request_for(a, fields)
            if a.cmd == "set-permissions" and is_id(fields["request_id"]):
                # Preserve the identity before a change can take away the owner's manage right (§14.2).
                print(f"upms: request_id={fields['request_id']}", file=sys.stderr, flush=True)
        with _client(cfg) as cl:
            greeting = getattr(cl, "hello", None)
            if isinstance(greeting, dict):
                for finding in greeting.get("hostcheck_notices", []):
                    print(f"upms hostcheck: {finding['level']} {finding['check']}: {terminal.visible(finding['summary'])}",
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
                    findings = [{name: terminal.visible(value) for name, value in finding.items()}
                                for finding in report["findings"]]
                    hostcheck.checker.print_findings(findings)
            elif a.cmd == "explain-capture":
                print(json.dumps(cl.call("explain_capture"), sort_keys=True))
            elif a.cmd == "backup":
                return _backup(cl, a)
            elif a.cmd == "restore":
                return _restore_owner(cl, a)
            elif a.cmd == "keys":
                scope = {"scope": a.scope} if a.scope is not None else {}
                if a.action == "rotate-index":
                    request = _request_for(a)
                    result = {"request_id": request, **_bound_call(cl, "index_key_rotate",
                              request_id=request, retry="keys rotate-index", **scope)}
                    if result["state"] == "pending":
                        _retry_hint("keys rotate-index", request)
                else:
                    result = cl.call("scope_key_rotate", **scope)
                print(json.dumps(result, sort_keys=True))
            elif a.cmd == "save-checkpoint":
                try:
                    entered, modes = terminal.read("Checkpoint JSON: ", capture.MAX_INLINE_BYTES)
                    fields = json.loads(entered)
                    if not isinstance(fields, dict) or set(fields) & {
                            "request_id", "marks", "input_mode", "typed_at_prompt"}:
                        raise ValueError
                    if modes and all(mode == "A" for _, _, mode in modes):
                        fields["typed_at_prompt"] = True
                except (ValueError, UnicodeError):
                    print("upms: invalid checkpoint input", file=sys.stderr)
                    return 2
                r = _bound_call(cl, "save_checkpoint", fields, request_id=_request_for(a), retry=a.cmd)
                envelope = json.loads(r["envelope"])
                if envelope["error"] is not None:
                    print(f"upms: refused: {refusal(envelope['error'])}", file=sys.stderr)
                    return 1
                print(envelope["result"]["revision_id"])
            elif a.cmd in ("record-coordination", "close-coordination", "correct", "suppress",
                           "lift-suppression", "redact"):
                try:
                    fields = json.loads(terminal.read(document=True)[0])
                    if not isinstance(fields, dict):
                        raise ValueError
                except (ValueError, UnicodeError):
                    print("upms: invalid operation input", file=sys.stderr)
                    return 2
                request = _request_for(a, fields)
                fields.pop("request_id", None)
                return _bound_call(cl, a.cmd.replace("-", "_"), fields, request_id=request, retry=a.cmd,
                                   render=_print_released)
            elif a.cmd == "delete":
                plan = {name: value for name, value in
                        (("scope", a.scope), ("tag", a.tag), ("logical_id", a.logical_id)) if value is not None}
                if a.retry_confirmation:
                    if a.request_id is None or a.revisions or plan:
                        ap.error("delete --retry-confirmation needs only the original --request-id")
                    request = _request_for(a)
                    if not sys.stdin.isatty() or not sys.stdout.isatty():
                        raise UpmsError("forbidden", reason="interactive_confirmation_required")
                    try:
                        token = getpass.getpass("Confirmation token from the original preview: ").strip()
                        answer = terminal.answer("Confirm deletion by typing yes: ")
                    except EOFError:
                        return 1
                    if answer != "yes":
                        return 0
                    return _confirm_delete(cl, token, request)
                if bool(a.revisions) == bool(plan):
                    ap.error("delete needs either revision identities or a plan")
                return _delete(cl, a.revisions or {"plan": plan}, request=_request_for(a))
            elif a.cmd == "cancel-deletion":
                return _deletion_receipt(cl, "cancel_deletion", _request_for(a), a.cmd, deletion_id=a.deletion_id)
            elif a.cmd == "deletion-status":
                fields = {"deletion_id": a.deletion_id, "fresh_preview": a.fresh_preview}
                if a.continuation_token is not None:
                    fields["continuation_token"] = a.continuation_token
                return _print_released(cl, cl.call("deletion_status", **fields))
            elif a.cmd == "deletion":
                if a.action == "attest-no-outside-copies":
                    return _attest_outside(cl, a)
                fields = {"copy": a.copy, **_backup_authorization(a.reason)}
                return _bound_call(cl, "deletion_attest", deletion_id=a.deletion_id, request_id=_request_for(a),
                                   kind=a.action.replace("-", "_"), retry="deletion attest-copy",
                                   render=_print_released, **fields)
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
                    for key in ("revision", "span", "neighbors", "min_position"):
                        if (value := getattr(a, key)) is not None:
                            fields[key] = value
                    if "continuation_token" in fields:
                        fields["continuation"] = fields.pop("continuation_token")
                    return _print_released(cl, cl.call("expand", **fields))
                return _print_released(cl, cl.call("get_" + a.cmd, **fields))
            elif a.cmd in ("search", "discover", "approve"):
                fields = {k: v for k, v in vars(a).items()
                          if k not in ("cmd", "config", "json", "request_id") and v is not None}
                if a.cmd == "approve":
                    result = cl.call("approve", **fields)
                    print(json.dumps(result, sort_keys=True))
                    return 0
                if a.cmd == "search":
                    return _bound_call(cl, "search", request_id=_request_for(a), retry=a.cmd,
                                       render=functools.partial(_print_released, as_json=a.json), **fields)
                return _print_released(cl, cl.call(a.cmd, **fields), as_json=a.json)
            elif a.cmd == "set-session-grant":
                grant = {right: right in a.allow for right in bootstrap.DEFAULT_SESSION_GRANT}
                r = _bound_call(cl, "set_session_grant", session_id=a.session_id, request_id=_request_for(a),
                                expected_revision=a.expected_revision, grant=grant, retry=a.cmd)
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {refusal({'error': r['outcome'], **r['result']})}", file=sys.stderr)
                    return 1
                print(r["result"]["revision_no"])
            elif a.cmd in ("set-permissions", "set-scope-config", "add-restriction-tag"):
                request = fields.pop("request_id")
                if a.cmd == "add-restriction-tag":
                    question = cl.call("restriction_tag_question", **fields)
                    print(f"{question['target']} · {terminal.visible(question['tag'])}\n{question['warning']}",
                          file=sys.stderr, flush=True)
                    if sys.stdin.isatty() and sys.stdout.isatty():
                        try:
                            if terminal.answer("Set this restriction tag by typing yes: ") != "yes":
                                return 0
                        except EOFError:
                            return 1
                    elif not a.yes:
                        raise UpmsError("forbidden", reason="interactive_confirmation_required")
                    fields["confirmation_token"] = question["confirmation_token"]
                result = _bound_call(cl, a.cmd.replace("-", "_"), fields, request_id=request, retry=a.cmd)
                print(json.dumps(result, sort_keys=True))
                return int(result["outcome"] != "committed")
            elif a.cmd == "explain-access":
                reply = cl.call("explain_access", target=a.target, detail=a.detail, session_id=a.session)
                envelope = json.loads(reply["envelope"])
                if envelope["error"] is not None:
                    print(f"upms: {refusal(envelope['error'])}", file=sys.stderr)
                    return 1
                print(json.dumps(envelope["result"], sort_keys=True))
            elif a.cmd == "config":
                r = _bound_call(cl, "config_apply", request_id=_request_for(a), digest=cfg.digest, retry="config apply")
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {refusal({'error': r['outcome'], **r['result']})}", file=sys.stderr)
                    return 1
                state = "unchanged" if r["result"].get("unchanged") else "applied"
                print(f"configuration revision {r['result'].get('revision_no')} {state}; digest {cfg.digest}")
            elif a.cmd == "rebuild":
                rid = _request_for(a)
                reply = _bound_call(cl, "rebuild", tier=a.tier, request_id=rid, retry=a.cmd)
                deadline = time.monotonic() + 60
                while reply["state"] == "pending" and time.monotonic() < deadline:
                    time.sleep(0.5)
                    reply = _bound_call(cl, "rebuild", tier=a.tier, request_id=rid, status=True, retry=a.cmd)
                print(f"{a.tier} rebuild {reply['state']}")
                if reply["state"] == "pending":
                    _retry_hint(a.cmd, rid)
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
                    r = _bound_call(cl, "capture_direct", request_id=_request_for(a), retry=a.cmd,
                                    file_type=kind, file_bytes=base64.b64encode(raw).decode("ascii"))
                else:
                    modes = None
                    try:
                        if a.text is not None:
                            text = terminal.argument(a.text)
                        else:
                            text, modes = terminal.read("Memory: ", capture.MAX_INLINE_BYTES)
                        if len(text.encode("utf-8")) > capture.MAX_INLINE_BYTES:
                            raise UpmsError("capture_rejected", reason="too_large")
                    except (UpmsError, UnicodeError) as error:
                        print("upms: Nothing was saved. Put the text into a UTF-8 file and run: upms add --file PATH",
                              file=sys.stderr)
                        if isinstance(error, UpmsError):
                            raise
                        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
                    r = _bound_call(cl, "capture_direct", request_id=_request_for(a), retry=a.cmd,
                                    text=text, input_modes=modes)
                if r["outcome"] != "committed" or "error" in r["result"]:
                    print(f"upms: refused: {refusal({'error': r['outcome'], **r['result']})}", file=sys.stderr)
                    return 1
                print(r["result"]["revision_id"])
    except UpmsError as e:
        print(f"upms: {refusal(e)}", file=sys.stderr)
        return 1
    except OutputFailed as e:
        print(f"upms: the answer was not written to its end: {e}", file=sys.stderr)
        if sys.stdout is not None:            # what is still buffered fails again when Python exits
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    except (UnicodeError, RequestEncodingError):
        print("upms: " + _NOT_UTF8, file=sys.stderr)
        return 1
    except EOFError:                          # a question without an answer
        return 1
    except (OSError, ProtocolError) as e:
        print(f"upms: cannot reach upmsd: {type(e).__name__}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
