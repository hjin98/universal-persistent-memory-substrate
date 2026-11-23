"""Run the suite: ``UPMS_PG_BIN=<env>/bin python -I -m tests`` from the repository root with src on the path."""
import sys
import unittest

from . import base

if __name__ == "__main__":
    try:
        # With module names (``python -m tests tests.test_index ...``) only those run; else the whole suite.
        argv = [sys.argv[0], *sys.argv[1:]] if sys.argv[1:] else [sys.argv[0], "discover", "-s", "tests", "-t", "."]
        result = unittest.main(module=None, argv=argv, exit=False).result
    finally:
        base.stop_cluster()
    sys.exit(0 if result.wasSuccessful() else 1)
