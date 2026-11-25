"""Daemon scheduling and owner presentation for the standalone host checker."""
from __future__ import annotations

import json
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import _hostcheck_tool as checker

INTERVAL = 24 * 60 * 60
ATTENTION = (checker.WARN, checker.UNKNOWN)
REPORT_LIMIT = 2 << 20


class HostChecks:
    def __init__(self, data_dir, log, *, clock=time.monotonic):
        self.data_dir = data_dir
        self.log = log
        self.clock = clock
        self.condition = threading.Condition()
        self.report = None
        self.previous = set()
        self.notices = {}
        self.generation = 0
        self.running = False
        self.requested = False
        self.stopped = False

    def start(self):
        threading.Thread(target=self._serve, name="hostcheck", daemon=True).start()

    def close(self):
        with self.condition:
            self.stopped = True
            self.condition.notify_all()

    def check(self):
        """Wait for a new report on this connection only. Other requests can serve."""
        with self.condition:
            generation = self.generation + (2 if self.running else 1)
            self.requested = True
            self.condition.notify_all()
            self.condition.wait_for(lambda: self.generation >= generation or self.stopped)
            return self.report or self._failed("supervision stopped")

    def status(self):
        with self.condition:
            report = self.report
            if report is None:
                return {"state": "pending", "warnings": None, "unknowns": None, "findings": []}
            findings = [{k: f[k] for k in ("check", "level", "summary", "action")}
                        for f in report["findings"] if f["level"] in ATTENTION]
        return {"state": "reported", "warnings": sum(f["level"] == checker.WARN for f in findings),
                "unknowns": sum(f["level"] == checker.UNKNOWN for f in findings), "findings": findings}

    def take_notices(self):
        with self.condition:
            notices = list(self.notices.values())
            self.notices.clear()
            return notices

    def has_notices(self):
        with self.condition:
            return bool(self.notices)

    def _publish(self, report):
        findings = report["findings"]
        current = {(f["check"], f["level"], f["summary"], f["detail"], f["action"]): f
                   for f in findings if f["level"] in ATTENTION}
        for f in findings:
            self.log("host_check", check=f["check"], level=f["level"])
        with self.condition:
            for key, finding in current.items():
                if key not in self.previous:
                    self.notices[key] = {k: finding[k] for k in ("check", "level", "summary")}
            self.previous = current.keys()
            self.report = report
            self.generation += 1
            self.running = False
            self.condition.notify_all()

    @staticmethod
    def _failed(reason):
        return {"run": checker.provenance(), "findings": checker.failed_all(reason)}

    def _spawn(self):
        script = Path(checker.__file__).absolute()
        return subprocess.Popen([sys.executable, "-IB", str(script), "--data-dir", self.data_dir, "--serve"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    @staticmethod
    def _collect(process):
        if process is not None:
            for stream in (process.stdin, process.stdout):
                try:
                    stream.close()
                except OSError:
                    pass
            # The checker supervisor may need to finish collecting a child after its report.
            threading.Thread(target=process.wait, daemon=True).start()

    def _serve(self):
        due = self.clock()
        process = None
        try:
            while True:
                with self.condition:
                    while not self.stopped and not self.requested and self.clock() < due:
                        self.condition.wait(due - self.clock())
                    if self.stopped:
                        return
                    self.running = True
                    self.requested = False
                    if self.clock() >= due:
                        due = self.clock() + INTERVAL
                try:
                    if process is None:
                        process = self._spawn()
                    process.stdin.write(b"check\n")
                    process.stdin.flush()
                    line = process.stdout.readline(REPORT_LIMIT + 1)
                    if len(line) > REPORT_LIMIT or not line.endswith(b"\n"):
                        raise ValueError("report framing")
                    report = json.loads(line)
                    if not isinstance(report, dict) or set(report) != {"findings", "run"} or not report["findings"]:
                        raise ValueError("report shape")
                except (OSError, ValueError):
                    self._collect(process)
                    process = None
                    report = self._failed("supervisor unavailable")
                self._publish(report)
        finally:
            self._collect(process)
