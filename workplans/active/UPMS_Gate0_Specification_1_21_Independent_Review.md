# UPMS Gate 0 Specification Package 1.21 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `b38621191986d77dedc753368f14f78ebd1d5a3a`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.20 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

Before substantive review, I checked the request’s own SHA-256 and every SHA-256 in its §1 package table with `sha256sum`. **All matched.** The same checks matched again at the end of inspection. Branch and HEAD match the user’s binding.

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_21.md` | `e4fcfd2550ce1a4f33b05e0fffdfc1a83adae9032ce7e6a4435f2ac8bcdc7600` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21_Change_History.md` | `2309ef4aa3175106eda85a5f08d89e14546efbe73f912788512755b58509fddf` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` | `471ef7822a519e63aa0438ef9536170a1bc915c1424646fedbfa987948265609` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19_Change_History.md` | `554f2bd81dfecd4d96930139bf44f935a9a1cacb473f4622308b5e548c3f2cc6` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_23.md` | `4a6cdbe9b3ac3202a1ae9cd6dd532fb18e39ebe819249b96991743451f675f93` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_23_Change_History.md` | `04ddcfb05ba0a1b834c07e408f48fe049849010f4a82d0fc226aed93e00f7aaa` |
| `tools/hostcheck/upms_hostcheck.py` | `2235bf0bf29052a4286939ca84624a13aa9c31935bf74c1a2d68abb28943b8fe` |
| `tools/hostcheck/test_upms_hostcheck.py` | `4d332d60572471949c83b5c2758bf3c5fa8251834a9443c677bda4431ea2d7ab` |
| `tools/hostcheck/TEST_MATRIX.md` | `038ccb97af9131de3c9c42337ff7b51e90390b509b07846cf2a48e8e47aab12f` |
| `tools/hostcheck/mutants.py` | `b0b37f6c8a48d532ab162e7fc0e422431e7aff9c7ba7dc0e7432fd9399f1cc45` |
| `tools/hostcheck/README.md` | `90d6e77ddb73bdf288d0775278ee71add4b5a430c989a138271b4daded4b9024` |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `635848edba670413937c2c7019cb8f1895b98457afadef98ff1b382e46255565` |
| `UPMS_Gate0_Specification_1_20_Independent_Review.md` | `ae2876685ed41d154f76994a7295e6b0f88af573ab7a62b887a62af0a80bfc71` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20.md` | `6146cbb74d045b016611dd5099ff62e1d6eb38c3bc98b2ff3c7b19b21cfb60ab` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18.md` | `ce0384816793c2ed30ae927ea62cc29f53e912d0e33a83e5ba7ff66aa24919f8` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_22.md` | `94566feb63e0b5de4718e0d5d181be81c2f4a1c92a9d90e884baf8027869c965` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |

Supporting skill guidance was consulted. Paths below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |

**Read boundary:** the request and repository instructions; package 1.20’s complete review; the revised checker, tests, matrix, mutant runner, README and retained JSON; documentary differences and corresponding change-map passages; operative D4 §16.1; evidence §4.11 HC-1 and Appendix B’s C-16.1 rows; evidence §§1 and 7 as the governing discrimination requirements; profile status and relevant context; D-143 and D-144.

**Parts not read or re-reviewed:** unchanged inherited D4 and evidence requirements outside the operative passages needed for this repair; unchanged inventory material reproduced in the evidence change map; complete D1, D2, architecture core and annexes; reviews preceding package 1.20 beyond its account of them; historical probe artifacts; author test and mutation execution logs. Profile context was consulted without reopening its inherited design.

I did not execute or import the checker, tests or mutant runner, inspect live host settings, or create, edit, rename or delete any file. No writing Git command was run.

## Serious Challenge

**No new Serious Challenge is raised against the revised parent contract. SC20-D4-01 is closed for its identified timing defect within this static review.**

D4 §16.1 now expressly includes:

> the processing of the one bounded message being handled at the deadline

and:

> by building the report

The revised contract also requires acceptance, validation included, to complete before the deadline. Checker lines 679–680 add the corresponding post-validation check. The new batch fixture at test lines 687–701 exercises validation crossing the cutoff.

These changes repair the specific omitted-processing allowance and missing post-validation cutoff identified in SC20-D4-01. They do not establish runtime timing qualification. The defects below concern implementation conformance and evidence discrimination under otherwise coherent requirements.

## Findings

### R21-01 — The new matrix test makes every mutant fail for an unrelated missing file

**Severity:** High.  
**Earliest owner:** D4 evidence realization.  
**Locations:** `mutants.py` lines 52–58; tests lines 868–875.  
**Prior finding affected:** R20-04.

Evidence §1 principle 4 requires **“Discriminating counterfactuals.”** HC-1(a), in §4.11, claims that each of the 35 planted mutants, named by the decision it breaks, fails the tests.

The new matrix test opens:

```python
os.path.join(os.path.dirname(os.path.abspath(__file__)), "TEST_MATRIX.md")
```

The mutant runner creates a fresh temporary working directory and copies only `test_upms_hostcheck.py` into it, then writes the mutated checker. It does not copy `TEST_MATRIX.md`.

**Counterexample trajectory:**

1. The runner assembles a mutant directory.
2. Unit-test discovery includes `TestMatrix.test_matrix_names_real_tests`.
3. That test opens the absent matrix beside the copied test module.
4. `FileNotFoundError` makes the suite exit nonzero independently of the mutation.
5. The runner interprets any nonzero exit as `killed`, suppressing both stdout and stderr.

An unchanged checker placed through the same assembly path would encounter the same unrelated error. The reported kill therefore cannot distinguish a broken checker decision from a broken test package.

**Consequence:** the claimed 35 kills provide no reliable discrimination evidence as delivered. This does not prove that all 35 mutants would survive a repaired harness; it invalidates the inference from their reported failures.

**Bounded repair:** include all required test assets in the temporary package; require an unchanged control to pass through the identical assembly and invocation path before scoring mutants; retain failure diagnostics sufficient to identify the relevant assertion. Treat assembly, import and missing-fixture errors as harness failures. Rerun the mutants against newly bound bytes.

### R21-02 — A bounded malformed message can still abort the report

**Severity:** High.  
**Earliest owner:** D4 checker implementation.  
**Location:** checker lines 670–683.  
**Affected requirements:** D4 §16.1; HC-1(d); C-16.1-3e.

D4 §16.1 states:

> a malformed, over-long or over-full message is ignored and takes no check's place.

The revised receive path bounds line length, but catches only `ValueError` around JSON decoding and validation.

**Counterexample trajectory:**

1. The check process sends a line consisting of 2,000 opening brackets, `0`, 2,000 closing brackets and a newline, followed by an ordinary valid result.
2. The JSON payload is 4,001 bytes, well below 64 KiB.
3. At an ordinary Python recursion limit, decoding this deeply nested value raises `RecursionError` before `valid_result` can reject its shape.
4. `RecursionError` is not a `ValueError`, so it escapes the receive loop.
5. The `finally` block performs cleanup, but the exception then propagates before `out` is assembled. Previously accepted findings and the later valid result are not reported.

This is a malformed-message boundary counterexample, not a claim that normal host observations produce such messages.

**Consequence:** the new byte and finding limits do not make malformed-message rejection report-preserving. HC-1(d)’s requirement to ignore malformed messages and retain a following valid result remains incompletely realized.

**Bounded repair:** handle decoder recursion failure at the message boundary, or reject excessive nesting before recursive decoding. Add a below-limit nested-message fixture followed by a valid result, while also asserting preservation of a previously accepted result. Keep cleanup and reporting intact.

### R21-03 — The strengthened row grammar still accepts malformed numeric and mount fields

**Severity:** Medium; a blocker for the explicit observation contract.  
**Earliest owner:** D4 checker implementation.  
**Locations:** checker lines 207 and 359–363.  
**Prior finding affected:** R20-03.  
**Affected evidence:** HC-1(a), C-16.1-4e.

D4 §16.1 now requires:

> each row must have exactly its expected fields, with numbers where numbers belong

The prior examples are repaired: ordinary words in swap numeric columns and extra account-file fields are rejected. The broader claim remains unmet.

**Swap trajectory:** use the otherwise valid encrypted-device setup of `test_malformed_rows_beside_reassuring_inputs`, with:

```text
/dev/mapper/cryptswap partition 1024 0 --2
```

The priority predicate is:

```python
r[4].lstrip("-").isdigit()
```

It removes every leading minus sign. `--2` passes, and the encrypted storage path produces `OK`.

**Mount trajectory:** supply a fully resolvable data-directory path and this sole mount row:

```text
1 0 8:1 / / rw - ext4 /dev/sda1 rw extra
```

`mount_of` checks only that the right side has at least three fields. It ignores `extra`, selects the root ext4 mount, and `check_data_dir` emits a local-filesystem `OK`.

The optional fields permitted before mountinfo’s separator do not justify accepting arbitrary extra fields after it.

**Consequence:** malformed observations still produce reassurance under the newly strengthened grammar requirement. The added row fixtures do not discriminate these forms.

**Bounded repair:** validate priority as a signed integer with at most one sign; validate mountinfo’s fixed post-separator fields while preserving its permitted pre-separator optional fields. Add each malformed example beside a positive baseline that otherwise produces `OK`. Do not weaken the parent requirement to match these parser shortcuts.

### R21-04 — The retry fixture bypasses the production boundary it claims to discriminate

**Severity:** Medium for evidence adequacy.  
**Earliest owner:** D4 tests and evidence specification.  
**Locations:** tests lines 754–766; checker lines 617–632; mutant runner’s `uncollected processes never retried` entry.  
**Prior findings affected:** R20-01’s evidence closure and R20-04.  
**Affected requirements:** HC-1(d), C-16.1-3d.

D4 §16.1 requires collection responsibility to be retried:

> without waiting, at its next run.

HC-1(d) correspondingly requires:

> the next run collects it

The implementation contains that call: `run()` invokes `collect_uncollected()` at line 632. The new fixture, however, never invokes the next `run()` after arranging reaper failure. It directly calls `hc.collect_uncollected()` repeatedly until the PID disappears.

**Counterexample trajectory:**

1. Remove the call to `collect_uncollected()` from `run()`—the exact change planted by the named mutant.
2. The first run still preserves findings, records the PID and reports retried collection.
3. The fixture directly invokes the unchanged helper.
4. The helper collects the PID and the fixture passes.
5. Subsequent production runs would never initiate that collection.

The matrix’s test-name check establishes that a cited method exists. It does not establish that the method exercises the claimed production boundary.

**Consequence:** the current source repairs R20-01’s reporting failure, but the evidence does not discriminate the new next-run retry duty. R21-01 currently masks this gap with an unrelated suite failure.

**Bounded repair:** drive a second real `run()` after the retained child becomes collectable, and assert that this invocation removes the outstanding duty. Also exercise a still-pending child to establish that the retry does not wait. Confirm that deleting the production retry call fails the responsible fixture once the mutant package is repaired.

## Disposition of package 1.20 findings

“Closed” below means closed for the identified defect within this static scope, without runtime qualification.

| Prior finding | Package 1.21 disposition |
| --- | --- |
| **SC20-D4-01** | **Closed for the identified timing defect.** The contract accounts for bounded-message processing and report construction; acceptance is checked after validation; a batch-crossing fixture is present. |
| **R20-01** | **Implementation repair present; evidence closure incomplete.** Reaper construction/start failure is caught, findings survive, and the PID remains a collection duty. R21-04 identifies the undiscriminated next-run trigger. |
| **R20-02** | **Closed.** A separate `host-check` note is independent of missing-check results. Fixtures cover partial and complete result sets with a pending child. |
| **R20-03** | **Specific examples repaired; open.** Exact account widths and swap numeric checks are added. R21-03 demonstrates remaining violations of the strengthened row grammar. |
| **R20-04** | **Open.** The matrix and additional fixtures improve inspectability, but mutation assembly is defective and the retry fixture bypasses its production trigger. |

R21-02 additionally defeats the repaired package’s malformed-message rejection claim.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.21** | **NO-PASS as delivered** | Its revised timing wording repairs SC20-D4-01, but §16.1 expressly selects the submitted checker logic as its initial default. That logic still violates malformed-message handling and row-validation requirements. |
| **Evidence specification 1.19** | **NO-PASS** | HC-1’s realized discrimination claims exceed the delivered evidence: mutant runs have an unrelated failure path, next-run retry is not exercised, and malformed-input coverage remains incomplete. |
| **Checker and its tests as the initial default of D4 §16.1** | **NO-PASS** | R21-01 to R21-04 prevent closure. |
| **Profile 0.23** | **PROPOSED; Gate 0 NO-PASS retained** | Companion-reference edits confer no acceptance and close neither these repair findings nor the outstanding deployment and probe obligations. |

These findings do not challenge D-143 or D-144, withdraw the ratification of D4 0.16 and evidence 1.14, or reopen unchanged D1–D3 contracts. They grant no owner acceptance, implementation acceptance, runtime qualification, deployment authority or Gate 0 passage.

## Retained run and evidence limits

The retained JSON declares the submitted checker digest, Python `3.10.12` and timestamp `2026-11-06T18:36:27-0600`. It contains 14 findings: five warnings, no unknowns, and ordinary diagnostic observations consistent with profile §3.1.

I did not establish that these checker bytes generated the output or verify its observations against the host. The snapshot exercises none of the counterexamples above. The owner’s intention to disable `/swapfile` remains an intention, as the profile correctly states.

Source inspection found **107 test methods**. “107 passing tests” and “35 mutants killed” remain author-reported execution results. The missing matrix in mutant directories gives a concrete reason that the latter count cannot support discrimination, regardless of its reported value.

All behavioral counterexamples in this record are static deductions. No candidate code, test, mutant, timing experiment or host probe was executed. The complete development, selection and rerun history is unavailable; test and mutant counts do not establish that history.

The examined boundary was observation parsing, bounded-message reception, acceptance, cleanup and owner-facing reporting, limited to the repair and its affected surfaces. Materially unexamined areas include actual kernel stalls, live storage topology, daemon scheduling, periodic invocation, status/notices, log routing and agent-facing exclusion. No scientific-result conclusion or D1/D2 reassessment was made.

This record is supplied for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will the next repair require a passing unchanged control through the exact mutant-package assembly path, with retained failure diagnostics?
2. Will closure evidence exercise the next `run()` itself, including both collectable and still-pending retained children?
3. Should a fresh reviewer outside the Claude family inspect the next repair to reduce accumulated non-blind common-mode risk?