"""The upms-backup transfer process. Its private socket carries only sealed files and target metadata."""
from __future__ import annotations

import argparse
import json
import os
import select
import signal
import socket
import stat
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path

from . import egress, gateb_entry
from . import archive, backup, disable_marker
from .config import pg_data_path
from .errors import UpmsError
from .process import disable_dumps
from .protocol import ProtocolError, read_frame, write_frame


class Transfer:
    def __init__(self, sock, process):
        self.sock, self.process = sock, process
        self.wire = sock.makefile("rwb")

    def call(self, operation, *, source=None, receive_fd=None, **args):
        try:
            write_frame(self.wire, {"operation": operation, **args})
            if source is not None:
                if read_frame(self.wire) != {"ready": True}:
                    raise ProtocolError("transfer did not accept the sealed file")
                with open(source, "rb") as sealed:
                    socket.send_fds(self.sock, [b"A"], [sealed.fileno()])
            if receive_fd is not None:
                if read_frame(self.wire) != {"ready": True}:
                    raise ProtocolError("transfer did not accept the restore descriptor")
                socket.send_fds(self.sock, [b"R"], [receive_fd])
            result = read_frame(self.wire)
        except (OSError, ProtocolError):
            raise UpmsError("archive_failed", reason="target_unavailable") from None
        if result is None or "error" in result:
            if result == {"error": "name_exists"}:
                raise FileExistsError
            raise UpmsError("archive_failed", reason="target_unavailable")
        return result["value"]

    def config_dump(self):
        return self.call("config_dump")

    def target(self, settings):
        return Remote(self, settings)

    def abort(self):
        # Kill the transfer and its rclone children together. The supervisor waits on
        # the child before another run can take the archive writer lock.
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


class Remote:
    remote = True

    def __init__(self, transfer, settings):
        self.transfer, self.settings = transfer, settings
        self.target_id = settings["target_id"]
        self.can_move = settings["locator"]["can_move"]

    def names(self):
        return self.transfer.call("names", target=self.settings)

    def head(self, name, size):
        return bytes.fromhex(self.transfer.call("head", target=self.settings, name=name, size=size))

    def put(self, src, name):
        self.transfer.call("put", target=self.settings, name=name, source=src)

    def verify(self, name, size, sha256):
        return self.transfer.call("verify", target=self.settings, name=name, size=size, sha256=sha256)

    def move(self, src_name, dst_name):
        self.transfer.call("move", target=self.settings, name=src_name, destination=dst_name)

    def delete(self, name):
        self.transfer.call("delete", target=self.settings, name=name)

    def fetch(self, name, dest):
        fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            self.transfer.call("fetch", target=self.settings, name=name, receive_fd=fd)
        finally:
            os.close(fd)


def _directory_subject(path):
    # A legacy restore may name a prospective directory. Bind its existing
    # ancestor and the exact missing suffix. An existing dangling link holds.
    ancestor = path
    while True:
        try:
            ancestor.lstat()
        except FileNotFoundError:
            if ancestor == ancestor.parent:
                raise
            ancestor = ancestor.parent
        else:
            break
    info = ancestor.stat()
    if not stat.S_ISDIR(info.st_mode):
        raise NotADirectoryError
    return info.st_dev, info.st_ino, str(path.relative_to(ancestor))


def _subject(data_dir):
    if data_dir is None or not os.path.isabs(data_dir) or ".." in Path(data_dir).parts:
        raise gateb_entry.refusal("target_allocation_unproved")
    try:
        return json.dumps([_directory_subject(Path(data_dir)),
                           _directory_subject(Path(pg_data_path(data_dir)))])
    except (OSError, ValueError):
        raise gateb_entry.refusal("target_allocation_unproved") from None


@contextmanager
def start(config, tenant, lock, *, data_dir=None, rclone="rclone", restore_reader=False):
    subject = _subject(data_dir)
    with gateb_entry.admit(transaction=gateb_entry.Transaction.LAUNCH,
                          data_dir=data_dir, extra=(os.path.dirname(config),), require_existing=True):
        if _subject(data_dir) != subject:
            raise gateb_entry.refusal("target_allocation_unproved")
        with lock as lock_fd:
            with _start(config, tenant, lock_fd, data_dir=data_dir, subject=subject,
                        rclone=rclone, restore_reader=restore_reader) as session:
                yield session


@contextmanager
def _start(config, tenant, lock_fd, *, data_dir, subject, rclone, restore_reader):
    parent, child = socket.socketpair()
    with parent, child:
        try:
            command = [sys.executable, "-B", "-m", "upms.backup_worker", "--socket-fd", str(child.fileno()),
                       "--lock-fd", str(lock_fd), "--tenant", tenant, "--config", config,
                       "--data-dir", data_dir, "--subject", subject, "--rclone", rclone]
            if restore_reader:
                command.append("--restore-reader")
            role_fds = egress.backup_role_fds()
            env = {key: os.environ[key] for key in ("PATH", "PYTHONPATH") if key in os.environ}
            env[egress.TELEMETRY] = "1"
            if role_fds:
                env[egress.BACKUP_ROLE_FD] = str(role_fds[0])
            proc = subprocess.Popen(
                command,
                start_new_session=True, pass_fds=(child.fileno(), lock_fd, *role_fds),
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                env=env)
        except OSError:
            raise UpmsError("archive_failed", reason="target_unavailable") from None
        child.close()
        transfer = Transfer(parent, proc)
        try:
            yield transfer
        finally:
            try:
                transfer.call("close")
            except UpmsError:
                pass
            finally:
                try:
                    transfer.wire.close()
                except OSError:
                    pass
                parent.close()
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                transfer.abort()
                proc.wait()


