#!/usr/bin/env python3
"""Record a Gate B policy sample from the owner account. Takes no arguments."""

from argparse import ArgumentParser
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import stat
import sys
from tempfile import NamedTemporaryFile
from uuid import UUID


def protect_sampler_process():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int,) + (ctypes.c_ulong,) * 4
    prctl.restype = ctypes.c_int
    if prctl(4, 0, 0, 0, 0) != 0:  # PR_SET_DUMPABLE
        raise OSError(ctypes.get_errno(), "cannot disable sampler dumpability")


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def boot_id(proc):
    try:
        return str(UUID((proc / "sys/kernel/random/boot_id").read_text().strip()))
    except (OSError, ValueError):
        return None


def raw_reading(path):
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeError):
        return None


def unsafe_directory(directory):
    protected = ("/run/upms-luks", "/mnt/upms", "/var/lib/upms-luks")
    if str(directory).startswith("/etc/upms-luks") or any(
            directory.is_relative_to(path) for path in protected):
        return True
    for parent in (directory, *directory.parents):
        marker = parent / ".git"
        try:
            if stat.S_ISDIR(marker.lstat().st_mode):
                (marker / "HEAD").lstat()
        except FileNotFoundError:
            continue
        return True
    return False


def main():
    ArgumentParser(description=__doc__).parse_args()
    if os.geteuid() == 0:
        print("Use the owner's normal account. This sample needs no root.", file=sys.stderr)
        return 2
    directory = Path.cwd()
    if unsafe_directory(directory):
        print("Use an owner evidence directory outside Git and Gate B paths.", file=sys.stderr)
        return 2

    script = Path(__file__).resolve()
    sys.path.insert(0, str(script.parents[1] / "src"))
    from upms import gateb_entry, gateb_host

    paths = gateb_entry._paths()  # Same path binding as the shipped supervisor.
    started = utc_now()
    first_boot = boot_id(paths.proc)
    protection_error = None
    try:
        protect_sampler_process()
    except (OSError, ValueError) as error:
        protection_error = str(error)
    policy = gateb_host.sample_memory_policy(paths)
    host_id = (raw_reading(paths.proc / "sys/kernel/hostname") or "").strip()
    readings = {
        "/sys/power/state": raw_reading(paths.sys / "power/state"),
        "/sys/power/disk": raw_reading(paths.sys / "power/disk"),
        "/sys/power/resume": raw_reading(paths.sys / "power/resume"),
        "/sys/kernel/kexec_crash_loaded": raw_reading(paths.sys / "kernel/kexec_crash_loaded"),
        "/proc/sys/kernel/core_pattern": raw_reading(paths.proc / "sys/kernel/core_pattern"),
    }
    last_boot = boot_id(paths.proc)
    clean = (first_boot is not None and first_boot == last_boot and bool(host_id)
             and protection_error is None
             and set(policy) == set(gateb_entry._POLICY_PROBES)
             and all(status is gateb_host.Status.OK for status in policy.values()))
    record = {
        "schema": "upms-gate-b-l0-sample-2",
        "source": "live_host" if paths == gateb_host.HostPaths() else "fixture",
        "started_utc": started,
        "finished_utc": utc_now(),
        "boot_id_before": first_boot,
        "boot_id_after": last_boot,
        "host_id": host_id or None,
        "raw_readings": readings,
        "sampler_sha256": sha256(Path(gateb_host.__file__).read_bytes()).hexdigest(),
        "entry_sha256": sha256(Path(gateb_entry.__file__).read_bytes()).hexdigest(),
        "kit_sha256": sha256(script.read_bytes()).hexdigest(),
        "sampler_process_protection_error": protection_error,
        "policy": policy,
        "sample_result": "OK" if clean else "HOLD",
        "w23a_live_refusal": "NOT_RUN",
    }
    payload = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    stamped = f"SHA256 {sha256(payload).hexdigest()}\n".encode() + payload
    prefix = "upms-l0-" + started.removesuffix("+00:00").replace(":", "") + "Z-"
    directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with NamedTemporaryFile(mode="wb", dir=directory, prefix=prefix, suffix=".txt", delete=False) as output:
            output.write(stamped)
            output.flush()
            os.fsync(output.fileno())
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
    print(stamped.decode(), end="")
    print(f"Saved {Path(output.name).name}")
    return 0 if clean else 1


if __name__ == "__main__":
    try:
        exit_code = main()
    except Exception as error:
        print(f"L0 sample incomplete ({error}). Hold provisioning.", file=sys.stderr)
        exit_code = 2
    raise SystemExit(exit_code)
