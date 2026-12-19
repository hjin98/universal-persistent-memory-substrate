/* Native birth and pre-exec boundary. No standalone or installed entry. */
#define _GNU_SOURCE
#include <linux/sched.h>
#include <signal.h>
#include <stdint.h>
#include <sys/syscall.h>
#include <unistd.h>

/*
 * The caller verifies the pinned cgroup, cwd, three distinct pipe fds >= 3,
 * the executable, argv, environment, and the key-free launch domain.
 * No allocator or interpreter runs in the child after clone3.
 */
_Noreturn void upms_b0d_exec(int cwd, const int pipes[3], const char *executable,
                            char *const argv[], char *const envp[])
{
    if (syscall(SYS_fchdir, cwd) < 0)
        _exit(126);
    for (int fd = 0; fd < 3; ++fd) {
        if (syscall(SYS_dup3, pipes[fd], fd, 0) < 0)
            _exit(126);
    }
    if (syscall(SYS_close_range, 3U, ~0U, 0U) < 0)
        _exit(126);
    syscall(SYS_execve, executable, argv, envp);
    _exit(126);
}

long upms_b0d_clone_exec(int cgroup, int cwd, const int pipes[3], const char *executable,
                         char *const argv[], char *const envp[])
{
    struct clone_args args = {
        .flags = CLONE_INTO_CGROUP,
        .exit_signal = SIGCHLD,
        .cgroup = (uint64_t)cgroup,
    };
    long child = syscall(SYS_clone3, &args, sizeof(args));
    if (child == 0)
        upms_b0d_exec(cwd, pipes, executable, argv, envp);
    return child;
}
