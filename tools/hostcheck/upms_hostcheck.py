#!/usr/bin/env python3
"""UPMS host confidentiality check (owner decision D-144; D4 §16.1).

Reports host settings that UPMS has no authority over but that can expose what
it protects: swap (including zram writeback) and hibernation images, crash-dump
capture, memory inspection, a data directory on a network, user-space or
cloud-synchronized file system, administrators, external backups, and plaintext
copies that external clients (agent runtimes) keep of what passes through them.

It only reads: it opens files read-only, starts no process and changes no host
setting. Each check runs under a time limit in its own thread; a check that
fails or does not finish becomes UNKNOWN instead of holding the report. The
exit status is 0, unless --strict is given and a warning or an unknown was
found; UPMS itself never uses the status to decide whether to start or serve.

Levels: WARN (can expose protected data), UNKNOWN (could not be established;
never assumed safe), INFO (worth knowing), OK (established safe).

Usage:
  python3 upms_hostcheck.py [--data-dir DIR] [--client-records PATH ...] [--json] [--strict]
"""
import argparse, json, os, platform, sys, threading, time

WARN, UNKNOWN, INFO, OK = "WARN", "UNKNOWN", "INFO", "OK"
CHECKS = ["swap", "hibernation", "crash-dumps", "memory-inspection", "data-directory",
          "disk-encryption", "external-clients", "external-backups", "administrators"]
NETWORK_FS = {"nfs", "nfs4", "cifs", "smb3", "smbfs", "9p", "afs", "ceph", "glusterfs", "davfs", "lustre", "gpfs", "ocfs2", "gfs2"}
LOCAL_FS = {"ext2", "ext3", "ext4", "xfs", "btrfs", "f2fs", "zfs", "bcachefs", "jfs", "reiserfs", "nilfs2"}
SYNC_DIR_NAMES = {"MEGA": "MEGA", "Dropbox": "Dropbox", "OneDrive": "OneDrive", "Nextcloud": "Nextcloud", "ownCloud": "ownCloud", "Google Drive": "Google Drive", "pCloudDrive": "pCloud", "Sync": "Sync.com"}
SYNC_MARKERS = {".megaignore": "MEGA", ".dropbox": "Dropbox", ".dropbox.cache": "Dropbox", ".stfolder": "Syncthing", ".sync": "Resilio Sync"}
CLIENT_RECORDS = [(".codex/sessions", "Codex"), (".codex/archived_sessions", "Codex"), (".omp/agent/sessions", "OMP"), (".claude/projects", "Claude Code")]
ABSENT, UNREADABLE = "absent", "unreadable"


