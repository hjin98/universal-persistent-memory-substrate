"""The off-site log-copy protocol over an owner-private Unix endpoint.

The socket can be placed behind the authenticated host transport. The local
test binding uses it directly. Neither end writes request bytes to logs.
"""
from __future__ import annotations

from contextlib import ExitStack, nullcontext
import fcntl
import os
import socket
import socketserver
import stat
import struct
import time

from .process import disable_dumps
from .protocol import send_frame
from .recovery_log import (COPY_DEADLINE, CopyUnavailable, FileLogCopy, LogError, MAX_ENTRY_BYTES,
                           PositionConflict, read_frames)

_HEADER = struct.Struct(">QI")
_PEER = struct.Struct("3i")
_MAX_FRAME = MAX_ENTRY_BYTES + 36


def _receive(sock, count, deadline):
    data = bytearray()
    while len(data) < count:
        sock.settimeout(_remaining(deadline))
        chunk = sock.recv(min(count - len(data), 65536))
        if not chunk:
            raise EOFError
        data.extend(chunk)
    return bytes(data)


def _remaining(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError
    return remaining


class LogClient:
    while_serving = staticmethod(nullcontext)

    def __init__(self, path):
        self.path = path

    def _connect(self, deadline):
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            sock.settimeout(_remaining(deadline))
            sock.connect(self.path)
            _, uid, _ = _PEER.unpack(sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, _PEER.size))
            if uid != os.geteuid():
                raise CopyUnavailable
        except BaseException:
            sock.close()
            raise
        return sock

    def _call(self, request, deadline, *, frames=False):
        refused = []

        def admit():
            """The caller's guard, around one send. What fails in it is no fault of this copy (F-B59-02)."""
            try:
                (guard := ExitStack()).enter_context(self.while_serving())
            except OSError as error:
                refused.append(error)
                raise
            return guard

        try:
            with self._connect(deadline) as sock:
                sock.setblocking(False)
                send_frame(sock, request, admit, timeout=_remaining(deadline))
                status = _receive(sock, 1, deadline)
                if status == b"C":
                    raise PositionConflict("off-site position differs")
                if status != b"K":
                    raise CopyUnavailable
                out = []
                if frames:
                    while size := _HEADER.unpack(_receive(sock, _HEADER.size, deadline))[1]:
                        if size > _MAX_FRAME:
                            raise LogError("invalid off-site frame length", copy="offsite")
                        out.append(_receive(sock, size, deadline))
                _remaining(deadline)
                return out
        except (OSError, EOFError) as error:
            if error in refused:
                raise
            raise CopyUnavailable from None

    def append_until(self, position, framed, deadline):
        self._call(b"A" + _HEADER.pack(position, len(framed)) + framed, deadline)

    def append(self, position, framed):
        self.append_until(position, framed, time.monotonic() + COPY_DEADLINE)

    def frames(self):
        return self._call(b"F", time.monotonic() + COPY_DEADLINE, frames=True)

    def trim(self, head, observed):
        self._call(b"R" + _HEADER.pack(head, len(observed)) + observed, time.monotonic() + COPY_DEADLINE)

    def sync(self):
        self._call(b"S", time.monotonic() + COPY_DEADLINE)


class _Request(socketserver.BaseRequestHandler):
    def handle(self):
        sock = self.request
        deadline = time.monotonic() + COPY_DEADLINE
        copy = self.server.copy
        try:
            command = _receive(sock, 1, deadline)
            if command == b"A":
                position, size = _HEADER.unpack(_receive(sock, _HEADER.size, deadline))
                if position < 1 or not 0 < size <= _MAX_FRAME:
                    return
                framed = _receive(sock, size, deadline)
                if read_frames(framed + framed)[0] != [framed, framed]:         # one whole frame, with nothing beside it
                    return
                copy.append(position, framed)
                self.server.after_append()
            elif command == b"R":
                head, size = _HEADER.unpack(_receive(sock, _HEADER.size, deadline))
                if size != 32:
                    return
                copy.trim(head, _receive(sock, size, deadline))
            elif command in (b"S", b"F"):
                copy.sync()
            else:
                return
            sock.settimeout(_remaining(deadline))
            sock.sendall(b"K")
            if command == b"F":
                for framed in copy.frames():
                    sock.settimeout(_remaining(deadline))
                    sock.sendall(_HEADER.pack(0, len(framed)) + framed)
                sock.settimeout(_remaining(deadline))
                sock.sendall(_HEADER.pack(0, 0))
        except PositionConflict:
            try:
                sock.sendall(b"C")
            except OSError:
                pass
        except (OSError, EOFError, LogError, CopyUnavailable):
            return


class LogServer(socketserver.UnixStreamServer):
    """Single writer, with an independent durability acknowledgement endpoint."""

    def __init__(self, endpoint, path, *, after_append=lambda: None):
        parent = os.stat(os.path.dirname(os.path.abspath(endpoint)))
        if parent.st_uid != os.getuid() or stat.S_IMODE(parent.st_mode) != 0o700:
            raise ValueError("the log-copy endpoint requires an owner-private directory")
        # lstat alone cannot distinguish a live socket from one left by a crash.
        # A lock at the endpoint serializes bind, stale removal and close.
        self._endpoint_lock = os.open(endpoint + ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(self._endpoint_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                stale = os.lstat(endpoint)
            except FileNotFoundError:
                pass
            else:
                if not stat.S_ISSOCK(stale.st_mode) or stale.st_uid != os.getuid():
                    raise ValueError("unexpected log-copy endpoint file")
                os.unlink(endpoint)
            self.copy = FileLogCopy.open_local(path)
            self.after_append = after_append
            super().__init__(endpoint, _Request, bind_and_activate=False)
            try:
                self.server_bind()
                self.server_activate()
                os.chmod(endpoint, 0o600)
            except BaseException:
                self.socket.close()
                raise
        except BaseException:
            os.close(self._endpoint_lock)
            self._endpoint_lock = None
            raise

    def server_close(self):
        super().server_close()
        if self._endpoint_lock is not None:
            try:
                os.unlink(self.server_address)
            except FileNotFoundError:
                pass
            finally:
                os.close(self._endpoint_lock)
                self._endpoint_lock = None

    def handle_error(self, request, client_address):
        # socketserver's default prints a traceback, potentially including inputs.
        pass


def main():
    from .terminal import ArgumentParser

    parser = ArgumentParser(prog="upms replica log copy")
    parser.add_argument("--socket", required=True)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()
    disable_dumps()
    from .gateb_entry import require_off_scratch

    require_off_scratch(os.path.abspath(args.socket), os.path.abspath(args.log))
    with LogServer(args.socket, args.log) as service:
        service.serve_forever()


if __name__ == "__main__":
    main()
