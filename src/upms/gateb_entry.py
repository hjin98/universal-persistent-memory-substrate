"""Shared Gate B routing for supervisor entry points."""

from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
from dataclasses import replace
import fcntl
from functools import wraps
from hashlib import sha256
import json
from pathlib import Path
import os
import pwd
import re
import secrets
import stat
import sys
import tempfile

from . import gateb_b0d_lock, gateb_host as host, gateb_lock as locks, gateb_protocol as model
from .config import pg_data_path
from .errors import UpmsError
from .gateb_adapter import HostObservation, SupervisorAdapter, Target, Transaction
from .gateb_first_write import LIVE_PG, stopped_system_identifier
from .gateb_ledger import Chains, Document, LedgerStore, Projections, check_supervisor_lifecycle
from .gateb_nonce import NoncePublisher
from .gateb_owner_records import ScratchObservation, read_owner_records
from .gateb_project_quota import ProjectQuota
from .gateb_recovery import check_live_project, observe_disposition_inventory, observe_inventory, prospective_copies
from .gateb_storage import INSTANCE_PROJECTS
from .instance_layout import check_live_inventory


_PROJECTIONS = frozenset({
    model.Operation.PROJECT_PREPARED_JOURNAL, model.Operation.PROJECT_PREPARED_AUTHORITY,
    model.Operation.INSTALL_STAGE_FENCE, model.Operation.SETTLE_PREPARED,
})

_endpoint_scope = ContextVar("gate_b_endpoint_scope", default=None)
_POLICY_PROBES = ("swap", "resume", "hibernation", "crash_kernel", "core_pattern", "dumpable", "core_limit")
_SCRATCH = tuple(role.removeprefix("scratch:") for role in model.PROFILE_SCRATCH)
SCRATCH_REFUSALS = ("scratch_target_unadmitted", "target_allocation_unproved")
_NONCE_BYTES = 32
# gateb_lock issues randbits(256) + 1. Size future rows at its maximum width.
_MAX_DESCRIPTOR_SESSION = 2**256


def _attestation(check, instance, enrollment, *, incident="", **payload):
    origin = model.Actor.SUPERVISOR
    content = dict(domain="upms.gate-b.attestation", version=1, check=check.value, origin=origin.value,
                   instance=instance, enrollment=enrollment, **payload)
    if incident:
        content["incident"] = incident
    return model.Attestation(check, origin, sha256(model._record_bytes(content)).hexdigest(),
                             incident=incident)


def _prepare_file_sizes(state, history, head, attempt, directories):
    """Bound the next uninterrupted pre-launch route using the actual codecs."""
    digest = model.ZERO  # Every record predecessor and digest has this width.
    files = dict.fromkeys(("instance", *model.PROFILE_SCRATCH), ())
    reserve = []
    if head is None:
        generations = model._current_set(state.scratches)
        bindings = tuple(
            next((old for old in reversed(history.registrations)
                  if old.role == item.role and model._aid_location(item, old)),
                 model.Binding(item.role, item.protection, item.filesystem, item.inode,
                               item.object_id, "00" * _NONCE_BYTES, item.system_identifier,
                               item.inode_generation, _MAX_DESCRIPTOR_SESSION, item.protection_identity))
            for item in directories)
        reserve.append((model.Phase.PREPARED, (generations, bindings)))
    else:
        generations, bindings = head.data
    if head is None or history.fact("prepared_settled") is None:
        reserve.append(("prepared_settled", (digest,)))
        # B-1 writes one temporary per projection. The final replaces that
        # temporary, while the other projection files can all coexist.
        for raw, current in (
            (model._record_bytes(digest), head is not None and state.container.journal == head.digest),
            (model._record_bytes(dict(authority=digest, phase_intent=None, retained_intent=None)),
             head is not None and state.container.authority == head.digest),
            (model._record_bytes(attempt), head is not None and state.container.stage_marker == attempt),
        ):
            if not current:
                files["instance"] += (len(raw),)
    for binding in bindings:
        if binding in history.registrations:
            continue
        role = binding.role
        if head is None or history.scratch_fact("nonce_registration_intent", role) is None or role in model.PERSISTENT_ROLES:
            reserve.append(("nonce_registration_intent", (role, binding.nonce, digest, _MAX_DESCRIPTOR_SESSION)))
        reserve.append(("registered", (binding,)))
        allocation = "instance" if role in model.PERSISTENT_ROLES else role
        files[allocation] += (_NONCE_BYTES,)
    reserve.append(("inventory", (digest, generations)))
    # At the final append, both the visible predecessor and the replacement
    # are at their largest. The sampled free space already excludes the prefix.
    visible_bytes = len(Chains(state.ledger, state.policy_log).encode())
    appended_bytes = [1 + len(model.encode_record(model._record(kind, attempt, data, digest)))
                      for kind, data in reserve]
    predecessor_bytes = visible_bytes + sum(appended_bytes[:-1])
    files["external_ledger"] = (predecessor_bytes + appended_bytes[-1],)
    return files, (visible_bytes, predecessor_bytes)


