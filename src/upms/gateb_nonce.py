"""Descriptor-relative Gate B nonce effects, below the installed entry routing."""

from contextlib import contextmanager
import ctypes
from dataclasses import dataclass, replace
import os
from pathlib import Path
import stat
from types import MappingProxyType

from . import gateb_host as host, gateb_protocol as model
from .gateb_adapter import Target, _projection
from .gateb_ledger import Chains, LedgerStore, READ_FILE, require
from .gateb_owner_records import read_owner_records
from .gateb_b0d_launch import LIVE_PG
from .gateb_recovery import NONCE_NAMES, _checked_namespace, _reserved_copy_name


_PHYSICAL = frozenset((model.Operation.WRITE_NONCE_TEMPORARY, model.Operation.SYNC_NONCE_TEMPORARY,
                       model.Operation.RENAME_NONCE, model.Operation.SYNC_VISIBLE_NONCE,
                       model.Operation.SYNC_NONCE_DIRECTORY))


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@contextmanager
def _read_file(fd, name):
    try:
        opened = os.open(name, READ_FILE, dir_fd=fd)
    except FileNotFoundError:
        yield None, b"", None
        return
    try:
        info = os.fstat(opened)
        require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600
                and info.st_uid == os.geteuid() and info.st_nlink == 1
                and info.st_dev == os.fstat(fd).st_dev, "registration_nonce_path_unverified")
        raw = os.pread(opened, 33, 0)
        stamp = _stamp(info)
        require(_stamp(os.fstat(opened)) == stamp
                and _stamp(os.stat(name, dir_fd=fd, follow_symlinks=False)) == stamp,
                "registration_nonce_path_changed")
        yield opened, raw, stamp
    finally:
        os.close(opened)


def _rename_noreplace(fd, temporary, final):
    renameat2 = getattr(ctypes.CDLL(None, use_errno=True), "renameat2", None)
    require(renameat2 is not None, "registration_nonce_rename_unavailable")
    renameat2.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    renameat2.restype = ctypes.c_int
    if renameat2(fd, os.fsencode(temporary), fd, os.fsencode(final), 1):  # RENAME_NOREPLACE
        errno = ctypes.get_errno()
        raise OSError(errno, os.strerror(errno))


@dataclass(frozen=True)
class RegisteredAllocation:
    """Current measurement of the captured binding at a lower caller seam."""

    publisher: "NoncePublisher"
    target: Target
    binding: model.Binding

    def require_current(self, fd, role, *, endpoint, system_identifier="", pg_data=False):
        require(Path(endpoint) == self.publisher.endpoint, "registration_nonce_endpoint_changed")
        acquisition = self.publisher.acquisition
        observed = self.publisher.observed_inputs(self.target, acquisition)
        pins = self.publisher._pins(observed)
        locator = LIVE_PG if pg_data and role == "live" else role
        require(role == self.binding.role and locator in pins
                and os.path.samestat(os.fstat(fd), os.fstat(pins[locator][1])),
                "directory_continuity_unproved")
        directory = next((item for item in observed.directories if item.role == role), None)
        require(model._aid_location(directory, self.binding)
                and directory.system_identifier == system_identifier,
                "directory_continuity_unproved")
        require(model._registered(directory, self.binding), "registered_nonce_missing_or_unverified")
        rows = self.publisher._store().read().ledger
        require(bool(rows.records) and rows.records[0].kind == "enrolled"
                and rows.records[0].data[0] == self.target.instance
                and self.binding in model._history(rows).registrations, "registered_allocation_binding_unproved")
        self.publisher._pins(observed)
        return replace(self.target, live=observed.directories[0])

    def reconcile(self, fd, *, endpoint, system_identifier, pg_data=False):
        target = self.require_current(fd, "live", endpoint=endpoint, system_identifier=system_identifier,
                                      pg_data=pg_data)
        return self.publisher.adapter.reconcile_one(target, self.publisher.acquisition,
                                                   self.publisher.observed_inputs)


