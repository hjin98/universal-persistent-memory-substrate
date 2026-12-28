"""A front end's connection to ``upmsd`` (D4 0.51 §3.1, §4.2; reading I-71).

``upms`` and ``upms-mcp`` hold no database credential. Each reads two credentials, the
owner's and its own transmitter's (``cli`` or ``mcp``), and presents both in ``hello``.
"""
from __future__ import annotations

import socket

from . import credentials
from .errors import CODES, UpmsError
from .protocol import ProtocolError, encode_frame, read_frame, send_frame


def _raise(frame: dict) -> None:
    code = frame.get("error")
    fields = {k: v for k, v in frame.items() if k not in ("id", "error")}
    if code in CODES:
        raise UpmsError(code, **fields)
    raise ConnectionError("unexpected answer from upmsd")


class RequestEncodingError(ValueError):
    """The request could not be framed locally. No bytes were sent."""


class Client:
    def __init__(self, socket_path: str, owner_credential: bytes, transmitter_credential: bytes) -> None:
        self._path = socket_path
        self._owner = owner_credential
        self._transmitter = transmitter_credential
        self._sock: socket.socket | None = None
        self._next = 1
        self.hello: dict | None = None

    @classmethod
    def from_places(cls, socket_path: str, places: credentials.CredentialPlaces, transmitter: str) -> "Client":
        return cls(socket_path, credentials.read_credential(places.path(credentials.OWNER)),
                   credentials.read_credential(places.path(transmitter)))

    def greeting(self) -> dict:
        return {"op": "hello", "owner_credential": self._owner.hex(),
                "transmitter_credential": self._transmitter.hex()}

    def connect(self) -> "Client":
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.connect(self._path)
        self._sock = s
        self._r, self._w = s.makefile("rb"), s.makefile("wb")
        answer = self._exchange(self.greeting())
        if answer is None:
            raise ConnectionError("upmsd closed the connection")
        if "error" in answer:
            self.close()
            _raise(answer)
        self.hello = answer["result"]
        return self

    def call(self, op: str, /, **args) -> dict:
        """``op`` is positional-only: an argument of that name, or ``self``, is data (F-I8BR-02)."""
        rid, self._next = self._next, self._next + 1
        answer = self._exchange({"id": rid, "op": op, "args": args}, declared_files=True)
        if answer is None:
            raise ConnectionError("upmsd closed the connection")
        if answer.get("id") != rid:
            raise ConnectionError("answer to another request")
        if "error" in answer:
            _raise(answer)
        return answer["result"]

    def _exchange(self, frame, **options):
        try:
            data = encode_frame(frame, **options)
        except (ProtocolError, ValueError, TypeError, RecursionError):
            raise RequestEncodingError from None
        self._w.write(data)
        self._w.flush()
        return read_frame(self._r)

    def interrupt(self) -> None:
        """End the connection from another thread: a call that waits for its answer never reads it."""
        try:
            self._sock.shutdown(socket.SHUT_RDWR)
        except (OSError, AttributeError):
            pass

    def forget(self, *, closing: bool) -> None:
        """Let go of the last answer, which the reader's buffer still holds; with ``closing``, after
        ``interrupt``, also of one that nobody read."""
        read = getattr(self, "_r", None)
        if closing:
            self.close()
        elif self._sock is not None:
            self._r = self._sock.makefile("rb")
        if read is not None and not read.closed:
            read.close()

    def close(self) -> None:
        if self._sock is not None:
            for f in (self._r, self._w):
                try:
                    f.close()
                except OSError:
                    pass
            self._sock.close()
            self._sock = None

    def __enter__(self) -> "Client":
        return self.connect()

    def __exit__(self, *exc) -> None:
        self.close()


class IndexClient(Client):
    """The indexer authenticates as itself, without an owner's credential."""

    def __init__(self, socket_path: str, places: credentials.CredentialPlaces, guard=None) -> None:
        self.guard = guard
        super().__init__(socket_path, b"", credentials.read_credential(places.path("indexer")))

    def greeting(self) -> dict:
        from .index_jobs import worker_build

        return {"op": "indexer_hello", "credential": self._transmitter.hex(), "build": worker_build()}

    def _exchange(self, frame, **options):
        if self.guard is None:
            return super()._exchange(frame, **options)
        try:
            self.guard.check()
            send_frame(self._sock, encode_frame(frame, **options), self.guard.admit)
            reply = read_frame(self._r)
            self.guard.check()
            return reply
        except BaseException:
            self.close()
            raise
