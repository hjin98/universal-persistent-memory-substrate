# UPMS Gate 0 Specification Package 1.29 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, running through Codex CLI  
**Date:** 6 November 2026  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `78ed3be3c5620db05db34eb386397689c0df0215`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am not `gpt-6.1-sol`, the earlier Codex reviewer. I share its OpenAI family and retain common-mode limitations with those reviews and the package 1.28 Astra review. This review is not blind. It is outside the Claude author family. Earlier reviews were inputs, not conclusions.

## File identities and review boundaries

The request’s own hash and all 21 hashes in its §1 table passed `sha256sum` verification before substantive review and again at completion. Branch and HEAD matched. No checker, test, mutant runner or other repository program was executed. No file was created, edited, renamed or deleted; no writing Git command was run.

SHA-256 identities of reviewed repository files, including partially reviewed documents:

```text
b6cf4c6b8ed5af689246ab9809235d86e6e9e138433c727116a8a76ad868fdcf  workplans/active/UPMS_Review_Request_Gate0_Specification_1_29.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
1f161cf781c13e1c16c5c28ebda1f09eb412f703d434f724622b5096b2fe6522  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25.md
693281c588ecd5f49ffa32692026a0deeb126950efc569812697aa6bd24ccc5f  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25_Change_History.md
69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md
4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md
32492dab0a958da96e748cd0112c8b5508dc99b5db4eb68abb2a2bb697cd9aa4  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md
96c5cbd61d6e9b7002e7a68f53923de2da7299dade47695045b4045c80bc8572  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27_Change_History.md
2e8bfa29c0cd54d97964d501cfad260255220f61e817dfcd050db8e2a125408d  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_31.md
411f2f6642721d556bbd27c4aaf8e2004f4aefc4b2d28588617c7a4bd0c1f3fe  tools/hostcheck/upms_hostcheck.py
34a870268a07dd7e27cd63454f42242c3c0c6cf20cf8059dea25e463ced8335f  tools/hostcheck/test_upms_hostcheck.py
c6143f9de2537c3a2c8df37478eff997acd4bee15de457570b02450292bfbc1c  tools/hostcheck/TEST_MATRIX.md
ed6feae0bce735099faf7d6f80467862422b4c337a385c53a0ac8dccc048e01c  tools/hostcheck/mutants.py
bb9c5db47e597191e863e6b2748617831109b0ccbfabad6b4620b8ac1f0f87ff  tools/hostcheck/README.md
d3eb59c60a6b8bf51f27d65d151c69ff359de89804f0e9a710f8a07600073a4a  probes/gate0/results/hostcheck_mutants_2026-11-06.md
de6807511b21ac1ba00b8ae11003e548ea5502bb0568967f76073c2540a42126  probes/gate0/results/hostcheck_2026-11-06.json
1521773ca35be2ef7b37fd51cce91101b3f792e3513627de23957541640483ec  workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md
0a35e2767176c134153601e85d95a929bdf289c144fee930f8f9baa526c8c34a  workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md
a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8  workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md
15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4  workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md
1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f  workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md
cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c  workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md
fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4  workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md
```

