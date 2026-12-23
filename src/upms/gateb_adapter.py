"""Supervisor admission and one-effect execution under the R13 acquisitions."""

from dataclasses import dataclass, replace
from enum import StrEnum
import os

from . import gateb_host as host
from . import gateb_lock as locks
from . import gateb_protocol as model
from .gateb_ledger import Chains, LedgerStore, Projection, check_supervisor_lifecycle, require
from .gateb_owner_records import read_current_boot, read_owner_records


class Transaction(StrEnum):
    IN_PROCESS = "in_process"
    LAUNCH = "allocation_using_launch"
    RETIRE = "scratch_retirement"
    CLOSE = "scratch_close"
    CLOSE_SUCCESSOR = "close_dependent_successor"
    NONCE_CLEANUP = "partial_nonce_cleanup"
    TEARDOWN = "teardown"
    NEVER_ENROLLED_TEARDOWN = "never_enrolled_teardown"
    RESTART_ACCOUNTING = "verified_absence_restart_accounting"
    WITHDRAW_READINESS = "independent_readiness_withdrawal"


_GATED_TRANSACTIONS = {
    Transaction.LAUNCH, Transaction.RETIRE, Transaction.CLOSE, Transaction.CLOSE_SUCCESSOR,
    Transaction.NONCE_CLEANUP, Transaction.TEARDOWN,
}
_OWNER_EXCEPTIONS = {
    Transaction.NEVER_ENROLLED_TEARDOWN, Transaction.RESTART_ACCOUNTING, Transaction.WITHDRAW_READINESS,
}
_GATED_ACTIONS = {
    model.Action.READER, model.Action.REMOVE_PATHS, model.Action.REQUEST, model.Action.CLOSE, model.Action.ADOPT,
}
_GATED_OPERATIONS = {
    model.Operation.REMOVE_PARTIAL_NONCE_TEMPORARY, model.Operation.PUBLISH_RETIREMENT_REQUEST,
    model.Operation.WITHDRAW_RETIREMENT_READINESS, model.Operation.CLOSE_REQUESTED_MAPPING,
    model.Operation.RECORD_REQUEST_COMPLETION, model.Operation.REMOVE_ACKNOWLEDGED_REQUEST,
    *(model.Operation(action.value) for action in _GATED_ACTIONS),
}
_OWNER_SAFETY = {
    model.Operation.RECORD_RESTART_RETIREMENT, model.Operation.RETIRE_INTERRUPTED_OPEN,
    model.Operation.WITHDRAW_POLICY_READINESS, model.Operation.RECORD_OWNER_RESTORE,
    model.Operation.PERSIST_GENERATION_TAINT, model.Operation.CLEAR_POLICY_GUARD,
    model.Operation.FINISH_POLICY_INVALIDATION,
}
_ATTEMPT_PROOF_FIELDS = {
    "image": (model.Check.IMAGE, -1),
    "reader_authorized": (model.Check.READER, -1),
    "migration_write": (model.Check.WRITE, -1),
    "image_retired": (model.Check.IMAGE_GONE, -1),
    "accounted": (model.Check.ACCOUNT, -1),
    "de_enrolled": (model.Check.TERMINAL, -1),
    "rescission": (model.Check.ABANDON, -1),
}


@dataclass(frozen=True)
class Target:
    instance: str
    live: model.Directory
    transaction: Transaction = Transaction.IN_PROCESS


@dataclass(frozen=True)
class HostObservation:
    # Results of the named producers. B-1 callers do not provide a model State.
    descriptor_session: object
    directories: tuple[model.Directory, ...]
    scratches: tuple
    capture_residue: tuple[tuple[int, str], ...]
    migration_writes: tuple[int, ...] | None
    attest: object
    policy_statuses: tuple[host.Status, ...]
    policy_incident: str = ""
    nonce_sync: model.NonceSync | None = None
    readiness: tuple | None = None


@dataclass(frozen=True)
class Admission:
    admitted: bool
    reason: str
    observation: model.State | None = None
    lifecycle_session: str = ""

    def checked_observation(self, acquisition):
        check_supervisor_lifecycle(acquisition)
        require(self.admitted and self.observation is not None, self.reason)
        require(acquisition.identity == self.lifecycle_session, "supervisor_lifecycle_session_changed")
        return self.observation


