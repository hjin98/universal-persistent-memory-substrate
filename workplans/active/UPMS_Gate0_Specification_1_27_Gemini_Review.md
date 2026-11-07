# UPMS Gate 0 Specification Package 1.27 Gemini Review

- **Model family:** Google family
- **Model name:** Gemini 3.8 Flash (High)
- **Harness:** Antigravity CLI (`agy`)
- **Date:** 6 November 2026

---

## 1. Review Package and Verification

Every file named in the review request was inspected in place. SHA-256 digests were computed with `sha256sum` in the working environment and compared against the review request table:

| File | SHA-256 (computed) | SHA-256 (request table) | Match | Role |
| --- | --- | --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md` | `1449860ea94d1087db2ecfa0ce713dc55758b579c6e9c0618994f219b1fc4115` | `1449860ea94d1087db2ecfa0ce713dc55758b579c6e9c0618994f219b1fc4115` | Yes | Under review: D4 0.23 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | Yes | Every D4 edit from ratified 0.22 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25.md` | `f294e1f923bcc827ac4e57b9899c5e5d7e616e617dba45fc46758ad5621864b8` | `f294e1f923bcc827ac4e57b9899c5e5d7e616e617dba45fc46758ad5621864b8` | Yes | Under review: evidence 1.25 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md` | `ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811` | `ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811` | Yes | Every evidence edit from ratified 1.24 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_29.md` | `92c33cd98af8e6801fec9a09db4204f6e67ea3a1fc8367166144099d3e65b596` | `92c33cd98af8e6801fec9a09db4204f6e67ea3a1fc8367166144099d3e65b596` | Yes | Under review: profile 0.29 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_29_Change_History.md` | `e9672d872444e0be41549443576c76ce2145e55367d41da7c38f5037a6b3db80` | `e9672d872444e0be41549443576c76ce2145e55367d41da7c38f5037a6b3db80` | Yes | Every profile edit from 0.28 |
| `tools/hostcheck/upms_hostcheck.py` | `9f1f501cb655e2baadc399f11e3a555edf7f90f1df96cd6f1568bca01a5fc752` | `9f1f501cb655e2baadc399f11e3a555edf7f90f1df96cd6f1568bca01a5fc752` | Yes | Under review: revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `51510a9dbaa02895ef697eadd132f6d9e3f4fd57564fb4f879d2b055f27b23d6` | `51510a9dbaa02895ef697eadd132f6d9e3f4fd57564fb4f879d2b055f27b23d6` | Yes | Under review: unit tests |
| `tools/hostcheck/TEST_MATRIX.md` | `3769920a5026fd33ef3eb10f10b01459a821dedd4554ed4f3a8d32b7b12b96c8` | `3769920a5026fd33ef3eb10f10b01459a821dedd4554ed4f3a8d32b7b12b96c8` | Yes | Under review: test matrix |
| `tools/hostcheck/mutants.py` | `58014a6f3e37ee8ad4bba472306ba72d43ee49a6704bc3a17ae5bbbcf8722539` | `58014a6f3e37ee8ad4bba472306ba72d43ee49a6704bc3a17ae5bbbcf8722539` | Yes | Under review: mutant runner (50 mutants) |
| `tools/hostcheck/README.md` | `a042f027a8ca9848be277b436a52360408b301c1f8feef45076e10f00ac3e99b` | `a042f027a8ca9848be277b436a52360408b301c1f8feef45076e10f00ac3e99b` | Yes | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `64d80233ea6bb32927d5713b887d1d361e75b99d267882cd5a7c38c8cfd3969c` | `64d80233ea6bb32927d5713b887d1d361e75b99d267882cd5a7c38c8cfd3969c` | Yes | Mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `1536126189de49d4450a4f75832a8a78759069d43902ab247116596808dd5d1f` | `1536126189de49d4450a4f75832a8a78759069d43902ab247116596808dd5d1f` | Yes | Run of record on pilot host |
| `workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md` | `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682` | `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682` | Yes | Fresh review being repaired |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | Yes | Owner Decision D-145 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | Yes | Owner Decision D-144 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | Yes | Ratification of D4 0.22 / Ev 1.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | Yes | Ratified predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | Yes | Ratified predecessor evidence |
| `workplans/active/UPMS_Review_Request_Gate0_Specification_1_27.md` | `8abb001f7aa7826db8a5a4c6275c27315a915b52871481b3f9c96048d52af6d0` | `8abb001f7aa7826db8a5a4c6275c27315a915b52871481b3f9c96048d52af6d0` | Yes | Review request |

### Parts Not Read
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md` outside §§9.6, 16.1, 17, 18, 20 and the header/bindings.
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25.md` outside §1 (Principles), §4.11 (HC-1), §8.1, Appendix B lead, and the C-16.1 rows.
- Predecessor candidate files outside their diffs to candidates 0.23 and 1.25.

---

## 2. Judgment of Fresh Review Findings (Gemini Falsification)

As requested, each finding from the earlier fresh review (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`) was scrutinized to determine whether it is closed without introducing a new defect:

