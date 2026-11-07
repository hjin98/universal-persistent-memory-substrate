# UPMS Gate 0 Specification Package 1.27 Independent Review

- **Model family:** OpenAI GPT.
- **Model name:** Codex, GPT-6-based; the exact serving model identifier is not exposed in this session.
- **Date:** 6 November 2026.
- **Reviewer continuity:** I am the same reviewer and model family as the reviews of Gate 0 packages 0.1–1.26 and the earlier reviews identified by the request. This review is **not blind**. It is outside the Claude author family, but retains the earlier reviews’ common-mode limitations.
- **Governing method:** No task-specific `protocol_version`; repository default SSDP 7.2.1.
- **Repository identity:** Branch `upms-candidate-6-d1-formulation`, HEAD `130cb86c22b26b69018e62a58aff4c4e41dc3f01`.

## Input identity and coverage

I read the request first. Before substantive review, I checked its hash and all 19 files in its §1 table using `sha256sum`. **Every hash matched.** Additional parent and predecessor inputs were hashed when consulted.

Paths below are relative to the repository root. A listed hash identifies the complete file; the reading limits following the list bound this review.

```text
8abb001f7aa7826db8a5a4c6275c27315a915b52871481b3f9c96048d52af6d0  workplans/active/UPMS_Review_Request_Gate0_Specification_1_27.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
1449860ea94d1087db2ecfa0ce713dc55758b579c6e9c0618994f219b1fc4115  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md
4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md
f294e1f923bcc827ac4e57b9899c5e5d7e616e617dba45fc46758ad5621864b8  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25.md
ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md
92c33cd98af8e6801fec9a09db4204f6e67ea3a1fc8367166144099d3e65b596  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_29.md
e9672d872444e0be41549443576c76ce2145e55367d41da7c38f5037a6b3db80  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_29_Change_History.md
9f1f501cb655e2baadc399f11e3a555edf7f90f1df96cd6f1568bca01a5fc752  tools/hostcheck/upms_hostcheck.py
51510a9dbaa02895ef697eadd132f6d9e3f4fd57564fb4f879d2b055f27b23d6  tools/hostcheck/test_upms_hostcheck.py
3769920a5026fd33ef3eb10f10b01459a821dedd4554ed4f3a8d32b7b12b96c8  tools/hostcheck/TEST_MATRIX.md
58014a6f3e37ee8ad4bba472306ba72d43ee49a6704bc3a17ae5bbbcf8722539  tools/hostcheck/mutants.py
a042f027a8ca9848be277b436a52360408b301c1f8feef45076e10f00ac3e99b  tools/hostcheck/README.md
64d80233ea6bb32927d5713b887d1d361e75b99d267882cd5a7c38c8cfd3969c  probes/gate0/results/hostcheck_mutants_2026-11-06.md
1536126189de49d4450a4f75832a8a78759069d43902ab247116596808dd5d1f  probes/gate0/results/hostcheck_2026-11-06.json
41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682  workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md
15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4  workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md
cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c  workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md
fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4  workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md
afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md
e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md
f0dc4c0e8dac949dec5742bb4a233934d4cd0d94cefb97908c71f85a7c2bbc0e  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_28.md
9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
```

I also inspected relevant portions of these predecessor Git files at `7867bc2ba2b477dfeac7b50130aa15b4779c04f1`, checking their streams with `sha256sum`:

```text
897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5  tools/hostcheck/upms_hostcheck.py
c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4  tools/hostcheck/test_upms_hostcheck.py
```

**Parts not read or not re-reviewed:**

- D4 0.23 and 0.22 outside the changed passages, §§9.6, 16.1, 20 and necessary surrounding context.
- Evidence 1.25 and 1.24 outside the changed passages, §1, §4.11 HC-1, §7, the coverage-map context, Appendix B’s lead and C-16.1 rows, apart from incidental excerpts. I did not repeat a completeness review of all 653 inventory rows.
- Unchanged inventory rows reproduced inside the evidence change history were not individually re-audited.
- Profile 0.28 beyond the predecessor passages needed to compare 0.29.
- Core 6.25 outside §14; its ratification beyond the authority-binding passages. D1, D2 and the annexes were not substantively re-reviewed.
- The earlier Codex review records and underlying feasibility-probe records were not reread.
- I inspected all three current Python files, the matrix and README. In the retained mutant record I inspected the control, classifier outcomes, all scored mutant summaries and selected differential reruns, including the defective longest-prefix mutant; I did not individually audit every repeated rerun list.

