"""upms-project-quota: descriptor-only Linux x86-64 setup/open program logic."""

import ctypes
import fcntl
import os
import stat
import struct

FSGETXATTR = 0x801C581F
FSSETXATTR = 0x401C5820
PROJINHERIT = 0x200
Q_GETQUOTA = 0x800007
Q_SETQUOTA = 0x800008
Q_XGETQSTATV = 0x5808
PRJQUOTA = 2
PROJECT_ACTIVE = 0x30
LIMITS = 0x5
READBACK = 0xf
_XATTR = struct.Struct("=IIIII8s")


class Dqblk(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint64) for name in (
        "block_hard", "block_soft", "used_bytes", "inode_hard", "inode_soft",
        "used_inodes", "block_time", "inode_time",
    )] + [("valid", ctypes.c_uint32)]


class QuotaFileStat(ctypes.Structure):
    _fields_ = [("inode", ctypes.c_uint64), ("blocks", ctypes.c_uint64),
                ("extents", ctypes.c_uint32), ("reserved", ctypes.c_uint32)]


class Qstat(ctypes.Structure):
    _fields_ = [("version", ctypes.c_uint8), ("pad", ctypes.c_uint8),
                ("flags", ctypes.c_uint16), ("cached", ctypes.c_uint32),
                ("user", QuotaFileStat), ("group", QuotaFileStat), ("project", QuotaFileStat),
                ("limits_and_padding", ctypes.c_uint32 * 6), ("reserved", ctypes.c_uint64 * 7)]


def quotactl(fd, command, project, arg):
    if os.uname().machine != "x86_64":
        raise OSError("upms-project-quota: unbound kernel ABI")
    syscall = ctypes.CDLL(None, use_errno=True).syscall
    syscall.restype = ctypes.c_long
    if syscall(443, fd, ctypes.c_uint((command << 8) | PRJQUOTA), project, ctypes.byref(arg)) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


class ProjectQuota:
    def __init__(self, mount_fd, *, ioctl=fcntl.ioctl, control=quotactl):
        self.mount_fd = mount_fd
        self.ioctl = ioctl
        self.control = control

    def attributes(self, fd):
        raw = bytearray(_XATTR.size)
        self.ioctl(fd, FSGETXATTR, raw)
        return _XATTR.unpack(raw)

    def check_mount(self):
        if self.attributes(self.mount_fd)[0] & PROJINHERIT:
            raise ValueError("held: inheriting allocation root")
        state = Qstat(version=1)
        self.control(self.mount_fd, Q_XGETQSTATV, 0, state)
        if state.version != 1 or state.flags & PROJECT_ACTIVE != PROJECT_ACTIVE:
            raise ValueError("held: project accounting or enforcement absent")

    def read(self, project):
        value = Dqblk()
        self.control(self.mount_fd, Q_GETQUOTA, project, value)
        if value.valid & READBACK != READBACK:
            raise ValueError("held: incomplete project quota readback")
        return value

    @staticmethod
    def limits(value):
        return value.block_hard, value.block_soft, value.inode_hard, value.inode_soft

    def check_limits(self, project, expected):
        value = self.read(project)
        if self.limits(value) != expected:
            raise ValueError("held: project limits differ")
        if value.used_bytes > expected[0] * 1024 or value.used_inodes > expected[2]:
            raise ValueError("held: project usage exceeds bound")
        return value

    def apply(self, root_fd, project, blocks_4k, inodes, *, fresh=False, stage=False):
        """Initialize an empty scope or verify a previously recorded one."""
        self.check_mount()
        root = os.fstat(root_fd)
        if root.st_dev != os.fstat(self.mount_fd).st_dev:
            raise ValueError("held: project root on different mount")
        flags, extsize, extents, existing_id, cowextsize, padding = self.attributes(root_fd)
        expected = (blocks_4k * 4, 0, inodes, 0)  # Q_*QUOTA block limits use KiB.
        if fresh:
            old = self.read(project)
            if (existing_id or flags & PROJINHERIT or os.listdir(root_fd)
                    or any(self.limits(old)) or old.used_bytes or old.used_inodes):
                raise ValueError("held: nonempty or part-tagged project setup")
            limits = Dqblk(block_hard=expected[0], inode_hard=inodes, valid=LIMITS)
            if stage:
                self.control(self.mount_fd, Q_SETQUOTA, project, limits)
                empty = self.check_limits(project, expected)
                if empty.used_bytes or empty.used_inodes:
                    raise ValueError("held: stage project is already charged")
            self.ioctl(root_fd, FSSETXATTR, _XATTR.pack(flags | PROJINHERIT, extsize, extents,
                                                      project, cowextsize, padding))
            self.check_tag(root_fd, project)
            if not stage:
                self.control(self.mount_fd, Q_SETQUOTA, project, limits)
        else:
            self.check_tag(root_fd, project)
            self.check_descendants(root_fd, root.st_dev, project)
        value = self.check_limits(project, expected)
        if fresh and (value.used_bytes, value.used_inodes) != (root.st_blocks * 512, 1):
            raise ValueError("held: initial project charge differs from root")
        return {"id": project, "hard_kib": value.block_hard, "hard_inodes": value.inode_hard,
                "used_bytes": value.used_bytes, "used_inodes": value.used_inodes,
                "inode": root.st_ino}

    def check_tag(self, fd, project):
        flags, _, _, existing_id, _, _ = self.attributes(fd)
        if existing_id != project or not flags & PROJINHERIT:
            raise ValueError("held: project ID or inheritance differs")


    def check_descendants(self, root_fd, device, project):
        links = {}

        def inspect(parent_fd):
            for name in os.listdir(parent_fd):
                before = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
                kind = stat.S_IFMT(before.st_mode)
                flags = os.O_CLOEXEC | os.O_NOFOLLOW
                if kind == stat.S_IFLNK and os.readlink(name, dir_fd=parent_fd) == ".":
                    flags |= os.O_PATH  # Even this local alias needs project attribution.
                elif kind in (stat.S_IFREG, stat.S_IFDIR):
                    flags |= os.O_RDONLY | os.O_NONBLOCK
                else:
                    raise ValueError("held: unsupported project descendant")
                fd = os.open(name, flags, dir_fd=parent_fd)
                try:
                    current = os.fstat(fd)
                    if not os.path.samestat(before, current) or current.st_dev != device or not current.st_nlink:
                        raise ValueError("held: project descendant identity differs")
                    attributes, _, _, project_id, _, _ = self.attributes(fd)
                    if project_id != project or kind == stat.S_IFDIR and not attributes & PROJINHERIT:
                        raise ValueError("held: part-tagged project descendant")
                    if kind == stat.S_IFDIR:
                        inspect(fd)
                    else:
                        found, total = links.get(current.st_ino, (0, current.st_nlink))
                        if total != current.st_nlink:
                            raise ValueError("held: project descendant link count changed")
                        links[current.st_ino] = found + 1, total
                finally:
                    os.close(fd)

        inspect(root_fd)
        if any(found != total for found, total in links.values()):
            raise ValueError("held: project descendant linked outside scope")
