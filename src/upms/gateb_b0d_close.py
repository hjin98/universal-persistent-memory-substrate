"""Owner-close and shared last-use guards for the isolated B-0d mechanism."""

from contextlib import ExitStack
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
import math
import os
import stat
import time
from typing import Callable

from . import gateb_protocol as model
from .gateb_b0d_launch import empty_parent, role_path
from .gateb_b0d_lock import Held, acquire, allocation, identity, require, require_no_pending_close
from .gateb_lock import trusted_directory

PROPOSED_CLOSE_SECONDS = 10


@dataclass(frozen=True)
class Scope:
    request: model.Request
    boot: str
    mapping: str

    def encoded(self):
        return (json.dumps(asdict(self), sort_keys=True, separators=(",", ":")) + "\n").encode()


@dataclass(frozen=True)
class CloseOperations:
    """Direct synchronous effects. Callbacks must neither fork nor delegate effects."""

    observe: Callable
    publish: Callable
    exact_mounted: Callable
    references: Callable
    unmount: Callable
    exact_unmounted: Callable
    close_mapping: Callable
    exact_absent: Callable
    sync: Callable


@dataclass(frozen=True)
class Reference:
    """One reference in the complete sample supplied by the observation owner."""

    pid: int
    kind: str
    fd: int | None = None


def _noop(_):
    pass


def _time_left(deadline, clock):
    if clock() >= deadline:
        raise Held("b0d_close_deadline")


def _observe(operations, scope, acquisition, *, mounted, fresh=False):
    evidence = operations.observe(acquisition)
    if fresh and any(dict(item.close_intents).get(item.current) for item in evidence.state.scratches):
        raise Held("interrupted_close")
    if evidence.lifecycle_session != acquisition.identity or evidence.state.boot != scope.boot:
        raise Held("close_intent_binding_mismatch")
    slot = next((item for item in evidence.state.scratches if item.role == scope.request.role), None)
    if (slot is None or slot.request != scope.request or slot.current != scope.request.generation
            or slot.mapping != (scope.request.generation if mounted else None)):
        raise Held("close_intent_binding_mismatch")
    if any(item.check is model.Check.CLOSE_RESULT for item in evidence.attestations):
        raise Held("b0d_foreign_close_result")
    return evidence, slot


def _plan(evidence, operation, role):
    decision = model.reconcile(evidence.state, evidence)
    if decision.step is None or decision.step.operation != operation or decision.step.role != role:
        raise Held(decision.reason)
    return decision.step


def _publish(operations, step, evidence):
    expected = model.apply(evidence.state, step, actor=model.Actor.OWNER_TOOL, evidence=evidence)
    if operations.publish(step, expected) != expected:
        raise Held("b0d_owner_readback_unproved")


def _fresh_intent(fixture, operations, scope, owner, deadline, clock, cut):
    evidence, _ = _observe(operations, scope, owner, mounted=True, fresh=True)
    role = scope.request.role
    step = model.begin(evidence.state, model.Action.CLOSE, evidence,
                       actor=model.Actor.OWNER_TOOL, role=role)
    _time_left(deadline, clock)
    _write_exclusive(fixture.root / "close-execution", scope.encoded(), _noop)
    cut("after_execution_fence")
    _time_left(deadline, clock)
    if step.operation == model.Operation.WITHDRAW_RETIREMENT_READINESS:
        _publish(operations, step, evidence)
        evidence, _ = _observe(operations, scope, owner, mounted=True)
        step = model.begin(evidence.state, model.Action.CLOSE, evidence,
                           actor=model.Actor.OWNER_TOOL, role=role)
    if step.operation != model.Operation.BEGIN_OWNER_CLOSE:
        raise Held("close_intent_binding_mismatch")
    _time_left(deadline, clock)
    _publish(operations, step, evidence)