def _require_prepare_capacity(available, sizes, *, growing_predecessor=None):
    block_size = available.block_size
    # Round each file independently. Keep a fragment for each new directory
    # entry as well as the file's contents and its inode.
    blocks = sum((size + block_size - 1) // block_size + 1 for size in sizes)
    if growing_predecessor is not None:
        visible_bytes, predecessor_bytes = growing_predecessor
        blocks += ((predecessor_bytes + block_size - 1) // block_size
                   - (visible_bytes + block_size - 1) // block_size)
    demand = host.CapacityDemand(blocks, len(sizes), block_size)
    host.require_capacity(available, demand)
    return demand.blocks, demand.inodes, demand.block_size


@contextmanager
def endpoint_scope(cfg, acquisitions):
    """Pass the serving endpoint's acquisitions to nested admissions."""
    token = _endpoint_scope.set((cfg, acquisitions))
    try:
        yield
    finally:
        _endpoint_scope.reset(token)


def endpoint_locks_for(cfg, extra=()):
    scope = _endpoint_scope.get()
    if scope is not None:
        serving, acquisitions = scope
        if (cfg is not None and cfg.socket == serving.socket
                or cfg is None and any(Path(path).resolve().is_relative_to(Path(serving.data_dir).resolve())
                                       for path in extra)):
            return acquisitions
    return None


def refusal(reason):
    # Host-reader detail may contain local paths. The command boundary returns
    # the protocol reason or a content-free observation failure.
    if not re.fullmatch(r"[a-z][a-z0-9_]*", reason):
        reason = "gate_b_observation_unproved"
    return UpmsError("schema_unsupported", reason=reason)


def _paths():
    return host.HostPaths()


def _uses_successor_locks(root):
    try:
        return (root / "run/upms-luks/lifecycle.lock").lstat().st_mode & 0o777 == 0
    except FileNotFoundError:
        return False


def _lock_namespace(root):
    fixture = root == getattr(sys, "_upms_fixture_bound", None)
    uid, gid = (os.geteuid(), os.getegid()) if fixture else (0, 0)
    namespace = gateb_b0d_lock.Namespace.observe(root, owner_uid=uid, owner_gid=gid)
    if namespace is None:
        raise gateb_b0d_lock.Held("b0d_mixed_lock_protocol")
    return namespace


def _successor_selection(acquisition):
    """Read the custodian's staged selector under the current lifecycle lock."""
    check_supervisor_lifecycle(acquisition)
    owner = acquisition._uid
    try:
        with locks.trusted_directory(acquisition.root, acquisition.root / "etc", owner) as directory:
            name = "upms-gateb-successor.json"
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                         dir_fd=directory)
            with os.fdopen(fd, "rb") as stream:
                before = os.fstat(stream.fileno())
                raw = stream.read(4097)
                visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if (not stat.S_ISREG(before.st_mode) or before.st_uid != owner or before.st_nlink != 1
                    or stat.S_IMODE(before.st_mode) not in {0o600, 0o640, 0o644} or len(raw) > 4096
                    or not os.path.samestat(before, visible) or before.st_ctime_ns != visible.st_ctime_ns):
                raise model.Refused("gate_b_successor_selector_unproved")
        plan = json.loads(raw)
        canonical = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
        if raw != canonical or type(plan) is not dict or set(plan) != {"eligible_after_amendment", "enabled"}:
            raise model.Refused("gate_b_successor_selector_unproved")
        stages = {"F-launch": ["B-3 launcher", "B-3 sinks"], "F-selected": ["B-4 retirement"],
                  "F-capture": ["B-5b capture"]}
        selection = plan["enabled"]
        if (plan["eligible_after_amendment"] != stages or type(selection) is not list
                or any(type(item) is not str or item not in stages for item in selection)
                or selection != sorted(set(selection))):
            raise model.Refused("gate_b_successor_selector_unproved")
    except FileNotFoundError:
        return frozenset()
    except (OSError, UnicodeError, ValueError, locks.LockUnavailable) as error:
        raise model.Refused("gate_b_successor_selector_unproved") from error
    acquisition.check()
    return frozenset(selection)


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


def _path_device(path, stack, *, directory=False):
    """Pin the existing object or the deepest existing ancestor of a fresh path."""
    configured = Path(path)
    resolved = path = configured.resolve(strict=directory)
    flags = os.O_PATH | os.O_NOFOLLOW | os.O_CLOEXEC
    if directory:
        flags |= os.O_DIRECTORY
    while True:
        try:
            fd = os.open(path, flags)
        except FileNotFoundError:
            if directory:
                raise
            path = path.parent
            continue
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        visible = configured if directory else path
        if (stat.S_ISLNK(info.st_mode) or configured.resolve(strict=directory) != resolved
                or not os.path.samestat(info, visible.stat())):
            raise refusal("target_allocation_unproved")
        return resolved, host._descriptor_stat(fd).st_dev


def _readiness(lock):
    reading = host.observe_readiness(lock)
    if reading.status != "current":
        raise refusal("readiness_" + reading.status)
    return reading


def _scratch_unmapped(paths):
    """Use the host reader's sysfs and mount-table observations for every slot."""
    try:
        with ExitStack() as held:
            mapper = os.open(paths.dev / "mapper", host._DIRECTORY_FLAGS)
            held.callback(os.close, mapper)
            block = os.open(paths.sys / "block", host._DIRECTORY_FLAGS)
            held.callback(os.close, block)
            mapped_names = {host._single_line(host._below(paths.sys / "block" / node, paths.sys) / "dm/name")
                            for node in os.listdir(block) if node.startswith("dm-")}
            if any(not re.fullmatch(r"[A-Za-z0-9+_.-]+", name) for name in mapped_names):
                return False
            devices = set(os.listdir(mapper))
            return all("upms-" + name not in devices and "upms-" + name not in mapped_names
                       and not host._mounts(paths.proc / "self/mountinfo", 0, str(paths.mounts / name), (-1, -1))
                       for name in _SCRATCH)
    except (OSError, RuntimeError):
        return False


def scratch_refusal(*targets, followed=()):
    """Return why any target must be refused before its first effect, or None off scratch.

    This needs no readiness. Without a default bind nothing admits a scratch
    target. A slot is reserved before it is mounted. What each followed
    directory routes elsewhere is a target too.
    """
    # A rename during the reading leaves it unresolved. Only a lasting one refuses.
    for _ in range(3):
        reason = _scratch_reading(targets, followed)
        if reason != "target_allocation_unproved":
            break
    return reason


def _routed(directory):
    """Entries that lead out of a directory: links, and mounts on another device."""
    try:
        device = os.stat(directory).st_dev
        with os.scandir(directory) as entries:
            for entry in entries:
                try:
                    if entry.is_symlink() or entry.stat(follow_symlinks=False).st_dev != device:
                        yield entry.path
                except FileNotFoundError:
                    pass
    except (FileNotFoundError, NotADirectoryError):
        pass


def _mounted_devices(paths, slots):
    """Devices mounted at a slot, and its allocation mapping mounted anywhere."""
    devices = set()
    for name, places in slots.items():
        # A name that leads nowhere is unresolved, not absent.
        node = paths.dev / f"mapper/upms-{name}"
        mapping = host._source_stat(node.resolve(strict=True)).st_rdev if _present(node) else None
        # Without a mapping, an absent slot carries no mount.
        for slot in places:
            if mapping is None and not _present(Path(slot)):
                continue
            identity = (-1, -1) if mapping is None else (os.major(mapping), os.minor(mapping))
            devices.update(os.makedev(*row.device) for row in host._mounts(
                paths.proc / "self/mountinfo", 0, slot, identity).values()
                if row.target == slot or row.device == identity)
    return devices


def _scratch_reading(targets, followed):
    paths = _paths()
    try:
        slots = {name: {str(paths.mounts / name), os.path.realpath(paths.mounts / name)} for name in _SCRATCH}
        below = tuple(place + "/" for places in slots.values() for place in places)
        unread = False
        targets = set(map(Path, targets))
        for directory in followed:
            try:
                targets.update(map(Path, _routed(directory)))
            except OSError:
                unread = True
        # A target's directory also receives its locks, temporaries and staging.
        named = {place for path in targets for place in (path, path.parent)}
        if any((place + "/").startswith(below) for path in named
               # abspath keeps two leading slashes, which name the same root.
               for place in (os.path.abspath(path).replace("//", "/"), os.path.realpath(path))):
            return "scratch_target_unadmitted"
        devices = _mounted_devices(paths, slots)
        if not devices:
            return None
        if unread:
            return "target_allocation_unproved"
        if not all(path.is_absolute() for path in named):
            return "target_allocation_unproved"
        with ExitStack() as held:
            if any(_path_device(path, held)[1] in devices for path in named):
                return "scratch_target_unadmitted"
    except (OSError, UpmsError, RuntimeError, ValueError):
        return "target_allocation_unproved"
    return None


def require_off_scratch(*targets, followed=()):
    reason = scratch_refusal(*targets, followed=followed)
    if reason is not None:
        raise refusal(reason)


def temporary_parent():
    """Choose tempfile's directory. Its own choice writes a probe before a caller can classify it."""
    for candidate in ((tempfile.tempdir,) if tempfile.tempdir is not None
                      else tempfile._candidate_tempdir_list()):
        candidate = os.path.abspath(candidate)
        require_off_scratch(candidate)
        try:
            with tempfile.TemporaryFile(dir=candidate, buffering=0) as probe:
                probe.write(b"upms")
        except OSError:
            continue
        return candidate
    raise FileNotFoundError("no usable temporary directory")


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


def _require_distinct(cfg, entry):
    try:
        if entry is not None or not _idle_paths(cfg):
            raise refusal("distinct_target_unproved")
    except OSError:
        raise refusal("target_allocation_unproved") from None


def _classify(paths, targets, lock, stack, *, pg_data=None):
    if not targets:
        raise refusal("target_allocation_unproved")
    # A missing mount under a known slot is still a managed target.
    slots = tuple(paths.mounts / name for name in host.ALLOCATIONS)
    pg_device = None
    if pg_data is not None:
        # PGDATA must name an existing directory. Unlike an output path, it
        # cannot be classified by falling back to an existing parent.
        resolved, pg_device = _path_device(pg_data, stack, directory=True)
        if any(pg_data.is_relative_to(slot) or resolved.is_relative_to(slot) for slot in slots):
            return True
    if any(Path(path).is_relative_to(slot) or Path(path).resolve().is_relative_to(slot)
           for path in targets for slot in slots):
        return True
    observed = _readiness(lock)
    devices = {os.makedev(*chain.device) for chain in observed.observations}
    return pg_device in devices or any(_path_device(path, stack)[1] in devices for path in targets)


def _targets(cfg, extra):
    if cfg is None:
        return tuple(extra)
    return tuple(path for path in (cfg.data_dir, getattr(cfg, "configured_data_dir", None),
                                    getattr(cfg, "pg_data", None),
                                    getattr(cfg, "owner_dir", None), getattr(cfg, "service_dir", None),
                                    getattr(cfg, "socket", None), getattr(cfg, "pg_socket_dir", None),
                                    *getattr(cfg, "configured_credentials", ()),
                                    *extra) if path is not None)


def _require_external_paths(paths, targets, *, chains=None, probe_unmapped=False):
    slots = {name: paths.mounts / name for name in host.ALLOCATIONS}
    if (not all(path.is_absolute() for path in targets)
            or any(path.is_relative_to(slot) or path.resolve().is_relative_to(slot)
                   for path in targets for slot in slots.values())):
        raise model.Refused("target_allocation_unproved")
    devices = ({os.makedev(*chain.device) for chain in chains.values()} if chains
               else _mounted_devices(paths, {name: {str(slot)} for name, slot in slots.items()}))
    with ExitStack() as held:
        if (devices or probe_unmapped) and any(_path_device(path, held)[1] in devices for path in targets):
            raise model.Refused("target_allocation_unproved")


def require_external_socket_parent(cfg, paths):
    """Check where the endpoint locks can write, without binding the instance."""
    try:
        _require_external_paths(paths, (Path(cfg.socket).parent,))
    except (OSError, ValueError, RuntimeError):
        raise refusal("target_allocation_unproved") from None


def _require_ordinary_targets(cfg, extra, data_dir):
    """Classify every operand, and what PostgreSQL and the service follow out of their directories."""
    def fields(*names):
        return [value for name in names if (value := getattr(cfg, name, None)) is not None]

    clusters = fields("pg_data") + ([] if data_dir is None else [pg_data_path(data_dir)])
    directories = fields("data_dir") + ([] if data_dir is None else [data_dir])
    require_off_scratch(
        *_targets(cfg, extra), *fields("key_store", "objects", "local_log"), *directories, *clusters,
        followed=(*directories, *fields("owner_dir", "service_dir"), *clusters,
                  *(os.path.join(cluster, "pg_tblspc") for cluster in clusters)))


class _Entry:
    def __init__(self, cfg, paths, lock, owner, stack, endpoint_locks):
        self.cfg = cfg
        self.paths = paths
        self.lock = lock
        self.owner = owner
        self.stack = stack
        self.endpoint_locks = endpoint_locks
        self.bind_mode = None
        self.restricted_disposition = False

    def reader_handoff(self, state):
        """Bind the exact INVENTORY destinations before the B-5b demand gate."""
        if not {"F-launch", "F-capture"} <= _successor_selection(self.lock):
            raise model.Refused("protected_transaction_held_by_b0d")
        if not _uses_successor_locks(self.lock.root):
            raise model.Refused("protected_transaction_held_by_b0d")
        self.session.revalidate(self.lock)
        history = model._history(state.ledger)
        inventory = history.fact("inventory")
        if (history.head is None or inventory is None or state.enrollment is None
                or inventory.data != (history.head.digest, model._current_set(state.scratches))):
            raise model.Refused("reader_inventory_unproved")
        sinks = prospective_copies(state.enrollment.identity, history.head.attempt,
                                   generations=dict(inventory.data[1]))
        if any((copy.role if copy.scope is None else (copy.role, copy.scope)) not in self.session.pins
               for copy in sinks):
            raise model.Refused("recovery_copy_allocation_unavailable")
        self._require_stopped_live(state.container.directories[0].system_identifier)
        # The B-5a preflight covers only through INVENTORY. B-5b must supply
        # the full measured profile demand and the independently checked
        # installed launcher before this handoff can issue a READER proof.
        raise model.Refused("reader_full_demand_unproved")

    def _observe_current_chain(self, acquisition, records, name, fd):
        current = records[name]
        if not current.preallocated or not current.metadata_csum:
            raise model.Refused("target_allocation_unproved")
        backing = acquisition.root / current.protection.backing_path.lstrip("/")
        current = replace(current, protection=replace(current.protection, backing_path=str(backing)))
        return host._observe_chain(fd, current, self.paths)[0]

    def _require_bind_mode(self, mode):
        if self.bind_mode not in (None, mode):
            raise model.Refused("gate_b_entry_operation_changed")

    def _bind(self, *, disposition_only=False, owner_policy=False, full_identity=False):
        mode = "owner_policy" if owner_policy else "disposition" if disposition_only else "default"
        restricted = mode != "default"
        self._require_bind_mode(mode)
        if self.bind_mode is not None:
            if full_identity and LIVE_PG not in self.session.pins:
                raise model.Refused("target_allocation_unproved")
            return
        ready = None if restricted else _readiness(self.lock)
        chains = {} if ready is None else {item.protection.allocation: item for item in ready.observations}
        records = {item.name: item for item in self.owner.manifest.current}
        if restricted:
            line = self.owner.manifest.enrollment
            if line is None or line[-1] != "active":
                raise model.Refused("active_enrollment_required")
            required = {"instance"} if owner_policy else set(host.ALLOCATIONS)
            if not required <= records.keys():
                raise model.Refused("recovery_copy_allocation_unavailable")

            def observe_chain(acquisition, name, fd):
                if (host.observe_readiness(acquisition).status != "absent"
                        or read_owner_records(acquisition) != self.owner):
                    raise model.Refused("readiness_unproved")
                return self._observe_current_chain(acquisition, records, name, fd)

        self.restricted_disposition = disposition_only and _scratch_unmapped(self.paths)
        roles = model.PERSISTENT_ROLES if self.restricted_disposition or owner_policy else model.ROLES
        pins = {}
        for role in roles:
            name = role.removeprefix("scratch:") if role in model.PROFILE_SCRATCH else "instance"
            path = self.paths.mounts / name
            if name == "instance":
                path /= role
            fd = host._open_directory(path)
            self.stack.callback(os.close, fd)
            pins[role] = path, fd
            if restricted:
                chain = observe_chain(self.lock, name, fd)
                if chains.setdefault(name, chain) != chain:
                    raise model.Refused("target_allocation_unproved")
            elif role in model.PROFILE_SCRATCH and chains[name].scratch_scopes is not None:
                scopes = self.stack.enter_context(host.storage_scope_fds(fd, chains[name], self.paths))
                for scope, scope_fd in scopes.items():
                    pins[role, scope.name] = path / scope.name, scope_fd

        if full_identity:
            live_path, live_fd = pins["live"]
            pg = os.open("pg", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                         dir_fd=live_fd)
            self.stack.callback(os.close, pg)
            pins[LIVE_PG] = live_path / "pg", pg

        def verify(acquisition, role, fd):
            if role == LIVE_PG:
                return self._verify_live_pg(pins["live"][1], fd, chains["instance"].mount_id)
            if isinstance(role, tuple):
                # The role recheck verified the current rows and visible scope
                # objects. The session also compares each visible scope to fd.
                name = role[0].removeprefix("scratch:")
                return host._mount_id(fd, self.paths) == chains[name].mount_id
            name = role.removeprefix("scratch:") if role in model.PROFILE_SCRATCH else "instance"
            if restricted:
                current = observe_chain(acquisition, name, fd)
            else:
                # The live role is present in every default session. Check the
                # complete readiness proof once per revalidation, then join
                # each pinned role to the frozen set.
                if role == "live" and _readiness(acquisition) != ready:
                    return False
                current = chains[name]
            info = host._descriptor_stat(fd)
            return (current == chains[name] and info.st_dev == os.makedev(*current.device)
                    and host._mount_id(fd, self.paths) == current.mount_id)

        self.session = self.stack.enter_context(locks.descriptor_session(self.lock, pins, verify))
        self.chains = chains
        self.readiness_projection = None if ready is None else ready.projection

        def document(role, name):
            return Document(self.session.pins[role][1], name, (os.geteuid(),), name,
                            lambda: self.session.revalidate(self.lock))

        projections = Projections(document("custody", "authority"), document("custody", "journal"),
                                  document("stage", "marker"))
        self.adapter = SupervisorAdapter(projections, self._custody)
        self.bind_mode = mode

    def _verify_live_pg(self, live, pg, mount):
        directory = os.fstat(pg)
        parent = os.fstat(live)
        if (directory.st_dev != parent.st_dev or directory.st_uid != os.geteuid()
                or host._mount_id(pg, self.paths) != mount
                or not os.path.samestat(directory, os.stat("pg", dir_fd=live, follow_symlinks=False))
                or not os.path.samestat(parent, os.stat("..", dir_fd=pg, follow_symlinks=False))):
            return False
        try:
            project = INSTANCE_PROJECTS["live"][0]
            ProjectQuota(live, ioctl=fcntl.ioctl).check_tag(pg, project)
        except (OSError, ValueError):
            return False
        return True

    def _require_stopped_live(self, identifier):
        self.session.revalidate(self.lock)
        if (not identifier or LIVE_PG not in self.session.pins
                or stopped_system_identifier(self.session.pins[LIVE_PG][1]) != identifier):
            raise model.Refused("stopped_source_unproved")
        live, pg = self.session.pins["live"][1], self.session.pins[LIVE_PG][1]
        try:
            check_live_inventory(live, pg)
            check_live_project(live, pg)
        except (OSError, ValueError):
            raise model.Refused("live_instance_inventory_unproved") from None
        if stopped_system_identifier(pg) != identifier:
            raise model.Refused("stopped_source_unproved")
        self.session.revalidate(self.lock)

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

    def _measure_directories(self, acquisition, scratches):
        self._require_no_retirement_requests()

        def attest(state, lock):
            line = state.enrollment
            proofs = ()
            if line is not None and line.status == "pending":
                proofs = (model.Attestation(model.Check.FIRST, model.Actor.OWNER_TOOL, line.authorization),)
            return model.Evidence(state, proofs, lifecycle_lock=model.LockMode.SHARED,
                                  lifecycle_session=lock.identity)

        policy = tuple(host.sample_memory_policy(self.paths).values())
        return HostObservation(self.session, tuple(self._directory(role) for role in model.PERSISTENT_ROLES),
                               scratches, (), None, attest, policy, readiness=self.readiness_projection)

    def _measure(self, target, acquisition):
        self.session.revalidate(acquisition)
        scratches = tuple(ScratchObservation(role, self.chains[role.removeprefix("scratch:")].protection.generation,
                                             self._directory(role))
                          for role in model.PROFILE_SCRATCH)
        return self._measure_directories(acquisition, scratches)

    def _disposition_observed(self, target, acquisition):
        self.session.revalidate(acquisition)
        self._require_configured_live(require_pg=False)
        if self.restricted_disposition and not _scratch_unmapped(self.paths):
            raise model.Refused("scratch_mapping_absence_unproved")
        if not self.restricted_disposition:
            measured = self._measure(target, acquisition)
            return self._inventory(target, acquisition, measured).project(measured)
        measured = self._measure_directories(
            acquisition, tuple(ScratchObservation(role, None, None) for role in model.PROFILE_SCRATCH))
        result = observe_disposition_inventory(acquisition, measured, self.cfg.socket, *self.endpoint_locks,
                                               self.owner.manifest.enrollment[1])
        if not _scratch_unmapped(self.paths):
            raise model.Refused("scratch_mapping_absence_unproved")
        return result

    def _prepare_capacity(self, state, history, head, attempt, directories, session, acquisition):
        files, ledger_predecessor = _prepare_file_sizes(state, history, head, attempt, directories)
        store = LedgerStore(acquisition.root / state.ledger_path.lstrip("/"), acquisition)
        with store._document() as ledger, ExitStack() as held:
            ledger.check()
            try:
                instance = host._open_directory(self.paths.mounts / "instance")
                held.callback(os.close, instance)
                roots = (("instance", instance), *((role, session.pins[role][1]) for role in model.PROFILE_SCRATCH))
                capacity = tuple(
                    (name, *_require_prepare_capacity(
                        host.allocation_availability(fd, self.chains[name.removeprefix("scratch:")], self.paths),
                        files[name]))
                    for name, fd in roots
                )
                capacity += (("external_ledger", *_require_prepare_capacity(
                    host.physical_availability(ledger.parent), files["external_ledger"],
                    growing_predecessor=ledger_predecessor)),)
            except (OSError, host.HostUnknown, host.CapacityBoundExceeded):
                raise model.Refused("prepare_capacity_unproved") from None
            ledger.check()
            session.revalidate(acquisition)
            return capacity

    def _prepare_attestation(self, measured, acquisition, *, preparing=False):
        live = measured.directories[0]
        if not live.system_identifier:
            return measured
        session = measured.descriptor_session
        attested_session = session.revalidate(acquisition)
        attest = measured.attest

        def with_prepare(state, lock):
            evidence = attest(state, lock)
            if state.enrollment is None or state.enrollment.status != "active":
                return evidence
            if lock is not acquisition or state.descriptor_session != attested_session:
                raise model.Refused("stale_producer_evidence")
            history = model._history(state.ledger)
            prepared = history.head
            if not preparing and prepared is not None and prepared.kind == model.Phase.PREPARED:
                if history.canceled is not None or history.fact("inventory") is not None:
                    return evidence
                if history.fact("prepared_settled") is None:
                    return evidence
                binding = next((item for item in prepared.data[1] if item not in history.registrations
                                and not model._finished(history, item.role)), None)
                if binding is None:
                    return evidence
                intent = model._registration_intent(history, binding)
                if intent is not None and intent.data[-1] == attested_session:
                    return evidence
                attempt = prepared.attempt
            elif preparing and (prepared is None or prepared.kind == model.Phase.RELEASED):
                prepared = None
                attempt = 1 + max((row.attempt for row in state.ledger.records
                                   if row.kind == model.Phase.PREPARED), default=0)
            else:
                return evidence
            self._require_stopped_live(live.system_identifier)
            directories = (*measured.directories, *(slot.directory for slot in measured.scratches))
            capacity = self._prepare_capacity(state, history, prepared, attempt, directories, session, acquisition)
            allocations = tuple((item.role, item.filesystem, item.protection, item.protection_identity,
                                 item.inode, item.inode_generation, item.object_id) for item in directories)
            proof = _attestation(model.Check.PREPARE, state.instance, state.enrollment.identity,
                                 attempt=attempt, cut=state.ledger.tail, allocations=allocations,
                                 system_identifier=live.system_identifier, stopped=True, capacity=capacity)
            return replace(evidence, attestations=(*evidence.attestations, proof))

        return replace(measured, attest=with_prepare)

    def _supervisor_policy_observer(self):
        """R13 instance anchor for the four-field witness, independent of readiness."""
        records = {item.name: item for item in self.owner.manifest.current}
        if "instance" not in records:
            raise model.Refused("external_ledger_filesystem_unproved")
        path = self.paths.mounts / "instance/live"
        fd = host._open_directory(path)
        self.stack.callback(os.close, fd)
        chain = self._observe_current_chain(self.lock, records, "instance", fd)

        def verify(acquisition, role, pinned):
            return (read_owner_records(acquisition) == self.owner
                    and self._observe_current_chain(acquisition, records, "instance", pinned) == chain)

        self.session = self.stack.enter_context(locks.descriptor_session(self.lock, {"live": (path, fd)}, verify))
        self.chains = {"instance": chain}
        live = self._directory("live")
        target = Target(self.owner.instance, live, Transaction.IN_PROCESS)
        self._require_configured_live(require_pg=False)
        self.adapter = SupervisorAdapter(None, None)
        self.bind_mode = "supervisor_policy"
        incident = secrets.token_bytes(32).hex()

        def observe(current, acquisition):
            self._require_configured_live(require_pg=False)
            policy = host.sample_memory_policy(self.paths)
            return self._policy_observation(
                HostObservation(self.session, (self._directory("live"),), (), (), None, None,
                                tuple(policy.values()), policy_incident=incident),
                policy, incident, supervisor_first=True)

        return target, observe

    def _policy_observation(self, measured, policy, incident, *, supervisor_first):
        if set(policy) != set(_POLICY_PROBES):
            raise model.Refused("host_policy_observation_incomplete")
        sample = tuple(policy[name] for name in _POLICY_PROBES)

        def attest(state, lock):
            affected = model._policy_affected(state) if supervisor_first else state.policy_uncertain
            proof = _attestation(model.Check.POLICY, state.instance,
                                 None if state.enrollment is None else state.enrollment.identity,
                                 incident=incident, affected=affected, statuses=sample)
            return model.Evidence(state, (proof,), lifecycle_lock=model.LockMode.SHARED,
                                  lifecycle_session=lock.identity)

        return replace(measured, attest=attest, policy_statuses=sample)

    def _owner_policy_observer(self):
        self._bind(owner_policy=True)
        target = Target(self.owner.instance, self._directory("live"), Transaction.IN_PROCESS)
        incident = self.owner.manifest.incident.identity

        def observe(current, acquisition):
            self._require_configured_live(require_pg=False)
            self.session.revalidate(acquisition)
            scratches = tuple(ScratchObservation(role, None, None) for role in model.PROFILE_SCRATCH)
            measured = self._measure_directories(acquisition, scratches)
            return self._policy_observation(measured, host.sample_memory_policy(self.paths),
                                            incident, supervisor_first=False)

        return target, observe

    def _inventory(self, target, acquisition, measured):
        if self.endpoint_locks is None:
            raise model.Refused("recovery_copy_namespace_exclusion_unproved")

        def open_scopes(role, fd, held):
            chain = self.chains.get(role.removeprefix("scratch:"))
            if role in model.PROFILE_SCRATCH and chain is not None and chain.scratch_scopes is not None:
                from .gateb_scratch import SCOPES

                return {scope: self.session.pins[role, scope.name][1]
                        for scope in SCOPES[chain.protection.allocation]}
            return {}

        return observe_inventory(acquisition, measured, self.cfg.socket, *self.endpoint_locks,
                                 self.owner.manifest.enrollment[1], open_scopes=open_scopes)

    def require_configured_locator(self, *, require_pg):
        if self.cfg is None:
            raise model.Refused("target_allocation_unproved")
        live = self.paths.mounts / "instance/live"
        if (os.fspath(self.cfg.data_dir) != os.fspath(live)
                or (require_pg and os.fspath(self.cfg.pg_data) != os.fspath(live / "pg"))):
            raise model.Refused("target_allocation_unproved")
        target = live / "pg" if require_pg else live
        if target.resolve(strict=True) != target or not target.is_dir():
            raise model.Refused("target_allocation_unproved")

    def require_external_endpoints(self):
        cfg = self.cfg
        paths = tuple(Path(value) for field in ("socket", "pg_socket_dir", "owner_dir")
                      if (value := getattr(cfg, field, None)) is not None)
        if (owner := getattr(cfg, "owner_dir", None)) is not None:
            paths += (Path(owner) / "backup",)
        targets = set(paths) | {path.parent for path in paths}
        # Full admission also checks that the endpoint paths can be observed.
        _require_external_paths(self.paths, targets, chains=getattr(self, "chains", None), probe_unmapped=True)

    def _require_configured_live(self, *, require_pg=True):
        if self.cfg is None or self.endpoint_locks is None:
            raise model.Refused("recovery_copy_namespace_exclusion_unproved")
        self.require_configured_locator(require_pg=require_pg)
        if not require_pg:
            return
        self.require_external_endpoints()
        if LIVE_PG not in self.session.pins:
            # This observation remains role-only. Check PGDATA's configured
            # path and current directory without borrowing a system ID.
            parent = self.session.pins["live"][1]
            fd = os.open("pg", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=parent)
            try:
                if not self._verify_live_pg(parent, fd, self.chains["instance"].mount_id):
                    raise model.Refused("target_allocation_unproved")
            finally:
                os.close(fd)

    def _observed(self, target, acquisition):
        self._require_configured_live()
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

    def reconcile_policy(self, *, point=lambda _: None, before_observe=lambda: None):
        """Use the same policy producer for explicit and automatic reconciliation."""
        incident = self.owner.manifest.incident
        sample = host.sample_memory_policy(self.paths)
        if incident is None and host.Status.VIOLATION not in sample.values():
            return None
        self._require_bind_mode("supervisor_policy" if incident is None else "owner_policy")
        before_observe()
        target, observe = (self._supervisor_policy_observer() if incident is None
                           else self._owner_policy_observer())
        result = self.adapter.reconcile_one(target, self.lock, observe)
        if result.plan is not None and result.plan.step.operation is model.Operation.RECORD_POLICY_WITNESS:
            return self.adapter.execute(result.plan, observe, self.lock, point=point)
        return result

    def reconcile_automatic(self):
        """Reconcile one installed startup effect before classifying the postmaster."""
        try:
            policy = self.reconcile_policy()
            if policy is not None:
                reason = ("host_memory_policy_violated" if isinstance(policy, model.State)
                          else policy.reason)
                raise refusal(reason)
            if _present(self.paths.etc / "upms-luks.d/teardown.tsv"):
                raise model.Refused("protected_transaction_held_by_b0d")
            self._require_no_retirement_requests()
            ledger = LedgerStore(self.lock.root / self.owner.ledger_path.lstrip("/"), self.lock).read().ledger
            if any(row.kind == "retirement_request" for row in ledger.records):
                raise model.Refused("protected_transaction_held_by_b0d")
            if self.owner.manifest.dispositions and host.observe_readiness(self.lock).status == "absent":
                result = self.reconcile(project=True)
                # A local post-append state grants no serving authority.
                reason = "gate_b_reconciliation_advanced" if isinstance(result, model.State) else result.reason
                raise refusal(reason)
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable):
            raise refusal("target_allocation_unproved") from None

    def reconcile(self, *, project=False, point=lambda _: None, acquire_endpoints=None):
        try:
            if project and host.observe_readiness(self.lock).status == "absent":
                if self.owner.manifest.policy_receipts:
                    store = LedgerStore(self.lock.root / self.owner.ledger_path.lstrip("/"), self.lock)
                    self.owner.policy(store.read().policy)
                # The marker is absent. Reobserve the actual pins rather
                # than fabricating a ready set or relying on mount names.
                self._bind(disposition_only=True)
                if acquire_endpoints is not None:
                    if not self.restricted_disposition:
                        self.require_external_endpoints()
                    acquire_endpoints()
                observed = self._disposition_observed
                target = Target(self.owner.instance, self._directory("live"), Transaction.IN_PROCESS)
                result = self.adapter.reconcile_one(target, self.lock, observed)
                if result.plan is not None and result.plan.step.operation is model.Operation.PROJECT_OWNER_DISPOSITION:
                    return self.adapter.execute(result.plan, observed, self.lock, point=point)
                return result
            target = self._target(Transaction.IN_PROCESS)
            result = self.adapter.reconcile_one(target, self.lock, self._observed)
            if project and result.plan is not None and result.plan.step.operation in _PROJECTIONS:
                return self.adapter.execute(result.plan, self._observed, self.lock, point=point)
            return result
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, ValueError, RuntimeError):
            raise refusal("target_allocation_unproved") from None


