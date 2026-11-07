# UPMS Gate 0 Specification Package 1.33 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**Requested HEAD:** `92210ca`  
**Observed HEAD, at entry and completion:** `93053bc5ff19eab426d1d7902e90e337107e2d0a`

## File identities and review boundaries

The request’s SHA-256 and all 14 hashes in its §1 table matched `sha256sum` before substantive review and again at completion. The branch matches the request; HEAD does not. This record reviews the verified working-tree bytes below, not an independently inspected checkout of `92210ca`.

The request’s opening heading still names package 1.32, evidence 1.30 and profile 0.34. Its operative brief and §1 table identify the package reviewed here.

Repository files reviewed, including partially read documents:

```text
f8b231c960ddddcbc5b815e42a4138132a0e2a372a37cd7d0a1ae47c03fe935a  workplans/active/UPMS_Review_Request_Gate0_Specification_1_33.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
d88c8ae7b68d839e554709d65238df895843081811e733978e0efd03fe309ebb  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_29.md
9e9bf3b2d1c7cf5c7cabf4ef36fecc774b0b822020165c2a4825f74314c4e3d5  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_29_Change_History.md
2996e01014a535ff5dcf2d3349ebedeccc6cca128b03aa5f4b99ab668451a954  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_31.md
f8ecbea1f362addad589f262efabe535f4c05f4d31cb3f2cf230005de7e4e73f  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_31_Change_History.md
012b3fa91de5c93a07f46fd01e812f9e6e5c3463d88d333d491810e3077abe61  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_35.md
f030292f4a58b1191a2137b748d163108d91e9d622e5a3ab63a276b07a64a286  tools/hostcheck/upms_hostcheck.py
036b89c0e1bb0b123414ff6813309c9075aaf82d857c69086075d59d30b0a9fa  tools/hostcheck/test_upms_hostcheck.py
5a18b9998d953a98b3e9857e41d29d056036ca3643f9e04cfb0c2e7face0b22a  tools/hostcheck/TEST_MATRIX.md
6a3e53bed41e3966efe40fa904a0352293123399108529a4a309ae203de8954f  tools/hostcheck/mutants.py
b3b03af1996702dc238a4acf2b31942812b123aac8f99447335cdd68f3b3bf8a  tools/hostcheck/README.md
3d17b719ba39b3ab8b07f2cc9937d3a27dc57b7e88111063a18c4d8a7629489c  probes/gate0/results/hostcheck_mutants_2026-11-06.md
3ad13425ad3d0349a5696eb4e64c670de0609d1ed26641f6c74089417aaf570c  probes/gate0/results/hostcheck_2026-11-06.json
dd985f1b4e8eb1f19ed4916b616359c76e78bfd6f762ba864eff9c8b8f7a175e  workplans/active/UPMS_Gate0_Specification_1_32_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Additional methodology and memory files consulted, without UPMS acceptance authority:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  /home/samjin/.codex/skills/software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  /home/samjin/.codex/skills/software-design/references/architecture-and-design.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-design/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-design/references/python-engineering.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
```

**Read:** the complete checker, unit tests, mutant runner, matrix and README; D4 §16.1 and adjacent context; evidence §1, §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; relevant change-history dispositions and edits; profile status, bindings and outstanding obligations; the package 1.32 review; D-147; the diagnostic JSON; mutation-record provenance, all classifier dispositions, counts and selected catches and reruns.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; the change histories’ complete repeated inventories and byte-for-byte reconstruction claims; every detailed mutation outcome; accepted D1, D2, architecture annexes and ratification records; underlying feasibility-probe artifacts; actual host configuration, hypervisor backing or installed kernel behavior. Context encountered outside the review scope was not independently requalified.

Supplementary web excerpts were inspected from Linux v6.8, CPython 3.10.12 and QEMU’s official documentation. Relevant sources are linked below. These are external excerpts, not hash-verified repository inputs; no SHA-256 is asserted for them.

No checker, test, mutant, repository program or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. All counterexample outcomes below are **static predictions**, not reviewer-observed executions.

