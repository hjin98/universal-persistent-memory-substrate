"""Run the suite: ``UPMS_PG_BIN=<env>/bin python -I -m tests`` from the repository root with src on the path."""
import sys
import unittest

if __name__ == "__main__":
    from . import FIXTURE_ROOT, base

    try:
        argv = ([sys.argv[0], *sys.argv[1:]] if sys.argv[1:]
                else [sys.argv[0], "discover", "-s", "tests", "-t", "."])
        result = unittest.main(module=None, argv=argv, exit=False).result
    finally:
        base.stop_cluster()
    violations = FIXTURE_ROOT / "violations"
    if violations.exists():
        print(violations.read_text(), end="", file=sys.stderr)
        sys.exit(1)
    print("Fixture sentinel: zero real-host probes")
    sys.exit(0 if result.wasSuccessful() else 1)
