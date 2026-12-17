"""Gate B durable decisions. The model has no filesystem or process I/O.

An adapter reads a State under the supervisor leases and owner lifecycle lock,
checks the required external proofs, and persists one returned Step at a time.
It must re-read and revalidate at every durability boundary. Phase digests in
the projections stand for the complete, exactly matching records.
"""

from __future__ import annotations

from contextvars import ContextVar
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
    ADMIT = "admit_ordinary_entry"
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
    PROJECT_POLICY = "project_supervisor_policy_incident"
    RESOLVE_UNBOUND = "owner_resolves_unbound_scratch"
    AUTHORIZE_REREGISTER = "authorize_re_registration"
    REREGISTER = "plan_re_registration"
    EXCHANGE = "attest_slot_exchange"
    READER = "authorize_capture_reader"


class Actor(str, Enum):
    SUPERVISOR = "supervisor"
    OWNER_TOOL = "owner_tool"


class LockMode(str, Enum):
    SHARED = "shared"
    EXCLUSIVE = "exclusive"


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
    POLICY = "observed_policy_violation_and_exact_live_generations"
    READER = "capture_reader_and_protected_sinks"
    EXCHANGE = "exact_prebound_exchange_and_parent_sync"
    REREGISTER = "owner_authorized_replacement_and_released_custody"
    RETAIN = "qualified_original_guard_and_exchange_plan"
    FORENSIC_GUARD = "proved_corrected_selection_forensic_guard"


class Phase(str, Enum):
    PREPARED = "prepared"
    STARTED = "migration_started"
    SELECTED = "selected"
    SEALED = "sealed"
    RELEASED = "released"
    DEENROLLED = "de_enrolled"


PERSISTENT_ROLES = ("live", "stage", "custody")
PROFILE_SCRATCH = ("scratch:verify", "scratch:decompress", "scratch:diag")
ROLES = PERSISTENT_ROLES + PROFILE_SCRATCH

# Each operation is an immediate effect, including effects performed by the
# owner tool. A decision never grants one actor the other actor's authority.
_RECONCILIATION_OPERATIONS = (
    "activate_enrollment", "mark_enrollment_terminal",
    "project_prepared_journal", "project_prepared_authority", "install_stage_fence",
    "settle_prepared", "project_migration_started_authority",
    "project_migration_started_journal", "settle_migration_started",
    "project_selected_authority", "project_selected_journal", "settle_selected",
    "project_sealed_authority", "project_sealed_journal", "settle_sealed",
    "project_released_authority", "settle_released", "clear_released_journal",
    "clear_released_stage_marker", "clear_rescinded_journal", "finish_rescission",
    "project_retained_original_intent", "settle_retained_original_intent",
    "begin_nonce_registration", "resume_nonce_registration",
    "write_nonce_temporary", "sync_nonce_temporary", "remove_partial_nonce_temporary",
    "rename_nonce", "sync_visible_nonce", "sync_nonce_directory", "mark_registered",
    "record_restart_retirement", "retire_interrupted_open", "reserve_generation", "record_open_intent",
    "open_mapping", "publish_generation", "publish_readiness",
    "publish_retirement_request", "withdraw_retirement_readiness", "close_requested_mapping",
    "record_request_completion",
    "remove_acknowledged_request", "record_owner_restore",
    "record_policy_witness", "persist_generation_taint", "clear_policy_guard",
    "finish_policy_invalidation", "project_owner_disposition", "record_policy_incident",
    "withdraw_policy_readiness", "publish_phase_intent", "append_phase_intent",
)
Operation = Enum("Operation", {value.upper(): value for value in
                              (*(action.value for action in Action),
                               *_RECONCILIATION_OPERATIONS)}, type=str)

_OWNER_OPERATIONS = frozenset((
    Action.AUTHORIZE, Action.CLOSE, Action.DISPOSE, Action.RESOLVE_UNBOUND,
    Action.AUTHORIZE_REREGISTER, Action.PROJECT_POLICY,
    "activate_enrollment", "mark_enrollment_terminal", "record_restart_retirement",
    "retire_interrupted_open", "reserve_generation", "record_open_intent", "open_mapping",
    "publish_generation", "publish_readiness", "withdraw_retirement_readiness", "close_requested_mapping",
    "record_request_completion", "record_owner_restore", "persist_generation_taint",
    "clear_policy_guard", "finish_policy_invalidation", "record_policy_incident", "withdraw_policy_readiness",
))
AID_SCHEMA = "aid-1"
ZERO = "0" * 64
RECORD_SCHEMA = "gateb-record-4"
RETIREMENTS = frozenset(("restart", "abandoned-open", "rekey"))
BootId = int | str


@dataclass(frozen=True)
class Binding:
    role: str
    protection: str
    filesystem: str
    inode: int
    object_id: str
    nonce: str  # Exact 32 nonce bytes encoded as lowercase hexadecimal.
    system_identifier: str = ""
    inode_generation: int = -1
    descriptor_session: int = 0
    protection_identity: str = ""


@dataclass(frozen=True)
class Directory:
    role: str
    object_id: str
    inode: int
    filesystem: str
    protection: str
    system_identifier: str = ""
    temporary: str = ""
    final: str = ""
    inode_generation: int = -1
    protection_identity: str = ""


@dataclass(frozen=True)
class Container:
    authority: str | None = None
    journal: str | None = None
    stage_marker: int | None = None
    retained_intent: int | None = None
    directories: tuple[Directory, ...] = ()
    # Attempt-derived names observed in custody, including incomplete publication.
    capture_residue: tuple[tuple[int, str], ...] = ()
    # A complete target observation enumerates attempts with a write. An
    # empty tuple proves absence; None means the observation is unavailable.
    migration_writes: tuple[int, ...] | None = None
    # Synced as part of the authority projection, outside the ledger document.
    phase_intent: Record | None = None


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
    filesystem: str = ""


@dataclass(frozen=True)
class Request:
    identity: str
    enrollment: str
    attempt: int
    role: str
    generation: int
    filesystem: str
    removal_digest: str


@dataclass(frozen=True)
class Completion:
    request: Request
    boot: BootId


@dataclass(frozen=True)
class Record:
    kind: str
    attempt: int
    data: tuple
    previous: str
    digest: str


def _encode_value(value):
    if isinstance(value, Binding):
        return {"schema": AID_SCHEMA, **{f.name: getattr(value, f.name) for f in fields(value)}}
    if type(value) is tuple:
        return [_encode_value(item) for item in value]
    if type(value) in (str, int, bool):
        return value
    raise TypeError(type(value).__name__)


def _decode_value(value):
    if type(value) is dict:
        schema = value.get("schema")
        names = {f.name for f in fields(Binding)}
        if schema != AID_SCHEMA or set(value) != names | {"schema"}:
            raise ValueError("invalid allocation binding")
        arguments = {name: value[name] for name in names}
        if any(type(item) is not (int if name in ("inode", "inode_generation", "descriptor_session") else str)
               for name, item in arguments.items()):
            raise ValueError("invalid allocation binding field")
        return Binding(**arguments)
    if type(value) is list:
        return tuple(_decode_value(item) for item in value)
    if type(value) in (str, int, bool):
        return value
    raise ValueError("invalid record value")


def _record_bytes(value) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")


@lru_cache(maxsize=8192)
def _record(kind: str, attempt: int, data: tuple, previous: str) -> Record:
    kind = str(kind.value) if isinstance(kind, Phase) else kind
    raw = _record_bytes([RECORD_SCHEMA, kind, attempt, _encode_value(data), previous])
    return Record(kind, attempt, data, previous, sha256(raw).hexdigest())


def encode_record(record: Record) -> bytes:
    """Canonical Gate B round 3 record, excluding session-local knowledge."""
    return _record_bytes([RECORD_SCHEMA, record.kind, record.attempt, _encode_value(record.data),
                          record.previous, record.digest])


def decode_record(raw: bytes) -> Record:
    """Decode and verify the envelope and digest. Chain checks remain separate."""
    value = json.loads(raw)
    if type(value) is not list or len(value) != 6 or value[0] != RECORD_SCHEMA:
        raise ValueError("invalid record envelope")
    _, kind, attempt, data, previous, digest = value
    if (type(kind) is not str or type(attempt) is not int or attempt < 0
            or type(data) is not list or type(previous) is not str or type(digest) is not str):
        raise ValueError("invalid record header")
    record = _record(kind, attempt, _decode_value(data), previous)
    if record.digest != digest or encode_record(record) != raw:
        raise ValueError("invalid record digest or noncanonical encoding")
    return record


@dataclass(frozen=True)
class Ledger:
    # One logical chain and its expected tail in the shared supervisor
    # document. Keep the tail when modelling loss of an individual row.
    records: tuple[Record, ...] = ()
    tail: str = ZERO

    @cached_property
    def _hash(self) -> int:
        return hash((self.records, self.tail))

    def __hash__(self) -> int:
        return self._hash


@dataclass(frozen=True)
class Scratch:
    role: str
    generations: tuple[Generation, ...]
    current: int | None
    mapping: int | None
    directory: Directory | None
    generation_serial: int = 2
    opening: tuple[int, BootId] | None = None
    open_intent: bool = False
    interrupted_open: bool = False
    request: Request | None = None
    completions: tuple[Completion, ...] = ()
    close_intents: tuple[tuple[int, str], ...] = ()
    # Attempt-derived capture staging roots on the observed generation.
    capture_staging: tuple[int, ...] = ()


@dataclass(frozen=True)
class NonceSync:
    # Caller-held, descriptor-scoped knowledge. All three fields are discarded
    # with the session. A durable registered row supersedes this knowledge.
    binding: Binding
    temporary: bool = False
    file: bool = False
    directory: bool = False


@dataclass(frozen=True)
class State:
    instance: str
    ledger_path: str
    restore_rule: RestoreRule
    enrollment: Enrollment | None
    ledger: Ledger | None
    container: Container
    scratches: tuple[Scratch, ...]
    scratch_roles: tuple[str, ...]
    boot: BootId
    readiness: tuple[BootId, tuple[tuple[str, int], ...]] | None
    booting: bool
    restore_events: tuple[str, ...] = ()
    restore_serial: int = 0
    # The detector supplies two independently detectable guard fields.
    policy_uncertain: tuple[tuple[str, int], ...] = ()
    policy_guard: bool = False
    policy_incident: str = ""
    owner_dispositions: tuple[tuple, ...] = ()
    replacement_authorization: tuple | None = None
    policy_log: Ledger | None = Ledger()
    nonce_sync: NonceSync | None = None
    descriptor_session: int = 0
    policy_sample: tuple[str, tuple[tuple[str, int], ...], str] | None = None
    # Owner-side receipts for the exact witnesses projected or cleared.
    policy_projected: tuple[str, ...] = ()
    resume_interrupted_nonce_registration: bool = False

    @cached_property
    def _hash(self) -> int:
        return hash(tuple(getattr(self, item.name) for item in fields(self)))

    def __hash__(self) -> int:
        return self._hash


@dataclass(frozen=True)
class SelectionScope:
    attempt: int
    write_digest: str
    allocation: tuple


@dataclass(frozen=True)
class Attestation:
    check: Check
    origin: Actor
    digest: str
    role: str | None = None
    generation: int | None = None
    incident: str = ""
    allocation: tuple | None = None
    selection: SelectionScope | None = None
    attempt: int | None = None


_OWNER_CHECKS = frozenset((Check.FIRST, Check.OWNER_CLOSE, Check.CLOSE_RESULT,
                           Check.DISPOSE, Check.REREGISTER, Check.TERMINAL))


@dataclass(frozen=True)
class Evidence:
    """Attestations supplied by the adapter after actual external checks."""

    state: State
    attestations: tuple[Attestation, ...]
    owner_line: Enrollment | None = None
    nonces: tuple[tuple[str, str], ...] = ()
    request_ids: tuple[tuple[str, str], ...] = ()
    filesystem_ids: tuple[tuple[str, int, str], ...] = ()
    lifecycle_lock: LockMode | None = None
    policy_sample_clean: bool = False
    lifecycle_session: str = ""
    # The adapter gives each lock acquisition a fresh session identity.
    # Boot and the generation are part of State, so a stale attestation
    # cannot authorize a step against the same names after a restart.


