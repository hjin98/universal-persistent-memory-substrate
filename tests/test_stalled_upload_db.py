"""BK-2, captures during a stalled upload (evidence 1.90 section 4.13).

The daemon runs with all its background loops and publishes a real archive through its transfer process.
rclone's local backend stands in for F-REMOTE. In front of it, a program named rclone holds the upload
until the last capture is acknowledged. Captures are issued by the clock, never by the answer to an
earlier one, and each latency counts from the time at which its capture was due.

``UPMS_BK2_FULL=1`` runs the case as written (``FullStall``): 600 captures over 600 s of real time.
``ShortStall`` does the same for 20 s. It guards the code from day to day and is no evidence for BK-2."""
from concurrent.futures import ThreadPoolExecutor, wait
import os
from pathlib import Path
import shutil
import time
import unittest
from unittest.mock import patch

from upms import archive, backup
from upms.ids import new_id

from .test_backup import PG_BIN
from .test_session_capture import CaptureCase

FULL = os.environ.get("UPMS_BK2_FULL") == "1"
TARGET = 2.0                                            # seconds from issue to durable acknowledgement
HOLDING_RCLONE = """#!/bin/sh
case " $* " in *" copyto "*)
  echo $$ > "{root}/held.new"
  mv "{root}/held.new" "{root}/held"
  read _ < "{root}/release"
esac
exec "{rclone}" "$@"
"""


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "requires PostgreSQL and rclone's offline local backend")
class Stall(CaptureCase):
    def setUp(self):
        super().setUp()
        self.provider = Path(self.root, "provider-" + new_id()[:6])
        self.provider.mkdir()
        self.shim = Path(self.root, "shim-" + new_id()[:6])
        self.shim.mkdir()
        os.mkfifo(self.shim / "release")
        program = self.shim / "rclone"
        program.write_text(HOLDING_RCLONE.format(root=self.shim, rclone=shutil.which("rclone")))
        program.chmod(0o700)
        path = patch.dict(os.environ, PATH=f"{self.shim}{os.pathsep}{os.environ['PATH']}")
        path.start()
        self.addCleanup(path.stop)
        private = Path(self.cfg.owner_dir, "backup")
        private.mkdir(mode=0o700, exist_ok=True)
        archive._write_file(str(private / "rclone.conf"), b"[fremote]\ntype = local\n")
        self.target = {"target_id": new_id(), "class": "remote", "policy": "dated", "keep_latest": 3,
                       "locator": {"remote": "fremote", "path": str(self.provider), "backend": "local"}}
        offer = backup.offer_kit(self.kms, self.tenant)
        offer.activate(self.inst.logged, owner=self.ids["owner"], typed_code=offer.code, targets=[self.target])
        self.d.start_workers()
        self.addCleanup(self.d._stop.set)

    def release(self):
        """Let the held upload go on. Never blocks, whether or not anything waits."""
        gate = os.open(self.shim / "release", os.O_RDWR)
        self.addCleanup(os.close, gate)
        os.write(gate, b"\n")

    def assert_held(self, upload):
        """The program that rclone's caller waits for still stands before the copy."""
        pid = int((self.shim / "held").read_text())
        self.assertIn(str(self.shim / "rclone").encode(), Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0"))
        self.assertFalse(upload.done())
        self.assertEqual(os.listdir(self.provider), [])

    def capture_beside_a_stalled_upload(self, count):
        self.assertEqual(self.sql("SELECT current_setting('fsync'), current_setting('synchronous_commit')"),
                         [("on", "on")])
        before = {ref for ref, in self.sql("SELECT revision_id FROM canonical.event")}

        def capture(due):
            text = f"Synthetic capture during a stalled upload, {new_id()}."
            reply = self.call(self.connection("cli"), "capture_direct", request_id=new_id(), text=text)
            return time.monotonic() - due, reply, text

        with ThreadPoolExecutor(count + 1) as pool:     # a thread for each capture: none waits for another
            upload = pool.submit(self.ok, self.connection("cli"), "backup_run", target=self.target["target_id"])
            try:
                limit = time.monotonic() + 60
                while not (self.shim / "held").exists():
                    self.assertFalse(upload.done(), "the archive ended before its upload")
                    self.assertLess(time.monotonic(), limit, "the upload did not start")
                    time.sleep(0.05)
                start, captures = time.monotonic(), []
                for second in range(1, count + 1):
                    time.sleep(max(0, start + second - time.monotonic()))
                    captures.append(pool.submit(capture, start + second))
                late = wait(captures, timeout=TARGET).not_done
                answers = [item.result() for item in captures if item not in late]
                stalled = time.monotonic() - start
                self.assert_held(upload)
            finally:
                self.release()
            latencies = [latency for latency, _, _ in answers]
            print(f"\n{self.id()}: {len(answers)} of {count} captures answered during a stall of {stalled:.1f} s."
                  f"{'' if FULL and count == 600 else ' This run does not count for BK-2.'}"
                  f" Latencies in ms, in order of issue: {[round(1000 * value) for value in latencies]}", flush=True)
            self.assertEqual(len(late), 0, "captures without an answer when the last one was due")
            refused = [reply for _, reply, _ in answers if reply.get("result", {}).get("outcome") != "committed"]
            self.assertEqual(refused, [])
            self.assertLessEqual(max(latencies), TARGET)
            outcome, = upload.result(120)["outcomes"]
        self.assertEqual(outcome["state"], "current")
        self.assertEqual(os.listdir(self.provider), [outcome["name"]])
        # Acknowledged means durable: a new instance finds every capture and its text.
        expected = {reply["result"]["result"]["revision_id"]: text for _, reply, text in answers}
        revisions = set(expected)
        self.assertEqual(len(revisions), count)
        self.d._stop.set()
        self.restart()
        self.assertEqual({ref for ref, in self.sql("SELECT revision_id FROM canonical.event")} - before, revisions)
        self.assertEqual({ref for ref in revisions if not self.inst.store.exists(ref)}, set())
        for ref, text in expected.items():
            self.assertIn(text, self.expand(self.connection("cli"), revision=ref, detail="full")["content"])


class ShortStall(Stall):
    def test_a_short_stall_that_does_not_count_for_BK2(self):
        self.capture_beside_a_stalled_upload(20)


@unittest.skipUnless(FULL, "set UPMS_BK2_FULL=1: ten minutes of real time")
class FullStall(Stall):
    def test_BK2_600_captures_on_their_own_deadlines_during_a_ten_minute_stall(self):
        self.capture_beside_a_stalled_upload(600)
