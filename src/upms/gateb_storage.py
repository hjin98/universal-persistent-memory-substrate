"""Gate B formatter parameters and the separate versioned geometry record."""

import json
import re

from .gateb_scratch import SCOPES

ALLOCATIONS = ("instance", "verify", "decompress", "diag")
RECORD = "generation-storage-v2.json"
VERSION = 2
RECORD_MAX_BYTES = 64 * 1024
BLOCK_SIZE = 4096
INODE_SIZE = 256
INODE_RATIO = 16384
JOURNAL_BYTES = 64 * 1024**2
FEATURES = ("64bit", "dir_index", "dir_nlink", "ext_attr", "extent", "extra_isize", "filetype",
            "flex_bg", "has_journal", "huge_file", "large_file", "metadata_csum",
            "project", "quota", "resize_inode", "sparse_super")
MIB = 1024**2
# Project IDs are local to each allocation. Live binds all admitted future
# increments on the initial live tree, including the Gate C in-place target.
INSTANCE_PROJECTS = {"live": (1, 2816, 92048), "stage": (2, 1536, 90000),
                     "custody": (3, 2184, 1056)}


def mapping(name):
    size = {"instance": 8192, "verify": 8192, "decompress": 4096, "diag": 4096}[name] * MIB
    offset = 16 * MIB if name == "instance" else 0
    return {"kind": "luks2" if offset else "plain", "offset": offset,
            "length": size - offset, "sector_size": 512}


def format_args(name, filesystem_uuid, device):
    return ("-q", "-t", "ext4", "-T", "default", "-L", "upms-" + name, "-U", filesystem_uuid,
            "-m", "0", "-b", str(BLOCK_SIZE), "-I", str(INODE_SIZE), "-i", str(INODE_RATIO),
            "-J", "size=64", "-O", "none," + ",".join(FEATURES), "-E",
            "quotatype=prjquota,lazy_itable_init=0,lazy_journal_init=0", device,
            str(mapping(name)["length"] // BLOCK_SIZE))


def encode(document):
    return (json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def validate_geometry(name, values):
    if (type(values) is not list or len(values) != 3
            or any(type(value) is not int or value <= 0 for value in values)
            or values[0] > mapping(name)["length"] // BLOCK_SIZE or values[2] != BLOCK_SIZE):
        raise ValueError("held: invalid mounted geometry")
    return tuple(values)


def load_record(raw, boot, expected, *, fixture, account=None):
    if len(raw) > RECORD_MAX_BYTES:
        raise ValueError("held: oversized generation storage record")
    document = json.loads(raw)
    if (type(document) is not dict or set(document) != {"version", "boot", "fixture", "generations"}
            or type(document["version"]) is not int or document["version"] != VERSION
            or document["fixture"] is not fixture
            or raw != encode(document) or document["boot"] != boot
            or type(document["generations"]) is not list
            or len(document["generations"]) != len(expected)):
        raise ValueError("held: invalid or stale generation storage record")
    entries = {}
    for entry, (name, generation, filesystem) in zip(document["generations"], expected):
        if (type(entry) is not dict
                or set(entry) != {"name", "generation", "filesystem", "mapping", "formatter",
                                  "superblock", "geometry", "projects", "root_inode", "format_argv"}
                or type(entry["generation"]) is not int
                or type(entry["root_inode"]) is not int or entry["root_inode"] <= 0
                or (entry["name"], entry["generation"], entry["filesystem"]) != (name, generation, filesystem)
                or encode(entry["mapping"]) != encode(mapping(name))):
            raise ValueError("held: generation storage identity differs")
        formatter = entry["formatter"]
        if (type(formatter) is not dict
                or set(formatter) != {"binary", "sha256", "version", "config_sha256"}
                or not isinstance(formatter["binary"], str) or not formatter["binary"].startswith("/")
                or not isinstance(formatter["version"], str) or not formatter["version"]
                or any(not isinstance(formatter[key], str) or not re.fullmatch(r"[0-9a-f]{64}", formatter[key])
                       for key in ("sha256", "config_sha256"))):
            raise ValueError("held: invalid formatter evidence")
        if entry["format_argv"] != list(format_args(name, filesystem, "/dev/mapper/upms-" + name)):
            raise ValueError("held: formatter arguments differ")
        blocks, inodes, fragment = validate_geometry(name, entry["geometry"])
        expected_superblock = [mapping(name)["length"] // BLOCK_SIZE, inodes, JOURNAL_BYTES]
        if encode(entry["superblock"]) != encode(expected_superblock):
            raise ValueError("held: superblock geometry differs from mounted geometry")
        validate_projects(name, entry["projects"], account=account)
        entries[name] = entry
    return entries


def validate_projects(name, projects, *, account=None):
    if name in SCOPES:
        if type(projects) is not dict or set(projects) != {scope.name for scope in SCOPES[name]}:
            raise ValueError("held: malformed scratch scope evidence")
        for scope in SCOPES[name]:
            row = projects[scope.name]
            if (type(row) is not dict
                    or set(row) != {"id", "hard_kib", "hard_inodes", "root_bytes", "root_inodes",
                                    "inode", "inode_generation", "uid", "gid", "mode"}
                    or any(type(value) is not int for value in row.values())
                    or (row["id"], row["hard_kib"], row["hard_inodes"])
                    != (scope.project, scope.hard_kib, scope.hard_inodes)
                    or not 0 < row["root_bytes"] <= scope.hard_kib * 1024
                    or row["root_bytes"] % BLOCK_SIZE or row["root_inodes"] != 1
                    or row["inode"] <= 0 or not 0 <= row["inode_generation"] < 2**32
                    or not 0 <= row["uid"] < 2**32 - 1 or not 0 <= row["gid"] < 2**32 - 1
                    or account is not None and (row["uid"], row["gid"]) != account
                    or row["mode"] != 0o700):
                raise ValueError("held: invalid scratch scope charge or identity")
        return
    expected = INSTANCE_PROJECTS
    if type(projects) is not dict or set(projects) != set(expected):
        raise ValueError("held: malformed project evidence")
    for role, (project, mib, inodes) in expected.items():
        row = projects[role]
        if (type(row) is not dict
                or set(row) != {"id", "hard_kib", "hard_inodes", "used_bytes", "used_inodes", "inode"}
                or any(type(value) is not int for value in row.values())
                or (row["id"], row["hard_kib"], row["hard_inodes"]) != (project, mib * 1024, inodes)
                or not 0 <= row["used_bytes"] <= mib * MIB
                or not 0 < row["used_inodes"] <= inodes or row["inode"] <= 0):
            raise ValueError("held: invalid project charge or limits")
