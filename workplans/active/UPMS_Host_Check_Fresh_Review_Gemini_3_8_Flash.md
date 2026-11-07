# UPMS Host Confidentiality Check: Fresh Review

- **Model family:** Google family
- **Model name:** Gemini 3.8 Flash (High)
- **Harness:** Antigravity CLI (`agy`)
- **Date:** 6 November 2026

## 1. Review Package and Verification

Every file in the review package was read and inspected in place. SHA-256 digests were computed with `sha256sum` in the working environment and compared against the review request:

| File | SHA-256 (computed) | SHA-256 (request table) | Match |
| --- | --- | --- | --- |
| `AGENTS.md` | `a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb` | `a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb` | Yes |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | Yes |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | Yes |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | Yes |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | Yes |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | Yes |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Yes |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | Yes |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Yes |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | Yes |
| `tools/hostcheck/mutants.py` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` | Yes |
| `tools/hostcheck/README.md` | `0a1b72680b73f33f39d36fe53772d47634160b2afa9d0785f8e855d347c33ca1` | `0a1b72680b73f33f39d36fe53772d47634160b2afa9d0785f8e855d347c33ca1` | Yes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `2c96bc16a58d82fd8ed7bd6e2406400549cd0ad9a102631886dfd502e6ac347a` | `2c96bc16a58d82fd8ed7bd6e2406400549cd0ad9a102631886dfd502e6ac347a` | Yes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0160cce311bd9f83b1807d0b139ff27460aa585bb2ab37228f87396a7b91836b` | `0160cce311bd9f83b1807d0b139ff27460aa585bb2ab37228f87396a7b91836b` | Yes |

### Parts Not Read
- `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` outside §14 (lines 1 to 1269 and 1338 to 1700), as instructed by the review request.
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` outside §§9.6, 16.1, 20, and their bound cross-references.
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` outside §1 (Principles), §4.11 (HC-1), and Appendix B C-16.1 rows.

---

## 2. Serious Challenges

### SERIOUS CHALLENGE SC-01: Evidence 1.24 Appendix B Marks Unexecuted Duties as "Covered" in Direct Violation of Specification Principle 5

- **Owning Domain:** Evidence Specification / D4 Verification
- **Exact Locations:**
  - `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md`, §1 item 5 (line 19) and Appendix B, rows `C-16.1-1`, `C-16.1-1a`, `C-16.1-1b`, `C-16.1-2`, `C-16.1-2a`, `C-16.1-3`, `C-16.1-3a`, `C-16.1-5`, `C-16.1-6` (lines 1088–1109).
  - `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md`, §3 (lines 31–33).
- **Exact Texts Quoted:**
  - Evidence 1.24 §1 item 5:
    > "5. **Every unexecuted case is a blocking gap,** never a pass."
  - Ratification record D4 0.22 / Evidence 1.24 §3:
    > "HC-1's daemon integration, syscall tracer and periodic and status duties remain unexecuted until `upmsd` exists."
  - Appendix B rows (lines 1088–1094, 1106, 1109):
    > `| C-16.1-1 | Host check runs at every start | HC-1(b) | covered | D4 0.22 |`  
    > `| C-16.1-1a | Host check runs every 24 h | HC-1(b) | covered | D4 0.22 |`  
    > `| C-16.1-1b | Host check runs on upms hostcheck | HC-1(b) | covered | D4 0.22 |`  
    > `| C-16.1-2 | Read-only: opens only for reading, writes only its report, starts no other process, changes no setting | HC-1(c) | covered | D4 0.22 |`  
    > `| C-16.1-3 | The checks run in a separate check process; upmsd never waits for it | HC-1(d) | covered | D4 0.22 |`  
    > `| C-16.1-3a | No finding or exit status gates start or service | HC-1(b), HC-1(d) | covered | D4 0.22 |`  
    > `| C-16.1-5 | upms status shows warnings and unknowns; upms hostcheck and --json every finding; new warnings and unknowns noticed once | HC-1(e) | covered | D4 0.22 |`  
    > `| C-16.1-6 | Findings never in an agent-facing result; the log holds only check names and levels | HC-1(e), HC-1(f) | covered | D4 0.22 |`
- **Concrete Counterexample:**
  `upmsd` has not been authored or compiled in this repository. Consequently, HC-1(b) (run at start, after 24 h, on demand), HC-1(c) (the real seccomp/ptrace syscall tracer), HC-1(d) (`upmsd` start latency and service independence from check process), HC-1(e) (`upms status` formatting and single-notice tracking), and HC-1(f) (agent tool surface isolation) have never run.
