"""Inventory and verify the locally provisioned Slice 1a-core dependencies."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from tools.study.records import canonical, read


BINARIES = ("postgres", "initdb", "pg_ctl", "pg_basebackup", "pg_dump", "pg_restore", "pg_receivewal",
            "pg_waldump", "pg_isready", "psql", "age", "rclone", "bao")
REQUIRED_PACKAGES = {
    "cryptography", "jieba", "lingua-language-detector", "mcp", "numpy", "onnxruntime",
    "psycopg", "pyrage", "pystemmer", "regex", "tiktoken", "tokenizers", "zstandard",
}


def _name(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _entry(version, path):
    return {"version": version, "sha256": _file_digest(path)}


def _distribution(dist):
    files = dist.files
    if not files:
        raise ValueError("missing Python distribution file inventory")
    # Hash installed bytes, including shared libraries and package data.
    # Bytecode caches are generated at runtime and are platform-local.
    payload = [(str(path), _file_digest(dist.locate_file(path)))
               for path in sorted(files) if path.suffix != ".pyc"]
    return {"version": dist.version, "sha256": hashlib.sha256(canonical(payload)).hexdigest()}


def inventory():
    """No imports of optional packages, network, or dependency installation."""
    pins = {"python": _entry(sys.version.split()[0], Path(sys.executable))}
    missing = []
    packages = {_name(dist.metadata["Name"]): dist for dist in importlib.metadata.distributions()}
    for name in sorted(REQUIRED_PACKAGES | packages.keys()):
        key = "python:" + name
        try:
            pins[key] = _distribution(packages[name])
        except (KeyError, ValueError, OSError):
            missing.append(key)
    pg_bin = os.environ.get("UPMS_PG_BIN", str(Path(sys.executable).parent))
    for command in BINARIES:
        key = "builtin:" + command
        location = (Path(pg_bin) / command if command.startswith("pg") or command in {"initdb", "postgres", "psql"}
                    else shutil.which(command, path=str(Path(sys.executable).parent)))
        try:
            if location is None:
                raise FileNotFoundError
            version = subprocess.check_output([location, "--version"], stderr=subprocess.DEVNULL,
                                              text=True, timeout=10).strip()
            if not version:
                raise ValueError
            pins[key] = _entry(version, Path(location))
        except (OSError, ValueError, subprocess.SubprocessError):
            missing.append(key)
    assets = (
        ("jieba:dictionary", packages.get("jieba"), "dict.txt"),
        ("lingua:models", packages.get("lingua-language-detector"), None),
        ("e5:onnx", os.getenv("UPMS_E5_DIR"), "model.onnx"),
        ("e5:tokenizer", os.getenv("UPMS_E5_DIR"), "tokenizer.json"),
        ("tiktoken:o200k_base", os.getenv("UPMS_TOKENIZER_DIR"), "tokenizer/o200k_base.tiktoken"),
    )
    for key, source, filename in assets:
        try:
            if source is None:
                raise FileNotFoundError
            if key == "jieba:dictionary":
                pins[key] = _entry(source.version, source.locate_file("jieba/" + filename))
            elif key == "lingua:models":
                # The installed Python extension embeds its language models.
                pins[key] = pins["python:lingua-language-detector"].copy()
            else:
                version = "614241f" if key.startswith("e5:") else packages["tiktoken"].version
                pins[key] = _entry(version, Path(source) / filename)
        except (KeyError, OSError):
            missing.append(key)
    return {"pins": pins, "missing": sorted(missing)}


def _verified_pins(locked, current):
    if current["missing"] or locked["missing"]:
        raise ValueError("dependency inventory incomplete")
    pins = locked["pins"]
    if not pins or any(not isinstance(pin.get("version"), str) or not pin["version"]
                       or not re.fullmatch("[0-9a-f]{64}", pin.get("sha256", ""))
                       for pin in pins.values()):
        raise ValueError("unhashed dependency")
    if pins != current["pins"]:
        raise ValueError("dependency lock differs from build")
    return pins


def require_current(record, locked, current, configuration_revision):
    """Refuse missing bindings and stale evidence even when its case passed."""
    pins = _verified_pins(locked, current)
    hashes = {name: pin["sha256"] for name, pin in pins.items()}
    if record.get("dependency_hashes") != hashes:
        raise ValueError("stale or missing evidence dependency hashes")
    if not configuration_revision or record.get("configuration_revision") != configuration_revision:
        raise ValueError("stale or missing evidence configuration revision")
    if record.get("result") != "pass":
        raise ValueError("evidence case did not pass")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inventory")
    check = sub.add_parser("verify-build")
    check.add_argument("lock", type=Path)
    check = sub.add_parser("verify-evidence")
    check.add_argument("lock", type=Path)
    check.add_argument("record", type=Path)
    check.add_argument("freeze", type=Path)
    args = parser.parse_args(argv)
    current = inventory()
    if args.command == "inventory":
        print(json.dumps(current, sort_keys=True, indent=2))
        return 0
    try:
        locked = read(args.lock)
        if args.command == "verify-build":
            _verified_pins(locked, current)
        else:
            require_current(read(args.record), locked, current, read(args.freeze)["configuration_revision"])
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as error:
        print(f"dependency verification refused: {type(error).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
