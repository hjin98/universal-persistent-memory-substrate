"""Resource admission and owner status (D4 §§16 and 20)."""
from __future__ import annotations

from collections import deque
from contextlib import contextmanager
import threading
import time

from . import archive, crypto
from .errors import UpmsError


DISK_INTERVAL = 1
DISK_MAX_AGE = 3 * DISK_INTERVAL
WORKER_END_WINDOW = 300
LIVE_EVENT_LIMIT = 100_000
LIVE_RECORD_LIMIT = 1_000_000
PROTECTED_BYTE_LIMIT = 10 << 30
PILOT_WARNING = ("This store is beyond its pilot limit. Searches may be slower or incomplete, "
                 "and a restore may take longer. Have UPMS tested for this size before it grows further.")

# These canonical columns carry protected content. Event/checkpoint payloads
# are out of line and already have a logical size on their event row.
PROTECTED_COLUMNS = ("context_frame", "declaration", "rendering", "coordination",
                     "key_registry_entry", "control", "result_record", "plan")


def live_inventory(conn, tenant):
    """Logical payload bytes still in the canonical store, and live event revisions."""
    live, event_bytes = conn.execute(
        "SELECT count(*) FILTER (WHERE rt.logical_or_revision_id IS NULL"
        " AND lt.logical_or_revision_id IS NULL), coalesce(sum(e.payload_bytes), 0)"
        " FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
        " LEFT JOIN canonical.tombstone rt ON rt.tenant_id = e.tenant_id AND rt.logical_or_revision_id = e.revision_id"
        " LEFT JOIN canonical.tombstone lt ON lt.tenant_id = e.tenant_id AND lt.logical_or_revision_id = r.logical_id"
        " WHERE e.tenant_id = %s", (tenant,)).fetchone()
    # Format version, nonce and GCM tag are framing. octet_length need not
    # fetch the TOAST value into Python or open protected content.
    overhead = len(crypto.FORMAT) + crypto.NONCE_BYTES + 16
    columns = " UNION ALL ".join(
        f"SELECT coalesce(sum(octet_length(sealed) - %s), 0) AS bytes FROM canonical.{table} WHERE tenant_id = %s"
        for table in PROTECTED_COLUMNS)
    column_bytes, = conn.execute(f"SELECT sum(bytes) FROM ({columns}) AS sizes",
                                 (overhead, tenant) * len(PROTECTED_COLUMNS)).fetchone()
    records, = conn.execute(
        "SELECT count(*) FROM canonical.record r WHERE r.tenant_id = %s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id"
        " AND t.logical_or_revision_id IN (r.logical_id, r.revision_id))", (tenant,)).fetchone()
    protected = int(event_bytes + column_bytes)
    result = {"live_event_revisions": {"count": live, "limit": LIVE_EVENT_LIMIT},
              "live_canonical_records": {"count": records, "limit": LIVE_RECORD_LIMIT},
              "protected_payload_bytes": {"bytes": protected, "limit": PROTECTED_BYTE_LIMIT}}
    if live > LIVE_EVENT_LIMIT or records > LIVE_RECORD_LIMIT or protected > PROTECTED_BYTE_LIMIT:
        result["warning"] = PILOT_WARNING
    return result