- **Consequence:**
  Appendix B of Evidence 1.24 certifies nine distinct architectural duties as `covered` when their verifying procedures have not been executed. Under Evidence 1.24 §1 Principle 5, unexecuted duties are strictly "a blocking gap, never a pass". Certifying unexecuted obligations as `covered` produces a materially false qualification record and breaches SSDP 7.2.1 authority rules.
- **Bounded Repair:**
  In `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` Appendix B, change the status of rows `C-16.1-1`, `C-16.1-1a`, `C-16.1-1b`, `C-16.1-2`, `C-16.1-2a`, `C-16.1-3`, `C-16.1-3a`, `C-16.1-5`, and `C-16.1-6` from `covered` to `gap (unexecuted; awaits upmsd)`. Reconcile Section 7 and retain them as blocking gaps until `upmsd` is built and evaluated.

---

### SERIOUS CHALLENGE SC-02: User Crash Dumps and User-Space Hibernation Demoted to INFO, Suppressed from Owner Status Under Decision D-144

- **Owning Domain:** D4 Specification / Architecture / Owner Decision Realization
- **Exact Locations:**
  - `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`, §3 Decision D-144 (lines 29–31).
  - `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md`, §16.1 (table rows for Hibernation and Crash dumps, lines 625–626) and §20 (line 694).
  - `tools/hostcheck/upms_hostcheck.py`, lines 266–268, 294–299.
- **Exact Texts Quoted:**
  - Owner Decision D-144:
    > "**D-144: A host confidentiality check.** UPMS checks, and warns the owner about, host settings outside its authority that can expose what it protects: unencrypted swap (the host's `/swapfile` among them), hibernation images, crash-dump capture, process-memory inspection by other processes of the same user, the data directory on a network or cloud-synchronized file system, and plaintext copies kept by external clients such as the agent runtime's own session records."
  - D4 0.22 §16.1:
    > "Hibernation: ... `INFO` when the kernel offers hibernation but configures no destination, noting that user-space tools may choose one this check does not see; `OK` when the kernel does not offer hibernation"  
    > "Crash dumps: ... the user-process dump handler and its store: `INFO`, since UPMS's own processes are not dumped (§9.6) but other clients' can be"
  - D4 0.22 §20:
    > "`status` (... host-check warnings and unknowns, §16.1)"
- **Concrete Counterexample:**
  1. A host runs with user crash dump capture active (`kernel.core_pattern` piping to `apport` or `systemd-coredump` storing to `/var/crash` or `/var/lib/systemd/coredump` on an unencrypted disk). When an agent client (e.g., Codex or Claude Code) holding plaintext memory releases crashes, its core dump is written unencrypted to disk. `check_core_dumps` emits `INFO`.
  2. The same host offers hibernation (`/sys/power/state` contains `disk`), with `/sys/power/resume` at `"0:0"` and no kernel command-line destination, while an unencrypted `/swapfile` is active. Systemd's `systemd-hibernate.service` dynamically targets active swap or `/swapfile` with resume offsets at sleep time. `check_hibernation` emits `INFO`.
  3. The owner relies on `upms status` during routine project work.
- **Consequence:**
  Because D4 §16.1 assigns `INFO` to user crash dumps and unconfigured-kernel hibernation, and D4 §20 specifies that `upms status` displays only warnings and unknowns, `upms status` shows 0 warnings and 0 unknowns for both settings. The owner is never warned that agent client crash dumps write plaintext memory to disk, nor that closing a laptop lid or invoking systemd hibernation writes all physical memory to unencrypted swap. This directly contradicts owner decision D-144, which explicitly mandated warnings for crash-dump capture and hibernation images.
- **Bounded Repair:**
  1. In D4 §16.1, elevate user-process crash dump capture to `WARN` whenever core dump capture is active for user processes (`core_pattern` piped to handler or writing to disk).
  2. In D4 §16.1, specify that when hibernation is offered by the kernel without a kernel-pinned resume device, if ANY unencrypted swap area (file or partition) is active on the host, the check must report `WARN` identifying that user-space hibernation facilities can write the system image to that unencrypted swap.
  3. Update `upms_hostcheck.py` to match.

---

## 3. Findings

### FINDING F-01 (Severity: CRITICAL): Test Suite Live `/dev` Inspection Crashes on Broken Symlinks, Halting Test Execution and Aborting Mutant Classifier

