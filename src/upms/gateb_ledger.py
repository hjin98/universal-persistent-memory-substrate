"""Atomic Gate B stores. All mutation is serialized by the instance's lease."""

from contextlib import contextmanager
from dataclasses import dataclass, replace
import json
import os
from pathlib import Path
import re
import secrets
import stat

from . import gateb_lock as locks
from . import gateb_b0d_lock as successor_lock
from . import gateb_protocol as model

DIGEST = re.compile(r"[0-9a-f]{64}")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}")
READ_FILE = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
_TEMP_PREFIX = ".upms-b1-"
_PROJECTION_TEMPORARIES = {
    "custody": re.compile(r"\.upms-b1-(?:authority|journal)-[0-9a-f]{24}\.tmp"),
    "stage": re.compile(r"\.upms-b1-marker-[0-9a-f]{24}\.tmp"),
}


def is_projection_temporary(role, name):
    """B-2 may omit this exact publisher name at its declared persistent root."""
    grammar = _PROJECTION_TEMPORARIES.get(role)
    return grammar is not None and grammar.fullmatch(name) is not None


def require(condition, reason):
    if not condition:
        raise model.Refused(reason)


def check_supervisor_lifecycle(acquisition):
    acquisition.check()
    require(acquisition.actor == "S" and acquisition.mode == "shared" and (
            (acquisition.protocol == locks.PROTOCOL
             and acquisition.target == acquisition.root / "run/upms-luks/lifecycle.lock")
            or (acquisition.protocol == successor_lock.PROTOCOL and acquisition.scope == "lifecycle"
                and acquisition.target == acquisition.root / "run/upms-luks/b0d/lifecycle")),
            "supervisor_lifecycle_lock_required")


def _record_value(record):
    return json.loads(model.encode_record(record))


def _decode_row(value):
    return model.decode_record(model._record_bytes(value))


@dataclass(frozen=True)
class Chains:
    ledger: model.Ledger
    policy: model.Ledger

    @property
    def tails(self):
        return self.ledger.tail, self.policy.tail

    def encode(self):
        return model._record_bytes({
            "ledger": [_record_value(row) for row in self.ledger.records],
            "ledger_expected_tail": self.ledger.tail,
            "policy": [_record_value(row) for row in self.policy.records],
            "policy_expected_tail": self.policy.tail,
        })

    @classmethod
    def decode(cls, raw):
        try:
            document = json.loads(raw)
            require(type(document) is dict and document.keys() ==
                    {"ledger", "ledger_expected_tail", "policy", "policy_expected_tail"},
                    "invalid_ledger_document")
            require(model._record_bytes(document) == raw, "invalid_ledger_document")
        except (TypeError, UnicodeError, json.JSONDecodeError) as error:
            raise model.Refused("invalid_ledger_document") from error
        return cls(_chain(document, "ledger", "ledger_missing_or_chain_broken"),
                   _chain(document, "policy", "policy_history_missing"))


def _chain(document, name, reason):
    try:
        values, tail = document[name], document[name + "_expected_tail"]
        require(type(values) is list and type(tail) is str and DIGEST.fullmatch(tail), reason)
        chain = model.Ledger(tuple(_decode_row(row) for row in values), tail)
        require(model._valid_chain(chain), reason)
        if name == "policy":
            incidents = set()
            for row in chain.records:
                _check_policy(row)
                require(row.data[0] not in incidents, reason)
                incidents.add(row.data[0])
        return chain
    except (TypeError, ValueError, UnicodeError) as error:
        raise model.Refused(reason) from error


def _check_policy(record):
    data = record.data
    require(record.kind == "policy_taint_observed" and record.attempt == 0
            and len(data) in (3, 4), "invalid_policy_witness")
    incident, affected, proof = data[:3]
    require(type(incident) is str and IDENTIFIER.fullmatch(incident)
            and type(proof) is str and DIGEST.fullmatch(proof)
            and (len(data) == 3 or data[3] == model.Actor.SUPERVISOR.value)
            and type(affected) is tuple and affected
            and all(type(pair) is tuple and len(pair) == 2
                    and pair[0] in model.PROFILE_SCRATCH and type(pair[1]) is int and pair[1] > 0
                    for pair in affected)
            and len(set(affected)) == len(affected), "invalid_policy_witness")


def _identity(info):
    return info.st_dev, info.st_ino


def _version(info):
    return _identity(info), info.st_size, info.st_ctime_ns, info.st_mtime_ns