def close_requested(fixture, cutover, parent, scope, pins, operations, *,
                    deadline=None, clock=time.monotonic, cut=_noop):
    """Run one fresh authorized close, with refusal on every resumed physical prefix."""
    if deadline is None:
        deadline = clock() + PROPOSED_CLOSE_SECONDS
    if not math.isfinite(deadline):
        raise Held("b0d_close_deadline")
    cutover.require_active()
    _time_left(deadline, clock)
    with ExitStack() as locks:
        owner = locks.enter_context(acquire(fixture, scope="lifecycle", actor="O", mode="exclusive"))
        use = locks.enter_context(acquire(fixture, scope="use", actor="O", mode="exclusive",
                                          target=allocation(scope.request.role)))
        cutover.require_active()
        require_no_pending_close(fixture)
        _observe(operations, scope, owner, mounted=True, fresh=True)
        root = role_path(fixture.root, scope.request.role)
        if not pins or any(not pin.path.is_relative_to(root) for pin in pins):
            raise Held("b0d_pin_unproved")
        last_use(fixture, owner, (use,), parent, pins, operations.references)
        _time_left(deadline, clock)
        if operations.exact_mounted(scope, pins) is not True:
            raise Held("close_readiness_unverified")
        _time_left(deadline, clock)
        _fresh_intent(fixture, operations, scope, owner, deadline, clock, cut)
        cut("after_intent")
        _time_left(deadline, clock)
        last_use(fixture, owner, (use,), parent, pins, operations.references)
        if operations.exact_mounted(scope, pins) is not True:
            raise Held("close_readiness_unverified")
        evidence, _ = _observe(operations, scope, owner, mounted=True)
        step = _plan(evidence, model.Operation.CLOSE_REQUESTED_MAPPING, scope.request.role)
        for pin in pins:
            pin.close()
        last_use(fixture, owner, (use,), parent, (), operations.references)
        cut("before_unmount")
        if operations.exact_mounted(scope, ()) is not True:
            raise Held("close_readiness_unverified")
        _time_left(deadline, clock)
        operations.unmount(scope, flags=0)
        cut("after_unmount")
        last_use(fixture, owner, (use,), parent, (), operations.references)
        cut("before_mapper_close")
        if operations.exact_unmounted(scope) is not True:
            raise Held("b0d_unmount_unverified")
        operations.close_mapping(scope, deferred=False)
        cut("after_mapper_close")
        operations.sync()
        if operations.exact_absent(scope) is not True:
            raise Held("closed_mapping_identity_unverified")
        after = model.apply(evidence.state, step, actor=model.Actor.OWNER_TOOL, evidence=evidence)
        observed, _ = _observe(operations, scope, owner, mounted=False)
        if observed.state != after:
            raise Held("closed_mapping_identity_unverified")
        owner.check()
        use.check()
        cut("before_attribution")
        raw = scope.encoded()
        receipt = _write_exclusive(fixture.root / f"observed-close-{sha256(raw).hexdigest()}", raw, cut)
        # No resumed process can mint a result from the file. The direct executor
        # must reach this boundary in the same acquisition after its own readback.
        owner.check()
        use.check()
        if operations.exact_absent(scope) is not True:
            raise Held("closed_mapping_identity_unverified")
        observed, _ = _observe(operations, scope, owner, mounted=False)
        proof = model.Attestation(model.Check.CLOSE_RESULT, model.Actor.OWNER_TOOL,
                                  sha256(receipt).hexdigest(), scope.request.role, scope.request.generation)
        proved = replace(observed, attestations=(*observed.attestations, proof))
        completion = _plan(proved, model.Operation.RECORD_REQUEST_COMPLETION, scope.request.role)
        _publish(operations, completion, proved)
        cut("after_completion")
    retire_close_fence(fixture, cutover, scope, operations.observe, cut=cut)
    return receipt


def retire_close_fence(fixture, cutover, scope, observe, *, cut=_noop):
    """Release the execution hold after a fresh read of the exact durable completion."""
    cutover.require_active()
    with acquire(fixture, scope="lifecycle", actor="O", mode="exclusive") as owner:
        cutover.require_active()
        with trusted_directory(fixture.root, fixture.root, fixture.uid) as directory:
            name = "close-execution"
            raw = scope.encoded()
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
            with ExitStack() as stack:
                try:
                    fd = os.open(name, flags, dir_fd=directory)
                except FileNotFoundError:
                    fd = None
                if fd is not None:
                    stack.callback(os.close, fd)
                    info = os.fstat(fd)
                    if (not stat.S_ISREG(info.st_mode) or info.st_uid != fixture.uid
                            or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600
                            or os.read(fd, len(raw) + 1) != raw):
                        raise Held("close_intent_binding_mismatch")

                evidence = observe(owner)
                if evidence.state.boot != scope.boot:
                    raise Held("close_intent_binding_mismatch")
                try:
                    completion = _exact_completion(owner, scope.request, evidence)
                except model.Refused as error:
                    raise Held("interrupted_close") from error
                if completion != model.Completion(scope.request, scope.boot):
                    raise Held("close_intent_binding_mismatch")
                owner.check()
                cut("before_fence_unlink")
                if fd is not None:
                    visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if identity(visible) != identity(info) or os.pread(fd, len(raw) + 1, 0) != raw:
                        raise Held("close_intent_binding_mismatch")
                    os.unlink(name, dir_fd=directory)
                cut("after_fence_unlink")
                os.fsync(directory)
                cut("after_fence_parent_sync")
                require_no_pending_close(fixture)
                cut("after_fence_readback")
                return completion


