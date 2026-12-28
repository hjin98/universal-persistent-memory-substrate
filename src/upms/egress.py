"""Linux fixture launcher for profile 0.60 §3.1.

The pin and cgroup roots are pre-provisioned by the qualification operator. The
launcher creates its own empty child cgroup and pin directory for each role.
"""
from __future__ import annotations

import argparse
import array
import ipaddress
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
import threading
from contextlib import ExitStack

TELEMETRY = "ORT_DISABLE_TELEMETRY"
BACKUP_ROLE_FD = "UPMS_EGRESS_BACKUP_FD"
CREDENTIALS = struct.Struct("3i")
ATTACHMENTS = {
    "sock_create": "cgroup_inet_sock_create",
    "connect4": "cgroup_inet4_connect",
    "connect6": "cgroup_inet6_connect",
    "sendmsg4": "cgroup_udp4_sendmsg",
    "sendmsg6": "cgroup_udp6_sendmsg",
    "bind4": "cgroup_inet4_bind",
    "bind6": "cgroup_inet6_bind",
    "egress": "cgroup_inet_egress",
}
BINDINGS = {"core": ("secondary", "kms"), "backup": ("provider",), "local": ()}
DENIED = 126
UNAVAILABLE = 125


def endpoint_key(literal, port):
    """Use the exact in-kernel map layout. Resolution is outside this harness."""
    address = ipaddress.ip_address(literal)
    if type(port) is not int or not 1 <= port <= 65535 or "%" in literal or address.is_unspecified:
        raise ValueError("expected a numeric address and a TCP port")
    family = socket.AF_INET if address.version == 4 else socket.AF_INET6
    return struct.pack("=I", family) + struct.pack("!H", port) + b"\0\0" + address.packed.ljust(16, b"\0")


def policy(role, endpoints):
    if role not in BINDINGS or not isinstance(endpoints, dict) or set(endpoints) - set(BINDINGS[role]):
        raise ValueError("endpoint class is not bound for this role")
    allowed = {endpoint_key(address, port) for members in endpoints.values() for address, port in members}
    if len(allowed) > 128:
        raise ValueError("endpoint map capacity exceeded")
    return sorted(allowed)


def bpftool(*args):
    return subprocess.run(["bpftool", *map(str, args)], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL).stdout


def _install(cgroup, pins, obj, keys):
    maps = pins / "maps"
    maps.mkdir()
    bpftool("prog", "loadall", obj, pins / "progs", "pinmaps", maps)
    for key in keys:
        bpftool("map", "update", "pinned", maps / "allowed",
                "key", "hex", *[f"{b:02x}" for b in key], "value", "hex", "01")
    for program, attach_type in ATTACHMENTS.items():
        bpftool("cgroup", "attach", cgroup, attach_type, "pinned", pins / "progs" / program, "multi")


def _count(pins):
    data = json.loads(bpftool("-j", "map", "lookup", "pinned", pins / "maps" / "denied",
                              "key", "hex", "00", "00", "00", "00"))
    value = data["value"]
    if type(value) is int and 0 <= value < 2**64:
        return value
    if not isinstance(value, list) or len(value) != 8:
        raise ValueError("invalid deny counter")
    return int.from_bytes(bytes(int(item, 16) for item in value), sys.byteorder)


def _environment():
    return {**os.environ, TELEMETRY: "1"}


def run_local(guard, command):
    return subprocess.run([guard, "local", *command], env=_environment(), close_fds=True).returncode


def backup_role_fds():
    """Only the real backup helper gets the fixture's role channel on exec."""
    value = os.environ.get(BACKUP_ROLE_FD)
    if value is None:
        return ()
    fd = int(value)
    if fd < 3:
        raise ValueError("invalid backup role descriptor")
    return (fd,)


def join_backup_role():
    fds = backup_role_fds()
    if fds:
        waiting, reply = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with socket.socket(fileno=fds[0]) as channel, waiting, reply:
            socket.send_fds(channel, [b"backup"], [reply.fileno()])
            channel.close()
            reply.close()
            waiting.settimeout(5)
            if waiting.recv(8) != b"ok":
                raise OSError("backup role unavailable")


def _move_backup(message, ancillary, flags, *, uid, core, backup):
    if message != b"backup" or flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC):
        return False
    ((level, kind, encoded),) = ancillary
    if level != socket.SOL_SOCKET or kind != socket.SCM_CREDENTIALS or len(encoded) != CREDENTIALS.size:
        return False
    pid, user, _ = CREDENTIALS.unpack(encoded)
    if user != uid or pid <= 0 or str(pid) not in (core / "cgroup.procs").read_text().splitlines():
        return False
    argv = (Path("/proc") / str(pid) / "cmdline").read_bytes().split(b"\x00")
    if argv[1:4] != [b"-B", b"-m", b"upms.backup_worker"]:
        return False
    (backup / "cgroup.procs").write_text(str(pid))
    return True


