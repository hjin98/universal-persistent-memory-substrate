#!/usr/bin/env python3
"""UPMS host confidentiality check (owner decision D-144).

Reports host settings that UPMS has no authority over but that can expose what
it protects: swap and hibernation images, crash-dump capture, memory inspection
by other processes, a data directory on a network or cloud-synchronized file
system, administrators, external backups, and plaintext copies that external
clients (agent runtimes) keep of what UPMS released to them.

It only reads. It never changes a host setting and never blocks anything: the
exit status is 0 unless --strict is given and a warning was found. Standard
library only; Linux checks, other systems report "not checked".

Usage:
  python3 upms_hostcheck.py [--data-dir DIR] [--json] [--strict]

Every finding has a level: WARN (can expose protected data), INFO (worth
knowing), OK, or UNKNOWN (could not be read; nothing is assumed).
"""
import argparse, grp, json, os, platform, pwd, stat, sys

WARN, INFO, OK, UNKNOWN = "WARN", "INFO", "OK", "UNKNOWN"
NETWORK_FS = {"nfs", "nfs4", "cifs", "smb3", "smbfs", "9p", "fuse.sshfs", "sshfs", "afs", "ceph", "glusterfs", "fuse.rclone", "davfs", "fuse.s3fs"}
SYNC_MARKERS = {".megaignore": "MEGA", ".dropbox": "Dropbox", ".dropbox.cache": "Dropbox", ".stfolder": "Syncthing", ".sync": "Resilio Sync", "desktop.ini": None}
SYNC_DIR_NAMES = {"MEGA": "MEGA", "Dropbox": "Dropbox", "OneDrive": "OneDrive", "Nextcloud": "Nextcloud", "ownCloud": "ownCloud", "Google Drive": "Google Drive", "pCloudDrive": "pCloud", "Sync": "Sync.com"}
CLIENT_RECORDS = [
    (".codex/sessions", "Codex"),
    (".codex/archived_sessions", "Codex"),
    (".omp/agent/sessions", "OMP"),
    (".claude/projects", "Claude Code"),
]


