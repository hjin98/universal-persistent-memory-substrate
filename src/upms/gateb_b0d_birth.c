/* Native birth and pre-exec boundary. No standalone or installed entry. */
#define _GNU_SOURCE
#include <errno.h>
#include <linux/sched.h>
#include <signal.h>
#include <stdint.h>
#include <sys/syscall.h>
#include <unistd.h>

static int block_signals(sigset_t *blocked, sigset_t *previous)
{
    if (sigfillset(blocked) < 0)
        return -1;
    return sigprocmask(SIG_BLOCK, blocked, previous);
}

/*
 * The caller verifies the pinned cgroup, cwd, three distinct pipe fds >= 3,
 * the absolute executable, argv, environment, and the key-free launch domain.
 * No allocator or interpreter runs in the child after clone3.
 */
_Noreturn void upms_b0d_exec(int cwd, const int pipes[3], const char *executable,
                            char *const argv[], char *const envp[])
{
    if (!executable || executable[0] != '/')
        _exit(126);
    sigset_t blocked, empty;
    if (block_signals(&blocked, NULL) < 0 || sigemptyset(&empty) < 0)
        _exit(126);
    struct sigaction action = { .sa_handler = SIG_DFL, .sa_mask = empty };
    for (int sig = 1; sig < NSIG; ++sig) {
        /* sigfillset omits the C library's private signals. */
        if (sig != SIGSTOP && sig != SIGKILL && sigismember(&blocked, sig) == 1
                && sigaction(sig, &action, NULL) < 0)
            _exit(126);
    }
    if (syscall(SYS_fchdir, cwd) < 0)
        _exit(126);
    for (int fd = 0; fd < 3; ++fd) {
        if (syscall(SYS_dup3, pipes[fd], fd, 0) < 0)
            _exit(126);
    }
    if (syscall(SYS_close_range, 3U, ~0U, 0U) < 0)
        _exit(126);
    if (sigprocmask(SIG_SETMASK, &empty, NULL) < 0)
        _exit(126);
    syscall(SYS_execve, executable, argv, envp);
    _exit(126);
}

long upms_b0d_clone_exec(int cgroup, int cwd, const int pipes[3], const char *executable,
                         char *const argv[], char *const envp[])
{
    if (!executable || executable[0] != '/') {
        errno = EINVAL;
        return -1;
    }
    struct clone_args args = {
        .flags = CLONE_INTO_CGROUP,
        .exit_signal = SIGCHLD,
        .cgroup = (uint64_t)cgroup,
    };
    sigset_t blocked, previous;
    if (block_signals(&blocked, &previous) < 0)
        return -1;
    long child = syscall(SYS_clone3, &args, sizeof(args));
    if (child == 0)
        upms_b0d_exec(cwd, pipes, executable, argv, envp);
    int clone_errno = errno;
    /* The saved mask is valid for this thread. Keep the returned PID for readback. */
    sigprocmask(SIG_SETMASK, &previous, NULL);
    errno = clone_errno;
    return child;
}