I have prior exposure through package 1.32 and am not blind. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md` states: “Same-model-family review is not independent review.” This record therefore does **not** supply independent review of those OpenAI-authored components.

## Serious Challenges

### SC33-D4-01 — A virtual storage interface does not establish physical storage locality

**Severity:** material false reassurance.  
**Earliest owner:** D4 0.29 §16.1, data-directory row and “Nothing assumed.”  
**Dependent evidence:** HC-1(a), C-16.1-4 and C-16.1-4a.  
**Realization:** `upms_hostcheck.py` lines 183–187, 233–254 and 584–593; tests at lines 893–906 and 927–945.

D4 §16.1 requires:

> “`OK` only when every storage path under its device is established to end in a recognized local disk”

Its qualifying list includes:

> “a virtio, Xen or MMC disk”

Those observations do not establish the stated property.

**Counterexample trajectory.**

1. A Linux guest has an ext4 data directory on a virtio block device.
2. The hypervisor backs that device with an NBD export on another machine. QEMU supports network block backends and separately selects the guest-facing drive interface, including virtio. This construction follows those documented capabilities; it is not a claim about the pilot host. [QEMU NBD access](https://www.qemu.org/docs/master/system/qemu-block-drivers.html#nbd-access), [QEMU drive interface options](https://www.qemu.org/docs/master/system/invocation.html).
3. Inside the guest, the device has a `vd*` kernel name, a sysfs path containing `/virtio`, and no guest-visible slaves describing the hypervisor’s backing.
4. `network_block` reaches lines 250–254 and returns `"local"`.
5. `check_data_dir` emits `OK`, saying the directory is on a local file system “on a local disk,” with an empty detail field.
6. Its actual blocks cross the network. The checker has established the guest-facing interface, not the locality of every storage path.

The existing `test_local_disks_and_unknown_kinds` positively requires `OK` for the corresponding virtio fixture. `test_scsi_disk_needs_a_local_interface` similarly requires `OK` for virtio-scsi. Thus this is also an oracle defect: the tests endorse an inference stronger than their supplied observations.

**Consequence.** The check can give unqualified locality reassurance while the storage has the network exposure and remote durability dependency that §16.1 intends to report. D-147’s null-cipher residual does not cover this. Neither the data-directory finding nor its specification states a virtual-backing limitation.

**Bounded repair.** Apply D-147(c): return `UNKNOWN` for physical locality when only a virtual interface is established, or explicitly narrow the finding to the visible interface and state that hypervisor backing is unexamined. Reconcile the D4 row, README, HC-1 and the positive fixtures. Do not add a hypervisor-storage emulator to this unprivileged check.

This challenges a D4 reporting claim. It does not establish a defect in D1–D3, and it does not assert that the pilot’s recorded locality result is false.

### SC33-EV-01 — The added line number still conflates different failures through a shared assertion helper

**Severity:** material evidence-attribution defect.  
**Earliest owner:** evidence 1.31 §4.11 HC-1(a).  
**Realization:** `mutants.py` lines 202–210, 278–295 and 322–338.

HC-1(a) now requires:

> “that same failure (test, kind, exception, the line of the test module that raised it and its subtest) recurring”

The runner explains its intended meaning at lines 293–295:

> “so the recorded failure itself is attested, not some other failure of the same test.”

The implementation records only the **last** traceback frame belonging to the test module. Different assertions routed through the same helper therefore retain the same line.

**Counterexample construction.** Extend the existing same-exception classifier fixture for `test_zram_identified_by_number_not_name`. Define one local helper:

```python
def check_equal(actual, expected):
    self.assertEqual(actual, expected)

if os.environ.get("UPMS_FAULT_ONCE"):
    check_equal("fixture unavailable", "fixture ready")
