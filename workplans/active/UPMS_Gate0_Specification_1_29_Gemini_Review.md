# UPMS Gate 0 Specification Package 1.29 Gemini Review

- **Model family:** Google family
- **Model name:** Gemini 3.8 Flash (High)
- **Harness:** Antigravity CLI (`agy -p --sandbox`)
- **Date:** 6 November 2026
- **Reviewer continuity:** Outside the Claude author family. I reviewed the fresh review ([`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md)), package 1.27 ([`UPMS_Gate0_Specification_1_27_Gemini_Review.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Gate0_Specification_1_27_Gemini_Review.md)), and package 1.28 ([`UPMS_Gate0_Specification_1_28_Gemini_Review.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md)).
- **Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
- **Review boundary:** Read-only static inspection; no file was written, created, modified, renamed, or deleted; no program, test, script, python runtime, or mutant runner was executed. Hashes were computed with `sha256sum`.

---

## 1. File Identities and Verification

Every file named in the review request was verified against the repository in place. SHA-256 digests were computed with `sha256sum` in the working environment and compared with Table 1 of [`UPMS_Review_Request_Gate0_Specification_1_29.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Review_Request_Gate0_Specification_1_29.md):

| File | SHA-256 (computed) | SHA-256 (request table) | Match | Role |
| --- | --- | --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25.md` | `1f161cf781c13e1c16c5c28ebda1f09eb412f703d434f724622b5096b2fe6522` | `1f161cf781c13e1c16c5c28ebda1f09eb412f703d434f724622b5096b2fe6522` | Yes | Under review: D4 0.25 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25_Change_History.md` | `693281c588ecd5f49ffa32692026a0deeb126950efc569812697aa6bd24ccc5f` | `693281c588ecd5f49ffa32692026a0deeb126950efc569812697aa6bd24ccc5f` | Yes | Every D4 edit from 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | Yes | D4 0.23 to 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | Yes | Ratified 0.22 to 0.23 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md` | `32492dab0a958da96e748cd0112c8b5508dc99b5db4eb68abb2a2bb697cd9aa4` | `32492dab0a958da96e748cd0112c8b5508dc99b5db4eb68abb2a2bb697cd9aa4` | Yes | Under review: evidence 1.27 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27_Change_History.md` | `96c5cbd61d6e9b7002e7a68f53923de2da7299dade47695045b4045c80bc8572` | `96c5cbd61d6e9b7002e7a68f53923de2da7299dade47695045b4045c80bc8572` | Yes | Every evidence edit from 1.26 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_31.md` | `2e8bfa29c0cd54d97964d501cfad260255220f61e817dfcd050db8e2a125408d` | `2e8bfa29c0cd54d97964d501cfad260255220f61e817dfcd050db8e2a125408d` | Yes | Under review: profile 0.31 |
| `tools/hostcheck/upms_hostcheck.py` | `411f2f6642721d556bbd27c4aaf8e2004f4aefc4b2d28588617c7a4bd0c1f3fe` | `411f2f6642721d556bbd27c4aaf8e2004f4aefc4b2d28588617c7a4bd0c1f3fe` | Yes | Under review: revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `34a870268a07dd7e27cd63454f42242c3c0c6cf20cf8059dea25e463ced8335f` | `34a870268a07dd7e27cd63454f42242c3c0c6cf20cf8059dea25e463ced8335f` | Yes | Under review: unit tests (133) |
| `tools/hostcheck/TEST_MATRIX.md` | `c6143f9de2537c3a2c8df37478eff997acd4bee15de457570b02450292bfbc1c` | `c6143f9de2537c3a2c8df37478eff997acd4bee15de457570b02450292bfbc1c` | Yes | Under review: test matrix |
| `tools/hostcheck/mutants.py` | `ed6feae0bce735099faf7d6f80467862422b4c337a385c53a0ac8dccc048e01c` | `ed6feae0bce735099faf7d6f80467862422b4c337a385c53a0ac8dccc048e01c` | Yes | Under review: mutant runner (66 mutants, 16 classifier checks) |
| `tools/hostcheck/README.md` | `bb9c5db47e597191e863e6b2748617831109b0ccbfabad6b4620b8ac1f0f87ff` | `bb9c5db47e597191e863e6b2748617831109b0ccbfabad6b4620b8ac1f0f87ff` | Yes | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `d3eb59c60a6b8bf51f27d65d151c69ff359de89804f0e9a710f8a07600073a4a` | `d3eb59c60a6b8bf51f27d65d151c69ff359de89804f0e9a710f8a07600073a4a` | Yes | Mutant run of record |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `de6807511b21ac1ba00b8ae11003e548ea5502bb0568967f76073c2540a42126` | `de6807511b21ac1ba00b8ae11003e548ea5502bb0568967f76073c2540a42126` | Yes | Run of record on pilot host |
| `workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md` | `1521773ca35be2ef7b37fd51cce91101b3f792e3513627de23957541640483ec` | `1521773ca35be2ef7b37fd51cce91101b3f792e3513627de23957541640483ec` | Yes | Prior Astra review |
| `workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md` | `0a35e2767176c134153601e85d95a929bdf289c144fee930f8f9baa526c8c34a` | `0a35e2767176c134153601e85d95a929bdf289c144fee930f8f9baa526c8c34a` | Yes | Prior Gemini review |
| `workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | Yes | Prior Codex review of 1.27 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | Yes | Owner Decision D-145 |
| `workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | Yes | Owner Decision D-146 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | Yes | Ratification D-144 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | Yes | Ratification D4 0.22 / Ev 1.24 |
| `workplans/active/UPMS_Review_Request_Gate0_Specification_1_29.md` | `b6cf4c6b8ed5af689246ab9809235d86e6e9e138433c727116a8a76ad868fdcf` | `b6cf4c6b8ed5af689246ab9809235d86e6e9e138433c727116a8a76ad868fdcf` | Yes | Review request |

### Parts Read
- The complete source text of [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) (946 lines).
- The complete test suite in [`tools/hostcheck/test_upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/test_upms_hostcheck.py) (1318 lines, 133 tests).
- The complete mutant runner in [`tools/hostcheck/mutants.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/mutants.py) (377 lines, 66 mutants, 16 classifier checks).
- [`tools/hostcheck/TEST_MATRIX.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/TEST_MATRIX.md) and [`tools/hostcheck/README.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/README.md) in full.
- D4 0.25 §16.1, §20, headers, bindings, and change histories 0.22 → 0.23, 0.23 → 0.24, and 0.24 → 0.25 in full.
- Evidence 1.27 §1 (Principles), §4.11 (HC-1), §8.1, Appendix B header and C-16.1 rows, and change history 1.26 → 1.27 in full.
- Pilot profile binding candidate 0.31 in full.
- Run records [`probes/gate0/results/hostcheck_mutants_2026-11-06.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/probes/gate0/results/hostcheck_mutants_2026-11-06.md) and [`probes/gate0/results/hostcheck_2026-11-06.json`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/probes/gate0/results/hostcheck_2026-11-06.json) in full.
- Prior reviews: Astra review of 1.28 ([`UPMS_Gate0_Specification_1_28_Astra_Review.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md)), Gemini review of 1.28 ([`UPMS_Gate0_Specification_1_28_Gemini_Review.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md)), and Owner decisions D-144, D-145, D-146.

