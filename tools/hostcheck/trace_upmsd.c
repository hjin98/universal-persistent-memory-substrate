/* HC-1(c) Linux x86-64 syscall tracer. The daemon serves normally. Its
 * checker supervisor is confined before exec and traced through every clone.
 * The trace reports syscall counts and denial numbers, never syscall buffers. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/audit.h>
#include <linux/ptrace.h>
#include <linux/sched.h>
#include <setjmp.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/types.h>
#include <sys/user.h>
#include <sys/wait.h>
#include <unistd.h>

extern long ptrace(int, ...);

enum role { DAEMON, SUPERVISOR, CHECKER };
struct task {
    pid_t tid;
    enum role role;
    bool known, parked, denied, thread, fork_expected, exec_pending, clones_thread;
    uint64_t pipe_result;
    long last_call;
    int output, pipe_write;
    pid_t checker;
    char output_pipe[64], report_pipe[64];
    struct task *next;
};
static struct task *tasks;
static unsigned supervisors, checkers, denials;
static unsigned long calls[3];
static volatile sig_atomic_t diagnostic_requested;
static const char *script, *pg_status, *pg_data, *interpreter;
static pid_t daemon_pid;
static unsigned status_execs, daemon_execs;

static _Noreturn void fail(const char *operation) {
    fprintf(stderr, "hostcheck trace: %s failed (errno=%d)\n", operation, errno);
    exit(125);
}

static jmp_buf ended;

/* A task can be killed between waitpid and a request on it. The request then
 * gives ESRCH and the task's stop is over. waitpid still reports its end. */
static _Noreturn void refused(const char *operation) {
    if (errno == ESRCH)
        longjmp(ended, 1);
    fail(operation);
}

static struct task *lookup(pid_t id) {
    for (struct task *item = tasks; item; item = item->next)
        if (item->tid == id)
            return item;
    struct task *item = calloc(1, sizeof(*item));
    if (!item)
        fail("allocation");
    item->tid = id;
    item->pipe_write = -1;
    item->next = tasks;
    tasks = item;
    return item;
}

static void forget(struct task *item) {
    struct task **link = &tasks;
    while (*link != item)
        link = &(*link)->next;
    *link = item->next;
    free(item);
}

static long peek(pid_t id, uint64_t address) {
    errno = 0;
    long value = ptrace(PTRACE_PEEKDATA, id, address, 0);
    if (errno)
        refused("read syscall arguments");
    return value;
}

static bool spelling(pid_t id, uint64_t address, const char *expected) {
    if (!address)
        return false;
    for (; *expected; ++expected, ++address) {
        uint64_t aligned = address & ~(sizeof(long) - 1);
        unsigned long word = (unsigned long)peek(id, aligned);
        if (((word >> (8 * (address - aligned))) & 255U) != (unsigned char)*expected)
            return false;
    }
    uint64_t aligned = address & ~(sizeof(long) - 1);
    unsigned long word = (unsigned long)peek(id, aligned);
    return ((word >> (8 * (address - aligned))) & 255U) == 0;
}

static bool supervisor_exec(pid_t id, uint64_t argv) {
    // Match the script independently of Python's flags so a bytecode
    // regression is confined instead of escaping the trace.
    for (size_t slot = 0; slot < 8; ++slot) {
        uint64_t argument = peek(id, argv + slot * sizeof(long));
        if (!argument)
            break;
        if (spelling(id, argument, script))
            return true;
    }
    return false;
}

/* An unreadable /proc entry counts only while its task still exists. */
static void present(pid_t id) {
    int error = errno;
    struct user_regs_struct regs;
    if (ptrace(PTRACE_GETREGS, id, 0, &regs) < 0)
        refused("find task");
    errno = error;
}

static bool pipe_identity(pid_t pid, int fd, char identity[64]) {
    char path[64];
    snprintf(path, sizeof(path), "/proc/%d/fd/%d", pid, fd);
    ssize_t length = readlink(path, identity, 63);
    if (length < 0) {
        present(pid);
        return false;
    }
    identity[length] = 0;
    return strncmp(identity, "pipe:[", 6) == 0;
}

static bool executable(pid_t id, const char *expected) {
    char proc[64], actual[4096];
    snprintf(proc, sizeof(proc), "/proc/%d/exe", id);
    ssize_t length = readlink(proc, actual, sizeof(actual) - 1);
    if (length < 0) {
        present(id);
        fail("read executed image");
    }
    actual[length] = 0;
    return !strcmp(actual, expected);
}