```

Retain the existing zram test, replacing its two `self.assertEqual` calls with `check_equal`. Use the existing first mutant, `zram by basename`, and the existing classifier arrangement: the initial suite receives `UPMS_FAULT_ONCE=1`; the isolated reruns do not.

This is a documentary fixture, not a modification made during this review.

**Static trajectory.**

1. The initial mutant suite fails at the fixture check before the target test invokes the checker. The unchanged checker would also fail under that fixture condition.
2. `_rec` records the target test ID, `FAIL`, `AssertionError`, the helper’s assertion line and an empty subtest description.
3. The isolated mutant rerun bypasses the injected fixture condition. The original behavioral check then fails because the basename mutant produces `UNKNOWN` instead of `WARN`.
4. This second failure passes through the same helper. Its recorded five-field identity is identical to the first failure’s.
5. The unchanged isolated rerun completes the test body.
6. `caused` at line 335 accepts the tuple, and `classify` reports the original failure as a catch.

The different caller lines are present in the traceback but discarded by `frames[-1]`. The differing assertion messages are not part of `body_failures`. CPython’s traceback traversal and assertion implementation support this reading. [CPython 3.10.12 traceback traversal](https://raw.githubusercontent.com/python/cpython/v3.10.12/Lib/traceback.py), [CPython 3.10.12 assertions](https://raw.githubusercontent.com/python/cpython/v3.10.12/Lib/unittest/case.py).

Shared assertion helpers are already used by this package: `assert_coredump_unknown`, `assert_coredump_warns` and `assert_coredump_unreadable`.

**Consequence and limit.** The original fixture failure is still misidentified as a recurring mutation-caused failure. The two new classifier checks close their particular constructions, but not the underlying SC32-EV-01 claim.

As in package 1.32, this counterexample does **not** show that the zram mutant survives. Its isolated rerun supplies a different legitimate behavioral failure. Nor does it demonstrate that a retained package 1.33 catch actually suffered this collision. It falsifies the asserted identity and attribution of the original failure.

**Bounded repair.** Preserve the relevant test-module call path rather than only its deepest frame, and add this shared-helper collision to the classifier checks. Where a repeated assertion or ambiguous subtest cannot be identified reliably, decline to attest recurrence. Alternatively, explicitly separate the original, uncorroborated failure from new behavioral evidence obtained during reruns. Matching a fingerprint must not be described as establishing more identity or causality than it discriminates.

Retain the identity fields used in the decision. Currently `summary` and `described` omit the new `line` and `sub` fields, so the retained text does not expose the complete recurrence comparison.

## Other findings

### R33-01 — Stripping `core_pattern` can turn a file pattern into a supposedly discarding pipe

**Severity:** high; false non-retention information.  
**Owner:** D4 realization of §16.1’s crash-dumps row.  
**Locations:** `upms_hostcheck.py` lines 385–407 and 450–451; `test_upms_hostcheck.py` lines 731–748; HC-1(a), C-16.1-4 and C-16.1-4a.

D4 §16.1 permits `INFO` when the handler discards, naming the four exact paths. The implementation changes the pattern before determining whether a handler exists:

```python
pattern = pattern.strip()
```

**Counterexample trajectory.**

1. Let the kernel’s stored pattern begin with one ASCII space:

   ```text
    |/bin/false
   ```

   The leading space is part of the pattern, not presentation indentation.

2. The checker removes that space, recognizes a pipe, selects `/bin/false`, and returns user-process `INFO` that dumps are not kept.
3. Linux v6.8 determines pipe mode from the original first byte. Here it is a space, so the pattern names a file. Its string sysctl handler preserves the leading space. [Linux core-pattern interpretation](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/coredump.c), [Linux string sysctl handling](https://raw.githubusercontent.com/torvalds/linux/v6.8/kernel/sysctl.c).
4. For an ordinary dumpable process with a sufficient core limit and a writable relative directory named ` |/bin` under its working directory, the kernel can create the core file named `false` there. Assume `core_uses_pid=0` to make that filename exact. No discarding executable is invoked.

**Consequence.** The revised systemd configuration scan cannot return `INFO`, but the surrounding crash-dump classification still can falsely report non-retention. This trajectory uses ordinary ASCII and requires no substitution of `/bin/false`.

The exact-path fixtures begin directly with `|`; they do not distinguish an actual pipe from a file pattern made to resemble one by trimming.

**Bounded repair.** Preserve the original first byte when deciding pipe versus file mode. Remove only the known procfs read terminator where appropriate, and decline reassurance for unsupported representations. Add the leading-space file pattern and a genuine `|/bin/false` positive counterpart to HC-1, the matrix and tests. Review handler-token normalization under the same principle before treating a normalized token as an exact identity.

The D4 requirement to warn for a core-file pattern is coherent; this finding is an implementation violation.

### R33-02 — An enumerated dangling drop-in is silently treated as absent

**Severity:** limited contract-conformance defect; it does not produce `INFO`.  
**Owner:** D4 realization of §16.1’s configuration-source rule.  
**Locations:** `upms_hostcheck.py` lines 59–67 and 471–488.

The new rule includes:

> “every entry of `coredump.conf.d`, whatever its name”

and requires `UNKNOWN` when a configuration source cannot be read.

**Trajectory.** The kernel names the standard systemd-coredump handler. A readable `coredump.conf.d` directory contains a dangling symbolic link, with no other source mentioning both disabling settings. `listdir` enumerates the entry; opening it raises `FileNotFoundError`; `Host.read` returns `ABSENT`; `coredump_texts` skips it. The result is `WARN`, not the required unreadable-source `UNKNOWN`.

This remains conservative about retention. It does not undermine the important “never `INFO`” property. It does, however, contradict the promised handling of every enumerated source.

**Bounded repair.** Distinguish an absent optional source from an enumerated entry that cannot be opened. Treat the latter as unreadable or state an explicit exception in the owning contract. Add a dangling-entry fixture; the existing directory-as-entry and permission-denied fixtures do not cover it.

## Disposition of package 1.32 findings

“Closed” here means repaired within the inspected source and designed evidence, not independently executed qualification.

| Package 1.32 finding | Disposition | Basis |
| --- | --- | --- |
| **SC32-D4-01 — rejected section header and oversized line** | **Closed for the reported false-reassurance trajectories** | The systemd branch no longer derives non-retention. Both counterexamples have fixtures that require `UNKNOWN`; no systemd configuration can make `dumps_kept` return `"no"`. |
| **SC32-EV-01 — distinct failures conflated** | **Partially repaired; not closed in full** | Raising-line and subtest fields reject the two specified classifier constructions. SC33-EV-01 demonstrates the same attribution defect through a shared assertion helper. |
| **R32-01 — hidden drop-in treated as effective disabling configuration** | **Closed** | Hidden entries are scanned only for a conservative warning/unknown decision. They cannot justify `INFO`; the hidden-drop-in fixture requires `UNKNOWN`. |
| **R32-02 — stale classifier count** | **Closed** | The runner introduction now says “twenty-five packages”; the list and retained classifier output contain 25. |

The claim that **every package 1.32 finding is closed is not sustained**.

The systemd simplification itself is a sound direction under D-147. Its return paths establish a bounded structural property: for either recognized systemd-coredump path, `dumps_kept` returns `"yes"`, `UNKNOWN` or `UNREADABLE`, never `"no"`. Errors and stalled checks are handled conservatively by the enclosing check machinery. R33-02 affects the warning/unknown distinction, while R33-01 bypasses this branch altogether.

## Evidence assessment

The retained mutation record binds the reviewed checker, tests, matrix and runner hashes. Its reported counts reconcile:

- **169** tests in the unchanged control.
- **25** classifier-success records.
- **79** scored mutant catches.

These are author-recorded results, not independently reproduced results. They support the targeted repairs within their fixtures. They do not discriminate the leading-space pattern, hidden virtual backing or shared-helper failure collision described above.

The diagnostic JSON identifies the reviewed checker, Python 3.10.12 and timestamp `2026-11-07T15:08:10-0600`. Its eight warnings and zero unknowns agree with profile §3.1. It reports apport, so it does not exercise the revised systemd branch. It is a retained, home-redacted snapshot, not current host verification.

Appendix B correctly states:

> “**No status records execution**”

Its `covered` labels describe designed evidence. The supplied standalone records do not establish daemon scheduling, nonblocking service startup, HC-1(c)’s syscall tracer, status notices, restricted logging or exclusion of findings from agent-facing results. HC-1 explicitly distinguishes the weaker standalone read-only guard from the future tracer; that distinction remains necessary.

Materiality was assessed against truthful confidentiality reporting and defensible attribution of acceptance evidence. This review examined one supplied package and constructed documentary counterexamples. It created no executable variants and ran no experiments. Earlier development search and rejected-variant history were not reconstructed; the 79 mutants are this retained inventory, not the entire development search. No scientific or numerical result is asserted.

## Decisions

| Object | Decision | Reason |
| --- | --- | --- |
| **D4 0.29, within §16.1 and its selected initial default** | **NO-PASS** | SC33-D4-01 overstates what virtual-interface observations establish. R33-01 demonstrates false non-retention information in the selected realization. |
| **Evidence 1.31, HC-1 and C-16.1 rows** | **NO-PASS** | SC33-EV-01 defeats the asserted recurrence identity; locality fixtures endorse an unsupported inference, and crash-pattern discrimination is incomplete. |
| **Checker and its tests as §16.1’s initial default, including the mutant runner** | **NO-PASS** | False reassurance remains possible, and the runner can still attribute an original fixture failure to a different mutation-caused failure. |
| **Claim that every package 1.32 finding is closed** | **NO-PASS** | SC32-EV-01 is only partially repaired. |

The prohibition on reviewer execution is **not** the reason for these decisions. The reasons are the concrete static counterexamples.

D-147’s null-cipher residual is not reopened. Its general instruction remains appropriate:

> “where an unprivileged reading cannot establish a safe state, the result is `UNKNOWN` or a stated residual”

The recommended repairs narrow unsupported claims or correct their realization. They do not require recreating systemd’s parser or discovering all hypervisor storage. No necessary D1, D2 or D3 change was established.

`AGENTS.md` identifies D4 0.22/evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Current bytes at reused tool paths do not become ratified by repository presence, and this review promotes no candidate.

## Profile 0.35 and Gate 0

Profile 0.35 remains **PROPOSED, unaccepted and unratified**. Its opening status says:

> “It binds nothing until the product owner accepts it after independent review.”

Its diagnostic summary is consistent with the supplied snapshot. The owner’s intention to disable swap remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain outstanding secondary-node identities, endpoints and failure-domain choices, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. Their underlying evidence was not requalified here. The P-4 residuals and operational evidence obligations also remain as stated in the profile.

## Questions for the owner

1. Who will provide review of the repaired checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure-domain arrangement will bind the remaining profile obligations, and when will OpenBao and the dependent probe evidence be supplied?

No new policy exception is needed for the recommended conservative reporting and attribution repairs. Preserving an unqualified locality guarantee despite unexamined virtual backing would instead require an explicit owner disposition.

This message is the complete review record for `workplans/active/UPMS_Gate0_Specification_1_33_Astra_Review.md`. The reviewer did not write that file. Memory supplied review-discipline context only; no historical technical finding was adopted as current evidence.

