# UPMS Gate 0 Specification Package 1.20 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `cd38a355b1e0a49f06b3dc14bd67ea3edbd983f7`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.19 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

The request’s own hash and every SHA-256 in its §1 table were checked with `sha256sum` before substantive review. **All matched.**

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_20.md` | `23b7a0cddd9f48b3aceb679581311ea33118439cc2960ffa2e18e2f00f0c0357` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20.md` | `6146cbb74d045b016611dd5099ff62e1d6eb38c3bc98b2ff3c7b19b21cfb60ab` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20_Change_History.md` | `7c939cb3ca5f616c75efedaa9e9cb5ef3f12d5995052647734da49bede8369ef` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18.md` | `ce0384816793c2ed30ae927ea62cc29f53e912d0e33a83e5ba7ff66aa24919f8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18_Change_History.md` | `305a79d47eb1746e981d1f40fafd08a67dd40348196c28a44f85195ae37acb5b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_22.md` | `94566feb63e0b5de4718e0d5d181be81c2f4a1c92a9d90e884baf8027869c965` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_22_Change_History.md` | `440837264212b9160600e4f21cf9b6798c6db4e01b282c106760e55f40295c8b` |
| `tools/hostcheck/upms_hostcheck.py` | `a84daf23e1d3d2449f95936b090bae6804beefdf46b401cb49fbb9ae363d1cd2` |
| `tools/hostcheck/test_upms_hostcheck.py` | `fdf4c60536361f3fc67ff911033a443f326bf5f200d433471a83f6a71949bcaa` |
| `tools/hostcheck/mutants.py` | `8c53699ca4bbf8ceee40092afa0e5b3709f41f04f0a85c13a1d567b4108d23bb` |
| `tools/hostcheck/README.md` | `8e6c42c2d15a744a2f7c5e9c796790d062e7885a17c4b1c7312bdd392cd8b827` |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `df4b17e32d48a8d490d2db276118f829940c9564140d3e69774ba8abc6f66fb9` |
| `UPMS_Gate0_Specification_1_19_Independent_Review.md` | `55514a7f205ec049a7cd3dd4417ddef55135d647f7abff3ddf974abb734ae7f5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` | `c8b8727d1cf73438dc14dbdf8e5ce250f94349114ab13812c566f6763999aa95` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` | `96b8845318d2e4597c55ba40dd0a8c0e434f23d5cb3030c2633eecbe277878a5` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_21.md` | `f83a078a6c039b5c679940a30817a3163e2fb3e107cd9bed62f20fb12aed1cc4` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |

Supporting guidance was consulted. Paths below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/language-profiles.md` | `d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef` |
| `skills/software-implementation/references/python-engineering.md` | `d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Read boundary:** the request, repository instructions, package 1.19 review, complete revised checker, tests, mutant runner, README and retained JSON; documentary differences and corresponding change-map passages; D4 §16.1; evidence §4.11 HC-1 and Appendix B’s C-16.1 rows; profile status and diagnostic context; operative D-143 and D-144.

**Parts not read or re-reviewed:** unchanged inherited D4 and evidence requirements, including unchanged inventory material reproduced in the evidence change map; complete D1, D2, architecture core and annexes; earlier review records beyond their account in package 1.19; historical probes; author test and mutation execution logs. Profile context was consulted without reopening its inherited design.

I did not execute or import the checker, tests or mutant runner, inspect live host settings or private session contents, or create, edit, rename or delete any file. No writing Git command was run.

## Serious Challenge

### SC20-D4-01 — The replacement report bound omits supervisor processing time

**Severity:** High.  
**Earliest owner:** D4 §16.1; consequential evidence owner: HC-1(d).  
**Prior findings affected:** SC19-D4-01 and R19-01.

The physical-termination defect identified in SC19-D4-01 is repaired in principle: blocking `waitpid` is moved outside the ordinary report path after a nonblocking grace. Retain that separation.

The replacement contract nevertheless states, in D4 §16.1:

> The report can be later than the deadline only by the grace and by time in which the supervisor itself is not scheduled.

HC-1(d), in evidence §4.11, repeats that bound:

> the report returns within the deadline counted from before the checks started, plus the grace and any time the supervisor was not scheduled, whatever stalls

The implementation does not bound the supervisor’s processing of a message. At checker lines 642–650, the time check occurs **before** splitting, JSON decoding and validation:

```python
if time.monotonic() > deadline:
    break