class NoncePublisher:
    """Join the B-1 validator to actual nonce I/O under held exclusion.

    R13 fixes the final and temporary basenames for each
    measured role. The publisher cannot plan an effect or install that route.
    Each receipt belongs to this publisher, one acquisition and one intent.
    """

    def __init__(self, adapter, acquisition, endpoint, cutover, lease, observe, paths=None):
        self.adapter = adapter
        self.acquisition = acquisition
        self.endpoint = Path(endpoint)
        self.cutover = cutover
        self.lease = lease
        self.observe = observe
        self.paths = MappingProxyType(dict.fromkeys(model.ROLES, NONCE_NAMES) if paths is None else dict(paths))
        require(set(self.paths) == set(model.ROLES)
                and all(type(final) is str and type(temporary) is str
                    and not _reserved_copy_name(role, final) and not _reserved_copy_name(role, temporary)
                    and (final, temporary) == NONCE_NAMES
                    for role, (final, temporary) in self.paths.items()), "registration_nonce_names_unverified")
        self._receipt = None
        self._pid = os.getpid()

    def _store(self):
        owner = read_owner_records(self.acquisition)
        return LedgerStore(self.acquisition.root / owner.ledger_path.lstrip("/"), self.acquisition)

    def _pins(self, observed):
        return _checked_namespace(self.acquisition, observed.descriptor_session, self.endpoint,
                                  self.cutover, self.lease)

    def observed_inputs(self, target, acquisition):
        require(acquisition is self.acquisition and self._pid == os.getpid(),
                "registration_nonce_acquisition_changed")
        observed = self.observe(target, acquisition)
        pins = self._pins(observed)
        rows = self._store().read().ledger.records
        intents = {row.data[0]: row for row in rows if row.kind == "nonce_registration_intent"}
        session = observed.descriptor_session.revalidate(acquisition)
        sync = None

        def directory(item):
            nonlocal sync
            if item is None:
                return item
            require(item.role in pins and item.role in self.paths, "registration_nonce_pin_unproved")
            fd = pins[item.role][1]
            require(os.fstat(fd).st_ino == item.inode, "registration_nonce_pin_unproved")
            final, temporary = self.paths[item.role]
            intent = intents.get(item.role)
            with _read_file(fd, final) as (linked, raw, final_stamp):
                final_value = "" if linked is None else raw.hex() if len(raw) == 32 else "unexpected"
            with _read_file(fd, temporary) as (linked, raw, temporary_stamp):
                if linked is None:
                    temporary_value = ""
                elif len(raw) == 32:
                    temporary_value = raw.hex()
                elif intent is not None and bytes.fromhex(intent.data[1]).startswith(raw):
                    temporary_value = "partial"
                else:
                    temporary_value = "unexpected"
            if self._receipt is not None and intent is not None:
                prefix, proof = self._receipt
                if prefix == (session, item.role, intent.digest, final_stamp, temporary_stamp):
                    sync = proof
            return replace(item, final=final_value, temporary=temporary_value)

        measured = replace(observed, directories=tuple(directory(item) for item in observed.directories),
                           scratches=tuple(replace(slot, directory=directory(slot.directory))
                                           for slot in observed.scratches))
        self._pins(measured)
        return replace(measured, nonce_sync=sync)

    def execute(self, plan, *, point=lambda _: None):
        """Run one admitted filesystem effect and read back the exact names."""
        step = plan.step
        require(step.operation is not model.Operation.REMOVE_PARTIAL_NONCE_TEMPORARY,
                "protected_transaction_held_by_b0d")
        require(step.operation in _PHYSICAL, "registration_nonce_effect_unavailable")
        self.adapter.validate(plan, self.observed_inputs, self.acquisition)
        store = self._store()
        with store.serialize() as writer:
            self.adapter.validate(plan, self.observed_inputs, self.acquisition)
            store.confirm_durable(Chains(step.before.ledger, step.before.policy_log))
            self.adapter.projections.confirm(_projection(step.before.container))
            measured = self.observed_inputs(plan.target, self.acquisition)
            self.adapter.validate(plan, self.observed_inputs, self.acquisition)
            require(step.role in self.paths, "registration_nonce_names_unverified")
            pins = self._pins(measured)
            fd = pins[step.role][1]
            writer.check()
            session = measured.descriptor_session.revalidate(self.acquisition)
            require(session == step.before.descriptor_session, "registration_nonce_pin_unproved")
            before = model._directory(step.before, step.role)
            after = model._directory(step.after, step.role)
            row = next(item for item in reversed(step.before.ledger.records)
                       if item.kind == "nonce_registration_intent" and item.data[0] == step.role)
            nonce = (after.temporary if step.operation in
                     (model.Operation.WRITE_NONCE_TEMPORARY, model.Operation.SYNC_NONCE_TEMPORARY) else after.final)
            require(nonce == row.data[1], "registration_nonce_plan_differs")
            final, temporary = self.paths[step.role]
            if step.role in model.PROFILE_SCRATCH:
                self._require_scratch_root(step, pins[step.role])
            self._receipt = None
            affected = self._perform(fd, step.operation, final, temporary, nonce, point)
            actual = self.observed_inputs(plan.target, self.acquisition)
            obtained = (next(item for item in actual.directories if item.role == step.role)
                        if step.role in model.PERSISTENT_ROLES else
                        next(slot.directory for slot in actual.scratches if slot.role == step.role))
            require(obtained == replace(before, final=after.final, temporary=after.temporary),
                    "registration_nonce_readback_differs")
            writer.check()
            with _read_file(fd, final) as (_, _, final_stamp), _read_file(fd, temporary) as (_, _, temp_stamp):
                expected = temp_stamp if after.temporary else final_stamp
                require(expected == affected, "registration_nonce_readback_differs")
                if step.after.nonce_sync is not None:
                    self._receipt = ((session, step.role, row.digest, final_stamp, temp_stamp), step.after.nonce_sync)
            return actual

    def _require_scratch_root(self, step, pin):
        reading = host.observe_readiness(self.acquisition)
        require(reading.status == "current" and reading.projection == step.before.readiness,
                "registration_nonce_readiness_unproved")
        allocation = step.role.removeprefix("scratch:")
        chain = next((item for item in reading.observations if item.protection.allocation == allocation), None)
        path, fd = pin
        info = host._descriptor_stat(fd)
        require(chain is not None and chain.scratch_scopes is not None and chain.storage_root_inode is not None
                and path == Path("mnt/upms") / allocation
                and (chain.storage_root_inode, os.makedev(*chain.device)) == (info.st_ino, info.st_dev),
                "registration_nonce_pin_unproved")

    @staticmethod
    def _perform(fd, operation, final, temporary, nonce, point):
        if operation is model.Operation.WRITE_NONCE_TEMPORARY:
            opened = os.open(temporary, os.O_WRONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_CREAT | os.O_EXCL,
                             0o600, dir_fd=fd)
            try:
                point("nonce-before-write")
                require(os.write(opened, bytes.fromhex(nonce)) == 32, "registration_nonce_partial_write")
                stamp = _stamp(os.fstat(opened))
                point("nonce-written")
            finally:
                os.close(opened)
            return stamp
        name = temporary if operation in (model.Operation.SYNC_NONCE_TEMPORARY, model.Operation.RENAME_NONCE) else final
        with _read_file(fd, name) as (opened, raw, stamp):
            require(opened is not None and raw.hex() == nonce, "registration_nonce_path_changed")
            if operation is model.Operation.RENAME_NONCE:
                _rename_noreplace(fd, temporary, final)
                stamp = _stamp(os.fstat(opened))
                point("nonce-renamed")
            elif operation is model.Operation.SYNC_NONCE_DIRECTORY:
                os.fsync(fd)
                point("nonce-parent-synced")
            else:
                os.fsync(opened)
                point("nonce-temporary-synced" if name == temporary else "nonce-final-synced")
            return stamp