- **Location:** `tools/hostcheck/test_upms_hostcheck.py`, lines 221–224 (`TestDeviceNodes.test_real_nodes`); `tools/hostcheck/mutants.py`, lines 228–232.
- **Exact Texts Quoted:**
  - `tools/hostcheck/test_upms_hostcheck.py`, line 221:
    ```python
    blk = [os.path.join("/dev", n) for n in os.listdir("/dev") if stat.S_ISBLK(os.stat(os.path.join("/dev", n)).st_mode)] if os.path.isdir("/dev") else []
    ```
  - `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md`, HC-1(a):
    > "(a) ... the tool's unit tests implement these fixtures, as mapped source by source and form by form in `tools/hostcheck/TEST_MATRIX.md` ... and pass; `tools/hostcheck/mutants.py` first passes the unchanged checker through the same package assembly and invocation (the control)..."
- **Concrete Counterexample:**
  On standard Linux distributions (including Ubuntu, Debian, and container sandboxes), `/dev/log` is a symbolic link pointing to `/run/systemd/journal/dev-log`. When systemd-journald is not running in the container or execution namespace, `/dev/log` is a broken symlink (`os.path.islink('/dev/log')` is `True`, `os.path.exists('/dev/log')` is `False`).
  Running `PYTHONPATH=tools/hostcheck python3 -B -m unittest test_upms_hostcheck` encounters `/dev/log` in `os.listdir("/dev")`. Calling `os.stat("/dev/log")` raises:
  ```
  FileNotFoundError: [Errno 2] No such file or directory: '/dev/log'
  ```
- **Consequence:**
  `TestDeviceNodes.test_real_nodes` crashes with an unhandled `FileNotFoundError`. The test suite fails (`FAILED (errors=1)`).
  Consequently, executing `mutants.py` fails immediately at the control baseline (`rc = 2`):
  ```
  HARNESS: the unchanged checker does not pass in the mutant package; no mutant is scored
  ```
  The mutant evaluation cannot even start, and zero mutants are scored. The retained evidence in `probes/gate0/results/hostcheck_mutants_2026-11-06.md` is irreproducible on standard container/sandbox Linux environments.
- **Bounded Repair:**
  In `tools/hostcheck/test_upms_hostcheck.py`, make `TestDeviceNodes` hermetic. Do not traverse the live host's `/dev` directory with raw `os.stat`. Filter with `try ... except OSError:` or use `os.lstat`, or test `devnum` using mock filesystem nodes inside `FakeHost`:
  ```python
  blk = []
  if os.path.isdir("/dev"):
      for n in os.listdir("/dev"):
          p = os.path.join("/dev", n)
          try:
              st = os.stat(p)
              if stat.S_ISBLK(st.st_mode):
                  blk.append(p)
          except OSError:
              continue
  ```

---

### FINDING F-02 (Severity: MAJOR): Rigid Field-Count in `/proc/self/mountinfo` Rejects Valid Linux Mounts with Empty Source, Causing Spurious UNKNOWN Findings

- **Location:** `tools/hostcheck/upms_hostcheck.py`, lines 359–363 (`mount_of`).
- **Exact Texts Quoted:**
  - `tools/hostcheck/upms_hostcheck.py`, lines 359–363:
    ```python
    left, right = l.split(" - ", 1)
    parts, rparts = left.split(), right.split()
    if len(parts) < 6 or len(rparts) != 3 or not parts[0].isdigit() or not parts[1].isdigit() or not is_devkey(parts[2]) or not parts[4].startswith("/"):
        return "the mount table is not in the expected form"
    ```
  - `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md`, §16.1:
    > "A table is accepted only whole: a truncated header, or any row that cannot be parsed (each row must have exactly its expected fields, with numbers where numbers belong), makes the result `UNKNOWN`"
- **Concrete Counterexample:**
  Under the Linux kernel (`fs/namespace.c`), when a filesystem has an empty mount source (standard for root `tmpfs` mounts in containers and sandboxes), the kernel formats field 10 as an empty string. The resulting line in `/proc/self/mountinfo` is:
  ```text
  12188 12087 0:137 / / ro,relatime - tmpfs  rw,uid=1000,gid=1000,inode64
  ```
  Notice the two consecutive spaces between `tmpfs` and `rw,...`.
  When `right.split()` is executed without arguments, Python groups consecutive whitespace characters into a single delimiter, producing a two-element list: `['tmpfs', 'rw,uid=1000,gid=1000,inode64']`.
  Because `len(rparts)` is 2 instead of 3, `mount_of` declares `"the mount table is not in the expected form"`.