Additional local methodology/context inputs, carrying no UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
```

Memory supplied review-format and scope guidance only; no historical technical conclusion was adopted from it.

**Read:** the complete checker, unit tests, mutant runner, matrix and README; D4 §16.1 and the host-check portions of §20, with §9.6 for confidentiality context; evidence §1, HC-1 in §4.11, §7, Appendix B’s status definition and C-16.1 rows; the relevant dispositions and behavioral edits in the supplied change histories; profile status, host snapshot and outstanding Gate 0 obligations; the supplied reviews and owner records; the diagnostic JSON; mutation control/classifier results, scored summaries and selected detailed reruns.

**Parts not read or not re-audited:** D4 and evidence outside that scope, apart from incidental excerpts; the change histories’ repeated unrelated inventory rows and all editorial history text; predecessor specifications independently of the supplied change maps; D1, D2, architecture core and annexes; underlying feasibility probes and unrelated profile claims; every mutation traceback and repeated rerun list as a separate forensic audit. I did not reconstruct the change maps byte-for-byte.

Supplementary primary-source web references were consulted for systemd parsing and cryptsetup semantics. They are linked where used and are not frozen package artifacts. The installed host versions were not independently established.

All counterexamples and predicted mutant outcomes below are **static constructions**, not reviewer-executed observations.

## Serious Challenge

### SC29-D4-01 — A recognized cryptsetup type does not establish encryption

**Severity:** blocking false-assurance defect.  
**Owner:** D4 §16.1’s encryption criterion, its implementation and HC-1(a).

D-144 requires warnings about “unencrypted swap”. D4 §16.1 says:

> “`OK` means the safe state was established.”

Its revised swap row nevertheless specifies:

> “A device-mapper layer counts as dm-crypt only by a recognized encrypting type in its cryptsetup UUID (`LUKS1`, `LUKS2`, `PLAIN`, `TCRYPT`, `BITLK`, `FVAULT2`)”

`encryption_of`, checker lines 144–147, treats membership in that type set as sufficient and returns `ENCRYPTED` without examining the active cipher.

**Counterexample trajectory.**

1. A cryptsetup plain mapping uses `cipher_null-ecb` over an otherwise unencrypted disk.
2. Its cryptsetup-generated identity has type `PLAIN`, such as `CRYPT-PLAIN-swapnull`.
3. That mapping is used as swap.
4. `encryption_of` returns `ENCRYPTED` solely from the type.
5. `check_swap` emits `OK`, with “entirely on encrypted storage”, although the mapping provides no confidentiality.

This does not require forged sysfs metadata or a malicious replacement executable. Cryptsetup supports null-cipher mappings: its own mode tests exercise them. Its v2.7.0 device-mapper implementation explicitly distinguishes this case and contains the diagnostic “Activated dm-crypt device with cipher_null. Device is not encrypted.” The kernel null cipher copies input bytes unchanged. [Cryptsetup mode tests](https://gitlab.com/cryptsetup/cryptsetup/-/blob/coverity_scan/tests/mode-test), [cryptsetup v2.7.0 backend](https://raw.githubusercontent.com/mbroz/cryptsetup/v2.7.0/lib/libdevmapper.c), [Linux v6.6 null cipher](https://raw.githubusercontent.com/torvalds/linux/v6.6/crypto/crypto_null.c).

**Consequence.** The repaired distinction between encryption, integrity and verity is useful but insufficient. The same inference also supplies incorrect encrypted-destination information for hibernation and incorrect disk-encryption information. Merely passing through a dm-crypt target is not equivalent to receiving confidentiality protection.

This is a challenge to the proposed specification’s classification rule as well as its implementation: the rule calls the listed types “encrypting” and makes their UUID identity the concrete evidence, without resolving the supported null-cipher case.

**Bounded repair.** Specify what evidence establishes an effective encrypting mapping, including cipher and relevant mapping coverage. When the permitted unprivileged, read-only observations cannot establish that, report `UNKNOWN`; do not silently add privileged commands or subprocesses contrary to §16.1. Add a genuine-encryption/null-cipher pair with the same cryptsetup type, and exercise swap, hibernation and disk reporting. Preserve the integrity/verity distinction.

**Disposition:** open. R28-03 is only partially closed. No D1 or D2 change is needed; the earliest affected owner is D4.

## Findings

### R29-01 — The repaired systemd reader can still hide an effective collecting setting

**Severity:** high; false `INFO`.  
**Locations:** checker `logical_lines`, lines 499–514; `coredump_config`, lines 482–495; crash-configuration fixtures and HC-1(a).

D4 §16.1 requires the **effective** `[Coredump]` configuration to set both `Storage=none` and `ProcessSizeMax=0`. D-146 states:

> “A temporary plaintext core counts as kept.”

**Counterexample A: a comment ending in a backslash.**

```ini
[Coredump]
Storage=none
ProcessSizeMax=0
# operational note \
ProcessSizeMax=1G
```

Systemd skips the comment before evaluating continuation. It therefore processes the final assignment. The checker instead starts a continuation from the comment, joins the final assignment into it, and subsequently discards the combined comment. It retains `ProcessSizeMax=0` and reports non-retention.

**Counterexample B: two trailing backslashes.**

The following `X-Note` line ends in two literal backslashes:

```ini
[Coredump]
Storage=none
ProcessSizeMax=0
X-Note=\\
ProcessSizeMax=1G
```

Systemd’s escape-state scan does not continue this line. The checker tests only `endswith("\\")`, joins the next assignment into `X-Note`, and again retains zero.

Both distinctions are present in the inspected systemd v249 and v255 parsers. These are source-derived comparisons, not claims about a reproduced pilot-host crash. [Systemd v249 `config_parse`](https://raw.githubusercontent.com/systemd/systemd/v249/src/shared/conf-parser.c), [systemd v255 `config_parse`](https://raw.githubusercontent.com/systemd/systemd/v255/src/shared/conf-parser.c).

**Consequence.** Both constructions suppress the warning required for temporary core processing. The original R28-01 examples are repaired, but the effective-configuration claim remains false.

The new fixtures distinguish a comment *inside an existing continuation*. They do not distinguish a comment that the checker incorrectly treats as *starting* one, or an escaped final backslash. The three related mutants reverse implemented choices; they do not expose these remaining parser differences.

**Bounded repair.** Match the supported parser’s comment ordering and continuation semantics, or return `UNKNOWN` for uninterpreted forms. Add both examples with independently derived effective-value oracles. Review other parser termination and malformed-input behavior before again claiming equivalence to systemd. Clarify §16.1’s continuation shorthand accordingly; no warning-severity decision is outstanding.

### R29-02 — Substring matching applies systemd’s configuration to a different handler

**Severity:** high; false `INFO`.  
**Locations:** checker `check_core_dumps`, lines 387–392, and `dumps_kept`, lines 438–443.

D4 §16.1 permits information when:

> “the handler is configured to keep nothing”

**Counterexample trajectory.**

1. `kernel.core_pattern` names an executable such as `/usr/local/bin/systemd-coredump-with-copy`.
2. This custom wrapper retains a copy of its input, then forwards it to systemd-coredump.
3. Systemd-coredump itself is configured with `Storage=none` and `ProcessSizeMax=0`.
4. The checker extracts the wrapper’s basename.
5. The condition `"systemd-coredump" in handler` succeeds. The checker applies systemd’s configuration to the wrapper and reports that the selected handler keeps nothing.

This construction uses a different, descriptively named executable. It does not require replacing or impersonating the standard systemd binary.

**Consequence.** Even a perfectly repaired configuration parser would not establish the behavior of the handler actually selected by the kernel. The existing fixtures use the standard handler name and never discriminate a similarly named custom handler.

**Bounded repair.** Restrict configuration-specific interpretation to the supported handler identity. Do not infer systemd behavior from substring membership. An unrecognized wrapper must not receive non-retention information from another program’s configuration. Add a lookalike-handler negative fixture and preserve the ordinary systemd positive case.

### R29-03 — The fixture’s outer directory still affects transport classification

**Severity:** medium; evidence-isolation defect.  
**Locations:** `FakeHost.setUp`; checker `network_block`, lines 210–212 and 246–250; mutant-runner temporary-directory construction.

The direct R28-05 repairs are substantive: the sync search stops at the fixture base, and entry-point environments no longer inherit the client-root variables. They do not isolate all interpretation from the outer filesystem.

**Counterexample trajectory.**

1. The test process uses an existing temporary directory whose path contains `iscsi`, for example `/tmp/iscsi-fixtures`.
2. `FakeHost` creates its base and fake sysfs beneath that directory.
3. A fixture creates an ordinary SATA disk under its fake `/sys/devices/.../ata...` hierarchy.
4. `network_block` searches the entire physical `realpath`, including the fixture-container prefix.
5. The outer `iscsi` substring causes an immediate `"network"` result.
6. Tests such as `test_local_ok` fail for an unchanged checker.

The mutant runner’s own initial `M = tempfile.mkdtemp(...)` can inherit the same prefix. Adding a nested `Dropbox` directory does not remove it.

Conversely, an outer prefix containing a local marker can supply evidence that belongs to the fixture container rather than the simulated device.

**Consequence.** Fixture results still depend on an unrelated outer pathname. The retained successful control demonstrates the chosen environment, not general isolation. This does not invalidate that control’s existence or demonstrate a false production result under the ordinary root `/`.

**Bounded repair.** Interpret sysfs topology relative to the supplied host root, excluding the fixture-container prefix. Test identical fake topology under outer names containing both remote and local transport markers. Preserve the sync-boundary and explicit-environment repairs.

`TestDeviceNodes.test_real_nodes` also deliberately inspects live `/dev`; identify that as a live smoke check rather than including it in an unrestricted isolation claim.

### R29-04 — The LUKS2 subdevice rule lacks a discriminating assertion

**Severity:** medium; evidence-completeness defect.  
**Locations:** `test_only_dm_crypt_types_encrypt`, test lines 239–254; mutant definition at `mutants.py:94`; HC-1(a), matrix dm-identity row and C-16.1-4.

D4 §16.1 explicitly requires:

> “integrity, verity and LUKS2 integrity subdevices encrypt nothing and are followed to their storage”

The test creates:

- `dm-22`, a `CRYPT-SUBDEV-...` layer over a plain disk;
- `dm-23`, a `CRYPT-LUKS2-...` layer over `dm-22`.

It then asks only whether **dm-23** is encrypted. `encryption_of` returns immediately for the outer LUKS2 layer, so this assertion never examines dm-22.

**Discriminating counterexample.** Add only `SUBDEV` to `CRYPT_ENCRYPTING`, leaving `INTEGRITY` and `VERITY` unchanged. Static inspection predicts that this wrong concretization survives the supplied unit suite: its sole SUBDEV fixture is behind the outer layer’s early return.

The retained mutant adds all three types together. The first integrity assertion catches it, which cannot establish that the subdevice duty is independently discriminated.

**Consequence.** The matrix’s claim that subdevices are followed is stronger than its cited assertion. This gap exists independently of SC29-D4-01; the current implementation handles SUBDEV correctly, but the evidence would not detect the stated regression.

Evidence §7 requires separate mutation of duties when a row contains several:

> “where a row lists several duties, each duty is mutated separately.”

**Bounded repair.** Assert the standalone SUBDEV result over plain storage and over encrypted backing, including an unresolved backing case. Use separate mutations for distinct non-encrypting types. Retain the positive LUKS2-over-integrity case, but do not count it as evidence that the integrity subdevice itself is non-encrypting.

## Disposition of every package 1.28 finding

“Closed” here means the cited defect is repaired in the inspected text and source, within the static-review boundary.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **SC28-EV-01** — unattributed timeout credit | **Closed for the identified defect** | HC-1 now requires attribution. The runner records phases, requires recurrence in the same behavioral test body against the mutant, and requires completion against the unchanged checker. Setup timeouts and unchanged-checker body stalls are rejected. The retained genuine reaping hang has the required paired record. |
| **R28-01** — systemd parsing | **Partially closed** | Exact section names and the original continuation example are repaired. R29-01 supplies further false-information paths; R29-02 independently defeats handler/configuration binding. |
| **R28-02** — SRP accepted from an SCSI name | **Closed for the cited production trajectory** | A name alone no longer establishes locality. The SRP fixture is unknown, while SATA, USB and virtio-scsi fixtures are positive. R29-03 concerns fake-root isolation, not a demonstration that the ordinary production SRP trajectory remains accepted. |
| **R28-03** — all `CRYPT-` mappings treated as encrypted | **Partially closed** | Integrity and verity are no longer accepted merely from their common prefix. SC29-D4-01 disproves the remaining type-only inference; R29-04 identifies missing discrimination of the SUBDEV duty. |
| **R28-04** — unapplied apport setting | **Closed** | Active apport warns despite `enabled=0`; the action requires applying and checking the change. |
| **R28-05** — filesystem/environment isolation | **Partially closed** | Sync ancestors and client-root inheritance are repaired. Transport matching still uses the outer fixture pathname: R29-03. |
| **R28-06** — partial acceptance of malformed swap tables | **Closed** | All row shapes and numeric fields are validated before any row is judged. Both malformed-row orders are explicitly asserted. |
| **R28-07** — README categorical overstatements | **Closed for the cited statements** | The named unknown branches and attributed-timeout rule are now described. A separate minor drift remains: the README and runner introduction still say thirteen classifier packages, whereas the implementation and retained record contain sixteen. |

The claim that **every package 1.28 finding is closed without a new defect is falsified**.

The earlier Gemini PASS does not override these trajectories. Its package 1.28 conclusions about effective parsing and fixture isolation were broader than the evidence supported. Conversely, the present timeout and apport repairs deserve credit; they should not be rejected merely because other parts remain defective.

## Evidence assessment and retained strengths

The timeout repair is materially stronger. The retained record contains a 133-test control, sixteen successful classifier checks and 66 scored mutant catches. Its reaping-hang entry identifies `test_next_run_does_not_wait_for_a_still_pending_process`, records another body hang against the mutant, and records normal body completion against the unchanged checker. I found no basis in the inspected paths to retain SC28-EV-01’s original unconditional-timeout objection.

Those counts are author-recorded results. They do not establish completeness: R29-04 supplies a specific omitted mutation, and SC29-D4-01 and R29-01 expose oracle distinctions absent from the fixtures.

For the ordinary hosts specifically requested:

- SATA and USB-attached SATA reach recognized local interfaces.
- Virtio-blk and virtio-scsi have positive recognition paths.
- An NVMe partition is followed to its disk; a controller reporting PCIe is accepted.
- Ordinary LUKS2 swap is accepted, including a LUKS2 layer above an integrity subdevice.

I found no new rejection of those supported shapes in the ordinary root `/` case. This is a static assessment of the inspected topology paths, not hardware qualification.

The supervisor’s bounded-message validation, deadline checks, first-result rule and retained collection duty remain meaningful protections. No new blocker was established in those mechanisms. Daemon integration, syscall tracing, periodic invocation, status notices and agent-result exclusion remain separate unexecuted duties.

Appendix B explicitly says:

> “**No status records execution**”

That distinction is coherent. Its `covered` status cannot supply the executions that evidence §1 requires, nor does a named test’s existence establish the adequacy of its oracle.

The diagnostic JSON binds the reviewed checker digest and records eight warnings, no unknowns, four information findings and three OK findings. Profile §3.1 accurately summarizes that snapshot. Neither document establishes the current host state or closes the constructed counterexamples.

## Decisions

| Object | Decision | Reason |
| --- | --- | --- |
| **D4 0.25, within §16.1 and the host-check portions of §20** | **NO-PASS** | SC29-D4-01 challenges the encryption criterion. In addition, §16.1 selects the reviewed checker logic as its initial default, and that logic permits false non-retention information. |
| **Evidence 1.27, HC-1 and C-16.1 rows** | **NO-PASS** | The timeout-contract repair is sound for the identified defect, but encryption and configuration oracles remain incomplete, fixture isolation remains incomplete, and the subdevice duty lacks independent discrimination. |
| **Checker and its tests as §16.1’s initial default** | **NO-PASS** | SC29-D4-01 and R29-01/R29-02 permit false reassurance; R29-03/R29-04 weaken portability and completeness of the supporting evidence. |
| **Complete closure of package 1.28** | **NO-PASS** | R28-01, R28-03 and R28-05 remain partially closed. |

These decisions follow from concrete static defects. The prohibition on reviewer execution is **not itself** the reason for NO-PASS.

D4 0.22 and evidence 1.24 remain the recorded ratified texts until the owner changes that authority. Ratification binds their recorded hashes, not the current contents of reused tool paths. This review neither promotes the proposed successors nor rescinds an owner decision.

## Profile 0.31 and Gate 0

Profile 0.31 remains **PROPOSED, unaccepted and unratified**. Its diagnostic snapshot agrees with the retained JSON, and it correctly distinguishes the owner’s intent to disable swap from an accomplished change.

Gate 0 remains **NO-PASS / not passed**. The secondary-node identities, endpoints and failure domains, OpenBao deployment, dependent probes P-2/P-3/P-8/P-10 and the required findings ledger remain outstanding. Their underlying evidence was not requalified here.

The host’s warning count is not itself a new gate: D-144 expressly makes these findings advisory. Repairing the checker does not authorize host remediation, deployment, qualification or acceptance.

## Questions for the owner

1. Will D4 require effective encryption evidence beyond a cryptsetup type, retaining `UNKNOWN` where the permitted observations cannot distinguish a null cipher or otherwise establish protection?
2. Which systemd versions and handler identities will the initial checker support? Uninterpreted configurations and custom wrappers must not receive non-retention assurance from unsupported assumptions.
3. What machine, site, endpoints and failure-domain arrangement will bind the secondary services, and when will the OpenBao and dependent Gate 0 evidence be supplied?

D-144 through D-146 already settle the warning policy relevant to these findings. No further severity-policy decision is needed to repair the parser, handler matching, fixture isolation or missing assertions.

This review produced no executable variants and ran no experiments. It inspected the supplied repair package and retained results, and constructed counterexamples plus one predicted surviving single-choice mutant. Earlier author search and selection history was not reconstructed. Findings are asserted by Astra from static source analysis; closure requires a newly bound successor and discriminating evidence, not this review’s own acceptance.

