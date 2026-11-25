/* Launch a process tree with a kernel seccomp attempt counter. Linux x86-64. */
#define _GNU_SOURCE
#include <errno.h>
#include <limits.h>
#include <linux/audit.h>
#include <linux/close_range.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <poll.h>
#include <signal.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

#define CALL(n) BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (n), 0, 1)
#define RET(n) BPF_STMT(BPF_RET | BPF_K, (n))
#define LOAD(member) BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, member))
#define EQ(n, skip) BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (n), 0, (skip))
#define REPORT RET(SECCOMP_RET_USER_NOTIF)
#define ALLOW RET(SECCOMP_RET_ALLOW)
#define PROBE 0x55504d53

static int filter(int endpoint_gate) {
    const unsigned internet = endpoint_gate ? SECCOMP_RET_ALLOW : SECCOMP_RET_USER_NOTIF;
    struct sock_filter rules[] = {
        LOAD(arch), BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_X86_64, 1, 0),
        REPORT, /* compat and any other ABI: count before refusing */
        LOAD(nr),
        BPF_JUMP(BPF_JMP | BPF_JSET | BPF_K, 0x40000000, 0, 1), REPORT, /* x32 */
        CALL(SYS_io_uring_setup), REPORT,
        CALL(SYS_ptrace), REPORT,
        CALL(SYS_pidfd_getfd), REPORT,
        CALL(SYS_bpf), REPORT,
        CALL(SYS_seccomp), REPORT,
        EQ(SYS_prctl, 4),
        LOAD(args[0]), EQ(PR_SET_SECCOMP, 1), REPORT, ALLOW,
        EQ(SYS_getppid, 4),
        LOAD(args[0]), EQ(PROBE, 1), REPORT, ALLOW,
        EQ(SYS_socket, 8),
        LOAD(args[0]),
        EQ(AF_UNIX, 1), ALLOW,
        EQ(AF_INET, 1), RET(internet),
        EQ(AF_INET6, 1), RET(internet),
        REPORT,
        ALLOW
    };
    struct sock_fprog program = {sizeof(rules) / sizeof(*rules), rules};
    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0))
        return -1;
    return syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &program);
}

static int send_listener(int socket, int listener) {
    char byte = '+';
    struct iovec vec = {&byte, 1};
    char buffer[CMSG_SPACE(sizeof(listener))];
    struct msghdr message = {.msg_iov = &vec, .msg_iovlen = 1, .msg_control = buffer,
                             .msg_controllen = sizeof(buffer)};
    struct cmsghdr *control = CMSG_FIRSTHDR(&message);
    control->cmsg_level = SOL_SOCKET;
    control->cmsg_type = SCM_RIGHTS;
    control->cmsg_len = CMSG_LEN(sizeof(listener));
    memcpy(CMSG_DATA(control), &listener, sizeof(listener));
    return sendmsg(socket, &message, 0) == 1 ? 0 : -1;
}

static int receive_listener(int socket) {
    char byte;
    struct iovec vec = {&byte, 1};
    char buffer[CMSG_SPACE(sizeof(int))];
    struct msghdr message = {.msg_iov = &vec, .msg_iovlen = 1, .msg_control = buffer,
                             .msg_controllen = sizeof(buffer)};
    if (recvmsg(socket, &message, MSG_CMSG_CLOEXEC) != 1)
        return -1;
    struct cmsghdr *control = CMSG_FIRSTHDR(&message);
    if (!control || control->cmsg_level != SOL_SOCKET || control->cmsg_type != SCM_RIGHTS)
        return -1;
    int listener;
    memcpy(&listener, CMSG_DATA(control), sizeof(listener));
    return listener;
}

static void interrupted(int signal) {
    (void)signal;
}