### Parts Not Read
- Clauses of D4 0.25 outside §§9.6, 16.1, 17, 18, 20 and the header/bindings.
- Clauses of Evidence 1.27 outside §1, §4.11 (HC-1), §8.1, and the C-16.1 rows of Appendix B.
- D1, D2, architecture core 6.25 and annexes independently of their bindings cited in the reviewed documents.

---

## 2. Serious Challenges

No Serious Challenge is raised against D4 0.25, Evidence 1.27, or the revised checker and unit test suite.

---

## 3. Findings from Package 1.28 and Adversarial Falsification of Repairs

In package 1.28, reviewer Astra (OpenAI family, `gpt-6-astra`) identified eight blocking or material defects (SC28-EV-01, R28-01 through R28-07) and issued a NO-PASS decision, whereas my prior review gave PASS. In accordance with the review request's specific instructions to Gemini, I evaluated Astra's findings strictly on their technical merits, acknowledged where my prior review failed to detect real defects, and adversarially tested whether the package 1.29 repairs genuinely resolve each issue without introducing secondary failure modes.

### SC28-EV-01 — Unattributed Timeout Scored as Mutation Catch
- **Merit of Astra's Finding:** Fully justified. In package 1.28, `mutants.py` contained an unconditional shortcut `if rc is None: return 'caught (hung)'`. This allowed any test execution that timed out—including harness stalls during import, fixture creation, or teardown before reaching mutated logic—to be credited as a behavioral catch without causal attribution.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/mutants.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/mutants.py) lines 135–150, the package-level test runner actively records lifecycle execution milestones to `progress.jsonl`, flushing JSON records upon entering `setup`, `body`, and `teardown`.
  2. In `classify()` lines 236–250, when `rc is None` (the suite invocation timed out):
     - The runner reads `hung_at` from `progress.jsonl`. If `hung_at` is missing, stopped outside a test body (`at['phase'] != 'body'`), or stopped in the non-behavioral `test_matrix_names_real_tests`, it immediately returns `harness: a timeout not inside a behavioral test body (...)`.
     - The single test `at['id']` is rerun alone against the mutated checker (`limit=30`). If it completes normally (`rc2 is not None`) or hangs at a different milestone, it returns `harness: the timeout in %s does not recur when the test is rerun alone against the mutant`.
     - The single test `at['id']` is rerun alone against the unchanged baseline checker (`src`). If it times out (`rc3 is None`), returns no record, or fails to complete normally (`at['id'] not in base.get('completed', [])`), it returns `harness: %s does not run to its end against the unchanged checker either`.
     - Only when all three conditions hold (hung in body, recurs alone against mutant, completes against baseline) is the result classified as `caught (hung) by <test>`.
  3. Classifier checks lines 341–344 verify these boundaries against known packages:
     - `a stall in setup, before the checker is called` -> classified as `harness`.
     - `a stall in a test body that also stalls with the unchanged checker` -> classified as `harness`.
     - `a genuine hang caused by a mutant (reaping holds the report)` -> classified as `caught (hung)`.
  4. In [`workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md) §4.11 (HC-1(a)), the normative evidence contract incorporates this attributed hang rule verbatim.
- **Verdict:** **CLOSED.**

### R28-01 — systemd-coredump Configuration Parser Syntax (Section Scoping & Continuations)
- **Merit of Astra's Finding:** Fully justified. Systemd's configuration parser compares section headers exactly without whitespace normalization, and supports backslash line continuations where trailing backslashes splice physical lines into a single logical line. Package 1.28's parser used `l[1:-1].strip()` (falsely matching `[ Coredump ]`) and processed lines independently (falsely separating continuations).
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) lines 499–514, `logical_lines(t)` correctly joins lines ending with `\`. If an inline comment (`#` or `;`) occurs within a continued line, the function returns `None`, acknowledging syntax outside its safe parser model.
  2. In `coredump_config(h)` line 490, `section = l[1:-1]` extracts the exact characters inside the brackets. `[ Coredump ]` yields `" Coredump "`, which does not match `"Coredump"`.
  3. If `logical_lines()` returns `None`, `coredump_config()` returns `None`, causing `dumps_kept()` to return `UNKNOWN` and preventing false reassurance.
  4. In [`tools/hostcheck/test_upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/test_upms_hostcheck.py), `test_coredump_exact_sections_and_logical_lines` verifies both of Astra's counterexamples: `[ Coredump ]` returning `WARN`, a continuation line into another key returning `WARN`, a valid continued value returning `INFO`, and a comment inside a continued line returning `UNKNOWN`. Mutants 90, 91, and 92 discriminate each rule.
  5. D4 0.25 §16.1 explicitly incorporates exact section matching and logical line joining.
- **Verdict:** **CLOSED.**

### R28-02 — Remote SRP SCSI Transport Classification
- **Merit of Astra's Finding:** Fully justified. A SCSI device name prefix (`sd*`) indicates SCSI command semantics, not a local transport bus. Remote SCSI RDMA Protocol (SRP) disks over InfiniBand expose standard `sdb` names with sysfs paths lacking `/session`, `iscsi`, or `/rport-`. Package 1.28's fallback to `name.startswith(LOCAL_DISKS)` falsely certified SRP disks as local.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) lines 180–185 and 246–251, `LOCAL_TRANSPORTS` requires positive transport markers in the canonical sysfs path:
     - For `sd` and `hd`: `("/ata", "/usb", "/virtio")` (SATA/PATA via libata, USB mass storage, and virtio-scsi).
     - For `vd`: `("/virtio",)` (virtio-blk).
     - For `xvd`: `("/vbd-", "/xen")` (Xen VBD).
     - For `mmcblk`: `("/mmc",)` (MMC/SD).
  2. If an `sd` device path lacks these markers (such as SRP path `.../mlx5_0/host7/port-7:1/...`), `network_block()` falls through to `UNKNOWN`.
  3. `test_scsi_disk_needs_a_local_interface` tests an SRP device over InfiniBand (`UNKNOWN`), SATA over USB (`OK`), virtio-scsi (`OK`), unrecognized SCSI interface (`UNKNOWN`), and MD RAID over SATA disks (`OK`). Mutant 93 discriminates this check.
  4. D4 0.25 §16.1 requires local interface confirmation in the sysfs path.
- **Verdict:** **CLOSED.**

### R28-03 — Cryptsetup `CRYPT-` Device-Mapper UUID Integrity Mappings
- **Merit of Astra's Finding:** Fully justified. Cryptsetup constructs device-mapper UUIDs with a type component (`CRYPT-<TYPE>-...`). Non-encrypting mappings such as `CRYPT-INTEGRITY-...` (dm-integrity) and `CRYPT-VERITY-...` (dm-verity) were treated as encrypted by package 1.28's prefix check `uuid.startswith("CRYPT-")`, falsely certifying plaintext swap as `OK`.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) lines 125–150:
     - `CRYPT_ENCRYPTING = {"LUKS1", "LUKS2", "PLAIN", "TCRYPT", "BITLK", "FVAULT2"}`.
     - `CRYPT_NOT_ENCRYPTING = {"INTEGRITY", "VERITY", "SUBDEV"}`.
     - `encryption_of()` parses the type component: `kind = uuid.strip().split("-")[1]`.
     - If `kind in CRYPT_ENCRYPTING`, it returns `ENCRYPTED`.
     - If `kind not in CRYPT_NOT_ENCRYPTING`, it returns `UNKNOWN`.
     - If `kind in CRYPT_NOT_ENCRYPTING`, it falls through to inspect underlying block-device slaves. If backing storage is unencrypted, it returns `PLAIN`.
  2. `test_only_dm_crypt_types_encrypt` verifies that dm-integrity and dm-verity return `PLAIN`, LUKS2 over an integrity subdevice returns `ENCRYPTED`, unknown cryptsetup types return `UNKNOWN`, and swap on dm-integrity emits `WARN`. Mutants 94 and 95 discriminate these rules.
  3. D4 0.25 §16.1 explicitly restricts dm-crypt assurance to recognized encrypting types and requires integrity and verity layers to be followed to their backing storage.
- **Verdict:** **CLOSED.**

### R28-04 — Active Apport Handler with Unapplied `enabled=0` Configuration
- **Merit of Astra's Finding:** Fully justified. When `kernel.core_pattern` points to apport (`|/usr/share/apport/apport ...`), crashes are delivered to apport regardless of `/etc/default/apport`. Setting `enabled=0` in that file is inert until the service is stopped and the kernel pattern reset. Emitting `INFO` gave false reassurance against an active dump collector.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) lines 434–437, `dumps_kept()` unconditionally returns `"yes"` whenever `"apport" in handler`.
  2. In `check_core_dumps()` lines 393–408, if `/etc/default/apport` contains `enabled=0`, the finding emits `WARN` and appends an explicit pending note: `"/etc/default/apport says enabled=0, but the change is not applied: the kernel still hands crashes to apport."`
  3. The action explicitly instructs the owner: `"for apport: enabled=0 in /etc/default/apport, then sudo systemctl stop apport so kernel.core_pattern no longer names it, and check it with sysctl kernel.core_pattern"`.
  4. Tests `test_apport_disabled_but_not_applied_warns` and `test_apport_config_denied_still_warns` verify that `WARN` is emitted with the required explanatory guidance. Mutant 96 discriminates this behavior.
  5. D4 0.25 §16.1 specifies that apport keeps crash dumps whenever the kernel hands crashes to it, regardless of `/etc/default/apport`.
- **Verdict:** **CLOSED.**

### R28-05 — Fixture Isolation from Reviewer Filesystem & Environment
- **Merit of Astra's Finding:** Fully justified. `FakeHost` created temporary directories directly under the system temp directory, permitting ancestor scans to inspect real user directories above the fixture. Furthermore, `TestEntryPoint` copied `os.environ` and `TestCommandLine` patched `HOME` without clearing ambient variables like `CODEX_HOME` and `CLAUDE_CONFIG_DIR`.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/test_upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/test_upms_hostcheck.py) lines 13–22:
     - `FakeHost.setUp` creates an isolated `self.base = os.path.realpath(tempfile.mkdtemp(prefix="hcbase"))`, redirects `tempfile.tempdir = self.base`, and passes `top=self.base` to `Host`.
     - In `check_data_dir()` lines 639–640, directory ancestor traversal stops at `cur == os.path.realpath(h.top)`.
  2. In `TestEntryPoint.test_entry_point_writes_nothing` line 1283, `env` is explicitly restricted to `{"PATH": ..., "HOME": ..., "LANG": "C.UTF-8"}`.
  3. In `TestCommandLine.run_main` line 1300, `mock.patch.dict(os.environ, {"HOME": self.home}, clear=True)` clears all inherited environment variables.
  4. In [`tools/hostcheck/mutants.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/mutants.py) line 113, every suite run sets `OUTER['TMPDIR'] = os.path.join(M, 'Dropbox', 'tmp')`. Any fixture leaking beyond `self.base` would encounter `Dropbox` and fail the control run.
  5. `test_outer_sync_folder_not_consulted` verifies that sync markers in parent directories above `self.base` are not inspected. Mutant 98 discriminates this boundary.
- **Verdict:** **CLOSED.**

### R28-06 — Swap Table Partial Acceptance on Malformed Rows
- **Merit of Astra's Finding:** Fully justified. In package 1.28, if `/proc/swaps` contained a malformed row alongside an encrypted row, `check_swap` emitted `OK` for the encrypted device and appended `UNKNOWN` for the malformed row. This contradicted the normative principle of D4 §16.1 that tables are accepted only whole.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) lines 294–296:
     ```python
     bad = [r for r in rows if len(r) != 5 or not r[2].isdigit() or not r[3].isdigit() or not re.fullmatch(r"-?[0-9]+", r[4])]
     if bad:   # the table is accepted only whole: no row of it is judged
         return [finding("swap", UNKNOWN, "Swap configuration (/proc/swaps) has entries not in the expected form (%s), so none of it is judged" % "; ".join(" ".join(r) for r in bad), "", act)]
     ```
  2. If any row is malformed, no individual device is judged; the checker immediately aborts table processing and returns a single `UNKNOWN` finding.
  3. `test_swap_table_accepted_only_whole` tests a malformed row placed before or after an otherwise reassuring row and verifies that `[UNKNOWN]` is returned without partial `OK`. Mutants 97 and 99 discriminate whole-table rejection.
  4. D4 0.25 §16.1 explicitly incorporates: "and no other row of that table is judged".
- **Verdict:** **CLOSED.**

### R28-07 — Documentation Inconsistencies in `README.md`
- **Merit of Astra's Finding:** Fully justified. Categorical statements in the README summary table failed to mention `UNKNOWN` outcomes for hibernation, disk encryption, and external clients, and misstated the mutation timeout rule.
- **Falsification of Repair in Package 1.29:**
  1. In [`tools/hostcheck/README.md`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/README.md):
     - Line 15 (hibernation): states `UNKNOWN` when the destination cannot be resolved or active swap encryption cannot be established.
     - Line 19 (disk-encryption): states `UNKNOWN` when encryption status cannot be established.
     - Line 20 (external-clients): states `UNKNOWN` for locations that cannot be examined.
     - Line 25: explicitly documents that a hang counts as caught only when attributed to a test body, recurring alone against the mutant, and completing against the baseline.
- **Verdict:** **CLOSED.**

---

## 4. Evaluation of §16.1 Realization on Ordinary Local Hosts

I evaluated whether the revised checker logic misjudges ordinary local machines (such as workstations, laptops, or virtual machines):

1. **NVMe over PCIe (Common Laptop/Workstation):**
   - Disk named `nvme0n1`. In `/sys/dev/block/<key>/device/transport`, the kernel reports `"pcie"`.
   - `network_block()` lines 240–245 returns `"local"`.
   - Partition `nvme0n1p1`: `/partition` file exists; followed to parent disk `nvme0n1` via `dirname(real) + "/dev"`; returns `"local"`.
   - Data directory on ext4 reports `OK`.
2. **SATA/PATA via AHCI/libata (Common Workstation):**
   - Disk named `sda`. Sysfs realpath contains `/ata1/host0/target0:0:0/.../block/sda`.
   - Matches prefix `("sd", "hd")` and marker `"/ata"`.
   - `network_block()` lines 246–250 returns `"local"`.
   - Data directory on ext4 reports `OK`.
3. **Virtual Machine with Virtio:**
   - virtio-blk: Disk named `vda`. Sysfs path contains `/virtio0/block/vda`. Matches `("vd",)` with marker `"/virtio"`. Returns `"local"`.
   - virtio-scsi: Disk named `sda`. Sysfs path contains `/virtio0/host0/target0:0:0/.../block/sda`. Matches `("sd", "hd")` with marker `"/virtio"`. Returns `"local"`.
   - Data directory on ext4 reports `OK`.
4. **USB Storage:**
   - Disk named `sdb`. Sysfs path contains `/usb1/.../block/sdb`. Matches `("sd", "hd")` with marker `"/usb"`. Returns `"local"`.
5. **Software RAID (MD) and LVM over Local Disks:**
   - Composite devices inspect all slave components (`slaves = h.listdir(...)`).
   - If all slaves end in local transports, `all(r == "local" for r in results)` evaluates to `True`, returning `"local"`.
   - If any slave is unestablished or remote, returns `UNKNOWN` or `"network"`.
6. **LUKS2 Encrypted Swap:**
   - Device mapper `dm-0` with `/sys/dev/block/<key>/dm/uuid` starting with `CRYPT-LUKS2-...`.
   - `kind = "LUKS2"` matches `CRYPT_ENCRYPTING`.
   - `encryption_of()` returns `ENCRYPTED`.
   - `check_swap()` emits `OK` ("Swap ... is entirely on encrypted storage").

No ordinary local host configuration is misclassified as network storage, rejected as malformed, or falsely warned against.

---

## 5. False Reassurance Audit Across §16.1

I audited every check and supervisor function in [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) for potential false reassurance:

- **Swap & ZRAM:**
  - File swap: resolved through `key_of_path()` and checked for underlying filesystem encryption.
  - Partition swap: identified strictly by block device number (`major:minor`), never by name.
  - ZRAM: verified by device number and `/sys/dev/block/<key>/backing_dev`. Absence of backing device returns `OK` (in-memory only); unencrypted backing device warns; unestablished backing device returns `UNKNOWN`.
  - Malformed table or row: whole table rejected as `UNKNOWN`.
- **Hibernation:**
  - Evaluates `/sys/power/state`, `/sys/power/resume`, and `/proc/cmdline`.
  - If no destination is set in kernel, checks active swap areas. If any unencrypted swap is active, warns under D-145; if swap encryption is unestablished, returns `UNKNOWN`.
  - If destination is set, resolves resume device and verifies encryption. Unencrypted destination warns; unestablished returns `UNKNOWN`.
- **Crash Dumps:**
  - Handler in `kernel.core_pattern`:
    - Discarding handlers (`false`, `cat`) report `INFO`.
    - Apport: unconditionally reports `WARN` while pattern points to apport. If `/etc/default/apport` has `enabled=0`, notes that change is unapplied.
    - systemd-coredump: parses effective `[Coredump]` configuration across hierarchy (`/etc`, `/run`, `/usr/local/lib`, `/usr/lib`) with exact section identity and line continuations. Reports `INFO` only if both `Storage=none` and `ProcessSizeMax=0` (D-146); otherwise reports `WARN`. Unreadable or uninterpretable syntax reports `UNKNOWN`.
    - Core file pattern: reports `WARN`.
  - Kdump: `/sys/kernel/kexec_crash_loaded` reporting `1` warns; absent, unreadable, or malformed reports `UNKNOWN`.
- **Memory Inspection:**
  - `kernel.yama.ptrace_scope` of `0` warns; `1`, `2`, `3` report `OK`; absent, unreadable, or malformed reports `UNKNOWN`.
- **Data Directory:**
  - Resolved with `os.path.realpath(..., strict=True)`.
  - Mount parsed from `/proc/self/mountinfo`, resolving mount stack ambiguity.
  - `NETWORK_FS` and `FUSE` types warn.
  - `LOCAL_FS` requires positive local transport confirmation via `network_block()`.
  - Cloud sync heuristic searches ancestors up to `h.top`. Known sync folders and marker files warn; unreadable markers report `UNKNOWN`.
- **Disk Encryption:**
  - Reports `INFO` whether encrypted or unencrypted under D-143 (UPMS encrypts application data at rest). Unestablished returns `UNKNOWN`.
- **External Clients:**
  - Searches Codex, OMP, Claude Code, Antigravity, relocated roots (`CODEX_HOME`, `CLAUDE_CONFIG_DIR`), and extra paths. Existing session records warn; unreadable reports `UNKNOWN`; none found reports `INFO` listing locations.
- **Backups & Administrators:**
  - Searches local backup configurations and `/etc/passwd`/`/etc/group` without network lookups. Malformed account tables return `UNKNOWN`.
- **Supervisor Boundaries:**
  - Deadline enforced from before checks launch (`timeout=5.0`).
  - Validation completed before deadline required for message acceptance.
  - Check process terminated with `SIGKILL` and collected asynchronously if pending; report is never held.
  - Results validated against schemas, max 64 findings, max 64 KiB per message.
  - Actions strictly required for every `WARN` and `UNKNOWN`.
  - Non-Linux platforms report `UNKNOWN` for all checks.

No false reassurance exists in the realization.

---

## 6. Review Decisions

| Reviewed Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.25 (§16.1 & §20 host check scope)** | **PASS** | Normative contracts accurately realize owner decisions D-144, D-145, and D-146. Requirements for dm-crypt type confirmation, local transport establishment, unapplied apport handling, systemd syntax, and whole-table validation are rigorous, unambiguous, and realizable. |
| **Evidence 1.27 (HC-1 & C-16.1 rows)** | **PASS** | SC28-EV-01 is resolved with attributed hang classification and differential reruns. Fixture isolation is verified with base containment and ambient environment stripping. Test matrix and 66 mutants discriminate all required duties. |
| **Checker & Tests as Initial Default of D4 §16.1** | **PASS** | [`tools/hostcheck/upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/upms_hostcheck.py) and [`tools/hostcheck/test_upms_hostcheck.py`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/tools/hostcheck/test_upms_hostcheck.py) close R28-01 through R28-06 without residual defect. Ordinary local hosts are correctly classified, and no false reassurance is emitted. |
| **Claim that all Package 1.28 findings are closed** | **PASS** | Every finding from package 1.28 (SC28-EV-01, R28-01 to R28-07) is closed with discriminating tests and mutants. |

---

## 7. Pilot Profile Binding Candidate 0.31 and Gate 0 Status

- **Profile Candidate 0.31 Status:** **PROPOSED and UNRATIFIED.**
  Candidate 0.31 binds D4 0.25 and Evidence 1.27. Its host diagnostic run of record ([`probes/gate0/results/hostcheck_2026-11-06.json`](file:///tmp/claude-1000/-home-samjin-agent-skills-universal-persistent-memory-substrate/b9e27ac9-414e-42c8-b91c-55cbbd208b1d/scratchpad/g129/repo/probes/gate0/results/hostcheck_2026-11-06.json)) reports 8 warnings and 0 unknowns, matching profile §3.1. However, repository presence is not ratification; it remains proposed until ratified by the product owner.
- **Gate 0 Status:** **NO-PASS.**
  Passing Gate 0 requires resolving outstanding obligations that cannot be discharged by the host check alone:
  1. Primary and secondary node identities, endpoints, and separate failure domains (§3.5, D-125).
  2. OpenBao deployment, storage replication, and offline unseal material custody (§3.6, D-126, D-139).
  3. Gate 0 feasibility probes that depend on the secondary node and KMS (P-2, P-3, P-8, P-10).

---

## 8. Questions for the Owner

1. **Secondary Node & Failure Domains (§3.5, D-125):** Which physical machine or site will host the secondary services (synchronous PostgreSQL standby, payload mirror, recovery-log copy, OpenBao KMS storage replica), and will the recovery-log copy reside on an independent failure domain or cloud storage target?
2. **OpenBao Deployment & Unseal Protocol (§3.6, D-126, D-139):** When will the OpenBao cluster deployment be initialized across the nodes to permit executing probe P-8 (KMS operations and key inventory verification)?
3. **Pilot Host Workstation Swap Remediation (§3.1, D-144):** The diagnostic snapshot records an active unencrypted 64 GiB `/swapfile`. Will the owner execute `sudo swapoff /swapfile` and remove its entry from `/etc/fstab` on the workstation prior to Gate 0 qualification?