@dataclass(frozen=True)
class Planned:
    target: Target
    step: model.Step
    action: model.Action | None
    generation: int | None
    preflight: frozenset[model.Attestation]


@dataclass(frozen=True)
class Reconciliation:
    outcome: model.Outcome
    reason: str
    plan: Planned | None = None
    owner_step: model.Step | None = None


@dataclass(frozen=True)
class CustodyView:
    present: tuple | None
    obligations: tuple | None
    unknown: bool


def _projection(container):
    return Projection(container.authority, container.phase_intent, container.retained_intent,
                      container.journal, container.stage_marker)


def _transaction_gate(target):
    require(isinstance(target.transaction, Transaction), "unknown_adapter_transaction")
    require(target.transaction not in _GATED_TRANSACTIONS, "protected_transaction_held_by_b0d")


def _operation_gate(state, step):
    require(step.operation not in _GATED_OPERATIONS, "protected_transaction_held_by_b0d")
    if step.operation in (model.Operation.RESERVE_GENERATION, model.Operation.RECORD_OPEN_INTENT,
                          model.Operation.OPEN_MAPPING, model.Operation.PUBLISH_GENERATION,
                          model.Operation.PUBLISH_READINESS, model.Operation.RETIRE_INTERRUPTED_OPEN):
        require(not any(slot.close_intents or slot.request for slot in state.scratches)
                and (state.booting or step.operation is model.Operation.PUBLISH_READINESS),
                "protected_transaction_held_by_b0d")


def _switch(acquisition, state, enrolling=False):
    if enrolling or state.enrollment is not None:
        require(locks.read_gate_b_switch(acquisition), "gate_b_enablement_closed")


def _preflight(step, action, evidence):
    if action == model.Action.PREPARE or step.operation in (
            model.Operation.BEGIN_NONCE_REGISTRATION, model.Operation.RESUME_NONCE_REGISTRATION):
        return frozenset(proof for proof in evidence.attestations if proof.check is model.Check.PREPARE
                         and proof.origin is model.Actor.SUPERVISOR and proof.role is None
                         and proof.generation is None and proof.incident == "" and proof.attempt is None
                         and proof.allocation is None and proof.selection is None)
    return frozenset()


def _discard_earlier_attempt_proofs(state, evidence):
    """An earlier recorded content identity cannot authorize a new attempt."""
    try:
        history = model._history(state.ledger)
    except model.Refused:
        return evidence  # Let the model report the damaged history.
    head = history.canceled or history.head
    if head is None:
        return evidence
    earlier = set()
    for row in state.ledger.records:
        if not 0 < row.attempt < head.attempt or not row.data:
            continue
        if row.kind == model.Phase.SELECTED and len(row.data) == 4:
            earlier.add((row.data[0], row.data[-1]))
        elif row.kind in _ATTEMPT_PROOF_FIELDS:
            check, index = _ATTEMPT_PROOF_FIELDS[row.kind]
            earlier.add((check, row.data[index]))
    return replace(evidence, attestations=tuple(proof for proof in evidence.attestations
                                               if (proof.check, proof.digest) not in earlier))


def _readiness(acquisition):
    observed = host.observe_readiness(acquisition)
    if observed.status == "current":
        return observed.projection
    require(observed.status == "absent", "readiness_unproved")
    return None


def _verify_external_filesystem(store, instance_pin):
    with store._document() as ledger:
        require(_different_filesystems(ledger.parent, instance_pin),
                "external_ledger_filesystem_unproved")


def _matches_directory(parent, pins, directory):
    pin = pins.get(directory.role)
    if pin is None:
        return False
    measured = os.fstat(pin[1])
    return measured.st_ino == directory.inode and os.path.samestat(os.fstat(parent), measured)


def _different_filesystems(ledger, custody):
    return os.fstat(ledger).st_dev != os.fstat(custody).st_dev


