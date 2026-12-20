"""Loop-free Gate B project-quota kernel double, using only fixture xattrs."""

import errno
import fcntl
import os
import struct
import stat
from pathlib import Path

from gateb_project_quota import (
    FSGETXATTR, FSSETXATTR, PROJINHERIT, Q_GETQUOTA, Q_SETQUOTA, Q_XGETQSTATV,
)

_XATTR = struct.Struct("=IIIII8s")
_LIMIT = struct.Struct("=QQQQQQ")


def read(fd, key, default):
    try:
        return os.getxattr(fd, key)
    except OSError as error:
        if error.errno != errno.ENODATA:
            raise
        return default


class Kernel:
    def __init__(self, mount_fd):
        self.mount_fd = mount_fd

    def ioctl(self, fd, command, data):
        if fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_PATH:
            raise OSError(errno.EBADF, os.strerror(errno.EBADF))
        tag = "user.stub_project"
        if command == FSGETXATTR:
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            kind = stat.S_IFMT(os.fstat(fd).st_mode)
            explicit = read(fd, tag, b"")
            if explicit:
                data[:] = explicit
                return
            mount = Path(os.readlink(f"/proc/self/fd/{self.mount_fd}"))
            data[:] = bytes(_XATTR.size)
            for parent in path.parents:
                if parent == mount or not parent.is_relative_to(mount):
                    break
                try:
                    inherited = os.getxattr(parent, tag)
                except OSError as error:
                    if error.errno == errno.ENODATA:
                        continue
                    raise
                flags, extsize, extents, project, cowextsize, padding = _XATTR.unpack(inherited)
                if flags & PROJINHERIT:
                    flags = PROJINHERIT if kind == stat.S_IFDIR else 0
                    data[:] = _XATTR.pack(flags, extsize, extents, project, cowextsize, padding)
                    break
            return
        assert command == FSSETXATTR
        flags, _, _, project, _, _ = _XATTR.unpack(data)
        assert flags & PROJINHERIT
        os.setxattr(fd, tag, data)
        key = f"user.stub_quota_{project}"
        hard, soft, ihard, isoft, _, _ = self.values(key)
        os.setxattr(self.mount_fd, key, _LIMIT.pack(hard, soft, ihard, isoft, os.fstat(fd).st_blocks * 512, 1))

    def values(self, key):
        return _LIMIT.unpack(read(self.mount_fd, key, bytes(_LIMIT.size)))

    def control(self, fd, command, project, data):
        assert fd == self.mount_fd
        if command == Q_XGETQSTATV:
            data.flags = int(read(fd, "user.stub_quota_flags", b"48"))
            return
        key = f"user.stub_quota_{project}"
        hard, soft, ihard, isoft, used, count = self.values(key)
        if command == Q_SETQUOTA:
            assert data.valid == 5 and data.block_soft == data.inode_soft == 0
            os.setxattr(fd, key, _LIMIT.pack(data.block_hard, data.block_soft, data.inode_hard,
                                            data.inode_soft, used, count))
            return
        assert command == Q_GETQUOTA
        data.block_hard, data.block_soft, data.inode_hard, data.inode_soft = hard, soft, ihard, isoft
        data.used_bytes, data.used_inodes, data.valid = used, count, 15
