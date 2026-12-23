"""The Gate B R13 scratch scope mapping, in provisioning order."""

import re
from types import MappingProxyType
from typing import NamedTuple

COPY_STEM_PATTERN = r"upms-b8-([0-9a-f]{64})-([1-9][0-9]*)"
COPY_STEM = re.compile(COPY_STEM_PATTERN)
OPTION_A_OWNER_DECISION_SHA256 = "5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51"


def option_a_enabled():
    return OPTION_A_OWNER_DECISION_SHA256 == (
        "5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51")


class Scope(NamedTuple):
    name: str
    project: int
    hard_kib: int
    hard_inodes: int
    directories: tuple[str, ...]
    option_a_directories: tuple[str, ...] = ()
    copy_suffix: str = ""
    copy_is_file: bool = False


SCOPES = MappingProxyType({
    "verify": (
        Scope("scope-anchor", 11, 2688 * 1024, 93536, (), ("anchor-data",)),
        Scope("scope-verifier", 12, 2816 * 1024, 95072, (), copy_suffix=".verify"),
        Scope("scope-selection", 13, 1216 * 1024, 16000, (), ("archive-selection",)),
        Scope("scope-sockets", 14, 60 * 1024, 1000, ("source-socket", "verify-socket"), ("anchor-socket",)),
        Scope("scope-tmp", 15, 4 * 1024, 24, ()),
    ),
    "decompress": (Scope("scope-spool", 21, 896 * 1024, 2056, (), copy_suffix=".staging"),),
    "diag": (Scope("scope-diag", 31, 256 * 1024, 4096, (), copy_suffix=".diag", copy_is_file=True),),
})

# Capacity r6 lines 112, 113, 115 and 116 (KiB, inodes). They have no project.
VERIFY_UNSCOPED = ((512 * 1024, 16000), (64 * 1024, 16000), (128 * 1024, 1024), (64 * 1024, 1024))
