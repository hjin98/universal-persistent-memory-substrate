#!/usr/bin/env python3
"""UPMS host confidentiality check (owner decision D-144; D4 §16.1).

Reports host settings that UPMS has no authority over but that can expose what
it protects: swap (including zram writeback) and hibernation images, crash-dump
capture, memory inspection, a data directory on a network, user-space or
cloud-synchronized file system, administrators, external backups, and plaintext
copies that external clients (agent runtimes) keep of what passes through them.

It only reads: it opens files read-only, writes only its report, writes no
bytecode cache, starts no process other than its own check process and changes
no host setting. The checks run in that check process, supervised from outside
it under one deadline counted from before they start: each well-formed result
is kept as it arrives, results received after the deadline, repeated or not well
formed are rejected, and a check without a result is UNKNOWN. The deadline bounds
the report; ending and reaping the check process happen outside it. The exit status is 0,
unless --strict is given and a warning or an unknown was found; UPMS itself
never uses the status to decide whether to start or serve.

Levels: WARN (can expose protected data), UNKNOWN (could not be established;
never assumed safe), INFO (worth knowing), OK (established safe).

Usage:
  python3 -B upms_hostcheck.py [--data-dir DIR] [--client-records PATH ...] [--json] [--strict]
"""
import sys
sys.dont_write_bytecode = True  # first: no bytecode cache is written for the modules imported below
import argparse, hashlib, json, os, re, select, signal, stat, threading, time

WARN, UNKNOWN, INFO, OK = "WARN", "UNKNOWN", "INFO", "OK"
SUPERVISOR = "host-check"  # notes about the check run itself, not about a host setting
CHECKS = ["swap", "hibernation", "crash-dumps", "memory-inspection", "data-directory",
          "disk-encryption", "external-clients", "external-backups", "administrators"]
NETWORK_FS = {"nfs", "nfs4", "cifs", "smb3", "smbfs", "9p", "afs", "ceph", "glusterfs", "davfs", "lustre", "gpfs", "ocfs2", "gfs2"}
LOCAL_FS = {"ext2", "ext3", "ext4", "xfs", "btrfs", "f2fs", "zfs", "bcachefs", "jfs", "reiserfs", "nilfs2"}
SYNC_DIR_NAMES = {"MEGA": "MEGA", "Dropbox": "Dropbox", "OneDrive": "OneDrive", "Nextcloud": "Nextcloud", "ownCloud": "ownCloud", "Google Drive": "Google Drive", "pCloudDrive": "pCloud", "Sync": "Sync.com"}
SYNC_MARKERS = {".megaignore": "MEGA", ".dropbox": "Dropbox", ".dropbox.cache": "Dropbox", ".stfolder": "Syncthing", ".sync": "Resilio Sync"}
CLIENT_RECORDS = [(".codex/sessions", "Codex"), (".codex/archived_sessions", "Codex"), (".omp/agent/sessions", "OMP"), (".claude/projects", "Claude Code"),
                  (".gemini/antigravity-cli/brain", "Antigravity")]
CLIENT_HOMES = [("CODEX_HOME", ("sessions", "archived_sessions"), "Codex"), ("CLAUDE_CONFIG_DIR", ("projects",), "Claude Code")]  # relocated record roots
NETWORK_BLOCK = ("nbd", "rbd", "drbd")  # kernel names of network block devices
ABSENT, UNREADABLE = "absent", "unreadable"


class Host:
    """Read-only file access rooted at `root`, so tests can supply a fake /proc and /sys."""

    def __init__(self, root="/", home=None, system=None, devnodes=None, env=None, top="/"):
        self.root = root
        self.top = top  # the ancestor search for sync folders stops here (tests: their temporary root)
        self.env = env if env is not None else dict(os.environ)
        home = home if home is not None else self.env.get("HOME")
        self.home = home if home and os.path.isabs(home) else None
        self.system = system or ("Linux" if sys.platform == "linux" else sys.platform)
        self.devnodes = devnodes  # tests only: {path under root: "major:minor"} in place of real device nodes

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

    def devnum(self, path, rooted=True):
        """The device number ("major:minor") of block-device node `path`, None if it is
        not a block device, ABSENT or UNREADABLE. Identity comes from the node, never its name."""
        full = self.p(path) if rooted else path
        if self.devnodes is not None:
            rel = "/" + os.path.relpath(os.path.realpath(full), os.path.realpath(self.root)).lstrip("./")
            return self.devnodes.get(rel, ABSENT)
        try:
            st = os.stat(full)
        except FileNotFoundError:
            return ABSENT
        except OSError:
            return UNREADABLE
        return "%d:%d" % (os.major(st.st_rdev), os.minor(st.st_rdev)) if stat.S_ISBLK(st.st_mode) else None

    def listdir(self, path):
        try:
            return os.listdir(self.p(path))
        except FileNotFoundError:
            return ABSENT
        except OSError:
            return UNREADABLE


def finding(check, level, summary, detail="", action=""):
    if level in (WARN, UNKNOWN) and not action:
        raise ValueError("every warning and unknown states what the owner can do")
    return {"check": check, "level": level, "summary": summary, "detail": detail, "action": action}


def text(v):
    return v if v not in (ABSENT, UNREADABLE) else None


def is_decimal(s):
    return isinstance(s, str) and re.fullmatch(r"[0-9]+", s) is not None


def is_devkey(v):
    parts = v.split(":") if isinstance(v, str) else []
    return len(parts) == 2 and all(is_decimal(x) for x in parts)


def normalize_devkey(v):
    """A validated device number in decimal major:minor form, or None."""
    return "%d:%d" % tuple(int(x) for x in v.split(":")) if is_devkey(v) else None


# ---------------------------------------------------------------- block devices
ENCRYPTED, PLAIN = "encrypted", "unencrypted"
# cryptsetup device-mapper UUIDs are CRYPT-<type>-...: these types are dm-crypt (encryption);
# these others (dm-integrity, dm-verity, LUKS2 integrity subdevices) encrypt nothing
CRYPT_ENCRYPTING = {"LUKS1", "LUKS2", "PLAIN", "TCRYPT", "BITLK", "FVAULT2"}
CRYPT_NOT_ENCRYPTING = {"INTEGRITY", "VERITY", "SUBDEV"}
NULL_CIPHER_LIMIT = ("The cipher of a dm-crypt mapping cannot be read without administrator rights, "
                     "so a mapping deliberately set to the null cipher (cipher_null, no encryption) "
                     "is not detected; check with sudo dmsetup table.")


