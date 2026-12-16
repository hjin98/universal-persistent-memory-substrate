"""Gate B durable decisions. The model has no filesystem or process I/O.

An adapter reads a State under the supervisor leases and owner lifecycle lock,
checks the required external proofs, and persists one returned Step at a time.
It must re-read and revalidate at every durability boundary. Phase digests in
the projections stand for the complete, exactly matching records.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
from enum import Enum
from functools import cached_property, lru_cache
from hashlib import sha256
import json


class RestoreRule(str, Enum):
    VIA_TOOL = "restore_via_tool"
    UNTRACKED = "untracked"


class Outcome(str, Enum):
    PROCEED = "proceed"
    CONTINUE = "continue"
    HOLD = "hold"


class Action(str, Enum):
    AUTHORIZE = "authorize_first_enrollment"
    ENROLL = "first_enrollment"
    PREPARE = "prepared"
    RESCIND = "rescind_prepared"
    INVENTORY = "register_copy_obligation"
    IMAGE = "verify_image"
    START = "migration_started"
    WRITE = "first_migration_write"
    RETAIN_ORIGINAL = "fence_retained_original"
    ABANDON = "select_no_write_original"
    FORWARD = "select_forward_original"
    CORRECTED = "select_corrected_stage"
    REMOVE_PATHS = "verify_scratch_path_removal"
    REQUEST = "request_retirement"
    CLOSE = "begin_owner_close"
    ADOPT = "acknowledge_and_adopt_successor"
    DISPOSE = "owner_disposes_unavailable_scratch"
    RETIRE_IMAGE = "verify_image_disposition"
    SEAL = "terminal_seal"
    ACCOUNT = "verify_terminal_accounting"
    RELEASE = "positive_release"
    DEENROLL = "de_enrollment"


class Check(str, Enum):
    FIRST = "owner_authorization_and_known_absence"
    PREPARE = "stopped_source_locks_and_capacity"
    IMAGE = "exact_verified_image_and_cut"
    WRITE = "rechecked_cut_and_writable_target"
    ABANDON = "proved_no_write_and_original_admissible"
    FORWARD = "proved_forward_success"
    CORRECTED = "proved_synced_exchange_guard_and_credentials"
    REMOVE = "children_reaped_paths_removed_parents_synced"
    OWNER_CLOSE = "owner_lock_and_exact_mapping"
    CLOSE_RESULT = "same_boot_request_bound_closure_attribution"
    DISPOSE = "owner_resolution_of_key_and_every_copy"
    IMAGE_GONE = "recovery_revoked_and_image_paths_removed"
    ACCOUNT = "matching_mirror_or_read_only_projection_and_credentials"
    RELEASE = "selected_allocation_proof_and_release_recheck"
    TERMINAL = "owner_verified_terminal_disposition"


class Phase(str, Enum):
    PREPARED = "prepared"
    STARTED = "migration_started"
    SELECTED = "selected"
    SEALED = "sealed"
    RELEASED = "released"
    DEENROLLED = "de_enrolled"


ROLES = ("live", "stage", "custody", "scratch")
AID_SCHEMA = "aid-1"
ZERO = "0" * 64


@dataclass(frozen=True)
class Binding:
    role: str
    protection: str
    filesystem: str
    inode: int
    object_id: str
    nonce: str
    system_identifier: str = ""


@dataclass(frozen=True)
class Directory:
    role: str
    object_id: str
    inode: int
    filesystem: str
    protection: str
    system_identifier: str = ""
    temporary: str = ""
    temporary_synced: bool = False
    final: str = ""
    file_synced: bool = False
    directory_synced: bool = False


@dataclass(frozen=True)
class Container:
    authority: str | None = None
    journal: str | None = None
    stage_marker: int | None = None
    retained_intent: int | None = None
    directories: tuple[Directory, ...] = ()


@dataclass(frozen=True)
class Enrollment:
    instance: str
    identity: str
    ledger_path: str
    authorization: str
    status: str


@dataclass(frozen=True)
class Generation:
    number: int
    retired_by: str = ""
    close_request: str = ""
    tainted: bool = False


@dataclass(frozen=True)
class Request:
    identity: str
    enrollment: str
    attempt: int
    role: str
    generation: int
    removal_digest: str


@dataclass(frozen=True)
class Completion:
    request: Request
    boot: int


@dataclass(frozen=True)
class Record:
    kind: str
    attempt: int
    data: tuple
    previous: str
    digest: str


@lru_cache(maxsize=8192)
def _record(kind: str, attempt: int, data: tuple, previous: str) -> Record:
    # Only protocol-owned scalars, tuples and explicitly encoded Bindings
    # enter the digest. No Python object repr or filesystem path resolution.
    def encode(value):
        if isinstance(value, Binding):
            return [AID_SCHEMA, value.role, value.protection, value.filesystem,
                    value.inode, value.object_id, value.nonce, value.system_identifier]
        raise TypeError(type(value).__name__)

    raw = json.dumps((kind, attempt, data, previous), default=encode,
                     ensure_ascii=True, separators=(",", ":"))
    return Record(kind, attempt, data, previous, sha256(raw.encode("ascii")).hexdigest())


@dataclass(frozen=True)
class Ledger:
    # A single atomic document contains the chain and its expected tail.
    # Keep the tail when modelling loss of an individual row.
    records: tuple[Record, ...] = ()
    tail: str = ZERO

    @cached_property
    def _hash(self) -> int:
        return hash((self.records, self.tail))

    def __hash__(self) -> int:
        return self._hash


@dataclass(frozen=True)
class State:
    instance: str
    ledger_path: str
    restore_rule: RestoreRule
    enrollment: Enrollment | None
    ledger: Ledger | None
    container: Container
    generations: tuple[Generation, ...]
    current: int | None
    mapping: int | None
    scratch: Directory | None
    boot: int
    readiness: tuple[int, int] | None
    booting: bool
    request: Request | None = None
    completions: tuple[Completion, ...] = ()
    restore_events: tuple[str, ...] = ()
    restore_serial: int = 0
    opening: tuple[int, int] | None = None
    generation_serial: int = 1
    # A failed sample leaves a fail-closed witness outside the instance
    # until the taint is durable. The real provider must warrant this.
    policy_uncertain: int | None = None
    policy_guard: bool = False

    @cached_property
    def _hash(self) -> int:
        return hash(tuple(getattr(self, item.name) for item in fields(self)))

    def __hash__(self) -> int:
        return self._hash


@dataclass(frozen=True)
class Evidence:
    """Attestations supplied by the adapter after actual external checks."""

    state: State
    attestations: tuple[tuple[Check, str], ...]
    owner_line: Enrollment | None = None
    nonces: tuple[tuple[str, str], ...] = ()
    # Boot and the generation are part of State, so a stale attestation
    # cannot authorize a step against the same names after a restart.


@dataclass(frozen=True)
class Step:
    operation: str
    before: State
    after: State


@dataclass(frozen=True)
class Decision:
    outcome: Outcome
    reason: str
    # Execute only this first step, then reconcile again. This gives a
    # continuation its durable sequence without caching future authority.
    step: Step | None = None


class Refused(ValueError):
    """The requested action or a saved step lacks its current preconditions."""


def initial_state(restore_rule: RestoreRule) -> State:
    """Disposable profile with an independently provisioned empty ledger slot."""
    directories = tuple(Directory(role, f"{role}-object", 100 + index, "instance-fs", "luks2",
                                  f"{role}-pg-system" if role in ("live", "stage") else "")
                        for index, role in enumerate(ROLES[:-1]))
    return State("instance-1", "ledger-1", restore_rule, None, Ledger(),
                 Container(directories=directories), (Generation(0),), 0, 0,
                 _scratch(0), 0, (0, 0), False)


def apply(state: State, step: Step) -> State:
    """Apply an immediate plan to exactly its checked state."""
    if state != step.before:
        raise Refused("stale_step")
    return step.after


def _append(state: State, kind: str, attempt: int = 0, *data) -> State:
    ledger = state.ledger
    assert ledger is not None
    entry = _record(kind, attempt, data, ledger.tail)
    return replace(state, ledger=Ledger((*ledger.records, entry), entry.digest))


@lru_cache(maxsize=8192)
def _valid_chain(ledger: Ledger) -> bool:
    expected = ZERO
    for row in ledger.records:
        if row != _record(row.kind, row.attempt, row.data, expected):
            return False
        expected = row.digest
    return ledger.tail == expected


@dataclass(frozen=True)
class History:
    phases: tuple[Record, ...]
    canceled: Record | None
    attempt: tuple[Record, ...]
    registrations: tuple[Binding, ...]

    @property
    def head(self) -> Record | None:
        return self.phases[-1] if self.phases else None

    def fact(self, kind: str) -> Record | None:
        return next((row for row in reversed(self.attempt) if row.kind == kind), None)


@lru_cache(maxsize=8192)
def _history(ledger: Ledger) -> History:
    phases = []
    registrations = []
    last_canceled = None
    for row in ledger.records:
        if row.kind in Phase._value2member_map_:
            phases.append(row)
        elif row.kind == "rescission":
            if not phases or phases[-1].digest != row.data[0] or phases[-1].kind != Phase.PREPARED:
                raise Refused("invalid_rescission")
            last_canceled = phases.pop()
        elif row.kind == "rescission_clean":
            if last_canceled is None or row.data != (last_canceled.digest,):
                raise Refused("invalid_rescission_cleanup")
            last_canceled = None
        elif row.kind == "registered":
            registrations.append(row.data[0])
    attempt = tuple(row for row in ledger.records
                    if phases and row.attempt == phases[-1].attempt)
    return History(tuple(phases), last_canceled, attempt, tuple(registrations))


def effective_phase(state: State) -> Record | None:
    if state.ledger is None or not _valid_chain(state.ledger):
        raise Refused("unverified_ledger")
    return _history(state.ledger).head


def _hold(reason: str) -> Decision:
    return Decision(Outcome.HOLD, reason)


def _continue(state: State, operation: str, after: State) -> Decision:
    return Decision(Outcome.CONTINUE, operation, Step(operation, state, after))


def _has(state: State, evidence: Evidence | None, check: Check) -> bool:
    return bool(_proof(state, evidence, check))


def _proof(state: State, evidence: Evidence | None, check: Check) -> str:
    if evidence is None or evidence.state != state:
        return ""
    return next((digest for name, digest in evidence.attestations if name == check), "")


def _scratch(number: int) -> Directory:
    return Directory("scratch", f"scratch-object-{number}", 200,
                     f"scratch-fs-{number}", "plain-ephemeral")


def _directory(state: State, role: str) -> Directory | None:
    if role == "scratch":
        return state.scratch
    return next((directory for directory in state.container.directories
                 if directory.role == role), None)


def _put_directory(state: State, directory: Directory) -> State:
    if directory.role == "scratch":
        return replace(state, scratch=directory)
    directories = tuple(directory if old.role == directory.role else old
                        for old in state.container.directories)
    return replace(state, container=replace(state.container, directories=directories))


def _bindings(state: State, evidence: Evidence, history: History) -> tuple[Binding, ...]:
    result = []
    for role in ROLES:
        directory = _directory(state, role)
        if directory is None:
            raise Refused("directory_missing")
        filesystem = directory.filesystem
        previous = next((b for b in history.registrations if b.role == role
                         and b.filesystem == filesystem), None)
        if previous:
            result.append(previous)
            continue
        nonce = next((value for name, value in evidence.nonces if name == role), "")
        if not nonce or any(binding.nonce == nonce for binding in (*history.registrations, *result)):
            raise Refused("fresh_registration_nonce_required")
        result.append(Binding(role, directory.protection, filesystem,
                              directory.inode, directory.object_id, nonce, directory.system_identifier))
    return tuple(result)


def _same_object(directory: Directory | None, binding: Binding) -> bool:
    # object_id is an independent continuity witness, never the inode.
    return (directory is not None and directory.inode == binding.inode
            and directory.object_id == binding.object_id
            and directory.filesystem == binding.filesystem
            and directory.protection == binding.protection
            and directory.system_identifier == binding.system_identifier)


def _registered(directory: Directory, binding: Binding) -> bool:
    return (directory.final == binding.nonce and not directory.temporary
            and directory.file_synced and directory.directory_synced)


def _nonce_step(state: State, prepared: Record, binding: Binding) -> Decision:
    directory = _directory(state, binding.role)
    if directory is None or not _same_object(directory, binding):
        return _hold("directory_continuity_unproved")
    if directory.final:
        if directory.final != binding.nonce or directory.temporary:
            return _hold("unexpected_nonce_file")
        if not directory.file_synced:
            return _continue(state, "sync_visible_nonce", _put_directory(
                state, replace(directory, file_synced=True)))
        if not directory.directory_synced:
            return _continue(state, "sync_nonce_directory", _put_directory(
                state, replace(directory, directory_synced=True)))
        return _continue(state, "mark_registered", _append(
            state, "registered", prepared.attempt, binding))
    if directory.temporary == "partial":
        return _continue(state, "remove_partial_nonce_temporary", _put_directory(
            state, replace(directory, temporary="", temporary_synced=False)))
    if not directory.temporary:
        return _continue(state, "write_nonce_temporary", _put_directory(
            state, replace(directory, temporary=binding.nonce, temporary_synced=False)))
    if directory.temporary != binding.nonce:
        return _hold("unexpected_nonce_temporary")
    if not directory.temporary_synced:
        return _continue(state, "sync_nonce_temporary", _put_directory(
            state, replace(directory, temporary_synced=True)))
    return _continue(state, "rename_nonce", _put_directory(
        state, replace(directory, temporary="", temporary_synced=False, final=binding.nonce,
                       file_synced=False, directory_synced=False)))

def _set_generation(state: State, generation: Generation) -> State:
    return replace(state, generations=tuple(
        generation if previous.number == generation.number else previous
        for previous in state.generations))


def _generation(state: State, number: int | None) -> Generation | None:
    if number is None or not 0 <= number < len(state.generations):
        return None
    return state.generations[number]


def _request(row: Record) -> Request:
    return Request(*row.data)


def _open_generation(state: State, prefix: str) -> Decision:
    if state.opening is None:
        number = len(state.generations)
        return _continue(state, prefix + "_reserve_generation", replace(
            state, opening=(number, state.boot), generation_serial=number + 1, generations=(*state.generations, Generation(number))))
    number, boot = state.opening
    generation = _generation(state, number)
    assert generation is not None
    if boot != state.boot:
        after = _set_generation(state, replace(generation, retired_by="restart"))
        return _continue(state, prefix + "_retire_interrupted_open", replace(after, opening=None))
    if generation.tainted:
        return _hold("opening_generation_tainted")
    if state.mapping is None:
        return _continue(state, prefix + "_open_mapping", replace(
            state, mapping=number, scratch=_scratch(number), readiness=None))
    if state.mapping != number or state.scratch is None:
        return _hold("unpublished_mapping_unverified")
    return _continue(state, prefix + "_publish_generation", replace(
        state, current=number, opening=None))


def _boot(state: State) -> Decision:
    if state.current is not None and state.mapping != state.current:
        generation = _generation(state, state.current)
        assert generation is not None
        after = _set_generation(state, replace(generation, retired_by="restart"))
        return _continue(state, "record_restart_retirement", replace(after, current=None))
    if state.current is None:
        return _open_generation(state, "boot")
    current = _generation(state, state.current)
    if current is None or current.tainted or state.scratch is None:
        return _hold("boot_generation_unverified")
    return _continue(state, "boot_publish_readiness", replace(
        state, readiness=(state.boot, state.current), booting=False))


def _loss_or_restore(state: State) -> str | None:
    if state.policy_guard != (state.policy_uncertain is not None):
        return "policy_continuity_record_missing"
    if state.restore_serial != len(state.restore_events):
        return "restore_history_missing"
    if state.restore_events:
        return "owner_restore_pending_provenance"
    if state.ledger is None or not _valid_chain(state.ledger):
        return "ledger_missing_or_chain_broken"
    if tuple(g.number for g in state.generations) != tuple(range(len(state.generations))):
        return "generation_history_missing"
    if not state.generations or len(state.generations) != state.generation_serial:
        return "generation_history_missing"
    if state.current is not None:
        current = _generation(state, state.current)
        if current is None or current.retired_by:
            return "current_generation_unverified"
    if state.opening is not None:
        opening = _generation(state, state.opening[0])
        if opening is None or opening.retired_by or state.current is not None:
            return "opening_generation_unverified"
    for generation in state.generations:
        if (generation.number != state.current and not generation.retired_by
                and (state.opening is None or state.opening[0] != generation.number)):
            return "generation_disposition_missing"
        if generation.retired_by.startswith("request:") and not any(
            c.request.generation == generation.number
            and generation.retired_by == "request:" + c.request.identity
            for c in state.completions
        ):
            return "retirement_completion_missing"
    return None


def _enrollment(state: State, evidence: Evidence | None) -> Decision | None:
    assert state.ledger is not None
    line = state.enrollment
    rows = state.ledger.records
    if line is None:
        return _hold("owner_enrollment_line_missing" if rows else "no_owner_authorization")
    if (line.instance != state.instance or line.ledger_path != state.ledger_path
            or not line.authorization or not line.identity):
        return _hold("enrollment_binding_mismatch")
    if not rows:
        if line.status == "pending":
            return Decision(Outcome.PROCEED, "awaiting_explicit_first_enrollment")
        return _hold("expected_enrollment_missing")
    if rows[0].kind != "enrolled" or rows[0].data != (
        line.instance, line.identity, line.ledger_path, line.authorization
    ):
        return _hold("enrollment_binding_mismatch")
    if line.status == "pending":
        if len(rows) != 1 or not _has(state, evidence, Check.FIRST):
            return _hold("pending_enrollment_unverified")
        return _continue(state, "activate_enrollment", replace(
            state, enrollment=replace(line, status="active")))
    if line.status == "terminal":
        if rows[-1].kind == Phase.DEENROLLED:
            return _hold("enrollment_terminal")
        return _hold("terminal_enrollment_mismatch")
    if line.status != "active":
        return _hold("enrollment_status_unknown")
    return None


def _projection(state: State, history: History, head: Record,
                evidence: Evidence | None) -> Decision | None:
    container = state.container
    previous = history.phases[-2] if len(history.phases) > 1 else None
    previous_digest = previous.digest if previous else None
    if head.kind == Phase.PREPARED:
        settled = history.fact("prepared_settled")
        if settled:
            if (settled.data == (head.digest,) and container.authority == head.digest
                    and container.journal == head.digest and container.stage_marker == head.attempt):
                return None
            return _hold("settled_prepared_projection_missing_or_stale")
        if container.authority not in (previous_digest, head.digest):
            return _hold("prepared_authority_mismatch")
        if container.journal is None and container.authority == previous_digest:
            return _continue(state, "project_prepared_journal", replace(
                state, container=replace(container, journal=head.digest)))
        if container.journal != head.digest:
            return _hold("prepared_journal_missing_or_stale")
        if container.authority != head.digest:
            if container.stage_marker is not None:
                return _hold("prepared_authority_missing_after_stage_fence")
            return _continue(state, "project_prepared_authority", replace(
                state, container=replace(container, authority=head.digest)))
        if container.stage_marker is None:
            return _continue(state, "install_stage_fence", replace(
                state, container=replace(container, stage_marker=head.attempt)))
        if container.stage_marker != head.attempt:
            return _hold("stage_fence_mismatch")
        return _continue(state, "settle_prepared", _append(
            state, "prepared_settled", head.attempt, head.digest))

    if head.kind == Phase.DEENROLLED:
        if (previous is None or previous.kind != Phase.RELEASED
                or container.authority != previous_digest or container.journal is not None
                or container.stage_marker is not None):
            return _hold("de_enrollment_release_unverified")
        if not _has(state, evidence, Check.TERMINAL):
            return _hold("de_enrollment_proof_required")
        assert state.enrollment is not None
        return _continue(state, "mark_enrollment_terminal", replace(
            state, enrollment=replace(state.enrollment, status="terminal")))

    release = head.kind == Phase.RELEASED
    settled = history.fact(head.kind + "_settled")
    if settled and (settled.data != (head.digest,) or container.authority != head.digest):
        return _hold("settled_phase_authority_missing_or_stale")
    if container.authority == previous_digest:
        if container.journal != previous_digest or container.stage_marker != head.attempt:
            return _hold("phase_fence_missing_or_stale")
        if release and not _has(state, evidence, Check.RELEASE):
            return _hold("release_revalidation_required")
        if head.kind == Phase.SELECTED and not _has(state, evidence, Check(head.data[0])):
            return _hold("selection_revalidation_required")
        if head.kind == Phase.STARTED and not _has(state, evidence, Check.IMAGE):
            return _hold("image_revalidation_required")
        return _continue(state, "project_" + head.kind + "_authority", replace(
            state, container=replace(container, authority=head.digest)))
    if container.authority != head.digest:
        return _hold("phase_authority_missing_or_stale")
    if release:
        if (container.journal not in (None, previous_digest)
                or container.stage_marker not in (None, head.attempt)):
            return _hold("release_fence_mismatch")
        if not _has(state, evidence, Check.RELEASE):
            return _hold("release_revalidation_required")
        if not settled:
            if container.journal != previous_digest or container.stage_marker != head.attempt:
                return _hold("release_fence_lost_before_settlement")
            return _continue(state, "settle_released", _append(
                state, "released_settled", head.attempt, head.digest))
        if container.journal is not None:
            return _continue(state, "clear_released_journal", replace(
                state, container=replace(container, journal=None)))
        if container.stage_marker is not None:
            return _continue(state, "clear_released_stage_marker", replace(
                state, container=replace(container, stage_marker=None)))
        return None
    if container.stage_marker != head.attempt:
        return _hold("stage_fence_missing_or_stale")
    if settled:
        if settled.data == (head.digest,) and container.journal == head.digest:
            return None
        return _hold("settled_phase_projection_missing_or_stale")
    if container.journal == previous_digest:
        return _continue(state, "project_" + head.kind + "_journal", replace(
            state, container=replace(container, journal=head.digest)))
    if container.journal != head.digest:
        return _hold("phase_journal_missing_or_stale")
    return _continue(state, "settle_" + head.kind, _append(
        state, head.kind + "_settled", head.attempt, head.digest))


def _prepared(history: History, attempt: int) -> Record:
    return next(row for row in history.phases if row.attempt == attempt
                and row.kind == Phase.PREPARED)


def _allocation_check(state: State, history: History) -> str | None:
    head = history.head
    if head is None:
        return None
    prepared = _prepared(history, head.attempt)
    number, bindings = prepared.data
    selection = history.fact(Phase.SELECTED)
    if ((selection and selection.data[1] == "stage") or history.fact("original_retention_settled")):
        if state.container.retained_intent != head.attempt:
            return "retained_original_intent_missing"
    for binding in bindings:
        if binding.role == "scratch":
            generation = _generation(state, number)
            if state.current != number or (
                state.mapping is None and generation is not None and generation.close_request
            ):
                continue
        directory = _directory(state, binding.role)
        if not _same_object(directory, binding):
            return "directory_continuity_unproved"
        if binding in history.registrations and not _registered(directory, binding):
            return "registered_nonce_missing_or_unverified"
    return None


def _retirement(state: State, history: History,
                evidence: Evidence | None) -> Decision | None:
    head = history.head
    assert head is not None
    number, _ = _prepared(history, head.attempt).data
    generation = _generation(state, number)
    if generation is None:
        return _hold("bound_generation_missing")
    authorization = history.fact("retirement_request")
    completion = None
    if authorization:
        request = _request(authorization)
        removal = history.fact("scratch_paths_removed")
        assert state.enrollment is not None
        if (removal is None or request.removal_digest != removal.digest
                or request.enrollment != state.enrollment.identity
                or request.role != "scratch" or request.generation != number
                or request.attempt != head.attempt
                or state.request not in (None, request)):
            return _hold("retirement_request_binding_mismatch")
        completion = next((entry for entry in state.completions if entry.request == request), None)
    elif state.request is not None:
        return _hold("unexpected_retirement_request")

    finished = history.fact("retirement_ack") or history.fact("owner_disposition")
    if finished:
        if state.request is not None:
            return _continue(state, "remove_acknowledged_request", replace(state, request=None))
        return None

    if generation.tainted or (generation.retired_by and not completion):
        return _hold("bound_scratch_requires_explicit_disposition")
    if authorization is None:
        return None
    if completion:
        if state.request is None:
            return _hold("unacknowledged_request_missing")
        if state.current is None or state.readiness != (state.boot, state.current):
            if not _has(state, evidence, Check.OWNER_CLOSE):
                return _hold("successor_owner_proof_required")
        if state.current is None:
            return _open_generation(state, "successor")
        if state.readiness != (state.boot, state.current):
            current = _generation(state, state.current)
            if current is None or current.tainted or state.mapping != state.current or state.scratch is None:
                return _hold("successor_generation_unverified")
            return _continue(state, "publish_successor_readiness", replace(
                state, readiness=(state.boot, state.current)))
        return Decision(Outcome.PROCEED, "awaiting_explicit_successor_adoption")
    if state.request is None:
        if generation.close_request or state.mapping != number:
            return _hold("retirement_request_missing_after_close_intent")
        return _continue(state, "publish_retirement_request", replace(state, request=request))
    if not generation.close_request:
        if state.mapping != number:
            return _hold("unattributed_mapping_loss")
        return Decision(Outcome.PROCEED, "awaiting_explicit_owner_close")
    if generation.close_request != request.identity:
        return _hold("close_intent_binding_mismatch")
    if not _has(state, evidence, Check.OWNER_CLOSE):
        return _hold("owner_close_revalidation_required")
    if state.mapping == number:
        if state.readiness != (state.boot, number):
            return _hold("close_readiness_unverified")
        return _continue(state, "close_requested_mapping", replace(
            state, mapping=None, scratch=None, readiness=None))
    if (state.mapping is not None or state.current != number
            or not _has(state, evidence, Check.CLOSE_RESULT)):
        return _hold("closed_mapping_identity_unverified")
    after = _set_generation(state, replace(generation, retired_by="request:" + request.identity))
    return _continue(state, "record_request_completion", replace(
        after, current=None, completions=(*state.completions, Completion(request, state.boot))))


def reconcile(state: State, evidence: Evidence | None = None) -> Decision:
    """Classify a durable observation, including crash and fault prefixes.

    Proceed permits evaluating explicit protocol commands. Only may_serve
    answers ordinary entry. A recovery continuation advances already bound
    work, and must be revalidated after each step under the appropriate locks.
    """
    reason = _loss_or_restore(state)
    if reason:
        return _hold(reason)
    if state.policy_uncertain is not None:
        return _hold("host_policy_continuity_unknown")
    if state.booting:
        if not _has(state, evidence, Check.OWNER_CLOSE):
            return _hold("boot_owner_proof_required")
        return _boot(state)

    enrollment = _enrollment(state, evidence)
    if enrollment is not None:
        return enrollment
    assert state.ledger is not None
    try:
        history = _history(state.ledger)
    except Refused as error:
        return _hold(str(error))
    head = history.head
    container = state.container
    reason = _allocation_check(state, history)
    if reason:
        return _hold(reason)
    current = _generation(state, state.current)
    host_ready = (current is not None and not current.tainted and state.mapping == state.current
                  and state.scratch is not None and state.readiness == (state.boot, state.current))
    current_attempt = _prepared(history, head.attempt).data[0] if head is not None else None
    resolved = {row.data[0] for row in state.ledger.records if row.kind == "owner_disposition"}
    if any(g.tainted and g.number not in resolved and g.number != current_attempt
           for g in state.generations):
        return _hold("other_tainted_generation_requires_owner_resolution")
    if not host_ready:
        # The owner can complete an already authorized close or publish a
        # successor during the intentional mapping/readiness gap. This
        # exception grants no supervisor write or fence-clear authority.
        if (head is not None and head.kind == Phase.SELECTED
                and history.fact("selected_settled") and container.authority == head.digest
                and container.journal == head.digest and container.stage_marker == head.attempt
                and history.fact("retirement_request") and not history.fact("retirement_ack")
                and not history.fact("owner_disposition")):
            retirement = _retirement(state, history, evidence)
            if retirement is not None and retirement.reason in (
                "record_request_completion", "successor_reserve_generation", "successor_open_mapping",
                "successor_publish_generation", "publish_successor_readiness",
            ):
                return retirement
            if retirement is not None and retirement.outcome == Outcome.HOLD:
                return retirement
        return _hold("host_generation_not_ready")
    if history.canceled is not None:
        canceled = history.canceled
        if any(not _same_object(_directory(state, binding.role), binding)
               for binding in canceled.data[1]):
            return _hold("rescinded_preparation_continuity_unproved")
        if (container.authority != (head.digest if head else None)
                or container.stage_marker is not None
                or container.journal not in (None, canceled.digest)):
            return _hold("rescission_cleanup_unverified")
        if container.journal == canceled.digest:
            return _continue(state, "clear_rescinded_journal", replace(
                state, container=replace(container, journal=None)))
        return _continue(state, "finish_rescission", _append(
            state, "rescission_clean", canceled.attempt, canceled.digest))

    if head is None:
        if (container.authority is not None or container.journal is not None
                or container.stage_marker is not None or container.retained_intent is not None
                or state.request is not None):
            return _hold("custody_residue_without_attempt")
    else:
        if head.kind not in (Phase.RELEASED, Phase.DEENROLLED):
            number, bindings = _prepared(history, head.attempt).data
            generation = _generation(state, number)
            if (generation is None or generation.tainted or generation.retired_by == "restart"):
                if not history.fact("owner_disposition"):
                    return _hold("bound_scratch_requires_explicit_disposition")
        decision = _projection(state, history, head, evidence)
        if decision is not None:
            return decision
        if head.kind == Phase.PREPARED:
            for binding in bindings:
                if binding not in history.registrations:
                    if binding.role == "scratch" and state.current != number:
                        # Owner disposal may close a generation before registration.
                        if history.fact("owner_disposition"):
                            continue
                        return _hold("registration_generation_unavailable")
                    return _nonce_step(state, head, binding)

        if history.fact("retain_original") and not history.fact("original_retention_settled"):
            if not _has(state, evidence, Check.CORRECTED):
                return _hold("retained_original_revalidation_required")
            if container.retained_intent is None:
                return _continue(state, "project_retained_original_intent", replace(
                    state, container=replace(container, retained_intent=head.attempt)))
            if container.retained_intent != head.attempt:
                return _hold("retained_original_intent_stale")
            return _continue(state, "settle_retained_original_intent", _append(
                state, "original_retention_settled", head.attempt, head.digest))

        decision = _retirement(state, history, evidence)
        if decision is not None:
            return decision

    return Decision(Outcome.PROCEED, "settled_protocol_state")


def may_serve(state: State, evidence: Evidence | None = None) -> bool:
    if reconcile(state, evidence).outcome != Outcome.PROCEED or state.enrollment is None:
        return False
    head = effective_phase(state)
    return state.enrollment.status == "active" and (head is None or head.kind == Phase.RELEASED)


def _fresh_generation(state: State, after: int) -> bool:
    current = _generation(state, state.current)
    return (current is not None and current.number > after and not current.retired_by
            and not current.tainted and state.mapping == current.number
            and state.readiness == (state.boot, current.number)
            and all(g.retired_by == "restart" and not g.tainted
                    for g in state.generations[after + 1:current.number]))


CHECKS = {
    Action.AUTHORIZE: Check.FIRST,
    Action.ENROLL: Check.FIRST,
    Action.PREPARE: Check.PREPARE,
    Action.IMAGE: Check.IMAGE,
    Action.START: Check.IMAGE,
    Action.WRITE: Check.WRITE,
    Action.RETAIN_ORIGINAL: Check.CORRECTED,
    Action.ABANDON: Check.ABANDON,
    Action.FORWARD: Check.FORWARD,
    Action.CORRECTED: Check.CORRECTED,
    Action.REMOVE_PATHS: Check.REMOVE,
    Action.CLOSE: Check.OWNER_CLOSE,
    Action.DISPOSE: Check.DISPOSE,
    Action.RETIRE_IMAGE: Check.IMAGE_GONE,
    Action.ACCOUNT: Check.ACCOUNT,
    Action.RELEASE: Check.RELEASE,
    Action.DEENROLL: Check.TERMINAL,
}


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise Refused(reason)


def _begin(state: State, action: Action, evidence: Evidence | None) -> State:
    check = CHECKS.get(action)
    _require(check is None or _has(state, evidence, check), "current_proof_required")
    _require(_loss_or_restore(state) is None and state.policy_uncertain is None
             and not state.booting, "durable_state_unverified")
    assert state.ledger is not None
    history = _history(state.ledger)
    head = history.head
    if action == Action.AUTHORIZE:
        _require(state.enrollment is None and not state.ledger.records
                 and state.container.authority is None and state.container.journal is None
                 and state.container.stage_marker is None
                 and state.container.retained_intent is None and state.request is None,
                 "first_enrollment_known_absence_required")
        assert evidence is not None
        line = evidence.owner_line
        _require(line is not None and line.status == "pending" and bool(line.identity)
                 and line.instance == state.instance and line.ledger_path == state.ledger_path
                 and line.authorization == _proof(state, evidence, Check.FIRST),
                 "positive_owner_authorization_required")
        return replace(state, enrollment=line)

    decision = reconcile(state, evidence)
    if action == Action.ENROLL:
        _require(decision.reason == "awaiting_explicit_first_enrollment", "pending_owner_line_required")
        assert state.enrollment is not None
        line = state.enrollment
        _require(state.current is not None and state.mapping == state.current
                 and state.readiness == (state.boot, state.current)
                 and not state.generations[state.current].tainted
                 and state.container.authority is None and state.container.journal is None
                 and state.container.stage_marker is None
                 and state.container.retained_intent is None and state.request is None,
                 "enrollment_residue_or_host_uncertainty")
        return _append(state, "enrolled", 0, line.instance, line.identity,
                       line.ledger_path, line.authorization)

    if action == Action.RESCIND:
        _require(head is not None and head.kind == Phase.PREPARED
                 and history.fact("prepared_settled") is None
                 and history.canceled is None, "unsettled_prepared_required")
        previous = history.phases[-2].digest if len(history.phases) > 1 else None
        _require(state.container.authority == previous and state.container.stage_marker is None
                 and state.container.journal in (None, head.digest)
                 and decision.outcome == Outcome.CONTINUE, "irreversible_or_unproved_preparation")
        return _append(state, "rescission", head.attempt, head.digest)

    if action == Action.DISPOSE:
        _require(decision.reason == "bound_scratch_requires_explicit_disposition"
                 and head is not None and state.enrollment is not None
                 and state.enrollment.status == "active"
                 and state.container.authority == head.digest
                 and state.container.journal == head.digest
                 and state.container.stage_marker == head.attempt,
                 "exact_disposition_scope_required")
        number, _ = _prepared(history, head.attempt).data
        generation = _generation(state, number)
        _require(generation is not None and generation.retired_by == "restart"
                 and _fresh_generation(state, number), "retired_generation_and_ready_successor_required")
        _require(head.kind != Phase.STARTED or history.fact("migration_started_settled") is not None,
                 "started_phase_must_be_settled")
        _require(head.kind != Phase.PREPARED or history.fact("prepared_settled") is not None,
                 "prepared_phase_must_be_settled")
        request = history.fact("retirement_request")
        _require(state.request is None or (
            request is not None and state.request == _request(request)),
            "disposition_request_binding_mismatch")
        return _append(state, "owner_disposition", head.attempt, number, generation.tainted,
                       request.digest if request else "", _proof(state, evidence, Check.DISPOSE))

    _require(decision.outcome == Outcome.PROCEED and state.enrollment is not None
             and state.enrollment.status == "active", "protocol_not_settled")
    if action == Action.PREPARE:
        _require(head is None or head.kind == Phase.RELEASED, "previous_attempt_not_released")
        _require(state.container.retained_intent is None, "retained_original_blocks_replacement")
        prior = [row for row in state.ledger.records if row.kind == Phase.PREPARED]
        attempt = prior[-1].attempt + 1 if prior else 1
        _require(state.current is not None and not any(
            row.data[0] == state.current for row in history.phases if row.kind == Phase.PREPARED),
            "scratch_generation_already_bound")
        assert evidence is not None
        return _append(state, Phase.PREPARED, attempt, state.current, _bindings(state, evidence, history))

    _require(head is not None, "attempt_required")
    attempt = head.attempt
    if action == Action.INVENTORY:
        number, _ = _prepared(history, attempt).data
        _require(head.kind == Phase.PREPARED and history.fact("inventory") is None
                 and state.current == number and history.fact("owner_disposition") is None,
                 "active_prepared_copy_plan_required")
        return _append(state, "inventory", attempt, head.digest, number)
    if action in (Action.IMAGE, Action.START):
        _require(head.kind == Phase.PREPARED and history.fact("inventory") is not None
                 and history.fact("owner_disposition") is None, "prepared_inventory_required")
        image = history.fact("image")
        if action == Action.IMAGE:
            _require(image is None, "image_already_bound")
            return _append(state, "image", attempt, _proof(state, evidence, Check.IMAGE))
        _require(image is not None, "verified_image_required")
        return _append(state, Phase.STARTED, attempt, image.digest)
    if action == Action.WRITE:
        _require(head.kind == Phase.STARTED and history.fact("migration_write") is None
                 and history.fact("owner_disposition") is None, "first_write_preconditions_missing")
        return _append(state, "migration_write", attempt, head.digest, _proof(state, evidence, Check.WRITE))
    if action == Action.RETAIN_ORIGINAL:
        _require(head.kind == Phase.STARTED and history.fact("migration_write") is not None
                 and state.container.retained_intent is None and history.fact("retain_original") is None,
                 "failed_original_not_established")
        return _append(state, "retain_original", attempt, head.digest,
                       _proof(state, evidence, Check.CORRECTED))
    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):
        if action == Action.ABANDON:
            _require(head.kind == Phase.PREPARED and not history.fact("migration_write"),
                     "no_write_abandonment_unproved")
        else:
            _require(head.kind == Phase.STARTED and history.fact("migration_write") is not None,
                     "migration_result_unproved")
        _require(history.fact(Phase.SELECTED) is None
                 and bool(history.fact("original_retention_settled")) == (action == Action.CORRECTED)
                 and state.container.retained_intent == (attempt if action == Action.CORRECTED else None),
                 "selection_or_retained_intent_conflict")
        assert check is not None
        return _append(state, Phase.SELECTED, attempt, check.value,
                       "stage" if action == Action.CORRECTED else "live", head.digest, _proof(state, evidence, check))
    number, _ = _prepared(history, attempt).data
    if action == Action.REMOVE_PATHS:
        _require(head.kind == Phase.SELECTED and history.fact("scratch_paths_removed") is None
                 and history.fact("owner_disposition") is None and state.current == number,
                 "selected_bound_scratch_required")
        return _append(state, "scratch_paths_removed", attempt, number, head.digest,
                       _proof(state, evidence, Check.REMOVE))
    if action == Action.REQUEST:
        removal = history.fact("scratch_paths_removed")
        _require(head.kind == Phase.SELECTED and removal is not None
                 and history.fact("retirement_request") is None
                 and history.fact("owner_disposition") is None and state.current == number,
                 "verified_removal_required")
        return _append(state, "retirement_request", attempt, f"{state.enrollment.identity}/request-{attempt}",
                       state.enrollment.identity, attempt, "scratch", number, removal.digest)
    if action == Action.CLOSE:
        _require(decision.reason == "awaiting_explicit_owner_close" and state.request is not None
                 and state.mapping == number, "exact_current_request_required")
        generation = _generation(state, number)
        assert generation is not None
        return _set_generation(state, replace(generation, close_request=state.request.identity))
    if action == Action.ADOPT:
        _require(decision.reason == "awaiting_explicit_successor_adoption"
                 and state.request is not None and state.request.generation == number
                 and _fresh_generation(state, number), "proved_unretired_successor_required")
        completion = next(c for c in state.completions if c.request == state.request)
        return _append(state, "retirement_ack", attempt, state.request.identity, number,
                       state.current, completion.boot)
    if action == Action.RETIRE_IMAGE:
        _require(head.kind == Phase.SELECTED and history.fact("image_retired") is None,
                 "selected_image_disposition_required")
        return _append(state, "image_retired", attempt, head.digest, _proof(state, evidence, Check.IMAGE_GONE))
    if action == Action.SEAL:
        _require(head.kind == Phase.SELECTED and history.fact("image_retired") is not None
                 and (history.fact("retirement_ack") or history.fact("owner_disposition"))
                 and state.request is None, "terminal_copy_or_key_disposition_unproved")
        return _append(state, Phase.SEALED, attempt, head.digest)
    if action == Action.ACCOUNT:
        _require(head.kind == Phase.SEALED and history.fact("accounted") is None,
                 "settled_seal_required")
        selection = history.fact(Phase.SELECTED)
        assert selection is not None
        mode = "read_only_projection" if selection.data[0] == Check.ABANDON else "terminal_mirror"
        return _append(state, "accounted", attempt, mode, head.digest, _proof(state, evidence, Check.ACCOUNT))
    if action == Action.RELEASE:
        accounting = history.fact("accounted")
        _require(head.kind == Phase.SEALED and accounting is not None
                 and state.container.journal == head.digest and state.container.stage_marker == attempt,
                 "release_preconditions_missing")
        return _append(state, Phase.RELEASED, attempt, head.digest, accounting.digest,
                       _proof(state, evidence, Check.RELEASE))
    if action == Action.DEENROLL:
        _require(head.kind == Phase.RELEASED and state.container.retained_intent is None,
                 "terminal_disposition_unproved")
        return _append(state, Phase.DEENROLLED, attempt, head.digest, _proof(state, evidence, Check.TERMINAL))
    raise Refused("unknown_action")


def begin(state: State, action: Action, evidence: Evidence | None = None) -> Step:
    """Plan one explicitly requested commit. Reconcile never invents a request."""
    return Step(action.value, state, _begin(state, action, evidence))


def process_crash(state: State) -> State:
    """A process crash loses plans, evidence and leases, never a durable row."""
    return state


def host_restart(state: State) -> State:
    """Close every scratch mapping. Boot reconciliation never reopens its key."""
    return replace(state, mapping=None, scratch=None, boot=state.boot + 1,
                   readiness=None, booting=True)


def restore_container(state: State, snapshot: Container) -> State:
    """Replace only the instance container; external ledger and manifest survive."""
    if state.restore_rule == RestoreRule.VIA_TOOL:
        if not state.restore_events or state.restore_serial != len(state.restore_events):
            raise Refused("restore_event_must_precede_backing_change")
    return replace(state, container=snapshot)


def record_restore(state: State, event: str) -> Step:
    _require(state.restore_rule == RestoreRule.VIA_TOOL and bool(event)
             and event not in state.restore_events, "owner_restore_event_required")
    return Step("record_owner_restore", state, replace(
        state, restore_events=(*state.restore_events, event), restore_serial=state.restore_serial + 1))


def directory_lost(state: State, role: str, *, reuse_inode: bool) -> State:
    directory = _directory(state, role)
    if directory is None:
        raise Refused("directory_missing")
    if reuse_inode:
        return _put_directory(state, Directory(role, directory.object_id + "-replacement",
                                               directory.inode, directory.filesystem, directory.protection,
                                               directory.system_identifier))
    if role == "scratch":
        return replace(state, scratch=None)
    return replace(state, container=replace(state.container, directories=tuple(
        entry for entry in state.container.directories if entry.role != role)))


def sampled_policy_violation(state: State) -> State:
    _require(state.mapping is not None, "no_live_scratch_secret")
    # The observation invalidates host authorization before a supervisor
    # can act. Keeping that invalidation through crashes is an adapter duty.
    return replace(state, policy_uncertain=state.mapping, readiness=None, policy_guard=True)


def record_policy_taint(state: State) -> Step:
    generation = _generation(state, state.policy_uncertain)
    _require(generation is not None, "taint_generation_unverified")
    after = _set_generation(state, replace(generation, tainted=True))
    return Step("persist_host_policy_taint", state, replace(after, policy_uncertain=None, policy_guard=False))



def retirement_completion(state: State, request: Request,
                          evidence: Evidence | None = None) -> Completion:
    """Re-report an already completed exact owner request without changing it."""
    _require(_has(state, evidence, Check.OWNER_CLOSE) and _loss_or_restore(state) is None
             and not state.policy_guard and state.enrollment is not None
             and request.enrollment == state.enrollment.identity, "request_recheck_required")
    for completion in state.completions:
        if completion.request == request:
            return completion
    raise Refused("unknown_or_incomplete_retirement_request")