- **Consequence:**
  On standard Linux container environments (such as the evaluation sandbox), running `python3 -B tools/hostcheck/upms_hostcheck.py --data-dir .` reports:
  ```text
  UNKNOWN data-directory     The file system of . could not be established: the mount table is not in the expected form
  UNKNOWN disk-encryption    Whether the data directory's disk is encrypted could not be established
  ```
  The checker completely fails to establish the file system type or disk encryption status for the data directory, falsely declaring the kernel mount table invalid.
- **Bounded Repair:**
  Split `right` on a single space (`right.split(" ", 2)`), or parse empty mount source fields appropriately according to the Linux kernel specification:
  ```python
  rparts = right.split(" ", 2)
  if len(rparts) != 3:
      return "the mount table is not in the expected form"
  ents.append((int(parts[0]), int(parts[1]), decode_mountinfo(parts[4]), rparts[0]))
  ```

---

### FINDING F-03 (Severity: MAJOR): Data Directory Check Ignores Network Block Devices Underlying "Local" Filesystems

- **Location:** `tools/hostcheck/upms_hostcheck.py`, lines 410–411 (`check_data_dir`); `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md`, §16.1 table.
- **Exact Texts Quoted:**
  - `tools/hostcheck/upms_hostcheck.py`, lines 410–411:
    ```python
    elif fstype in LOCAL_FS:
        out.append(finding("data-directory", OK, "%s is on a local %s file system (%s)" % (data_dir, fstype, mnt)))
    ```
  - `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md`, §16.1 table:
    > "Data directory: Judged by the mount visible at its fully resolved path: `WARN` on a network file system or any user-space file system ... `OK` on a recognized local kernel file system;"
- **Concrete Counterexample:**
  An operator deploys the UPMS data directory on an `ext4` or `xfs` filesystem created on a Network Block Device (`/dev/nbd0`), an unencrypted iSCSI LUN (`/dev/sdb`), or a Ceph RBD volume (`/dev/rbd0`).
- **Consequence:**
  `mount_of` inspects `/proc/self/mountinfo`, observes `fstype == "ext4"`, and matches `fstype in LOCAL_FS`. The checker reports:
  `OK: <data_dir> is on a local ext4 file system`
  This is a false reassurance: while the VFS driver is local kernel ext4, the storage blocks travel unencrypted over the network, exposing access patterns, sizes, and raw data to network eavesdroppers.
- **Bounded Repair:**
  When `fstype in LOCAL_FS`, resolve the underlying block device device-number (`parts[2]` from `mountinfo`). If the major number corresponds to NBD, RBD, or an unencrypted remote transport, or cannot be resolved, report `WARN` or `UNKNOWN` rather than `OK`.

---

### FINDING F-04 (Severity: MINOR): Unclosed File Descriptor in Test Polling Loop

- **Location:** `tools/hostcheck/test_upms_hostcheck.py`, line 774 (`TestRun.test_reaper_start_failure_keeps_report`).
- **Exact Texts Quoted:**
  - `tools/hostcheck/test_upms_hostcheck.py`, line 774:
    ```python
    if open("/proc/%d/stat" % pid).read().split(") ")[1][0] == "Z":
        break
    ```
- **Concrete Counterexample:**
  During test execution under Python 3.10+, the loop executes up to 50 iterations opening `/proc/%d/stat` without closing the file.
- **Consequence:**
  Python emits `ResourceWarning: unclosed file <_io.TextIOWrapper name='/proc/.../stat'>`.
- **Bounded Repair:**
  Use a context manager:
  ```python
  with open("/proc/%d/stat" % pid) as f:
      if f.read().split(") ")[1][0] == "Z":
          break
  ```

---

### FINDING F-05 (Severity: MINOR): Hardcoded Client Paths Omit Common Agent Runtimes and Environment Variable Overrides

- **Location:** `tools/hostcheck/upms_hostcheck.py`, line 38 (`CLIENT_RECORDS`); `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md`, §16.1.
- **Exact Texts Quoted:**
  - `tools/hostcheck/upms_hostcheck.py`, line 38:
    ```python
    CLIENT_RECORDS = [(".codex/sessions", "Codex"), (".codex/archived_sessions", "Codex"), (".omp/agent/sessions", "OMP"), (".claude/projects", "Claude Code")]
    ```
- **Concrete Counterexample:**
  1. An operator configures Codex with custom storage `CODEX_HOME=/opt/codex/sessions`, or Claude Code with `CLAUDE_CONFIG_DIR`.
  2. An operator uses Antigravity (`agy`), which stores transcripts in `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`.
- **Consequence:**
  If `--client-records` is not manually supplied on every CLI invocation, the checker inspects only the default home directory paths, finds nothing, and emits:
  `INFO: No session records of the known agent runtimes were found`
  The owner receives false reassurance that client session records are absent or inactive.