def _broker(parent, stop, counts, *, uid, core, backup):
    parent.settimeout(0.1)
    cmsg_size = socket.CMSG_SPACE(CREDENTIALS.size) + socket.CMSG_SPACE(array.array("i").itemsize)
    while not stop.is_set():
        try:
            message, ancillary, flags, _ = parent.recvmsg(8, cmsg_size, socket.MSG_CMSG_CLOEXEC)
        except TimeoutError:
            continue
        except OSError:
            counts["failed"] += 1
            return
        if not message:
            return
        descriptors = array.array("i")
        credentials = []
        for level, kind, data in ancillary:
            if level == socket.SOL_SOCKET and kind == socket.SCM_RIGHTS:
                descriptors.frombytes(data[:len(data) - len(data) % descriptors.itemsize])
            else:
                credentials.append((level, kind, data))
        try:
            valid = len(descriptors) == 1
            try:
                # The request body contains no process identity.
                ok = valid and _move_backup(message, credentials, flags, uid=uid, core=core, backup=backup)
            except (OSError, ValueError):
                ok = False
            if not ok:
                counts["denied"] += 1
            if valid:
                with socket.socket(fileno=os.dup(descriptors[0])) as waiting:
                    waiting.setblocking(False)
                    waiting.sendall(b"ok" if ok else b"deny")
        except OSError:
            counts["failed"] += 1
        finally:
            for descriptor in descriptors:
                os.close(descriptor)


def _run_gate(guard, command, *, cg, uid, gid, backup=None):
    def enter():
        fd = os.open(cg / "cgroup.procs", os.O_WRONLY | os.O_CLOEXEC)
        try:
            os.write(fd, str(os.getpid()).encode())
        finally:
            os.close(fd)
        os.setgroups([])
        os.setgid(gid)
        os.setuid(uid)

    argv = [guard, "endpoint-gate", *command]
    counts = {"failed": 0, "denied": 0}
    env = _environment()
    env.pop(BACKUP_ROLE_FD, None)
    if backup is None:
        return subprocess.run(argv, env=env, close_fds=True, preexec_fn=enter).returncode, counts

    parent, child = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    with parent, child:
        parent.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
        env[BACKUP_ROLE_FD] = str(child.fileno())
        with subprocess.Popen(argv, env=env, pass_fds=(child.fileno(),), preexec_fn=enter) as guard_process:
            # preexec_fn ran in a single-threaded launcher.
            child.close()
            stop = threading.Event()
            broker = threading.Thread(target=_broker, args=(parent, stop, counts),
                                      kwargs={"uid": uid, "core": cg, "backup": backup})
            broker.start()
            try:
                return guard_process.wait(), counts
            finally:
                stop.set()
                broker.join()


def run_bound(guard, obj, command, *, keys, cgroup_root, pin_root, uid, gid, backup_keys=None):
    if uid <= 0 or gid <= 0:
        raise ValueError("qualification payload must run without administrative rights")
    groups = []
    try:
        with ExitStack() as stack:
            def prepare(policy_keys):
                group = Path(tempfile.mkdtemp(dir=cgroup_root, prefix="upms-egress-"))
                groups.append(group)
                pins = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=pin_root, prefix="upms-egress-")))
                _install(group, pins, obj, policy_keys)
                if _count(pins):
                    raise ValueError("new cgroup already observed an attempt")
                return group, pins

            cg, pins = prepare(keys)
            backup, backup_pins = prepare(backup_keys) if backup_keys is not None else (None, None)
            try:
                rc, broker = _run_gate(guard, command, cg=cg, uid=uid, gid=gid, backup=backup)
                attempts = _count(pins) + (_count(backup_pins) if backup_pins is not None else 0)
                print(f"upms egress: denied_connections={attempts} denied_roles={broker['denied']}", file=sys.stderr)
                if broker["failed"]:
                    return UNAVAILABLE
                return DENIED if attempts or broker["denied"] else rc
            finally:
                for group in groups:
                    (group / "cgroup.kill").write_text("1")
    finally:
        for group in reversed(groups):
            group.rmdir()


def main(argv=None):
    from .terminal import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--guard", type=Path, required=True)
    parser.add_argument("--role", choices=tuple(BINDINGS), default="local")
    parser.add_argument("--bindings", type=Path, help="JSON containing provisioned numeric endpoints by class")
    parser.add_argument("--backup-bindings", type=Path, help="provider map for descendants in the backup role")
    parser.add_argument("--object", type=Path, dest="bpf_object")
    parser.add_argument("--cgroup-root", type=Path)
    parser.add_argument("--pin-root", type=Path)
    parser.add_argument("--uid", type=int)
    parser.add_argument("--gid", type=int)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("a command is required")
    try:
        guard = str(args.guard.absolute())
        if args.role == "local":
            if args.bindings is not None or args.backup_bindings is not None:
                raise ValueError("local role has no network bindings")
            return run_local(guard, command)
        if None in (args.bindings, args.bpf_object, args.cgroup_root, args.pin_root, args.uid, args.gid):
            raise ValueError("a bound role requires a complete cgroup and endpoint binding")
        keys = policy(args.role, json.loads(args.bindings.read_bytes()))
        backup_keys = None
        if args.backup_bindings is not None:
            if args.role != "core":
                raise ValueError("backup child binding belongs to the core process tree")
            backup_keys = policy("backup", json.loads(args.backup_bindings.read_bytes()))
        return run_bound(guard, args.bpf_object, command, keys=keys, cgroup_root=args.cgroup_root,
                         pin_root=args.pin_root, uid=args.uid, gid=args.gid, backup_keys=backup_keys)
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        print(f"upms egress: guard_unavailable {type(error).__name__}", file=sys.stderr)
        return UNAVAILABLE


if __name__ == "__main__":
    raise SystemExit(main())