def encryption_of(h, key, seen=None):
    """ENCRYPTED if every path of storage under block device `key` ("major:minor")
    passes through dm-crypt; PLAIN if some path does not; UNKNOWN if that cannot be
    established. An encrypted sibling never covers another sibling."""
    key = normalize_devkey(key)
    if key is None:
        return UNKNOWN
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
    is_dm = uuid != ABSENT          # a dm/uuid file exists only for device-mapper devices, even when empty
    if is_dm and uuid.strip().startswith("CRYPT-"):
        kind = uuid.strip().split("-")[1] if uuid.strip().count("-") >= 2 else ""
        if kind in CRYPT_ENCRYPTING:
            return ENCRYPTED        # a dm-crypt mapping: the whole device is encrypted
        if kind not in CRYPT_NOT_ENCRYPTING:
            return UNKNOWN          # a cryptsetup type this check does not know
        # integrity, verity and LUKS2 subdevices encrypt nothing: judged by their storage below
    slaves = h.listdir(base + "/slaves")
    if slaves == UNREADABLE:
        return UNKNOWN
    if slaves in (ABSENT, []):
        if is_dm:                   # a device-mapper device with no visible slaves
            return UNKNOWN
        return PLAIN                # a disk or partition: no encryption layer
    results = []
    for n in slaves:
        dev = text(h.read("/sys/class/block/%s/dev" % n))
        dev = dev.strip() if dev is not None else None
        if not is_devkey(dev):
            results.append(UNKNOWN)
        else:
            results.append(encryption_of(h, dev, seen))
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


# local disks: a kernel name and, in its sysfs path, the local interface it hangs from
LOCAL_TRANSPORTS = [(("sd", "hd"), ("/ata", "/usb", "/virtio")),  # SATA/PATA (libata), USB storage, virtio-scsi
                    (("vd",), ("/virtio",)),                       # virtio-blk
                    (("xvd",), ("/vbd-", "/xen")),                 # Xen virtual disks
                    (("mmcblk",), ("/mmc",))]                      # MMC and SD cards


def unroot(h, real):
    """A real path inside the fake or actual root, as a path under that root."""
    return "/" + os.path.relpath(real, os.path.realpath(h.root)).lstrip("./")


def network_block(h, key, seen=None):
    """'network' if any storage under block device `key` is a network block device; 'local'
    only if every visible storage path under it ends at a disk presented through a
    recognized local interface; otherwise UNKNOWN. Physical backing is not examined.
    Partitions are followed to their disk, NVMe namespaces to their controller's
    transport, loop devices to the storage of their backing file, mapped devices to their
    slaves. A name or path with no recognized local form is never assumed local."""
    key = normalize_devkey(key)
    seen = set() if seen is None else seen
    if key is None or key in seen:
        return UNKNOWN
    seen = seen | {key}
    base = "/sys/dev/block/%s" % key
    if h.entry(base) in (ABSENT, UNREADABLE):
        return UNKNOWN
    name = devname_of(h, key)
    if name is None:
        return UNKNOWN
    if name.startswith(NETWORK_BLOCK):
        return "network"
    real = os.path.realpath(h.p(base))
    relative = unroot(h, real)
    if any(m in relative for m in ("/session", "iscsi", "nvme-fabrics", "/rport-")):  # iSCSI, NVMe-oF, Fibre Channel
        return "network"
    part = h.entry(base + "/partition")
    if part == UNREADABLE:
        return UNKNOWN
    if part == "file":   # a partition: judged by the disk that holds it
        parent = text(h.read(unroot(h, os.path.dirname(real)) + "/dev"))
        return network_block(h, parent.strip(), seen) if parent and is_devkey(parent.strip()) else UNKNOWN
    if name.startswith("loop"):
        back = h.read(base + "/loop/backing_file")
        if back in (ABSENT, UNREADABLE) or not back.strip().startswith("/") or back.strip().endswith("(deleted)"):
            return UNKNOWN
        m = mount_of(h, back.strip())
        if isinstance(m, str):
            return UNKNOWN
        if m[1] in NETWORK_FS or m[1].split(".")[0] in ("fuse", "fuseblk"):
            return "network"
        return network_block(h, m[2], seen) if m[1] in LOCAL_FS else UNKNOWN
    slaves = h.listdir(base + "/slaves")
    if slaves == UNREADABLE:
        return UNKNOWN
    if slaves not in (ABSENT, []):   # a mapped or composite device: every slave counts
        results = []
        for n in slaves:
            dev = text(h.read("/sys/class/block/%s/dev" % n))
            results.append(network_block(h, dev.strip(), seen) if dev and is_devkey(dev.strip()) else UNKNOWN)
        if "network" in results:
            return "network"
        return "local" if all(r == "local" for r in results) else UNKNOWN
    if name.startswith("nvme"):
        transport = h.read(base + "/device/transport")
        if transport in (ABSENT, UNREADABLE) or not text(transport):
            return UNKNOWN
        t = transport.strip()
        return "network" if t in ("tcp", "rdma", "fc") else "local" if t == "pcie" else UNKNOWN
    for prefixes, markers in LOCAL_TRANSPORTS:
        if name.startswith(prefixes):
            # the disk's own interface must be shown by its sysfs path: a SCSI name alone
            # can be a remote disk (SRP, or any transport this check does not recognize)
            return "local" if any(m in relative for m in markers) else UNKNOWN
    return UNKNOWN


def key_of_node(h, devpath, rooted=True):
    """The device number of a block-device node, or None when it cannot be established."""
    return normalize_devkey(h.devnum(devpath, rooted))


def devname_of(h, key):
    """The kernel's name for device `key` (from its uevent), or None."""
    key = normalize_devkey(key)
    if key is None:
        return None
    ev = text(h.read("/sys/dev/block/%s/uevent" % key))
    for l in (ev or "").splitlines():
        if l.startswith("DEVNAME="):
            return l[len("DEVNAME="):].strip() or None
    return None


def resolve_resume(h, spec):
    """A resume= value (path, UUID=, PARTUUID=, LABEL= or major:minor) as a key, or None."""
    spec = spec.strip()
    if is_devkey(spec):
        return normalize_devkey(spec)
    for prefix, d in (("UUID=", "by-uuid"), ("PARTUUID=", "by-partuuid"), ("LABEL=", "by-label")):
        if spec.startswith(prefix):
            return key_of_node(h, "/dev/disk/%s/%s" % (d, spec[len(prefix):]))
    if spec.startswith("/dev/"):
        return key_of_node(h, spec)
    return None


