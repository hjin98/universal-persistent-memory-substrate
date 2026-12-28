"""Inventory and custody of unpublished archive and recovery work."""
from contextlib import contextmanager, ExitStack, suppress
from contextvars import ContextVar
import fcntl
import os
from pathlib import Path
import re
from shlex import quote
import stat
from time import monotonic, sleep

import psycopg

from .errors import UpmsError
from .ids import new_id
from .recovery_log import CopyUnavailable, LogError

_DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_FILE = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
_MARK = "user.upms.backup-work"
_HELD = ContextVar("backup_work_fds", default=())
_UNIT = r"[a-z2-7]{26}"
_WAL = r"[A-F0-9]{24}"
_WAIT = 10


class Unproved(OSError):
    pass


@contextmanager
def directory(path):
    parts = Path(path).absolute().parts
    if ".." in parts:
        raise Unproved("locator")
    fd = os.open(parts[0], _DIR)
    try:
        for name in parts[1:]:
            child = os.open(name, _DIR, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def mark(fd, kind, instance=None):
    info = os.fstat(fd)
    os.setxattr(fd, _MARK, f"{kind}:{instance or info.st_dev}:{info.st_ino}".encode(), os.XATTR_CREATE)


def _marked(fd, kind, instance=None):
    try:
        owner, binder, inode = os.getxattr(fd, _MARK).split(b":")
    except (OSError, ValueError):
        return False
    # P45 marks carried the boot-dependent device number. The inode and
    # reserved namespace still bind that legacy mark after a device renumber.
    return (owner == kind.encode() and inode == str(os.fstat(fd).st_ino).encode()
            and (binder.isdigit() or instance is not None and binder == instance.encode()))


def mark_directory(path, kind, instance=None):
    with directory(path) as child:
        mark(child, kind, instance)
        os.fsync(child)


def make_directory(path, kind, instance):
    """Publish a marked sibling. Before the mark, the reserved .new name is empty."""
    temporary = path.with_name(path.name + ".new")
    temporary.mkdir(mode=0o700)
    mark_directory(temporary, kind, instance)
    temporary.rename(path)
    with directory(path.parent) as parent:
        os.fsync(parent)


def _mount(fd):
    with open(f"/proc/self/fdinfo/{fd}") as info:
        for line in info:
            if line.startswith("mnt_id:"):
                return line.split()[1]
    raise Unproved("mount")


def _checked(fd, before, mount):
    opened = os.fstat(fd)
    if not os.path.samestat(opened, before) or opened.st_uid != os.geteuid():
        raise Unproved("ownership")
    if _mount(fd) != mount:
        raise Unproved("mount")


def _tree(fd, mount):
    members = []
    for name in os.listdir(fd):
        seen = os.stat(name, dir_fd=fd, follow_symlinks=False)
        folder = stat.S_ISDIR(seen.st_mode)
        if not (folder or stat.S_ISREG(seen.st_mode) and seen.st_nlink == 1):
            raise Unproved("member")
        opened = os.open(name, _DIR if folder else _FILE, dir_fd=fd)
        try:
            _checked(opened, seen, mount)
            members.append((name, seen, _tree(opened, mount) if folder else None))
        finally:
            os.close(opened)
    return members


def _unlink_tree(parent, name, seen, children, mount):
    if not os.path.samestat(seen, os.stat(name, dir_fd=parent, follow_symlinks=False)):
        raise Unproved("changed")
    if children is None:
        os.unlink(name, dir_fd=parent)
        return
    fd = os.open(name, _DIR, dir_fd=parent)
    try:
        _checked(fd, seen, mount)
        for child, info, members in children:
            _unlink_tree(fd, child, info, members, mount)
        if not os.path.samestat(seen, os.stat(name, dir_fd=parent, follow_symlinks=False)):
            raise Unproved("changed")
        os.rmdir(name, dir_fd=parent)
    finally:
        os.close(fd)


def _verify_removal(parent, name):
    os.fsync(parent)
    try:
        os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise Unproved("remains")


def remove_tree(path, kind, *, private=False, claimed=False, clear=True,
                stop=None, instance=None, keep_unmarked=False):
    """Remove proved work without crossing mounts or following links."""
    path = Path(path)
    with directory(path.parent) as parent:
        try:
            seen = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            if clear:
                os.fsync(parent)
            return False
        if not clear:
            return True
        if not stat.S_ISDIR(seen.st_mode):
            raise Unproved("symlink" if stat.S_ISLNK(seen.st_mode) else "non_directory")
        fd = os.open(path.name, _DIR, dir_fd=parent)
        try:
            mount = _mount(parent)
            _checked(fd, seen, mount)
            if stat.S_IMODE(seen.st_mode) != 0o700:
                raise Unproved("mode")
            if private:
                root = os.fstat(parent)
                if root.st_uid != os.geteuid() or root.st_mode & 0o022:
                    raise Unproved("private_root")
            if claimed or private or _marked(fd, kind, instance):
                if stop is not None:
                    stop(mount)
                members = _tree(fd, mount)
            elif path.name.endswith(".new") and not os.listdir(fd):
                members = []      # rmdir refuses any late member
            elif keep_unmarked:
                return True       # only restore may bypass a legacy sibling; it still holds deletion
            else:
                raise Unproved("work_mark")
            _unlink_tree(parent, path.name, seen, members, mount)
            _verify_removal(parent, path.name)
            return False
        finally:
            os.close(fd)


def remove_temporary(parent, name, kind, *, private=False, alias=None, archive_id=None):
    from . import archive

    fd = os.open(name, _FILE, dir_fd=parent)
    try:
        seen = os.stat(name, dir_fd=parent, follow_symlinks=False)
        _checked(fd, seen, _mount(parent))
        linked = False
        if alias and seen.st_nlink == 2:
            linked = os.path.samestat(seen, os.stat(alias, dir_fd=parent, follow_symlinks=False))
        if not stat.S_ISREG(seen.st_mode) or not (seen.st_nlink == 1 or linked):
            raise Unproved("temporary")
        root = os.fstat(parent)
        owned = private and root.st_uid == os.geteuid() and not root.st_mode & 0o022
        if not (owned or _marked(fd, kind)) and not (archive_id and archive.ownership(
                os.read(fd, len(archive.MAGIC) + archive.MAX_HEADER), archive_id) == "ours"):
            raise Unproved("temporary")
        if not os.path.samestat(seen, os.stat(name, dir_fd=parent, follow_symlinks=False)):
            raise Unproved("changed")
        os.unlink(name, dir_fd=parent)
        _verify_removal(parent, name)
    finally:
        os.close(fd)


def areas(data):
    """Dedicated roots can report every foreign member. Shared parents need a selector."""
    sibling = re.escape(f".{data.name}.restore-")
    yield data / "archive-staging", "archive", r"[a-f0-9]{32}", None
    yield data / "replica-backup", "physical", rf"building-{_UNIT}|pending", None
    yield data, "restore", r"payload-repair-[a-z0-9_]+", "payload-repair-"
    yield data.parent / f".{data.name}.restore-tests", "restore", r"job-[a-z0-9_]+", None
    yield data.parent, "restore_stage", sibling + rf"(?:{_UNIT}|work-[a-z0-9_]+)(?:\.new)?", f".{data.name}.restore-"


def question_folders(conn, committer):
    """Known places for the owner's question, independent of observations of their contents."""
    folders = set()
    rows = conn.execute("SELECT settings->>'data_dir', settings->>'socket' FROM canonical.instance_config"
                        " WHERE tenant_id=%s", (committer.tenant_id,)).fetchall()
    for data, socket in [*rows, (committer.data_dir, None)]:
        if data:
            folders.update(str(folder) for folder, *_ in areas(Path(data)))
        if socket:
            folders.add(str(Path(socket).parent))
    repository = getattr(committer.replica, "backups", None)
    if repository is not None:
        folders.update((str(repository.root), str(repository.spool)))
    folders.update(path for path, in conn.execute(
        "SELECT staging_dir FROM upms_meta.archive_staging WHERE tenant_id=%s", (committer.tenant_id,)))
    folders.update(str(bound[0]) for bound in getattr(committer, "local_aliases", {}).values() if bound is not None)
    targets = conn.execute("SELECT targets FROM canonical.backup_config WHERE tenant_id=%s",
                           (committer.tenant_id,))
    folders.update(t["locator"]["path"] for (revision,) in targets for t in revision if t["class"] != "remote")
    return sorted(folders)


@contextmanager
def lock_file(path, mode, *, wait=0, allow_busy=False):
    with directory(path.parent) as parent:
        fd = os.open(path.name, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=parent)
        try:
            seen = os.fstat(fd)
            if (not stat.S_ISREG(seen.st_mode) or seen.st_uid != os.geteuid()
                    or seen.st_mode & 0o077 or seen.st_nlink != 1):
                raise Unproved("lock")
            deadline = monotonic() + wait
            while True:
                try:
                    fcntl.flock(fd, mode | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    remaining = deadline - monotonic()
                    if remaining <= 0:
                        if allow_busy:
                            yield None
                            return
                        if wait:
                            raise UpmsError("archive_failed", reason="incomplete", detail="backup_work_purge") from None
                        raise
                    sleep(min(remaining, 0.05))
            yield fd
        finally:
            os.close(fd)


def _lock(data, mode, suffix, *, wait=0):
    data = Path(data)
    return lock_file(data.with_name(f".{data.name}.backup-work{suffix}"), mode, wait=wait)


@contextmanager
def producer(data):
    with _lock(data, fcntl.LOCK_SH, ".lock", wait=_WAIT) as fd, inherit(fd):
        yield fd


@contextmanager
def inherit(fd):
    token = _HELD.set((*_HELD.get(), fd))
    try:
        yield
    finally:
        _HELD.reset(token)


def exclusive(data):
    return _lock(data, fcntl.LOCK_EX, ".lock")


def child_fds():
    return _HELD.get()


def adopt_child_fds(fds):
    _HELD.set(tuple(fds))


@contextmanager
def temporary(root, prefix, *, instance=None):
    path = Path(root) / (prefix + new_id())
    if instance is None:
        path.mkdir(mode=0o700)
    else:
        make_directory(path, "restore", instance)
    try:
        yield str(path)
    except BaseException:
        with suppress(OSError):
            remove_tree(path, "restore", private=instance is None, instance=instance)
        raise
    else:
        remove_tree(path, "restore", private=instance is None, instance=instance)


def generation(conn, tenant):
    return conn.execute("SELECT (SELECT max(revision_no) FROM canonical.instance_config WHERE tenant_id=%s),"
                        " (SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id=%s)",
                        (tenant, tenant)).fetchone()


def _work_area(root, kind, pattern, prefix, clear, resume, retained, claims, tenant, checking):
    from .restore_command import _stop_work_cluster

    # Dedicated work roots and payload repair under the private data directory.
    private = prefix is None or prefix == "payload-repair-"
    with directory(root) as parent:
        for name in os.listdir(parent):
            if prefix is not None and not name.startswith(prefix):
                continue
            if kind == "restore_stage" and name == prefix + "tests":
                continue
            path = root / name
            work_kind = "restore" if kind == "restore_stage" and name.startswith(prefix + "work-") else kind
            with checking(work_kind, path):
                if (kind == "archive" and root / name.split(".")[0] in claims
                        and re.fullmatch(r"[a-f0-9]{32}\.attempt(?:\.new)?", name)
                        or kind == "restore" and name == "lock" and prefix is None):
                    entry = os.stat(name, dir_fd=parent, follow_symlinks=False)
                    if stat.S_ISREG(entry.st_mode) and entry.st_uid == os.geteuid() and entry.st_nlink == 1:
                        continue  # service lock or content-free claimed attempt evidence
                if kind == "physical" and resume and (name == "pending" or name.endswith(".age")):
                    raise Unproved("publication_retry")
                if kind == "physical" and re.fullmatch(_WAL + r"\.age(?:\.partial)?", name):
                    if not clear:
                        raise Unproved("temporary")
                    remove_temporary(parent, name, kind, private=True)
                    continue
                if path == retained:
                    raise Unproved("retained_instance")
                if not re.fullmatch(pattern, name):
                    raise Unproved("unrecognized_member")
                pg = path / ("pg" if work_kind == "restore_stage" else "data/pg")
                stop = (lambda mount: _stop_work_cluster(pg, mount)) if work_kind.startswith("restore") else None
                if remove_tree(path, work_kind, private=private, clear=clear, stop=stop, instance=tenant):
                    raise Unproved("work_directory")
        if clear:
            os.fsync(parent)


def presence(path):
    """``absent``, ``present`` or ``unresolved``. Only a name that is missing in a directory that was reached is absent.
    A link that leads nowhere, at the name or above it, does not say what became of the place behind it."""
    for place in (path, *path.parents):
        try:
            os.lstat(place)
        except FileNotFoundError:
            continue
        except OSError:
            return "unresolved"
        return "unresolved" if not os.path.exists(place) else "present" if place == path else "absent"


def _upgrade_member(root, name):
    return (name in (root.name + ".upgrade-custody", root.name + ".upgrade-custody.tmp")
            or re.fullmatch(r"upgrade-[a-z2-7]{26}\.upmsimg(?:\.partial)?", name))


def _former_work(root, data):
    with directory(root.parent) as parent:
        with suppress(FileNotFoundError):
            mode = os.stat(root.name, dir_fd=parent, follow_symlinks=False).st_mode
            if stat.S_ISLNK(mode):
                same = False
                with suppress(OSError):         # a link that leads nowhere is no proof
                    same = os.path.samefile(root, data)
                if same:
                    raise Unproved("Former data directory is a symbolic link to the present one. Remove only the link:"
                                   f" run unlink -- {quote(str(root))}")
                raise Unproved(f"Former data directory is a symbolic link. First check the target and former work areas"
                               f" for copies and account for them, then run unlink -- {quote(str(root))}")
            return True
        return any(name.startswith(f".{root.name}.restore-") or _upgrade_member(root, name)
                   for name in os.listdir(parent))


def archive_partial(name):
    """Return the claimed archive temporary for a direct or rclone partial name."""
    return re.sub(r"(?<=\.upmsarc\.partial)\.[0-9a-f]{8}\.partial$", "", name)


@contextmanager
def custody(committer, *, clear=False, outside=False, check_repository=True):
    """Yield an observation and retain every acquired writer exclusion through its use."""
    from . import archive, gateb_entry, mount_io, reads, replica_backup, restore_command

    if not committer.data_dir:
        yield None, None
        return
    tenant, data = committer.tenant_id, Path(committer.data_dir)
    repository = getattr(committer.replica, "backups", None)
    problems = []

    @contextmanager
    def checking(area, place, *, absent=False):
        try:
            yield
        except (OSError, UpmsError, ValueError, psycopg.Error, CopyUnavailable, LogError) as error:
            state = presence(Path(place)) if absent and isinstance(error, FileNotFoundError) else None
            if state != "absent":
                cause = state or (error.args[0] if isinstance(error, Unproved) else type(error).__name__)
                if area == "busy" and isinstance(error, BlockingIOError):
                    cause = "a backup or restore is running"
                if not outside or isinstance(error, mount_io.Unavailable) or cause in (
                        "unrecognized_member", "work_directory", "retained_instance", "temporary",
                        "claimed_archive", "publication_retry"):
                    problems.append(("backup_work_" + area, str(place), cause))

    with reads.read_snapshot(committer.conninfo) as conn:
        stamp = generation(conn, tenant)
        locators = {data, *(Path(path) for path, in conn.execute(
            "SELECT settings->>'data_dir' FROM canonical.instance_config WHERE tenant_id=%s", (tenant,)) if path)}
        policy = conn.execute("SELECT targets FROM canonical.backup_config WHERE tenant_id=%s"
                              " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone()
        aliases = getattr(committer, "local_aliases", {})
        claims = {Path(path) for identity, path in conn.execute(
            "SELECT archive_id, staging_dir FROM upms_meta.archive_staging WHERE tenant_id=%s", (tenant,))
                  if Path(path).name == identity and archive._ARCHIVE_ID.fullmatch(identity)}
        copies = conn.execute("SELECT target, archive_id, claimed_names, off_machine, current_at, may_exist"
                              " FROM canonical.backup_inventory WHERE tenant_id=%s AND kind='archive'"
                              " AND (may_exist OR current_at IS NOT NULL)", (tenant,)).fetchall()
        former_local = {target for target, _, _, off_machine, _, _ in copies if not off_machine}
        partials = {(target, name): aid for target, aid, names, _, at, may_exist in copies
                    if at is None and may_exist for name in names}
        resume = repository is not None and conn.execute(
            "SELECT 1 FROM canonical.backup_inventory WHERE tenant_id=%s AND target='secondary'"
            " AND kind <> 'archive' AND state='staged' AND exit_basis IS NULL LIMIT 1", (tenant,)).fetchone()
    with ExitStack() as held:
        roots = {}
        for locator in sorted(locators):
            with checking("data_directory", locator, absent=locator != data):
                gateb_entry.require_off_scratch(locator)    # strict below: ".." behind a missing name leads nowhere
                root = Path(os.path.realpath(locator.parent, strict=True)) / locator.name if locator != data else data
                gateb_entry.require_off_scratch(root)
                if root not in roots:
                    roots[root] = root == data or _former_work(root, data)
                    if roots[root]:    # looked at also while a producer is busy: what lies there may not be hidden
                        with checking("busy", root):
                            held.enter_context(exclusive(root))
        if problems and not outside:
            yield min(problems), stamp
            return
        for root in (root for root in roots if roots[root]):
            present = False
            with checking("data_directory", root, absent=root != data):
                with directory(root):
                    present = True
            with checking("restore_stage", root):
                retired = restore_command._retired(root) if present else None
                for folder, kind, pattern, prefix in areas(root):
                    if not present and (folder == root or root in folder.parents):
                        continue
                    with checking(kind, folder, absent=folder != root.parent):
                        _work_area(folder, kind, pattern, prefix, clear, resume,
                                   retired and retired[0], claims, tenant, checking)
            with checking("upgrade", root.parent), directory(root.parent) as parent:
                name = next((n for n in sorted(os.listdir(parent)) if _upgrade_member(root, n)), None)
                if name:
                    problems.append(("backup_work_upgrade", str(root.parent / name), "upgrade_image"))
        for path in sorted(claims):
            with checking("archive", path, absent=True):
                if (not any(root in path.parents for root in roots)
                        or remove_tree(path, "archive", private=True, clear=clear)):
                    raise Unproved("claimed_archive")
        for target in policy[0] if policy else ():
            identity = target["target_id"]
            place, binding = target["locator"].get("path"), None
            if target["class"] == "remote":
                if aliases.get(identity):
                    place, binding = aliases[identity]
                else:
                    if not outside and (target["locator"]["backend"] == "local" or identity in aliases
                                        or identity in former_local):
                        problems.append(("backup_work_alias", identity, "local_binding_unproved"))
                    continue
            # An absent configured target is represented by its inventory rows.
            # For a proved alias, a different locator still needs investigation.
            with checking("local_target", place, absent=binding is None):
                gateb_entry.require_off_scratch(place)
                with directory(os.path.realpath(place, strict=True)) as parent:
                    info = os.fstat(parent)
                    if binding is not None and binding != (info.st_dev, info.st_ino):
                        raise Unproved("target_binding")
                    for name in os.listdir(parent):
                        claimed = archive_partial(name)
                        published = claimed.removesuffix(".partial")
                        match = archive.NAME.fullmatch(published)
                        if claimed != published and match and match["instance"] == tenant:
                            with checking("local_target", Path(place) / name):
                                if not clear:
                                    raise Unproved("temporary")
                                remove_temporary(parent, name, "local_target", alias=published,
                                                 archive_id=partials.get((identity, claimed)))
                    if clear:
                        os.fsync(parent)
        if repository is not None and check_repository:
            with checking("physical", repository.root):
                held.enter_context(replica_backup._spool_lock(repository.spool, blocking=False))

                def inspect(root, *, spool=False):
                    with directory(root) as parent:
                        for name in os.listdir(parent):
                            if name.startswith((replica_backup.SPOOL_STAGE, replica_backup.PUBLICATION_TEMP)):
                                if clear:
                                    mount_io.checkpoint()
                                    artifact = replica_backup._artifact_name(name.removeprefix(replica_backup.SPOOL_STAGE))
                                    remove_temporary(parent, name, "physical", alias=artifact, private=(
                                        spool and bool(artifact and re.fullmatch(_WAL, artifact))))
                                else:
                                    raise Unproved("temporary")

                def inspect_secondary():
                    repository._target_id()
                    with directory(repository.root) as parent:
                        bundles = [repository.root / name for name in os.listdir(parent) if re.fullmatch(_UNIT, name)]
                    for root in (repository.root, *bundles):
                        mount_io.checkpoint()
                        inspect(root)

                inspect(repository.spool, spool=True)
                repository.io.call(inspect_secondary, short=True)
                if clear:
                    repository._catalog_spool(committer)
                    repository._catalog_secondary(committer, short=True)
        if clear and claims and not problems and hasattr(committer, "settle_archive_work"):
            with checking("archive_record", data):
                committer.settle_archive_work()
        yield min(problems, default=None), stamp
