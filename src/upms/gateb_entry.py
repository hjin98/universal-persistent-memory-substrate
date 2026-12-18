"""Shared Gate B routing for supervisor entry points."""

from contextlib import ExitStack, contextmanager
from dataclasses import replace
from functools import wraps
from pathlib import Path
import os
import pwd
import re
import stat

from . import gateb_host as host, gateb_lock as locks, gateb_protocol as model
from .errors import UpmsError
from .gateb_adapter import HostObservation, SupervisorAdapter, Target, Transaction
from .gateb_ledger import Document, LedgerStore, Projections
from .gateb_nonce import NoncePublisher
from .gateb_owner_records import ScratchObservation, read_owner_records
from .gateb_recovery import observe_inventory


_PROJECTIONS = frozenset({
    model.Operation.PROJECT_PREPARED_JOURNAL, model.Operation.PROJECT_PREPARED_AUTHORITY,
    model.Operation.INSTALL_STAGE_FENCE, model.Operation.SETTLE_PREPARED,
})


def refusal(reason):
    # Host-reader detail may contain local paths. The command boundary returns
    # the protocol reason or a content-free observation failure.
    if not re.fullmatch(r"[a-z][a-z0-9_]*", reason):
        reason = "gate_b_observation_unproved"
    return UpmsError("schema_unsupported", reason=reason)


def _paths():
    return host.HostPaths()


def _present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def _read_owner(lock, paths):
    public = paths.etc / "upms-luks.d"
    path = public / "manifest.tsv"
    locks.check_owner_publication(lock, public)
    manifest = host.parse_manifest(locks.read_owner_file(lock, path))
    if manifest.revision < 8:
        return None
    if manifest.enrollment is None and not _present(public / "instance.tsv"):
        return None
    return read_owner_records(lock)


def _path_device(path, stack):
    """Pin the existing object or the deepest existing ancestor of a fresh path."""
    configured = Path(path)
    resolved = path = configured.resolve()
    while True:
        try:
            fd = os.open(path, os.O_PATH | os.O_NOFOLLOW | os.O_CLOEXEC)
        except FileNotFoundError:
            path = path.parent
            continue
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        if (stat.S_ISLNK(info.st_mode) or configured.resolve() != resolved
                or not os.path.samestat(info, path.stat())):
            raise refusal("target_allocation_unproved")
        return host._descriptor_stat(fd).st_dev


def _readiness(lock):
    reading = locks.observe_readiness(lock)
    if reading.status != "current":
        raise refusal("readiness_" + reading.status)
    return {item.protection.allocation: item for item in reading.observations}