class Disk:
    """Cache allocation usage and charge known admissions between samples."""

    def __init__(self, data_dir, allocation_bytes, *, clock=time.monotonic):
        self.admission = archive.Admission(data_dir, allocation_bytes)
        self.lock = threading.Lock()
        self.clock = clock
        self.sample = None
        self.walk_seconds = None
        self.in_flight = self.completed = 0
        self.volume_in_flight = 0

    def refresh(self):
        started = self.clock()
        with self.lock:
            completed = self.completed
        # Writes still active at the start of the walk may fall behind its
        # cursor. Only retire charges that were complete before that point.
        try:
            size = archive.tree_size(self.admission.data_dir)
        except OSError:
            size = None
        finished = self.clock()
        with self.lock:
            self.sample = None if size is None else (finished, size, completed)
            self.walk_seconds = round(finished - started, 3)

    @contextmanager
    def monitoring(self):
        """Sample for a standalone snapshot writer without the daemon monitor."""
        stop = threading.Event()

        def refresh_until_done():
            while not stop.wait(DISK_INTERVAL):
                self.refresh()

        self.refresh()
        thread = threading.Thread(target=refresh_until_done, daemon=True)
        thread.start()
        try:
            yield
        finally:
            stop.set()

    def require_startup(self):
        with self.lock:
            try:
                size = self._measured_size()
                free = self.admission.free_bytes()
            except OSError:
                raise UpmsError("disk_reserve", reason="measurement_unavailable") from None
            allocation = self.admission.allocation_bytes
            if free < max(0, allocation - size) + archive.reserve_for(allocation):
                raise UpmsError("disk_reserve", reason="startup_margin")

    def _measured_size(self):
        if self.sample is None or self.clock() - self.sample[0] > DISK_MAX_AGE:
            raise OSError("allocation measurement unavailable")
        _, size, completed = self.sample
        return size + self.in_flight + self.completed - completed

    def status(self):
        with self.lock:
            return {**self._status(), "walk_seconds": self.walk_seconds}

    def _status(self):
        try:
            size = self._measured_size()
            allocation = self.admission.allocation_bytes
            headroom = min(self.admission.volume_headroom() - self.volume_in_flight,
                           allocation - size - archive.reserve_for(allocation))
        except OSError:
            return {"state": "disk_reserve", "headroom_bytes": None, "reason": "measurement_unavailable"}
        return {"state": "disk_reserve" if headroom <= 0 else "available", "headroom_bytes": headroom}

    def require(self, need=1):
        with self.lock:
            self._require(need)

    def _require(self, need):
        status = self._status()
        room = status["headroom_bytes"]
        if room is None or room < need:
            fields = {"reason": status["reason"]} if "reason" in status else {}
            raise UpmsError("disk_reserve", **fields)

    @contextmanager
    def staging(self, need, *, inside=True):
        written = need

        def account(actual):
            nonlocal written
            written = actual

        with self.lock:
            self._require(need)
            self.volume_in_flight += need
            if inside:
                self.in_flight += need
        try:
            yield account
        finally:
            with self.lock:
                self.volume_in_flight -= need
                if inside:
                    self.in_flight -= need
                    self.completed += written