line, buf = buf.split(b"\n", 1)
...
m = valid_result(json.loads(line))
...
results[m["check"]] = m["findings"]
```

Neither message length nor finding count is bounded. `valid_result` traverses the complete findings list.

**Counterexample trajectory:**

1. A large result line finishes arriving just before the deadline.
2. The supervisor passes line 642’s time check.
3. Decoding and validating that line consume scheduled CPU time across the deadline, potentially beyond the entire grace.
4. The supervisor records the result without another time check.
5. Only afterward does it leave reception and begin `reap`, whose grace starts from its own current time.

This violates the stated report bound even when the supervisor remains scheduled. It also conflicts with D4 §16.1’s instruction:

> At the deadline it stops accepting

The bytes in this trajectory can have arrived before the deadline; the defect is continued validation and acceptance after the cutoff, plus unaccounted report delay. Receipt time and completed validation are distinct boundaries.

The new delayed-supervisor test, test lines 649–656, delays `select`’s return. It does not cross the deadline during decoding or validation. The acceptance mutant deletes the existing pre-validation check; killing it does not establish that the check occupies the correct boundary.

**Consequence:** the universal physical-exit promise has been replaced by a report-time promise that still lacks sufficient assumptions and limits. The claimed closure of SC19-D4-01 and R19-01 is incomplete.

**Bounded repair:** the D4 owner should define receipt and completed acceptance explicitly, account for supervisor processing and report construction, and state a supported input/processing envelope or an honest additional processing allowance. Enforce the acceptance cutoff after validation as well. Add a deterministic fixture crossing the cutoff inside validation, including within a batch; distinguish scheduled processing from descheduling.

This is a D4 contract challenge, not a challenge to D-143 or D-144. D-144 §3 requires reporting without gating UPMS; it does not impose this exact wall-clock bound.

## Findings

### R20-01 — Failure to start the asynchronous reaper destroys the report

**Severity:** High.  
**Location:** checker lines 603 and 651–658.  
**Affected duty:** D4 §16.1’s separation of pending cleanup from reporting; HC-1(d), C-16.1-3d.

When the child remains pending after the grace, `reap` executes:

```python
threading.Thread(target=lambda: os.waitpid(pid, 0), daemon=True).start()
```

There is no exception handling around thread creation or startup.

**Counterexample trajectory:** the child remains pending; the parent cannot start another thread and `Thread.start()` raises `RuntimeError`. That exception propagates through `run`’s `finally` block before `out` is assembled. Every already accepted finding is lost, and the pending child has no newly established reaper.

**Consequence:** the new cleanup fallback can abort the very report it is meant to protect. The current pending-termination fixture assumes successful reaper startup.

**Bounded repair:** make failure to arrange asynchronous collection a reportable cleanup condition that preserves accepted findings and the pending-process indication. Define who retains collection responsibility after that failure. Add a parent-only reaper-start failure fixture while preserving real check-process execution.

### R20-02 — A pending process is omitted when every check already has a result

**Severity:** Medium.  
**Location:** checker lines 655–657; test lines 676–692.  
**Affected duty:** D4 §16.1; HC-1(d), C-16.1-3d.

D4 §16.1 requires:

> the report says it was still pending

The code adds that information only to synthesized timeout findings:

```python
late = "" if ended else " The check process had not yet exited ..."
...
out += results.get(name) or [finding(..., ... + late, ...)]
```

**Counterexample trajectory:** the check process emits a valid result for every check, then remains stopped or otherwise pending. Reception completes; `reap` returns `False`; every `results.get(name)` succeeds. No synthesized timeout finding is used, so `late` appears nowhere.

**Consequence:** the report conceals the pending process despite an explicit new reporting duty. The existing fixture leaves `memory-inspection` unfinished and therefore exercises only the branch where the notice happens to be attached.

**Bounded repair:** represent pending cleanup independently of whether a check needs a timeout finding. Test both partial-result and complete-result pending processes, preserving the completed checks’ actual levels.

### R20-03 — Whole-table validation still accepts malformed rows

**Severity:** Medium; a blocker for the explicit observation contract.  
**Location:** checker lines 205–208 and 495–503.  
**Prior finding affected:** R19-03.  
**Affected evidence:** HC-1(a), C-16.1-4a and C-16.1-4e.

D4 §16.1 now requires:

> A table is accepted only whole: a truncated header, or any row that cannot be parsed, makes the result `UNKNOWN`

The specific truncated swap header, missing mount separator and nonnumeric account identifiers from package 1.19 are repaired. The broader whole-table claim remains unmet.

**Swap trajectory:** provide the complete header and this row, with an otherwise identifiable encrypted partition:

```text
/dev/mapper/cryptswap partition not-a-size not-used not-a-priority
```

The checker tests only `len(r) < 5`, then uses the first two fields. It never validates the three numeric columns. With the ordinary encrypted-device fixture, this malformed observation produces `OK`.

**Account trajectory:** provide otherwise valid account files and:

```text
sudo:x:27::alice
```

This has an extra colon-separated field. `read_table` accepts any width **at least** the requested width. The checker uses the empty fourth field, ignores the fifth, and can report “No other account” instead of malformed-observation `UNKNOWN`.

These are malformed-input counterexamples, not claims about normal kernel output or the pilot’s account files.

**Consequence:** the new whole-table wording exceeds the implemented grammar checks; malformed observations can still produce reassurance.

**Bounded repair:** validate complete row structure and necessary field grammar before classification, including exact account-file widths and swap numeric fields. Add isolated malformed-row fixtures with otherwise valid, reassuring inputs so unrelated failures cannot supply the expected `UNKNOWN`.

### R20-04 — The implemented-fixture and discrimination claims remain overstated

**Severity:** High for evidence adequacy.  
**Location:** evidence §4.11 HC-1(a), HC-1(d), Appendix B C-16.1-3b, -3d and -4e; tests and mutant runner.  
**Prior finding affected:** R19-04.

HC-1(a) now expressly includes:

> every source a check reads

Its enumeration includes “device names and dm identity,” each denied and malformed against otherwise valid sources. Its assertion remains:

> the tool's unit tests implement these fixtures and pass

The revised tests materially improve the matrix. They add denied reads for the main source list and separate device-name and zram-backing cases. Nevertheless, the inspected tests provide a denied dm UUID fixture at test lines 133–135 but no corresponding malformed dm UUID fixture. The `SOURCES` matrix at lines 89–106 does not include dm identity. The stated complete realization is therefore still unsupported by the delivered source.

The remaining discrimination gaps are concrete:

| Duty | What the new evidence exercises | What remains undiscriminated |
| --- | --- | --- |
| Acceptance cutoff | Supervisor delayed before parsing | Deadline crossed during validation; SC20-D4-01 |
| Pending cleanup | One check unfinished; reaper starts | All checks completed; reaper startup fails; R20-01 and R20-02 |
| Whole-table parsing | Truncated header, omitted separator, nonnumeric IDs | Malformed complete-width swap rows and extra account fields; R20-03 |

The 27 planted mutants target specific substitutions. Their reported kills do not establish these additional boundaries.

The read-only reconciliation is improved and should be retained: HC-1(c) explicitly distinguishes the future syscall tracer from the standalone tool’s weaker guards, adds time changes, and the entry-point comparison now records file metadata and content. This closes the earlier conflation; it does not constitute execution of the tracer.

**Bounded repair:** reconcile the fixture claim with an explicit implemented source/form matrix, add the discriminators above, and map each mutation outcome to the property actually exercised. Keep standalone guards, future daemon integration and syscall tracing separate.

## Disposition of package 1.19 findings

“Closed” means closed within this static scope, not runtime-qualified.

| Prior finding | Package 1.20 disposition |
| --- | --- |
| **SC19-D4-01** | **Physical-exit promise repaired; replacement contract challenged.** Nonblocking grace and asynchronous waiting address the original blocking `waitpid`. SC20-D4-01 challenges the new report bound; R20-01 and R20-02 identify cleanup/report defects. |
| **R19-01** | **Partially repaired; open.** The post-read, per-line check rejects the original delayed-`select` trajectory. Validation and acceptance can still cross the cutoff. |
| **R19-02** | **Closed for the identified malformed structures.** The validator checks envelope shape, finding fields and types, identity, level, summary and required action. Rejected messages do not consume the first valid slot. |
| **R19-03** | **Specific examples repaired; closure incomplete.** Full swap header, rejected separatorless mount rows and numeric account identifiers are present. R20-03 shows residual malformed-table acceptance. |
| **R19-04** | **Partially repaired; open.** Denied/malformed coverage and read-only evidence descriptions improve. R20-04 identifies remaining realization and discrimination gaps. |
| **R19-05** | **Closed.** The fork exception path closes both allocated descriptors; the repeated-failure fixture checks descriptor-count restoration. |

## Retained run and profile

The retained JSON declares the submitted checker digest, Python `3.10.12` and timestamp `2026-11-06T18:17:06-0600`. It contains 14 findings, including five warnings and no unknowns. Its account is consistent with profile §3.1’s diagnostic snapshot.

I did not establish that the declared source generated this output or verify its observations against the host. This single ordinary snapshot does not exercise the counterexamples above.

**Profile 0.22 remains PROPOSED. Gate 0 remains NO-PASS.** Its edits name the new companions; they do not ratify them. Its distinction between the owner’s intention to disable `/swapfile` and an executed change remains appropriate. The secondary-node, OpenBao and P-2/P-3/P-8/P-10 obligations remain as stated in profile §§3.5, 3.6 and 6.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.20** | **NO-PASS as delivered** | SC20-D4-01 challenges the replacement timing contract. Its selected initial-default logic also violates pending-cleanup reporting and whole-table validation. |
| **Evidence specification 1.18** | **NO-PASS** | HC-1(d) inherits the unsupported report bound; the complete implemented-fixture claim and remaining discrimination claims exceed the inspected tests. |
| **Checker and its tests as the initial default of D4 §16.1** | **NO-PASS** | Processing can cross the cutoff; reaper startup can abort reporting; pending cleanup can disappear; malformed rows remain accepted. |
| **Profile 0.22** | **PROPOSED; Gate 0 NO-PASS retained** | Companion-reference updates do not close the repair findings or outstanding deployment and probe obligations. |

These decisions do not withdraw the owner’s ratification of D4 0.16 and evidence 1.14. They grant no product-owner acceptance, implementation acceptance, runtime qualification, deployment authority or Gate 0 passage.

## Evidence strength and limits

Reviewer operations established hashes, branch/HEAD identity, documentary differences and the presence of 99 test methods. All behavioral counterexamples above are static deductions. No checker, test, mutant or timing experiment was executed.

“99 passing tests” and “27 mutants killed” remain author-reported results. I inspected their source and the retained diagnostic output, not execution logs. The complete development, variant-selection and rerun history is unavailable; this review does not infer it from those counts.

The examined boundary was host observations entering classification, supervision, cleanup and owner-facing reporting. Materially unexamined areas include live storage arrangements, actual kernel-stall behavior, daemon scheduling, status/notices, log routing and agent-facing exclusion. No scientific-result conclusion or D1/D2 reassessment was made.

Memory supplied review-record conventions only. Current identities, operative clauses and findings came from current files. This record is supplied for the user’s stated verbatim persistence; the reviewer wrote no artifact.

## Questions for the owner

1. Will the next D4 revision define receipt, completed acceptance and the processing allowance separately, while preserving bounded waiting for the child?
2. What component retains cleanup responsibility if the asynchronous reaper cannot start, and where should pending cleanup appear when every check already has a result?
3. Should a fresh outside-Claude-family reviewer inspect the next repair to reduce accumulated non-blind common-mode risk?

