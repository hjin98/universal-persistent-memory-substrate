"""The ``upmsd`` socket protocol (D4 0.51 §3.1, §3.2; reading I-71).

Frames are JSON objects, one per line, UTF-8, at most ``MAX_FRAME`` bytes.
The authenticated CLI file request has the separate ``MAX_FILE_FRAME`` cap. A connection
starts with ``hello``, which authenticates two credentials (§4.2): the owner's, which makes
the owner the author of what the connection writes, and the transmitter's, the ``cli`` or
``mcp`` service principal through which it arrives (§4.1). Every later frame is a request::

    {"id": <int>, "op": "<operation>", "args": {...}}

and is answered by exactly one frame::

    {"id": <int>, "result": {...}}          or          {"id": <int>, "error": "<code>", ...fields}

where the error is a D4 §18 code with content-free fields. A frame that is not valid JSON,
not an object, longer than ``MAX_FRAME`` or without a well-formed ``id`` closes the
connection: the reader cannot tell which request it answered.
"""
from __future__ import annotations

import json
from typing import BinaryIO

# An inline capture is at most 1 MiB of text (§8.2); JSON escapes a control character as six
# bytes, so its frame is at most 6 MiB plus the request's other fields (F-I8A-05).
MAX_FRAME = 8 << 20
MAX_FILE_FRAME = 16 << 20  # one authenticated, base64-encoded 10 MiB declared file
MAX_ID = 1 << 53


def _frame_limit(frame: dict) -> int:
    args = frame.get("args")
    if frame.get("op") == "capture_direct" and isinstance(args, dict) and "file_bytes" in args:
        return MAX_FILE_FRAME
    return MAX_FRAME


class ProtocolError(Exception):
    """The peer sent something that is not a frame; the connection closes."""


def read_frame(rfile: BinaryIO, *, declared_files: bool = False) -> dict | None:
    """The next frame, or None at a clean end of stream."""
    limit = MAX_FILE_FRAME if declared_files else MAX_FRAME
    line = rfile.readline(limit + 1)
    if not line:
        return None
    if len(line) > limit or not line.endswith(b"\n"):
        raise ProtocolError("frame too long or unterminated")
    try:
        frame = json.loads(line)
    except (ValueError, UnicodeDecodeError):
        raise ProtocolError("not JSON") from None
    if not isinstance(frame, dict):
        raise ProtocolError("not an object")
    if len(line) > (_frame_limit(frame) if declared_files else MAX_FRAME):
        raise ProtocolError("frame too long")
    return frame


def write_frame(wfile: BinaryIO, frame: dict, *, declared_files: bool = False) -> None:
    data = json.dumps(frame, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    if len(data) + 1 > (_frame_limit(frame) if declared_files else MAX_FRAME):
        raise ProtocolError("frame too long")
    wfile.write(data + b"\n")
    wfile.flush()


def request_id(frame: dict) -> int:
    rid = frame.get("id")
    if isinstance(rid, bool) or not isinstance(rid, int) or not 0 <= rid < MAX_ID:
        raise ProtocolError("request without a well-formed id")
    return rid