@dataclass(frozen=True)
class Step:
    operation: Operation
    actor: Actor
    before: State
    after: State | None
    role: str | None = None
    lifecycle_session: str = ""
    selection_proofs: tuple[str, ...] = ()
    recorded_proofs: tuple[Attestation, ...] = ()


@dataclass(frozen=True)
class Decision:
    outcome: Outcome
    reason: str
    # Execute only this first step, then reconcile again. This gives a
    # continuation its durable sequence without caching future authority.
    step: Step | None = None


class Refused(ValueError):
    """The requested action or a saved step lacks its current preconditions."""


class _ProofRefused(Refused):
    """A proof is ambiguous or disagrees with its recorded scope."""


def initial_state(restore_rule: RestoreRule = RestoreRule.VIA_TOOL, *,
                  instance: str, ledger_path: str, directories: tuple[Directory, ...],
                  scratches: tuple[Scratch, ...], boot: BootId,
                  scratch_roles: tuple[str, ...] = PROFILE_SCRATCH,
                  resume_interrupted_nonce_registration: bool = False) -> State:
    """Observation of an independently provisioned empty ledger slot."""
    roles = tuple(slot.role for slot in scratches)
    _require(roles == scratch_roles and bool(roles) and len(set(roles)) == len(roles)
             and all(role.startswith("scratch:") for role in roles),
             "invalid_scratch_roles")
    _require(tuple(item.role for item in directories) == PERSISTENT_ROLES,
             "invalid_persistent_roles")
    return State(instance, ledger_path, restore_rule, None, Ledger(),
                 Container(directories=directories), scratches, scratch_roles, boot,
                 (boot, _current_set(scratches)), False,
                 resume_interrupted_nonce_registration=resume_interrupted_nonce_registration)


def initial_owner_selected_state(*, instance: str, ledger_path: str,
                                 directories: tuple[Directory, ...], scratches: tuple[Scratch, ...],
                                 boot: BootId) -> State:
    """Initial observation for the first Gate B profile selected in OD-4 and OD-7."""
    return initial_state(RestoreRule.VIA_TOOL, instance=instance, ledger_path=ledger_path,
                         directories=directories, scratches=scratches, boot=boot,
                         resume_interrupted_nonce_registration=True)


def _lifecycle_held(state: State, evidence: Evidence | None, actor: Actor) -> bool:
    mode = LockMode.SHARED if actor == Actor.SUPERVISOR else LockMode.EXCLUSIVE
    return (evidence is not None and evidence.state == state and evidence.lifecycle_lock is mode
            and bool(evidence.lifecycle_session))


def _step(state: State, operation: str, after: State | None, role: str | None = None) -> Step:
    actor = Actor.OWNER_TOOL if operation in _OWNER_OPERATIONS else Actor.SUPERVISOR
    return Step(Operation(operation), actor, state, after, role)


def apply(state: State, step: Step, *, actor: Actor,
          opened: Directory | None = None, evidence: Evidence | None = None) -> State:
    """Validate the actor and observation of one completed effect.

    The adapter executes the operation, then re-reads instead of persisting
    this State as one object. For OPEN_MAPPING it supplies the actual directory
    observed under the reservation. A reservation alone gives no readiness.
    """
    _require(state == step.before, "stale_step")
    _require(isinstance(actor, Actor) and actor == step.actor, "wrong_actor")
    _require(_lifecycle_held(state, evidence, actor), "lifecycle_lock_required")
    if actor == Actor.SUPERVISOR:
        _require(step.lifecycle_session == evidence.lifecycle_session, "supervisor_lifecycle_session_changed")
        if step.operation != Operation.RECORD_POLICY_WITNESS:
            _require(evidence.policy_sample_clean, "current_clean_policy_sample_required")
    if step.operation in (Operation.BEGIN_NONCE_REGISTRATION, Operation.RESUME_NONCE_REGISTRATION):
        _require(_has(state, evidence, Check.PREPARE), "registration_preflight_revalidation_required")
    intent = state.container.phase_intent
    if (step.operation in (Operation.APPEND_PHASE_INTENT, Operation.PROJECT_SELECTED_AUTHORITY)
            and _written_selection(intent)):
        proofs = _written_selection_proofs(state, evidence, _history(state.ledger), intent)
        reason = ("phase_intent_revalidation_required" if step.operation == Operation.APPEND_PHASE_INTENT
                  else "selection_revalidation_required")
        _require(bool(proofs) and proofs == step.selection_proofs, reason)
    elif step.operation == Operation.APPEND_PHASE_INTENT:
        _require(_phase_intent_proved(state, evidence), "phase_intent_revalidation_required")
    elif step.operation == Operation.PROJECT_SELECTED_AUTHORITY:
        _require(_phase_intent_proved(state, evidence), "selection_revalidation_required")
    elif step.operation == Operation.PROJECT_RELEASED_AUTHORITY:
        _require(_release_projection_proved(state, evidence, effective_phase(state)),
                 "release_revalidation_required")
    elif step.operation == Operation.MARK_ENROLLMENT_TERMINAL:
        head = effective_phase(state)
        _require(head is not None and _has(state, evidence, Check.TERMINAL),
                 "de_enrollment_proof_required")
    else:
        for proof in step.recorded_proofs:
            _require(_checked_proof(state, evidence, proof.check, proof.role, proof.generation,
                                    proof.incident, allocation=proof.allocation,
                                    selection=proof.selection) == proof.digest,
                     "recorded_proof_revalidation_required")
    if step.operation == Operation.OPEN_MAPPING:
        slot = _slot(state, step.role)
        _require(slot.opening is not None and opened is not None
                 and opened.role == slot.role and _usable(opened)
                 and all(other.directory is None or
                         other.directory.filesystem != opened.filesystem
                         for other in state.scratches)
                 and all(other.filesystem != opened.filesystem
                         for other in state.container.directories)
                 and opened.protection == "plain-ephemeral"
                 and not opened.final and not opened.temporary, "opened_mapping_unverified")
        generation = _generation(slot, slot.opening[0])
        assert generation is not None
        _require(not generation.filesystem or generation.filesystem == opened.filesystem,
                 "opened_filesystem_differs_from_reservation")
        slot = _set_generation(slot, replace(generation, filesystem=opened.filesystem))
        return _put_slot(state, replace(slot, mapping=slot.opening[0], directory=opened, capture_staging=()))
    _require(opened is None and step.after is not None, "unexpected_observation")
    return step.after


def _append(state: State, kind: str, attempt: int = 0, *data, policy: bool = False) -> State:
    ledger = state.policy_log if policy else state.ledger
    assert ledger is not None
    entry = _record(kind, attempt, data, ledger.tail)
    updated = Ledger((*ledger.records, entry), entry.digest)
    return replace(state, policy_log=updated) if policy else replace(state, ledger=updated)


@lru_cache(maxsize=8192)
def _valid_chain(ledger: Ledger | None) -> bool:
    if ledger is None:
        return False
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

    def scratch_fact(self, kind: str, role: str) -> Record | None:
        return next((row for row in reversed(self.attempt)
                     if row.kind == kind and row.data[0] == role), None)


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


def _continue(state: State, operation: str, after: State | None,
              role: str | None = None, *, reason: str | None = None,
              selection_proofs: tuple[str, ...] = ()) -> Decision:
    step = _step(state, operation, after, role)
    if selection_proofs:
        step = replace(step, selection_proofs=selection_proofs)
    return Decision(Outcome.CONTINUE, reason or operation, step)


def _has(state: State, evidence: Evidence | None, check: Check,
         role: str | None = None, generation: int | None = None, incident: str = "",
         *, allocation: tuple | None = None) -> bool:
    return bool(_checked_proof(state, evidence, check, role, generation, incident, allocation=allocation))


def _proof(state: State, evidence: Evidence | None, check: Check,
           role: str | None = None, generation: int | None = None, incident: str = "",
           *, allocation: tuple | None = None, selection: SelectionScope | None = None,
           attempt: int | None = None) -> str:
    if evidence is None or evidence.state != state:
        return ""
    origin = Actor.OWNER_TOOL if check in _OWNER_CHECKS else Actor.SUPERVISOR
    matching = (item.digest for item in evidence.attestations
                 if isinstance(item, Attestation) and item.check is check and item.origin is origin
                 and type(item.generation) is type(generation)
                 and item.allocation == allocation
                 and item.selection == selection
                 and item.attempt == attempt
                 and (item.role, item.generation, item.incident) == (role, generation, incident))
    digests = set(matching)
    if len(digests) > 1:
        raise _ProofRefused("conflicting_attestations")
    return digests.pop() if digests else ""


# Fields holding proof identities (as opposed to predecessor/record hashes).
# Attempt-local rows are looked up in the proof's attempt, which normally is
# the effective attempt. Pending selections already fix a proof before append.
_RECORDED_PROOF_FIELDS = {
    Check.IMAGE: ("image", -1),
    Check.WRITE: ("migration_write", -1),
    Check.ABANDON: (Phase.SELECTED, -1),
    Check.FORWARD: (Phase.SELECTED, -1),
    Check.CORRECTED: (Phase.SELECTED, -1),
    Check.REMOVE: ("scratch_paths_removed", 3),
    Check.DISPOSE: ("owner_disposition", -1),
    Check.IMAGE_GONE: ("image_retired", -1),
    Check.ACCOUNT: ("accounted", -1),
    Check.RELEASE: (Phase.RELEASED, -2),
    Check.TERMINAL: (Phase.DEENROLLED, -1),
    Check.READER: ("reader_authorized", -1),
    Check.EXCHANGE: ("exchange", -1),
    Check.RETAIN: ("retain_original", -1),
    Check.REREGISTER: ("re_registration", -1),
}

# Each planner collects its exact recorded-proof inputs for saved-step apply.
_proof_use: ContextVar[list[Attestation] | None] = ContextVar("recorded_proof_use", default=None)


def _recorded_proof(state: State, check: Check, role: str | None,
                    generation: int | None, incident: str, allocation: tuple | None,
                    *, attempt: int | None = None) -> str | None:
    if check == Check.POLICY:
        if state.policy_log is not None:
            return next((row.data[2] for row in reversed(state.policy_log.records)
                         if row.kind == "policy_taint_observed" and row.data[0] == incident), None)
        return None
    if state.ledger is None:
        return None
    rows = state.ledger.records
    if check == Check.FIRST:
        if rows and rows[0].kind == "enrolled":
            return rows[0].data[-1]
        return state.enrollment.authorization if state.enrollment is not None else None
    if check not in _RECORDED_PROOF_FIELDS:
        return None
    history = _history(state.ledger)
    head_attempt = history.head.attempt if history.head else 0
    if attempt is None:
        attempt = head_attempt
    local = (history.attempt if attempt == head_attempt and history.head else
             tuple(item for item in rows if item.attempt == attempt))
    kind, index = _RECORDED_PROOF_FIELDS[check]
    canceled = history.canceled
    if check == Check.ABANDON and canceled is not None and canceled.attempt == attempt:
        return next((item.data[-1] for item in reversed(local)
                     if item.kind == "rescission" and item.data[0] == canceled.digest), None)
    row = next((item for item in reversed(local) if item.kind == kind
                and (role is None or item.data[0] == role)), None)
    if kind == Phase.SELECTED:
        intent = state.container.phase_intent
        if intent is not None and intent.kind == kind and intent.attempt == attempt:
            row = intent
        if row is not None and row.data[0] != check:
            return None
    if check == Check.RELEASE and row is not None and row.data[-1] != allocation:
        raise _ProofRefused("recorded_proof_scope_mismatch")
    if check == Check.REMOVE and row is not None and row.data[1] != generation:
        raise _ProofRefused("recorded_proof_scope_mismatch")
    if check == Check.DISPOSE:
        # An unbound disposition concerns the retired generation and is
        # recorded under attempt zero, even during an active attempt.
        if attempt == head_attempt and dict(_bound(history)).get(role) != generation:
            attempt = 0
            row = None
        if row is not None and row.data[1] == generation and row.data[-2] == incident:
            return row.data[index]
        return next((entry[-1] for entry in reversed(state.owner_dispositions)
                     if entry[0] == attempt and entry[1:3] == (role, generation)
                     and entry[-2] == incident), None)
    if check == Check.REREGISTER and row is not None:
        # A replacement at a new location needs a new authorization, even
        # when the release and its attempt are the same.
        bindings = {binding.role: binding for binding in _prepared(history, row.attempt).data[1]}
        bindings.update((binding.role, binding) for binding in row.data[1])
        if any(not _aid_location(_directory(state, role), bindings[role]) for role in PERSISTENT_ROLES):
            return None
    return row.data[index] if row is not None else None