# ---------------------------------------------------------------- checks
def check_swap(h):
    act = "Check your swap with swapon --show, and turn off any you cannot confirm is encrypted."
    txt = h.read("/proc/swaps")
    if txt in (ABSENT, UNREADABLE):
        return [finding("swap", UNKNOWN, "Swap configuration could not be read (/proc/swaps)", "", act)]
    lines = txt.splitlines()
    if not lines or lines[0].split() != ["Filename", "Type", "Size", "Used", "Priority"]:
        return [finding("swap", UNKNOWN, "Swap configuration (/proc/swaps) is not in the expected form", "", act)]
    rows = [l.split() for l in lines[1:] if l.strip()]
    if not rows:
        return [finding("swap", OK, "No swap is active")]
    bad = [r for r in rows if len(r) != 5 or not is_decimal(r[2]) or not is_decimal(r[3]) or not re.fullmatch(r"-?[0-9]+", r[4])]
    if bad:   # the table is accepted only whole: no row of it is judged
        return [finding("swap", UNKNOWN, "Swap configuration (/proc/swaps) has entries not in the expected form (%s), so none of it is judged" % "; ".join(" ".join(r) for r in bad), "", act)]
    out = []
    for r in rows:
        name, kind = r[0].replace("\\040", " "), r[1]
        if kind == "file":
            key = key_of_path(h, name)           # the file system holding the file
            label = "%s (file)" % name
        elif kind == "partition":
            key = key_of_node(h, name)            # the device number of the node, not its name
            label = "%s (partition)" % name
            if key and devname_of(h, key) is None:
                out.append(finding("swap", UNKNOWN, "Swap %s: the kernel's name for its device %s could not be established" % (name, key), "", act)); continue
            if key and devname_of(h, key).startswith("zram"):
                back = h.read("/sys/dev/block/%s/backing_dev" % key)
                bact = "Check /sys/block/%s/backing_dev, or turn this swap off." % devname_of(h, key)
                if back in (ABSENT, UNREADABLE) or not back.strip():
                    out.append(finding("swap", UNKNOWN, "Swap %s is zram, but whether it writes pages to a backing device could not be established" % name, "", bact)); continue
                if back.strip() == "none":
                    out.append(finding("swap", OK, "Swap %s is zram with no backing device, so pages stay in memory" % name)); continue
                if not back.strip().startswith("/"):
                    out.append(finding("swap", UNKNOWN, "Swap %s is zram with a backing device in an unexpected form (%s)" % (name, back.strip()), "", bact)); continue
                key = key_of_node(h, back.strip())
                label = "zram %s writing back to %s" % (name, back.strip())
        else:
            out.append(finding("swap", UNKNOWN, "Swap %s has a type this check does not know (%s)" % (name, kind), "", act)); continue
        enc = encryption_of(h, key) if key else UNKNOWN
        if enc == ENCRYPTED:
            out.append(finding("swap", OK, "Swap %s is entirely on encrypted storage" % label, NULL_CIPHER_LIMIT))
        elif enc == PLAIN:
            out.append(finding("swap", WARN, "Swap %s is not (entirely) encrypted" % label,
                               "Memory pages of any process, the agent runtime's copies of retrieved memory among them, can be written to it in plaintext and stay on disk after use.",
                               "Turn it off (for a swap file: sudo swapoff %s, then remove its line in /etc/fstab), or move it to encrypted storage." % name))
        else:
            out.append(finding("swap", UNKNOWN, "Could not establish whether swap %s is encrypted" % label, "", "Check that every device under it is a dm-crypt mapping, or turn it off."))
    return out


def check_hibernation(h):
    state = h.read("/sys/power/state")
    hact = "Check where hibernation writes its image, or disable hibernation."
    if state in (ABSENT, UNREADABLE):
        return [finding("hibernation", UNKNOWN, "Hibernation support could not be read (/sys/power/state)", "", hact)]
    if not state.split() or not set(state.split()) <= {"freeze", "standby", "mem", "disk"}:
        return [finding("hibernation", UNKNOWN, "Hibernation support (/sys/power/state) is not in the expected form", "", hact)]
    if "disk" not in state.split():
        return [finding("hibernation", OK, "This kernel does not offer hibernation to disk")]
    specs = []
    resume = h.read("/sys/power/resume")
    resume = normalize_devkey(resume.strip())
    if resume is None:
        return [finding("hibernation", UNKNOWN, "Hibernation is offered, but its resume device (/sys/power/resume) could not be read or is not in the expected form", "", hact)]
    if resume != "0:0":
        specs.append(resume)
    cmd = h.read("/proc/cmdline")
    if cmd in (ABSENT, UNREADABLE):
        return [finding("hibernation", UNKNOWN, "Hibernation is offered, but the kernel command line could not be read", "", hact)]
    for w in (text(cmd) or "").split():
        if w.startswith("resume="):
            specs.append(w[len("resume="):])
    if not specs:
        swap_findings = check_swap(h)
        swap = [f["level"] for f in swap_findings]
        if WARN in swap:
            return [finding("hibernation", WARN, "Hibernation is offered with no resume destination set in the kernel, and an unencrypted swap area is active",
                            "User-space tools such as systemd choose a destination at hibernation time, normally an active swap area; the whole of memory, UPMS's caches and keys included, can then be written to unencrypted swap (D-145).",
                            "Disable hibernation (for example systemctl mask hibernate.target hybrid-sleep.target), or turn off or encrypt the unencrypted swap.")]
        if UNKNOWN in swap:
            return [finding("hibernation", UNKNOWN, "Hibernation is offered with no resume destination set in the kernel, and whether the active swap is encrypted could not be established",
                            "", "Check your swap with swapon --show, or disable hibernation.")]
        return [finding("hibernation", INFO, "Hibernation is offered, but no resume destination is configured in the kernel, and no unencrypted swap is active",
                        "User-space tools (for example systemd's hibernation support) choose a destination at hibernation time; this check found none unencrypted among the active swap areas." + (" " + NULL_CIPHER_LIMIT if any(NULL_CIPHER_LIMIT in f["detail"] for f in swap_findings) else ""),
                        "If you never hibernate, disable it.")]
    results = []
    for s in specs:
        key = resolve_resume(h, s)
        results.append(encryption_of(h, key) if key else UNKNOWN)
    if PLAIN in results:
        return [finding("hibernation", WARN, "Hibernation writes all of memory to an unencrypted destination (%s)" % ", ".join(specs),
                        "UPMS's decrypted caches and keys still in memory are written to it.", "Use an encrypted resume destination, or disable hibernation.")]
    if UNKNOWN in results:
        return [finding("hibernation", UNKNOWN, "Hibernation is configured (%s), but whether its destination is encrypted could not be established" % ", ".join(specs), "", "Check the resume device, or disable hibernation.")]
    return [finding("hibernation", INFO, "Hibernation is configured onto encrypted storage (%s)" % ", ".join(specs), NULL_CIPHER_LIMIT)]


