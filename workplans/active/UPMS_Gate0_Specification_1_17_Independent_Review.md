# UPMS Gate 0 Specification Package 1.17 Independent Review

**Reviewer family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `4c0e94c6d5e420c2823157740379766b3fe285d2`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.16 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family, but repeated participation creates familiarity and common-mode limits. No subagents were used.

The request’s own SHA-256 and all 15 file hashes it binds were checked with `sha256sum` before substantive review. All matched. The 15 bound hashes were checked again during review and still matched.

| Reviewed file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `workplans/active/UPMS_Review_Request_Gate0_Specification_1_17.md` | `6360162e33c1e91233211da800cc31a139c9db9dc52bebdc9d86d84df9633d88` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17.md` | `2cd1a08e16156f1b0443ea71c1f181f8220c090edf6fdf6e4a58dc3994bfd5ad` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17_Change_History.md` | `d2fc063b8791a2ab650cbb0f0a8cd8e136408e21e3853538ff5510aa8f48905d` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15.md` | `c9c1a8ba61495818bdee9c5be81757c72a87af9b60b9e43f4e0fb6755ac5baaf` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15_Change_History.md` | `ea8e1f2fe34adc64e031281f3f412f9d80f5c89d251e6352c5a68aff0f0e4517` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_19.md` | `7169845d01a2b5dc24299b46987820fd818b4dc2722de13359548cb9a76f603b` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_19_Change_History.md` | `f63fa344c4a9fa3b5aeca43c5f16faa3bf3b98889216fe61f726ba7429c2e4a7` |
| `tools/hostcheck/upms_hostcheck.py` | `702c56063c1172723ee590cc52316ad6827504b9b7693d554f9feb941c23459a` |
| `tools/hostcheck/test_upms_hostcheck.py` | `da27caae1d8e694b286c785a1d6029f02f9fc7641ca4d3809c19206ac33f31ac` |
| `tools/hostcheck/README.md` | `017934926badb4f642a0bb927f50de4b06783a59e727b0fcbcee48142277caed` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_14.md` | `39286bae2d6258ce589f24a48a86164c45823d075a5aafdac909dd12a4459974` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_18.md` | `1f550d61d059a4c73f1c080abdd11f7765f5ddace9f1481b7a135cf82081e1e3` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |

**Read and coverage boundary:** I read the request, `AGENTS.md`, both owner-decision records, the complete checker, tests and README; reviewed the changed documentary passages and their operative dependencies, including core §14.1, D4 §9.6, §16.1 and §20, HC-1 and the six new Appendix B rows. Supporting D4 process, authentication and configuration text was also inspected. The three change maps reconstruct their successors byte for byte: six D4 edit pairs, six evidence edit pairs and four profile edit pairs.

**Parts not read or re-reviewed:** unchanged inherited D4 and evidence text was not comprehensively re-reviewed; neither was unchanged quoted Appendix B material in the change map. I did not read the whole architecture core, D1, D2, the architecture annexes, earlier independent-review records, or the raw records behind the author’s checker run and claimed test result. Profile passages outside the changed bindings and relevant host, runtime and outstanding-gate context were not comprehensively reassessed.

I did not execute or import the checker, run its tests, inspect private session contents, or verify the actual host configuration. No file was created, edited, renamed or deleted, and no writing Git command was run.

## Serious Challenge

### SC-HC-01 — The proposed D4 contract declares zram safe without checking its persistent backing storage

**Severity:** High.  
**Earliest affected owner:** D4 specification §16.1; consequential changes are required in the checker, tests and evidence.

D4 §16.1’s swap row states:

> `WARN` for each swap file or partition not on a dm-crypt device; zram is `OK`

The implementation, lines 107–109, recognizes a pathname beginning `/dev/zram` and immediately emits:

> `Swap %s is compressed RAM (zram), not written to disk`

