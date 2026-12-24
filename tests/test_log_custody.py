"""W-4 (evidence 1.89, scan S-6): the content-free log scan that every ``python -m tests`` run ends
with (``log_custody``). A run of its own shows that a search leaves no payload in any log; another,
which leaks on purpose, shows that each kind of log is read."""
from __future__ import annotations

import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import psycopg

from upms import crypto, daemon, mcp
from upms.ids import new_id

from .base import DbCase
from .log_custody import Report

LEAKING = "UPMS_TEST_LEAKS"
LEAKED = ("quillfeather", "marrowbone", "thistledown", "cobblestone")       # in no source file of the product


@unittest.skipUnless(os.environ.get(LEAKING), "leaks on purpose; started by ScannedRun")
class Leaks(DbCase):
    def test_leaks(self):
        for text in LEAKED:
            crypto.seal(bytes(32), "tenant", new_id(), "payload", f"Synthetic note about {text}.".encode())
        with contextlib.redirect_stderr(io.StringIO()):                          # in-process daemon and adapter
            daemon._log("fixture", query=LEAKED[0])
            mcp._log(LEAKED[1])
        subprocess.run([sys.executable, "-c", f"from upms import daemon; daemon._log('x', q={LEAKED[2]!r})"],
                       stderr=subprocess.DEVNULL, check=True)                    # a process nobody reads
        with self.assertRaises(psycopg.Error):                                   # the PostgreSQL server
            self.sql(f"SELECT {LEAKED[3]}")


class ScannedRun(unittest.TestCase):
    def suite(self, name, **env):
        """``python -m tests name`` as a launcher of its own, with its own fixture host."""
        site = os.environ["UPMS_FIXTURE_SITE"]
        path = os.pathsep.join(entry for entry in os.environ["PYTHONPATH"].split(os.pathsep) if entry != site)
        env = {**{k: v for k, v in os.environ.items() if k != "UPMS_FIXTURE_SITE"}, "PYTHONPATH": path, **env}
        done = subprocess.run([sys.executable, "-W", "ignore", "-m", "tests", name], env=env, text=True,
                              capture_output=True, timeout=600)
        self.assertRegex(done.stderr, r"Ran 1 test in .*\n\nOK\n", done.stderr[-2000:])
        return done

    def test_W4_S6_a_search_leaves_no_payload_in_any_log(self):
        done = self.suite("tests.test_increment11a_db.Search."
                          "test_P_RES_mentions_resolve_by_rule_and_identifiers_are_exact")
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        self.assertRegex(done.stdout, r"[1-9]\d* postgres.* against [1-9]\d* fixture texts; 0 lines hold payload")

    def test_W4_S6_a_leak_into_each_kind_of_log_fails_the_run(self):
        done = self.suite("tests.test_log_custody.Leaks.test_leaks", **{LEAKING: "1"})
        self.assertEqual(done.returncode, 1)
        for kind, text in zip(("stderr", "stderr", "stderr", "postgres"), LEAKED):
            self.assertRegex(done.stderr, f"{kind}: .*word '{text}'")


class Comparison(unittest.TestCase):
    TEXT = "The quarterly meeting moved to Thursday, says Zebulon, not to 2026-12-24"

    def hits(self, *lines, texts=(), server=""):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "servers-1").write_text(server)
            Path(root, "texts-1").write_text("".join(json.dumps(text) + "\n" for text in (self.TEXT, "a" * 26, *texts)))
            Path(root, "stderr-1").write_text("\n".join(lines))
            return [line for _, line, _ in Report(root).hits]

    def test_W4_words_runs_and_unkeyed_hashes_of_a_text_are_payload(self):
        digest = hashlib.sha256(self.TEXT.encode())
        leaks = ["upmsd: x name=Zebulon", "upmsd: x moved to thursday", f"upmsd: x digest={digest.hexdigest()}",
                 f"upmsd: x digest={base64.b64encode(digest.digest()).decode()}",
                 f"upmsd: x digest={hashlib.md5(b'zebulon').hexdigest()[:16]}"]
        self.assertEqual(self.hits(*leaks), leaks)

    def test_W4_events_codes_and_identities_are_not(self):
        self.assertEqual(self.hits("upmsd: scheduled_deletion_retry kind=UpmsError deletion=" + "a" * 26,
                                   "2026-12-24 12:43:03 CST [4711] LOG:  checkpoint starting",
                                   f"upmsd: x digest={hashlib.sha256(b'another text').hexdigest()}"), [])

    def test_W4_the_directory_of_a_server_is_not_payload_in_its_log(self):
        line = 'LOG:  listening on Unix socket "/var/run/zebulon-k3x9/pg/.s.PGSQL.5432"'
        texts = ["/var/run/zebulon-k3x9/pg"]
        self.assertEqual(self.hits(line, texts=texts, server="/var/run/zebulon-k3x9/data/pg.log\n"), [])
        self.assertEqual(self.hits(line, texts=texts), [line])


if __name__ == "__main__":
    unittest.main()