- **Bounded Repair:**
  Inspect `os.environ.get("CODEX_HOME")` and `os.environ.get("CLAUDE_CONFIG_DIR")`, and add Antigravity (`~/.gemini/antigravity-cli/brain`) to the default client inspection paths.

---

## 4. Decisions

### Decision on D4 0.22 §16.1: NO-PASS
**Reasons:**
1. **Contradiction with Owner Decision D-144:** D-144 explicitly mandated warning the owner regarding crash-dump capture and hibernation images. D4 §16.1 demoted user crash dumps to `INFO` on the pretext that UPMS processes are non-dumpable, ignoring that agent clients holding released memory are dumpable. Combined with D4 §20 (which limits `upms status` to warnings and unknowns), this suppresses crash-dump capture and user-space hibernation risks from routine operational visibility (Serious Challenge SC-02).
2. **False Reassurance on Network Block Devices:** D4 §16.1's rule defining local filesystems purely by VFS type gives an `OK` verdict to filesystems mounted on unencrypted Network Block Devices (NBD/iSCSI/RBD) (Finding F-03).

### Decision on Evidence 1.24 HC-1: NO-PASS
**Reasons:**
1. **Direct Violation of Principle 5:** Evidence 1.24 §1 Principle 5 establishes that every unexecuted case is a blocking gap. Yet Appendix B marks nine `C-16.1` rows requiring `upmsd` as `covered`, when ratification record 0.22 confirms that daemon integration, the syscall tracer, and status duties remain unexecuted (Serious Challenge SC-01).
2. **Test Suite Failure and Blocked Mutant Runner:** HC-1(a) asserts that unit tests pass and that `mutants.py` scores 38 caught mutants. In reality, `test_real_nodes` crashes on standard Linux hosts where `/dev/log` is a broken symlink, causing `mutants.py` to abort immediately with exit code 2 and zero mutants scored (Finding F-01).

### Decision on the Checker and Its Tests: NO-PASS
**Reasons:**
1. **Broken Test Suite:** `tools/hostcheck/test_upms_hostcheck.py` is non-hermetic, directly scanning live `/dev` entries and crashing with `FileNotFoundError` on standard container/sandbox Linux systems (Finding F-01).
2. **Defective Mutant Harness:** `tools/hostcheck/mutants.py` cannot execute its control baseline and aborts immediately without scoring mutants on standard Linux environments (Finding F-01).
3. **Flawed Mountinfo Parsing:** `tools/hostcheck/upms_hostcheck.py` fails on valid Linux mounts with empty mount sources, producing spurious `UNKNOWN` findings for the data directory and disk encryption (Finding F-02).

---

## 5. Questions for the Owner

1. **User Crash Dumps under D-144:** In D-144 you directed the creation of a checker that "warns the user regarding /swapfile and any other system settings that may compromise confidentiality". Did you intend for user crash-dump handlers (such as apport and systemd-coredump, which capture memory from external agent runtimes holding memory released by UPMS) to be reported as `WARN` and displayed in `upms status`, or do you approve Claude's demotion of user crash dumps to `INFO`?
2. **User-Space Hibernation:** On modern systemd systems where `/sys/power/resume` is `0:0`, systemd dynamically hibernates to an active swap partition or swapfile. If an unencrypted swapfile is present, should hibernation be flagged as `WARN` rather than `INFO`?
3. **Appendix B Verification Gate Integrity:** Do you require Appendix B of Evidence 1.24 to adhere strictly to Principle 5 (marking unexecuted `upmsd` duties as `gap` rather than `covered`), or do you grant a temporary waiver for Gate 0 pre-implementation?

---

## 6. Deductions and Limitations

### Deductions from Source and Executed Code
- Verified all 14 SHA-256 digests against the package specification.
- Confirmed that `upms_hostcheck.py` performs no writes, creates no bytecode caches, and spawns only its designated check child process.
- Executed unit tests and reproduced the `FileNotFoundError` in `test_real_nodes` caused by dangling `/dev/log`.
- Executed `mutants.py` and reproduced the harness failure abort at exit code 2.
- Verified `/proc/self/mountinfo` parsing behavior against real Linux kernel outputs, identifying the whitespace collapse bug in `mount_of()`.

### Limitations (What Could Not Be Established)
- Live behavior of the check inside `upmsd` (the daemon, periodic 24 h timer, direct-entry single notice, and MCP isolation) could not be tested, as `upmsd` is not yet implemented.
- The seccomp syscall tracer described in HC-1(c) could not be run because it is specified only as part of `upmsd`.