@dataclass(frozen=True)
class Document:
    """One file relative to an existing, independently verified directory pin."""

    parent: int
    name: str
    owners: tuple[int, ...]
    publisher: str
    check: object

    def __post_init__(self):
        require(self.name not in ("", ".", "..") and "/" not in self.name, "invalid_document_name")
        require(stat.S_ISDIR(os.fstat(self.parent).st_mode), "document_parent_not_directory")

    @contextmanager
    def opened(self):
        self.check()
        fd = os.open(self.name, READ_FILE, dir_fd=self.parent)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            require(stat.S_ISREG(info.st_mode) and info.st_uid in self.owners
                    and info.st_nlink == 1 and not info.st_mode & 0o022,
                    "untrusted_" + self.publisher)
            yield stream
            visible = os.stat(self.name, dir_fd=self.parent, follow_symlinks=False)
            require(_version(info) == _version(os.fstat(fd)) == _version(visible),
                    "unstable_" + self.publisher)
            self.check()

    def read(self):
        try:
            with self.opened() as stream:
                return stream.read()
        except FileNotFoundError:
            self.check()
            try:
                os.stat(self.name, dir_fd=self.parent, follow_symlinks=False)
            except FileNotFoundError:
                return None
            raise model.Refused("unstable_" + self.publisher) from None

    def confirm_durable(self, expected):
        """A visible rename from a killed writer may still need its parent sync."""
        if expected is None:
            require(self.read() is None, "stale_" + self.publisher)
        else:
            with self.opened() as stream:
                require(stream.read() == expected, "stale_" + self.publisher)
                os.fsync(stream.fileno())
        os.fsync(self.parent)
        require(self.read() == expected, "stale_" + self.publisher)

    def publish(self, old, new, point):
        require(self.read() == old, "stale_" + self.publisher)

        def cut(label):
            point(f"{self.publisher}-{label}")

        if new is None:
            require(old is not None, "missing_" + self.publisher)
            cut("before-unlink")
            self.check()
            os.unlink(self.name, dir_fd=self.parent)
            cut("after-unlink")
        else:
            temp = f"{_TEMP_PREFIX}{self.publisher}-{secrets.token_hex(12)}.tmp"
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC,
                         0o600, dir_fd=self.parent)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(new)
                    stream.flush()
                    cut("before-file-sync")
                    os.fsync(stream.fileno())
                    cut("after-file-sync")
                self.check()
                os.replace(temp, self.name, src_dir_fd=self.parent, dst_dir_fd=self.parent)
            finally:
                try:
                    os.unlink(temp, dir_fd=self.parent)
                except FileNotFoundError:
                    pass
            cut("after-rename")
        os.fsync(self.parent)
        cut("after-parent-sync")
        require(self.read() == new, "readback_" + self.publisher + "_differs")


class LedgerStore:
    def __init__(self, path, acquisition):
        self.path = Path(path)
        self.acquisition = acquisition
        self.owners = 0, os.geteuid()
        require(self.path.is_absolute() and self.path.is_relative_to(acquisition.root)
                and self.path != acquisition.root and ".." not in self.path.parts,
                "invalid_external_ledger_locator")

    @contextmanager
    def _document(self):
        lock = self.acquisition
        check_supervisor_lifecycle(lock)
        with locks.trusted_directory(lock.root, self.path.parent, self.owners) as parent:
            def check():
                lock.check()
                with locks.trusted_directory(lock.root, self.path.parent, self.owners) as current:
                    require(_identity(os.fstat(parent)) == _identity(os.fstat(current)),
                            "ledger_parent_changed")

            yield Document(parent, self.path.name, self.owners, "ledger", check)

    def read(self):
        with self._document() as document:
            raw = document.read()
            require(raw is not None, "ledger_missing_or_chain_broken")
            return Chains.decode(raw)

    def confirm_durable(self, current):
        self._require_off_scratch()
        with self._document() as document:
            document.confirm_durable(current.encode())

    def _require_off_scratch(self):
        from .gateb_entry import scratch_refusal

        reason = scratch_refusal(self.path)
        require(reason is None, reason)

    @contextmanager
    def serialize(self):
        # The owner-configured per-instance locator is shared by every
        # supervisor invocation and every attempt. O reads under lifecycle EX.
        self._require_off_scratch()
        with self._document() as document:
            require(document.read() is not None, "ledger_missing_or_chain_broken")
            if self.acquisition.protocol == successor_lock.PROTOCOL:
                context = successor_lock.acquire(self.acquisition.fixture, scope=".lease", actor="S",
                                                 mode="exclusive", target=successor_lock.endpoint_key(self.path))
            else:
                context = locks.acquire(self.acquisition.root, self.path, scope=".lease",
                                        actor="S", mode="exclusive")
            with context as lease:
                yield lease

    def compare_and_append(self, expected, record, lease, *, policy=False, point=lambda _: None):
        require(lease.root == self.acquisition.root and lease.actor == "S" and lease.mode == "exclusive"
                and successor_lock.endpoint_matches(self.acquisition, lease, self.path, ".lease"),
                "ledger_writer_lease_required")
        self._require_off_scratch()
        with self._document() as document:
            old = document.read()
            require(old is not None, "ledger_missing_or_chain_broken")
            current = Chains.decode(old)
            require(current.tails == expected, "ledger_expected_tails_changed")
            chain = current.policy if policy else current.ledger
            require(record.previous == chain.tail and model.decode_record(model.encode_record(record)) == record,
                    "ledger_append_predecessor_or_record_invalid")
            require(policy == (record.kind == "policy_taint_observed"), "ledger_append_wrong_chain")
            appended = model.Ledger((*chain.records, record), record.digest)
            new = Chains(current.ledger, appended) if policy else Chains(appended, current.policy)
            encoded = new.encode()
            require(Chains.decode(encoded) == new, "invalid_ledger_append")
            def check():
                document.check()
                lease.check()

            self._require_off_scratch()
            replace(document, check=check).publish(old, encoded, point)
            lease.check()
            return new