def _checked_proof(state: State, evidence: Evidence | None, check: Check,
                   role: str | None = None, generation: int | None = None, incident: str = "",
                   *, allocation: tuple | None = None, selection: SelectionScope | None = None) -> str:
    attempt = None
    if check == Check.ABANDON:
        history = _history(state.ledger)
        action_scope = history.canceled or history.head
        if action_scope is None:
            return ""
        attempt = action_scope.attempt
    digest = _proof(state, evidence, check, role, generation, incident, allocation=allocation,
                    selection=selection, attempt=attempt)
    if not digest:
        return ""
    recorded_attempt = selection.attempt if selection is not None else attempt
    recorded = _recorded_proof(state, check, role, generation, incident, allocation,
                               attempt=recorded_attempt)
    if recorded is not None:
        if digest != recorded:
            return ""
        used = _proof_use.get()
        if used is not None:
            origin = Actor.OWNER_TOOL if check in _OWNER_CHECKS else Actor.SUPERVISOR
            used.append(Attestation(check, origin, digest, role, generation, incident, allocation,
                                    selection, attempt))
    return digest


def _slot(state: State, role: str | None) -> Scratch:
    for slot in state.scratches:
        if slot.role == role:
            return slot
    raise Refused("unknown_scratch_role")


def _put_slot(state: State, slot: Scratch) -> State:
    return replace(state, scratches=tuple(slot if old.role == slot.role else old
                                          for old in state.scratches))


def _current_set(slots: tuple[Scratch, ...]) -> tuple[tuple[str, int], ...]:
    return tuple((slot.role, slot.current) for slot in slots if slot.current is not None)


def _directory(state: State, role: str) -> Directory | None:
    if role not in PERSISTENT_ROLES:
        return _slot(state, role).directory
    return next((directory for directory in state.container.directories
                 if directory.role == role), None)


def _put_directory(state: State, directory: Directory) -> State:
    if directory.role not in PERSISTENT_ROLES:
        slot = _slot(state, directory.role)
        return _put_slot(state, replace(slot, directory=directory))
    directories = tuple(directory if old.role == directory.role else old
                        for old in state.container.directories)
    return replace(state, container=replace(state.container, directories=directories))


def _usable(directory: Directory | None) -> bool:
    return bool(directory and directory.filesystem and directory.protection
                and directory.protection_identity and directory.inode > 0)


def _aid_location(directory: Directory | None, binding: Binding) -> bool:
    return (_usable(directory) and directory.inode == binding.inode
            and directory.filesystem == binding.filesystem
            and directory.protection == binding.protection
            and directory.protection_identity == binding.protection_identity
            and directory.system_identifier == binding.system_identifier
            and directory.inode_generation == binding.inode_generation
            and 0 <= binding.inode_generation < 2**32)


def _aid(binding: Binding) -> tuple:
    return (AID_SCHEMA, binding.filesystem, binding.protection, binding.protection_identity,
            binding.inode, binding.inode_generation, binding.nonce, binding.system_identifier)


def _same_object(state: State, directory: Directory, object_id: str, session: int) -> bool:
    # A held descriptor authorizes registration only in its own session.
    return (bool(directory.object_id) and directory.object_id == object_id
            and state.descriptor_session == session)


def _binding_problem(state: State, directory: Directory | None, binding: Binding,
                     history: History, *, rescinding: bool = False) -> str | None:
    if not _aid_location(directory, binding):
        return "directory_continuity_unproved"
    if binding in history.registrations:
        if not _registered(directory, binding):
            return "registered_nonce_missing_or_unverified"
        return None

    intent = _registration_intent(history, binding)
    if intent is None and (directory.final or directory.temporary):
        return "nonce_present_without_registration_intent"
    object_id, session = intent.data[2:] if intent else (binding.object_id, binding.descriptor_session)
    if state.descriptor_session == session and (not directory.object_id or directory.object_id != object_id):
        return "registration_descriptor_required"
    # An exact rescission checks the bound location and nonce state without
    # using the descriptor to authorize registration.
    if rescinding and intent is None:
        return None
    if not directory.object_id:
        return "registration_descriptor_required"
    if state.descriptor_session != session:
        if binding.role in PERSISTENT_ROLES:
            if not state.resume_interrupted_nonce_registration:
                return "interrupted_registration_descriptor_lost"
        elif intent is not None:
            return "interrupted_scratch_registration_descriptor_lost"
    return None


def _bindings(state: State, evidence: Evidence, history: History,
              roles: tuple[str, ...], *, reuse: bool = True) -> tuple[Binding, ...]:
    result = []
    for role in roles:
        directory = _directory(state, role)
        _require(_usable(directory) and 0 <= directory.inode_generation < 2**32,
                 "directory_continuity_unproved")
        previous = next((b for b in reversed(history.registrations)
                         if b.role == role and _aid_location(directory, b)), None)
        if reuse and previous is not None:
            _require(_registered(directory, previous), "registered_nonce_missing_or_unverified")
            result.append(previous)
            continue
        _require(bool(directory.object_id) and previous is None
                 and not directory.final and not directory.temporary,
                 "fresh_directory_required")
        nonce = next((value for name, value in evidence.nonces if name == role), "")
        _require(len(nonce) == 64 and all(char in "0123456789abcdef" for char in nonce)
                 and all(binding.nonce != nonce for binding in (*history.registrations, *result)),
                 "fresh_registration_nonce_required")
        result.append(Binding(role, directory.protection, directory.filesystem,
                              directory.inode, directory.object_id, nonce, directory.system_identifier,
                              directory.inode_generation, state.descriptor_session,
                              directory.protection_identity))
    return tuple(result)


def _registered(directory: Directory, binding: Binding) -> bool:
    return directory.final == binding.nonce and not directory.temporary


def _registration_intent(history: History, binding: Binding) -> Record | None:
    intent = history.scratch_fact("nonce_registration_intent", binding.role)
    return intent if intent is not None and intent.data[1] == binding.nonce else None


def _nonce_step(state: State, evidence: Evidence | None, history: History,
                attempt: int, binding: Binding) -> Decision:
    directory = _directory(state, binding.role)
    intent = _registration_intent(history, binding)
    if intent is None:
        if not _has(state, evidence, Check.PREPARE):
            return _hold("registration_preflight_revalidation_required")
        return _continue(state, "begin_nonce_registration", _append(
            state, "nonce_registration_intent", attempt, binding.role, binding.nonce,
            directory.object_id, state.descriptor_session), binding.role)
    if directory.final and not _registered(directory, binding):
        return _hold("unexpected_nonce_file")
    if directory.temporary not in ("", "partial", binding.nonce):
        return _hold("unexpected_nonce_temporary")
    if not _same_object(state, directory, *intent.data[2:]):
        # The allocation check already fenced same-session changes and required
        # OD-7 plus the full captured location for a new persistent descriptor.
        if not _has(state, evidence, Check.PREPARE):
            return _hold("registration_preflight_revalidation_required")
        return _continue(state, "resume_nonce_registration", replace(_append(
            state, "nonce_registration_intent", attempt, binding.role, binding.nonce,
            directory.object_id, state.descriptor_session), nonce_sync=None), binding.role)
    local = state.nonce_sync
    if local is None or local.binding != binding:
        local = NonceSync(binding)
    if directory.final:
        if not local.file:
            return _continue(state, "sync_visible_nonce", replace(
                state, nonce_sync=replace(local, file=True)), binding.role)
        if not local.directory:
            return _continue(state, "sync_nonce_directory", replace(
                state, nonce_sync=replace(local, directory=True)), binding.role)
        return _continue(state, "mark_registered", replace(
            _append(state, "registered", attempt, binding), nonce_sync=None), binding.role)
    if directory.temporary == "partial":
        return _continue(state, "remove_partial_nonce_temporary", replace(_put_directory(
            state, replace(directory, temporary="")), nonce_sync=None), binding.role)
    if not directory.temporary:
        return _continue(state, "write_nonce_temporary", replace(_put_directory(
            state, replace(directory, temporary=binding.nonce)), nonce_sync=None), binding.role)
    if not local.temporary:
        return _continue(state, "sync_nonce_temporary", replace(
            state, nonce_sync=replace(local, temporary=True)), binding.role)
    return _continue(state, "rename_nonce", replace(_put_directory(
        state, replace(directory, temporary="", final=binding.nonce)), nonce_sync=None), binding.role)


def _set_generation(slot: Scratch, generation: Generation) -> Scratch:
    return replace(slot, generations=tuple(
        generation if previous.number == generation.number else previous
        for previous in slot.generations))


def _generation(slot: Scratch, number: int | None) -> Generation | None:
    if number is None or not 1 <= number <= len(slot.generations):
        return None
    return slot.generations[number - 1]


def _request(row: Record) -> Request:
    return Request(*row.data[1:])


def _open_generation(state: State, slot: Scratch, evidence: Evidence | None) -> Decision:
    if slot.opening is None:
        number = slot.generation_serial
        filesystem = next((fs for role, gen, fs in evidence.filesystem_ids
                           if (role, gen) == (slot.role, number)), "") if evidence and evidence.state == state else ""
        if not filesystem or any(item.filesystem == filesystem for other in state.scratches
                                 for item in other.generations) or any(
                                     item.filesystem == filesystem for item in state.container.directories):
            return _hold("fresh_reservation_filesystem_required")
        after = replace(slot, opening=(number, state.boot), generation_serial=number + 1,
                        generations=(*slot.generations, Generation(number, filesystem=filesystem)))
        return _continue(state, "reserve_generation", _put_slot(state, after), slot.role)
    number, boot = slot.opening
    generation = _generation(slot, number)
    assert generation is not None
    if boot != state.boot or slot.interrupted_open:
        reason = "restart" if boot != state.boot else "abandoned-open"
        after = _set_generation(slot, replace(generation, retired_by=reason))
        return _continue(state, "retire_interrupted_open", _put_slot(
            state, replace(after, opening=None, open_intent=False, interrupted_open=False)), slot.role)
    if generation.tainted:
        return _hold("opening_generation_tainted")
    if not slot.open_intent:
        return _continue(state, "record_open_intent", _put_slot(
            state, replace(slot, open_intent=True)), slot.role)
    if slot.mapping is None:
        return _continue(state, "open_mapping", None, slot.role)
    if slot.mapping != number or not _usable(slot.directory):
        return _hold("unpublished_mapping_unverified")
    return _continue(state, "publish_generation", _put_slot(
        state, replace(slot, current=number, opening=None, open_intent=False)), slot.role)


def _role_ready(slot: Scratch) -> bool:
    current = _generation(slot, slot.current)
    return (current is not None and not current.tainted and slot.mapping == slot.current
            and _usable(slot.directory) and slot.directory.role == slot.role
            and slot.directory.protection == "plain-ephemeral")


def _readiness(state: State) -> tuple[BootId, tuple[tuple[str, int], ...]]:
    return state.boot, _current_set(state.scratches)


