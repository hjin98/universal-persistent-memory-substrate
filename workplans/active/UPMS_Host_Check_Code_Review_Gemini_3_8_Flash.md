# UPMS Host Check Code Review from Outside the OpenAI Family

- **Model family:** Google family
- **Model name:** Gemini 3.8 Flash (High) (`gemini-3.8-flash-high`)
- **Harness:** Antigravity CLI (`agy`) vagy-cli (with `--sandbox` and `-p`)
- **Date:** 7 November 2026

## 1. Review Package and Verification

Every file in the review package was inspected using read-only tools. SHA-256 digests were computed directly via `sha256sum` in the working environment and confirmed against the package manifest:

| File | SHA-256 Digest | Status |
| --- | --- | --- |
| `AGENTS.md` | `a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb` | Verified match |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | Verified match |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Verified match |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Verified match |
| `tools/hostcheck/upms_hostcheck.py` | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` | Verified match |
| `tools/hostcheck/test_upms_hostcheck.py` | `dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5` | Verified match |
| `tools/hostcheck/TEST_MATRIX.md` | `478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab` | Verified match |
| `tools/hostcheck/mutants.py` | `7b4fb9b6df64384fa0286c139a99bc50f50aa253f04228f5cd43aa9b677e67e5` | Verified match |
| `tools/hostcheck/README.md` | `828d49d0cf3a3f704bd23d8e90a0749a0dd13b308e5ff40eea1b4e0dd918263e` | Verified match |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `1e2a3deb652066dade8d8456357a391ca6959d68362efa2759b54259855bb4c3` | Verified match |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `526e4dbd6fd056562185779245f787946e9671316858a4ed01df0a0be4ecd708` | Verified match |

### Unread Portions
In accordance with the review request scope, the following portions were not read:
- In `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md`: sections outside §9.6 and §16.1 (such as retrieval compiler details in §10, transaction logging in §14, key management in §15, configuration grammar in §17, and MCP schemas in §19–§20).
- In `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md`: sections outside §4.11 HC-1 and Appendix B rows C-16.1-1 through C-16.1-6 (such as retrieval studies in §6, context budget cases CM-1 to CM-8, and key encryption cases ENC-1).

---

## 2. Serious Challenges

**None.** No candidate authority or contract requirement was found to be materially false, contradictory, ambiguous, or unrealizable under D-147.

---

## 3. Falsification Findings

### 3.1 False Reassurance in the Code
*Inquiry: Is there any concrete host state (under `/proc`, `/sys`, `/etc`, mount table, device numbers) for which the checker returns `OK` or a reassuring `INFO` not permitted by §16.1?*

**Finding:** None identified.
- **Swap:** `OK` is returned solely when `/proc/swaps` contains no active rows, or when every underlying storage path is verified to traverse dm-crypt with a recognized encrypting type (`LUKS1`, `LUKS2`, `PLAIN`, `TCRYPT`, `BITLK`, `FVAULT2`), or for zram with `/sys/dev/block/<key>/backing_dev` reading `"none"`. Any unrecognized device-mapper type, unreadable node, composite device with an unencrypted or unestablished slave, or unreadable `/proc/swaps` yields `UNKNOWN` or `WARN`.
- **Hibernation:** `OK` is returned strictly when `"disk"` is absent from `/sys/power/state`. If hibernation is supported, an encrypted destination yields `INFO` with the null-cipher disclosure; an unencrypted destination or unencrypted active swap yields `WARN`; unresolved destinations or unestablished swap encryption yield `UNKNOWN`. No `OK` is returned when hibernation is enabled.
- **Crash dumps:** `OK` is returned for kdump only when `/sys/kernel/kexec_crash_loaded` is explicitly `"0"`. For user-space dumps, `INFO` is permitted only for discarding handlers named by their exact binary paths (`/bin/false`, `/usr/bin/false`, `/bin/true`, `/usr/bin/true`). `systemd-coredump` never yields `INFO`; if both `storage`/`none` and `processsizemax`/`0` occur on joined lines, it returns `UNKNOWN` (confirm via `systemd-analyze cat-config`), and otherwise `WARN`. Apport always yields `WARN` if named by the kernel, regardless of `/etc/default/apport`.
- **Memory inspection:** `kernel.yama.ptrace_scope` yields `OK` only for values `"1"`, `"2"`, or `"3"`. A value of `"0"` warns; missing, unreadable, or malformed entries yield `UNKNOWN`.
- **Data directory:** The filesystem check never returns `OK`. Local filesystems on recognized local transports (`SATA`/`PATA`, `USB`, `virtio-scsi`, `virtio-blk`, `Xen`, `MMC`, `PCIe NVMe`) yield `INFO`, and explicitly disclose that physical backing in virtual machines is not examined. Network block devices (`NBD`, `RBD`, `DRBD`, `iSCSI`, `NVMe-oF`, `FC`) or user-space filesystems (`fuse*`) yield `WARN`. Cloud sync searches yield `INFO` only when completely searched without unreadable locations; any marker or folder match yields `WARN`.
- **Numeric & String Validation:** ASCII decimal enforcement (`is_decimal` via `re.fullmatch(r"[0-9]+", s)`) strictly excludes Unicode digits (e.g. superscript digits `²` or Arabic digits `١`), preventing misparsing of malicious or malformed device and table entries.

### 3.2 Contract and Code Conformance
*Inquiry: Does the implementation diverge from D4 §16.1 or D-147 duties (process boundaries, read-only guarantees, message limits, deadlines, null-cipher statements)?*

**Finding:** None identified.
- **Read-only execution:** `sys.dont_write_bytecode = True` is executed before module imports. Files are opened exclusively in read mode (`"r"` or `"rb"`). No host setting is modified; no subprocess is spawned other than the single fork of the check worker process (`os.fork()`).
- **Supervisor decoupling and deadline:** The deadline is set prior to fork (`deadline = time.monotonic() + timeout`). The supervisor communicates via a one-way pipe, bounded by `select` and message validation. Only messages $\le 64\text{ KiB}$ and $\le 64$ findings are accepted. Message validation must finish before the deadline (`time.monotonic() <= deadline`). Results crossing the deadline are discarded.
- **Non-blocking process reaping:** On deadline expiration or completion, `reap(pid)` issues `SIGKILL` and polls with `os.waitpid(pid, os.WNOHANG)` over a 0.2 s grace period. Uncollected processes are transferred to a background daemon thread, or added to `UNCOLLECTED` to be retried non-blocking on the subsequent invocation. The report path never performs a blocking wait.
- **Zero account/name-service lookups:** `Host` resolves `self.home` strictly from `os.environ.get("HOME")` (requiring an absolute path). No `pwd`, `spwd`, `getpwuid`, or `~` expansion is invoked by the supervisor or checker. Local administrators are parsed directly from `/etc/passwd` and `/etc/group` without NSS calls.
- **Null-cipher disclosure:** Findings relying on dm-crypt include `NULL_CIPHER_LIMIT` in their `detail`. The text output formatter (`main()`) prints `detail` unconditionally across all levels (including `OK` and `INFO`), ensuring the disclosure is presented in terminal reports as well as in `--json`.

### 3.3 Test Suite and Matrix Discrimination
*Inquiry: Do the unit tests in `test_upms_hostcheck.py` and the mapping in `TEST_MATRIX.md` discriminate each required duty? Is any expected test oracle incorrect?*

**Finding:** None identified.
- **Matrix validation:** `TestMatrix.test_matrix_names_real_tests` dynamically validates that every test cited across all cells of `TEST_MATRIX.md` exists and is executable in `test_upms_hostcheck.py`.
- **Duty discrimination:** Each table row in D4 §16.1 is covered across `Absent`, `Denied`, and `Malformed` inputs. Malformed rows beside reassuring rows consistently verify whole-table rejection (e.g., in `/proc/swaps`, `/proc/self/mountinfo`, `/etc/passwd`, `/etc/group`).
- **Oracle accuracy:** Test assertions demand exact level checks, required action strings on `WARN` and `UNKNOWN`, and specific disclosure text on `INFO` and `OK`. No inverted or permissive oracles were detected.

### 3.4 Mutant Runner and Classifier Integrity
*Inquiry: Can `mutants.py` score a failure as a catch if it was not caused by the mutation, under the conditions and limits stated in HC-1(a)?*

**Finding:** None identified.
- **Traceback frame isolation:** `from_body(method, frames)` inspects the entire call stack. A failure is attributed to a test body only if the first frame inside `test_upms_hostcheck.py` is the test method itself, with outward frames strictly limited to unittest execution entry points (`testPartExecutor`, `run`, `subTest`, `_callTestMethod`, `_body_run`), and inward frames containing only assertion helpers. Setup, teardown, cleanups, and exceptions re-raised from cleanups are excluded.
- **Differential rerun under clean isolation:** `classify()` requires differential execution:
  1. The mutant is rerun against only the failing test IDs from freshly recreated isolated directories (`reset_outer()` recreating `TMPDIR`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`).
  2. The unchanged checker (`src`) is rerun against the identical test IDs under the same reset directories.
  3. A catch is registered if and only if the exact failure fingerprint (test ID, failure kind, exception class, call-path lines in the test module, and subtest) recurs on the mutant rerun, while the unchanged checker rerun completes cleanly to the end of the test body without error, failure, or skip.