class Host:
    """File access rooted at `root`, so tests can supply a fake /proc and /sys."""

    def __init__(self, root="/", home=None):
        self.root = root
        self.home = home if home is not None else os.path.expanduser("~")

    def p(self, path):
        return os.path.join(self.root, path.lstrip("/"))

    def read(self, path):
        try:
            with open(self.p(path), encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return None

    def exists(self, path):
        return os.path.exists(self.p(path))


def finding(check, level, summary, detail="", action=""):
    return {"check": check, "level": level, "summary": summary, "detail": detail, "action": action}


def block_dev_is_encrypted(h, major, minor, seen=None):
    """True if the block device or any device it sits on is a dm-crypt mapping.
    None if it cannot be determined."""
    seen = seen or set()
    key = "%d:%d" % (major, minor)
    if key in seen:
        return False
    seen.add(key)
    base = "/sys/dev/block/%s" % key
    if not h.exists(base):
        return None
    uuid = h.read(base + "/dm/uuid")
    if uuid and uuid.strip().startswith("CRYPT-"):
        return True
    slaves = h.p(base + "/slaves")
    try:
        names = os.listdir(slaves)
    except OSError:
        names = []
    for n in names:
        dev = h.read("/sys/class/block/%s/dev" % n)
        if dev and ":" in dev:
            ma, mi = dev.strip().split(":")
            r = block_dev_is_encrypted(h, int(ma), int(mi), seen)
            if r:
                return True
    # a partition: its parent disk cannot be dm-crypt, so the answer is no
    return False


def dev_of_path(h, path):
    try:
        st = os.stat(h.p(path))
    except OSError:
        return None
    return os.major(st.st_dev), os.minor(st.st_dev)


def check_swap(h):
    out = []
    txt = h.read("/proc/swaps")
    if txt is None:
        return [finding("swap", UNKNOWN, "Swap configuration could not be read (/proc/swaps)")]
    rows = [l.split() for l in txt.splitlines()[1:] if l.strip()]
    if not rows:
        return [finding("swap", OK, "No swap is active")]
    for r in rows:
        name, kind = r[0], r[1]
        if name.startswith("/dev/zram"):
            out.append(finding("swap", OK, "Swap %s is compressed RAM (zram), not written to disk" % name))
            continue
        if kind == "partition":
            st = None
            try:
                st = os.stat(h.p(name))
            except OSError:
                pass
            enc = block_dev_is_encrypted(h, os.major(st.st_rdev), os.minor(st.st_rdev)) if st and stat.S_ISBLK(st.st_mode) else None
        else:
            dev = dev_of_path(h, name)
            enc = block_dev_is_encrypted(h, *dev) if dev else None
        if enc is True:
            out.append(finding("swap", OK, "Swap %s (%s) is on an encrypted device" % (name, kind)))
        elif enc is False:
            out.append(finding("swap", WARN, "Swap %s (%s) is not encrypted" % (name, kind),
                               "Memory pages of any process, UPMS's decrypted caches and the agent runtime's copies of retrieved memory among them, can be written to it in plaintext and stay on disk after use.",
                               "Turn it off (sudo swapoff %s, then remove or comment out its line in /etc/fstab), or replace it with encrypted swap or zram." % name))
        else:
            out.append(finding("swap", UNKNOWN, "Could not tell whether swap %s is encrypted" % name, "", "Check that it is on a dm-crypt device, or turn it off."))
    return out


def check_hibernation(h, swap_findings):
    state = h.read("/sys/power/state") or ""
    resume = (h.read("/sys/power/resume") or "").strip()
    cmdline = h.read("/proc/cmdline") or ""
    has_resume = (resume not in ("", "0:0")) or any(w.startswith("resume=") for w in cmdline.split())
    if "disk" not in state.split():
        return [finding("hibernation", OK, "Hibernation to disk is not offered by this kernel")]
    if not has_resume:
        return [finding("hibernation", OK, "Hibernation is supported but no resume device is configured, so no memory image is written")]
    unenc = any(f["level"] == WARN for f in swap_findings)
    return [finding("hibernation", WARN if unenc else INFO,
                    "Hibernation is configured; it writes all of memory to the resume device",
                    "On hibernation, UPMS's decrypted caches and keys still in memory are written to %s." % ("an unencrypted swap device" if unenc else "the resume device"),
                    "Use an encrypted resume device, or disable hibernation.")]


def check_core_dumps(h):
    out = []
    pattern = (h.read("/proc/sys/kernel/core_pattern") or "").strip()
    if not pattern:
        out.append(finding("crash-dumps", UNKNOWN, "The crash-dump pattern could not be read"))
    elif pattern.startswith("|"):
        handler = pattern[1:].split()[0]
        where = {"apport": "/var/crash", "systemd-coredump": "/var/lib/systemd/coredump"}
        loc = next((v for k, v in where.items() if k in handler), "the handler's store")
        out.append(finding("crash-dumps", INFO, "Crash dumps go to %s, stored in %s" % (os.path.basename(handler), loc),
                           "UPMS disables crash dumps in its own processes (D4 §9.6). Other processes that hold memory UPMS released, such as the agent runtime, can still be dumped there in plaintext.",
                           "Disable crash-dump storage for user processes if that matters to you (for example, disable apport or set Storage=none in coredump.conf)."))
    else:
        out.append(finding("crash-dumps", INFO, "Crash dumps are written as files named %r" % pattern,
                           "UPMS disables its own; other processes holding released memory can still be dumped.", ""))
    kexec = (h.read("/sys/kernel/kexec_crash_loaded") or "").strip()
    if kexec == "1":
        out.append(finding("crash-dumps", WARN, "A kernel crash-dump kernel (kdump) is loaded",
                           "A kernel crash writes all of memory, UPMS's caches and keys included, to disk.",
                           "Disable kdump, or send its dumps to an encrypted target."))
    return out


def check_ptrace(h):
    v = (h.read("/proc/sys/kernel/yama/ptrace_scope") or "").strip()
    if v == "":
        return [finding("memory-inspection", UNKNOWN, "The Yama ptrace setting could not be read",
                        "Without Yama, any process of your user may read UPMS's memory.", "Check kernel.yama.ptrace_scope.")]
    if v == "0":
        return [finding("memory-inspection", WARN, "Any process of your user can read another's memory (kernel.yama.ptrace_scope = 0)",
                        "Any program you run, not only UPMS, can read UPMS's keys and decrypted caches.",
                        "Set kernel.yama.ptrace_scope to 1 or higher (sudo sysctl kernel.yama.ptrace_scope=1, and in /etc/sysctl.d).")]
    return [finding("memory-inspection", OK, "Memory inspection is restricted (kernel.yama.ptrace_scope = %s)" % v)]


def mount_of(h, path):
    txt = h.read("/proc/self/mountinfo")
    if txt is None:
        return None
    best = None
    real = os.path.realpath(path)
    for l in txt.splitlines():
        parts = l.split()
        if " - " not in l:
            continue
        mnt = parts[4]
        fstype = l.split(" - ")[1].split()[0]
        if real == mnt or real.startswith(mnt.rstrip("/") + "/") or mnt == "/":
            if best is None or len(mnt) > len(best[0]):
                best = (mnt, fstype)
    return best


def check_data_dir(h, data_dir):
    if not data_dir:
        return [finding("data-directory", INFO, "No data directory given (--data-dir); its file system was not checked")]
    out = []
    m = mount_of(h, data_dir)
    if m is None:
        out.append(finding("data-directory", UNKNOWN, "Could not find the file system of %s" % data_dir))
    elif m[1] in NETWORK_FS or m[1].startswith("fuse.") and m[1] not in ("fuse.gocryptfs",):
        out.append(finding("data-directory", WARN, "%s is on a network or user-space file system (%s at %s)" % (data_dir, m[1], m[0]),
                           "UPMS stores only ciphertext and keyed hashes there, but sizes, timing and access patterns reach another machine, and durability depends on it.",
                           "Keep the UPMS data directory on a local file system."))
    else:
        out.append(finding("data-directory", OK, "%s is on a local %s file system (%s)" % (data_dir, m[1], m[0])))
    # cloud-sync folders: by name and by marker files up the tree
    path = os.path.realpath(data_dir)
    hits = []
    cur = path
    while True:
        base = os.path.basename(cur)
        if base in SYNC_DIR_NAMES:
            hits.append(SYNC_DIR_NAMES[base])
        for mk, svc in SYNC_MARKERS.items():
            if svc and os.path.exists(os.path.join(cur, mk)):
                hits.append(svc)
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    if hits:
        out.append(finding("data-directory", WARN, "%s is inside a cloud-synchronized folder (%s)" % (data_dir, ", ".join(sorted(set(hits)))),
                           "Copies of UPMS's ciphertext, keyed index and their metadata go to the sync service and survive UPMS's deletion there.",
                           "Move the UPMS data directory outside synchronized folders, or exclude it from synchronization."))
    return out


def check_admins(h):
    me = pwd.getpwuid(os.getuid()).pw_name
    admins = set()
    for g in ("sudo", "wheel", "admin"):
        try:
            admins.update(grp.getgrnam(g).gr_mem)
        except KeyError:
            pass
    others = sorted(a for a in admins if a != me)
    if others:
        return [finding("administrators", INFO, "Other accounts can act as root: %s" % ", ".join(others),
                        "An administrator can read any process's memory and UPMS's cached keys; UPMS cannot prevent it.", "")]
    return [finding("administrators", INFO, "No other account is in the sudo, wheel or admin group",
                    "root itself can still read any process's memory.", "")]


def check_client_records(h):
    out = []
    for rel, name in CLIENT_RECORDS:
        path = os.path.join(h.home, rel)
        if os.path.isdir(path):
            n = 0
            for _, _, fs in os.walk(path):
                n += len(fs)
                if n > 100000:
                    break
            out.append(finding("external-clients", WARN, "%s keeps its session records in %s (%d files)" % (name, path, n),
                               "These records keep, unencrypted, whatever passes through that client, including anything UPMS releases to it; UPMS cannot encrypt, correct or delete them, and a deletion in UPMS does not reach them (core §14.1).",
                               "Limit their retention in %s's own settings, or keep them on encrypted storage." % name))
    if not out:
        out.append(finding("external-clients", OK, "No known agent-runtime session records found in the home directory"))
    return out


def check_external_backups(h):
    hits = []
    for path, name in (("/etc/timeshift/timeshift.json", "Timeshift"), (os.path.join(h.home, ".local/share/deja-dup"), "Déjà Dup"), (os.path.join(h.home, ".config/restic"), "restic")):
        if os.path.exists(path if path.startswith(h.home) else h.p(path)):
            hits.append(name)
    if hits:
        return [finding("external-backups", INFO, "Backup tools configured: %s" % ", ".join(hits),
                        "If they include the UPMS data directory, they keep copies of its ciphertext that UPMS's deletion does not reach (UPMS's own backups are separate).",
                        "Exclude the UPMS data directory from them.")]
    return []


def check_disk(h, data_dir):
    if not data_dir:
        return []
    dev = dev_of_path(h, data_dir)
    enc = block_dev_is_encrypted(h, *dev) if dev else None
    if enc:
        return [finding("disk-encryption", OK, "The data directory's disk is encrypted (an extra layer; not required, D-143)")]
    return [finding("disk-encryption", INFO, "The data directory's disk is not encrypted",
                    "Not required: UPMS encrypts what it stores itself (D-143). Swap, hibernation and other programs' files on this disk are not covered by that.", "")]


def run(h, data_dir):
    if platform.system() != "Linux" and h.root == "/":
        return [finding("platform", UNKNOWN, "Host checks are implemented for Linux only; nothing was checked on %s" % platform.system())]
    sw = check_swap(h)
    return (sw + check_hibernation(h, sw) + check_core_dumps(h) + check_ptrace(h) + check_data_dir(h, data_dir)
            + check_disk(h, data_dir) + check_client_records(h) + check_external_backups(h) + check_admins(h))


def main(argv=None):
    ap = argparse.ArgumentParser(description="UPMS host confidentiality check (read-only).")
    ap.add_argument("--data-dir", help="the UPMS data directory to check")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any warning is found")
    ap.add_argument("--root", default="/", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    fs = run(Host(a.root), a.data_dir)
    if a.json:
        print(json.dumps({"findings": fs}, indent=1))
    else:
        order = {WARN: 0, UNKNOWN: 1, INFO: 2, OK: 3}
        for f in sorted(fs, key=lambda f: order[f["level"]]):
            print("%-7s %-18s %s" % (f["level"], f["check"], f["summary"]))
            if f["detail"] and f["level"] in (WARN, UNKNOWN, INFO):
                print("        %s" % f["detail"])
            if f["action"] and f["level"] in (WARN, UNKNOWN):
                print("        What you can do: %s" % f["action"])
        n = sum(1 for f in fs if f["level"] == WARN)
        print("\n%d warning(s). UPMS changes none of these settings; they are yours to decide." % n)
    return 1 if a.strict and any(f["level"] == WARN for f in fs) else 0


if __name__ == "__main__":
    sys.exit(main())