def _name(value):
    if not isinstance(value, str) or not (archive.NAME.fullmatch(value.removesuffix(".partial"))
                                               or disable_marker.name_matches(value)):
        raise ValueError("archive name")
    return value


def _put(target, name, sock, wire):
    write_frame(wire, {"ready": True})
    data, fds, flags, _ = socket.recv_fds(sock, 1, 1, socket.MSG_CMSG_CLOEXEC)
    try:
        if data != b"A" or len(fds) != 1 or flags & socket.MSG_CTRUNC:
            raise ProtocolError("sealed file descriptor")
        if name in target.names():
            raise FileExistsError
        target._rc("copyto", "--ignore-existing", "--copy-links",
                   f"/proc/self/fd/{fds[0]}", f"{target.base}/{name}", pass_fds=(fds[0],))
    finally:
        for fd in fds:
            os.close(fd)


def _fetch(target, name, sock, wire):
    write_frame(wire, {"ready": True})
    data, fds, flags, _ = socket.recv_fds(sock, 1, 1, socket.MSG_CMSG_CLOEXEC)
    try:
        if data != b"R" or len(fds) != 1 or flags & socket.MSG_CTRUNC:
            raise ProtocolError("restore output descriptor")
        result = subprocess.run([target.rclone, "--config", target.config, "cat", f"{target.base}/{name}"],
                                stdout=fds[0], stderr=subprocess.DEVNULL, timeout=target.timeout,
                                env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"})
        if result.returncode:
            raise UpmsError("archive_failed", reason="target_unavailable")
    finally:
        for fd in fds:
            os.close(fd)


def serve(sock, config, rclone, closed, *, restore_reader=False):
    with sock.makefile("rwb") as wire:
        while (req := read_frame(wire)) is not None:
            operation = req["operation"]
            if operation == "close":
                closed.set()
                write_frame(wire, {"value": None})
                return
            if operation == "config_dump":
                write_frame(wire, {"value": backup.rclone_config_dump(config, rclone)})
                continue
            if restore_reader and operation not in ("names", "head", "fetch"):
                raise ProtocolError("restore reader operation")
            # Only the parent can use this private socket.
            settings = backup._check_target(req["target"])
            if settings["class"] != "remote":
                raise ProtocolError("remote target required")
            try:
                target = backup.open_target(settings, rclone_config=config, rclone=rclone)
                name = _name(req["name"]) if operation != "names" else None
                if operation == "names":
                    value = target.names()
                elif operation == "put":
                    value = _put(target, name, sock, wire)
                elif operation == "fetch":
                    value = _fetch(target, name, sock, wire)
                elif operation == "head":
                    value = target.head(name, min(req["size"], len(archive.MAGIC) + archive.MAX_HEADER)).hex()
                elif operation == "verify":
                    value = target.verify(name, req["size"], req["sha256"])
                elif operation == "move":
                    value = target.move(name, _name(req["destination"]))
                elif operation == "delete":
                    value = target.delete(name)
                else:
                    raise ProtocolError("unknown transfer operation")
                result = {"value": value}
            except FileExistsError:
                result = {"error": "name_exists"}
            except (OSError, UpmsError, subprocess.TimeoutExpired):
                result = {"error": "target_unavailable"}
            write_frame(wire, result)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="upms-backup")
    parser.add_argument("--socket-fd", type=int, required=True)
    parser.add_argument("--lock-fd", type=int, required=True)
    parser.add_argument("--tenant", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--rclone", required=True)
    parser.add_argument("--restore-reader", action="store_true")
    args = parser.parse_args(argv)
    try:
        with gateb_entry.admit(transaction=gateb_entry.Transaction.LAUNCH,
                              data_dir=args.data_dir, extra=(os.path.dirname(args.config),), require_existing=True):
            if _subject(args.data_dir) != args.subject:
                raise gateb_entry.refusal("target_allocation_unproved")
            return _run(args)
    except UpmsError as error:
        print(f"upms-backup: refused {error.fields.get('reason', error.code)}", file=sys.stderr)
        return 3


def _run(args):
    disable_dumps()
    egress.join_backup_role()
    os.set_inheritable(args.lock_fd, False)
    sock = socket.socket(fileno=args.socket_fd)
    os.set_inheritable(args.socket_fd, False)
    private = os.path.dirname(args.config)
    try:
        info = os.lstat(private)
        usable = stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700
    except OSError:
        usable = False
    config, scratch = None, None
    if usable:
        namespace = args.tenant + "-restore" if args.restore_reader else args.tenant
        backup._sweep_snapshots(args.config, namespace)
        config, scratch = backup._snapshot_config(args.config, namespace)
    # If upmsd dies mid-transfer, stop rclone before relinquishing its inherited
    # writer lock. A server-side write may still have left a claimed copy.
    closed = threading.Event()

    def watch_parent():
        watch = select.poll()
        watch.register(sock, select.POLLHUP | select.POLLRDHUP)
        watch.poll()
        if not closed.is_set():
            os.killpg(os.getpgrp(), signal.SIGKILL)

    try:
        with sock:
            threading.Thread(target=watch_parent, daemon=True).start()
            serve(sock, config, args.rclone, closed, restore_reader=args.restore_reader)
    finally:
        if scratch is not None:
            import shutil

            shutil.rmtree(scratch, ignore_errors=True)
        os.close(args.lock_fd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
