"""Run the suite: ``UPMS_PG_BIN=<env>/bin python -I -m tests`` from the repository root with src on the path."""
import sys
import tempfile
import unittest

if __name__ == "__main__":
    from . import fixture_host

    with tempfile.TemporaryDirectory(prefix="upms-host-") as directory:
        root = fixture_host.bind(directory)
        from . import base

        try:
            argv = ([sys.argv[0], *sys.argv[1:]] if sys.argv[1:]
                    else [sys.argv[0], "discover", "-s", "tests", "-t", "."])
            result = unittest.main(module=None, argv=argv, exit=False).result
        finally:
            base.stop_cluster()
        violations = root / "violations"
        if violations.exists():
            print(violations.read_text(), end="", file=sys.stderr)
            sys.exit(1)
        sys.exit(0 if result.wasSuccessful() else 1)