static void exec_stop(struct task *item) {
    item->exec_pending = false;
    if (item->role != DAEMON)
        fail("unconfined descendant exec");
    struct user_regs_struct regs;
    if (ptrace(PTRACE_GETREGS, item->tid, 0, &regs) < 0)
        refused("get exec stack");
    /* At Linux's exec stop the new image has executed no user code. */
    if (item->tid == daemon_pid && ++daemon_execs == 1 && executable(item->tid, interpreter))
        return;
    uint64_t argv = regs.rsp + sizeof(long);
    if (executable(item->tid, interpreter) && supervisor_exec(item->tid, argv)) {
        /* Count it only when bound: the task can be killed during the check. */
        if (supervisors || !pipe_identity(item->tid, STDOUT_FILENO, item->output_pipe))
            fail("bind supervisor report pipe");
        supervisors = 1;
        item->role = SUPERVISOR;
        item->thread = false;
        item->output = STDOUT_FILENO;
        --calls[DAEMON];
        ++calls[SUPERVISOR];
    } else if (executable(item->tid, pg_status) &&
               spelling(item->tid, peek(item->tid, argv), pg_status) &&
               spelling(item->tid, peek(item->tid, argv + sizeof(long)), "-D") &&
               spelling(item->tid, peek(item->tid, argv + 2 * sizeof(long)), pg_data) &&
               spelling(item->tid, peek(item->tid, argv + 3 * sizeof(long)), "status") &&
               !peek(item->tid, argv + 4 * sizeof(long)) && ++status_execs == 1) {
        return; /* the already-running PostgreSQL fixture's declared readiness probe */
    } else {
        fail("unexpected daemon descendant exec");
    }
}

static bool readonly(uint64_t flags) {
    return (flags & (O_ACCMODE | O_CREAT | O_TRUNC | O_APPEND)) == O_RDONLY
        && (flags & O_TMPFILE) != O_TMPFILE;
}

static uint64_t clone_flags(long nr, const uint64_t args[6], pid_t id) {
    if (nr == SYS_clone)
        return args[0];
    if (nr == SYS_clone3 && args[1] >= sizeof(long))
        return (uint64_t)peek(id, args[0]);
    return 0;
}

static bool allowed(struct task *item, long nr, const uint64_t a[6]) {
    switch (nr) {
    case SYS_open: return readonly(a[1]);
    case SYS_openat: return readonly(a[2]);
    case SYS_write: case SYS_writev: {
        char destination[64];
        return (int)a[0] == item->output && pipe_identity(item->tid, item->output, destination)
            && !strcmp(destination, item->output_pipe);
    }
    case SYS_mmap: return !(a[2] & PROT_WRITE) || !(a[3] & MAP_SHARED);
    case SYS_ioctl:
        return a[1] == TCGETS || a[1] == TIOCGWINSZ || a[1] == FIONREAD || a[1] == FIOCLEX;
    case SYS_fcntl:
        return a[1] == F_GETFD || a[1] == F_GETFL || (a[1] == F_SETFD && a[2] == FD_CLOEXEC);
    case SYS_pipe: case SYS_pipe2:
        if (item->role != SUPERVISOR || item->thread || item->pipe_write >= 0)
            return false;
        item->pipe_result = a[0];
        return true;
    case SYS_fork: case SYS_vfork: case SYS_clone: case SYS_clone3:
        if (clone_flags(nr, a, item->tid) & CLONE_THREAD)
            return true;
        item->fork_expected = item->role == SUPERVISOR && !item->thread && item->pipe_write >= 0;
        return item->fork_expected;
    case SYS_kill:
        return item->role == SUPERVISOR && a[1] == SIGKILL && item->checker > 0 && item->checker == (pid_t)a[0];
    case SYS_read: case SYS_readv: case SYS_pread64: case SYS_close:
    case SYS_access: case SYS_faccessat: case SYS_faccessat2:
    case SYS_stat: case SYS_fstat: case SYS_lstat: case SYS_newfstatat: case SYS_statx:
    case SYS_readlink: case SYS_readlinkat: case SYS_getdents64: case SYS_lseek:
    case SYS_brk: case SYS_mprotect: case SYS_munmap: case SYS_mremap: case SYS_madvise:
    case SYS_rt_sigaction: case SYS_rt_sigprocmask: case SYS_rt_sigreturn:
    case SYS_sigaltstack: case SYS_futex: case SYS_rseq: case SYS_set_robust_list:
    case SYS_set_tid_address: case SYS_arch_prctl:
    case SYS_getpid: case SYS_gettid: case SYS_getppid: case SYS_wait4:
    case SYS_getuid: case SYS_geteuid: case SYS_getgid: case SYS_getegid:
    case SYS_getgroups: case SYS_sysinfo: case SYS_uname: case SYS_getrandom:
    case SYS_getcwd: case SYS_sched_getaffinity: case SYS_sched_yield:
    case SYS_clock_gettime: case SYS_clock_nanosleep: case SYS_nanosleep:
    case SYS_poll: case SYS_ppoll: case SYS_select: case SYS_pselect6:
    case SYS_exit: case SYS_exit_group:
        return true;
    case SYS_prlimit64:
        return a[2] == 0;
    default:
        return false;
    }
}

