/* B-3 draft: descriptor-bound birth and first directory access. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/magic.h>
#include <linux/sched.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/vfs.h>
#include <sys/syscall.h>
#include <unistd.h>

struct role_access {
    const char *path;
    int pin;
};

int upms_b3_seal_workload(const void *bytes, size_t size)
{
    int fd = memfd_create("upms-b3-workload", MFD_CLOEXEC | MFD_ALLOW_SEALING);
    if (fd < 0)
        return -1;
    const unsigned char *cursor = bytes;
    while (size != 0) {
        ssize_t written = write(fd, cursor, size);
        if (written < 0 && errno == EINTR)
            continue;
        if (written <= 0) {
            if (written == 0)
                errno = EIO;
            goto failed;
        }
        cursor += written;
        size -= (size_t)written;
    }
    if (fchmod(fd, 0555) == 0 && fcntl(fd, F_ADD_SEALS,
            F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) == 0)
        return fd;

failed:
    {
        int saved_errno = errno;
        close(fd);
        errno = saved_errno;
        return -1;
    }
}

static int same_directory(const struct role_access *role)
{
    struct stat pinned, opened;
    int fd = openat(AT_FDCWD, role->path, O_PATH | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
    if (fd < 0)
        return 0;
    int equal = fstat(role->pin, &pinned) == 0 && fstat(fd, &opened) == 0
        && pinned.st_dev == opened.st_dev && pinned.st_ino == opened.st_ino;
    return close(fd) == 0 && equal;
}

static _Noreturn void child_exec(int cwd, const int pipes[3], int executable,
                                int receipt, const struct role_access *roles, size_t count,
                                char *const argv[], char *const envp[], const sigset_t *blocked)
{
    sigset_t empty;
    if (sigemptyset(&empty) < 0)
        _exit(126);
    struct sigaction action = { .sa_handler = SIG_DFL, .sa_mask = empty };
    for (int sig = 1; sig < NSIG; ++sig) {
        if (sig != SIGSTOP && sig != SIGKILL && sigismember(blocked, sig) == 1
                && sigaction(sig, &action, NULL) < 0)
            _exit(126);
    }
    if (syscall(SYS_fchdir, cwd) < 0)
        _exit(126);
    for (size_t index = 0; index < count; ++index) {
        if (!same_directory(&roles[index]))
            _exit(126);
    }
    for (int fd = 0; fd < 3; ++fd) {
        if (syscall(SYS_dup3, pipes[fd], fd, 0) < 0)
            _exit(126);
    }
    if (write(receipt, "1", 1) != 1 || close(receipt) < 0)
        _exit(126);
    if (executable == 3) {
        if (fcntl(3, F_SETFD, FD_CLOEXEC) < 0)
            _exit(126);
    } else if (syscall(SYS_dup3, executable, 3, O_CLOEXEC) < 0) {
        _exit(126);
    }
    if (syscall(SYS_close_range, 4U, ~0U, 0U) < 0)
        _exit(126);
    if (sigprocmask(SIG_SETMASK, &empty, NULL) < 0)
        _exit(126);
    syscall(SYS_execveat, 3, "", argv, envp, AT_EMPTY_PATH);
    _exit(126);
}

/* On success return the PID even if restoring the caller's mask fails.
 * The caller owns the receipt read end and handles all post-birth errors. */
long upms_b3_clone_exec(int cgroup, int cwd, const int pipes[3], int executable,
                        int receipt, const struct role_access *roles, size_t count,
                        char *const argv[], char *const envp[])
{
    if (executable < 3 || receipt < 3 || receipt == executable || count == 0) {
        errno = EINVAL;
        return -1;
    }
    struct statfs filesystem;
    if (fstatfs(cgroup, &filesystem) < 0)
        return -1;
    if (filesystem.f_type != CGROUP2_SUPER_MAGIC) {
        errno = EINVAL;
        return -1;
    }
    struct clone_args args = {
        .flags = CLONE_INTO_CGROUP,
        .exit_signal = SIGCHLD,
        .cgroup = (uint64_t)cgroup,
    };
    sigset_t blocked, previous;
    if (sigfillset(&blocked) < 0 || sigprocmask(SIG_BLOCK, &blocked, &previous) < 0)
        return -1;
    long child = syscall(SYS_clone3, &args, sizeof(args));
    if (child == 0)
        child_exec(cwd, pipes, executable, receipt, roles, count, argv, envp, &blocked);
    int saved_errno = errno;
    sigprocmask(SIG_SETMASK, &previous, NULL);
    errno = saved_errno;
    return child;
}
