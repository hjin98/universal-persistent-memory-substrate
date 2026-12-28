"""What each child process really received (evidence 1.90 BK-11: scan of the process environment).

A shim stands in for Python, the PostgreSQL programs and rclone. It saves the environment and the
command line the kernel gave it, from ``/proc``, and then becomes the real program. So the record holds
what the child received and not what the parent meant to pass. The records may hold a leaked secret:
the directory belongs to the test, which removes it, and a failure names only the program.
"""
from __future__ import annotations

import contextlib
import os
from pathlib import Path
import shutil
import sys
from unittest import mock

POSTGRES = ("initdb", "pg_basebackup", "pg_controldata", "pg_ctl", "pg_dump", "pg_restore", "pg_verifybackup", "psql")
SHIM = """#!/bin/bash -p
r='{records}/{name}'.$$.$EPOCHREALTIME
/bin/cat /proc/$$/environ > "$r.env" && /bin/cat /proc/$$/cmdline > "$r.args" || exit 97
exec -a '{shown}' '{real}' "$@"
"""


class ChildEnvironments:
    def __init__(self, directory, pg_bin):
        root = Path(directory)
        self.bin, self.records = root / "bin", root / "records"
        self.bin.mkdir(parents=True, mode=0o700)
        self.records.mkdir(mode=0o700)
        self.python = str(self.bin / "python")
        # Python takes its executable from argv[0], and its libraries from the home named here. So a
        # child's own children are started through the shim too.
        (root / "pyvenv.cfg").write_text(f"home = {Path(sys.executable).parent}\ninclude-system-site-packages = true\n")
        programs = {"python": sys.executable, **{name: os.path.join(pg_bin, name) for name in POSTGRES}}
        if rclone := shutil.which("rclone"):
            programs["rclone"] = rclone
        for name, real in programs.items():
            shim = self.bin / name
            shown = shim if name == "python" else real           # pg_ctl finds postgres beside argv[0]
            shim.write_text(SHIM.format(records=self.records, name=name, shown=shown, real=real))
            shim.chmod(0o700)

    @contextlib.contextmanager
    def observed(self, *modules):
        """Children started here use the shims; ``modules`` are test modules that name ``PG_BIN``."""
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(sys, "executable", self.python))
            stack.enter_context(mock.patch.dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}"))
            for module in modules:
                stack.enter_context(mock.patch.object(module, "PG_BIN", str(self.bin)))
            yield self

    def seen(self) -> list[tuple[str, list[str], bytes]]:
        """Each child since the last call: its program, its arguments, and its environment."""
        found = []
        for args in sorted(self.records.glob("*.args")):
            environment = args.with_suffix(".env")
            command = args.read_bytes().split(b"\0")[3:-1]       # after "/bin/bash", "-p" and the shim
            found.append((args.name.split(".")[0], [os.fsdecode(a) for a in command], environment.read_bytes()))
            args.unlink()
            environment.unlink()
        return found

    def check(self, test, needles, expected) -> None:
        """Since the last call every program and argument pair in ``expected`` ran, and no child
        received a needle."""
        seen = self.seen()
        for program, argument in expected:
            test.assertTrue(any(name == program and argument in args for name, args, _ in seen),
                            f"no {program} child with {argument} was observed")
        for name, args, environment in seen:
            received = environment + "\0".join(args).encode()
            test.assertFalse(any(n in received for n in needles), f"a {name} child received a secret")