def _persistent_ready(state: State) -> bool:
    directories = state.container.directories
    return (tuple(item.role for item in directories) == PERSISTENT_ROLES
            and all(_usable(item) and item.protection == "luks2" for item in directories)
            and len({(item.filesystem, item.protection_identity) for item in directories}) == 1
            and len({item.inode for item in directories}) == len(directories))


def _host_ready(state: State) -> bool:
    mounted = tuple(slot.directory for slot in state.scratches if slot.directory is not None)
    filesystems = {item.filesystem for item in mounted}
    return (state.readiness == _readiness(state) and all(_role_ready(slot) for slot in state.scratches)
            and len(filesystems) == len(mounted)
            and filesystems.isdisjoint(item.filesystem for item in state.container.directories))


def _boot(state: State, evidence: Evidence | None) -> Decision:
    for slot in state.scratches:
        if slot.current is not None and slot.mapping != slot.current:
            generation = _generation(slot, slot.current)
            assert generation is not None
            after = _set_generation(slot, replace(generation, retired_by="restart"))
            return _continue(state, "record_restart_retirement", _put_slot(
                state, replace(after, current=None)), slot.role)
    for slot in state.scratches:
        if slot.current is None:
            return _open_generation(state, slot, evidence)
    if not _persistent_ready(state) or not all(_role_ready(slot) for slot in state.scratches):
        return _hold("boot_generation_unverified")
    return _continue(state, "publish_readiness", replace(
        state, readiness=_readiness(state), booting=False))


def _taint_incident(state: State, role: str | None, number: int | None) -> str:
    assert state.policy_log is not None
    return next((row.data[0] for row in reversed(state.policy_log.records)
                 if row.kind == "policy_taint_observed" and (role, number) in row.data[1]), "")


def _observed_taints(state: State) -> frozenset[tuple[str, int]]:
    assert state.policy_log is not None
    return frozenset(ref for row in state.policy_log.records if row.kind == "policy_taint_observed"
                     for ref in row.data[1])


def _pending_supervisor_incident(state: State) -> Record | None:
    assert state.policy_log is not None
    return next((row for row in state.policy_log.records
                 if row.kind == "policy_taint_observed" and len(row.data) == 4
                 and row.data[3] == Actor.SUPERVISOR.value
                 and row.digest not in state.policy_projected), None)


def _policy_step(state: State, evidence: Evidence | None) -> Decision | None:
    pending = _pending_supervisor_incident(state)
    if pending is not None:
        return _hold("supervisor_policy_incident_awaiting_owner_projection")
    if not state.policy_uncertain:
        return _hold("policy_continuity_record_missing") if state.policy_guard else None
    assert state.policy_log is not None
    witness = next((row for row in state.policy_log.records if row.kind == "policy_taint_observed"
                    and row.data[0] == state.policy_incident), None)
    if witness is not None and witness.data[1] != state.policy_uncertain:
        return _hold("policy_incident_scope_mismatch")
    if witness is None:
        if not state.policy_guard:
            return _hold("policy_continuity_record_missing")
        if not _has(state, evidence, Check.POLICY, incident=state.policy_incident):
            return _hold("host_policy_continuity_unknown")
        return _continue(state, "record_policy_witness", _append(
            state, "policy_taint_observed", 0, state.policy_incident, state.policy_uncertain,
            _checked_proof(state, evidence, Check.POLICY, incident=state.policy_incident), policy=True))
    for role, number in state.policy_uncertain:
        slot = _slot(state, role)
        generation = _generation(slot, number)
        if generation is None:
            return _hold("taint_generation_unverified")
        if not generation.tainted:
            if not state.policy_guard:
                return _hold("taint_manifest_field_missing")
            after = _set_generation(slot, replace(generation, tainted=True))
            return _continue(state, "persist_generation_taint", _put_slot(state, after), role)
    if state.policy_guard:
        projected = state.policy_projected
        if witness.digest not in projected:
            projected = (*projected, witness.digest)
        return _continue(state, "clear_policy_guard", replace(
            state, policy_guard=False, policy_projected=projected))
    return _continue(state, "finish_policy_invalidation", replace(state, policy_uncertain=(), policy_incident=""))


@lru_cache(maxsize=16384)
def _loss_or_restore(state: State) -> str | None:
    if state.restore_serial != len(state.restore_events):
        return "restore_history_missing"
    if state.restore_events:
        return "owner_restore_pending_provenance"
    if state.ledger is None or not _valid_chain(state.ledger):
        return "ledger_missing_or_chain_broken"
    if not _valid_chain(state.policy_log):
        return "policy_history_missing"
    if state.policy_projected and not set(state.policy_projected).issubset(
        row.digest for row in state.policy_log.records if row.kind == "policy_taint_observed"
    ):
        return "projected_policy_witness_missing"
    if tuple(slot.role for slot in state.scratches) != state.scratch_roles:
        return "scratch_role_set_missing_or_mismatched"
    residue = {attempt for attempt, _ in state.container.capture_residue}
    residue.update(attempt for slot in state.scratches for attempt in slot.capture_staging)
    if (residue or state.container.migration_writes) and (reason := _attempt_trace_loss(state, residue)):
        return reason
    if reason := _phase_intent_loss(state):
        return reason
    observed = _observed_taints(state)
    pending = _pending_supervisor_incident(state)
    unprojected = pending.data[1] if pending is not None else ()
    expected_requests = {_request(row) for row in state.ledger.records if row.kind == "retirement_request"}
    if any((row.attempt, *row.data) not in state.owner_dispositions
           for row in state.ledger.records if row.kind == "owner_disposition"):
        return "owner_disposition_record_missing"
    if state.owner_dispositions:
        prepared = {row.attempt: row for row in state.ledger.records if row.kind == Phase.PREPARED}
        digests = {row.digest: row for row in state.ledger.records}
        for attempt, role, number, _, request, removal, _, _ in state.owner_dispositions:
            if not attempt:
                continue
            request_row = digests.get(request)
            removal_row = digests.get(removal)
            if (attempt not in prepared or (role, number) not in prepared[attempt].data[0]
                    or request and (request_row is None or request_row.kind != "retirement_request"
                                    or request_row.attempt != attempt or request_row.data[:1] != (role,)
                                    or _request(request_row).generation != number)
                    or removal != "mapping-unavailable" and (
                        removal_row is None or removal_row.kind != "scratch_paths_removed"
                        or removal_row.attempt != attempt or removal_row.data[:2] != (role, number))):
                return "owner_disposition_authorization_missing"
    for slot in state.scratches:
        if slot.request is not None and (slot.request.role != slot.role or slot.request not in expected_requests):
            return "retirement_request_binding_mismatch"
        if any(completion.request not in expected_requests for completion in slot.completions):
            return "completed_request_authorization_missing"
        if tuple(g.number for g in slot.generations) != tuple(range(1, slot.generation_serial)):
            return "generation_history_missing"
        if slot.current is not None:
            current = _generation(slot, slot.current)
            if current is None or current.retired_by:
                return "current_generation_unverified"
        if slot.opening is not None:
            opening = _generation(slot, slot.opening[0])
            if opening is None or opening.retired_by or slot.current is not None:
                return "opening_generation_unverified"
        for generation in slot.generations:
            if not generation.filesystem:
                return "generation_filesystem_missing"
            ref = (slot.role, generation.number)
            incomplete = ref in unprojected or state.policy_guard and ref in state.policy_uncertain
            if ref in observed and not generation.tainted and not incomplete:
                return "taint_manifest_field_missing"
            if generation.tainted and ref not in observed:
                return "taint_witness_missing"
            if generation.close_request != dict(slot.close_intents).get(generation.number, ""):
                return "close_intent_field_missing"
            if (generation.number != slot.current and not generation.retired_by
                    and (slot.opening is None or slot.opening[0] != generation.number)):
                return "generation_disposition_missing"
            if generation.retired_by and generation.retired_by not in RETIREMENTS:
                return "unknown_retirement_reason"
            if generation.retired_by == "rekey" and not any(
                c.request.generation == generation.number
                and generation.close_request == c.request.identity
                and generation.filesystem == c.request.filesystem
                for c in slot.completions
            ):
                return "retirement_completion_missing"
    return None


def _attempt_trace_loss(state: State, capture_attempts: set[int]) -> str | None:
    assert state.ledger is not None
    try:
        history = _history(state.ledger)
    except Refused as error:
        return str(error)
    effective = {row.attempt for row in history.phases if row.kind == Phase.PREPARED}
    by_attempt = {(row.attempt, row.kind): row for row in state.ledger.records if row.attempt in effective}
    for attempt in capture_attempts:
        prepared = by_attempt.get((attempt, Phase.PREPARED))
        settled = by_attempt.get((attempt, "prepared_settled"))
        inventory = by_attempt.get((attempt, "inventory"))
        reader = by_attempt.get((attempt, "reader_authorized"))
        if (prepared is None or settled is None or inventory is None or reader is None
                or settled.data != (prepared.digest,) or inventory.data != (prepared.digest, prepared.data[0])
                or reader.data[0] != prepared.digest):
            return "capture_residue_without_authorization"
    for attempt in state.container.migration_writes or ():
        started = by_attempt.get((attempt, Phase.STARTED))
        settled = by_attempt.get((attempt, "migration_started_settled"))
        write = by_attempt.get((attempt, "migration_write"))
        if (started is None or settled is None or write is None
                or settled.data != (started.digest,) or write.data[0] != started.digest):
            return "migration_write_without_authorization"
    return None


_INTENT_PHASES = (Phase.STARTED, Phase.SELECTED)
_INTENT_ACTIONS = (Action.START, Action.ABANDON, Action.FORWARD, Action.CORRECTED)


def _phase_intent_loss(state: State) -> str | None:
    ledger = state.ledger
    assert ledger is not None
    container = state.container
    intent = container.phase_intent
    tip = ledger.records[-1] if ledger.records else None
    if intent is not None:
        if ledger.tail != intent.previous and tip != intent:
            return "phase_intent_prefix_unproved"
    elif tip is not None and tip.kind in _INTENT_PHASES and container.authority not in (None, tip.digest):
        # A raw append needs the pending authority intent. Once authority
        # projects, its ordinary digest is the witness instead.
        previous = next((row for row in reversed(ledger.records[:-1])
                         if row.attempt == tip.attempt and row.kind in (Phase.PREPARED, Phase.STARTED)), None)
        if previous is not None and container.authority == previous.digest:
            return "phase_intent_missing_after_append"
    return None


def _publish_phase_intent(state: State, kind: Phase, attempt: int, *data) -> State:
    assert state.ledger is not None and state.container.phase_intent is None
    intent = _record(kind, attempt, data, state.ledger.tail)
    return replace(state, container=replace(state.container, phase_intent=intent))


def _written_selection(row: Record | None) -> bool:
    return (row is not None and row.kind == Phase.SELECTED
            and row.data[0] in (Check.FORWARD, Check.CORRECTED))


def _selection_scope(history: History, check: Check, role: str, attempt: int,
                     started_digest: str) -> SelectionScope | None:
    started = history.fact(Phase.STARTED)
    write = history.fact("migration_write")
    expected_role = "stage" if check == Check.CORRECTED else "live"
    if (started is None or write is None or started.attempt != attempt or write.attempt != attempt
            or started.digest != started_digest or write.data[0] != started_digest
            or role != expected_role):
        return None
    binding = next(binding for binding in _prepared(history, attempt).data[1] if binding.role == role)
    return SelectionScope(attempt, write.digest, _aid(binding))