static void syscall_stop(struct task *item) {
    struct ptrace_syscall_info info;
    if (ptrace(PTRACE_GET_SYSCALL_INFO, item->tid, sizeof(info), &info) < 0)
        refused("get syscall");
    if (info.op == PTRACE_SYSCALL_INFO_EXIT) {
        if (item->denied) {
            struct user_regs_struct regs;
            if (ptrace(PTRACE_GETREGS, item->tid, 0, &regs) < 0)
                refused("get return register");
            regs.rax = -EPERM;
            if (ptrace(PTRACE_SETREGS, item->tid, 0, &regs) < 0)
                refused("set denied return");
            item->denied = false;
        }
        item->fork_expected = false;
        if (item->pipe_result) {
            if (!info.exit.is_error) {
                long pair = peek(item->tid, item->pipe_result);
                int fds[2];
                memcpy(fds, &pair, sizeof(fds));
                if (!pipe_identity(item->tid, fds[1], item->report_pipe))
                    fail("bind checker report pipe");
                item->pipe_write = fds[1];
            }
            item->pipe_result = 0;
        }
        return;
    }
    if (info.op != PTRACE_SYSCALL_INFO_ENTRY)
        return;
    long nr = info.entry.nr;
    item->last_call = nr;
    uint64_t a[6];
    memcpy(a, info.entry.args, sizeof(a));
    bool native = info.arch == AUDIT_ARCH_X86_64 && nr < (1L << 30);
    ++calls[item->role];
    // The daemon disables dumpability. Reject clone3 in that phase
    // before it runs. Linux returns ENOSYS and libc retries with clone.
    bool reject_clone3 = item->role == DAEMON && native && nr == SYS_clone3;
    uint64_t flags = reject_clone3 ? 0 : clone_flags(nr, a, item->tid);
    item->clones_thread = flags & CLONE_THREAD;
    bool launch = nr == SYS_execve || nr == SYS_execveat || nr == SYS_dup2 || nr == SYS_dup3 ||
        nr == SYS_exit || nr == SYS_exit_group || nr == SYS_rt_sigaction ||
        nr == SYS_rt_sigprocmask || nr == SYS_close || nr == SYS_close_range ||
        (nr == SYS_openat && readonly(a[2])) || (nr == SYS_prlimit64 && !a[2]) || nr == SYS_getdents64;
    if (!reject_clone3 && native && !(flags & CLONE_UNTRACED)
        && (item->role == DAEMON ? (!item->exec_pending || launch) : allowed(item, nr, a)))
        return;
    if (!reject_clone3) {
        /* Count the attempt first: the task can be killed before its call is changed. */
        item->denied = true;
        ++denials;
        fprintf(stderr, "hostcheck trace: denied role=%d syscall=%ld", item->role, nr);
        if (nr == SYS_ioctl)
            fprintf(stderr, " request=%#lx", (unsigned long)a[1]);
        if (nr == SYS_write)
            fprintf(stderr, " fd=%d", (int)a[0]);
        fputc('\n', stderr);
    }
    struct user_regs_struct regs;
    if (ptrace(PTRACE_GETREGS, item->tid, 0, &regs) < 0)
        refused("get syscall register");
    regs.orig_rax = -1;
    if (ptrace(PTRACE_SETREGS, item->tid, 0, &regs) < 0)
        refused("deny syscall");
}

static void resume(struct task *item, int signal_number) {
    if (ptrace(PTRACE_SYSCALL, item->tid, 0, signal_number) < 0 && errno != ESRCH)
        fail("resume tracee");
}