def _idle_paths(cfg):
    if _present(Path(cfg.socket)):
        return False
    try:
        endpoint = os.open(cfg.pg_socket_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except FileNotFoundError:
        return True
    try:
        return not any(name.startswith(".s.PGSQL.") for name in os.listdir(endpoint))
    finally:
        os.close(endpoint)


def _classify(paths, targets, lock, stack):
    if not targets:
        raise refusal("target_allocation_unproved")
    # A missing mount under a known slot is still a managed target.
    slots = tuple(paths.mounts / name for name in host.ALLOCATIONS)
    if any(Path(path).is_relative_to(slot) or Path(path).resolve().is_relative_to(slot)
           for path in targets for slot in slots):
        return True
    observed = _readiness(lock)
    devices = {os.makedev(*chain.device) for chain in observed.values()}
    return any(_path_device(path, stack) in devices for path in targets)


def _targets(cfg, extra):
    if cfg is None:
        return tuple(extra)
    return tuple(path for path in (cfg.data_dir, getattr(cfg, "pg_data", None),
                                    getattr(cfg, "owner_dir", None), getattr(cfg, "service_dir", None),
                                    getattr(cfg, "socket", None), getattr(cfg, "pg_socket_dir", None),
                                    *extra) if path is not None)


class _Entry:
    def __init__(self, cfg, paths, lock, owner, stack, endpoint_locks):
        self.cfg = cfg
        self.paths = paths
        self.lock = lock
        self.owner = owner
        self.stack = stack
        self.endpoint_locks = endpoint_locks
        self.bound = False

    def _bind(self):
        if self.bound:
            return
        chains = _readiness(self.lock)
        pins = {}
        for role in model.ROLES:
            name = role.removeprefix("scratch:") if role in model.PROFILE_SCRATCH else "instance"
            path = self.paths.mounts / name
            if name == "instance":
                path /= role
            fd = host._open_directory(path)
            self.stack.callback(os.close, fd)
            pins[role] = path, fd

        def verify(acquisition, role, fd):
            name = role.removeprefix("scratch:") if role in model.PROFILE_SCRATCH else "instance"
            current = _readiness(acquisition)[name]
            info = host._descriptor_stat(fd)
            return (current == chains[name] and info.st_dev == os.makedev(*current.device)
                    and host._mount_id(fd, self.paths) == current.mount_id)

        self.session = self.stack.enter_context(locks.descriptor_session(self.lock, pins, verify))
        self.chains = chains

        def document(role, name):
            return Document(self.session.pins[role][1], name, (os.geteuid(),), name,
                            lambda: self.session.revalidate(self.lock))

        projections = Projections(document("custody", "authority"), document("custody", "journal"),
                                  document("stage", "marker"))
        self.adapter = SupervisorAdapter(projections, self._custody)
        self.bound = True

    def _directory(self, role):
        name = role.removeprefix("scratch:") if role in model.PROFILE_SCRATCH else "instance"
        chain = self.chains[name]
        fd = self.session.pins[role][1]
        inode = os.fstat(fd).st_ino
        generation = host.directory_object_witness(fd).value
        protection = chain.protection.luks_uuid or chain.filesystem_uuid
        object_id = locks.directory_object_id(chain.filesystem_uuid, chain.protection.kind,
                                              protection, inode, generation, "")
        return model.Directory(role, object_id, inode, chain.filesystem_uuid, chain.protection.kind,
                               inode_generation=generation, protection_identity=protection)

    def _target(self, transaction):
        self._bind()
        target = Target(self.owner.instance, self._directory("live"), transaction)
        if transaction is Transaction.IN_PROCESS and self.endpoint_locks is not None:
            # The adapter compares the whole live observation, including the
            # nonce paths. It re-observes at admission and each effect.
            target = replace(target, live=self._observed(target, self.lock).directories[0])
        return target

    def _require_no_retirement_requests(self):
        home = Path(pwd.getpwuid(os.geteuid()).pw_dir)
        try:
            with locks.trusted_directory(home, home / ".local/state/upms/retire-requests", os.geteuid()) as fd:
                if any(name.endswith(".tsv") for name in os.listdir(fd)):
                    raise model.Refused("protected_transaction_held_by_b0d")
        except FileNotFoundError:
            pass

    def _measure(self, target, acquisition):
        self.session.revalidate(acquisition)
        self._require_no_retirement_requests()

        def attest(state, lock):
            line = state.enrollment
            proofs = ()
            if line is not None and line.status == "pending":
                proofs = (model.Attestation(model.Check.FIRST, model.Actor.OWNER_TOOL, line.authorization),)
            return model.Evidence(state, proofs, lifecycle_lock=model.LockMode.SHARED,
                                  lifecycle_session=lock.identity)

        scratches = tuple(ScratchObservation(role, self.chains[role.removeprefix("scratch:")].protection.generation,
                                             self._directory(role))
                          for role in model.PROFILE_SCRATCH)
        policy = tuple(host.sample_memory_policy(self.paths).values())
        return HostObservation(self.session, tuple(self._directory(role) for role in model.PERSISTENT_ROLES),
                               scratches, (), None, attest, policy)

    def _inventory(self, target, acquisition, measured):
        if self.endpoint_locks is None:
            raise model.Refused("recovery_copy_namespace_exclusion_unproved")
        return observe_inventory(acquisition, measured, self.cfg.socket, *self.endpoint_locks,
                                 self.owner.manifest.enrollment[1])

    def _observed(self, target, acquisition):
        if self.cfg is None or self.endpoint_locks is None:
            raise model.Refused("recovery_copy_namespace_exclusion_unproved")
        # This consumer owns the configured live endpoint. Merely overlapping
        # an allocation is enough for a launch refusal but grants no admission.
        if not os.path.samestat(os.stat(self.cfg.pg_data), os.fstat(self.session.pins["live"][1])):
            raise model.Refused("target_allocation_unproved")
        measured = NoncePublisher(self.adapter, acquisition, Path(self.cfg.socket), *self.endpoint_locks,
                                  self._measure).observed_inputs(target, acquisition)
        return self._inventory(target, acquisition, measured).project(measured)

    def _custody(self, target, acquisition):
        return self._inventory(target, acquisition, self._measure(target, acquisition)).custody_view()

    def ordinary(self, transaction):
        try:
            target = self._target(transaction)
            result = self.adapter.ordinary(target, self.lock, self._observed)
            if not result.admitted:
                raise refusal(result.reason)
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable):
            raise refusal("target_allocation_unproved") from None

    def action(self, action, *, point=lambda _: None):
        try:
            target = self._target(Transaction.IN_PROCESS)
            plan = self.adapter.plan(action, target, self.lock, self._observed)
            return self.adapter.execute(plan, self._observed, self.lock, point=point)
        except model.Refused as error:
            if action == model.Action.PREPARE and str(error) == "current_proof_required":
                raise refusal("stopped_source_unproved") from None
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable):
            raise refusal("target_allocation_unproved") from None

    def reconcile(self, *, project=False, point=lambda _: None):
        try:
            target = self._target(Transaction.IN_PROCESS)
            result = self.adapter.reconcile_one(target, self.lock, self._observed)
            if project and result.plan is not None and result.plan.step.operation in _PROJECTIONS:
                return self.adapter.execute(result.plan, self._observed, self.lock, point=point)
            return result
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable):
            raise refusal("target_allocation_unproved") from None