def check_core_dumps(h):
    out = []
    pattern = h.read("/proc/sys/kernel/core_pattern")
    if pattern in (ABSENT, UNREADABLE):
        out.append(finding("crash-dumps", UNKNOWN, "The crash-dump handler could not be read (kernel.core_pattern)", "", "Check kernel.core_pattern with sysctl."))
    else:
        pattern = pattern.rstrip("\n")
        if not pattern:
            out.append(finding("crash-dumps", UNKNOWN, "The crash-dump handler (kernel.core_pattern) is empty, which this check does not interpret", "", "Check kernel.core_pattern with sysctl."))
        elif pattern.startswith("|"):
            words = pattern[1:].split()
            handler = words[0] if words else "a handler"
            where = {"/usr/lib/systemd/systemd-coredump": "/var/lib/systemd/coredump",
                     "/lib/systemd/systemd-coredump": "/var/lib/systemd/coredump"}
            loc = "/var/crash" if os.path.basename(handler) == "apport" else where.get(handler, "the handler's own store")
            kept = dumps_kept(h, handler)
            pending = ""
            if os.path.basename(handler) == "apport":
                t = h.read("/etc/default/apport")
                vals = [l.split("=", 1)[1].strip().strip('"') for l in (text(t) or "").splitlines() if l.strip().startswith("enabled=")]
                if vals and vals[-1] == "0":
                    pending = " /etc/default/apport says enabled=0, but the change is not applied: the kernel still hands crashes to apport."
            if kept == "no":
                out.append(finding("crash-dumps", INFO, "Crash dumps of user processes go to %s, which is configured not to keep them" % handler,
                                   "UPMS's own processes are not dumped (D4 §9.6).", ""))
            elif kept in (UNKNOWN, UNREADABLE):
                summary = ("Crash dumps of user processes go to systemd-coredump, but a configuration source could not be read" if kept == UNREADABLE else
                           "Crash dumps of user processes go to systemd-coredump, and its configuration files appear to turn off keeping them")
                detail = ("A systemd-coredump configuration source could not be read. " if kept == UNREADABLE else "")
                out.append(finding("crash-dumps", UNKNOWN, summary,
                                   detail + "Storage=none with ProcessSizeMax=0 keeps nothing (D-146), but this check does not reconstruct systemd's effective configuration (D-147), so it cannot confirm those settings apply.",
                                   "Confirm with systemd-analyze cat-config systemd/coredump.conf that the effective [Coredump] section sets both Storage=none and ProcessSizeMax=0."))
            else:
                if handler in where:
                    pending += " A disabling configuration in a form this check does not recognize can make this warning a false alarm (D-147); confirm with systemd-analyze cat-config systemd/coredump.conf that the effective [Coredump] section sets both Storage=none and ProcessSizeMax=0."
                out.append(finding("crash-dumps", WARN, "Crash dumps of user processes are kept by %s in %s" % (handler, loc),
                                   "UPMS's own processes are not dumped (D4 §9.6), but a crash of another process holding memory UPMS released, such as the agent runtime, writes that memory to disk in plaintext (D-145)." + pending,
                                   "Turn off storage of user crash dumps and apply the change (for apport: enabled=0 in /etc/default/apport, then sudo systemctl stop apport so kernel.core_pattern no longer names it, and check it with sysctl kernel.core_pattern; for systemd-coredump: both Storage=none and ProcessSizeMax=0 in the [Coredump] section of coredump.conf, since Storage=none alone still writes each dump to disk while it is processed, D-146), or keep them on encrypted storage." +
                                   (" Confirm with systemd-analyze cat-config systemd/coredump.conf that the effective [Coredump] section sets both settings." if handler in where else "")))
        else:
            out.append(finding("crash-dumps", WARN, "Crash dumps of user processes are written as files named %r" % pattern,
                               "A crash of another process holding memory UPMS released, such as the agent runtime, writes that memory to a core file in plaintext wherever the process permits core files (D-145). UPMS's own processes are not dumped.",
                               "Set the core-file size limit to 0 for your sessions (ulimit -c 0, or LimitCORE=0), or point kernel.core_pattern to a handler that keeps nothing."))
    kexec = h.read("/sys/kernel/kexec_crash_loaded")
    kact = "Check whether kdump is enabled (for example kdump-config show), and disable it if you do not need it."
    if kexec == UNREADABLE:
        out.append(finding("crash-dumps", UNKNOWN, "Whether a kernel crash-dump kernel (kdump) is loaded could not be read", "", kact))
    elif kexec == ABSENT:
        out.append(finding("crash-dumps", UNKNOWN, "This kernel does not report whether kdump is loaded (/sys/kernel/kexec_crash_loaded is absent)", "", kact))
    elif kexec.strip() not in ("0", "1"):
        out.append(finding("crash-dumps", UNKNOWN, "Whether kdump is loaded is reported in an unexpected form (%r)" % kexec.strip(), "", kact))
    elif kexec.strip() == "1":
        out.append(finding("crash-dumps", WARN, "A kernel crash-dump kernel (kdump) is loaded",
                           "A kernel crash writes all of memory, UPMS's caches and keys included, to the dump target.",
                           "Disable kdump, or send its dumps to an encrypted target."))
    else:
        out.append(finding("crash-dumps", OK, "No kernel crash-dump kernel is loaded"))
    return out


