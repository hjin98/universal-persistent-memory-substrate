"""A front end's connection to ``upmsd`` (D4 0.51 §3.1, §4.2; reading I-71).

``upms`` and ``upms-mcp`` hold no database credential. Each reads two credentials, the
owner's and its own transmitter's (``cli`` or ``mcp``), and presents both in ``hello``.
"""
from __future__ import annotations

import socket

from . import credentials
from .errors import CODES, UpmsError
from .protocol import read_frame, write_frame


def _raise(frame: dict) -> None:
    code = frame.get("error")
    fields = {k: v for k, v in frame.items() if k not in ("id", "error")}
    if code in CODES:
        raise UpmsError(code, **fields)
    raise ConnectionError("unexpected answer from upmsd")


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
        write_frame(self._w, self.greeting())
        answer = read_frame(self._r)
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
        write_frame(self._w, {"id": rid, "op": op, "args": args}, declared_files=True)
        answer = read_frame(self._r)
        if answer is None:
            raise ConnectionError("upmsd closed the connection")
        if answer.get("id") != rid:
            raise ConnectionError("answer to another request")
        if "error" in answer:
            _raise(answer)
        return answer["result"]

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

    def __init__(self, socket_path: str, places: credentials.CredentialPlaces) -> None:
        super().__init__(socket_path, b"", credentials.read_credential(places.path("indexer")))

    def greeting(self) -> dict:
        return {"op": "indexer_hello", "credential": self._transmitter.hex()}