class Processing:
    """The daemon admits one ordinary index job and one oldest-first sweep.

    Captures run inline and do not wait on either worker. The ordinary lane
    defers at dispatch while capture is active. Purge's scope gate precedes
    both lanes in IndexJobs.begin.
    """

    WINDOW_SECONDS = 600
    SWEEP_SHARE = 0.20
    PROCESSING_WINDOW_SECONDS = 30 * 24 * 60 * 60
    RETRY_SECONDS = 0.5
    SILENT_SECONDS = 60     # work that waits this long without a worker asking for any is reported
    RESERVED_WAIT = 30          # other work without a pause holds up reserved work no longer than this
    CLAIM_SECONDS = 5           # reserved work that has not asked again for this long no longer waits
    WORKER_ENDS = ("lease_deadline", "lease_drop_unconfirmed", "revocation_thread_stopped", "revoked_lease_held")
    PHASES = ("sweep", "ordinary", "idle", "purge_refused", "lock_wait", "deferred")

    def __init__(self, *, clock=time.monotonic):
        self.clock = clock
        self.started = self.asked_at = clock()
        self.active = {lane: ("idle", self.started) for lane in ("ordinary", "sweep")}
        self.history = {lane: deque() for lane in self.active}
        self.scopes = dict.fromkeys(self.active)
        self.phases = dict.fromkeys(self.active, "idle")
        self.purging = set()
        self.timed = set()
        self.lock = threading.Lock()
        self.captures = 0
        self.claim = None           # since when reserved work waits, and when it last asked
        self.lanes = set()
        self.worker_ends = {lane: {} for lane in self.active}   # by the ID of the exit: its time and reason
        self.reported = {lane: set() for lane in self.active}   # the times that the reports of ends cover: from, to
        self.seen, self.seen_at = {}, self.started  # when each cause without a record was first seen; the last reading
        self.last_poll = dict.fromkeys(self.active)
        self.ordinary_finished = None
        self.age_seconds = 0.0
        self.index_seconds = 0.0

    @contextmanager
    def capture(self):
        with self.lock:
            self.captures += 1
        try:
            yield
        finally:
            with self.lock:
                self.captures -= 1
                if not self.captures and self.phases["ordinary"] == "deferred":
                    self._transition("ordinary", "idle")

    def enter(self, lane, *, phase=None, reserve=False):
        """``reserve`` gives this work the next free turn once it has waited for ``RESERVED_WAIT``, beside
        the captures and before other jobs (§16; F-B14-04)."""
        with self.lock:
            now = self.clock()
            if self.claim is not None and now - self.claim[1] > self.CLAIM_SECONDS:
                self.claim = None
            if reserve:
                self.claim = self.claim[0] if self.claim else now, now
            due = self.claim is not None and now - self.claim[0] >= self.RESERVED_WAIT
            if lane == "ordinary" and self.captures:
                if not (reserve and due):
                    if lane not in self.lanes:
                        self._transition(lane, "deferred")
                    raise UpmsError("processing_deferred", reason="capture_priority")
            if lane in self.lanes:
                raise UpmsError("processing_deferred", reason="worker_saturated")
            if lane == "ordinary" and due and not reserve:
                raise UpmsError("processing_deferred", reason="worker_saturated")
            if reserve:
                self.claim = None
            self.lanes.add(lane)
            if phase is not None:
                self.timed.add(lane)
            self._transition(lane, phase or lane)

    def leave(self, lane, elapsed, *, next_phase="idle"):
        with self.lock:
            if lane not in self.timed:
                self.index_seconds += elapsed
                if lane == "sweep":
                    self.age_seconds += elapsed
            elif lane == "ordinary":
                self.ordinary_finished = self.clock()
            self._transition(lane, next_phase)
            self.timed.discard(lane)
            self.lanes.remove(lane)

    def transition(self, lane, phase):
        with self.lock:
            if lane in self.lanes:
                self._transition(lane, phase)

    def assignment(self, lane, scope):
        with self.lock:
            if lane not in self.lanes:
                self.scopes[lane] = scope
                self._transition(lane, "idle")

    def asked(self, lane=None, ends=(), since=0, until=0):
        """Record aggregate activity and, on a lane's poll, its contact. A report has all the ``ends`` (time, reason,
        ID) of the lane's workers from ``since`` to ``until``. A new worker may know nothing of its predecessor, and
        repeats what it told. A report over no time proves nothing, and its ends come again with the next."""
        with self.lock:
            self.asked_at = self.clock()
            if lane is None:
                return
            self.last_poll[lane] = self.asked_at
            oldest = self.asked_at - WORKER_END_WINDOW
            if until > since:
                self.worker_ends[lane].update({identity: (at, reason) for at, reason, identity in ends})
                self.reported[lane].add((since, until))
            self.worker_ends[lane] = {identity: end for identity, end in self.worker_ends[lane].items() if end[0] > oldest}
            self.reported[lane] = {told for told in self.reported[lane] if told[1] > oldest}

    def due_work(self, work, now, cut):
        """The status lines of each lane's jobs (``IndexJobs.outstanding``) at one cut: ``now`` by the database and
        ``cut`` here. A number that need not be the whole time is marked ``at_least``, and is ``null`` if nothing is known."""
        at, last_poll, _ = cut
        running, jobs = at - self.started, [job for lane in work["lanes"].values() for job in lane]
        with self.lock:
            seen = {mark: min(at, self.seen.get(mark, at)) for job in jobs for _, marks in job["causes"] for mark in marks}
            if at >= self.seen_at:      # a slow reading of an earlier time can hold what is gone by now
                self.seen, self.seen_at = seen, at

        def tell(told, name, seconds, exact, least=1):
            told[name + "_seconds"] = int(seconds) if exact or seconds >= least else None
            if not exact and seconds >= least:
                told[name + "_at_least"] = True

        def ages(job, *causes):         # nothing says whether an earlier upmsd had the model of A
            recorded = [(now - due).total_seconds() for due, _ in causes if due is not None]
            return [(at - seen[mark], False) for _, marks in causes for mark in marks] + [
                (running, False) if job.get("tier") == "A" and age > running else (age, age >= 0) for age in recorded]

        def oldest(ages):
            return max((seconds for seconds, _ in ages), default=0), bool(ages) and all(exact for _, exact in ages)

        for job in jobs:
            job["age"] = oldest(ages(job, *job["causes"]))
        ended = (now - work["ended"]).total_seconds()
        # The sweep has work while a job has text. A lost part of A takes the text to the other lane for a while.
        texts = [(min(age, ended) if job.get("tier") == "A" else age, exact) for job in jobs
                 if job["oldest"] is not None for age, exact in ages(job, job["causes"][0])]
        # The ordinary lane has work while there are two jobs, or one without text; a cause that is text was in the other
        # lane. Two jobs of one scope and tier can have been one until work last ended.
        (*_, second, first), (text, proven) = sorted([0, 0, *(oldest(ages(job, *job["causes"][job["oldest"] is None:]))[0]
                                                              for job in jobs)]), oldest(texts)
        tiers = {(job["scope"], job.get("tier")): job["age"][0] for job in sorted(jobs, key=lambda job: job["age"])}
        since = max(min(ended, first if not texts or proven and text <= second else second), *sorted([0, 0, *tiers.values()])[-2:-1])
        busy = {"sweep": (text, proven), "ordinary": (since, all(job["age"][1] for job in jobs))}
        lines = {}
        for lane, jobs in work["lanes"].items():
            told = lines.setdefault(lane, {})
            tell(told, "oldest_due", *oldest([job["age"] for job in jobs]))
            if any(age > self.PROCESSING_WINDOW_SECONDS for job in jobs
                   if (due := job.get("overdue_since")) is not None
                   for age, _ in ages(job, (due, ()))):
                told["overdue"] = True
            if paused := sum(job["paused"] for job in jobs):
                told["paused_jobs"] = paused
            if last_poll[lane] is not None:
                silent, known = at - last_poll[lane], True
            elif work["first"]:             # nobody ever asked: since the lane last had no work
                silent, known = busy[lane][0], busy[lane][1] and busy[lane][0] < ended
            else:                           # an earlier upmsd may have been asked until just before the start
                silent, known = running, False
            if silent >= self.SILENT_SECONDS or not known:
                tell(told, "last_asked", silent, known, self.SILENT_SECONDS)
        return {"due_work": lines, "observed_seconds": int(running)}

    def sweep_can_yield(self):
        """Use the measured sweep share when both lanes could work on the oldest job."""
        with self.lock:
            now = self.clock()
            poll = self.last_poll["ordinary"]
            if self.captures or poll is None:
                return False
            contact = max(poll, self.ordinary_finished if self.ordinary_finished is not None else poll)
            if "ordinary" not in self.timed and now - contact > self.CLAIM_SECONDS:
                return False
        elapsed = (now - self.started) % self.WINDOW_SECONDS
        window = self.window(start=now - elapsed, end=now)
        remaining = self.WINDOW_SECONDS - elapsed
        target = self.SWEEP_SHARE * (len(self.history) * self.WINDOW_SECONDS - window["purge_refused"])
        needed = target - window["sweep"]
        # Leave time to earn the window's remaining share after one ordinary key lease.
        if needed > 0 and remaining < needed + crypto.KEY_CACHE_SECONDS:
            return False
        share = window["sweep_share"]
        return share is None or share > self.SWEEP_SHARE

    def purge_scopes(self, scopes):
        with self.lock:
            self.purging = set(scopes)
            for lane, phase in self.phases.items():
                self._transition(lane, phase)

    def refused(self, lane, phase):
        with self.lock:
            if lane not in self.lanes:
                self._transition(lane, phase)

    def _transition(self, lane, phase, *, at=None):
        now = self.clock() if at is None else at
        self.phases[lane] = phase
        if self.scopes[lane] in self.purging:
            phase = "purge_refused"
        previous, start = self.active[lane]
        if phase != previous:
            if previous == lane and lane in self.timed:
                self.index_seconds += now - start
                if lane == "sweep":
                    self.age_seconds += now - start
            history = self.history[lane]
            if now > start:
                history.append((previous, start, now))
            self.active[lane] = phase, now
            cutoff = now - 2 * self.WINDOW_SECONDS
            while history and history[0][2] <= cutoff:
                history.popleft()

    def window(self, *, end=None, start=None):
        """A rolling ten-minute record, including open intervals on both lanes."""
        with self.lock:
            now = self.clock()
            end = now if end is None else end
            if not max(self.started, now - self.WINDOW_SECONDS) <= end <= now:
                raise ValueError("end outside retained processing history")
            start = max(self.started, end - self.WINDOW_SECONDS) if start is None else start
            lanes = {}
            for lane, history in self.history.items():
                seconds = dict.fromkeys(self.PHASES, 0.0)
                phase, since = self.active[lane]
                for category, left, right in (*history, (phase, since, now)):
                    seconds[category] += max(0.0, min(end, right) - max(start, left))
                lanes[lane] = seconds
            totals = {phase: sum(v[phase] for v in lanes.values()) for phase in self.PHASES}
            capacity = sum(totals.values()) - totals["purge_refused"]
            return {"start": start, "end": end, "lanes": lanes, **totals,
                    "sweep_share": totals["sweep"] / capacity if capacity else None}

    def cut(self):
        """What this process knows at one moment: the time, each lane's last request until then, and the status lines."""
        with self.lock:
            now, ends = self.clock(), {}
            oldest = now - WORKER_END_WINDOW
            for lane, events in self.worker_ends.items():
                recent = sorted(end for end in events.values() if end[0] > oldest)
                covered, counted = 0, oldest
                for start, end in sorted(self.reported[lane]):      # reports can overlap
                    covered += max(0, end - max(start, counted))
                    counted = max(counted, end)
                ends[lane] = {"count": len(recent) if covered else None, "last": recent[-1][1] if recent else None}
                if covered < WORKER_END_WINDOW:
                    ends[lane]["covered_seconds"] = int(covered)
            silent = 0 if self.lanes else now - self.asked_at       # 0 while that is no sign of a missing worker
            return now, dict(self.last_poll), {
                "capture_in_flight": self.captures, "index_in_flight": len(self.lanes),
                "index_worker_seconds": round(self.index_seconds, 3), "sweep_worker_seconds": round(self.age_seconds, 3),
                "waiting_without_worker_seconds": int(silent) if silent >= self.SILENT_SECONDS else 0,
                "worker_ends": ends}
