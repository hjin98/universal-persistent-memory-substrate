"""Run the suite: ``UPMS_PG_BIN=<env>/bin python -I -m tests`` from the repository root with src on the path."""
import os
import sys
import unittest

if __name__ == "__main__":
    from . import FIXTURE_ROOT, base, log_custody

    if os.isatty(0):                    # a question that a test leaves open must not wait for whoever started the suite
        os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
    logs = log_custody.start(os.environ["UPMS_FIXTURE_SITE"])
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
    custody = log_custody.Report(logs)
    print(custody, file=sys.stderr if custody.hits else sys.stdout)
    sys.exit(0 if result.wasSuccessful() and not custody.hits else 1)