class Host:
    """Read-only file access rooted at `root`, so tests can supply a fake /proc and /sys."""

    def __init__(self, root="/", home=None, system=None):
        self.root = root
        self.home = home if home is not None else os.path.expanduser("~")
        self.system = system or platform.system()

    def p(self, path):
        return os.path.join(self.root, path.lstrip("/"))

    def read(self, path):
        """The file's text, ABSENT if it does not exist, or UNREADABLE."""
        try:
            with open(self.p(path), "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except FileNotFoundError:
            return ABSENT
        except OSError:
            return UNREADABLE

    def entry(self, path, rooted=True):
        """'dir', 'file', ABSENT or UNREADABLE, distinguishing denial from absence."""
        full = self.p(path) if rooted else path
        try:
            st = os.stat(full)
        except FileNotFoundError:
            return ABSENT
        except NotADirectoryError:
            return ABSENT
        except OSError:
            return UNREADABLE
        return "dir" if os.path.isdir(full) else "file"

    def listdir(self, path):
        try:
            return os.listdir(self.p(path))
        except FileNotFoundError:
            return ABSENT
        except OSError:
            return UNREADABLE


def finding(check, level, summary, detail="", action=""):
    return {"check": check, "level": level, "summary": summary, "detail": detail, "action": action}


def text(v):
    return v if v not in (ABSENT, UNREADABLE) else None


# ---------------------------------------------------------------- block devices
ENCRYPTED, PLAIN = "encrypted", "unencrypted"


def encryption_of(h, key, seen=None):
    """ENCRYPTED if every path of storage under block device `key` ("major:minor")
    passes through dm-crypt; PLAIN if some path does not; UNKNOWN if that cannot be
    established. An encrypted sibling never covers another sibling."""
    seen = set() if seen is None else seen
    if key in seen:
        return UNKNOWN
    seen = seen | {key}
    base = "/sys/dev/block/%s" % key
    if h.entry(base) in (ABSENT, UNREADABLE):
        return UNKNOWN
    uuid = h.read(base + "/dm/uuid")
    if uuid == UNREADABLE:
        return UNKNOWN
    if text(uuid) and uuid.strip().startswith("CRYPT-"):
        return ENCRYPTED            # the whole device is a dm-crypt mapping
    slaves = h.listdir(base + "/slaves")
    if slaves == UNREADABLE:
        return UNKNOWN
    if slaves in (ABSENT, []):
        if text(uuid):              # a device-mapper device with no visible slaves
            return UNKNOWN
        return PLAIN                # a disk or partition: no encryption layer
    results = []
    for n in slaves:
        dev = text(h.read("/sys/class/block/%s/dev" % n))
        if not dev or ":" not in dev:
            results.append(UNKNOWN)
        else:
            results.append(encryption_of(h, dev.strip(), seen))
    if PLAIN in results:
        return PLAIN
    if UNKNOWN in results:
        return UNKNOWN
    return ENCRYPTED


def key_of_path(h, path):
    try:
        st = os.stat(h.p(path))
    except OSError:
        return None
    return "%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))


def key_of_device_name(h, devpath):
    name = os.path.basename(devpath)
    dev = text(h.read("/sys/class/block/%s/dev" % name))
    return dev.strip() if dev and ":" in dev else None


def resolve_resume(h, spec):
    """A resume= value (path, UUID=, PARTUUID=, LABEL= or major:minor) as a key, or None."""
    spec = spec.strip()
    if ":" in spec and all(x.isdigit() for x in spec.split(":")):
        return spec
    for prefix, d in (("UUID=", "by-uuid"), ("PARTUUID=", "by-partuuid"), ("LABEL=", "by-label")):
        if spec.startswith(prefix):
            link = h.p("/dev/disk/%s/%s" % (d, spec[len(prefix):]))
            try:
                target = os.path.realpath(link)
            except OSError:
                return None
            if not os.path.exists(link):
                return None
            return key_of_device_name(h, target)
    if spec.startswith("/dev/"):
        return key_of_device_name(h, os.path.realpath(h.p(spec)))
    return None


# ---------------------------------------------------------------- checks
def check_swap(h):
    txt = h.read("/proc/swaps")
    if txt in (ABSENT, UNREADABLE):
        return [finding("swap", UNKNOWN, "Swap configuration could not be read (/proc/swaps)", "", "Check your swap with swapon --show.")]
    rows = [l.split() for l in txt.splitlines()[1:] if l.strip()]
    if not rows:
        return [finding("swap", OK, "No swap is active")]
    out = []
    for r in rows:
        name, kind = r[0], r[1]
        if os.path.basename(name).startswith("zram"):
            back = h.read("/sys/block/%s/backing_dev" % os.path.basename(name))
            if back == ABSENT:
                out.append(finding("swap", UNKNOWN, "Swap %s is zram, but whether it writes pages to a backing device could not be established" % name, "", "Check /sys/block/%s/backing_dev." % os.path.basename(name)))
                continue
            if back == UNREADABLE:
                out.append(finding("swap", UNKNOWN, "Swap %s is zram, but its backing device could not be read" % name, "", "Check /sys/block/%s/backing_dev." % os.path.basename(name)))
                continue
            if back.strip() in ("none", ""):
                out.append(finding("swap", OK, "Swap %s is zram with no backing device, so pages stay in memory" % name))
                continue
            key = key_of_device_name(h, os.path.realpath(h.p(back.strip())))
            enc = encryption_of(h, key) if key else UNKNOWN
            label = "zram %s writing back to %s" % (name, back.strip())
        elif kind == "partition":
            key = key_of_device_name(h, name)
            enc = encryption_of(h, key) if key else UNKNOWN
            label = "%s (partition)" % name
        else:
            key = key_of_path(h, name)
            enc = encryption_of(h, key) if key else UNKNOWN
            label = "%s (%s)" % (name, kind)
        if enc == ENCRYPTED:
            out.append(finding("swap", OK, "Swap %s is entirely on encrypted storage" % label))
        elif enc == PLAIN:
            out.append(finding("swap", WARN, "Swap %s is not (entirely) encrypted" % label,
                               "Memory pages of any process, the agent runtime's copies of retrieved memory among them, can be written to it in plaintext and stay on disk after use.",
                               "Turn it off (for a swap file: sudo swapoff %s, then remove its line in /etc/fstab), or move it to encrypted storage." % name))
        else:
            out.append(finding("swap", UNKNOWN, "Could not establish whether swap %s is encrypted" % label, "", "Check that every device under it is a dm-crypt mapping, or turn it off."))
    return out


def check_hibernation(h):
    state = h.read("/sys/power/state")
    if state in (ABSENT, UNREADABLE):
        return [finding("hibernation", UNKNOWN, "Hibernation support could not be read (/sys/power/state)")]
    if "disk" not in state.split():
        return [finding("hibernation", OK, "This kernel does not offer hibernation to disk")]
    specs = []
    resume = h.read("/sys/power/resume")
    if resume == UNREADABLE:
        return [finding("hibernation", UNKNOWN, "Hibernation is offered, but its resume device could not be read (/sys/power/resume)")]
    if text(resume) and resume.strip() not in ("0:0", ""):
        specs.append(resume.strip())
    cmd = h.read("/proc/cmdline")
    if cmd == UNREADABLE:
        return [finding("hibernation", UNKNOWN, "Hibernation is offered, but the kernel command line could not be read")]
    for w in (text(cmd) or "").split():
        if w.startswith("resume="):
            specs.append(w[len("resume="):])
    if not specs:
        return [finding("hibernation", INFO, "Hibernation is offered, but no resume destination is configured in the kernel",
                        "User-space tools (for example systemd's hibernation support) can still choose a destination at hibernation time; this check does not see that.",
                        "If you never hibernate, disable it; otherwise make sure its destination is encrypted.")]
    results = []
    for s in specs:
        key = resolve_resume(h, s)
        results.append(encryption_of(h, key) if key else UNKNOWN)
    if PLAIN in results:
        return [finding("hibernation", WARN, "Hibernation writes all of memory to an unencrypted destination (%s)" % ", ".join(specs),
                        "UPMS's decrypted caches and keys still in memory are written to it.", "Use an encrypted resume destination, or disable hibernation.")]
    if UNKNOWN in results:
        return [finding("hibernation", UNKNOWN, "Hibernation is configured (%s), but whether its destination is encrypted could not be established" % ", ".join(specs), "", "Check the resume device, or disable hibernation.")]
    return [finding("hibernation", INFO, "Hibernation is configured onto encrypted storage (%s)" % ", ".join(specs))]


def check_core_dumps(h):
    out = []
    pattern = h.read("/proc/sys/kernel/core_pattern")
    if pattern in (ABSENT, UNREADABLE):
        out.append(finding("crash-dumps", UNKNOWN, "The crash-dump handler could not be read (kernel.core_pattern)"))
    else:
        pattern = pattern.strip()
        if pattern.startswith("|"):
            handler = os.path.basename(pattern[1:].split()[0]) if pattern[1:].split() else "a handler"
            where = {"apport": "/var/crash", "systemd-coredump": "/var/lib/systemd/coredump"}
            loc = next((v for k, v in where.items() if k in handler), "the handler's own store")
            out.append(finding("crash-dumps", INFO, "Crash dumps of user processes go to %s, stored in %s" % (handler, loc),
                               "UPMS's own processes are not dumped (D4 §9.6); other processes holding memory UPMS released, such as the agent runtime, can be.",
                               "Disable crash-dump storage for user processes if that matters to you."))
        else:
            out.append(finding("crash-dumps", INFO, "Crash dumps of user processes are written as files named %r" % pattern,
                               "UPMS's own processes are not dumped; other processes holding released memory can be.", ""))
    kexec = h.read("/sys/kernel/kexec_crash_loaded")
    if kexec == UNREADABLE:
        out.append(finding("crash-dumps", UNKNOWN, "Whether a kernel crash-dump kernel (kdump) is loaded could not be read"))
    elif kexec == ABSENT:
        out.append(finding("crash-dumps", UNKNOWN, "This kernel does not report whether kdump is loaded (/sys/kernel/kexec_crash_loaded is absent)"))
    elif kexec.strip() == "1":
        out.append(finding("crash-dumps", WARN, "A kernel crash-dump kernel (kdump) is loaded",
                           "A kernel crash writes all of memory, UPMS's caches and keys included, to the dump target.",
                           "Disable kdump, or send its dumps to an encrypted target."))
    else:
        out.append(finding("crash-dumps", OK, "No kernel crash-dump kernel is loaded"))
    return out


def check_ptrace(h):
    v = h.read("/proc/sys/kernel/yama/ptrace_scope")
    if v in (ABSENT, UNREADABLE):
        return [finding("memory-inspection", UNKNOWN, "The Yama ptrace setting could not be read",
                        "Without Yama, processes of your user can attach to your other dumpable processes.", "Check kernel.yama.ptrace_scope.")]
    v = v.strip()
    if v == "0":
        return [finding("memory-inspection", WARN, "Any process of your user can attach to your other dumpable processes (kernel.yama.ptrace_scope = 0)",
                        "UPMS's own processes are non-dumpable and so not open to this (D4 §9.6), but the agent runtime holding what UPMS released usually is. Administrators can inspect any process regardless.",
                        "Set kernel.yama.ptrace_scope to 1 or higher (sudo sysctl kernel.yama.ptrace_scope=1, and in /etc/sysctl.d).")]
    return [finding("memory-inspection", OK, "Attaching to other processes is restricted (kernel.yama.ptrace_scope = %s); administrators can still inspect any process" % v)]


def decode_mountinfo(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 3 < len(s) and s[i + 1:i + 4].isdigit():
            out.append(chr(int(s[i + 1:i + 4], 8))); i += 4
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def mount_of(h, path):
    txt = h.read("/proc/self/mountinfo")
    if txt in (ABSENT, UNREADABLE):
        return None
    real = os.path.realpath(path)
    best = None
    for l in txt.splitlines():
        if " - " not in l:
            continue
        left, right = l.split(" - ", 1)
        parts = left.split()
        if len(parts) < 5 or not right.split():
            continue
        mnt = decode_mountinfo(parts[4])
        fstype = right.split()[0]
        if mnt == "/" or real == mnt or real.startswith(mnt.rstrip("/") + "/"):
            if best is None or len(mnt) > len(best[0]):
                best = (mnt, fstype)
    return best


def check_data_dir(h, data_dir):
    if not data_dir:
        return [finding("data-directory", UNKNOWN, "No data directory was given (--data-dir); its file system was not checked")]
    out = []
    m = mount_of(h, data_dir)
    if m is None:
        out.append(finding("data-directory", UNKNOWN, "The file system of %s could not be established" % data_dir))
    else:
        mnt, fstype = m
        base = fstype.split(".")[0]
        if fstype in NETWORK_FS:
            out.append(finding("data-directory", WARN, "%s is on a network file system (%s at %s)" % (data_dir, fstype, mnt),
                               "UPMS stores only ciphertext and keyed hashes there, but sizes, timing and access patterns reach another machine, and durability depends on it.", "Keep the UPMS data directory on a local file system."))
        elif base in ("fuse", "fuseblk"):
            out.append(finding("data-directory", WARN, "%s is on a user-space file system (%s at %s)" % (data_dir, fstype, mnt),
                               "Its storage location, caching and durability are decided by that file system's program, which UPMS cannot inspect.", "Keep the UPMS data directory on a local kernel file system."))
        elif fstype in LOCAL_FS:
            out.append(finding("data-directory", OK, "%s is on a local %s file system (%s)" % (data_dir, fstype, mnt)))
        else:
            out.append(finding("data-directory", UNKNOWN, "%s is on a %s file system (%s), which this check does not recognize as local" % (data_dir, fstype, mnt)))
    hits = set()
    cur = os.path.realpath(data_dir)
    while True:
        if os.path.basename(cur) in SYNC_DIR_NAMES:
            hits.add(SYNC_DIR_NAMES[os.path.basename(cur)])
        for mk, svc in SYNC_MARKERS.items():
            if h.entry(os.path.join(cur, mk), rooted=False) in ("dir", "file"):
                hits.add(svc)
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    if hits:
        out.append(finding("data-directory", WARN, "%s is inside a cloud-synchronized folder (%s)" % (data_dir, ", ".join(sorted(hits))),
                           "Copies of UPMS's ciphertext, keyed index and their metadata go to the sync service and survive UPMS's deletion there.", "Move the UPMS data directory outside synchronized folders, or exclude it."))
    else:
        out.append(finding("data-directory", INFO, "No cloud-synchronization folder was recognized around %s" % data_dir,
                           "This looks only for common folder names and marker files; a sync tool configured another way is not excluded.", ""))
    return out


def check_disk(h, data_dir):
    if not data_dir:
        return [finding("disk-encryption", UNKNOWN, "No data directory was given; its disk was not checked")]
    key = key_of_path(h, data_dir)
    enc = encryption_of(h, key) if key else UNKNOWN
    if enc == ENCRYPTED:
        return [finding("disk-encryption", INFO, "The data directory's disk is encrypted (an extra layer; not required, D-143)")]
    if enc == PLAIN:
        return [finding("disk-encryption", INFO, "The data directory's disk is not encrypted",
                        "Not required: UPMS encrypts what it stores itself (D-143). Swap, hibernation and other programs' files on this disk are not covered by that.", "")]
    return [finding("disk-encryption", UNKNOWN, "Whether the data directory's disk is encrypted could not be established", "Not required (D-143); reported for information.", "")]


def check_client_records(h, extra):
    out = []
    paths = [(os.path.join(h.home, rel), name) for rel, name in CLIENT_RECORDS] + [(p, "the bound runtime") for p in extra]
    for path, name in paths:
        st = h.entry(path, rooted=False)
        if st in ("dir", "file"):
            out.append(finding("external-clients", WARN, "%s keeps session records in %s" % (name, path),
                               "These records keep, unencrypted, whatever passes through that client, including anything UPMS releases to it; UPMS cannot encrypt, correct or delete them, and a deletion in UPMS does not reach them (core §14.1).",
                               "Limit their retention in %s's own settings, or keep them on encrypted storage." % name))
        elif st == UNREADABLE:
            out.append(finding("external-clients", UNKNOWN, "Whether %s keeps session records in %s could not be established" % (name, path)))
    if not out:
        out.append(finding("external-clients", INFO, "No session records of the known agent runtimes were found",
                           "This looks only in the known locations and those given with --client-records.", ""))
    return out


def check_external_backups(h):
    hits = []
    for path, name, rooted in (("/etc/timeshift/timeshift.json", "Timeshift", True), (os.path.join(h.home, ".local/share/deja-dup"), "Déjà Dup", False), (os.path.join(h.home, ".config/restic"), "restic", False)):
        if h.entry(path, rooted=rooted) in ("dir", "file"):
            hits.append(name)
    if hits:
        return [finding("external-backups", INFO, "Backup tools configured: %s" % ", ".join(hits),
                        "If they include the UPMS data directory, they keep copies of its ciphertext that UPMS's deletion does not reach.", "Exclude the UPMS data directory from them.")]
    return [finding("external-backups", INFO, "No known backup tool's configuration was found",
                    "This looks for Timeshift, Déjà Dup and restic only; other backups are not excluded.", "")]


def check_admins(h):
    import grp, pwd  # Unix only; imported here so other systems still get a report
    me = pwd.getpwuid(os.getuid()).pw_name
    admins = set()
    gids = {}
    for g in ("sudo", "wheel", "admin"):
        try:
            gr = grp.getgrnam(g)
            admins.update(gr.gr_mem); gids[gr.gr_gid] = g
        except KeyError:
            pass
    for pw in pwd.getpwall():
        if pw.pw_gid in gids:
            admins.add(pw.pw_name)
    others = sorted(a for a in admins if a != me)
    return [finding("administrators", INFO, ("Other accounts in the sudo, wheel or admin group: %s" % ", ".join(others)) if others else "No other account is in the sudo, wheel or admin group",
                    "root and any administrator can read any process's memory and UPMS's cached keys. This looks only at those groups; sudoers rules and other privileges are not examined.", "")]


def run(h, data_dir=None, extra_clients=(), timeout=5.0):
    if h.system != "Linux":
        return [finding(c, UNKNOWN, "Not checked: host checks are implemented for Linux only (this is %s)" % h.system) for c in CHECKS]
    jobs = [("swap", lambda: check_swap(h)), ("hibernation", lambda: check_hibernation(h)), ("crash-dumps", lambda: check_core_dumps(h)),
            ("memory-inspection", lambda: check_ptrace(h)), ("data-directory", lambda: check_data_dir(h, data_dir)),
            ("disk-encryption", lambda: check_disk(h, data_dir)), ("external-clients", lambda: check_client_records(h, extra_clients)),
            ("external-backups", lambda: check_external_backups(h)), ("administrators", lambda: check_admins(h))]
    results = {}
    def work(name, fn):
        try:
            results[name] = fn()
        except Exception as ex:  # one failing check never hides the others
            results[name] = [finding(name, UNKNOWN, "The %s check failed (%s)" % (name, type(ex).__name__))]
    threads = []
    for name, fn in jobs:
        t = threading.Thread(target=work, args=(name, fn), daemon=True)
        t.start(); threads.append((name, t))
    out = []
    deadline = time.monotonic() + timeout  # the checks run together: the whole check ends by one deadline
    for name, t in threads:
        t.join(max(0.0, deadline - time.monotonic()))
        if name in results:
            out += results[name]
        else:
            out.append(finding(name, UNKNOWN, "The %s check did not finish within %g s" % (name, timeout), "A file system it reads may be stalled.", ""))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="UPMS host confidentiality check (read-only).")
    ap.add_argument("--data-dir", help="the UPMS data directory to check")
    ap.add_argument("--client-records", action="append", default=[], help="another agent runtime's session-record path (repeatable)")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any warning or unknown is found (for the owner's own scripts)")
    ap.add_argument("--timeout", type=float, default=5.0, help="seconds the checks, run together, may take")
    ap.add_argument("--root", default="/", help=argparse.SUPPRESS)
    ap.add_argument("--system", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    fs = run(Host(a.root, system=a.system), a.data_dir, a.client_records, a.timeout)
    if a.json:
        print(json.dumps({"findings": fs}, indent=1))
    else:
        order = {WARN: 0, UNKNOWN: 1, INFO: 2, OK: 3}
        for f in sorted(fs, key=lambda f: order[f["level"]]):
            print("%-7s %-18s %s" % (f["level"], f["check"], f["summary"]))
            if f["detail"] and f["level"] != OK:
                print("        %s" % f["detail"])
            if f["action"] and f["level"] in (WARN, UNKNOWN):
                print("        What you can do: %s" % f["action"])
        nw = sum(1 for f in fs if f["level"] == WARN); nu = sum(1 for f in fs if f["level"] == UNKNOWN)
        print("\n%d warning(s), %d unknown. UPMS changes none of these settings; they are yours to decide." % (nw, nu))
    return 1 if a.strict and any(f["level"] in (WARN, UNKNOWN) for f in fs) else 0


if __name__ == "__main__":
    sys.exit(main())