That claim is materially false for supported Linux configurations. Zram can write pages to a configured backing device; the kernel documents `backing_dev` and writeback of idle or incompressible pages. Compression provides no confidentiality protection for those pages. [Linux kernel zram documentation, “writeback”](https://docs.kernel.org/admin-guide/blockdev/zram.html#writeback)

**Counterexample trajectory:** `/dev/zram0` is active swap, with writeback enabled onto an unencrypted partition. UPMS keys or decrypted pages enter zram and are subsequently written to that partition. The checker never reads the backing-device configuration and returns `OK`, expressly asserting that nothing is written to disk. `test_zram_ok` supplies no backing-device fixture and requires that result.

**Consequence:** the contract, implementation and positive test agree on false reassurance about a confidentiality exposure that D-144 expressly asks UPMS to report. Zram writeback is also a concrete important host setting omitted from the check.

**Bounded repair:** revise the D4 rule before repairing its concretization. Identify the actual zram device and inspect its backing configuration. Distinguish verified RAM-only operation, persistent backing whose encryption is established, unencrypted backing, and unavailable information. Add discriminating fixtures and expected messages for each. Neither this repair nor D-144 requires changing the host configuration.

This challenges the proposed D4 concretization. It does **not** establish a defect in D-143’s scope principle or require mandatory host disk encryption.

## Findings

### HC-F01 — One encrypted slave is incorrectly treated as proof that an entire device is encrypted

**Severity:** High.  
**Location:** `upms_hostcheck.py`, lines 59–86, consumed by swap and disk checks.

`block_dev_is_encrypted` documents and implements an existential test: an encrypted device anywhere below the queried device causes immediate success.

**Counterexample trajectory:** a logical device joins two underlying devices, one dm-crypt mapping and one raw partition. A swap area spans both. Recursion encounters the encrypted child and returns `True`, without establishing protection for the raw child. `check_swap` consequently reports `OK`.

Linux device-mapper supports joining ranges from separate underlying devices, so this is a realizable topology. [Linux kernel dm-linear documentation](https://docs.kernel.org/admin-guide/device-mapper/linear.html)

The helper also discards unresolved child results and treats an unreadable slaves directory as an empty directory. That cannot establish the claimed encryption state.

**Consequence:** pages can reach unencrypted storage while the checker says the swap is encrypted.

**Bounded repair:** establish encryption coverage for every relevant storage path or extent. A verified cryptographic boundary covering the complete queried device can terminate that path; an encrypted sibling cannot establish protection for another sibling. Unsupported or incompletely observable topologies must remain `UNKNOWN`. Add mixed, fully protected and unresolved multi-device fixtures. The current tests exercise a direct `CRYPT-` UUID only; none exercises slave traversal.

### HC-F02 — Hibernation severity is not derived from the hibernation destination

**Severity:** High.  
**Location:** D4 §16.1 hibernation row; `upms_hostcheck.py`, lines 131–144.

The operative table distinguishes:

> `WARN` when a resume device is configured and swap is unencrypted; `INFO` when it is configured on an encrypted device

The implementation never checks the configured resume device’s encryption. It asks whether **any** active-swap finding has level `WARN`, then emits `INFO` otherwise.

**Counterexample trajectories:**

1. Hibernation support and a resume device are visible, but swap inspection returns `UNKNOWN`. No swap warning exists, so hibernation becomes `INFO` without any evidence that its destination is encrypted.
2. An encrypted resume destination coexists with unrelated unencrypted swap. The unrelated warning determines the hibernation result, even though it establishes nothing about the image destination.
3. Hibernation is supported and the two inspected resume indicators are absent. The checker asserts that “no memory image is written.” That exceeds what those observations establish: resume configuration can be supplied through userspace, including mechanisms the checker does not inspect. [Kernel swap-suspend documentation](https://docs.kernel.org/power/swsusp.html), [systemd hibernate-resume documentation](https://www.freedesktop.org/software/systemd/man/latest/systemd-hibernate-resume.service.html)

The third example concerns the checker’s general Linux claim; it is not a claim that the bound Ubuntu host uses a particular newer systemd mechanism.

**Consequence:** the owner cannot rely on the result to distinguish an encrypted hibernation image from an unresolved destination.

**Bounded repair:** specify that the image destination governs the result, resolve that destination and its storage protection, and preserve uncertainty. Distinguish “no configured destination observed” from “hibernation cannot write an image.” Test encrypted, unencrypted, unresolved and mixed-swap cases independently.

### HC-F03 — Unreadable settings are repeatedly omitted or converted into known-looking results

**Severity:** High.  
**Location:** D4 §16.1; multiple checker functions.

The operative rule is explicit:

> a setting that cannot be read is `UNKNOWN`, never assumed safe

Static inspection shows several violations:

| Unavailable observation | Current behavior |
| --- | --- |
| `/sys/power/state` cannot be read | Converted to `""`; hibernation reports `OK` because `disk` is absent |
| Resume indicators cannot be read, while hibernation support is visible | Missing observations can produce `OK` for no configured resume device |
| `/sys/kernel/kexec_crash_loaded` cannot be read | The kernel-dump subcheck disappears from the report |
| Data-directory device or encryption state cannot be established | `check_disk` reports that the disk “is not encrypted” |
| A known client-record directory cannot be statted because an ancestor is inaccessible | Directory predicates can return false; the result can become `OK`, “No known agent-runtime session records found” |

Python explicitly documents that pathname existence checks can return false on permission failures. Such predicates do not provide the present/absent/unreadable distinction required here. [Python 3.12 pathname documentation](https://docs.python.org/3.12/library/os.path.html#os.path.exists)

**Counterexample trajectory:** the checker cannot read hibernation capability or kernel-dump state. It nevertheless returns a safe-looking hibernation result and omits the unresolved kernel-dump observation. The warning count can be zero.

**Bounded repair:** preserve unavailable and malformed observations through each decision, and report unresolved subchecks explicitly. Separate confirmed absence from inspection failure. Test unreadability at each required source, rather than only missing `/proc/swaps` and Yama configuration. Isolate individual check failures so one exception does not discard the whole report.

### HC-F04 — Mount parsing and filesystem classification miss required warnings

**Severity:** High.  
**Location:** D4 §16.1 data-directory row; `upms_hostcheck.py`, lines 182–232.

The contract requires a warning for a data directory:

> on a network or user-space file system

**Counterexample trajectories:**

1. An NFS mount is at `/srv/team space`. Its mountinfo pathname is escaped, while `os.path.realpath(data_dir)` contains the actual space. The parser compares the two without decoding mountinfo escapes, misses the NFS mount and selects the local root filesystem. It reports `OK`. Kernel mountinfo generation explicitly escapes pathname whitespace and backslashes. [Linux mountinfo implementation](https://raw.githubusercontent.com/torvalds/linux/master/fs/proc_namespace.c)
2. The mount type is `fuse` or `fuseblk`. Neither is in `NETWORK_FS`, and neither begins `fuse.`. Both pass into the branch that calls the filesystem local and emits `OK`. Both are documented FUSE filesystem types. [Linux kernel FUSE documentation, §1.3](https://docs.kernel.org/filesystems/fuse/fuse.html#filesystem-type)
3. The mount type is `fuse.gocryptfs`. The code expressly exempts it, although the contract contains no exception for this user-space filesystem. Encryption alone does not establish the storage location or durability properties that the warning’s explanation discusses.

The classifier also labels every unrecognized type “local”; absence from a network-filesystem list is not evidence of locality.

**Bounded repair:** correctly parse and decode mountinfo, handle FUSE types consistently with the contract, and avoid certifying unknown types as local. If a filesystem exception is intended, specify its reason and limits before implementing it. Add fixtures for escaped mountpoints, generic FUSE types, the explicit exception and an unrecognized type.

The cloud-name and marker checks can provide useful positive hints. Their negative coverage should remain explicitly heuristic: custom sync roots, aliases and configurations outside the marker list are not excluded by these checks.

### HC-F05 — Read-only behavior is substantially supported by the source; “never blocking” lacks failure and latency containment

**Severity:** High for the proposed integration’s availability guarantee.  
**Location:** D-144 §3; D4 §16.1; `upms_hostcheck.py`, particularly lines 200–297.

D-144 requires that the checker:

> never blocks UPMS on a host setting the owner may accept

The inspected checker contains no explicit host-setting writes, subprocess execution or remediation execution. Its ordinary output is diagnostic output. **I found no source-level path that deliberately changes a host setting.**

However, the check runs synchronously and has no time budget or failure boundary. Client discovery recursively walks session trees merely to count files. Its file-count threshold does not bound traversal through empty directories or latency of individual filesystem operations. Data-directory resolution, marker inspection and session-directory inspection can encounter unavailable network or user-space storage. Kernel documentation describes FUSE operations stalling when their filesystem is unresponsive. [Linux kernel FUSE documentation, §§1.5–1.6](https://docs.kernel.org/filesystems/fuse/fuse.html)

**Counterexample trajectory:** a known session-record path points into an unavailable filesystem. A synchronous call to `run` waits there. An integration that invokes this initial-default logic before completing startup waits as well. Neither §16.1 nor HC-1 specifies how that failure is contained.

This is a permitted integration failure, not an observation that an implemented `upmsd` currently blocks.

**Bounded repair:** specify that inspection cannot hold startup or service progress, including when inspection hangs or fails. Define bounded work and observable incomplete-check status, with execution isolated from service-critical work. Remove unnecessary recursive counting where directory presence suffices. Test a stalled dependency and a failing check through the eventual real integration.

`--strict` deliberately returns 1 on a warning. That does not itself stop UPMS, but the README’s unqualified “warnings never block anything” needs narrowing, and the UPMS integration must not use that status as a start/service prerequisite.

The standalone tool’s lack of a daemon scheduler is **not**, by itself, a defect: D-144 expressly authorized building the standalone form now.

### HC-F06 — HC-1 and Appendix B overstate discrimination of the new duties

**Severity:** High.  
**Location:** evidence §4.11 HC-1; Appendix B C-16.1-1 to C-16.1-6; unit tests.

Appendix B C-16.1-1 marks this obligation `covered`:

> Host check runs at every start, every 24 h and on `upms hostcheck`

Its mapped case, HC-1(b), starts `upmsd` and changes a setting. It specifies no clock advancement, 24-hour observation or assertion of periodic execution. A mutant that omits periodic checks can satisfy the stated case. A single startup likewise does not discriminate the every-start duty.

C-16.1-4 combines all check-level behavior, unreadability and non-Linux behavior. HC-1(a)’s concrete examples do not supply the destination, topology and failure cases needed to discriminate HC-F01 through HC-F04. “Every level” is not an independent oracle for those semantics.

HC-1(c)’s before/after snapshot also cannot establish that the checker never wrote a setting. A mutant can change and restore a setting between snapshots. The unit `test_read_only` compares only modification times and sizes under its two fake trees; it does not observe attempted writes, changes outside those trees or temporary changes.

**Unit-test coverage:** I counted 21 test methods in the source. They do not exercise slave traversal, swap-partition inspection, zram backing storage, an encrypted hibernation destination, unavailable hibernation inputs, systemd-coredump handling, disk-encryption results, administrator discovery, backup discovery, non-Linux behavior or stalled checks. Some positive expectations directly encode challenged behavior, notably unconditional zram safety and the no-resume conclusion.

**Bounded repair:**

- Add explicit periodic and repeated-start stimuli and assertions.
- Give the storage and hibernation cases independently justified expected results.
- Exercise unreadability for every required observation and non-Linux startup.
- Observe or deny mutating operations, rather than relying exclusively on final snapshots.
- Exercise timeout/failure containment.
- Map each distinct duty to a discriminating case before retaining its `covered` status.

HC-1’s service, CLI, logging and agent-tool assertions remain future integration evidence. The standalone tests do not implement them, and the author’s reported 21 passing tests cannot substitute for them. Evidence §7 correctly says a case that did not run is a gap; this review supplies no execution result for HC-1.

### HC-F07 — The ptrace warning contradicts the operative non-dumpable-process contract

**Severity:** Medium.  
**Location:** D4 §9.6; `upms_hostcheck.py`, lines 170–179; README.

D4 §9.6 requires:

> All four UPMS processes (`upmsd`, `upms-worker`, `upms-mcp` and `upms`, §3.1) disable crash dumps (`RLIMIT_CORE` = 0 and the process marked non-dumpable) at start, before any key or memory content reaches them

At Yama scope 0 the checker says:

> Any program you run, not only UPMS, can read UPMS's keys and decrypted caches.

That conclusion omits the non-dumpable restriction. Classic same-UID ptrace attachment still requires the target to be dumpable. Yama scope 1 adds relationship restrictions; it does not establish universal protection against every process. [Linux kernel Yama documentation, “ptrace_scope”](https://docs.kernel.org/admin-guide/LSM/Yama.html#ptrace-scope)

**Counterexample trajectory:** a conforming UPMS process is non-dumpable. An ordinary same-UID peer cannot newly attach merely because `ptrace_scope` is 0, yet the checker tells the owner it can read UPMS keys.

**Consequence:** the warning misstates the protected boundary and the effect of its recommended host change.

**Bounded repair:** retain the D4-prescribed scope-0 warning where appropriate, but explain its applicability to dumpable external clients holding released memory. Distinguish that residual from UPMS’s required non-dumpable state and privileged inspection. Do not weaken §9.6 or make the host change mandatory.

### HC-F08 — Non-Linux behavior and remaining coverage claims do not match the contract

**Severity:** Medium.  
**Locations:** D4 §16.1; `upms_hostcheck.py`, lines 20, 235–294.

D4 §16.1 states:

> On a host other than Linux every check is `UNKNOWN`.

The module imports `grp` and `pwd` before checking the platform. These are Unix facilities; for example, `grp` is unavailable on Windows. Such a host can fail at import instead of producing the promised unknown findings. On supported non-Linux Unix systems, `run` returns one aggregate platform finding rather than a result for every check. [Python 3.12 `grp` documentation](https://docs.python.org/3.12/library/grp.html)

There are additional bounded conformance and coverage issues:

- The disk-encryption table says “`INFO` only,” but an encrypted disk produces `OK`.
- Runtime discovery has four fixed record paths and no input for the profile’s actual record locations. Moving a runtime’s records outside those paths defeats discovery.
- Administrator discovery examines explicit members of three named groups. It does not enumerate primary-group membership or other privilege-granting mechanisms. Python warns that group member lists omit many users whose primary group is the queried group. [Python group-database documentation](https://docs.python.org/3.12/library/grp.html)
- Backup discovery checks three markers. A negative search is not an inventory of external backup mechanisms.

**Bounded repair:** perform platform dispatch before Unix-only imports and produce the specified unavailable-check results. Reconcile the disk result with its table. Bind runtime paths to the configured instance, and describe administrator, backup and synchronization discovery as limited positive heuristics unless stronger inspection is implemented. Do not imply that a negative heuristic search excludes those exposures.

## Confidentiality and parent-contract assessment

D-143 §1 fixes:

> Disk or volume encryption remains an optional extra layer an operator may add, never a precondition.

D-144 §3 requires reporting while preserving that boundary. Those decisions are coherent with a read-only advisory checker. The findings above can be repaired without requiring host changes or extending UPMS’s authority over external files.

Core §14.1 states:

> Stock-client history, logs, provider sessions and local files outside UPMS are named external surfaces; a deletion in UPMS cannot erase text already returned to them, and release records name what was returned.

The external-client warning’s retention boundary follows this parent. The inspected checker does not open session-record contents: it checks directories and counts entries. Cloud-marker detection likewise checks presence rather than reading marker contents. **I found no deliberate path from stored UPMS memory content into a finding.** Findings do contain host metadata, including paths and account names.

The proposed prohibition on agent-facing findings and content-bearing daemon logs is appropriate. The standalone code does not implement those eventual integration boundaries, so their enforcement remains unverified. Direct diagnostic stdout is not, by itself, evidence of an MCP-result leak. This review also makes no claim that UPMS can prevent an agent with independent host access from reading host information elsewhere.

The security boundary reviewed here is host/configuration metadata entering parsers and owner-facing diagnostics. It includes filesystem latency, unavailable observations and output accuracy. No scientific-result conclusion or D1/D2 reassessment was made.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.17** | **NO-PASS** | SC-HC-01 requires correction of a materially false contract rule. Hibernation destination semantics and checker failure containment also need specification closure. |
| **Evidence specification 1.15** | **NO-PASS** | HC-F06 demonstrates duties whose claimed coverage lacks discriminating stimuli or observation; the revised semantics also require additional cases. |
| **Checker and its tests, as the initial default of D4 §16.1** | **NO-PASS** | The source admits false reassurance and contract violations identified above. Existing tests omit important paths and encode some incorrect expectations. No reviewer execution result is claimed. |
| **Profile 0.19** | **PROPOSED; Gate 0 remains NO-PASS** | It is not ratified. The secondary-node and OpenBao bindings and probes P-2, P-3, P-8 and P-10 remain outstanding as recorded. Its new host-check observations are author assertions not independently verified in this review. |

The profile correctly preserves swap as an owner-accepted residual and records the owner’s intention to turn `/swapfile` off. An intention is not evidence that it has been disabled. The new observations should retain a recoverable, content-free execution record and their exact checker identity.

This review does not withdraw the owner’s ratification of **D4 0.16 and evidence 1.14**. It rejects the proposed successors within the requested incremental scope. It grants no implementation acceptance, runtime qualification, deployment authority or Gate 0 passage.

## Evidence strength and limits

The executed review checks established package identity, branch and HEAD identity, and byte-identical change-map reconstruction. The checker and test conclusions are static source analysis supported by explicit counterexample trajectories and primary platform documentation.

The checker and tests were not executed. “21, all passing” remains the author’s reported result; I verified the test-method count only. I evaluated one submitted package, with no executed implementation variants or measured comparative selection. The author’s broader development and selection history was not supplied.

The null envelope covers the requested edits, their relevant parents and the complete standalone source. It excludes live host behavior, real block-device graphs, actual hibernation, actual dump capture, daemon scheduling, output routing and the historical Gate 0 package as a whole. The counterexamples are not claims that these exposures were observed on the pilot host.

## Questions for the owner

1. Should `upms status` and direct-entry notices also surface **`UNKNOWN` and incomplete checks**, so zero warnings cannot conceal failed inspection?
2. Is the desired initial scope a declared set of supported Linux storage layouts with `UNKNOWN` elsewhere, or broader topology support before acceptance?
3. What bounded completion and incomplete-result behavior should govern startup, daily and on-demand inspection when a dependency stalls?
4. Can the author supply a hashed, content-free record supporting profile §3.1’s new observations, while revising the contract, checker and evidence against these findings?

