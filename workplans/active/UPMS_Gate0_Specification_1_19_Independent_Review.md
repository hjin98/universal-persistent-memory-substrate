# UPMS Gate 0 Specification Package 1.19 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `dbd18fb80aa1c3fa6f492a83513d1a04ef44e906`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.18 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

The request’s own hash and every SHA-256 in its §1 table were checked using `sha256sum` before substantive review. All matched. A final check also matched.

In the following table, filenames beginning `UPMS_` are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_19.md` | `812cb1d815297c9984b87853e709a0036b51840c8544b447d0040dbea543a5dc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` | `c8b8727d1cf73438dc14dbdf8e5ce250f94349114ab13812c566f6763999aa95` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19_Change_History.md` | `673bd29f6ace0ea635faaeb329ae6ad37135e69c18bafaaabed1184a11363135` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` | `96b8845318d2e4597c55ba40dd0a8c0e434f23d5cb3030c2633eecbe277878a5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17_Change_History.md` | `c088bbf46db970adf0ad24b63e0252fdd7d01edadcf37610405c89d531d463d0` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_21.md` | `f83a078a6c039b5c679940a30817a3163e2fb3e107cd9bed62f20fb12aed1cc4` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_21_Change_History.md` | `1145fdda488050bebb12f77d9bce5fd656779d7ff242a9419a614b6399c22d3e` |
| `tools/hostcheck/upms_hostcheck.py` | `74f2867ed2cbb96d284595cda5bff17345e431fc51c333aadd1c5eb668c3d7a6` |
| `tools/hostcheck/test_upms_hostcheck.py` | `338961a7b8ddf946f018d77ce5b57e0f9a9814a14a8780e0ca275047c15c107a` |
| `tools/hostcheck/mutants.py` | `dc0017f5fa954c601efec43d75f3272ec35133d9f7054d0e0304fd89387ec6fd` |
| `tools/hostcheck/README.md` | `11b14a2bd075a3de81005023e177b80e3f39b182aadab250310c21f15cd17286` |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `d3b5f6e372d2aaa8a54a8b3d3fed1c3fefa1b7ee6b97362d09ed72819f5cd3bd` |
| `UPMS_Gate0_Specification_1_18_Independent_Review.md` | `bb96c57e98d6f094b17a04c8ea630b9b54ef4152b997bf21118679fe30ae1301` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` | `f97d65bf8df22d6066103535190a18b9c10db496a5978e91c096349734b001b7` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` | `269abd001f6c7d729ea92d7519ee7df6079b9e339c6cf14f24d1a8eaa2227001` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_20.md` | `a3e3745f0cbb4d07356c9e19b004b5fe63dbe1722f10e6997333e441925c3d60` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |

Supporting review guidance was also read. Paths below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Read boundary:** the request, repository instructions, package 1.18 review, complete revised checker, tests, mutant runner, README and retained JSON; the three documentary differences and corresponding change-map passages; D4 §16.1, evidence §4.11 HC-1 and Appendix B’s C-16.1 rows; profile status and diagnostic-snapshot context; operative D-143 §1 and D-144 §3.

**Parts not read or re-reviewed:** unchanged inherited D4 and evidence requirements, including unchanged inventory material reproduced wholesale in the evidence change map; the complete D1, D2, architecture core and annexes; earlier review records except package 1.18; historical probes and author test/mutation execution logs. Profile context was consulted without reopening its inherited design.

I did not execute or import the checker, tests or mutant runner, verify live host settings, or inspect private session contents. No file was created, edited, renamed or deleted. No writing Git command was run.

## Serious Challenge

### SC19-D4-01 — The universal termination promise exceeds what the supervisor can guarantee

**Severity:** High.  
**Earliest owner:** D4 specification §16.1; consequential evidence owner: HC-1(d).  
**Prior finding affected:** R18-03.

The revised D4 §16.1 states:

> so a stall anywhere in the check process, even one that holds the whole process, ends at the deadline.

HC-1(d) correspondingly requires:

> the whole check ends within one deadline counted from before it started, whatever stalls

External supervision repairs the previous dependence on a coordinator sharing the stalled interpreter. It does not establish this stronger universal claim.

**Counterexample trajectory:**

1. A check thread enters an uninterruptible kernel wait while inspecting storage.
2. The supervisor reaches its deadline and sends `SIGKILL` at checker line 591.
3. The child has not yet exited.
4. The supervisor calls `os.waitpid(pid, 0)` at line 594 and waits without a remaining deadline.
5. No findings are returned until that wait completes.

Linux provides uninterruptible waits whose completion depends on the waited-for condition. Python’s normal `waitpid` waits for child completion. Applying those semantics here means that requesting termination does not guarantee timely child exit or timely reporting. This is a platform-supported counterexample, not an observation about the pilot host. [Linux kernel wait documentation](https://docs.kernel.org/driver-api/basics.html#c.wait_event), [Python `os.waitpid` documentation](https://docs.python.org/3.12/library/os.html#os.waitpid).

The FIFO, `Event.wait` and `SIGSTOP` fixtures do not exercise delayed termination in an uninterruptible kernel wait.

**Consequence:** the selected initial default can block its supervisor indefinitely after the nominal deadline. The universal contract and its evidence oracle cannot be accepted as written.

**Bounded repair:** have the D4 owner distinguish the deadline for accepting results and returning an `UNKNOWN` report from the request to terminate the child and its eventual reaping. Keep blocking reaping outside the report’s critical path, and account for a child whose termination remains pending. State the supported scheduling assumptions and test delayed cleanup without requiring a destructive live kernel stall.

This does not challenge D-143 or D-144. D-144 §3 requires:

> It reports; it never changes a host setting and never blocks UPMS on a host setting the owner may accept

It does not require unconditional physical termination of a stalled process by a wall-clock instant.

## Findings

### R19-01 — The supervisor can accept results after its deadline

**Severity:** High.  
**Location:** checker lines 569–587; `test_late_result_rejected`, test lines 561–565.  
**Prior finding affected:** R18-03.

D4 §16.1 requires the supervisor to:

> rejects results that come later or twice

The implementation checks time before `select`, but does not check it after readiness, after reading, or before accepting a decoded result:

```python
left = deadline - time.monotonic()
...
ready, _, _ = select.select([rfd], [], [], left)
...
results[m["check"]] = m["findings"]
```

**Counterexample trajectory:**

1. The supervisor calculates a positive `left`.
2. It is descheduled before the `select` call or before reading a ready pipe.
3. The deadline passes, and the child sends a result.
4. The supervisor resumes and reads it.
5. Lines 586–587 accept it without another time check.

A batch already being parsed can likewise cross the deadline while further results are accepted.

**Consequence:** a late `OK` can replace the required timeout `UNKNOWN`. Killing the child afterward does not undo acceptance.

The current late-result test places the child’s response well beyond a normally serviced timeout. It does not exercise a supervisor delayed across the acceptance boundary. The “deadline too late” mutant changes the total budget; it does not discriminate this race.

**Bounded repair:** define the supervisor’s receipt/acceptance boundary and enforce the deadline there, including within a batch. Add a deterministic fixture that delays the supervisor across that boundary while the child produces a result. Do not rely solely on an unchecked child-supplied completion time.

### R19-02 — Malformed result structures can abort reporting or bypass finding validation

**Severity:** High.  
**Location:** checker lines 580–587 and 595–597; test lines 567–575.  
**Prior findings affected:** R18-03 and R18-06.

HC-1(d) requires:

> the malformed one ignored

The supervisor rejects invalid JSON syntax, but assumes successfully decoded JSON has the expected structure.

**Counterexample trajectories:**

| Received JSON line | Source consequence |
| --- | --- |
| `null` | `m.get(...)` raises `AttributeError`. |
| `{"check":"swap"}` | Access to `m["findings"]` raises `KeyError`. |
| `{"check":"swap","findings":1}` | The value is accepted; flattening later raises `TypeError`. |
| A `swap` envelope containing a finding for another check | The finding’s identity is not checked against its envelope. |
| A finding with level `WARN` and an empty action | It bypasses `finding()` and its new action guard. |

The `finally` block attempts cleanup but does not convert these parsing failures into a report preserving other findings.

The current “garbage ignored” fixture sends `not json`, followed by two well-formed messages. It establishes syntax rejection and first-result retention, not rejection of malformed decoded messages.

**Consequence:** malformed input at the new process boundary can destroy the whole report or admit findings that violate the reporting contract.

**Bounded repair:** validate the decoded envelope and findings before recording a result: object shape, recognized check, required fields and types, matching finding identities, supported levels, and required actions. Reject invalid messages without consuming that check’s first valid result slot. Exercise malformed syntax and malformed decoded structures separately.

### R19-03 — The new validators still admit malformed observations as reassuring results

**Severity:** High for false `OK`; Medium for misleading negative heuristics.  
**Location:** checker lines 197–205, 349–356 and 488–511.  
**Prior findings affected:** R18-02 and R18-04.

D4 §16.1 now explicitly requires:

> a value not in its expected form (an empty or malformed file), or a result that cannot be established, is `UNKNOWN`, never `OK`

Several original empty-value defects are repaired. Validation remains incomplete.

**1. A truncated swap header establishes “No swap is active.”**

For `/proc/swaps` containing only:

```text
Filename Type
```

line 198 accepts the first two header fields. With no following rows, lines 201–202 return `OK`. The expected table header is incomplete, but its truncation is interpreted as a complete negative observation.

**2. A malformed mount row is silently discarded.**

Consider an existing, resolvable `/srv/upms` and this observation:

```text
1 0 8:1 / / rw - ext4 /dev/sda1 rw
100 1 0:42 / /srv/upms rw
```

The second row lacks the separator and filesystem fields. Lines 350–351 skip it. The mount walk then classifies `/srv/upms` using the local ext4 root and returns `OK`.

This is a malformed-observation counterexample, not a claim that Linux normally emits such a row.

The malformed-table test combines an ignored malformed line with a second malformed line containing ` - `, which triggers rejection. It therefore masks the ignored-line failure.

**3. Account-file validation checks widths but not necessary field grammar.**

`read_table` accepts any nonempty rows with at least the requested field count. For example:

```text
sudo:x:not-a-gid:
```

passes the group-table validator. With otherwise valid account records, primary-group membership can disappear into “No other account” `INFO`, rather than an explicit malformed-observation `UNKNOWN`.

**Consequence:** the repaired “Nothing assumed” rule is still violated, and a malformed observation can conceal a relevant mount or administrator.

**Bounded repair:** validate the source grammar needed to establish each result. Reject malformed mount rows instead of silently treating them as absent; distinguish a complete swap table from a truncated header; validate the account identifiers used for membership. Add isolated fixtures for each failure, so another malformed field cannot accidentally supply the expected rejection.

These repairs do not require broader discovery or a change to the confidentiality policy.

### R19-04 — Evidence improvements do not establish the claimed discrimination

**Severity:** High.  
**Location:** evidence §4.11 HC-1(a), HC-1(c), HC-1(d); Appendix B C-16.1-2a, C-16.1-3b and C-16.1-4a; tests and mutant runner.  
**Prior finding affected:** R18-06.

The evidence revision repairs important specification defects:

- HC-1(c) permits legitimate report output and the supervisor pipe, distinguishes threads from processes, and includes interpreter startup.
- HC-1(e) and C-16.1-5a explicitly require actions.
- HC-1(d) and the split containment rows identify process identity, the shared deadline, partial results, duplicates and start failure.

Those improvements should be retained. The closure claim nevertheless remains too strong.

HC-1(a) says:

> the tool's unit tests implement these fixtures and pass

Its fixture prescription includes:

> each source present, absent, **denied** (permission removed) and **malformed or empty**

The inspected tests do not implement that complete matrix. For example, the administrator test named `test_admins_unreadable_unknown` exercises missing account files and a short malformed group row; it does not exercise a denied read. The revised crash/memory tests likewise do not supply denied reads for their sources. R19-03 shows malformed forms omitted from the fixtures.

For containment, the current fixtures leave the acceptance race and malformed decoded-message structures undiscriminated, as R19-01 and R19-02 demonstrate. `SIGSTOP` does not establish the stronger “whatever stalls” claim challenged above.

The read-only tests also remain weaker than HC-1(c). `TestReadOnly` guards selected Python APIs after import. `test_entry_point_writes_nothing` compares directory listings and directory modification times, not a syscall trace or every file’s metadata and contents.

**Static surviving counterfactual:** adding `os.utime(__file__, None)` inside `run` would mutate the source file’s timestamp. The API guards do not intercept `os.utime`; the entry-point tree comparison does not record file timestamps; the source digest remains unchanged; and the first-statements AST assertion remains satisfied. This is a source-derived discrimination gap, not an executed mutant result.

The runner plants 17 mutations, but none addresses these specific remaining boundaries. Its reported kills cannot establish them.

**Consequence:** `covered` remains a test-design classification, not proof that the delivered tests discriminate every new duty. The specific claim that the unit tests implement the prescribed fixtures is false for this package.

**Bounded repair:** reconcile HC-1’s fixture claim with an explicit implemented matrix; add discriminating cases for the remaining validation and supervisor failures; retain the corrected tracer specification and provide its realization separately from the API guards and tree comparison. Report mutation outcomes by the property actually discriminated. Do not promote a token-shape assertion or unrelated failure into process-wide read-only evidence.

### R19-05 — A failed fork leaks both pipe descriptors

**Severity:** Medium.  
**Location:** checker lines 555–559; test lines 584–587.  
**Prior finding affected:** R18-03; new defect in its repair.

The revised source creates the pipe and forks within one exception handler:

```python
rfd, wfd = os.pipe()
pid = os.fork()
```

If `os.pipe()` succeeds but `os.fork()` raises `OSError`, line 559 returns all-unknown findings without closing either descriptor.

**Counterexample trajectory:** repeated process-start failures in a long-lived caller consume two descriptors per attempt. Eventually unrelated operations can fail because the process has exhausted its descriptor allowance.

The fork-failure test checks returned findings once; it does not inspect resource cleanup.

**Consequence:** the intended failure-isolation path leaks resources and can damage the caller over repeated checks.

**Bounded repair:** close every successfully allocated descriptor when process creation fails. Add a repeated failure fixture asserting that descriptor ownership returns to its prior state.

## Disposition of R18-01 to R18-07

“Closed” below means closed within this bounded static review, not runtime-qualified.

| Prior finding | Package 1.19 disposition |
| --- | --- |
| **R18-01 — Device identity** | **Closed within static scope.** File/partition branching precedes zram handling; block nodes use `st_rdev` with `S_ISBLK`; zram metadata is reached through the identified device number. Alias, misleading-name and same-named-file fixtures discriminate the original substitutions. |
| **R18-02 — Visible mount and strict resolution** | **Original valid-input defects repaired; closure incomplete.** The parent-ID walk and strict resolution address stacked mounts and inaccessible links. R19-03 shows malformed-table handling can still fall back to a reassuring ancestor. |
| **R18-03 — Deadline containment** | **Partially repaired; open.** External supervision, pre-launch budgeting, streamed results, local account reads and first-result retention are present. SC19-D4-01, R19-01, R19-02 and R19-05 prevent closure. |
| **R18-04 — Observation validation and search uncertainty** | **Partially repaired; open.** The previously identified empty state, kexec, ptrace and zram-backing cases now become unknowns; unexaminable marker and backup locations are retained as uncertainty. R19-03 demonstrates residual malformed-observation failures. |
| **R18-05 — Read-only startup** | **Launch contract repaired; process-wide realization unverified.** The documented invocation uses `-B`, the early flag suppresses subsequent import caches, and the contract permits report channels. The tests do not establish the full entry-point tracing obligation; see R19-04. |
| **R18-06 — Evidence discrimination** | **Partially repaired; open.** Output exceptions, actions and explicit containment observations are restored. SC19-D4-01 and R19-04 identify remaining oracle and realization gaps. |
| **R18-07 — Output limitations and searched locations** | **Closed within static scope.** Negative client results list effective paths. Positive, negative and unexaminable backup results retain `BACKUP_LIMIT`; corresponding tests assert the original positive/negative requirements. |

## Retained run and profile

The retained JSON now records the submitted checker’s digest, Python `3.10.12` and a run timestamp. Its findings remain consistent with profile §3.1’s account of the reported diagnostic snapshot. I did not establish that the declared source generated it or verify its observations against the host.

The snapshot contains 14 findings, including five warnings and no unknowns. That is one reported host configuration, with no coverage of the malformed-observation, delayed-supervisor or delayed-cleanup counterexamples.

Profile 0.21 appropriately calls it a diagnostic snapshot and preserves the distinction between the owner’s intention to disable `/swapfile` and an executed change. Its changed companion references do not ratify those companions.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.19** | **NO-PASS as delivered** | SC19-D4-01 challenges its universal termination promise. It also selects checker logic that violates its deadline, validation and failure-isolation requirements. |
| **Evidence specification 1.17** | **NO-PASS** | HC-1(d) inherits the unachievable universal termination oracle; HC-1(a)’s implemented-fixture claim exceeds the delivered tests. Remaining boundary cases are not discriminated. |
| **Checker and its tests as the initial default of D4 §16.1** | **NO-PASS** | Late-result acceptance, malformed-message failures, residual false reassurance, blocking cleanup and descriptor leakage remain. |
| **Profile 0.21** | **PROPOSED; Gate 0 remains NO-PASS** | The revised diagnostic provenance is useful, but does not close qualification or the outstanding secondary-node, OpenBao and P-2/P-3/P-8/P-10 obligations. |

These decisions do not withdraw the owner’s ratification of **D4 0.16 and evidence 1.14**. They grant no product-owner acceptance, implementation acceptance, runtime qualification, deployment authority or Gate 0 passage.

## Evidence strength and limits

Executed reviewer operations established hashes, branch/HEAD identity, documentary differences and the presence of 88 test methods. All behavioral counterexamples are static deductions; no checker, test or mutant execution is claimed.

“88 passing tests” and “17 mutants killed” remain author-reported results for these bytes. I inspected their source and the retained diagnostic output, not execution logs. The author’s complete development, variant-selection and rerun history is unavailable.

The examined boundary was host metadata entering classification, supervision and owner-facing reporting. Materially unexamined areas include live storage arrangements, actual kernel-stall behavior on the pilot, service scheduling, status/notices, daemon-log routing and agent-facing exclusion. No scientific-result conclusion or D1/D2 reassessment was made.

Prior memory supplied review-record conventions only. Current package identities, operative clauses and findings were established from the current files. This final record is supplied for the user’s stated verbatim persistence; the reviewer wrote no artifact.

## Questions for the owner

1. Will you accept a D4 revision separating bounded reporting and a termination request from eventual child exit and reaping, preserving D-144’s non-gating behavior?
2. Which Linux/runtime configurations must be qualified initially? Unsupported observations should remain explicit `UNKNOWN`s.
3. Should the next repaired package receive an additional fresh reviewer to reduce accumulated non-blind common-mode risk?