class SupervisorAdapter:
    """Unwired B-1 adapter. Projection records are reached through verified pins."""

    def __init__(self, projections, custody_observer):
        self.projections = projections
        self.custody_observer = custody_observer

    def _snapshot(self, target, acquisition, observe, *, store=None,
                  allow_policy_witness=False, sample_policy=True):
        check_supervisor_lifecycle(acquisition)
        owner = read_owner_records(acquisition)
        require(target.instance == owner.instance, "enrollment_binding_mismatch")
        if store is None:
            store = LedgerStore(acquisition.root / owner.ledger_path.lstrip("/"), acquisition)
        else:
            require(store.path == acquisition.root / owner.ledger_path.lstrip("/"), "enrollment_binding_mismatch")
        chains = store.read()
        observed = observe(target, acquisition)
        require(isinstance(observed.descriptor_session, locks._DescriptorSession),
                "descriptor_session_unproved")
        session = observed.descriptor_session.revalidate(acquisition)
        require(type(session) is int and session > 0, "descriptor_session_unproved")
        # The B-0b session owns these duplicated pins and revalidates their paths above.
        pins = observed.descriptor_session.pins
        instance = next((row for row in owner.manifest.current if row.name == "instance"), None)
        witness_only = (allow_policy_witness and target.transaction is Transaction.IN_PROCESS
                        and (not sample_policy or bool(observed.policy_incident)))

        def on_instance(directory):
            return (instance is not None and directory.filesystem == instance.filesystem_uuid
                    and directory.protection == "luks2")

        if witness_only:
            # Prove the ledger's storage domain with an instance anchor. The
            # other allocations and the instance projections are immaterial.
            instance_pin = next((pins[directory.role][1] for directory in observed.directories
                                 if directory.role in model.PERSISTENT_ROLES and on_instance(directory)
                                 and directory.role in pins
                                 and os.fstat(pins[directory.role][1]).st_ino == directory.inode), None)
            require(instance_pin is not None, "external_ledger_filesystem_unproved")
            _verify_external_filesystem(store, instance_pin)
            # 11i has no unknown-readiness value. This State is private to the
            # supervisor-witness branch. None carries no observation of absence.
            readiness = None
            scratches = owner.policy_scope()
            boot = owner.manifest.boot_state[0]
            restore_serial = 0
            container = model.Container()
        else:
            require(tuple(directory.role for directory in observed.directories) == model.PERSISTENT_ROLES
                    and observed.directories[0] == target.live, "target_allocation_unproved")
            require(all(on_instance(directory) for directory in observed.directories),
                    "persistent_allocation_not_ready")
            _, stage, custody = observed.directories
            require(_matches_directory(self.projections.authority.parent, pins, custody)
                    and _matches_directory(self.projections.journal.parent, pins, custody)
                    and _matches_directory(self.projections.marker.parent, pins, stage),
                    "projection_directory_pin_does_not_match")
            _verify_external_filesystem(store, pins["custody"][1])
            projection = self.projections.read()
            serials, restore_serial = owner.serials(acquisition)
            boot = read_current_boot(acquisition)
            scratches = owner.scratches(observed.scratches, serials, boot)
            readiness = observed.readiness if observed.readiness is not None else _readiness(acquisition)
            container = model.Container(projection.authority, projection.journal, projection.stage_marker,
                                        projection.retained_intent, observed.directories,
                                        observed.capture_residue, observed.migration_writes,
                                        projection.phase_intent)
        line = model.Enrollment(*owner.manifest.enrollment) if owner.manifest.enrollment is not None else None
        state = model.State(
            instance=owner.instance, ledger_path=owner.ledger_path, restore_rule=model.RestoreRule.VIA_TOOL,
            scratches=scratches, scratch_roles=model.PROFILE_SCRATCH, boot=boot,
            resume_interrupted_nonce_registration=True,
            enrollment=line, ledger=chains.ledger, policy_log=chains.policy,
            readiness=readiness,
            booting=owner.manifest.boot_state != (boot, "ready"),
            restore_events=tuple(str(event.serial) for event in owner.manifest.restores),
            restore_serial=restore_serial,
            owner_dispositions=() if witness_only else owner.dispositions(),
            replacement_authorization=None if witness_only else owner.replacement(),
            descriptor_session=session, nonce_sync=None if witness_only else observed.nonce_sync,
            container=container, **owner.policy(chains.policy, witness_only=witness_only),
        )
        if witness_only and not sample_policy:
            acquisition.check()
            return state, None, store
        evidence = observed.attest(state, acquisition)
        require(evidence.state == state and evidence.lifecycle_lock is model.LockMode.SHARED
                and evidence.lifecycle_session == acquisition.identity, "stale_producer_evidence")
        require(len(observed.policy_statuses) == 7
                and all(isinstance(value, host.Status) for value in observed.policy_statuses),
                "host_policy_observation_incomplete")
        clean = all(value is host.Status.OK for value in observed.policy_statuses)
        evidence = replace(evidence, owner_line=line, policy_sample_clean=clean)
        if not witness_only:
            evidence = _discard_earlier_attempt_proofs(state, evidence)
        if sample_policy and observed.policy_incident:
            require(any(value is host.Status.VIOLATION for value in observed.policy_statuses),
                    "supervisor_policy_sample_unverified")
        if witness_only and sample_policy:
            require(all(identity != observed.policy_incident for _, identity, _ in owner.manifest.policy_receipts),
                    "supervisor_policy_sample_unverified")
            state = model.sample_supervisor_policy_violation(state, observed.policy_incident, evidence)
            evidence = replace(evidence, state=state)
        acquisition.check()
        return state, evidence, store

    def ordinary(self, target, acquisition, observed_inputs):
        try:
            _transaction_gate(target)
            require(target.transaction is Transaction.IN_PROCESS, "independent_owner_action_required")
            state, evidence, _ = self._snapshot(target, acquisition, observed_inputs)
            _switch(acquisition, state)
            decision = model.reconcile(state, evidence)
            admitted = model.may_serve(state, evidence)
            reason = "ordinary_admitted" if admitted else decision.reason
            if not admitted and decision.outcome == model.Outcome.PROCEED:
                reason = "ordinary_phase_or_enrollment_hold"
            return Admission(admitted, reason, state, acquisition.identity)
        except (OSError, host.HostUnknown, ValueError) as error:
            return Admission(False, str(error))

    def plan(self, action, target, acquisition, observed_inputs, role=None, generation=None):
        _transaction_gate(target)
        require(target.transaction is Transaction.IN_PROCESS, "independent_owner_action_required")
        require(action not in _GATED_ACTIONS, "protected_transaction_held_by_b0d")
        state, evidence, _ = self._snapshot(target, acquisition, observed_inputs)
        _switch(acquisition, state, action is model.Action.ENROLL)
        step = model.begin(state, action, evidence, actor=model.Actor.SUPERVISOR,
                           role=role, generation=generation)
        _operation_gate(state, step)
        return Planned(target, step, action, generation, _preflight(step, action, evidence))

    def _reconcile(self, target, state, evidence, acquisition):
        decision = model.reconcile(state, evidence)
        step = decision.step
        if state.policy_sample is not None:
            require(step is not None and step.operation is model.Operation.RECORD_POLICY_WITNESS
                    and step.actor is model.Actor.SUPERVISOR, decision.reason)
        if target.transaction in _OWNER_EXCEPTIONS:
            require(step is not None and target.transaction == Transaction.RESTART_ACCOUNTING
                    and step.operation is model.Operation.RECORD_RESTART_RETIREMENT,
                    "independent_owner_action_required")
        if step is None or step.operation not in _OWNER_SAFETY | {model.Operation.RECORD_POLICY_WITNESS}:
            _switch(acquisition, state)
        if step is None:
            return Reconciliation(decision.outcome, decision.reason)
        _operation_gate(state, step)
        if step.actor is model.Actor.OWNER_TOOL:
            return Reconciliation(decision.outcome, decision.reason, owner_step=step)
        return Reconciliation(decision.outcome, decision.reason,
                              Planned(target, step, None, None, _preflight(step, None, evidence)))

    def reconcile_one(self, target, acquisition, observed_inputs):
        try:
            _transaction_gate(target)
            state, evidence, _ = self._snapshot(target, acquisition, observed_inputs,
                                                allow_policy_witness=True)
            return self._reconcile(target, state, evidence, acquisition)
        except (OSError, host.HostUnknown, ValueError) as error:
            return Reconciliation(model.Outcome.HOLD, str(error))

    def _validate(self, planned, state, evidence, acquisition):
        step = planned.step
        _operation_gate(state, step)
        if state.policy_sample is not None:
            require(step.operation is model.Operation.RECORD_POLICY_WITNESS and planned.action is None,
                    "planned_effect_changed")
        if step.operation is not model.Operation.RECORD_POLICY_WITNESS:
            _switch(acquisition, state, planned.action is model.Action.ENROLL)
        require(step.actor is model.Actor.SUPERVISOR, "wrong_actor")
        require(step.lifecycle_session == acquisition.identity, "supervisor_lifecycle_session_changed")
        require(step.before.descriptor_session == state.descriptor_session, "descriptor_session_changed")
        after = model.apply(state, step, actor=model.Actor.SUPERVISOR, evidence=evidence)
        if planned.action is None:
            result = self._reconcile(planned.target, state, evidence, acquisition)
            require(result.plan is not None, result.reason)
            require(result.plan.generation == planned.generation, "planned_effect_changed")
            current = result.plan.step
        else:
            require(planned.action not in _GATED_ACTIONS, "protected_transaction_held_by_b0d")
            current = model.begin(state, planned.action, evidence, actor=model.Actor.SUPERVISOR,
                                  role=step.role, generation=planned.generation)
        require(_preflight(current, planned.action, evidence) == planned.preflight,
                "registration_preflight_revalidation_required")
        require(current == step, "planned_effect_changed")
        return after

    def validate(self, step, fresh_observed_inputs, acquisition):
        _transaction_gate(step.target)
        state, evidence, _ = self._snapshot(step.target, acquisition, fresh_observed_inputs,
                                            allow_policy_witness=step.step.before.policy_sample is not None)
        return self._validate(step, state, evidence, acquisition)

    def execute(self, planned, fresh_observed_inputs, acquisition, *, point=lambda _: None):
        """Revalidate under serialization, publish one effect, then independently observe."""
        _transaction_gate(planned.target)
        witness_only = planned.step.before.policy_sample is not None
        state, evidence, store = self._snapshot(planned.target, acquisition, fresh_observed_inputs,
                                               allow_policy_witness=witness_only)
        predicted = self._validate(planned, state, evidence, acquisition)
        require(predicted.ledger != state.ledger or predicted.policy_log != state.policy_log
                or _projection(predicted.container) != _projection(state.container),
                "effect_requires_later_producer")
        with store.serialize() as lease:
            state, evidence, _ = self._snapshot(planned.target, acquisition, fresh_observed_inputs,
                                                store=store, allow_policy_witness=witness_only)
            self._validate(planned, state, evidence, acquisition)
            old = _projection(state.container)
            store.confirm_durable(Chains(state.ledger, state.policy_log))
            if planned.step.operation == model.Operation.APPEND_PHASE_INTENT:
                self.projections.confirm_intent(old)
                point("phase-intent-confirmed-durable")
            elif not witness_only:
                self.projections.confirm(old)
            state, evidence, _ = self._snapshot(planned.target, acquisition, fresh_observed_inputs,
                                                store=store, allow_policy_witness=witness_only)
            after = self._validate(planned, state, evidence, acquisition)
            new = _projection(after.container)
            if state.ledger != after.ledger or state.policy_log != after.policy_log:
                policy = state.policy_log != after.policy_log
                source, destination = ((state.policy_log, after.policy_log) if policy
                                       else (state.ledger, after.ledger))
                require(destination.records[:-1] == source.records and old == new
                        and (state.ledger == after.ledger if policy else state.policy_log == after.policy_log),
                        "expected_single_supervisor_append")
                if planned.step.operation == model.Operation.APPEND_PHASE_INTENT:
                    require(destination.records[-1] == old.phase_intent, "phase_intent_prefix_unproved")
                store.compare_and_append((state.ledger.tail, state.policy_log.tail),
                                         destination.records[-1], lease, policy=policy, point=point)
            elif old != new:
                self.projections.publish(old, new, point)
            else:
                raise model.Refused("effect_requires_later_producer")
            actual, _, _ = self._snapshot(planned.target, acquisition, fresh_observed_inputs,
                                          store=store, allow_policy_witness=witness_only, sample_policy=False)
            require(actual.ledger == after.ledger and actual.policy_log == after.policy_log
                    and _projection(actual.container) == new, "supervisor_effect_readback_differs")
            return actual

    def custody_view(self, target, acquisition):
        check_supervisor_lifecycle(acquisition)
        if self.custody_observer is None:
            return CustodyView(None, None, True)
        try:
            view = self.custody_observer(target, acquisition)
            acquisition.check()
            require(isinstance(view, CustodyView), "custody_observation_unproved")
            return view
        except (OSError, host.HostUnknown, ValueError):
            return CustodyView(None, None, True)