@contextmanager
def route(cfg=None, *, extra=(), endpoint_locks=None, distinct=False, require_existing=False):
    """Keep the installed lifecycle acquisition through the caller's effect."""
    paths = _paths()
    root = paths.run.parent
    with ExitStack() as stack:
        try:
            if not _present(paths.run / "upms-luks/lifecycle.lock"):
                if _present(paths.etc / "upms-luks.d/manifest.tsv"):
                    raise refusal("lifecycle_lock_unavailable")
                entry, enrolled_host = None, False
            else:
                lock = stack.enter_context(locks.acquire(
                    root, actor="S", verifier=lambda actor, marker: host._verify_readiness(paths, actor, marker)))
                owner = _read_owner(lock, paths)
                enrolled_host = owner is not None and owner.manifest.enrollment is not None
                if owner is not None and not enrolled_host:
                    chains = LedgerStore(root / owner.ledger_path.lstrip("/"), lock).read()
                    if chains.ledger.records:
                        raise refusal("owner_enrollment_line_missing")
                entry = None
                if enrolled_host:
                    if require_existing and any(not Path(path).is_absolute() or not Path(path).is_dir()
                                                for path in extra):
                        raise refusal("target_allocation_unproved")
                    if _classify(paths, _targets(cfg, extra), lock, stack):
                        if not locks.read_gate_b_switch(lock):
                            raise refusal("gate_b_enablement_closed")
                        entry = _Entry(cfg, paths, lock, owner, stack, endpoint_locks)
                    if distinct and (entry is not None or not _idle_paths(cfg)):
                        raise refusal("distinct_target_unproved")
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable, RuntimeError, ValueError):
            raise refusal("target_allocation_unproved") from None
        yield entry, enrolled_host


@contextmanager
def admit(cfg=None, transaction=Transaction.IN_PROCESS, **scope):
    with route(cfg, **scope) as (entry, enrolled_host):
        if entry is not None:
            entry.ordinary(transaction)
        yield enrolled_host


def guarded(configure=None, transaction=Transaction.IN_PROCESS, *, paths=None):
    """Keep ordinary admission through the decorated service operation."""
    def decorate(function):
        @wraps(function)
        def guarded_operation(*args, **kwargs):
            cfg = configure(*args, **kwargs) if configure is not None else None
            extra = tuple(filter(None, paths(*args, **kwargs))) if paths is not None else ()
            with admit(cfg, transaction, extra=extra):
                return function(*args, **kwargs)
        return guarded_operation
    return decorate
