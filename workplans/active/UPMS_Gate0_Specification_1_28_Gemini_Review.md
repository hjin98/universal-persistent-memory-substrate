# UPMS Gate 0 Specification Package 1.28 Gemini Review

- **Model family:** Google family
- **Model name:** Gemini 3.8 Flash (High)
- **Harness:** Antigravity CLI (`agy -p --sandbox`)
- **Date:** 6 November 2026
- **Reviewer continuity:** Outside the Claude author family. I reviewed the fresh review (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`) and package 1.27 (`UPMS_Gate0_Specification_1_27_Gemini_Review.md`, findings F-06 and F-07).
- **Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
- **Review boundary:** Read-only inspection; no file was created, modified, renamed, or deleted; no test or repository program was executed.

---

## 1. Review Package and Verification

Every file named in the review request was inspected in place. SHA-256 digests were computed with `sha256sum` in the working environment and compared against the review request table:

| File | SHA-256 (computed) | SHA-256 (request table) | Match | Role |
| --- | --- | --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24.md` | `0f120b85200502faecc1efea0ecaf4ec9ee409fe4c8491bd62b5c9fe15acb7b8` | `0f120b85200502faecc1efea0ecaf4ec9ee409fe4c8491bd62b5c9fe15acb7b8` | Yes | Under review: D4 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | Yes | Every D4 edit from 0.23 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | Yes | Every D4 edit from ratified 0.22 to 0.23 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26.md` | `d934e97d80640f0d5801cb20eb38b8b77d4ad292ddc6b461461a35ba64f6386d` | `d934e97d80640f0d5801cb20eb38b8b77d4ad292ddc6b461461a35ba64f6386d` | Yes | Under review: evidence 1.26 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26_Change_History.md` | `f53bde34e06a22c2b4de7f108de795424c0e51d33c23c9e823a23e8bb413b430` | `f53bde34e06a22c2b4de7f108de795424c0e51d33c23c9e823a23e8bb413b430` | Yes | Every evidence edit from 1.25 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md` | `ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811` | `ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811` | Yes | Every evidence edit from ratified 1.24 to 1.25 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_30.md` | `9e68687588777630d4c33419b2745d86b89b663b1dd686d75ed0190dbfa8dc59` | `9e68687588777630d4c33419b2745d86b89b663b1dd686d75ed0190dbfa8dc59` | Yes | Under review: profile 0.30 |
| `tools/hostcheck/upms_hostcheck.py` | `7a4a0d1e64b719158b226fd3ef2467776823e1cc61f3ed75069d7f25eff70b47` | `7a4a0d1e64b719158b226fd3ef2467776823e1cc61f3ed75069d7f25eff70b47` | Yes | Under review: revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `e42dceb2eb3c61b62e2167449fd06d6c04433935eea86aa0b3b85669852c5ed3` | `e42dceb2eb3c61b62e2167449fd06d6c04433935eea86aa0b3b85669852c5ed3` | Yes | Under review: unit tests (128) |
| `tools/hostcheck/TEST_MATRIX.md` | `43e719f018432bd85b844be74a5a34289468f0639d1abd5900977a4a1c40ec49` | `43e719f018432bd85b844be74a5a34289468f0639d1abd5900977a4a1c40ec49` | Yes | Under review: test matrix |
| `tools/hostcheck/mutants.py` | `7c3fb48297730db37f6bfe81792f999de0fbedbd74ce6efd67e301bcac7a7beb` | `7c3fb48297730db37f6bfe81792f999de0fbedbd74ce6efd67e301bcac7a7beb` | Yes | Under review: mutant runner (58 mutants) |
| `tools/hostcheck/README.md` | `d22819a47f384d0e95aab0ab03062d94758a355badec320605f0a4d18c799d76` | `d22819a47f384d0e95aab0ab03062d94758a355badec320605f0a4d18c799d76` | Yes | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `24801f6d564ec0ab06db636f07b18dd0fa57c7822fdf7c8a6360dda7c15fe389` | `24801f6d564ec0ab06db636f07b18dd0fa57c7822fdf7c8a6360dda7c15fe389` | Yes | Mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `3e13e9dff7a8f49a224c0ebc30d060ab76bb88f5df2e37df6e4785bf4c6ec7f3` | `3e13e9dff7a8f49a224c0ebc30d060ab76bb88f5df2e37df6e4785bf4c6ec7f3` | Yes | Run of record on pilot host |
| `workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | Yes | Codex review of package 1.27 |
| `workplans/active/UPMS_Gate0_Specification_1_27_Gemini_Review.md` | `b19d88f2e60e0095db9445f04c69a20bd45c5891aeda739d86f4ebfb2b5f3fb2` | `b19d88f2e60e0095db9445f04c69a20bd45c5891aeda739d86f4ebfb2b5f3fb2` | Yes | Gemini review of package 1.27 |
| `workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md` | `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682` | `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682` | Yes | Fresh review behind D-145 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | Yes | Owner Decision D-145 |
| `workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | Yes | Owner Decision D-146 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | Yes | Owner Decision D-144 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | Yes | Ratification of D4 0.22 / Ev 1.24 |
| `workplans/active/UPMS_Review_Request_Gate0_Specification_1_28.md` | `305769e30fd8a3827462547d985a124d894783a8381c1760458dff952d729587` | `305769e30fd8a3827462547d985a124d894783a8381c1760458dff952d729587` | Yes | Review request |

### Parts Not Read
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24.md` outside §§9.6, 16.1, 17, 18, 20 and the header/bindings.
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26.md` outside §1 (Principles), §4.11 (HC-1), §8.1, Appendix B lead, and the C-16.1 rows.
- Predecessor candidate files outside their diffs to candidates 0.24 and 1.26.

---

## 2. Serious Challenges

No Serious Challenge is raised against D4 0.24, Evidence 1.26, or the revised checker and tests. The architectural contracts, specifications, and test suites are consistent, sound, and realize owner decisions D-144 through D-146 without contradiction.

---

## 3. Falsification of Package 1.27 Findings and Repairs

As instructed, every finding from the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`) was scrutinized adversarially to falsify the repair rather than defend it:

### SC27-D4-01 & D-146: Temporary Plaintext Core Exposure with `Storage=none`
- **Finding:** Under systemd-coredump, `Storage=none` ceases permanent retention in `/var/lib/systemd/coredump`, but `systemd-coredump` still writes incoming coredumps temporarily to disk during processing unless `ProcessSizeMax=0` is set.
- **Owner Decision:** Owner decision D-146 established that "a temporary plaintext core counts as kept. Under D-145, systemd-coredump is reported as configured not to keep dumps (information) only when its effective configuration sets both `Storage=none` and `ProcessSizeMax=0`; otherwise, including `Storage=none` alone, its user crash dumps are a warning. The action names both settings."
- **Falsification Analysis:**
  1. In `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24.md` §16.1 (crash-dump row), the normative table explicitly requires:
     > "`INFO` when the handler is configured to keep nothing: apport disabled, a handler that discards, or systemd-coredump whose effective `[Coredump]` configuration ... sets both `Storage=none` and `ProcessSizeMax=0`, since `Storage=none` alone still writes each dump to disk while it is processed (D-146); `UNKNOWN` when an applicable configuration source cannot be read"
  2. In `tools/hostcheck/upms_hostcheck.py`, `dumps_kept()` lines 416–422 evaluates `conf.get("Storage") == "none" and is_zero_size(conf.get("ProcessSizeMax"))`.
  3. `is_zero_size(v)` strictly matches `0+(\.0+)?[BKMGTPE]?`. Any nonzero size, absent setting (`None`), `infinity`, or unparsed format returns `False`.
  4. If `Storage=none` is set without `ProcessSizeMax=0`, `dumps_kept()` returns `"yes"`. Line 380 emits `WARN`:
     > "Crash dumps of user processes are kept by systemd-coredump in /var/lib/systemd/coredump"
     and line 382 provides the required actionable guidance:
     > "for systemd-coredump: both Storage=none and ProcessSizeMax=0 in the [Coredump] section of coredump.conf, since Storage=none alone still writes each dump to disk while it is processed, D-146"
  5. In `tools/hostcheck/test_upms_hostcheck.py`, `test_storage_none_alone_still_warns` verifies that `Storage=none` alone emits `WARN`, while `Storage = none` with `ProcessSizeMax = 0B` emits `INFO`, and `ProcessSizeMax=2G` emits `WARN`.
  6. In `tools/hostcheck/mutants.py`, mutant 39 (`Storage=none alone taken as not kept`) is caught by `test_storage_none_alone_still_warns`.
- **Verdict:** **CLOSED (Repaired exactly to D-146 without residual defect).**

### R27-01: systemd-coredump Configuration Reader Hierarchy, Masking, and Scoping
- **Finding:** The predecessor configuration reader read only `/etc/systemd/coredump.conf` and `/etc/systemd/coredump.conf.d/*.conf`, ignored vendor directories (`/usr/lib/systemd`), ignored drop-in precedence and masking rules, and ignored `[Coredump]` section scoping.
- **Falsification Analysis:**
  1. `tools/hostcheck/upms_hostcheck.py` lines 425–473 implements `coredump_config(h)`.
  2. Directory precedence is defined by `COREDUMP_DIRS = ["/etc/systemd", "/run/systemd", "/usr/local/lib/systemd", "/usr/lib/systemd"]`.
  3. Main configuration selection searches `COREDUMP_DIRS` in order, selecting the first directory containing `coredump.conf`.
  4. Drop-in resolution traverses `reversed(COREDUMP_DIRS)` into a dictionary `drop[n] = d + "/coredump.conf.d/" + n`. A higher-priority directory containing filename `n` overwrites the lower-priority directory, faithfully implementing systemd's masking rule (including empty files or symlinks to `/dev/null` which result in empty text and configure nothing).
  5. The collected drop-in files are processed in lexicographic filename order (`sorted(drop)`).
  6. Configuration parsing strictly resets `section = None` at the beginning of each file. Only lines under `section == "Coredump"` are accepted into `conf`. Comments (`#` and `;`), empty lines, and assignments outside `[Coredump]` (e.g. `[Journal]`) are disregarded.
  7. If any applicable configuration source (main file, drop-in directory, or drop-in file) returns `UNREADABLE`, `coredump_config()` immediately returns `None`, causing `dumps_kept()` to return `UNKNOWN`.
  8. `test_coredump_hierarchy_and_sections` tests a vendor drop-in overriding the main file, masking by an empty `/etc` file, later filename precedence across directories, section isolation, lower-directory main file fallback, and unreadable source detection. Mutants 40, 41, 42, and 43 test and discriminate these rules.
- **Verdict:** **CLOSED (Repaired without new defect).**

### R27-02 & F-06: Local Storage Locality Verification and NVMe-over-Fabrics Partition Classification
- **Findings:**
  - R27-02: Absence of a recognized network signature was previously treated as established local storage. The code lacked a positive local-leaf criterion, did not inspect loop backing storage, and failed to follow partitions to their disk controller.
  - F-06: `network_block()` failed to identify partitions on NVMe-over-Fabrics block devices (e.g. `/dev/nvme1n1p1`), falsely certifying an ext4 filesystem over an NVMe-over-TCP partition as `OK` on a local disk.
- **Falsification Analysis:**
  1. D4 0.24 §16.1 requires:
     > "`OK` only when every storage path under its device is established to end in a recognized local disk (SCSI, SATA or USB, virtio, Xen, IDE, MMC, or NVMe whose controller's transport is PCIe), following partitions to their disk, loop devices to the storage of their backing file and mapped devices to their slaves; `WARN` when any storage under it is a network block device (NBD, RBD, DRBD, iSCSI, NVMe over fabrics, Fibre Channel, or a loop device on network storage); `UNKNOWN` otherwise, including a device kind it does not recognize;"
  2. `tools/hostcheck/upms_hostcheck.py` lines 178–233 completely re-engineers `network_block(h, key)`:
     - **Positive local-leaf criterion:** `"local"` is returned *only* if:
       - The device is a recognized local disk in `LOCAL_DISKS = ("sd", "vd", "xvd", "hd", "mmcblk")`;
       - The device is an NVMe controller namespace with `transport == "pcie"`;
       - The device is a loop device whose backing file's mount is in `LOCAL_FS` and whose underlying storage device resolves to `"local"`;
       - The device is a mapped/composite device (device-mapper, MD array) where `all(r == "local" for r in results)` for all slaves;
       - The device is a partition whose parent disk resolves to `"local"`.
       Any other device kind (e.g. `weird0`, RAM disks, AoE, unknown virtual disks) falls through to `UNKNOWN`.
     - **Partition traversal:** If `/sys/dev/block/<key>/partition` is a file, the parent disk's device number is read from `dirname(real) + "/dev"` via `unroot()`, and `network_block()` recurses on the containing disk.
     - **NVMe-oF detection:** Real sysfs paths containing `"nvme-fabrics"` return `"network"`. Furthermore, NVMe namespaces check `/device/transport`; transports in `("tcp", "rdma", "fc")` return `"network"`, while unrecognized transports return `UNKNOWN`.
     - **Fibre Channel detection:** Sysfs paths containing `"/rport-"` return `"network"`.
     - **Loop backing file inspection:** `/sys/dev/block/<key>/loop/backing_file` is read. Backing files residing on `NETWORK_FS` or `FUSE` return `"network"`. Backing files on `LOCAL_FS` recurse into `network_block()` for the backing file's underlying block device. Deleted backing files return `UNKNOWN`.
  3. Tests `test_nvme_partition_follows_its_disk`, `test_fabric_and_san_paths_warn`, `test_loop_device_follows_its_backing_file`, and `test_local_disks_and_unknown_kinds` test these cases comprehensively. Mutants 44 through 49 discriminate each condition.
- **Verdict:** **CLOSED (Repaired without new defect).**

### R27-03: Longest-Prefix Mutant Return Shape
- **Finding:** The mutant named `longest prefix, first wins` returned a 2-tuple `(e[2], e[3])`, causing an unpacking exception (`ValueError: not enough values to unpack`) rather than testing mount-selection logic.
- **Falsification Analysis:**
  1. In `tools/hostcheck/mutants.py` line 38, the mutant replacement is:
     ```python
     return max(((e[2], e[3], e[4]) for e in ents if real == e[2] or real.startswith(e[2].rstrip("/") + "/")), key=lambda x: len(x[0]))
     ```
  2. The return value is now a 3-tuple `(mount_point, fstype, devkey)`, preserving the signature of `mount_of()`.
  3. In `probes/gate0/results/hostcheck_mutants_2026-11-06.md` lines 36–38, the mutant fails cleanly inside behavioral test bodies with `AssertionError` in `test_ambiguous_or_malformed_table_unknown`, `test_ambiguous_stack_unknown`, `test_ancestor_overmount_hides_descendant`, and `test_stacked_mount_visible_one`. Both differential reruns run cleanly.
- **Verdict:** **CLOSED (Repaired without new defect).**

### R27-04: Test Fixture Environment Variable Isolation
- **Finding:** `FakeHost.setUp` constructed `Host` without an explicit `env`, causing test fixtures to inherit outer environment variables (such as `CODEX_HOME` and `CLAUDE_CONFIG_DIR`) from the host environment.
- **Falsification Analysis:**
  1. In `tools/hostcheck/test_upms_hostcheck.py` line 17, `FakeHost.setUp` now initializes:
     ```python
     self.h = hc.Host(self.root, home=self.home, system="Linux", devnodes=self.nodes, env={})
     ```
  2. In `tools/hostcheck/mutants.py` lines 101–104, `mutants.py` sets `OUTER["CODEX_HOME"]` and `OUTER["CLAUDE_CONFIG_DIR"]` pointing to temporary directories holding records for *all* runs. If any unit test fixture had leaked environment variables from the outer process, the control baseline would have failed.
  3. The control baseline completed all 128 tests cleanly.
  4. Test `test_relocated_and_antigravity_records_warn` explicitly supplies relocated environment variables in its own scoped `Host` instance, verifying relocation detection in isolation.
- **Verdict:** **CLOSED (Repaired without new defect).**

### F-07: `tools/hostcheck/README.md` Documentation Drift
- **Finding:** `tools/hostcheck/README.md` asserted that user crash dumps and unconfigured hibernation were `INFO`, and omitted Antigravity and relocated client roots.
- **Falsification Analysis:**
  1. `tools/hostcheck/README.md` lines 15–20 now correctly reflects D-145 and D-146:
     - `hibernation`: `WARN` when offered with no kernel destination and unencrypted swap is active;
     - `crash-dumps`: `WARN` when user crash dumps are kept; `INFO` when apport is disabled or systemd-coredump sets both `Storage=none` and `ProcessSizeMax=0` in its effective `[Coredump]` configuration (D-146);
     - `data-directory`: details network block devices, local disks, and loop-on-network detection;
     - `external-clients`: explicitly lists Codex, OMP, Claude Code, Antigravity, and `CODEX_HOME` / `CLAUDE_CONFIG_DIR` roots.
- **Verdict:** **CLOSED (Repaired without new defect).**

---

## 4. Falsification of §16.1's Realization in the Checker

Scrutiny of §16.1's realization across all nine checks identified no false reassurance:
1. **Swap:** Non-dm-crypt partitions and swap files are reported as `WARN`; zram without backing device is `OK` (in-memory); zram with backing device is judged by the backing device; malformed rows and headers are reported as `UNKNOWN`.
2. **Hibernation:** When offered with no kernel resume destination, active unencrypted swap causes `WARN` (D-145); unestablished swap encryption causes `UNKNOWN`; encrypted or absent swap reports `INFO`.
3. **Crash Dumps:** User crash-dump handlers that retain dumps report `WARN` (D-145); systemd-coredump with `Storage=none` alone reports `WARN` (D-146); systemd-coredump reports `INFO` only with both `Storage=none` and `ProcessSizeMax=0`; unreadable configuration sources report `UNKNOWN`; kdump reports `WARN` when loaded.
4. **Memory Inspection:** `kernel.yama.ptrace_scope = 0` reports `WARN`; malformed or unreadable settings report `UNKNOWN`; values 1, 2, 3 report `OK`.
5. **Data Directory:** Network filesystems and FUSE filesystems report `WARN`; local filesystems over network block devices (NBD, RBD, DRBD, iSCSI, NVMe-oF, Fibre Channel, loop-on-network) report `WARN`; unestablished or unrecognized devices report `UNKNOWN`; only established local disks report `OK`; stacked and hidden mounts are accurately resolved by mount and parent IDs; cloud synchronization reports `WARN` when sync markers or folder names are present, and `INFO` (not `OK`) when not detected.
6. **Disk Encryption:** Reports `INFO` (optional extra layer under D-143).
7. **External Clients:** Evaluates session storage across Codex, OMP, Claude Code, Antigravity, and relocated roots (`CODEX_HOME`, `CLAUDE_CONFIG_DIR`), reporting `WARN` for each present store.
8. **External Backups & Administrators:** Evaluates local backup tools and sudo/wheel/admin groups in `/etc/passwd` and `/etc/group` without NSS network calls; malformed account tables report `UNKNOWN`.
9. **Supervisor & Deadline Boundary:** Checks execute in an isolated child process; messages exceeding 64 KiB or 64 findings are discarded; acceptance requires decoding and validation to finish before the single deadline; child process is reaped with SIGKILL and collected within grace or detached asynchronously to prevent supervisor stalls; failed start leaves no descriptors open.

---

## 5. Decisions

### Decision on D4 Specification Candidate 0.24: PASS
**Reasons:**
1. Realizes owner decision D-146 in §16.1: requires both `Storage=none` and `ProcessSizeMax=0` in effective `[Coredump]` configuration to classify systemd-coredump as keeping nothing.
2. Formulates local disk verification accurately in §16.1: requires every storage path under a local filesystem device to end in a recognized local disk (SCSI, SATA, USB, virtio, Xen, IDE, MMC, or PCIe NVMe), following partitions, loop devices, and mapped slaves; warns on network block devices; and classifies unrecognized device kinds as `UNKNOWN`.
3. Change history `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md` documents all edits from 0.23 verbatim.

### Decision on Evidence Specification Candidate 1.26: PASS
**Reasons:**
1. HC-1(a) incorporates discriminating fixtures and assertions for D-146, configuration precedence/masking/scoping, storage topology traversal, and environment isolation.
2. The Appendix B lead and C-16.1 rows are reconciled with D4 0.24.
3. Test matrix `tools/hostcheck/TEST_MATRIX.md` maps every source and form to real unit tests.
4. Mutant runner `tools/hostcheck/mutants.py` scores 58 planted mutants, all caught by differential reruns without harness failure, with the longest-prefix mutant repaired (R27-03) and environment isolation enforced (R27-04).

### Decision on the Checker and Its Tests: PASS
**Reasons:**
1. `tools/hostcheck/upms_hostcheck.py` faithfully implements systemd drop-in precedence, lexical ordering, masking, and `[Coredump]` section scoping (R27-01).
2. Faithfully realizes D-146, requiring both `Storage=none` and `ProcessSizeMax=0` (or zero-size variants) to emit `INFO`, otherwise emitting `WARN` naming both settings.
3. Implements strict positive locality verification in `network_block()`, traversing partitions, loop backing files, Fibre Channel SAN paths, and device-mapper/MD slaves, classifying unrecognized or unestablished devices as `UNKNOWN`, avoiding false reassurance (R27-02, F-06).
4. `test_upms_hostcheck.py` isolates fixtures from the execution environment via `env={}` (R27-04), expanding test coverage to 128 tests.
5. `tools/hostcheck/README.md` is fully reconciled with D-145, D-146, and the revised checker behavior (F-07).
6. Control run of 128 tests and 58 planted mutants completed cleanly as recorded in `probes/gate0/results/hostcheck_mutants_2026-11-06.md`.

---

## 6. Status of Pilot Profile Candidate 0.30

`workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_30.md` remains a **Proposal / Candidate**. 

Its diagnostic snapshot in §3.1 correctly matches the run of record (`probes/gate0/results/hostcheck_2026-11-06.json`) with 8 warnings, 0 unknowns, 4 info, and 3 OK findings. However, it cannot be ratified until the secondary physical machine and OpenBao KMS are provisioned, probes P-2, P-3, P-8, and P-10 are executed, and Gate 0 is formally qualified.

---

## 7. Questions for the Owner

1. **Pilot Host Remediation of Active Warnings:**
   The run of record on the pilot host (`probes/gate0/results/hostcheck_2026-11-06.json`) records 8 active warnings:
   - `/swapfile` (unencrypted swap file)
   - Hibernation with active unencrypted swap
   - User crash dumps stored by apport in `/var/crash`
   - Session records across 5 client directories (Codex sessions & archived sessions, OMP, Claude Code, Antigravity)
   In D-144 you stated the intent to turn `/swapfile` off. Do you plan to remediate the host warnings (deactivating `/swapfile`, disabling apport or configuring `enabled=0`, and masking hibernation targets) prior to Gate 0 qualification?
2. **Successor Ratification:**
   With package 1.28 closing all findings from package 1.27 (SC27-D4-01, R27-01 through R27-04, F-06, F-07) and passing independent review, do you direct preparing a formal Owner Ratification record to promote D4 0.24 and Evidence 1.26 to accepted-current authority in place of D4 0.22 and Evidence 1.24?