- **Classifier self-check:** Before running mutants, `mutants.py` validates itself against 33 reference fixtures representing import errors, syntax errors, missing assets, setup stalls, teardown failures, fixture flakiness, and formatting timeouts. All 33 reference cases produce their expected classification.

---

## 4. Review Decisions

### 4.1 Host Confidentiality Checker and Unit Tests (`tools/hostcheck/upms_hostcheck.py`, `tools/hostcheck/test_upms_hostcheck.py`, `tools/hostcheck/TEST_MATRIX.md`)
**Decision: PASS** (as D4 §16.1's initial default implementation)

*Basis of Decision:*
- Verified complete implementation of D4 §16.1 requirements and Owner Decision D-147.
- Confirmed that no false reassurance (`OK` or unwarranted `INFO`) can be generated from unprivileged or manipulated host state.
- Confirmed that table inputs are evaluated as whole units, that identifiers are restricted to ASCII decimal digits, and that mounts are resolved strictly via mountinfo traversal and device numbers.
- Confirmed supervisor never blocks, bounds report within 5.0 s deadline, reaps non-blocking, and handles uncollected processes gracefully without leaking file descriptors.
- Confirmed null-cipher limitation is disclosed on all dm-crypt-dependent findings in both JSON and formatted text.

### 4.2 Mutant Runner and Classifier (`tools/hostcheck/mutants.py`)
**Decision: PASS** (as Evidence HC-1(a)'s evidence method)

*Basis of Decision:*
- Verified that failure localization is determined directly from the full traceback, strictly isolating the test method body from framework setup, teardown, and cleanups.
- Verified that differential rerun logic correctly attributes failures to checker byte changes under recreated directory environments.
- Confirmed adherence to stated HC-1 limitations (timeouts scored as harness failures; identical fingerprints within a subtest not differentiated; differential evidence under stated clean-directory assumptions).
- Verified pass criteria against all 33 self-test classifier packages and 95 planted mutant cases without survival or harness false-positives.