def _written_selection_proofs(state: State, evidence: Evidence | None, history: History,
                              row: Record) -> tuple[str, ...]:
    kind, role, started_digest, _ = row.data
    check = Check(kind)
    scope = _selection_scope(history, check, role, row.attempt, started_digest)
    if scope is None:
        return ()
    current = _checked_proof(state, evidence, check, selection=scope)
    if not current:
        return ()
    if check == Check.FORWARD:
        return (current,)
    exchange = history.fact("exchange")
    retained = history.fact("retain_original")
    settled = history.fact("original_retention_settled")
    if (exchange is None or retained is None or settled is None
            or exchange.data[0] != started_digest or retained.data[0] != started_digest
            or settled.data != (started_digest,) or state.container.retained_intent != row.attempt):
        return ()
    move = _checked_proof(state, evidence, Check.EXCHANGE, selection=scope)
    original = _checked_proof(state, evidence, Check.RETAIN, selection=scope)
    guard = _checked_proof(state, evidence, Check.FORENSIC_GUARD, selection=scope)
    if not (move and original and guard):
        return ()
    return (current, move, original, guard)


def _phase_intent_proved(state: State, evidence: Evidence | None) -> bool:
    intent = state.container.phase_intent
    if intent is None:
        return False
    if intent.kind == Phase.STARTED:
        return _has(state, evidence, Check.IMAGE)
    return _has(state, evidence, Check(intent.data[0]))


def _release_projection_proved(state: State, evidence: Evidence | None, row: Record | None) -> bool:
    if row is None or row.kind != Phase.RELEASED:
        return False
    return _has(state, evidence, Check.RELEASE, allocation=row.data[-1])


def _complete_phase_intent(state: State, head: Record, evidence: Evidence) -> Decision:
    intent = state.container.phase_intent
    assert intent is not None and state.ledger is not None
    if intent.attempt != head.attempt or not _has_active_fences(state, head):
        return _hold("phase_intent_prefix_unproved")
    proofs = ()
    if _written_selection(intent):
        proofs = _written_selection_proofs(state, evidence, _history(state.ledger), intent)
        proved = bool(proofs)
    else:
        proved = _phase_intent_proved(state, evidence)
    if not proved:
        return _hold("phase_intent_revalidation_required")
    return _continue(state, "append_phase_intent", replace(
        state, ledger=Ledger((*state.ledger.records, intent), intent.digest)), selection_proofs=proofs)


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
            if (not _host_ready(state) or any(slot.request for slot in state.scratches)
                    or any((state.container.authority, state.container.journal,
                            state.container.stage_marker, state.container.retained_intent))
                    or any(g.tainted and g.number not in _resolved(state, slot.role)
                           for slot in state.scratches for g in slot.generations)):
                return _hold("pending_owner_line_and_clean_host_required")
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
            return _hold("J_missing_after_A" if container.authority == head.digest else "prepared_journal_missing_or_stale")
        if container.authority != head.digest:
            if container.stage_marker is not None:
                return _hold("prepared_authority_missing_after_stage_fence")
            return _continue(state, "project_prepared_authority", replace(
                state, container=replace(container, authority=head.digest)), reason="L+J_before_A_exact_reconciliation")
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
    release_aid = _aid(_selected_binding(history)) if release else None
    if release and head.data[-1] != release_aid:
        return _hold("release_revalidation_required")
    settled = history.fact(head.kind + "_settled")
    if settled and (settled.data != (head.digest,) or container.authority != head.digest):
        return _hold("settled_phase_authority_missing_or_stale")
    if container.authority == previous_digest:
        if container.journal != previous_digest or container.stage_marker != head.attempt:
            return _hold("phase_fence_missing_or_stale")
        if release and not _release_projection_proved(state, evidence, head):
            return _hold("release_revalidation_required")
        proofs = ()
        if head.kind == Phase.SELECTED and container.phase_intent != head:
            return _hold("phase_intent_prefix_unproved")
        if _written_selection(head):
            proofs = _written_selection_proofs(state, evidence, history, head)
            if not proofs:
                return _hold("selection_revalidation_required")
        elif head.kind == Phase.SELECTED and not _phase_intent_proved(state, evidence):
            return _hold("selection_revalidation_required")
        if head.kind == Phase.STARTED and not _has(state, evidence, Check.IMAGE):
            return _hold("image_revalidation_required")
        remaining_intent = None if container.phase_intent == head else container.phase_intent
        return _continue(state, "project_" + head.kind + "_authority", replace(
            state, container=replace(container, authority=head.digest, phase_intent=remaining_intent)),
            selection_proofs=proofs)
    if container.authority != head.digest:
        return _hold("phase_authority_missing_or_stale")
    if release:
        if (container.journal not in (None, previous_digest)
                or container.stage_marker not in (None, head.attempt)):
            return _hold("release_fence_mismatch")
        if not _has(state, evidence, Check.RELEASE, allocation=release_aid):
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


def _selected_binding(history: History) -> Binding:
    selection = history.fact(Phase.SELECTED)
    assert selection is not None
    return next(binding for binding in _prepared(history, selection.attempt).data[1]
                if binding.role == selection.data[1])


def _bound(history: History) -> tuple[tuple[str, int], ...]:
    return _prepared(history, history.head.attempt).data[0] if history.head else ()


def _has_active_fences(state: State, head: Record) -> bool:
    return (state.container.authority == state.container.journal == head.digest
            and state.container.stage_marker == head.attempt)


def _released(state: State, history: History) -> bool:
    head = history.head
    settled = history.fact("released_settled")
    return bool(head and head.kind == Phase.RELEASED and settled and history.canceled is None
                and settled.data == (head.digest,) and state.container.authority == head.digest
                and state.container.journal is None and state.container.stage_marker is None)


def _allocation_check(state: State, history: History, *, moved: bool = False,
                      replacing: tuple[str, ...] = (), rescinding: bool = False) -> str | None:
    head = history.head
    if head is None:
        return None
    generations, bindings = _prepared(history, head.attempt).data
    if history.fact("original_retention_settled"):
        if state.container.retained_intent != head.attempt:
            return "retained_original_intent_missing"
    elif state.container.retained_intent is not None and not history.fact("retain_original"):
        return "unexpected_retained_original_intent"
    registration = history.fact("re_registration")
    replacements = {b.role: b for b in registration.data[1]} if registration else {}
    if head.kind == Phase.RELEASED:
        selected = _selected_binding(history)
        if (selected.role in replacements
                or not _aid_location(_directory(state, "live"), selected)):
            return "selected_live_allocation_unproved"
    exchanged = moved or history.fact("exchange") is not None
    for binding in bindings:
        role = binding.role
        if role in replacing:
            continue
        binding = replacements.get(role, binding)
        if role not in PERSISTENT_ROLES:
            slot = _slot(state, role)
            number = dict(generations)[role]
            generation = _generation(slot, number)
            if slot.current != number or (
                slot.mapping is None and generation is not None and generation.close_request
            ):
                continue
        if exchanged and role in ("live", "stage"):
            role = "stage" if role == "live" else "live"
        directory = _directory(state, role)
        problem = _binding_problem(state, directory, binding, history, rescinding=rescinding)
        if problem:
            return problem
    return None


def _exchange_window(history: History) -> bool:
    return (history.head is not None and history.head.kind == Phase.STARTED
            and history.fact("original_retention_settled") is not None
            and history.fact("exchange") is None)


def _observed_move(state: State, history: History) -> bool:
    _, bindings = _prepared(history, history.head.attempt).data
    return all(_aid_location(_directory(state, "stage" if binding.role == "live" else "live"), binding)
               for binding in bindings if binding.role in ("live", "stage"))


def _resolved(state: State, role: str) -> set[int]:
    assert state.ledger is not None and state.policy_log is not None
    return {number for _, name, number, *_ in state.owner_dispositions if name == role}


def _fresh_generation(slot: Scratch, after: int, boot: BootId,
                      ready: tuple[BootId, tuple[tuple[str, int], ...]] | None,
                      resolved: set[int]) -> bool:
    current = _generation(slot, slot.current)
    return (current is not None and current.number > after and not current.retired_by
            and not current.tainted and slot.mapping == current.number
            and ready is not None and ready[0] == boot
            and (slot.role, current.number) in ready[1]
            and all(g.retired_by in ("restart", "abandoned-open")
                    and (not g.tainted or g.number in resolved)
                    for g in slot.generations[after:current.number - 1]))


def _finished(history: History, role: str) -> bool:
    return bool(history.scratch_fact("retirement_ack", role)
                or history.scratch_fact("owner_disposition", role))


def _closed_all(state: State, history: History) -> bool:
    return all(_finished(history, role) and _slot(state, role).request is None
               for role, _ in _bound(history))


def _retirement(state: State, history: History, slot: Scratch, number: int,
                evidence: Evidence | None) -> Decision | None:
    head = history.head
    assert head is not None
    role = slot.role
    generation = _generation(slot, number)
    if generation is None:
        return _hold("bound_generation_missing")
    authorization = history.scratch_fact("retirement_request", role)
    completion = None
    if authorization:
        request = _request(authorization)
        removal = history.scratch_fact("scratch_paths_removed", role)
        assert state.enrollment is not None
        if (removal is None or request.removal_digest != removal.digest
                or request.enrollment != state.enrollment.identity
                or request.role != role or request.generation != number
                or request.filesystem != generation.filesystem
                or request.attempt != head.attempt or slot.request not in (None, request)):
            return _hold("retirement_request_binding_mismatch")
        completion = next((entry for entry in slot.completions if entry.request == request), None)
    elif slot.request is not None:
        return _hold("unexpected_retirement_request")

    if _finished(history, role):
        if slot.request is not None:
            return _continue(state, "remove_acknowledged_request", _put_slot(
                state, replace(slot, request=None)), role)
        return None
    # Taint has its own proof requirement even if close attribution exists.
    if generation.tainted or (generation.retired_by and not completion):
        return _hold("bound_scratch_requires_explicit_disposition")
    if authorization is None:
        return None
    if completion:
        if slot.request is None:
            return _hold("unacknowledged_request_missing")
        if slot.current is None:
            if not _has(state, evidence, Check.OWNER_CLOSE):
                return _hold("successor_owner_proof_required")
            return _open_generation(state, slot, evidence)
        if (not _host_ready(state)
                or not _fresh_generation(slot, number, state.boot, state.readiness, _resolved(state, role))):
            return _hold("successor_lineage_or_readiness_unverified")
        return Decision(Outcome.PROCEED, "awaiting_explicit_successor_adoption")
    if slot.request is None:
        if generation.close_request or slot.mapping != number:
            return _hold("retirement_request_missing_after_close_intent")
        return _continue(state, "publish_retirement_request", _put_slot(
            state, replace(slot, request=request)), role)
    if not generation.close_request:
        if slot.mapping != number:
            return _hold("unattributed_mapping_loss")
        if not all(_role_ready(other) for other in state.scratches):
            return _hold("close_readiness_unverified")
        if any(other.role != role and other.current is not None and dict(other.close_intents).get(other.current)
               for other in state.scratches):
            return _hold("other_owner_close_in_progress")
        if not _has(state, evidence, Check.OWNER_CLOSE, role, number):
            return _hold("owner_close_revalidation_required")
        return Decision(Outcome.PROCEED, "awaiting_explicit_owner_close")
    if generation.close_request != request.identity:
        return _hold("close_intent_binding_mismatch")
    if not _has(state, evidence, Check.OWNER_CLOSE, role, number):
        return _hold("owner_close_revalidation_required")
    if slot.mapping == number:
        if not _role_ready(slot):
            return _hold("close_readiness_unverified")
        return _continue(state, "close_requested_mapping", _put_slot(
            state, replace(slot, mapping=None, directory=None)), role)
    if (slot.mapping is not None or slot.current != number
            or not _has(state, evidence, Check.CLOSE_RESULT, role, number)):
        return _hold("closed_mapping_identity_unverified")
    after = _set_generation(slot, replace(generation, retired_by="rekey"))
    return _continue(state, "record_request_completion", _put_slot(state, replace(
        after, current=None, completions=(*slot.completions, Completion(request, state.boot)))), role)