@contextmanager
def route(cfg=None, *, extra=(), data_dir=None, endpoint_locks=None, distinct=False,
          require_existing=False, blocking=True):
    """Keep the installed lifecycle acquisition through the caller's effect."""
    paths = _paths()
    root = paths.run.parent
    with ExitStack() as stack:
        try:
            if not _present(paths.run / "upms-luks/lifecycle.lock"):
                if _present(paths.etc / "upms-luks.d/manifest.tsv"):
                    raise refusal("lifecycle_lock_unavailable")
                _require_ordinary_targets(cfg, extra, data_dir)
                entry, enrolled_host = None, False
            else:
                if _uses_successor_locks(root):
                    lock = stack.enter_context(host.lifecycle_acquisition(
                        paths, actor="S", fixture=root == getattr(sys, "_upms_fixture_bound", None)))
                else:
                    lock = stack.enter_context(locks.acquire(
                        root, actor="S", blocking=blocking,
                        verifier=lambda actor, marker: host._verify_readiness(paths, actor, marker)))
                owner = _read_owner(lock, paths)
                enrolled_host = owner is not None and owner.manifest.enrollment is not None
                if owner is not None and not enrolled_host:
                    chains = LedgerStore(root / owner.ledger_path.lstrip("/"), lock).read()
                    if chains.ledger.records:
                        raise refusal("owner_enrollment_line_missing")
                entry = None
                _require_ordinary_targets(cfg, extra, data_dir)
                if enrolled_host:
                    if require_existing and any(not Path(path).is_absolute() or not Path(path).is_dir()
                                                for path in extra):
                        raise refusal("target_allocation_unproved")
                    pg_data = None
                    targets = _targets(cfg, extra)
                    if data_dir is not None:
                        if not Path(data_dir).is_absolute():
                            raise refusal("target_allocation_unproved")
                        pg_data = Path(pg_data_path(data_dir))
                        targets += (data_dir,)
                    if _classify(paths, targets, lock, stack, pg_data=pg_data):
                        if not locks.read_gate_b_switch(lock):
                            raise refusal("gate_b_enablement_closed")
                        if endpoint_locks is None:
                            endpoint_locks = endpoint_locks_for(
                                cfg, extra if data_dir is None else (data_dir,))
                            if cfg is None and endpoint_locks is not None:
                                cfg = _endpoint_scope.get()[0]
                                if pg_data is not None and (os.fspath(data_dir) != os.fspath(cfg.data_dir)
                                                            or not os.path.samefile(pg_data, cfg.pg_data)):
                                    raise refusal("target_allocation_unproved")
                        entry = _Entry(cfg, paths, lock, owner, stack, endpoint_locks)
                    if distinct:
                        _require_distinct(cfg, entry)
        except model.Refused as error:
            raise refusal(str(error)) from None
        except (OSError, host.HostUnknown, locks.LockUnavailable, RuntimeError, ValueError):
            raise refusal("target_allocation_unproved") from None
        yield entry, enrolled_host