### SERIOUS CHALLENGE SC-01: Appendix B Marks Unexecuted Duties as "Covered"
- **Disposition:** **CLOSED (Clarified without new defect)**.
- **Analysis:** Owner decision D-145 declined to reclassify Appendix B rows to `gap` during Gate 0 pre-implementation, accepting the author's reading of `covered` as an executable test-design classification whose cases are executed at Gate 1a-core (§7). The author amended the lead of Appendix B in Evidence 1.25 to state explicitly:
  > "**No status records execution** (SC-01 of the fresh review): `covered` and `structural` describe the designed evidence; every case is unexecuted until it runs against the build at Gate 1a-core (§7), and until then, under §1 principle 5, it is a blocking gap for acceptance, never a pass."
  This removes the ambiguity, formally asserts that `covered` does not certify past runtime execution, and preserves Principle 5 as the binding acceptance criterion when `upmsd` is evaluated at Gate 1a-core.

### SERIOUS CHALLENGE SC-02: Crash Dumps and Hibernation Demoted to INFO
- **Disposition:** **CLOSED (Properly repaired under D-145)**.
- **Analysis:** Owner decision D-145 directed that stored user crash dumps and unconfigured-kernel hibernation with active unencrypted swap must be reported as `WARN`. D4 0.23 §16.1, Evidence 1.25 HC-1, and `upms_hostcheck.py` realize this rule faithfully. Handlers configured not to store dumps (apport `enabled=0`, systemd-coredump `Storage=none`, discarding handlers) are reported as `INFO`. In `check_hibernation()`, when `/sys/power/resume` is `0:0` and no kernel destination is specified, the check queries active swap via `check_swap()`; if any swap is `WARN`, hibernation reports `WARN`. Both checks provide actionable owner instructions.

### FINDING F-01: Test Suite Live `/dev` Inspection Crashes on Broken Symlinks
- **Disposition:** **CLOSED (Repaired without new defect)**.
- **Analysis:** `test_upms_hostcheck.py` line 223 now wraps the `/dev` scan with `try ... except OSError: continue`. Dangling symlinks (such as container `/dev/log` without a local journald) are safely ignored. As recorded in `probes/gate0/results/hostcheck_mutants_2026-11-06.md`, the control baseline completes 122 tests cleanly, and all 50 planted mutants are evaluated and caught.

### FINDING F-02: Rigid Field Count in `/proc/self/mountinfo` Rejects Empty Source
- **Disposition:** **CLOSED (Repaired without new defect)**.
- **Analysis:** In `upms_hostcheck.py` line 449, `right.split(" ")` splits the post-separator fields on single space delimiters instead of whitespace runs. Valid empty mount sources (field 10 formatted as `""` by the Linux kernel) produce exactly 3 parts and are accepted. Mutant 48 (`right.split(" ")` replaced by `right.split()`) is caught by `test_empty_mount_source_accepted`. Malformed rows with extra or missing fields remain strictly rejected (mutants 26 and 36 caught).

### FINDING F-03: Data Directory Check Ignores Network Block Devices
- **Disposition:** **CLOSED IN PART (Substantially improved, but partition gap remains: see Finding F-06)**.
- **Analysis:** In D4 0.23 §16.1 and `upms_hostcheck.py`, local filesystems (ext4, xfs, etc.) are judged `OK` only when the underlying block device is established as `"local"`. `network_block()` examines kernel device names (`nbd`, `rbd`, `drbd`), iSCSI sysfs paths (`/session`, `iscsi`), NVMe transports (`tcp`, `rdma`, `fc`), and recursively traverses slave block devices (e.g. LVM or dm-crypt over NBD). However, as falsified below in Finding F-06, a partition created on an NVMe-oF network block device (e.g. `/dev/nvme1n1p1`) bypasses these tests and is misclassified as `"local"`.