def reconcile(state: State, evidence: Evidence | None = None) -> Decision:
    """Classify one locked observation and bind a supervisor effect to that acquisition."""
    used: list[Attestation] = []
    token = _proof_use.set(used)
    try:
        decision = _reconcile(state, evidence)
    except _ProofRefused as error:
        return _hold(str(error))
    finally:
        _proof_use.reset(token)
    if decision.step is not None and used:
        decision = replace(decision, step=replace(decision.step, recorded_proofs=tuple(dict.fromkeys(used))))
    if (decision.step is not None and decision.step.actor == Actor.SUPERVISOR
            and _lifecycle_held(state, evidence, Actor.SUPERVISOR)):
        return replace(decision, step=replace(decision.step, lifecycle_session=evidence.lifecycle_session))
    return decision


def _reconcile(state: State, evidence: Evidence | None, *, rescinding: bool = False) -> Decision:
    """Plan at most one attributed recovery effect before the caller re-reads."""
    if state.policy_sample is not None:
        if not _valid_chain(state.policy_log):
            return _hold("policy_history_missing")
        if not _lifecycle_held(state, evidence, Actor.SUPERVISOR):
            return _hold("supervisor_lifecycle_lock_required")
        return _continue(state, "record_policy_witness", replace(
            _append(state, "policy_taint_observed", 0, *state.policy_sample,
                    Actor.SUPERVISOR.value, policy=True), policy_sample=None, nonce_sync=None))
    reason = _loss_or_restore(state)
    if reason:
        return _hold(reason)
    if not (_lifecycle_held(state, evidence, Actor.SUPERVISOR)
            or _lifecycle_held(state, evidence, Actor.OWNER_TOOL)):
        return _hold("lifecycle_lock_required")
    policy = _policy_step(state, evidence)
    if policy is not None:
        return policy
    if evidence.lifecycle_lock is LockMode.SHARED and not evidence.policy_sample_clean:
        return _hold("current_clean_policy_sample_required")
    for attempt, role, number, tainted, request, removal, incident, proof in state.owner_dispositions:
        if attempt and not any(row.kind == "owner_disposition" and row.attempt == attempt
                               and row.data[:2] == (role, number) for row in state.ledger.records):
            enrollment = _enrollment(state, evidence)
            if enrollment is not None:
                return enrollment
            try:
                history = _history(state.ledger)
            except Refused as error:
                return _hold(str(error))
            head = history.head
            if (head is None or head.attempt != attempt
                    or head.kind not in (Phase.PREPARED, Phase.STARTED, Phase.SELECTED)):
                return _hold("owner_disposition_authorization_missing")
            settled = history.fact(head.kind + "_settled")
            if settled is None or settled.data != (head.digest,):
                return _hold("owner_disposition_authorization_missing")
            if not _has_active_fences(state, head):
                return _hold("owner_disposition_fence_missing_or_stale")
            return _continue(state, "project_owner_disposition", _append(
                state, "owner_disposition", attempt, role, number, tainted, request, removal, incident, proof), role)
    if state.booting:
        if not _has(state, evidence, Check.OWNER_CLOSE):
            return _hold("boot_owner_proof_required")
        return _boot(state, evidence)

    if not _persistent_ready(state):
        return _hold("persistent_allocation_not_ready")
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
    exchange_window = _exchange_window(history)
    moved = exchange_window and _observed_move(state, history)
    reason = _allocation_check(state, history, moved=moved, rescinding=rescinding)
    if reason == "interrupted_registration_descriptor_lost" and _rescission_prefix(state, history):
        reason = (_allocation_check(state, history, rescinding=True)
                  or "interrupted_registration_requires_rescission")
    if reason:
        return _hold(reason)

    if moved and any(g.tainted and g.number == slot.mapping
                     for slot in state.scratches for g in slot.generations):
        return _hold("restart_required_for_disposition")

    bound = _bound(history)
    for slot in state.scratches:
        resolved = _resolved(state, slot.role)
        if any(g.tainted and g.number not in resolved and (slot.role, g.number) not in bound
               for g in slot.generations):
            return _hold("other_tainted_generation_requires_owner_resolution")

    host_ready = _host_ready(state)
    # A live owner-close sequence can finish across the intentional
    # readiness gap. It cannot authorize any projection or ordinary entry.
    settled = history.fact("selected_settled")
    settled_selection = (head is not None and head.kind == Phase.SELECTED and settled is not None
                         and settled.data == (head.digest,) and _has_active_fences(state, head))
    if settled_selection:
        waiting = []
        for role, number in bound:
            retirement = _retirement(state, history, _slot(state, role), number, evidence)
            if retirement is not None:
                if retirement.outcome == Outcome.HOLD:
                    waiting.append(retirement)
                    continue
                if retirement.step is not None:
                    if host_ready or retirement.step.operation in (
                        Operation.RECORD_REQUEST_COMPLETION, Operation.RESERVE_GENERATION,
                        Operation.RECORD_OPEN_INTENT, Operation.RETIRE_INTERRUPTED_OPEN,
                        Operation.CLOSE_REQUESTED_MAPPING,
                        Operation.OPEN_MAPPING, Operation.PUBLISH_GENERATION,
                    ):
                        return retirement
                else:
                    waiting.append(retirement)
        if not host_ready and all(_role_ready(slot) for slot in state.scratches):
            if not _has(state, evidence, Check.OWNER_CLOSE):
                return _hold("successor_owner_proof_required")
            return _continue(state, "publish_readiness", replace(state, readiness=_readiness(state)))
        if waiting:
            return next((item for item in waiting if item.outcome == Outcome.HOLD), waiting[0])
    if not host_ready:
        token = _proof_use.set(None)
        try:
            projection = _projection(state, history, head, evidence) if head is not None else None
        finally:
            _proof_use.reset(token)
        if ((projection is None or projection.outcome == Outcome.CONTINUE
             or projection.reason.endswith(("_revalidation_required", "_proof_required")))
                and all(_role_ready(slot) for slot in state.scratches)
                and _has(state, evidence, Check.OWNER_CLOSE)):
            return _continue(state, "publish_readiness", replace(state, readiness=_readiness(state)))
        return _hold("host_generation_not_ready")
    # Host and policy recovery carry their own proofs. The remaining fence
    # guards the pre-write prefix and unfinished no-write decisions.
    intent = container.phase_intent
    if container.migration_writes is None and (
        (intent is not None and (intent.kind == Phase.STARTED or intent.data[0] == Check.ABANDON))
        or head is not None and (
            (head.kind == Phase.PREPARED and history.fact("prepared_settled") is not None)
            or (head.kind == Phase.STARTED and history.fact("migration_write") is None))
    ):
        return _hold("migration_write_observation_unknown")
    if history.canceled is not None:
        canceled = history.canceled
        problems = {_binding_problem(state, _directory(state, binding.role), binding, history, rescinding=True)
                    for binding in canceled.data[1] if binding.role in PERSISTENT_ROLES} - {None}
        if problems:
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
                or any(slot.request is not None for slot in state.scratches)):
            return _hold("custody_residue_without_attempt")
    else:
        if head.kind in (Phase.SEALED, Phase.RELEASED, Phase.DEENROLLED) and not _closed_all(state, history):
            return _hold("all_scratch_dispositions_required")
        projection = _projection(state, history, head, evidence)
        if projection is not None:
            return projection
        if container.phase_intent is not None:
            return _complete_phase_intent(state, head, evidence)
        if head is not None and head.kind in (Phase.PREPARED, Phase.STARTED):
            for role, number in bound:
                if not _finished(history, role):
                    slot = _slot(state, role)
                    retirement = _retirement(state, history, slot, number, evidence)
                    if retirement is not None:
                        if retirement.outcome != Outcome.HOLD:
                            return _hold("unexpected_retirement_prefix")
                        generation = _generation(slot, number)
                        if (head.kind == Phase.STARTED and not history.fact("migration_write")
                                and generation is not None and generation.retired_by == "restart"):
                            return _hold("started_before_first_write_restart_requires_disposition")
                        return _hold("bound_scratch_requires_explicit_disposition")

        registration = history.fact("re_registration")
        if head.kind == Phase.PREPARED or registration:
            bindings = registration.data[1] if registration else head.data[1]
            for binding in bindings:
                if binding not in history.registrations and not _finished(history, binding.role):
                    return _nonce_step(state, evidence, history, head.attempt, binding)

        if history.fact("retain_original") and not history.fact("original_retention_settled"):
            if not _has(state, evidence, Check.RETAIN):
                return _hold("retained_original_revalidation_required")
            if container.retained_intent is None:
                return _continue(state, "project_retained_original_intent", replace(
                    state, container=replace(container, retained_intent=head.attempt)))
            if container.retained_intent != head.attempt:
                return _hold("retained_original_intent_stale")
            return _continue(state, "settle_retained_original_intent", _append(
                state, "original_retention_settled", head.attempt, head.digest))

    if exchange_window:
        return _hold("awaiting_exchange_attestation" if moved else "awaiting_exact_gate_c_slot_move")
    if (head is not None and head.kind == Phase.STARTED and not history.fact("migration_write")
            and any(history.scratch_fact("owner_disposition", role) for role, _ in bound)):
        return _hold("started_recovery_path_unproved")
    return Decision(Outcome.PROCEED, "settled_protocol_state")


def may_serve(state: State, evidence: Evidence | None = None) -> bool:
    """Ordinary admission at the currently observed live slot."""
    if (not _lifecycle_held(state, evidence, Actor.SUPERVISOR)
            or reconcile(state, evidence).outcome != Outcome.PROCEED or state.enrollment is None):
        return False
    head = effective_phase(state)
    return state.enrollment.status == "active" and (head is None or head.kind == Phase.RELEASED)


CHECKS = {
    Action.AUTHORIZE: Check.FIRST,
    Action.ENROLL: Check.FIRST,
    Action.PREPARE: Check.PREPARE,
    Action.RESCIND: Check.ABANDON,
    Action.READER: Check.READER,
    Action.IMAGE: Check.IMAGE,
    Action.START: Check.IMAGE,
    Action.WRITE: Check.WRITE,
    Action.RETAIN_ORIGINAL: Check.RETAIN,
    Action.EXCHANGE: Check.EXCHANGE,
    Action.ABANDON: Check.ABANDON,
    Action.FORWARD: Check.FORWARD,
    Action.CORRECTED: Check.CORRECTED,
    Action.REMOVE_PATHS: Check.REMOVE,
    Action.CLOSE: Check.OWNER_CLOSE,
    Action.DISPOSE: Check.DISPOSE,
    Action.RESOLVE_UNBOUND: Check.DISPOSE,
    Action.RETIRE_IMAGE: Check.IMAGE_GONE,
    Action.ACCOUNT: Check.ACCOUNT,
    Action.RELEASE: Check.RELEASE,
    Action.DEENROLL: Check.TERMINAL,
    Action.AUTHORIZE_REREGISTER: Check.REREGISTER,
}
_ROLE_ACTIONS = frozenset((Action.REMOVE_PATHS, Action.REQUEST, Action.CLOSE, Action.ADOPT,
                           Action.DISPOSE, Action.RESOLVE_UNBOUND))


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise Refused(reason)


def _rescission_prefix(state: State, history: History) -> bool:
    head = history.head
    if (head is None or head.kind != Phase.PREPARED
            or history.fact("prepared_settled") is not None or history.canceled is not None):
        return False
    previous = history.phases[-2].digest if len(history.phases) > 1 else None
    return (state.container.authority == previous and state.container.stage_marker is None
            and state.container.journal in (None, head.digest)
            and not any(_registration_intent(history, binding) for binding in head.data[1]))


