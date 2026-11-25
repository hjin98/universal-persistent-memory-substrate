"""Daemon scheduling and owner presentation for the standalone host checker."""
from __future__ import annotations

import hashlib
import json
import os
import re
import select
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from . import _hostcheck_tool as checker

INTERVAL = 24 * 60 * 60
ATTENTION = (checker.WARN, checker.UNKNOWN)
REPORT_LIMIT = 2 << 20
REPORT_TIMEOUT = 5 + checker.GRACE + 0.5
READY_TIMEOUT = 10
READY = b"ready\n"
NOTICE_FILE = ".hostcheck-notices"
SHA256 = re.compile(r"[0-9a-f]{64}")


def boottime():
    return time.clock_gettime(time.CLOCK_BOOTTIME)


def _validate(report):
    if not isinstance(report, dict) or set(report) != {"findings", "run"}:
        raise ValueError("report shape")
    run = report["run"]
    if (not isinstance(run, dict) or set(run) != {"checker_sha256", "python", "time"}
            or not all(isinstance(run[k], str) and run[k] for k in ("python", "time"))
            or (run["checker_sha256"] is not None and
                (not isinstance(run["checker_sha256"], str) or not SHA256.fullmatch(run["checker_sha256"])))):
        raise ValueError("report provenance")
    findings = report["findings"]
    if not isinstance(findings, list):
        raise ValueError("report findings")
    groups = {}
    for finding in findings:
        if not isinstance(finding, dict) or set(finding) != set(checker.FIELDS) or not all(
                isinstance(finding[k], str) for k in checker.FIELDS):
            raise ValueError("finding fields")
        groups.setdefault(finding["check"], []).append(finding)
    notes = groups.pop(checker.SUPERVISOR, [])
    if (len(notes) > 1 or any(f["level"] != checker.INFO or not f["summary"] for f in notes)
            or set(groups) != set(checker.CHECKS)
            or any(not checker.valid_result({"check": name, "findings": group}) for name, group in groups.items())):
        raise ValueError("finding values")
    return report


class HostChecks:
    def __init__(self, data_dir, log, *, clock=boottime, timeout=REPORT_TIMEOUT):
        self.data_dir = data_dir
        self.log = log
        self.clock = clock
        self.timeout = timeout
        self.notice_path = Path(data_dir) / NOTICE_FILE
        self.condition = threading.Condition()
        self.report = None
        self.previous = None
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
            runs = 2 if self.running else 1
            generation = self.generation + runs
            self.requested = True
            self.condition.notify_all()
            self.condition.wait_for(lambda: self.generation >= generation or self.stopped, runs * self.timeout)
            if self.generation >= generation:
                return self.report
            return self._unavailable()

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

    def _load_notices(self):
        try:
            fd = os.open(self.notice_path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
                    return set()
                raw = stream.read(REPORT_LIMIT + 1)
            if len(raw) <= REPORT_LIMIT:
                keys = json.loads(raw)
                if isinstance(keys, list) and all(isinstance(key, str) and SHA256.fullmatch(key) for key in keys):
                    return set(keys)
        except (OSError, ValueError):
            pass
        return set()

    def _save_notices(self, current):
        path = None
        try:
            fd, path = tempfile.mkstemp(dir=self.notice_path.parent, prefix=NOTICE_FILE + ".")
            with os.fdopen(fd, "w", encoding="ascii") as stream:
                json.dump(sorted(current), stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(path, self.notice_path)
        except OSError:
            if path is not None:
                try:
                    os.unlink(path)
                except OSError:
                    pass

    def _publish(self, report):
        findings = report["findings"]
        current = {hashlib.sha256(json.dumps(f, sort_keys=True).encode("ascii")).hexdigest(): f
                   for f in findings if f["level"] in ATTENTION}
        for f in findings:
            self.log("host_check", check=f["check"], level=f["level"])
        if self.previous is None:
            self.previous = self._load_notices()
        if current.keys() != self.previous:
            self._save_notices(current)
        with self.condition:
            for key, finding in current.items():
                if key not in self.previous:
                    self.notices[key] = {k: finding[k] for k in ("check", "level", "summary")}
            self.previous = set(current)
            self.report = report
            self.generation += 1
            self.running = False
            self.condition.notify_all()

    @staticmethod
    def _failed(reason):
        return {"run": {"checker_sha256": None, "python": "%d.%d.%d" % sys.version_info[:3],
                        "time": time.strftime("%Y-%m-%dT%H:%M:%S+0000", time.gmtime())},
                "findings": checker.failed_all(reason)}

    def _unavailable(self):
        report = self._failed("supervisor unavailable")
        previous = self.report
        if previous and any(f["check"] == checker.SUPERVISOR for f in previous["findings"]):
            report["findings"].append(checker.finding(
                checker.SUPERVISOR, checker.INFO, "An earlier report disclosed a pending check process.",
                "Its supervisor retains collection independently of the report channel.", ""))
        return report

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

    @staticmethod
    def _read_frame(stdout, deadline, limit):
        poller = select.poll()
        poller.register(stdout, select.POLLIN)
        frame = bytearray()
        while len(frame) <= limit:
            left = deadline - time.monotonic()
            if left <= 0 or not poller.poll(int(left * 1000) + 1):
                raise TimeoutError
            part = os.read(stdout, min(65536, limit + 1 - len(frame)))
            if not part:
                break
            frame.extend(part)
            if b"\n" in part:
                if len(frame) <= limit and frame.count(b"\n") == 1 and frame.endswith(b"\n"):
                    return frame
                break
        raise ValueError("report framing")

    def _read_report(self, process, deadline):
        stdin = process.stdin.fileno()
        os.set_blocking(stdin, False)
        if os.write(stdin, b"check\n") != len(b"check\n"):
            raise OSError("incomplete supervisor request")
        frame = self._read_frame(process.stdout.fileno(), deadline, REPORT_LIMIT)
        return _validate(json.loads(frame))

    def _serve(self):
        due = self.clock()
        process = None
        try:
            while True:
                with self.condition:
                    while not self.stopped and not self.requested and self.clock() < due:
                        # Condition uses a suspend-excluding clock. Recheck BOOTTIME after resume.
                        self.condition.wait(max(0, min(1, due - self.clock())))
                    if self.stopped:
                        return
                    self.running = True
                    self.requested = False
                    if self.clock() >= due:
                        due = self.clock() + INTERVAL
                try:
                    if process is None:
                        process = self._spawn()
                        ready = self._read_frame(process.stdout.fileno(),
                                                 time.monotonic() + READY_TIMEOUT, len(READY))
                        if ready != READY:
                            raise ValueError("supervisor readiness")
                    deadline = time.monotonic() + self.timeout
                    report = self._read_report(process, deadline)
                    if time.monotonic() > deadline:
                        raise TimeoutError
                except (OSError, ValueError, RecursionError):
                    # Close this channel and leave the old process responsible for its children.
                    self._collect(process)
                    process = None
                    report = self._unavailable()
                self._publish(report)
        finally:
            self._collect(process)
