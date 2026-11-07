# UPMS Gate 0 Specification Package 1.28 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, running through Codex CLI  
**Date:** 6 November 2026  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `e9f3ff1724590cba4f610b34e7a1d913cb71ba86`

I am not `gpt-6.1-sol`, the Codex model that reviewed earlier rounds. I share its OpenAI family, so this review has common-mode limitations and is not cross-family corroboration of its conclusions. I treated the earlier reviews as inputs and checked their claims against the operative text and current implementation.

## File identities and review boundaries

The request’s hash and all 21 hashes in its §1 package table passed `sha256sum` verification before substantive review. They passed again at completion. The branch and full HEAD matched the requested identity.

SHA-256 values for the repository files reviewed, including partially reviewed documents:

```text
305769e30fd8a3827462547d985a124d894783a8381c1760458dff952d729587  workplans/active/UPMS_Review_Request_Gate0_Specification_1_28.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
0f120b85200502faecc1efea0ecaf4ec9ee409fe4c8491bd62b5c9fe15acb7b8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24.md
69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md
4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md
d934e97d80640f0d5801cb20eb38b8b77d4ad292ddc6b461461a35ba64f6386d  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26.md
f53bde34e06a22c2b4de7f108de795424c0e51d33c23c9e823a23e8bb413b430  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26_Change_History.md
ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md
9e68687588777630d4c33419b2745d86b89b663b1dd686d75ed0190dbfa8dc59  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_30.md
7a4a0d1e64b719158b226fd3ef2467776823e1cc61f3ed75069d7f25eff70b47  tools/hostcheck/upms_hostcheck.py
e42dceb2eb3c61b62e2167449fd06d6c04433935eea86aa0b3b85669852c5ed3  tools/hostcheck/test_upms_hostcheck.py
43e719f018432bd85b844be74a5a34289468f0639d1abd5900977a4a1c40ec49  tools/hostcheck/TEST_MATRIX.md
7c3fb48297730db37f6bfe81792f999de0fbedbd74ce6efd67e301bcac7a7beb  tools/hostcheck/mutants.py
d22819a47f384d0e95aab0ab03062d94758a355badec320605f0a4d18c799d76  tools/hostcheck/README.md
24801f6d564ec0ab06db636f07b18dd0fa57c7822fdf7c8a6360dda7c15fe389  probes/gate0/results/hostcheck_mutants_2026-11-06.md
3e13e9dff7a8f49a224c0ebc30d060ab76bb88f5df2e37df6e4785bf4c6ec7f3  probes/gate0/results/hostcheck_2026-11-06.json
a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8  workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md
b19d88f2e60e0095db9445f04c69a20bd45c5891aeda739d86f4ebfb2b5f3fb2  workplans/active/UPMS_Gate0_Specification_1_27_Gemini_Review.md
41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682  workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md
15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4  workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md
1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f  workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md
cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c  workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md
fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4  workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md
```

Additional local methodology/context inputs, outside the review package and carrying no UPMS acceptance authority:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  software-implementation/SKILL.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  software-design/references/architecture-and-design.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  software-design/references/testing-and-validation.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  software-implementation/references/specification-and-implementation.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  MEMORY.md
```

The skill paths above are relative to the local skills directory; `MEMORY.md` is the local memory registry. Memory supplied review-format guidance only. No previous technical conclusion was inherited.

**Read:** the complete checker, tests, matrix, mutant runner and README; D4 §16.1 and the host-check portions of §20, with §9.6 for confidentiality context; evidence HC-1, C-16.1 rows, governing evidence principles and execution/coverage definitions; the relevant changes in both generations of change maps; profile status and relevant bindings; the supplied prior reviews and owner records; the diagnostic JSON; mutation-result summaries and selected detailed reruns.

**Parts not read or not re-audited:** the remainder of D4 and evidence outside that scope; unrelated copied Appendix B rows in the change histories; original D4 0.22/0.23 and evidence 1.24/1.25 documents independently of their supplied change maps; D1, D2, architecture core and annexes; unrelated profile claims and their underlying probes; every detailed mutation traceback as a separate forensic audit. I did not reconstruct either change map byte-for-byte. External primary sources cited below were consulted for the relevant parser, handler and storage semantics, not reviewed comprehensively.

**Execution boundary:** this is static review. I ran no checker, test, mutant, crash, storage probe or repository program. I changed no file and ran no writing Git command. Counterexamples below are traced constructions, not claimed experimental reproductions.

## Serious Challenges

### SC28-EV-01 — HC-1 accepts an unattributed harness timeout as a successful mutation catch

**Severity:** blocking evidence-contract defect.  
**Owner:** D4 evidence specification, HC-1(a), and its mutation-classification implementation.

Evidence 1.26 §1 requires:

> “**Discriminating counterfactuals.** Each case names at least one known-broken variant (a **mutant**) that it must fail”

But HC-1(a) expressly permits:

> “a hang counts as caught; otherwise a catch needs the whole suite loaded”

`mutants.py`, `classify`, implements the exception before inspecting any recorded test outcome:

```python
if rc is None:
    return 'caught (hung)'