def dumps_kept(h, handler):
    """'yes', 'no', UNKNOWN or UNREADABLE; never infer systemd-coredump keeps nothing.
    Scan all sources without interpreting syntax, sections, comments or precedence:
    join backslash-newline continuations, then look case-insensitively for a line
    containing storage and none, and one containing processsizemax and 0.
    Unreadable sources or apparent disabling settings cannot establish safety (D-147).
    """
    if handler in ("/bin/false", "/usr/bin/false", "/bin/true", "/usr/bin/true"):
        return "no"
    if os.path.basename(handler) == "apport":
        # the kernel still hands crashes to apport, which collects them whatever /etc/default/apport
        # now says: enabled=0 takes effect only when the apport service is stopped and resets the pattern
        return "yes"
    if handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump"):
        texts = coredump_texts(h)
        if texts is None:
            return UNREADABLE
        lines = [line for t in texts for line in t.replace("\\\n", "").lower().splitlines()]
        storage_none = any("storage" in line and "none" in line for line in lines)
        process_zero = any("processsizemax" in line and "0" in line for line in lines)
        if storage_none and process_zero:
            return UNKNOWN
    return "yes"


COREDUMP_DIRS = ["/etc/systemd", "/run/systemd", "/usr/local/lib/systemd", "/usr/lib/systemd"]


def coredump_texts(h):
    """Read every main file and every drop-in entry; None if a source is unreadable."""
    paths = []
    for d in COREDUMP_DIRS:
        paths.append((d + "/coredump.conf", False))
        names = h.listdir(d + "/coredump.conf.d")
        if names == UNREADABLE:
            return None
        for n in (names if names != ABSENT else []):
            paths.append((d + "/coredump.conf.d/" + n, True))
    texts = []
    for path, enumerated in paths:
        t = h.read(path)
        if t == UNREADABLE or (enumerated and t == ABSENT):
            return None
        if t != ABSENT:
            texts.append(t)
    return texts


def check_ptrace(h):
    v = h.read("/proc/sys/kernel/yama/ptrace_scope")
    if v in (ABSENT, UNREADABLE):
        return [finding("memory-inspection", UNKNOWN, "The Yama ptrace setting could not be read",
                        "Without Yama, processes of your user can attach to your other dumpable processes.", "Check kernel.yama.ptrace_scope.")]
    v = v.strip()
    if v not in ("0", "1", "2", "3"):
        return [finding("memory-inspection", UNKNOWN, "The Yama ptrace setting is in an unexpected form (%r)" % v, "", "Check kernel.yama.ptrace_scope.")]
    if v == "0":
        return [finding("memory-inspection", WARN, "Any process of your user can attach to your other dumpable processes (kernel.yama.ptrace_scope = 0)",
                        "UPMS's own processes are non-dumpable and so not open to this (D4 §9.6), but the agent runtime holding what UPMS released usually is. Administrators can inspect any process regardless.",
                        "Set kernel.yama.ptrace_scope to 1 or higher (sudo sysctl kernel.yama.ptrace_scope=1, and in /etc/sysctl.d).")]
    return [finding("memory-inspection", OK, "Attaching to other processes is restricted (kernel.yama.ptrace_scope = %s); administrators can still inspect any process" % v)]


