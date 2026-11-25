# Egress guard for profile 0.60 §3.1

The guard launches a command and supervises its descendants on Linux x86-64. It
overrides the command's inherited telemetry setting before execution. Its
diagnostic output contains counts of denied syscalls and denied netlink socket
opens, plus content-free failure classes. Exit 126 means a counted egress
denial, and 125 means the guard could not
establish or complete supervision. Other exit codes are the foreground
command's status.

Build from the checkout with the host compiler and Linux UAPI headers.

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tools/egress/guard.c -o "$run_dir/guard"
clang -target bpf -O2 -g -Wall -Werror -I /usr/include/x86_64-linux-gnu \
    -c tools/egress/endpoints.bpf.c -o "$run_dir/endpoints.o"
```

Run a no-internet role with `python -m upms.egress --guard "$run_dir/guard"
-- command ...`. Seccomp denies and counts non-Unix socket creation by the
workload and its descendants. The notifier counts denied compat and x32 calls
before returning the denial, including when a workload process reaps the
caller itself. Native `AF_NETLINK` socket creation is denied and reported
as `denied_netlink`, outside the egress count. The supervisor tests the
notifier handshake before executing the command.
It counts and fails attempts by the workload to install another filter
through `seccomp` or `prctl(PR_SET_SECCOMP)`.
It also refuses alternatives such as io_uring, ptrace and pidfd descriptor
duplication that would evade the assumptions of the check.

For a role with bound network endpoints, supply `--role core` (online replica
only) or `--role backup`, `--bindings`, `--object`, `--cgroup-root`, `--pin-root`,
`--uid` and `--gid`. The operator supplies a writable cgroup v2 parent, privileged
BPF loader and a bpffs pin root. A separate child cgroup gets an exact numeric
TCP map for each invocation. The launcher drops the workload to its named
unprivileged user and group before exec. The manifest is a JSON object keyed
by endpoint class. Each value is a list of `[numeric_address, tcp_port]` pairs.
Only `secondary` and `kms` belong to the core role, and only `provider` belongs
to the backup role. UDP, explicit IP binds and TCP destinations outside the map fail and
increment the kernel counter. A packet hook rechecks the actual destination
and TCP port and refuses unsupported headers. The qualification operator supplies the
approved addresses and a resolver arrangement that does not add unbound
egress. The tool resolves neither DNS nor provider names.

Use one guarded process tree per role, including redundant helper processes
and the real worker binaries. Supply `--backup-bindings` with a core manifest
to protect the real descendant backup helper. Use an empty core endpoint map
when the replica is disabled. The launcher attaches both policies before
exec and checks the helper's entry point, kernel-supplied UID and current
cgroup before granting the provider role. Each request gets a private receipt
channel. Transfer children inherit the helper's cgroup.

The local guard marks every inherited descriptor at or above 3 close-on-exec.
Endpoint mode does the same with one exception for the declared backup role
socket. Both modes verify that socket-valued standard streams are Unix sockets.
The qualification environment must exclude unguarded proxy services on Unix sockets,
untrusted peers transferring descriptors, and credentials permitting cgroup
migration. Filesystem and other non-network side channels are outside this
guard. A sandbox filter that denies a syscall earlier than this guard can hide
the attempt. The workstation used for increment 16b has a read-only cgroup
mount and no effective capabilities. It can exercise the notifier with a
synthetic syscall and compile the BPF policy. The outer sandbox can mask
Internet-socket, compat and netlink notifications and block role socket domain
inspection and `SO_PASSCRED`. The fixture
exercises the role decision with synthetic credential and cgroup inputs.
Kernel BPF attachment, packet enforcement, child role migration and the
assembled egress trajectory require the qualification host.