```

**Counterexample trajectory.**

1. The unchanged control completes.
2. A subsequent mutant-suite invocation stalls during import or fixture creation—for example, on temporary-directory storage—before reaching the mutated checker behavior.
3. The outer suite timeout expires. No completed outcome or behavioral witness is available.
4. `classify` reports `caught (hung)` without checking loading, test phase, test count, recurrence or an unchanged-checker comparison.

The timeout establishes that the invocation did not complete. It does not establish that the planted defect caused that failure. The ordinary-failure branch correctly demands substantially more evidence.

This exception is material to the retained result: the record includes `caught (hung): reaping holds the report`. That particular mutation plausibly causes the intended hang; I am **not** claiming its observed timeout was spurious. The record nevertheless does not provide the causal discrimination required to exclude the counterexample above. The thirteen classifier examples do not close this timeout-specific gap.

**Consequence.** The unqualified claim that all 58 mutants were behaviorally caught is stronger than the recorded evidence. The record contains 57 ordinary scored catches and one timeout classified under the unconditional exception.

**Bounded repair.** Amend HC-1 and the classifier together. A timeout catch needs a witness that the relevant behavioral boundary was reached and a controlled comparison demonstrating that the mutant stalls where the unchanged implementation completes. Unattributed import, setup, teardown or infrastructure timeouts must remain harness failures or inconclusive results. Add classifier cases that distinguish these outcomes, then retain new evidence. Merely making the README describe the current exception would not repair the evidence contract.

This challenge belongs to D4 evidence. No D1, D2 or D3 change is required.

## Findings

### R28-01 — The systemd reader can invent the effective “keeps nothing” configuration

**Severity:** high; false `INFO`.  
**Locations:** `upms_hostcheck.py`, `coredump_config` and `dumps_kept`; systemd configuration tests; HC-1(a), C-16.1-4 and C-16.1-4a.

D4 §16.1 requires the **effective** `[Coredump]` configuration to set both `Storage=none` and `ProcessSizeMax=0`. D-146’s two-setting condition is present, but its input is not reliably the effective configuration.

**Counterexample A: section-name normalization.**

```ini
[Coredump]
Storage=external
ProcessSizeMax=1G
[ Coredump ]
Storage=none
ProcessSizeMax=0
```

The checker applies `l[1:-1].strip()` to the section name. It treats the second section as `Coredump`, overwrites both values and returns `INFO`.

Systemd’s parser preserves the spaces inside the brackets and compares the section name exactly. It ignores the unknown section, leaving the earlier collecting configuration effective. This follows from `parse_line` in the [systemd v255 configuration parser](https://raw.githubusercontent.com/systemd/systemd/v255/src/shared/conf-parser.c).

**Counterexample B: logical-line continuation.**

```ini
[Coredump]
Storage=none
ProcessSizeMax=1G
X-Note=continued \
ProcessSizeMax=0
```

Systemd joins the last two physical lines. The purported zero assignment belongs to the ignored `X-Note` value; `ProcessSizeMax=1G` remains effective. The checker processes physical lines independently and reads zero, again returning `INFO`. Systemd documents continuation in [systemd.syntax](https://www.freedesktop.org/software/systemd/man/257/systemd.syntax.html).

**Consequence.** A handler that keeps or processes plaintext cores can disappear from the warnings/unknowns shown by routine status. This directly defeats D-146 despite the final Boolean condition naming both settings.

The existing hierarchy/section fixtures distinguish ordinary sections, roots and drop-in precedence. They do not discriminate these parser differences.

**Bounded repair.** Match the supported systemd syntax, including exact section identity and logical lines, or report `UNKNOWN` for syntax the checker cannot interpret safely. Add both trajectories, with effective-value oracles derived independently of the checker. Preserve the repaired root precedence and same-name masking behavior.

### R28-02 — A remote SRP disk falls through the SCSI-name allowlist as local

**Severity:** high; false `OK`.  
**Locations:** `upms_hostcheck.py`, `network_block`, `LOCAL_DISKS`; locality fixtures; HC-1(a), C-16.1-4 and C-16.1-4a.

D4 §16.1 permits data-directory `OK`:

> “only when every storage path under its device is established to end in a recognized local disk”

`network_block` ultimately accepts any remaining device name beginning with `sd`, `vd`, `xvd`, `hd` or `mmcblk`.

**Counterexample trajectory.**

1. The data directory is on ext4 on a SCSI RDMA Protocol disk accessed over InfiniBand.
2. Its kernel disk name is `sdb`.
3. Its resolved device path has the ordinary SCSI host/target/device/block structure, without `/session`, `iscsi`, `nvme-fabrics` or `/rport-`.
4. It has no block-device slaves and is not NVMe.
5. The final `name.startswith(LOCAL_DISKS)` branch returns `local`; the data-directory check reports `OK`.

The Linux SRP driver adds the SCSI host and scans targets beneath that host. Its SRP remote-port object is named `port-…`, not the Fibre Channel `/rport-` marker checked here. The trajectory is derived from the kernel’s [SRP initiator](https://raw.githubusercontent.com/torvalds/linux/master/drivers/infiniband/ulp/srp/ib_srp.c) and [SRP transport implementation](https://raw.githubusercontent.com/torvalds/linux/master/drivers/scsi/scsi_transport_srp.c); it was not tested on this workstation.

**Consequence.** A SCSI disk name supplies a storage-interface classification, not proof of local transport. A remote disk is accepted as local. If SRP is outside the supported recognizers, the minimum defensible result is `UNKNOWN`, not `OK`.

This is a placement/diagnostic failure. It does **not** establish that UPMS’s application-encrypted content traverses that network in plaintext; D4 §9.6 remains relevant.

**Bounded repair.** Establish transport for SCSI leaves using appropriate read-only evidence. Recognized remote transports should warn; unresolved transport should remain unknown. Add an SRP fixture and realistic positive fixtures for SATA, USB-attached SATA and other supported local transports. An ever-growing blacklist followed by unconditional `sd* → local` does not establish the required positive condition.

### R28-03 — `CRYPT-` is treated as proof of encryption, including integrity-only mappings

**Severity:** high; false swap `OK` and false encryption information.  
**Locations:** `upms_hostcheck.py`, `encryption_of`; `FakeHost.blockdev`; swap, hibernation and disk-encryption tests.

D4 §16.1 requires:

> “`OK` only if **every** storage path under it passes through dm-crypt”

The implementation instead returns `ENCRYPTED` immediately for any device-mapper UUID starting with `CRYPT-`, before examining its underlying storage.

**Counterexample trajectory.**

1. A writable, standalone dm-integrity mapping sits over an unencrypted disk.
2. The mapping has a cryptsetup `CRYPT-INTEGRITY-…` UUID.
3. It is used as swap.
4. `encryption_of` sees `CRYPT-` and returns `ENCRYPTED`.
5. Swap reports `OK`; the same inference can produce encrypted-destination hibernation information and an incorrect disk-encryption description.

Cryptsetup’s UUID construction includes a device-type component; its device-mapper backend supports integrity and verity targets separately from crypt targets. A common prefix does not make these targets encryption. See [cryptsetup v2.7.0’s device-mapper backend](https://raw.githubusercontent.com/mbroz/cryptsetup/v2.7.0/lib/libdevmapper.c), its [device-type handling](https://raw.githubusercontent.com/mbroz/cryptsetup/v2.7.0/lib/setup.c), and the kernel’s [dm-integrity documentation](https://docs.kernel.org/admin-guide/device-mapper/dm-integrity.html).

**Consequence.** Plaintext swap can receive the exact assurance reserved for dm-crypt-protected storage. This counterexample needs no malicious administrator or forged sysfs tree.

The fixture helper encodes `crypt=True` by writing `CRYPT-LUKS2-0123-x`. It therefore supplies the same premise the implementation assumes; it does not test whether other `CRYPT-` types mean encryption.

**Bounded repair.** Establish an encrypting layer from suitable device evidence. Non-encrypting mappings must be followed to their backing storage; insufficient evidence must yield `UNKNOWN`. Add integrity-only and verity cases alongside genuine encryption and layered mappings. Simply excluding two known prefixes would still leave the unsupported inference that an arbitrary UUID label proves the active target.

### R28-04 — An unapplied apport configuration edit is reported as effective non-retention

**Severity:** high; false `INFO`.  
**Locations:** `upms_hostcheck.py`, `dumps_kept` and the apport warning action; apport test expectations; HC-1(a).

D4 §16.1 permits information when:

> “the handler is configured to keep nothing: apport disabled”

The checker treats `/etc/default/apport` containing `enabled=0` as sufficient, even though it has already observed an active `kernel.core_pattern` pointing at apport.

**Counterexample trajectory.**

1. Apport is the active kernel core handler.
2. The owner edits `/etc/default/apport` to `enabled=0`, following the checker’s suggested action, but does not apply the service/kernel configuration transition.
3. The kernel still invokes apport on a subsequent eligible crash.
4. The checker reads the flag and reports that the handler is configured not to keep dumps.
5. A collecting apport handler can still write the crash report and core data.

The [apport 2.20.11 crash-handler implementation](https://raw.githubusercontent.com/canonical/apport/2.20.11/data/apport) provides a concrete supported implementation of this distinction: the invoked handler’s collection path does not use that enable flag to establish that it must discard the incoming core. This is a version-specific counterexample, not a claim that I identified the pilot’s installed apport version.

**Consequence.** The recommended edit can remove the diagnostic warning before it removes the exposure. The current fixture expecting `INFO` from an active apport pattern plus `enabled=0` reinforces the error.

**Bounded repair.** Distinguish requested configuration from effective handling. For a known collecting handler still selected by the kernel, retain the warning unless effective non-retention is established; use `UNKNOWN` where supported-version semantics cannot establish it. The action must explain that the change needs to be applied and its effective state verified. Add the unapplied-edit trajectory.

D-145 already decides how kept dumps are classified. This does not require a new warning-policy decision.

### R28-05 — Fixtures remain dependent on the reviewer’s filesystem and some inherited environment

**Severity:** medium; evidence isolation failure.  
**Locations:** `FakeHost.setUp`, cloud-sync tests, `TestEntryPoint`, `TestCommandLine`; HC-1(a)’s isolation claim.

The direct R27-04 repair is real: `FakeHost` now supplies `env={}`. It does not isolate the entire suite.

**Counterexample trajectory.**

1. `TMPDIR` selects an existing directory beneath a directory named `Dropbox`.
2. `FakeHost` creates its home using `tempfile.mkdtemp`, without an explicit isolated temporary root.
3. The cloud-sync checker follows real ancestors of that home to the filesystem root.
4. The negative “plain/upms” fixture discovers the real `Dropbox` ancestor and warns.
5. The test expecting the negative informational result fails although the checker has not changed.

A real ancestor containing `.stfolder` supplies a similar counterexample.

There is also remaining environment inheritance:

- `TestEntryPoint.test_entry_point_writes_nothing` copies almost all of `os.environ` and changes `HOME`.
- `TestCommandLine.run_main` patches `HOME` without clearing other environment variables.
- These paths can inspect inherited `CODEX_HOME` and `CLAUDE_CONFIG_DIR`. Their assertions do not require the resulting client-record findings to be absent.

**Consequence.** A passing control with seeded client roots does not prove the whole suite never consulted those roots. Reviewer environment can still influence observations and, through ancestor scanning, pass/fail results.

**Bounded repair.** Give fixtures a filesystem boundary that includes ancestor inspection, and explicit environments for entry-point tests. Add an adversarial outer-directory fixture and assert which sources were consulted. Keep any deliberate live-host smoke test separately identified. Preserve the genuine direct `FakeHost` environment fix.

### R28-06 — Swap parsing accepts part of a table that the contract rejects as a whole

**Severity:** medium; contract and coverage defect.  
**Locations:** `upms_hostcheck.py`, `check_swap`; malformed-swap fixtures; C-16.1-4e.

D4 §16.1 states:

> “A table is accepted only whole: a truncated header, or any row that cannot be parsed (each row must have exactly its expected fields, with numbers where numbers belong), makes the result `UNKNOWN`”

**Counterexample trajectory.**

```text
Filename Type Size Used Priority
/dev/mapper/cryptswap partition 1024 0 -2
/bad partition 1024
```

With the first device otherwise established as encrypted, `check_swap` emits an `OK` finding for it, appends `UNKNOWN` for the malformed row and continues. Reversing the rows does not prevent partial acceptance.

**Consequence.** The malformed table is not accepted only whole. This is not a claim that the report hides every unknown: it visibly includes one. The defect is that it also derives affirmative assurance from a table the contract makes ineligible for acceptance.

Single-malformed-row fixtures do not discriminate this mixed-table behavior.

**Bounded repair.** Validate the complete table before deriving affirmative findings from it. Preserve useful row diagnostics without treating any part of the invalid table as accepted evidence. Add malformed rows before and after otherwise reassuring rows and update C-16.1-4e’s discrimination.

### R28-07 — README claims remain broader than the implementation’s documented exceptions

**Severity:** low; documentation inconsistency.  
**Location:** `tools/hostcheck/README.md`.

The specific old omissions of stored-core warnings, no-destination hibernation warnings and Antigravity records have been repaired. Remaining statements need correction:

- The hibernation row’s “otherwise `INFO`” omits the unresolved-encryption `UNKNOWN` branch.
- The external-clients row’s “otherwise `INFO`” omits inaccessible-location `UNKNOWN`.
- “`disk-encryption` | `INFO` only” omits its unknown result.
- The mutation paragraph says “anything else is a harness failure, never a catch”, although the runner accepts a timeout without the listed conditions.

The general unknown paragraph helps, but does not make these categorical statements accurate.

**Bounded repair.** State the unknown branches explicitly and reconcile the mutation description with the repaired HC-1 rule. This documentation repair cannot substitute for the semantic repairs above.

## Disposition of the package 1.27 findings

“Closed” below means the identified defect is addressed in the inspected bytes, subject to this review’s static boundary. It is not a claim of reviewer-executed verification.

| Prior finding | Disposition | Basis |
| --- | --- | --- |
| **SC27-D4-01** — `Storage=none` alone does not prevent temporary plaintext cores | **Closed as a normative decision and explicit two-setting rule** | D-146, D4 §16.1, HC-1 and `dumps_kept` require both settings. R28-01 separately shows that the effective values can still be misread. |
| **R27-01** — systemd configuration precedence/sections | **Partially closed** | Ordinary root precedence, drop-in ordering, same-name masking and section selection are implemented. Section-name normalization and logical-line handling still produce false non-retention: R28-01. |
| **R27-02** — network/local block classification | **Partially closed** | Partition traversal, NVMe transport, loop backing and unknown-device handling improve the cited paths. The remaining SCSI-name inference accepts SRP as local: R28-02. |
| **R27-03** — mount mutant fails for the wrong tuple shape | **Closed for the cited defect** | The revised mutant preserves the expected triple. The retained record attributes behavioral assertion failures to mount tests, rather than tuple-unpacking failure. |
| **R27-04** — fake-host environment inheritance | **Closed for the direct `FakeHost` defect; broader isolation unestablished** | `env={}` addresses the cited construction. R28-05 identifies remaining suite-level dependencies. |
| **Gemini F-06** — NVMe partition transport lookup | **Closed for the cited defect** | Partitions are followed to their disk before the controller transport is read. This does not establish all network/local classifications. |
| **Gemini F-07** — stale README behavior | **Specific cited omissions repaired; documentation closure incomplete** | The new warning behavior and Antigravity paths are described. R28-07 identifies remaining overstatements. |

For the inherited fresh-Gemini findings:

- **SC-01, coverage status versus execution:** the operative Appendix B definition says, exactly, “**No status records execution**”. Its `covered` entries describe designed coverage. Evidence §1 separately says “**Every unexecuted case is a blocking gap,** never a pass.” Treating `covered` itself as an assertion of execution is not supported by those parents. The clarification is sound; it does not supply missing executions.
- **SC-02, crash-dump/hibernation levels:** D-145 settles the level policy. The remaining apport issue is effective-state detection, not an unresolved choice between warning and information.
- **F-01, broken fixture link:** the particular fixture repair does not close the wider isolation issue in R28-05.
- **F-02, empty mount source:** the revised post-separator parsing admits the valid empty-source case.
- **F-03, locality:** closure remains incomplete for the reasons in R28-02.
- **F-04, polling descriptor:** the inspected context-managed polling path repairs the cited ownership issue.
- **F-05, client roots:** the named roots and relocation variables are handled. This supports the specified search, not an exhaustive claim about every client’s persistence.

Thus the claim that **every package 1.27 finding is closed without a new defect is falsified**.

## Evidence assessment and retained strengths

Several repairs are substantive and should be preserved:

- D-146’s two-setting rule is stated coherently in D4 and implemented in the final retention predicate.
- Ordinary systemd configuration precedence and same-name masking are substantially improved.
- NVMe partitions reach their parent disk; loop storage and composite-device slaves are followed.
- Ordinary mutation failures now receive phase-aware attribution and paired reruns. That improvement is undermined specifically by the unconditional timeout exception, not absent altogether.
- The direct fake-host environment leak is repaired.
- The inspected design keeps host findings advisory and preserves the supervisor/report separation.

For the ordinary local-device examples requested in §2, static traversal supports SATA/USB SCSI leaves, device mapper over local leaves, MD with all-local leaves, and NVMe partitions whose controller reports PCIe. No new rejection of those ordinary shapes was established in this review. Their acceptance is not a proof of classification safety: the same SCSI fallback accepts a remote SRP leaf, and realistic positive USB/MD topology coverage remains thinner than the broad claim.

The matrix establishes that named tests exist. It does not establish that their oracles distinguish effective host semantics from the checker’s own assumptions. R28-01 through R28-06 supply missing distinctions.

The retained diagnostic JSON names the current checker digest and agrees with profile §3.1’s reported eight warnings and no unknowns. I accept that as the package’s recorded snapshot, not as an independent observation of the current host. Neither that snapshot nor the retained mutation run closes the static counterexamples.

## Decisions

| Reviewed object | Decision | Reason |
| --- | --- | --- |
| **D4 0.24, within the requested §16.1/§20 scope** | **NO-PASS** | Its behavioral requirements are largely coherent, including D-146. However, §16.1 expressly adopts “**Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.” The bound logic contradicts the requirements it is selected to realize. Approval of that initial default must be withheld. This is not a rejection of the two-setting policy or a verdict on unreviewed D4 sections. |
| **Evidence 1.26, HC-1 and C-16.1 rows** | **NO-PASS** | SC28-EV-01 permits nondiscriminating mutation credit. The fixtures also fail to discriminate effective configuration, encryption type, remote SCSI transport, complete-table rejection and environmental isolation. |
| **Checker and tests as the initial default** | **NO-PASS** | R28-01 through R28-04 provide false-reassurance trajectories; R28-05 and R28-06 further invalidate the completeness claim. |
| **Claim that all package 1.27 findings are closed** | **NO-PASS** | Several specific repairs are valid, but R27-01 and R27-02 remain only partially closed, and broader isolation/documentation claims remain unsupported. |

The lack of reviewer execution is an imposed review boundary, **not** the reason for these decisions. The reasons are the traced defects and evidence-contract contradiction.

The existing ratification of D4 0.22 and evidence 1.24 remains the recorded accepted authority. This review neither promotes the new candidates nor rescinds an owner decision. It supplies challenges that the D4 owner must dispose of before adopting this package.

## Profile 0.30 and Gate 0

Profile 0.30 remains **proposed and unratified**. Its diagnostic snapshot does not qualify the checker, and the stated intention to disable `/swapfile` is not evidence that swap has been disabled.

Gate 0 remains **NO-PASS**. In addition to this review’s blockers, the profile retains unresolved secondary-node identities, endpoints and failure domains (§3.5), the OpenBao deployment and qualification obligations (§3.6), and the dependent Gate 0 evidence obligations. Those were not discharged by this host-check revision.

Nothing in this review authorizes implementation, host changes, deployment, qualification, publication or candidate acceptance.

## Questions for the owner

1. **Supported host semantics:** Which systemd and apport versions/configuration forms are intended to be supported initially? Until their effective behavior can be established, the existing contract requires uncertainty to remain `UNKNOWN`.
2. **Mutation evidence:** Will HC-1 require a causal witness and unchanged-checker comparison for timeout catches, with unexplained timeouts classified as harness failure or inconclusive? That is the recommended disposition of SC28-EV-01.
3. **Existing pilot obligations:** What machine, site, endpoints and failure-domain arrangement will bind the secondary services, and what evidence will bind the OpenBao deployment? These remain separate from repairing the diagnostic.

No new owner choice about warning severity is necessary to fix R28-01 through R28-04: D-144 through D-146 already supply that policy. Closure requires new immutable revisions, discriminating evidence for these trajectories, and review of the resulting bound package.

