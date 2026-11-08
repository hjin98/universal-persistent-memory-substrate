"""Run the suite: ``UPMS_PG_BIN=<env>/bin python -I -m tests`` from the repository root with src on the path."""
import sys
import unittest

from . import base

if __name__ == "__main__":
    try:
        result = unittest.main(module=None, argv=[sys.argv[0], "discover", "-s", "tests", "-t", "."],
                               exit=False).result
    finally:
        base.stop_cluster()
    sys.exit(0 if result.wasSuccessful() else 1)