Supplementary primary documentation was consulted for Linux device relationships, mount formatting and systemd configuration semantics. Those references support the findings below; they are not additional frozen package artifacts.

**Execution boundary:** I ran no checker, test, mutant runner or other repository program. No file was created, edited, renamed or deleted. No writing Git command was run. Counterexamples below are source-derived trajectories, not newly executed observations.

## Serious Challenge

### SC27-D4-01 — `Storage=none` is insufficient to justify the stated crash-dump disposition without explaining temporary disk exposure

**Owner:** D4 §16.1 and its realization of owner decision D-145. This does not require changing D1 or D2.

**Operative text.** D-145 says:

> “A handler or tool configured not to keep dumps is reported as information.”

D4 0.23 §16.1’s crash-dump row concretizes this as:

> “`INFO` when the handler is configured not to keep them (apport disabled, systemd-coredump `Storage=none`, or a handler that discards)”

The checker’s `dumps_kept`, lines 388–402, considers only `Storage=` for systemd-coredump. Lines 345–347 then report that the handler is configured not to keep dumps. The warning action at line 354 recommends `Storage=none` to turn off storage.

**Counterexample trajectory.**

1. The effective systemd-coredump configuration sets `Storage=none` and leaves processing enabled.
2. An external agent process holding released memory crashes.
3. The checker reports `INFO`.
4. Systemd may nevertheless write the core temporarily to disk while processing it. Its documentation distinguishes permanent retention from this processing write and identifies `ProcessSizeMax=0` as the additional setting needed to prevent processing. [systemd, `coredump.conf`, Options](https://www.freedesktop.org/software/systemd/man/latest/coredump.conf.html#Options)

**Consequence.** The package treats permanent non-retention as the concrete “not keep dumps” condition without disclosing the remaining plaintext disk write. Its recommended action can therefore leave the confidentiality exposure that motivated D-144. HC-1’s new `Storage=none` fixture and `test_systemd_coredump` encode the same omission.

This is an inadequacy in the proposed specification, not merely code violating a coherent specification. D-145 does not explicitly decide the disposition of temporary processing copies. I do **not** infer authority to impose a stricter policy myself.

**Bounded resolution.** Obtain an explicit disposition of temporary core storage. Either:

- make the no-storage information case depend on effective settings that prevent the relevant write; or
- explicitly accept the temporary-write residual, describe it in the information finding, and distinguish disabling permanent retention from disabling disk processing in the action.

Reconcile §16.1, HC-1, the tests, mutants and usage text with that disposition. **Open; blocks PASS for D4 0.23 and its dependent evidence.**

## Findings

### R27-01 — The systemd-coredump configuration reader can suppress a required warning

**Severity:** Major. **Owner:** D4 implementation and evidence.

**Contract.** D4 0.23 §16.1 requires:

> “`WARN` when they are kept, by a dump handler whose configuration keeps them”

It also requires `UNKNOWN` when the handler’s configuration cannot be read.

**Location:** `upms_hostcheck.py`, `dumps_kept`, lines 388–402; `test_systemd_coredump`, lines 416–428; the crash-configuration row of `TEST_MATRIX.md`.

**Counterexamples.**

- `/etc/systemd/coredump.conf` sets `[Coredump]` / `Storage=none`, while a later applicable vendor drop-in sets `Storage=external`. The checker reads only the `/etc` main file and `/etc` drop-ins, so returns `"no"` and emits `INFO`.
- An `/etc` file contains `Storage=none` under an unrelated section. The checker ignores section boundaries and again returns `"no"`, although that assignment does not configure coredump storage.

Systemd defines additional configuration roots, cross-directory drop-in ordering and the `[Coredump]` section. [systemd, configuration precedence and options](https://www.freedesktop.org/software/systemd/man/latest/coredump.conf.html#Configuration%20Directories%20and%20Precedence)

**Consequence.** Even under D-145’s permanent-retention interpretation, retained cores can receive an information finding. The supplied tests and mutants do not discriminate these cases. A grep-like scan of selected files does not establish effective configuration.

**Bounded repair.** Interpret the supported configuration hierarchy and grammar faithfully, including precedence, masking and sections; return `UNKNOWN` where effective behavior cannot be established. Add fixtures for conflicting roots, ignored sections, supported assignment syntax and inaccessible applicable sources. Resolve SC27-D4-01 separately: fixing precedence does not fix the temporary-write omission.

### R27-02 — Absence of a recognized network signature is treated as established local storage

**Severity:** Major. **Owner:** D4 implementation and evidence.

**Contract.** D4 0.23 §16.1’s data-directory row says:

> “`OK` only when the device under it is established as a local disk”

and:

> “`UNKNOWN` when that cannot be established”

**Location:** `network_block`, lines 170–204; `check_data_dir`, lines 499–508; network-device fixtures at test lines 498–538.

**Counterexample trajectories.**

1. **NVMe partition over TCP.** Mount ext4 on a partition such as `nvme1n1p1`. Its partition sysfs entry identifies the partition; transport belongs to the controller relationship rather than necessarily existing at the partition’s `device/transport`. With that file absent and no partition slaves, the function reaches line 204 and returns `"local"`. It never follows the partition to its containing disk/controller. Linux registers the namespace disk under its controller and defines transport as a controller attribute. [Linux v6.8 NVMe registration](https://raw.githubusercontent.com/torvalds/linux/v6.8/drivers/nvme/host/core.c), [NVMe sysfs attributes](https://raw.githubusercontent.com/torvalds/linux/v6.8/drivers/nvme/host/sysfs.c)

2. **Loop image on network storage.** Mount ext4 from a loop device whose image resides on NFS. The loop device’s name is not a network prefix, its sysfs path need not contain `session` or `iscsi`, and the code never examines its backing file. It returns `"local"` despite storage crossing the network. Linux exposes that backing relationship separately. [Linux v6.8 loop backing-file attribute](https://raw.githubusercontent.com/torvalds/linux/v6.8/drivers/block/loop.c)

3. **Unestablished leaf or topology.** A visible device with a name but absent transport/slave information also falls through to `"local"`. Empty or unrecognized transport text is not rejected. There is no positive local-leaf criterion.

**Consequence.** `check_data_dir` emits `OK` and says “on a local disk” without establishing that claim. The new NVMe fixture places `tcp` directly at the exact pathname production reads, bypassing the missing relationship traversal. The matrix’s assertion that any transport is classified does not test malformed or unestablished locality.

**Bounded repair.** Follow the relevant host-visible storage relationships, including partitions, controller transport, loop backing and mapped-device slaves. Reserve `"local"` for supported, established local leaves; preserve `UNKNOWN` elsewhere. Add realistic positive fixtures for virtio, PCIe NVMe, local loop backing and device mapper over local storage, alongside remote and unresolved counterparts. Do not turn all unfamiliar devices into network warnings.

### R27-03 — The longest-prefix mutant now fails on an obsolete return shape

**Severity:** Moderate; blocks the claimed mutation evidence. **Owner:** Evidence realization.

**Contract.** HC-1(a) calls for:

> “each of its 50 planted mutants, named by the decision it breaks”

The intended discrimination must concern that decision.

**Location:** `mutants.py`, line 38; retained mutant record, lines 36–38.

**Counterexample trajectory.**

1. Current `mount_of` returns `(mount_point, filesystem_type, device_number)`.
2. The mutant named `longest prefix, first wins` returns only `(mount_point, filesystem_type)`.
3. `check_data_dir` attempts three-value unpacking.
4. Tests fail before evaluating the wrong mount-selection result.

The retained record explicitly reports:

> “not enough values to unpack (expected 3, got 2)”

even for `test_local_ok`.

**Consequence.** The mutation is causally caught under the classifier’s exception rule, but that catch does not establish discrimination of longest-prefix mount selection. A test suite lacking the relevant visibility assertion could still catch this malformed-interface variant. This is a mutant-construction defect, not evidence that checker exceptions should categorically cease to count.

**Bounded repair.** Preserve the current return shape while changing only mount selection. Re-run the control, classifier checks and affected mutation evidence, retaining the outcomes. Keep the existing record immutable.

### R27-04 — Client fixtures inherit live record-root environment variables

**Severity:** Moderate. **Owner:** Tests and mutation-harness portability.

**Location:** `Host.__init__`, checker line 51; `FakeHost.setUp`, test line 17; `test_codex_records_warn`, lines 691–693; `mutants.py`’s inherited subprocess environment.

**Counterexample trajectory.**

1. A valid review or CI environment sets `CODEX_HOME` to an existing root containing session records.
2. `FakeHost` constructs `Host` without an explicit `env`.
3. The host copies the real environment.
4. `check_client_records` examines both the fake default directory and the real relocated directory, using `rooted=False`.
5. `test_codex_records_warn` expects exactly `[WARN]`, but receives additional findings. The mutant control can consequently fail before scoring.

`CLAUDE_CONFIG_DIR` supplies an analogous trajectory.

**Consequence.** The F-05 repair introduces another dependency on the executing host. The retained successful control does not establish portability to these supported environment configurations.

**Bounded repair.** Give ordinary fake-host fixtures an empty or explicitly controlled environment. Supply relocated roots only in tests intended to exercise them. Verify isolation with relocation variables present in the outer environment.

## Judgments of Gemini’s findings

These judgments distinguish the merits of the original finding from closure in this revision.

| Gemini finding | Judgment | Reasons and repair status |
| --- | --- | --- |
| **SC-01** | **Invalid as asserted** | Evidence 1.24 Appendix B is a clause-to-case inventory, not an execution ledger. Its §7 explicitly places the clause mutation run “At Gate 1a-core”; §1 principle 5 says unexecuted cases are gaps. The ratification’s §3 explicitly preserves the unexecuted daemon duties. `covered` did not establish their execution. The new “No status records execution” clarification is useful and sufficient for this terminology concern; changing designed coverage to execution statuses was not required. |
| **SC-02** | **Valid in part** | The exposure and routine-status omission were real. However, the ratified 0.22 table explicitly prescribed those information levels, and its ratification §1 accepts §16.1 “as written”. The checker followed that table; this was a challenge to specification adequacy and owner intent, not simply implementation violating the operative table. D-145 now settles the two warning categories. The hibernation repair is coherent on inspection; crash-dump closure remains incomplete under SC27-D4-01 and R27-01. Hibernation exposure also does not establish that every lid closure hibernates. |
| **F-01** | **Valid** | The predecessor test used unguarded `os.stat` during live `/dev` enumeration. A dangling entry could fail the control. “CRITICAL” and broad claims about irreproducibility overstate the demonstrated consequence, but the defect is real. The new `OSError` guard repairs the stated dangling-link trajectory. It does not make the scan hermetic, despite that description in the evidence change history. |
| **F-02** | **Valid in part** | Splitting on arbitrary whitespace loses an empty source field. Linux’s mount formatter separates the source explicitly, so an empty string can produce the stated form. [Linux v6.8 `show_mountinfo`](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/proc_namespace.c) The repair preserves the empty field and still rejects extra post-separator fields. Gemini’s claimed causal effect on `disk-encryption` is incorrect: the predecessor `check_disk` independently uses `key_of_path` and `encryption_of`, not `mount_of`. |
| **F-03** | **Valid in part** | A kernel ext4/XFS driver does not establish local underlying storage. The false-locality finding is sound. The suggestion that UPMS’s protected data thereby travels as plaintext disregards D4 §9.6: application ciphertext and keyed hashes still apply. Metadata, placement and durability remain relevant. The revised contract addresses the distinction, but R27-02 shows incomplete implementation. |
| **F-04** | **Valid** | The predecessor polling expression lacked explicit file closure and could emit `ResourceWarning`. A persistent 50-descriptor leak is not established for CPython, which normally closes the temporary object when its reference is released. The context manager at current lines 899–901 repairs the reported omission. |
| **F-05** | **Valid in part** | Relocated roots and Antigravity are useful coverage additions. The predecessor nevertheless listed its searched locations and explicitly said other locations were not excluded; it did not promise exhaustive discovery. The existing `--client-records` facility also supplied an extension point. The specified additions are implemented, with a focused positive test, but R27-04 exposes an accompanying fixture-isolation regression. Arbitrary relocated Antigravity roots are not established by this repair. |

For SC-01, the exact operative distinction is preserved by evidence 1.25 Appendix B:

> “`covered` and `structural` describe the designed evidence”

and evidence §1 principle 5:

> “Every unexecuted case is a blocking gap”

These statements address different dimensions and are compatible. The blanket statement that `covered` was a false qualification record is unsupported.

## Repairs that withstand this review

**Hibernation.** D4 0.23 §16.1 correctly realizes D-145’s no-kernel-destination branch. `check_hibernation` reports `WARN` for a known unencrypted active swap area, `UNKNOWN` when encryption cannot be established, and otherwise `INFO`. A configured encrypted destination remains independent of unrelated unencrypted swap. The new tests exercise the four specified no-destination swap states. This is a static conformance assessment; I did not reproduce runtime behavior.

**Empty mount source.** `right.split(" ")`, combined with exactly three fields and nonempty filesystem/options checks, accepts the intended empty source without accepting the earlier extra-field example. `test_empty_mount_source_accepted` and `test_mount_row_extra_field_beside_reassuring_input` distinguish those cases. I found no reopening of that specific malformed-row defect.

**Execution status.** Appendix B’s clarification preserves the designed C-16.1 coverage mappings without claiming daemon execution. HC-1(b)–(f) and the real syscall-tracer duty remain required. Standalone Python guards do not substitute for them.

## Evidence applicability and decisions

The retained mutation record binds the current checker, tests, matrix and runner. It reports a **122-test control**, **13 successful classifier checks** and **50 caught mutants**. Those are the author’s retained results, not independent executions by this reviewer. R27-03 limits what one recorded catch establishes; R27-01, R27-02 and R27-04 expose omissions those results do not close.

The pilot JSON identifies the current checker digest, Python 3.10.12 and its timestamp. Its eight warning findings and absence of unknown findings agree with profile 0.29 §3.1’s revised summary. The snapshot does not independently prove local-disk classification or current host state.

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 0.23, within the requested revision scope** | **NO-PASS** | SC27-D4-01: the crash-dump information criterion and action need a truthful disposition of temporary disk processing. The hibernation and storage-locality contract changes otherwise withstand this review. |
| **Evidence 1.25, within the requested revision scope** | **NO-PASS** | Its crash-dump oracle inherits the specification problem; its fixtures and matrix do not discriminate the configuration and topology counterexamples; the longest-prefix mutant is stale. |
| **Checker and tests as §16.1’s initial default** | **NO-PASS** | R27-01 and R27-02 permit false reassurance; R27-03 weakens claimed discrimination; R27-04 makes the control environment-dependent. |
| **Profile 0.29** | **PROPOSED; Gate 0 remains NO-PASS** | Its revised diagnostic summary matches the retained report. It remains unratified and does not close the secondary-node/OpenBao bindings, P-2/P-3/P-8/P-10 or the required findings ledger. This review does not requalify the profile. |

The lack of reviewer-run tests is an explicit task constraint, not itself the reason for these NO-PASS decisions. The reasons are the concrete semantic and evidence defects above.

D4 0.22 and evidence 1.24 retain their ratified status until the owner changes it. This review records challenges and defects; it neither edits that authority nor promotes the proposed successors. It grants no implementation, deployment or Gate 0 acceptance.

## Questions for the owner

1. Under D-145, should temporary systemd-coredump disk processing remain a warning, or be an explicitly accepted information-level residual? The specification must distinguish that choice from permanent dump retention.
2. After the bounded repairs and fresh evidence, will the owner consider a successor ratification? Package 1.27 is not ready for that decision.
3. The existing Gate 0 questions remain: identify the secondary node and failure domains, establish OpenBao and its recovery arrangements, complete the outstanding probes and findings ledger, and retain the pending runtime/integration duties as unexecuted.

All findings here are asserted by Codex, an AI reviewer, from the bound sources and stated supplementary references. They remain open until their counterexamples are addressed in a reviewed successor or explicitly dispositioned by the relevant owner.