### FINDING F-04: Unclosed File Descriptor in Test Polling Loop
- **Disposition:** **CLOSED (Repaired without new defect)**.
- **Analysis:** `test_upms_hostcheck.py` lines 898–903 (`test_reaper_start_failure_keeps_report`) now opens `/proc/%d/stat` within a context manager (`with open(...) as f:`), preventing file descriptor leakage and `ResourceWarning` emissions during polling.

### FINDING F-05: Hardcoded Client Paths Omit Runtimes and Relocations
- **Disposition:** **CLOSED (Repaired without new defect)**.
- **Analysis:** `upms_hostcheck.py` now includes `(".gemini/antigravity-cli/brain", "Antigravity")` in `CLIENT_RECORDS`, and inspects relocated record roots via `CLIENT_HOMES` (`CODEX_HOME` and `CLAUDE_CONFIG_DIR`). Mutants 49 and 50 are caught by `test_relocated_and_antigravity_records_warn`. In the run of record (`probes/gate0/results/hostcheck_2026-11-06.json`), Antigravity and both Codex directories are reported as warnings.

---

## 3. Review Request §2 Falsification Analysis

### 1. Realization of D-145
- **Crash Dumps:** `check_core_dumps()` correctly parses `kernel.core_pattern`. Piped handlers (`|...`) invoke `dumps_kept()`, which inspects `/etc/default/apport` (`enabled=0`) and `/etc/systemd/coredump.conf` plus drop-ins in `/etc/systemd/coredump.conf.d/*.conf` (`Storage=none`). Discarding handlers (`cat`, `false`, `true`) are classified as `INFO`. Stored handlers and non-piped file patterns (`core`) report `WARN` citing D-145. Unreadable configurations report `UNKNOWN`. Kdump is evaluated independently and warns when loaded (`1`).
- **Hibernation:** When `/sys/power/state` contains `disk`, `specs` gathers `/sys/power/resume` and `resume=` arguments from `/proc/cmdline`. If no kernel resume destination is configured (`specs` empty), the check delegates to `check_swap()`. If any active swap area emits `WARN`, hibernation emits `WARN` citing D-145. If swap encryption is `UNKNOWN`, hibernation emits `UNKNOWN`. If all active swap is encrypted or no swap exists, it emits `INFO`.

### 2. Network Block Devices
- **Ordinary local disks:** Virtio (`vda`), loop devices (`loop0`), SATA/SCSI (`sda`), PCIe NVMe (`nvme0n1` with `transport == "pcie"` or missing), and device-mapper volumes over local slaves correctly resolve to `"local"` and report `OK` on local filesystems.
- **Network block devices:** Whole disks for NBD, RBD, DRBD, iSCSI, and whole-disk NVMe-over-TCP/RDMA/FC resolve to `"network"` and report `WARN`.
- **Defect:** As demonstrated in Finding F-06, partitions on NVMe-oF network devices lack a `device` symlink in sysfs, causing `network_block()` to misclassify them as `"local"`.

### 3. Empty Mount Source Parsing
- `mount_of()` splits on single spaces (`right.split(" ")`). Field 10 (mount source) may be empty (`""`), which yields `len(rparts) == 3` with `rparts[0]` (fstype) and `rparts[2]` (super options) populated.
- If extra tokens are present after the separator (e.g. four tokens), `len(rparts) != 3` triggers rejection. Truncated rows, missing separator (` - `), non-digit IDs, and invalid device keys are rejected. No earlier malformed-row vulnerability is reopened.

### 4. Discrimination of Duties (HC-1, Matrix, 50 Mutants)
- `tools/hostcheck/TEST_MATRIX.md` maps every source and supervisory duty to explicit unit tests. `test_matrix_names_real_tests` guarantees that every cited test exists in the suite.
- `tools/hostcheck/mutants.py` scores 50 planted mutants across the host-check duties. Every mutant is caught via differential reruns against the mutant and unchanged control.

---

## 4. Serious Challenges

No Serious Challenge is raised against D4 0.23 or Evidence 1.25. The architectural contracts and test specifications are consistent and sound.

---

## 5. Findings