def decode_mountinfo(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 3 < len(s) and re.fullmatch(r"[0-7]{3}", s[i + 1:i + 4]):   # the kernel writes octal escapes only
            out.append(chr(int(s[i + 1:i + 4], 8))); i += 4
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def mount_of(h, path):
    """(mount point, type) of the mount visible at `path`, or a reason string when it
    cannot be established. The path is fully resolved; stacked mounts are resolved by
    their mount and parent IDs, so a mount hidden under another is never chosen."""
    try:
        real = os.path.realpath(path, strict=True)
    except OSError as ex:
        return "its path could not be fully resolved (%s)" % type(ex).__name__
    txt = h.read("/proc/self/mountinfo")
    if txt in (ABSENT, UNREADABLE):
        return "the mount table could not be read"
    ents = []
    for l in txt.splitlines():
        if not l.strip():
            continue
        if " - " not in l:   # every row must parse: a dropped row could hide the mount that matters
            return "the mount table is not in the expected form"
        left, right = l.split(" - ", 1)
        parts, rparts = left.split(), right.split(" ")   # the source may be empty, so split on single spaces
        if len(parts) < 6 or len(rparts) != 3 or not rparts[0] or not rparts[2] or not is_decimal(parts[0]) or not is_decimal(parts[1]) or not is_devkey(parts[2]) or not parts[4].startswith("/"):
            return "the mount table is not in the expected form"
        ents.append((int(parts[0]), int(parts[1]), decode_mountinfo(parts[4]), rparts[0], normalize_devkey(parts[2])))
    if not ents:
        return "the mount table is empty"
    ids = {e[0] for e in ents}
    roots = [e for e in ents if e[2] == "/" and e[1] not in ids]
    if len(roots) != 1:
        return "the root mount could not be identified"
    def top(cur, mnt):
        while True:
            kids = [e for e in ents if e[1] == cur[0] and e[2] == mnt]
            if not kids:
                return cur
            if len(kids) > 1:
                return None
            cur = kids[0]
    cur = top(roots[0], "/")
    comps = [c for c in real.split("/") if c]
    for i in range(1, len(comps) + 1):
        if cur is None:
            break
        prefix = "/" + "/".join(comps[:i])
        kids = [e for e in ents if e[1] == cur[0] and e[2] == prefix]
        if len(kids) > 1:
            cur = None
        elif kids:
            cur = top(kids[0], prefix)
    if cur is None:
        return "the mounts at its path are ambiguous"
    return (cur[2], cur[3], cur[4])


def check_data_dir(h, data_dir):
    if not data_dir:
        return [finding("data-directory", UNKNOWN, "No data directory was given (--data-dir); its file system was not checked", "", "Run the check with --data-dir.")]
    out = []
    m = mount_of(h, data_dir)
    if isinstance(m, str):
        out.append(finding("data-directory", UNKNOWN, "The file system of %s could not be established: %s" % (data_dir, m), "", "Check it with findmnt --target %s." % data_dir))
    else:
        mnt, fstype, dev = m
        base = fstype.split(".")[0]
        if fstype in NETWORK_FS:
            out.append(finding("data-directory", WARN, "%s is on a network file system (%s at %s)" % (data_dir, fstype, mnt),
                               "UPMS stores only ciphertext and keyed hashes there, but sizes, timing and access patterns reach another machine, and durability depends on it.", "Keep the UPMS data directory on a local file system."))
        elif base in ("fuse", "fuseblk"):
            out.append(finding("data-directory", WARN, "%s is on a user-space file system (%s at %s)" % (data_dir, fstype, mnt),
                               "Its storage location, caching and durability are decided by that file system's program, which UPMS cannot inspect.", "Keep the UPMS data directory on a local kernel file system."))
        elif fstype in LOCAL_FS:
            where = network_block(h, dev)
            if where == "network":
                out.append(finding("data-directory", WARN, "%s is on a %s file system over a network block device (%s at %s)" % (data_dir, fstype, dev, mnt),
                                   "The file system is local, but its blocks travel over the network (NBD, RBD, DRBD, iSCSI, NVMe over fabrics, Fibre Channel, or a loop device on network storage): UPMS stores only ciphertext and keyed hashes there, but sizes, timing and access patterns reach another machine, and durability depends on it.",
                                   "Keep the UPMS data directory on a local disk."))
            elif where == "local":
                out.append(finding("data-directory", INFO, "%s is on a local %s file system on a device presented as a local disk (%s)" % (data_dir, fstype, mnt),
                                   "Where its blocks are physically stored is not examined: in a virtual machine, a disk the system sees as local (virtio, Xen, or an emulated SATA or SCSI disk) can be backed by network storage."))
            else:
                out.append(finding("data-directory", UNKNOWN, "%s is on a local %s file system (%s), but whether its device %s is a local disk could not be established" % (data_dir, fstype, mnt, dev), "", "Check the device under it with lsblk -s, and that it is not a network block device."))
        else:
            out.append(finding("data-directory", UNKNOWN, "%s is on a %s file system (%s), which this check does not recognize as local" % (data_dir, fstype, mnt), "", "Confirm that %s is a local file system, or move the data directory to one." % fstype))
    hits, unread = set(), []
    try:
        cur = os.path.realpath(data_dir, strict=True)
        searched = True
    except OSError:
        cur, searched = None, False
        out.append(finding("data-directory", UNKNOWN, "Whether %s is inside a cloud-synchronized folder could not be established: its path could not be resolved" % data_dir, "", "Check the path and its permissions."))
    while cur is not None:
        if os.path.basename(cur) in SYNC_DIR_NAMES:
            hits.add(SYNC_DIR_NAMES[os.path.basename(cur)])
        for mk, svc in SYNC_MARKERS.items():
            e = h.entry(os.path.join(cur, mk), rooted=False)
            if e in ("dir", "file"):
                hits.add(svc)
            elif e == UNREADABLE:
                unread.append(os.path.join(cur, mk))
        parent = os.path.dirname(cur)
        if parent == cur or cur == os.path.realpath(h.top):
            break
        cur = parent
    if unread:
        out.append(finding("data-directory", UNKNOWN, "Some places the cloud-synchronization search looks could not be examined (%s)" % ", ".join(unread[:5]), "", "Check those locations' permissions, or confirm yourself that no sync tool covers the data directory."))
    if hits:
        out.append(finding("data-directory", WARN, "%s is inside a cloud-synchronized folder (%s)" % (data_dir, ", ".join(sorted(hits))),
                           "Copies of UPMS's ciphertext, keyed index and their metadata go to the sync service and survive UPMS's deletion there.", "Move the UPMS data directory outside synchronized folders, or exclude it."))
    elif searched and not unread:
        out.append(finding("data-directory", INFO, "No cloud-synchronization folder was recognized around %s" % data_dir,
                           "This looks only for common folder names and marker files; a sync tool configured another way is not excluded.", ""))
    return out


def check_disk(h, data_dir):
    if not data_dir:
        return [finding("disk-encryption", UNKNOWN, "No data directory was given; its disk was not checked", "", "Run the check with --data-dir.")]
    key = key_of_path(h, data_dir)
    enc = encryption_of(h, key) if key else UNKNOWN
    if enc == ENCRYPTED:
        return [finding("disk-encryption", INFO, "The data directory's disk is encrypted (an extra layer; not required, D-143)", NULL_CIPHER_LIMIT)]
    if enc == PLAIN:
        return [finding("disk-encryption", INFO, "The data directory's disk is not encrypted",
                        "Not required: UPMS encrypts what it stores itself (D-143). Swap, hibernation and other programs' files on this disk are not covered by that.", "")]
    return [finding("disk-encryption", UNKNOWN, "Whether the data directory's disk is encrypted could not be established", "Not required (D-143); reported for information.", "Check it with lsblk -f if you want to know; nothing needs to change.")]


def check_client_records(h, extra):
    out = []
    paths = []
    if h.home is None:
        out.append(finding("external-clients", UNKNOWN, "The home directory is not known (HOME is not set to an absolute path); home-relative client records could not be checked", "", "Run the check with HOME set to your absolute home directory."))
    else:
        paths = [(os.path.join(h.home, rel), name) for rel, name in CLIENT_RECORDS]
    for var, subs, name in CLIENT_HOMES:
        if h.env.get(var):
            paths += [(os.path.join(h.env[var], sub), name) for sub in subs]
    paths += [(p, "the bound runtime") for p in extra]
    for path, name in paths:
        st = h.entry(path, rooted=False)
        if st in ("dir", "file"):
            out.append(finding("external-clients", WARN, "%s keeps session records in %s" % (name, path),
                               "These records keep, unencrypted, whatever passes through that client, including anything UPMS releases to it; UPMS cannot encrypt, correct or delete them, and a deletion in UPMS does not reach them (core §14.1).",
                               "Limit their retention in %s's own settings, or keep them on encrypted storage." % name))
        elif st == UNREADABLE:
            out.append(finding("external-clients", UNKNOWN, "Whether %s keeps session records in %s could not be established" % (name, path), "", "Check that location's permissions, or look at it yourself."))
    if not out:
        out.append(finding("external-clients", INFO, "No session records of the known agent runtimes were found (searched: %s)" % ", ".join(p for p, _ in paths),
                           "This looks only in these locations; a runtime keeping records elsewhere is not excluded.", ""))
    return out


BACKUP_LIMIT = "This looks for Timeshift, Déjà Dup and restic configuration only; other backups are not excluded."


def check_external_backups(h):
    hits, unread = [], []
    out = []
    paths = [("/etc/timeshift/timeshift.json", "Timeshift", True)]
    if h.home is None:
        out.append(finding("external-backups", UNKNOWN, "The home directory is not known (HOME is not set to an absolute path); home-relative backup configuration could not be checked", BACKUP_LIMIT, "Run the check with HOME set to your absolute home directory."))
    else:
        paths += [(os.path.join(h.home, ".local/share/deja-dup"), "Déjà Dup", False), (os.path.join(h.home, ".config/restic"), "restic", False)]
    for path, name, rooted in paths:
        e = h.entry(path, rooted=rooted)
        if e in ("dir", "file"):
            hits.append(name)
        elif e == UNREADABLE:
            unread.append(path)
    if unread:
        out.append(finding("external-backups", UNKNOWN, "Some backup configuration locations could not be examined (%s)" % ", ".join(unread), BACKUP_LIMIT, "Check those locations' permissions, or confirm yourself which backups cover the data directory."))
    if hits:
        out.append(finding("external-backups", INFO, "Backup tools configured: %s" % ", ".join(hits),
                           "If they include the UPMS data directory, they keep copies of its ciphertext that UPMS's deletion does not reach. " + BACKUP_LIMIT, "Exclude the UPMS data directory from them."))
    elif not unread and h.home is not None:
        out.append(finding("external-backups", INFO, "No known backup tool's configuration was found", BACKUP_LIMIT, ""))
    return out


def read_table(h, path, width, numeric):
    """Rows of a colon-separated account file, or None when it cannot be read or is
    malformed: every row needs exactly `width` fields, a name, and digits in the `numeric` fields."""
    txt = h.read(path)
    if txt in (ABSENT, UNREADABLE):
        return None
    rows = [l.split(":") for l in txt.splitlines() if l.strip() and not l.startswith("#")]
    ok = rows and all(len(r) == width and r[0] and all(is_decimal(r[i]) for i in numeric) for r in rows)
    return rows if ok else None


def check_admins(h):
    """From the local account files only: no name-service lookup, which can stall in native code."""
    pw, gr = read_table(h, "/etc/passwd", 7, (2, 3)), read_table(h, "/etc/group", 4, (2,))
    if pw is None or gr is None:
        return [finding("administrators", UNKNOWN, "The local account files (/etc/passwd, /etc/group) could not be read or are not in the expected form", "", "Check who can act as root with getent group sudo and the sudoers rules.")]
    uid = os.getuid()
    me = next((r[0] for r in pw if int(r[2]) == uid), None)
    admins, gids = set(), set()
    for r in gr:
        if r[0] in ("sudo", "wheel", "admin"):
            gids.add(int(r[2])); admins.update(x for x in r[3].split(",") if x)
    admins.update(r[0] for r in pw if int(r[3]) in gids)
    others = sorted(a for a in admins if a != me)
    return [finding("administrators", INFO, ("Other accounts in the sudo, wheel or admin group: %s" % ", ".join(others)) if others else "No other account is in the sudo, wheel or admin group",
                    "root and any administrator can read any process's memory and UPMS's cached keys. This looks only at those groups in the local account files (named or primary members); accounts from a network directory, sudoers rules and other privileges are not examined.", "")]


def jobs_for(h, data_dir, extra_clients):
    return [("swap", lambda: check_swap(h)), ("hibernation", lambda: check_hibernation(h)), ("crash-dumps", lambda: check_core_dumps(h)),
            ("memory-inspection", lambda: check_ptrace(h)), ("data-directory", lambda: check_data_dir(h, data_dir)),
            ("disk-encryption", lambda: check_disk(h, data_dir)), ("external-clients", lambda: check_client_records(h, extra_clients)),
            ("external-backups", lambda: check_external_backups(h)), ("administrators", lambda: check_admins(h))]


def failed(name, why):
    return [finding(name, UNKNOWN, "The %s check failed (%s)" % (name, why), "", "Run upms hostcheck again; if it persists, check this setting by hand.")]


def check_process(jobs, wfd):
    """In the check process: run every check in its own thread and write each result
    as one JSON line the moment it is ready."""
    lock = threading.Lock()
    def emit(name, fs):
        data = (json.dumps({"check": name, "findings": fs}) + "\n").encode()
        with lock:
            while data:
                data = data[os.write(wfd, data):]
    def work(name, fn):
        try:
            fs = fn()
        except Exception as ex:  # one failing check never hides the others
            fs = failed(name, type(ex).__name__)
        emit(name, fs)
    threads = []
    for name, fn in jobs:
        try:
            t = threading.Thread(target=work, args=(name, fn), daemon=True); t.start(); threads.append(t)
        except Exception as ex:
            emit(name, failed(name, "could not start: %s" % type(ex).__name__))
    for t in threads:
        t.join()


LEVELS = (WARN, UNKNOWN, INFO, OK)
FIELDS = ("check", "level", "summary", "detail", "action")


def valid_result(m):
    """A result message from the check process, if it is well formed: an object naming a
    known check, with a non-empty list of findings of that check, each with every field
    as text, a known level, a summary, and an action for every warning and unknown."""
    if not isinstance(m, dict) or set(m) != {"check", "findings"} or m["check"] not in CHECKS:
        return None
    fs = m["findings"]
    if not isinstance(fs, list) or not fs or len(fs) > MAX_FINDINGS:
        return None
    for f in fs:
        if not isinstance(f, dict) or set(f) != set(FIELDS) or not all(isinstance(f[k], str) for k in FIELDS):
            return None
        if f["check"] != m["check"] or f["level"] not in LEVELS or not f["summary"]:
            return None
        if f["level"] in (WARN, UNKNOWN) and not f["action"]:
            return None
    return m


GRACE = 0.2  # seconds the report waits, after the deadline, for the ended check process to exit
MAX_MESSAGE = 65536  # bytes in one result message; a longer one is rejected unread
MAX_FINDINGS = 64    # findings in one result message
COLLECTED, PENDING, UNCOLLECTED_STATE = "collected", "pending", "uncollected"
KEEP_REAPERS = False  # the daemon supervisor stays responsible across reports
UNCOLLECTED = set()  # check processes whose collection is still this supervisor's duty


def reap(pid):
    """End the check process and collect it without holding the report: a process in an
    uninterruptible kernel wait can outlive the signal, so a blocking wait runs apart."""
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    end = time.monotonic() + GRACE  # a short grace for the signal to take effect
    while True:
        try:
            done, _ = os.waitpid(pid, os.WNOHANG)
        except ChildProcessError:
            return COLLECTED
        if done:
            return COLLECTED
        if time.monotonic() >= end:
            break
        time.sleep(0.01)
    try:
        threading.Thread(target=lambda: os.waitpid(pid, 0), daemon=not KEEP_REAPERS).start()
        return PENDING
    except Exception:  # no thread for the wait: the supervisor keeps the duty and retries at its next run
        UNCOLLECTED.add(pid)
        return UNCOLLECTED_STATE


def collect_uncollected():
    """Collect, without waiting, check processes an earlier run could not arrange to collect."""
    for pid in list(UNCOLLECTED):
        try:
            done, _ = os.waitpid(pid, os.WNOHANG)
        except ChildProcessError:
            done = pid
        if done:
            UNCOLLECTED.discard(pid)


def serve(host, data_dir, extra_clients, timeout):
    global KEEP_REAPERS
    KEEP_REAPERS = True
    try:
        os.write(sys.stdout.fileno(), b"ready\n")
        for request in sys.stdin.buffer:
            if request != b"check\n":
                return 2
            fs = run(host, data_dir, extra_clients, timeout)
            frame = memoryview((json.dumps({"run": provenance(), "findings": fs}) + "\n").encode("ascii"))
            while frame:
                frame = frame[os.write(sys.stdout.fileno(), frame):]
    except BrokenPipeError:
        # Retirement closes the report pipe. Non-daemon reaper threads keep
        # their duty, and any child without a thread is collected below.
        pass
    finally:
        for pid in UNCOLLECTED:
            try:
                os.waitpid(pid, 0)
            except ChildProcessError:
                pass
        UNCOLLECTED.clear()
    return 0


def run(h, data_dir=None, extra_clients=(), timeout=5.0):
    if h.system != "Linux":
        return [finding(c, UNKNOWN, "Not checked: host checks are implemented for Linux only (this is %s)" % h.system, "", "Check swap, hibernation, crash dumps, process inspection and the data directory's storage by hand.") for c in CHECKS]
    deadline = time.monotonic() + timeout  # counted from before any check starts
    collect_uncollected()
    jobs = jobs_for(h, data_dir, extra_clients)
    try:
        rfd, wfd = os.pipe()
    except OSError as ex:
        return failed_all("the check process could not be started (%s)" % type(ex).__name__)
    try:
        pid = os.fork()
    except OSError as ex:
        os.close(rfd); os.close(wfd)
        return failed_all("the check process could not be started (%s)" % type(ex).__name__)
    if pid == 0:  # the check process
        try:
            os.close(rfd)
            check_process(jobs, wfd)
        finally:
            os._exit(0)
    os.close(wfd)
    results, buf, skipping = {}, b"", False
    try:
        while len(results) < len(jobs):
            left = deadline - time.monotonic()
            if left <= 0:
                break
            ready, _, _ = select.select([rfd], [], [], left)
            if not ready:
                break
            chunk = os.read(rfd, 65536)
            if not chunk:
                break
            buf += chunk
            while True:
                if time.monotonic() > deadline:
                    break
                if b"\n" not in buf:
                    if len(buf) > MAX_MESSAGE:      # an over-long message is dropped unread up to its end
                        buf, skipping = b"", True
                    break
                line, buf = buf.split(b"\n", 1)
                if skipping or len(line) > MAX_MESSAGE:
                    skipping = False
                    continue
                try:
                    m = valid_result(json.loads(line))
                except Exception:  # any failure to decode or check one message rejects that message only
                    m = None
                # acceptance completes only if validation finished before the deadline
                if m and m["check"] not in results and time.monotonic() <= deadline:
                    results[m["check"]] = m["findings"]
    finally:
        os.close(rfd)
        state = reap(pid)
    out = []
    for name, _ in jobs:
        out += results.get(name) or [finding(name, UNKNOWN, "The %s check did not finish within %g s" % (name, timeout), "A file system or service it reads may be stalled.", "Check the mounts and the setting by hand; run upms hostcheck again later.")]
    if state != COLLECTED:
        out.append(finding(SUPERVISOR, INFO, "The check process had not exited when this report was made; it was asked to end"
                           + (" and is collected when it does" if state == PENDING else ", and its collection is retried at the next check"),
                           "A process in an uninterruptible kernel wait, for example on a stalled file system, ends only when that wait does. The findings above are complete as reported.", ""))
    return out


def failed_all(why):
    return [f for c in CHECKS for f in failed(c, why)]


def provenance():
    # Runs after the checks, outside their deadline, and reads only the checker's own source.
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
    except OSError:
        digest = None
    return {"checker_sha256": digest, "python": "%d.%d.%d" % sys.version_info[:3],
            "time": "%04d-%02d-%02dT%02d:%02d:%02d+0000" % time.gmtime()[:6]}


def print_findings(fs):
    order = {WARN: 0, UNKNOWN: 1, INFO: 2, OK: 3}
    for f in sorted(fs, key=lambda f: order[f["level"]]):
        print("%-7s %-18s %s" % (f["level"], f["check"], f["summary"]))
        if f["detail"]:
            print("        %s" % f["detail"])
        if f["action"] and f["level"] in (WARN, UNKNOWN):
            print("        What you can do: %s" % f["action"])
    nw = sum(1 for f in fs if f["level"] == WARN); nu = sum(1 for f in fs if f["level"] == UNKNOWN)
    print("\n%d warning(s), %d unknown. UPMS changes none of these settings; they are yours to decide." % (nw, nu))


def main(argv=None):
    ap = argparse.ArgumentParser(description="UPMS host confidentiality check (read-only).")
    ap.add_argument("--data-dir", help="the UPMS data directory to check")
    ap.add_argument("--client-records", action="append", default=[], help="another agent runtime's session-record path (repeatable)")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any warning or unknown is found (for the owner's own scripts)")
    ap.add_argument("--timeout", type=lambda s: float(s.encode("ascii")), default=5.0, help="seconds the checks, run together, may take")
    ap.add_argument("--root", default="/", help=argparse.SUPPRESS)  # tests: a fake /proc, /sys and /etc
    ap.add_argument("--system", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.serve:
        return serve(Host(a.root, system=a.system), a.data_dir, a.client_records, a.timeout)
    fs = run(Host(a.root, system=a.system), a.data_dir, a.client_records, a.timeout)
    if a.json:
        print(json.dumps({"run": provenance(), "findings": fs}, indent=1))
    else:
        print_findings(fs)
    return 1 if a.strict and any(f["level"] in (WARN, UNKNOWN) for f in fs) else 0


if __name__ == "__main__":
    sys.exit(main())