def _begin(state: State, action: Action, evidence: Evidence | None,
           role: str | None, generation: int | None) -> State:
    check = CHECKS.get(action)
    _require(_loss_or_restore(state) is None and state.policy_sample is None
             and not state.policy_uncertain and not state.policy_guard, "durable_state_unverified")
    pending = _pending_supervisor_incident(state)
    if action == Action.PROJECT_POLICY:
        _require(pending is not None, "supervisor_policy_incident_required")
        incident, affected, _, _ = pending.data
        _require(all(_generation(_slot(state, role), number) is not None
                     for role, number in affected), "taint_generation_unverified")
        return replace(state, readiness=None, policy_uncertain=affected, policy_guard=True,
                       policy_incident=incident, policy_projected=(*state.policy_projected, pending.digest))
    _require(state.container.phase_intent is None or action == Action.RESOLVE_UNBOUND,
             "protocol_not_settled")
    _require(pending is None and not state.booting, "durable_state_unverified")
    assert state.ledger is not None
    history = _history(state.ledger)
    head = history.head
    bound = dict(_bound(history))
    number = generation if action == Action.RESOLVE_UNBOUND else bound.get(role)
    incident = _taint_incident(state, role, number) if check == Check.DISPOSE else ""
    release_aid = (_aid(_selected_binding(history))
                   if action == Action.RELEASE and history.fact(Phase.SELECTED) else None)
    _require(check in (None, Check.FORWARD, Check.CORRECTED)
             or _has(state, evidence, check, role, number, incident, allocation=release_aid),
             "current_proof_required")
    if action == Action.AUTHORIZE:
        _require(state.enrollment is None and not state.ledger.records and _host_ready(state)
                 and _persistent_ready(state)
                 and state.container.authority is None and state.container.journal is None
                 and state.container.stage_marker is None and state.container.retained_intent is None
                 and not any(slot.request for slot in state.scratches),
                 "first_enrollment_known_absence_required")
        assert evidence is not None
        _require(not any(g.tainted and g.number not in _resolved(state, slot.role)
                         for slot in state.scratches for g in slot.generations),
                 "unresolved_generation_taint")
        line = evidence.owner_line
        _require(line is not None and line.status == "pending" and bool(line.identity)
                 and line.instance == state.instance and line.ledger_path == state.ledger_path
                 and line.authorization == _checked_proof(state, evidence, Check.FIRST),
                 "positive_owner_authorization_required")
        return replace(state, enrollment=line)

    decision = _reconcile(state, evidence)
    if action == Action.ADMIT:
        _require(may_serve(state, evidence), "ordinary_entry_held")
        return state
    if action == Action.ENROLL:
        _require(decision.reason == "awaiting_explicit_first_enrollment" and _host_ready(state)
                 and not any(g.tainted and g.number not in _resolved(state, slot.role)
                             for slot in state.scratches for g in slot.generations)
                 and state.container.authority is None and state.container.journal is None
                 and state.container.stage_marker is None and state.container.retained_intent is None
                 and not any(slot.request for slot in state.scratches),
                 "pending_owner_line_and_clean_host_required")
        line = state.enrollment
        assert line is not None
        return _append(state, "enrolled", 0, line.instance, line.identity,
                       line.ledger_path, line.authorization)

    if action == Action.RESOLVE_UNBOUND:
        slot = _slot(state, role)
        item = _generation(slot, generation)
        _require(item is not None and item.tainted and bool(item.retired_by)
                 and generation != bound.get(role) and generation not in _resolved(state, role),
                 "retired_unbound_taint_required")
        return replace(state, owner_dispositions=(*state.owner_dispositions,
                       (0, role, generation, True, "", "mapping-unavailable", incident,
                        _checked_proof(state, evidence, Check.DISPOSE, role, generation, incident))))

    _require(state.enrollment is not None and state.enrollment.status == "active",
             "active_enrollment_required")
    if action == Action.RESCIND:
        _require(state.container.migration_writes == () and _rescission_prefix(state, history),
                 "irreversible_or_unproved_preparation")
        projection = _reconcile(state, evidence, rescinding=True).step
        _require(projection is not None and projection.operation in (
                     Operation.PROJECT_PREPARED_AUTHORITY, Operation.PROJECT_PREPARED_JOURNAL),
                 "irreversible_or_unproved_preparation")
        return _append(state, "rescission", head.attempt, head.digest,
                       _checked_proof(state, evidence, Check.ABANDON))

    if action == Action.DISPOSE:
        slot = _slot(state, role)
        number = bound.get(role)
        item = _generation(slot, number)
        settled = history.fact(head.kind + "_settled") if head else None
        moved = _exchange_window(history) and _observed_move(state, history)
        allocation = _allocation_check(state, history, moved=moved)
        _require(head is not None and head.kind in (Phase.PREPARED, Phase.STARTED, Phase.SELECTED)
                 and settled is not None and settled.data == (head.digest,) and _has_active_fences(state, head)
                 and allocation is None and _host_ready(state)
                 and _persistent_ready(state)
                 and item is not None and slot.mapping != number
                 and (item.retired_by == "restart" or item.tainted and bool(item.retired_by))
                 and not _finished(history, role), "exact_disposition_scope_required")
        request = history.scratch_fact("retirement_request", role)
        _require(slot.request is None or request is not None and slot.request == _request(request),
                 "disposition_request_binding_mismatch")
        _require(not any(entry[:3] == (head.attempt, role, number) for entry in state.owner_dispositions),
                 "owner_disposition_already_recorded")
        removal = history.scratch_fact("scratch_paths_removed", role)
        return replace(state, owner_dispositions=(*state.owner_dispositions, (
            head.attempt, role, number, item.tainted, request.digest if request else "",
            removal.digest if removal else "mapping-unavailable", incident,
            _checked_proof(state, evidence, Check.DISPOSE, role, number, incident))))

    if action in (Action.AUTHORIZE_REREGISTER, Action.REREGISTER):
        _require(decision.reason != "selected_live_allocation_unproved", "selected_live_allocation_unproved")
        _require(_released(state, history) and _closed_all(state, history) and not state.container.retained_intent
                 and _host_ready(state) and decision.reason == "directory_continuity_unproved"
                 and not any(g.tainted and g.number not in _resolved(state, slot.role)
                             for slot in state.scratches for g in slot.generations),
                 "fully_released_replacement_required")
        assert head is not None and evidence is not None
        previous = history.fact("re_registration")
        if previous:
            _require(all(b in history.registrations for b in previous.data[1]),
                     "pending_re_registration")
        original = dict((b.role, b) for b in _prepared(history, head.attempt).data[1])
        replacements = {b.role: b for b in previous.data[1]} if previous else {}
        changed = tuple(role for role in PERSISTENT_ROLES if not _aid_location(
            _directory(state, role), replacements.get(role, original[role])))
        _require(bool(changed) and _selected_binding(history).role not in changed
                 and _allocation_check(state, history, replacing=changed) is None,
                 "replacement_scope_unproved")
        scope = (head.digest, tuple(_directory(state, role) for role in changed))
        _require(all(not item.final and not item.temporary for item in scope[1]),
                 "nonce_present_without_registration_intent")
        authorization = state.replacement_authorization
        if action == Action.AUTHORIZE_REREGISTER:
            _require(authorization is None or authorization[0] != scope,
                     "replacement_already_authorized")
            return replace(state, replacement_authorization=(scope, _checked_proof(state, evidence, Check.REREGISTER)))
        _require(authorization is not None and authorization[0] == scope,
                 "owner_replacement_authorization_missing")
        for binding in _bindings(state, evidence, history, changed, reuse=False):
            replacements[binding.role] = binding
        return _append(state, "re_registration", head.attempt, head.digest,
                       tuple(replacements.values()), authorization[1])

    if action == Action.EXCHANGE:
        _require(head is not None and head.kind == Phase.STARTED and _has_active_fences(state, head)
                 and history.fact("migration_started_settled") and history.fact("original_retention_settled")
                 and not history.fact("exchange") and _host_ready(state) and _persistent_ready(state)
                 and _allocation_check(state, history, moved=True) is None and not any(
                     g.tainted and g.number not in _resolved(state, slot.role)
                     for slot in state.scratches for g in slot.generations),
                 "exact_synced_slot_move_required")
        _require(_has(state, evidence, Check.RETAIN), "retained_original_revalidation_required")
        return _append(state, "exchange", head.attempt, head.digest,
                       (("live", "stage"), ("stage", "live")), _checked_proof(state, evidence, Check.EXCHANGE))

    if action == Action.CLOSE:
        settled = history.fact("selected_settled")
        _require(head is not None and head.kind == Phase.SELECTED and settled is not None
                 and settled.data == (head.digest,) and _has_active_fences(state, head)
                 and _allocation_check(state, history) is None and _persistent_ready(state)
                 and all(_role_ready(slot) for slot in state.scratches)
                 and decision.reason != "other_tainted_generation_requires_owner_resolution",
                 "selected_close_fences_unverified")
        return _begin_retirement(state, history, _slot(state, role), number, action, evidence)

    _require(decision.outcome == Outcome.PROCEED, "protocol_not_settled")
    if action == Action.PREPARE:
        _require(head is None or head.kind == Phase.RELEASED, "previous_attempt_not_released")
        _require(state.container.retained_intent is None, "retained_original_blocks_replacement")
        prior = [row for row in state.ledger.records if row.kind == Phase.PREPARED]
        attempt = prior[-1].attempt + 1 if prior else 1
        current = _current_set(state.scratches)
        previously_bound = {ref for row in history.phases if row.kind == Phase.PREPARED
                            for ref in row.data[0]}
        _require(not previously_bound.intersection(current), "scratch_generation_already_bound")
        assert evidence is not None
        return _append(state, Phase.PREPARED, attempt, current, _bindings(
            state, evidence, history, PERSISTENT_ROLES + tuple(slot.role for slot in state.scratches)))

    _require(head is not None, "attempt_required")
    attempt = head.attempt
    available = not any(history.scratch_fact("owner_disposition", name) for name in bound)
    if action == Action.INVENTORY:
        _require(head.kind == Phase.PREPARED and history.fact("inventory") is None
                 and _current_set(state.scratches) == _bound(history) and available,
                 "active_prepared_copy_plan_required")
        return _append(state, "inventory", attempt, head.digest, _bound(history))
    if action in (Action.READER, Action.IMAGE, Action.START):
        _require(head.kind == Phase.PREPARED and history.fact("inventory") is not None
                 and available, "prepared_inventory_required")
        reader = history.fact("reader_authorized")
        if action == Action.READER:
            _require(reader is None, "reader_already_authorized")
            return _append(state, "reader_authorized", attempt, head.digest, _checked_proof(state, evidence, Check.READER))
        _require(reader is not None, "capture_reader_authorization_required")
        image = history.fact("image")
        if action == Action.IMAGE:
            _require(image is None, "image_already_bound")
            return _append(state, "image", attempt, _checked_proof(state, evidence, Check.IMAGE))
        _require(image is not None, "verified_image_required")
        return _publish_phase_intent(state, Phase.STARTED, attempt, image.digest)
    if action == Action.WRITE:
        _require(head.kind == Phase.STARTED and history.fact("migration_write") is None
                 and available, "first_write_preconditions_missing")
        _require(_has(state, evidence, Check.IMAGE), "image_revalidation_required")
        return _append(state, "migration_write", attempt, head.digest, _checked_proof(state, evidence, Check.WRITE))
    if action == Action.RETAIN_ORIGINAL:
        _require(head.kind == Phase.STARTED and history.fact("migration_write") is not None
                 and state.container.retained_intent is None and history.fact("retain_original") is None,
                 "failed_original_not_established")
        return _append(state, "retain_original", attempt, head.digest, _checked_proof(state, evidence, Check.RETAIN))
    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):
        if action == Action.ABANDON:
            _require(head.kind == Phase.PREPARED and not history.fact(Phase.STARTED),
                     "no_write_abandonment_unproved")
        else:
            _require(head.kind == Phase.STARTED and history.fact("migration_write") is not None,
                     "migration_result_unproved")
        corrected = action == Action.CORRECTED
        _require(history.fact(Phase.SELECTED) is None
                 and bool(history.fact("exchange")) == corrected
                 and bool(history.fact("original_retention_settled")) == corrected
                 and state.container.retained_intent == (attempt if corrected else None),
                 "selection_or_retained_intent_conflict")
        assert check is not None
        selected_role = "stage" if corrected else "live"
        scope = (_selection_scope(history, check, selected_role, attempt, head.digest)
                 if action != Action.ABANDON else None)
        _require(action == Action.ABANDON or scope is not None, "migration_result_unproved")
        proof = _checked_proof(state, evidence, check, selection=scope)
        _require(action == Action.ABANDON or bool(proof), "current_proof_required")
        return _publish_phase_intent(state, Phase.SELECTED, attempt, check.value,
                                     selected_role, head.digest, proof)
    if action in _ROLE_ACTIONS:
        return _begin_retirement(state, history, _slot(state, role), bound.get(role), action, evidence)
    if action == Action.RETIRE_IMAGE:
        _require(head.kind == Phase.SELECTED and history.fact("image_retired") is None,
                 "selected_image_disposition_required")
        return _append(state, "image_retired", attempt, head.digest, _checked_proof(state, evidence, Check.IMAGE_GONE))
    if action == Action.SEAL:
        _require(head.kind == Phase.SELECTED and history.fact("image_retired") is not None
                 and _closed_all(state, history), "terminal_copy_or_key_disposition_unproved")
        return _append(state, Phase.SEALED, attempt, head.digest)
    if action == Action.ACCOUNT:
        _require(head.kind == Phase.SEALED and history.fact("accounted") is None, "settled_seal_required")
        selection = history.fact(Phase.SELECTED)
        assert selection is not None
        mode = "read_only_projection" if selection.data[0] == Check.ABANDON else "terminal_mirror"
        return _append(state, "accounted", attempt, mode, head.digest, _checked_proof(state, evidence, Check.ACCOUNT))
    if action == Action.RELEASE:
        accounting = history.fact("accounted")
        _require(head.kind == Phase.SEALED and accounting is not None
                 and _has_active_fences(state, head) and _closed_all(state, history),
                 "release_preconditions_missing")
        return _append(state, Phase.RELEASED, attempt, head.digest, accounting.digest,
                       _checked_proof(state, evidence, Check.RELEASE, allocation=release_aid), release_aid)
    if action == Action.DEENROLL:
        _require(_released(state, history) and state.container.retained_intent is None,
                 "terminal_disposition_unproved")
        return _append(state, Phase.DEENROLLED, attempt, head.digest, _checked_proof(state, evidence, Check.TERMINAL))
    raise Refused("unknown_action")