static void clone_event(struct task *parent) {
    unsigned long id;
    if (ptrace(PTRACE_GETEVENTMSG, parent->tid, 0, &id) < 0) {
        /* A thread ends with its process. Another process would stay stopped. */
        if (parent->clones_thread)
            refused("get child");
        fail("get child");
    }
    struct task *child = lookup((pid_t)id);
    child->known = true;
    child->role = parent->role;
    child->output = parent->output;
    memcpy(child->output_pipe, parent->output_pipe, sizeof(child->output_pipe));
    child->thread = true;
    child->exec_pending = parent->role == DAEMON && !parent->clones_thread;
    if (parent->fork_expected) {
        child->role = CHECKER;
        child->thread = false;
        child->output = parent->pipe_write;
        memcpy(child->output_pipe, parent->report_pipe, sizeof(child->output_pipe));
        parent->pipe_write = -1;
        parent->checker = child->tid;
        ++checkers;
    }
    if (child->parked)
        resume(child, 0);
}

static void stopped(struct task *item, int status) {
    unsigned event = (unsigned)status >> 16;
    int sig = WSTOPSIG(status);
    if (sig == (SIGTRAP | 0x80)) {
        syscall_stop(item);
        sig = 0;
    } else if (event == PTRACE_EVENT_FORK || event == PTRACE_EVENT_VFORK || event == PTRACE_EVENT_CLONE) {
        clone_event(item);
        sig = 0;
    } else if (event == PTRACE_EVENT_EXEC) {
        exec_stop(item);
        sig = 0;
    } else if (sig == SIGTRAP || sig == SIGSTOP) {
        sig = 0;
    }
    resume(item, sig);
}

static void request_diagnostic(int signal_number) {
    (void)signal_number;
    diagnostic_requested = 1;
}

int main(int argc, char **argv) {
    if (argc < 6)
        return 125;
    script = argv[1];
    pg_status = realpath(argv[2], NULL);
    pg_data = argv[3];
    interpreter = realpath(argv[4], NULL);
    if (!pg_status || !interpreter)
        fail("resolve declared executables");
    struct sigaction diagnostic = {.sa_handler = request_diagnostic};
    if (sigaction(SIGUSR1, &diagnostic, NULL) < 0)
        fail("set trace diagnostics");
    pid_t root = fork();
    daemon_pid = root;
    if (root < 0)
        fail("fork workload");
    if (!root) {
        if (ptrace(PTRACE_TRACEME, 0, 0, 0) < 0)
            fail("PTRACE_TRACEME");
        raise(SIGSTOP);
        execv(argv[4], argv + 4);
        fail("exec workload");
    }
    int status;
    if (waitpid(root, &status, 0) != root || !WIFSTOPPED(status))
        fail("initial trace stop");
    if (ptrace(PTRACE_SETOPTIONS, root, 0, PTRACE_O_TRACESYSGOOD | PTRACE_O_TRACECLONE
               | PTRACE_O_TRACEFORK | PTRACE_O_TRACEVFORK | PTRACE_O_TRACEEXEC | PTRACE_O_EXITKILL) < 0)
        fail("set trace options");
    struct task *first = lookup(root);
    first->known = true;
    printf("ready %d\n", root);
    fflush(stdout);
    resume(first, 0);
    int root_exit = 125;
    while (tasks) {
        pid_t id = waitpid(-1, &status, __WALL);
        if (id < 0 && errno == EINTR) {
            if (diagnostic_requested) {
                diagnostic_requested = 0;
                fprintf(stderr, "hostcheck trace: pending supervisor=%u checker=%u\n", supervisors, checkers);
                for (struct task *item = tasks; item; item = item->next)
                    fprintf(stderr, "hostcheck trace: pending role=%d syscall=%ld\n", item->role, item->last_call);
            }
            continue;
        }
        if (id < 0)
            fail("wait for syscall");
        struct task *item = lookup(id);
        if (WIFEXITED(status) || WIFSIGNALED(status)) {
            if (item->exec_pending && !denials)
                fail("daemon descendant exited without exec");
            if (id == root)
                root_exit = WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
            forget(item);
            continue;
        }
        if (!item->known) {
            item->parked = true;
            continue;
        }
        if (!setjmp(ended))
            stopped(item, status);
    }
    printf("summary %u %u %u %lu %lu %lu\n", supervisors, checkers, denials,
           calls[DAEMON], calls[SUPERVISOR], calls[CHECKER]);
    return denials || status_execs != 1 || supervisors != 1 ? 126 : root_exit;
}