### FINDING F-06 (Severity: MAJOR): `network_block()` Misclassifies Partitions on NVMe-over-Fabrics Devices as Local Disks
- **Location:** `tools/hostcheck/upms_hostcheck.py`, lines 170–205 (`network_block`).
- **Exact Texts Quoted:**
  - `tools/hostcheck/upms_hostcheck.py`, lines 180–193:
    ```python
    name = devname_of(h, key)
    if name is None:
        return UNKNOWN
    if name.startswith(NETWORK_BLOCK):
        return "network"
    real = os.path.realpath(h.p(base))
    if "/session" in real or "iscsi" in real:   # iSCSI disks sit under a session in sysfs
        return "network"
    transport = h.read(base + "/device/transport")
    if transport == UNREADABLE:
        return UNKNOWN
    if text(transport) and transport.strip() in ("tcp", "rdma", "fc"):
        return "network"
    ```
  - `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md`, §16.1 table:
    > "on a recognized local kernel file system, `OK` only when the device under it is established as a local disk, `WARN` when any storage under it is a network block device (NBD, RBD, DRBD, iSCSI, NVMe over fabrics), `UNKNOWN` when that cannot be established;"
- **Concrete Counterexample:**
  1. An operator connects an NVMe-over-Fabrics target using NVMe-over-TCP (`nvme connect -t tcp -n nqn.2026-11... -a 192.168.1.50 -s 4420`). The kernel registers the controller under `/sys/devices/virtual/nvme-fabrics/ctl/nvme1` and the disk device `/dev/nvme1n1`.
  2. The operator partitions the volume (`fdisk /dev/nvme1n1`) creating partition `/dev/nvme1n1p1` (device number `259:1`). An `ext4` filesystem is created on `/dev/nvme1n1p1` and mounted at `/var/lib/upms`.
  3. The operator runs `upms_hostcheck.py --data-dir /var/lib/upms`.
  4. In `mount_of()`, the mount device number `259:1` is parsed. `check_data_dir()` calls `network_block(h, "259:1")`.
  5. In `network_block()`:
     - `name = devname_of(h, "259:1")` is `"nvme1n1p1"`. It does not match `NETWORK_BLOCK = ("nbd", "rbd", "drbd")`.
     - `real = os.path.realpath("/sys/dev/block/259:1")` evaluates to `/sys/devices/virtual/nvme-fabrics/ctl/nvme1/nvme1n1/nvme1n1p1`. Neither `"/session"` nor `"iscsi"` is present in `real`.
     - `transport = h.read("/sys/dev/block/259:1/device/transport")`. In the Linux kernel sysfs hierarchy, partition subdirectories under a block device do not contain a `device` symlink (the `device` symlink exists only on the parent disk `/sys/devices/.../nvme1n1`). Consequently, `h.read()` returns `ABSENT`, and `text(transport)` is `None`.
     - `slaves = h.listdir("/sys/dev/block/259:1/slaves")`. Partitions have no `slaves` directory (`slaves` is `ABSENT`).
     - `network_block()` exits the loop with `results == []` and returns `"local"`.
  6. `check_data_dir()` emits:
     ```text
     OK: /var/lib/upms is on a local ext4 file system on a local disk (/var/lib/upms)
     ```
- **Consequence:**
  The host check provides a false reassurance of confidentiality: an ext4 filesystem residing directly on an NVMe-over-TCP/RDMA network partition is certified as safe on a local disk (`OK`), exposing raw block storage traffic across the network without operator warning.
- **Bounded Repair:**
  1. Inspect `real` for `"nvme-fabrics"`, which the Linux kernel assigns to all fabric-attached NVMe controllers:
     ```python
     if "/session" in real or "iscsi" in real or "nvme-fabrics" in real:
         return "network"
     ```
  2. If `base + "/partition"` exists (identifying `key` as a partition), check the parent device's transport:
     ```python
     if h.entry(base + "/partition") == "file":
         parent_transport = h.read(base + "/../device/transport")
         if text(parent_transport) and parent_transport.strip() in ("tcp", "rdma", "fc"):
             return "network"
     ```
  3. Add a unit test in `test_upms_hostcheck.py` with an NVMe-oF partition fixture, and a corresponding mutant in `mutants.py`.

---