def _begin_retirement(state: State, history: History, slot: Scratch, number: int | None,
                      action: Action, evidence: Evidence | None) -> State:
    head = history.head
    assert head is not None
    attempt, role = head.attempt, slot.role
    _require(head.kind == Phase.SELECTED and number is not None and not _finished(history, role),
             "selected_bound_scratch_required")
    removal = history.scratch_fact("scratch_paths_removed", role)
    if action == Action.REMOVE_PATHS:
        _require(removal is None and slot.current == number, "selected_bound_scratch_required")
        return _append(state, "scratch_paths_removed", attempt, role, number, head.digest,
                       _checked_proof(state, evidence, Check.REMOVE, role, number), slot.directory.filesystem)
    if action == Action.REQUEST:
        authorization = history.scratch_fact("retirement_request", role)
        _require(removal is not None and authorization is None and slot.current == number,
                 "verified_removal_required")
        assert evidence is not None and state.enrollment is not None
        identity = next((identity for name, identity in evidence.request_ids if name == role), "")
        _require(bool(identity) and not any(row.kind == "retirement_request" and row.data[1] == identity
                                            for row in state.ledger.records), "fresh_request_identity_required")
        return _append(state, "retirement_request", attempt, role, identity,
                       state.enrollment.identity, attempt, role, number, removal.data[4], removal.digest)
    decision = _retirement(state, history, slot, number, evidence)
    if action == Action.CLOSE:
        _require(decision is not None and decision.reason == "awaiting_explicit_owner_close"
                 and slot.request is not None and slot.mapping == number
                 and _role_ready(slot), "exact_current_request_required")
        if state.readiness is not None:
            return replace(state, readiness=None)
        generation = _generation(slot, number)
        assert generation is not None
        after = _set_generation(slot, replace(generation, close_request=slot.request.identity))
        return _put_slot(state, replace(after, close_intents=(*after.close_intents,
                                                              (number, slot.request.identity))))
    if action == Action.ADOPT:
        _require(decision is not None and decision.reason == "awaiting_explicit_successor_adoption"
                 and slot.request is not None and slot.request.generation == number
                 and _fresh_generation(slot, number, state.boot, state.readiness, _resolved(state, role)),
                 "proved_unretired_successor_required")
        completion = next(c for c in slot.completions if c.request == slot.request)
        return _append(state, "retirement_ack", attempt, role, slot.request.identity, number,
                       slot.current, completion.boot)
    raise Refused("unknown_retirement_action")


def begin(state: State, action: Action, evidence: Evidence | None = None, *, actor: Actor,
          role: str | None = None, generation: int | None = None) -> Step:
    """Plan one explicit action under its actor's authority on this observation."""
    _require(isinstance(action, Action) and isinstance(actor, Actor), "unknown_action_or_actor")
    _require((actor == Actor.OWNER_TOOL) == (action in _OWNER_OPERATIONS), "wrong_actor")
    _require((role is not None) == (action in _ROLE_ACTIONS)
             and (generation is not None) == (action == Action.RESOLVE_UNBOUND), "wrong_action_scope")
    _require(_lifecycle_held(state, evidence, actor), "lifecycle_lock_required")
    if actor == Actor.SUPERVISOR:
        _require(evidence.policy_sample_clean, "current_clean_policy_sample_required")
    used: list[Attestation] = []
    token = _proof_use.set(used)
    try:
        after = _begin(state, action, evidence, role, generation)
    finally:
        _proof_use.reset(token)
    operation = action.value
    if action in _INTENT_ACTIONS:
        operation = "publish_phase_intent"
    elif action == Action.CLOSE and state.readiness is not None:
        operation = "withdraw_retirement_readiness"
    step = _step(state, operation, after, role)
    if used:
        step = replace(step, recorded_proofs=tuple(dict.fromkeys(used)))
    if actor == Actor.SUPERVISOR:
        return replace(step, lifecycle_session=evidence.lifecycle_session)
    return step


def process_crash(state: State) -> State:
    """Forget descriptor-scoped sync results; the caller also discards proof and plans."""
    scratches = tuple(
        replace(slot, interrupted_open=True) if slot.opening and slot.open_intent and slot.mapping is None else slot
        for slot in state.scratches)
    return replace(state, scratches=scratches, nonce_sync=None, policy_sample=None,
                   descriptor_session=state.descriptor_session + 1)


def host_restart(state: State, boot: BootId) -> State:
    """Observe a new boot and all mappings absent; never reopen an old key."""
    _require(boot != state.boot, "fresh_boot_identity_required")
    return replace(process_crash(state), scratches=tuple(
        replace(slot, mapping=None, directory=None, capture_staging=()) for slot in state.scratches),
        boot=boot, readiness=None, booting=True)


def restore_container(state: State, snapshot: Container) -> State:
    """Observe replacement of only the instance container."""
    if state.restore_rule == RestoreRule.VIA_TOOL:
        _require(bool(state.restore_events) and state.restore_serial == len(state.restore_events),
                 "restore_event_must_precede_backing_change")
    return replace(process_crash(state), container=snapshot)


def rollback_ledger_document(state: State, *, ledger: Ledger, policy_log: Ledger) -> State:
    """Restore a prior snapshot of the atomically replaced supervisor document.

    The environment supplies both chains and tails from one earlier observation.
    Prefix checks exclude divergent chains; the adapter cannot infer snapshot
    chronology from the restored document itself.
    """
    current = (state.ledger, state.policy_log)
    restored = (ledger, policy_log)
    _require(restored != current and all(
        _valid_chain(old) and _valid_chain(new) and old.records == new.records[:len(old.records)]
        for old, new in zip(restored, current)
    ), "earlier_valid_ledger_document_required")
    return replace(state, ledger=ledger, policy_log=policy_log)


def record_restore(state: State, event: str, *, actor: Actor) -> Step:
    _require(actor == Actor.OWNER_TOOL and state.restore_rule == RestoreRule.VIA_TOOL and bool(event)
             and state.policy_sample is None and event not in state.restore_events, "owner_restore_event_required")
    return _step(state, "record_owner_restore", replace(
        state, restore_events=(*state.restore_events, event), restore_serial=state.restore_serial + 1))


def _policy_affected(state: State) -> tuple[tuple[str, int], ...]:
    return tuple((slot.role, number) for slot in state.scratches
                 for number in (slot.current, slot.opening[0] if slot.opening and slot.open_intent else None)
                 if number is not None)


def withdraw_policy_readiness(state: State, *, actor: Actor) -> Step:
    """Fence the host before the owner samples the key-lifetime policy."""
    _require(actor == Actor.OWNER_TOOL and state.readiness is not None and state.policy_sample is None,
             "owner_policy_withdrawal_required")
    return _step(state, "withdraw_policy_readiness", replace(state, readiness=None))


def record_policy_incident(state: State, incident: str, affected: tuple[tuple[str, int], ...],
                           *, actor: Actor) -> Step:
    """Bind an owner sample edge, before any per-generation taint writes."""
    eligible = _policy_affected(state)
    _require(actor == Actor.OWNER_TOOL and state.readiness is None
             and bool(incident) and not state.policy_incident
             and _valid_chain(state.policy_log) and state.policy_sample is None
             and _pending_supervisor_incident(state) is None and bool(affected)
             and affected == eligible
             and all(row.data[0] != incident for row in state.policy_log.records),
             "owner_policy_incident_scope_unverified")
    return _step(state, "record_policy_incident", replace(
        state, nonce_sync=None, policy_uncertain=affected, policy_guard=True, policy_incident=incident))


def sample_supervisor_policy_violation(state: State, incident: str, evidence: Evidence) -> State:
    """Observe one violation in the locked process before the durable ledger append."""
    affected = _policy_affected(state)
    _require(_lifecycle_held(state, evidence, Actor.SUPERVISOR) and bool(incident)
             and state.policy_sample is None and not state.policy_incident and bool(affected)
             and _valid_chain(state.policy_log) and _pending_supervisor_incident(state) is None
             and all(row.data[0] != incident for row in state.policy_log.records),
             "supervisor_policy_sample_unverified")
    proof = _checked_proof(state, evidence, Check.POLICY, incident=incident)
    _require(len(proof) == 64 and all(char in "0123456789abcdef" for char in proof),
             "supervisor_policy_sample_unverified")
    return replace(state, policy_sample=(incident, affected, proof))


def sampled_policy_violation(state: State) -> State:
    """Test environment supplies an owner incident for the observed live set."""
    if state.readiness is not None:
        state = apply(state, withdraw_policy_readiness(state, actor=Actor.OWNER_TOOL),
                      actor=Actor.OWNER_TOOL, evidence=Evidence(state, (), lifecycle_lock=LockMode.EXCLUSIVE,
                                                       lifecycle_session="fixture-owner"))
    affected = _policy_affected(state)
    incident = f"incident-{len(state.policy_log.records) + 1}"
    step = record_policy_incident(state, incident, affected, actor=Actor.OWNER_TOOL)
    return apply(state, step, actor=Actor.OWNER_TOOL, evidence=Evidence(state, (), lifecycle_lock=LockMode.EXCLUSIVE,
                                                       lifecycle_session="fixture-owner"))


def retirement_completion(state: State, request: Request,
                          evidence: Evidence | None = None, *, actor: Actor) -> Completion:
    """Re-report an already completed exact owner request without changing it."""
    _require(actor == Actor.OWNER_TOOL and _has(state, evidence, Check.OWNER_CLOSE, request.role, request.generation)
             and _loss_or_restore(state) is None and not state.policy_guard
             and not state.policy_uncertain and state.enrollment is not None
             and request.enrollment == state.enrollment.identity, "request_recheck_required")
    for completion in _slot(state, request.role).completions:
        if completion.request == request:
            return completion
    raise Refused("unknown_or_incomplete_retirement_request")