def _exact_completion(owner, request, evidence):
    if evidence.lifecycle_session != owner.identity:
        raise Held("request_recheck_required")
    return model.retirement_completion(evidence.state, request, evidence, actor=model.Actor.OWNER_TOOL)


def re_report(fixture, cutover, request, observe):
    """Read an exact existing completion under a fresh owner acquisition."""
    cutover.require_active()
    with acquire(fixture, scope="lifecycle", actor="O", mode="exclusive") as owner:
        return _exact_completion(owner, request, observe(owner))


def last_use(fixture, lifecycle, use_locks, parent, pins, reference_snapshot, *, barrier=None):
    """Positive last-use check for close and for exact protected S effects."""
    require(lifecycle, fixture, "lifecycle")
    if (lifecycle.actor, lifecycle.mode) not in {("O", "exclusive"), ("S", "shared")} or not use_locks:
        raise Held("b0d_lock_scope_unproved")
    if parent.fixture is not fixture:
        raise Held("b0d_population_unproved")
    if lifecycle.actor == "S":
        if barrier is None:
            raise Held("b0d_lock_scope_unproved")
        require(barrier, fixture, "launch-barrier", actor="S", mode="exclusive")
    for use in use_locks:
        require(use, fixture, "use", actor=lifecycle.actor, mode="exclusive")
    empty_parent(parent)
    for pin in pins:
        if pin.fixture is not fixture:
            raise Held("b0d_pin_unproved")
        pin.check()
    allowed = frozenset(Reference(os.getpid(), "fd", pin.fd) for pin in pins)
    references = reference_snapshot(tuple(pin.fd for pin in pins))
    if not isinstance(references, tuple) or any(
            not isinstance(item, Reference) or item not in allowed for item in references):
        raise Held("b0d_last_use_unproved")


def protected_supervisor_effect(supervisor, *, roles, pins, references, authorize, effect, sync, readback):
    """An exact S protected effect with a caller's independent model authority."""
    fixture = supervisor.fixture
    lifecycle = supervisor.lifecycle
    require(lifecycle, fixture, "lifecycle", actor="S", mode="shared")
    with supervisor._transition, ExitStack() as stack:
        supervisor.cutover.require_active()
        require(lifecycle, fixture, "lifecycle", actor="S", mode="shared")
        supervisor.require_launch_healthy()
        barrier = stack.enter_context(acquire(fixture, scope="launch-barrier", actor="S", mode="exclusive"))
        use = tuple(stack.enter_context(acquire(fixture, scope="use", actor="S", mode="exclusive",
                                                target=target)) for target in sorted({allocation(role) for role in roles}))
        last_use(fixture, lifecycle, use, supervisor.parent, pins, references, barrier=barrier)
        if authorize(lifecycle) is not True:
            raise Held("b0d_protected_effect_unproved")
        effect()
        sync()
        lifecycle.check()
        barrier.check()
        for held in use:
            held.check()
        if readback() is not True:
            raise Held("b0d_protected_effect_unproved")


def _write_exclusive(target, raw, cut):
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open(target, flags, 0o600)
    with os.fdopen(fd, "w+b") as stream:
        stream.write(raw)
        stream.flush()
        cut("before_result_file_sync")
        os.fsync(stream.fileno())
        directory = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            cut("before_result_parent_sync")
            os.fsync(directory)
        finally:
            os.close(directory)
        cut("after_result_sync")
        stream.seek(0)
        if stream.read(len(raw) + 1) != raw or identity(os.fstat(fd)) != identity(target.lstat()):
            raise Held("closed_mapping_identity_unverified")
    return raw


def authorize_boot_observation(*, interrupted_close, earlier_boot, mapping):
    """A producer prefilter. No physical effect is authorized on this route."""
    if earlier_boot:
        if mapping != "absent":
            raise Held("earlier_boot_mapping_present_or_ambiguous")
        return
    if interrupted_close:
        raise Held("interrupted_close")
    if mapping not in {"usable", "absent"}:
        raise Held("unpublished_mapping_unverified")