### FINDING F-07 (Severity: MINOR): `tools/hostcheck/README.md` Retains Superseded Pre-D-145 Specifications
- **Location:** `tools/hostcheck/README.md`, lines 15–20.
- **Exact Texts Quoted:**
  - `tools/hostcheck/README.md`, lines 15–16:
    ```markdown
    | `hibernation` | Judged by where the hibernation image goes: `WARN` for an unencrypted destination, `INFO` for an encrypted one, `INFO` when the kernel offers hibernation but configures no destination (user-space tools may still choose one) |
    | `crash-dumps` | `WARN` when a kernel crash-dump kernel (kdump) is loaded; the user-process dump handler (apport, systemd-coredump) is `INFO`, since UPMS's own processes are not dumped but other clients' can be |
    ```
  - `tools/hostcheck/README.md`, line 20:
    ```markdown
    | `external-clients` | `WARN` for each agent runtime's session records found (Codex, OMP, Claude Code, and `--client-records` paths) ... |
    ```
- **Concrete Counterexample:**
  An operator consults `tools/hostcheck/README.md` to understand why `upms hostcheck` or `upms status` emits warnings on a host with apport enabled or with hibernation offered while `/swapfile` is active. The README table states that user crash dumps and unconfigured hibernation are reported as `INFO`, and omits Antigravity and environment variable overrides from the searched client record list.
- **Consequence:**
  Documentation drift between the tool's documentation and its accepted normative contract under D-145 and D4 0.23 §16.1.
- **Bounded Repair:**
  Reconcile lines 15–20 of `tools/hostcheck/README.md` with D4 0.23 §16.1 and D-145: state that kept user crash dumps and hibernation with active unencrypted swap are `WARN`, and include Antigravity and relocated client roots.

---

## 6. Decisions

### Decision on D4 Specification 0.23: PASS
**Reasons:**
1. Realizes owner decision D-145 faithfully in §16.1: stored user crash dumps are `WARN`, non-stored user crash dumps are `INFO`, and hibernation without kernel destination is `WARN` when active swap is unencrypted.
2. Formulates data directory network block device restrictions accurately (`WARN` when storage is NBD, RBD, DRBD, iSCSI, or NVMe over fabrics).
3. Explicitly recognizes valid empty mount sources in Linux mount tables.
4. Extends external client monitoring to Antigravity and relocated environment variable roots (`CODEX_HOME`, `CLAUDE_CONFIG_DIR`).

### Decision on Evidence Specification 1.25: PASS
**Reasons:**
1. Reconciles SC-01 in the Appendix B lead by declaring unambiguously that `covered` is a test-design classification, certifying that no status records runtime execution, and upholding Principle 5 as the binding acceptance barrier for Gate 1a-core.
2. HC-1(a) incorporates discriminating fixtures and assertions for all D-145 and F-02 through F-05 obligations.
3. Test matrix and mutant suite expanded to 50 planted mutants, all caught by differential reruns without harness failure.

### Decision on the Checker and Its Tests: NO-PASS
**Reasons:**
1. **Defective NVMe-oF Partition Classification (Finding F-06):** `network_block()` fails to identify partitions on NVMe-over-Fabrics block devices, falsely certifying an ext4 filesystem over an NVMe-over-TCP partition as `OK` on a local disk.
2. **Stale Documentation (Finding F-07):** `tools/hostcheck/README.md` contradicts D-145 and the tool's implementation by asserting that user crash-dump handlers and unconfigured hibernation are `INFO`.

---

## 7. Status of Pilot Profile Candidate 0.29

`workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_29.md` remains a **Proposal / Candidate**. It cannot be ratified until the second physical machine and OpenBao are provisioned, probes P-2, P-3, P-8, and P-10 are completed, and Gate 0 is formally passed.

---

## 8. Questions for the Owner

1. **NVMe-over-Fabrics Partition Detection:** In D-145 you approved warning on host settings outside UPMS authority that compromise confidentiality. Do you approve repairing `network_block()` to check for `"nvme-fabrics"` in the sysfs device path and inspect parent controller transport for partitioned NVMe devices, so that network block device partitions are warned rather than reported as safe local disks?
2. **README Reconciliation:** Do you direct updating `tools/hostcheck/README.md` to reflect D-145 and the revised checker behavior as part of package 1.28?
3. **Pilot Host Remediation:** The run of record (`probes/gate0/results/hostcheck_2026-11-06.json`) shows 8 active warnings on the pilot host (including unencrypted `/swapfile`, hibernation over `/swapfile`, apport crash-dump storage, and session records across five locations). Do you intend to execute the `/swapfile` deactivation before Gate 0 qualification?