static int supervise(int listener, pid_t root) {
    struct seccomp_notif_sizes sizes;
    if (syscall(SYS_seccomp, SECCOMP_GET_NOTIF_SIZES, 0, &sizes))
        return 125;
    struct seccomp_notif *request = calloc(1, sizes.seccomp_notif);
    struct seccomp_notif_resp *reply = calloc(1, sizes.seccomp_notif_resp);
    if (!request || !reply)
        return 125;
    int status, root_status = -1, child_failed = 0;
    unsigned long attempts = 0;
    unsigned long netlink = 0;
    int probed = 0;
    struct pollfd events = {.fd = listener, .events = POLLIN};
    for (;;) {
        pid_t done;
        while ((done = waitpid(-1, &status, WNOHANG)) > 0) {
            if (done == root)
                root_status = status;
            else if (WIFSIGNALED(status) && WTERMSIG(status) == SIGSYS)
                child_failed = 1;
        }
        if (done < 0 && errno == ECHILD)
            break;
        if (done < 0 && errno != EINTR)
            return 125;
        if (poll(&events, 1, 100) < 0) {
            if (errno == EINTR)
                continue;
            return 125;
        }
        if (!(events.revents & POLLIN))
            continue;
        memset(request, 0, sizes.seccomp_notif);
        if (ioctl(listener, SECCOMP_IOCTL_NOTIF_RECV, request) < 0) {
            if (errno == EINTR || errno == ENOENT)
                continue;
            return 125;
        }
        if (!probed && request->pid == (unsigned) root && request->data.nr == SYS_getppid) {
            probed = 1;
        } else if (request->data.arch == AUDIT_ARCH_X86_64 && request->data.nr == SYS_socket
                   && (unsigned)request->data.args[0] == AF_NETLINK) {
            netlink++;
        } else {
            attempts++;
        }
        reply->id = request->id;
        reply->error = -EPERM;
        if (ioctl(listener, SECCOMP_IOCTL_NOTIF_SEND, reply) < 0 && errno != ENOENT)
            return 125;
    }
    fprintf(stderr, "upms egress: denied_syscalls=%lu\n", attempts);
    fprintf(stderr, "upms egress: denied_netlink=%lu\n", netlink);
    if (attempts || child_failed)
        return 126;
    if (!probed || root_status < 0 || !WIFEXITED(root_status))
        return 125;
    return WEXITSTATUS(root_status);
}

static int close_on_exec(int endpoint_gate) {
    const char *declared = endpoint_gate ? getenv("UPMS_EGRESS_BACKUP_FD") : NULL;
    if (!declared) {
        if (unsetenv("UPMS_EGRESS_BACKUP_FD"))
            return -1;
        return syscall(SYS_close_range, 3U, ~0U, CLOSE_RANGE_CLOEXEC);
    }
    char *end;
    errno = 0;
    long fd = strtol(declared, &end, 10);
    if (errno || end == declared || *end || fd < 3 || fd > INT_MAX)
        return -1;
    int domain;
    socklen_t length = sizeof(domain);
    if (getsockopt(fd, SOL_SOCKET, SO_DOMAIN, &domain, &length) || domain != AF_UNIX)
        return -1;
    if (fd > 3 && syscall(SYS_close_range, 3U, (unsigned)fd - 1, CLOSE_RANGE_CLOEXEC))
        return -1;
    return syscall(SYS_close_range, (unsigned)fd + 1, ~0U, CLOSE_RANGE_CLOEXEC);
}

int main(int argc, char **argv) {
    if (argc < 3 || (strcmp(argv[1], "local") && strcmp(argv[1], "endpoint-gate")))
        return 125;
    for (int fd = 0; fd < 3; fd++) {
        struct stat metadata;
        if (!fstat(fd, &metadata) && S_ISSOCK(metadata.st_mode)) {
            int domain;
            socklen_t length = sizeof(domain);
            if (getsockopt(fd, SOL_SOCKET, SO_DOMAIN, &domain, &length) || domain != AF_UNIX)
                return 125;
        }
    }
    if (prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0))
        return 125;
    struct sigaction action = {.sa_handler = interrupted};
    if (sigaction(SIGCHLD, &action, NULL))
        return 125;
    int pair[2];
    if (socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0, pair))
        return 125;
    pid_t child = fork();
    if (child < 0)
        return 125;
    if (child == 0) {
        close(pair[0]);
        int endpoint_gate = !strcmp(argv[1], "endpoint-gate");
        int listener = filter(endpoint_gate);
        if (listener < 0 || send_listener(pair[1], listener))
            _exit(125);
        close(listener);
        close(pair[1]);
        if (syscall(SYS_getppid, PROBE) != -1 || errno != EPERM)
            _exit(125);
        if (setenv("ORT_DISABLE_TELEMETRY", "1", 1))
            _exit(125);
        if (close_on_exec(endpoint_gate))
            _exit(125);
        execvp(argv[2], argv + 2);
        _exit(125);
    }
    close(pair[1]);
    int listener = receive_listener(pair[0]);
    close(pair[0]);
    if (listener < 0) {
        waitpid(child, NULL, 0);
        return 125;
    }
    int result = supervise(listener, child);
    close(listener);
    return result;
}