@contextmanager
def endpoint_route(cfg, *, extra=()):
    """Classify first, then check the lock-file parent on an enrolled host."""
    with route(cfg, extra=extra) as (entry, enrolled_host):
        if enrolled_host:
            require_external_socket_parent(cfg, _paths())
        yield entry, enrolled_host


@contextmanager
def admit(cfg=None, transaction=Transaction.IN_PROCESS, **scope):
    with route(cfg, **scope) as (entry, enrolled_host):
        if entry is not None:
            entry.ordinary(transaction)
        yield enrolled_host


@contextmanager
def admit_direct(cfg, transaction, *, extra=(), distinct=False, new_runtime=False):
    """Admit direct work under endpoint exclusion on an enrolled target."""
    from .daemon import endpoint_acquisitions

    with ExitStack() as held:
        entry, enrolled_host = held.enter_context(endpoint_route(cfg, extra=extra))
        if entry is not None or distinct and enrolled_host:
            if entry is not None:
                try:
                    entry.require_external_endpoints()
                except (OSError, ValueError, RuntimeError):
                    raise refusal("target_allocation_unproved") from None
            # Init's fresh runtime directory cannot have a serving endpoint.
            # Leave its creation to the admitted init path.
            if not new_runtime or Path(cfg.socket).parent.exists():
                acquisitions = endpoint_acquisitions(cfg, held)
                held.enter_context(endpoint_scope(cfg, acquisitions))
                if entry is not None:
                    entry.endpoint_locks = acquisitions
        if distinct and enrolled_host:
            _require_distinct(cfg, entry)
        if entry is not None:
            entry.ordinary(transaction)
        yield enrolled_host


def guarded(configure=None, transaction=Transaction.IN_PROCESS, *, paths=None, data_dir=None):
    """Keep ordinary admission through the decorated service operation."""
    def decorate(function):
        @wraps(function)
        def guarded_operation(*args, **kwargs):
            cfg = configure(*args, **kwargs) if configure is not None else None
            extra = tuple(filter(None, paths(*args, **kwargs))) if paths is not None else ()
            configured_dir = (data_dir(*args, **kwargs) or "") if data_dir is not None else None
            with admit(cfg, transaction, extra=extra, data_dir=configured_dir):
                return function(*args, **kwargs)
        return guarded_operation
    return decorate