@dataclass(frozen=True)
class Projection:
    authority: str | None
    phase_intent: model.Record | None
    retained_intent: int | None
    journal: str | None
    stage_marker: int | None


def _authority(projection):
    return model._record_bytes({
        "authority": projection.authority,
        "phase_intent": None if projection.phase_intent is None else _record_value(projection.phase_intent),
        "retained_intent": projection.retained_intent,
    })


def _digest_or_none(value):
    return value is None or type(value) is str and DIGEST.fullmatch(value)


def _ordinal_or_none(value):
    return value is None or type(value) is int and value > 0


def _valid_intent(row):
    if row.attempt <= 0 or not DIGEST.fullmatch(row.previous):
        return False
    if row.kind == model.Phase.STARTED:
        return len(row.data) == 1 and _digest_or_none(row.data[0]) and row.data[0] is not None
    if row.kind != model.Phase.SELECTED or len(row.data) != 4:
        return False
    check, role, phase, proof = row.data
    return ((check, role) in ((model.Check.ABANDON, "live"), (model.Check.FORWARD, "live"),
                              (model.Check.CORRECTED, "stage"))
            and type(phase) is str and DIGEST.fullmatch(phase) and type(proof) is str and bool(proof))


def _decode_document(raw, reason):
    try:
        parsed = json.loads(raw)
        require(model._record_bytes(parsed) == raw, reason)
        return parsed
    except (UnicodeError, TypeError, json.JSONDecodeError) as error:
        raise model.Refused(reason) from error


class Projections:
    def __init__(self, authority, journal, marker):
        self.authority = authority
        self.journal = journal
        self.marker = marker

    def read(self):
        authority, intent, retained = None, None, None
        raw = self.authority.read()
        if raw is not None:
            doc = _decode_document(raw, "invalid_authority_projection")
            require(type(doc) is dict and doc.keys() == {"authority", "phase_intent", "retained_intent"}
                    and _digest_or_none(doc["authority"]) and _ordinal_or_none(doc["retained_intent"]),
                    "invalid_authority_projection")
            authority, retained = doc["authority"], doc["retained_intent"]
            if doc["phase_intent"] is not None:
                try:
                    intent = _decode_row(doc["phase_intent"])
                    require(_valid_intent(intent), "invalid_phase_intent")
                except (ValueError, TypeError, IndexError) as error:
                    raise model.Refused("invalid_phase_intent") from error
        raw_journal = self.journal.read()
        journal = None if raw_journal is None else _decode_document(raw_journal, "invalid_journal_projection")
        raw_marker = self.marker.read()
        marker = None if raw_marker is None else _decode_document(raw_marker, "invalid_stage_marker")
        require(_digest_or_none(journal) and (raw_journal is None or journal is not None),
                "invalid_journal_projection")
        require(_ordinal_or_none(marker) and (raw_marker is None or marker is not None),
                "invalid_stage_marker")
        return Projection(authority, intent, retained, journal, marker)

    def confirm_intent(self, projection):
        require(projection.phase_intent is not None, "phase_intent_missing_after_append")
        self.authority.confirm_durable(_authority(projection))

    def confirm(self, projection):
        require(self.read() == projection, "stale_projection")
        self.authority.confirm_durable(self.authority.read())
        self.journal.confirm_durable(None if projection.journal is None
                                     else model._record_bytes(projection.journal))
        self.marker.confirm_durable(None if projection.stage_marker is None
                                    else model._record_bytes(projection.stage_marker))

    def publish(self, previous, next_, point):
        changed = []
        if _authority(previous) != _authority(next_):
            changed.append((self.authority, _authority(next_)))
        if previous.journal != next_.journal:
            changed.append((self.journal, None if next_.journal is None else model._record_bytes(next_.journal)))
        if previous.stage_marker != next_.stage_marker:
            changed.append((self.marker, None if next_.stage_marker is None
                            else model._record_bytes(next_.stage_marker)))
        require(len(changed) == 1, "expected_one_projection_effect")
        document, raw = changed[0]
        require(self.read() == previous, "stale_projection")
        document.publish(document.read(), raw, point)
        require(self.read() == next_, "projection_readback_differs")
