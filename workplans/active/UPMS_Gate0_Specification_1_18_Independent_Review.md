# UPMS Gate 0 Specification Package 1.18 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `c44c027d0f5e4d18219432b51fded3f3c0007315`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.17 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

The request’s own hash and all 14 hashes in its §1 table were checked with `sha256sum` before substantive review. All matched. They were checked again before completing this record and still matched.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `workplans/active/UPMS_Review_Request_Gate0_Specification_1_18.md` | `380d7fddcd3202ddc4d2f24dd93336f473f33d208c69227575c239d4cd6d40f2` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` | `f97d65bf8df22d6066103535190a18b9c10db496a5978e91c096349734b001b7` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18_Change_History.md` | `5c3b6a683a7f059b223ce974385b4ae6371c6d6331ca034c2b9a9ad5daa40eef` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` | `269abd001f6c7d729ea92d7519ee7df6079b9e339c6cf14f24d1a8eaa2227001` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16_Change_History.md` | `73cde6e2560075bf74302678e483c14e2afcec938b448f0332b24ea3d815dee8` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_20.md` | `a3e3745f0cbb4d07356c9e19b004b5fe63dbe1722f10e6997333e441925c3d60` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_20_Change_History.md` | `cfbb7194008935aa421ca99316b4477f9ddc6aa1a958ca3b27e62adbcc1b5899` |
| `tools/hostcheck/upms_hostcheck.py` | `d23f771f3c6f7bcc72a8d1673f3ad7f90088476a10452622c11a379ff03ee03d` |
| `tools/hostcheck/test_upms_hostcheck.py` | `d24ee7b8ccb065a56ded8cedfa8ec3175141f409896394e6e5a1ddeece2761fc` |
| `tools/hostcheck/README.md` | `ace044683f5e0b410c2b94f1d26ce57ad67499b0aca9f487e888f3e8e96f2831` |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `b81fa35c79e3133adb2aa9de9fe3469ee0bfe39aab902f20741ec88bcf3f9763` |
| `workplans/active/UPMS_Gate0_Specification_1_17_Independent_Review.md` | `759077fd89c7d714873c35511844aadf0c0c85acb8347b0e556d7ea41cf77fb3` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17.md` | `2cd1a08e16156f1b0443ea71c1f181f8220c090edf6fdf6e4a58dc3994bfd5ad` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15.md` | `c9c1a8ba61495818bdee9c5be81757c72a87af9b60b9e43f4e0fb6755ac5baaf` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_19.md` | `7169845d01a2b5dc24299b46987820fd818b4dc2722de13359548cb9a76f603b` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |

**Read boundary:** the request, repository instructions, prior findings, complete rewritten checker, complete tests, README and retained JSON; the three documentary changes against their predecessors, their change-map passages, and the operative dependencies in D-143 §1, D-144 §3, D4 §9.6 and the core’s §14.1. Evidence inventory counting was a structural text check.

**Parts not read or re-reviewed:** unchanged inherited D4 and evidence requirements, including unchanged Appendix B material quoted wholesale in its change map; the complete architecture core, D1, D2 and annexes; earlier review records other than package 1.17; historical probe records, mutation implementations and test-execution logs. Relevant profile host and outstanding-gate context was consulted without reopening its inherited design.

I did not execute or import the checker, run tests or mutants, inspect private session contents, or verify live host settings. No file was created, edited, renamed or deleted, and no writing Git command was run.

## Serious Challenges

**SC-HC-01’s erroneous contract rule is repaired.** D4 §16.1 now requires:

> zram: `OK` only when it has no backing device; with one, as that device; `UNKNOWN` if its backing cannot be read

That removes the unconditional zram assurance challenged in package 1.17. The backing-device branches and positive tests substantially implement that repair. Full closure of the repair claim is withheld because the rewritten checker can apply this rule to the wrong object, as R18-01 demonstrates.

**No new upstream Serious Challenge is raised.** The revised behavioral requirements are coherent with D-143 and D-144. The remaining defects concern their D4 concretization, the selected initial default and the evidence specification. They do not justify changing those owner decisions.

D-144 §3 requires:

> It reports; it never changes a host setting and never blocks UPMS on a host setting the owner may accept

D-143 §1 preserves:

> Disk or volume encryption remains an optional extra layer an operator may add, never a precondition.

The bounded repairs below preserve both boundaries.

## Findings

### R18-01 — Path basenames still substitute for actual storage-device identity

**Severity:** High.  
**Location:** checker lines 135–138 and 170–188; D4 §16.1 swap rule.  
**Prior findings affected:** SC-HC-01 and HC-F01.

The universal slave traversal repairs the previous existential-encryption error. However, its input identity is not reliably established.

`check_swap` selects the zram branch using:

```python
if os.path.basename(name).startswith("zram"):
```

This precedes examination of `kind`. `key_of_device_name` likewise obtains a device key by taking the pathname’s basename and reading the corresponding sysfs class entry.

**Counterexample trajectory:**

1. An ordinary swap **file** is active at `/var/swap/zram0` on unencrypted ext4.
2. The host also has an unrelated `/sys/block/zram0/backing_dev` containing `none`.
3. The checker classifies the file as that zram device, skips the file’s storage, and returns `OK`: “pages stay in memory.”

The file’s pages persist on unencrypted storage. Neither an exception nor the deadline mechanism detects the identity substitution. Existing zram tests supply only the expected pathname and backing attribute; they do not discriminate a same-named file.

The general device helper has the analogous weakness for device-node names: a basename is not proof of the node’s actual device number. Ordinary aliases that do not match a sysfs class name also become unnecessarily unresolved.

**Consequence:** correct encryption traversal can still certify the wrong storage object.

**Bounded repair:** establish file versus block-device identity first. Resolve block devices by their actual device number, and apply the zram exception only to the identified zram device. Test the same-named swap file, device aliases, and unresolved identity through the complete swap decision.

### R18-02 — Mount classification can certify a hidden local mount instead of the visible network mount

**Severity:** High.  
**Location:** checker lines 293–331; D4 §16.1 data-directory rule.  
**Prior findings affected:** HC-F03 and HC-F04.

D4 §16.1 requires:

> `UNKNOWN` on any other type or when its mount cannot be established

Escaped mountpoints and the previously omitted FUSE types are repaired. Mount selection nevertheless uses only pathname-prefix length, retaining the first entry when mountpoint lengths are equal.

**Counterexample trajectory:** mountinfo contains these stacked mounts, in this order:

```text
100 1 8:2 / /srv/upms rw - ext4 /dev/sda2 rw
101 100 0:42 / /srv/upms rw - nfs4 server:/data rw
```

The NFS mount hides the ext4 mount. For `/srv/upms`, the checker retains the first, equal-length match and reports local ext4 `OK`.

This is a documented mount arrangement: mount IDs and parent IDs identify stacked mounts and their visible topmost member. The checker ignores those fields. [Linux mountinfo documentation](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html)

There is a second unresolved-path case. `os.path.realpath(path)` uses its non-strict default. If an inaccessible ancestor prevents resolving a symlink to network storage, the resulting unresolved pathname can still match a local ancestor and receive `OK`. Python documents that default resolution suppresses errors including access denial and can leave links unresolved. [Python 3.12 pathname documentation](https://docs.python.org/3.12/library/os.path.html#os.path.realpath)

**Consequence:** the revised mount parser still permits false reassurance about storage locality.

**Bounded repair:** bind classification to the directory’s actual visible mount, resolving stacking and ancestor visibility. Preserve resolution failures as `UNKNOWN`. Ambiguous or unsupported arrangements must not fall back to a recognized local ancestor. Add stacked-mount and inaccessible-symlink fixtures alongside the repaired escaped-path fixtures.

### R18-03 — The single deadline is not an independent wall-time containment boundary

**Severity:** High.  
**Location:** checker lines 397–440; tests lines 341–361; D4 §16.1 “Never blocking.”  
**Prior finding affected:** HC-F05.

D4 §16.1 states:

> the checks run together and end by one deadline

The rewritten joins share one deadline, which repairs additive waits for ordinary blocking operations. All nine checks still execute in threads of the same interpreter as the deadline coordinator.

**Counterexample trajectory:**

1. The administrator check reaches `pwd.getpwall()`.
2. Account enumeration stalls in a name-service backend.
3. In CPython 3.12.0, `pwd_getpwall_impl` calls `setpwent`, `getpwent` and `endpwent` without releasing the GIL.
4. The coordinating Python thread cannot resume to observe its deadline or construct the promised unknown findings.

The CPython source establishes the GIL-retaining call path. Account enumeration may use network-backed databases such as NIS or LDAP. This is a supported-runtime counterexample, not an observation about the pilot’s installed backend. [CPython 3.12.0 implementation](https://raw.githubusercontent.com/python/cpython/v3.12.0/Modules/pwdmodule.c), [Linux account-enumeration documentation](https://man7.org/linux/man-pages/man3/getpwent.3.html)

The two timeout tests use a FIFO and `Event.wait`, which permit the coordinator to run. They do not exercise this failure class.

Additional containment gaps are visible directly:

- The deadline is created **after** all thread launches.
- Thread-launch failures occur outside the per-check exception boundary.
- Results have no completion timestamp, so results published after the deadline can be accepted during collection.

**Consequence:** the standalone default does not establish its promised completion limit or timeout report. The specified future separate-process integration can protect service progress, but that integration is not implemented here, and isolation alone does not recover partial results from a stuck checker.

**Bounded repair:** start the budget before launching work; contain launch failures; enforce the deadline independently of potentially GIL-retaining inspection; preserve completed findings and reject late completions. Either remove the problematic enumeration path under an explicit supported scope or provide external supervision consistent with the one-check-process contract. Test native blocking and deadline enforcement through the eventual process boundary.

### R18-04 — Unestablished observations still become reassuring results or disappear into negative heuristics

**Severity:** High for false `OK`; Medium for omitted uncertainty.  
**Location:** checker lines 162–180, 205–210, 256–280, 334–351 and 385–394.  
**Prior finding affected:** HC-F03.

D4 §16.1 now states:

> one that cannot be read, or a result that cannot be established, is `UNKNOWN`, never `OK`

The explicit absence/unreadability sentinels improve many branches. Successful reading is still repeatedly treated as successful interpretation.

**Static counterexample trajectories:**

| Input | Result admitted by the source |
| --- | --- |
| Empty `/proc/swaps` | `OK`, “No swap is active,” without validating a header |
| Empty `/sys/power/state` | `OK`, “This kernel does not offer hibernation to disk” |
| Empty or malformed `kexec_crash_loaded` | `OK`, “No kernel crash-dump kernel is loaded” |
| Empty or malformed `ptrace_scope` | `OK`, “Attaching to other processes is restricted” |
| Empty zram backing attribute | `OK`, “pages stay in memory” |

These are malformed/truncated-observation counterexamples, not claims that the kernel normally emits these values. The contract’s “cannot be established” rule requires their rejection.

Unreadability also remains discarded in the marker searches. `check_data_dir` and `check_external_backups` ignore `UNREADABLE` from `Host.entry`. An inaccessible known marker location therefore becomes a negative `INFO` search result instead of an explicit unknown observation. Labeling a search heuristic does not establish that its declared locations were actually examined.

**Consequence:** zero unknowns can still conceal failed interpretation or incomplete inspection.

**Bounded repair:** validate each source’s minimal grammar and supported values before classifying it. Track unreadable heuristic locations separately from confirmed absence. Add malformed, empty and permission-denied fixtures; do not use missing files as the sole substitute for unreadability.

### R18-05 — The stronger read-only claim is not established across process startup

**Severity:** Medium.  
**Location:** checker line 22, README invocation, test lines 9 and 368–383; D4 §16.1 “Read-only.”  
**Prior findings affected:** HC-F05 and HC-F06.

D4 §16.1 requires:

> The check opens files only for reading

The checker’s own explicit file opens are read-only, and I found no deliberate host-setting mutation or remediation execution. However, the documented invocation does not suppress Python bytecode-cache writes.

**Counterexample trajectory:** the owner runs the documented command in a writable Python environment whose imported source modules lack valid bytecode caches. Imports can create `.pyc` files before `run` begins. Python documents `-B` and `PYTHONDONTWRITEBYTECODE` as controls for suppressing those writes. [Python 3.12 invocation documentation](https://docs.python.org/3.12/using/cmdline.html#cmdoption-B)

The read-only unit test imports the checker before installing its guards. It also guards selected Python APIs rather than the complete process’s filesystem operations.

**Consequence:** the current source inspection and unit guard support “no deliberate host-setting changes,” but do not establish the stronger process-wide read-only promise.

**Bounded repair:** bind a launch configuration that suppresses bytecode writes from startup, and verify the actual entry point under mutation observation. Keep ordinary report output explicitly permitted, as addressed next.

### R18-06 — HC-1 still overstates discrimination, and its tracer rule denies legitimate reporting

**Severity:** High.  
**Location:** evidence §4.11 HC-1; Appendix B C-16.1 rows.  
**Prior finding affected:** HC-F06.

The repair adds meaningful stimuli: restart, clock advancement, on-demand execution, stalled and failing checks, unknown notices and mutation observation. It does not close every independently breakable duty.

**1. The mutation oracle needs an explicit output exception.**

HC-1(c) specifies a tracer that:

> denies and records any write

Its assertion requires:

> no denied call is attempted and every check completes

The standalone checker writes its findings to stdout. A literal implementation denies that legitimate report write and fails a conforming reporting path. A narrower implementation silently supplies an exception absent from the evidence specification.

**Bounded repair:** define permitted diagnostic/result descriptors and channels; deny host-state mutation outside them. Distinguish thread creation from prohibited additional processes. Observe the complete entry point, including imports. Do not weaken the host-setting prohibition.

**2. Actions disappeared from the status oracle and inventory row.**

D4 §16.1 requires status to show warnings and unknowns:

> with each one's summary and action

HC-1(e) asserts counts and summaries, but not actions. Revised C-16.1-5 also omits the action duty.

**Surviving mutant:** status displays correct warning and unknown counts and summaries, and emits notices once, but drops every action. The specified assertions do not discriminate it.

The checker itself leaves actions empty for numerous unknown findings, including failed checks, timed-out checks and inaccessible client locations. The contract does not exempt unknowns from explaining what the owner can do.

**Bounded repair:** restore explicit action assertions and inventory coverage; provide useful actions or an explicit explanation when no owner action is available.

**3. The unit-fixture claim exceeds the inspected tests.**

HC-1(a) says:

> the tool's unit tests implement these fixtures and pass

I counted **56 test methods**, matching the request. Static inspection nevertheless shows important gaps:

- `test_state_unreadable_unknown` exercises absence, not a denied read.
- `test_zram_backing_unknown` likewise exercises absence.
- The administrator test asserts only `INFO` from the live account database. Removing primary-group enumeration would leave that assertion satisfied.
- There is no disk test for the unencrypted `INFO` branch.
- The identity, stacked-mount, malformed-input and native-blocking counterexamples above are absent.

The four earlier mutant kills are author-reported evidence from an earlier build. They do not establish mutation results for these frozen bytes.

**4. Process and deadline duties remain grouped without their own observations.**

C-16.1-3 includes a separate process, no waiting, failure isolation and timeout behavior. HC-1(d) asserts service timing and returned levels, but does not explicitly inspect process identity or assert the checker’s single overall deadline.

**Bounded repair:** give those duties explicit observations and discriminating mutants. Retain the new restart and periodic stimuli. The integer inventory count is correct; the adequacy of every `covered` claim is not.

### R18-07 — Two remaining output requirements from HC-F08 are unmet

**Severity:** Medium.  
**Location:** checker lines 368–394; D4 §16.1 external-client and backup rows.  
**Prior finding affected:** HC-F08.

The external-client rule requires a negative result:

> otherwise `INFO` stating the locations searched

The negative finding instead says only that it looks in known locations and those supplied with `--client-records`; it does not list their effective paths.

**Counterexample trajectory:** the owner supplies a nonexistent custom record path. The result does not expose which custom path was examined, so a mistaken path cannot be diagnosed from the report.

The external-backup rule requires each result to state its heuristic limitation. The positive backup branch reports “Backup tools configured” without the limitation supplied by the negative branch.

**Bounded repair:** report effective searched locations and retain the heuristic qualification in both positive and negative backup results. These changes need no broader discovery mechanism or authority over external records.

## Disposition of every package 1.17 finding

| Finding | Package 1.18 disposition |
| --- | --- |
| **SC-HC-01** | **Contract repaired.** Backing-device branches added; complete repair claim remains blocked by R18-01’s wrong-object classification. |
| **HC-F01** | **Traversal repaired; overall closure incomplete.** Mixed and unresolved siblings are handled conservatively. Device identity still needs R18-01’s repair. |
| **HC-F02** | **Core destination repair accepted within static scope.** Severity no longer depends on unrelated swap, and the no-destination result states the userspace caveat. Observation validation remains subject to R18-04. |
| **HC-F03** | **Partially repaired; open.** Many missing/unreadable sources now produce unknowns. R18-02 and R18-04 demonstrate remaining false assurance and discarded uncertainty. |
| **HC-F04** | **Original escaped-path and FUSE defects repaired; closure incomplete.** R18-02 exposes an additional mount-selection failure in the rewrite. |
| **HC-F05** | **Partially repaired; open.** Recursive client counting is gone and ordinary waits share a deadline. R18-03 and R18-05 remain. Service integration is unexecuted. |
| **HC-F06** | **Open.** Scheduling stimuli and inventory splitting improve the design; R18-06 identifies remaining oracle and coverage defects. |
| **HC-F07** | **Closed within the requested wording review.** The warning now distinguishes dumpable external clients, required non-dumpable UPMS processes and administrators. |
| **HC-F08** | **Partially repaired; open.** Deferred Unix imports, per-check non-Linux unknowns, disk `INFO`, extra client paths and primary-group enumeration are present. R18-07 remains, with coverage limitations in R18-06. |
| **Review question 1** | **Answered in the contract.** D4 §§16.1 and 20 require unknown counts and summaries; §16.1 also requires actions and new-unknown notices. HC-1(e) stimulates unknown notices. Runtime enforcement is unverified, and action coverage remains deficient. |

## Inventory and retained-run assessment

The evidence inventory’s stated counts are correct:

| Status | Count |
| --- | ---: |
| covered | 585 |
| structural | 30 |
| owner-blocked | 3 |
| later-slice | 2 |
| not-testable | 22 |
| **Total** | **642** |

The six former C-16.1 rows became eleven, adding five covered rows. This establishes count consistency, not semantic completeness.

The retained JSON contains 14 findings: five warnings and no unknowns. Its contents support profile §3.1’s account of what the **reported run** found, including the hibernation caveat. I did not verify those observations against the host.

The JSON does not itself record the invocation, runtime identity, timestamp or checker digest. The request binds the current files; the claim that this checker generated that output remains the author’s provenance assertion. This diagnostic snapshot is not qualification evidence for the counterexample regimes.

The profile correctly distinguishes the owner’s intention to disable `/swapfile` from an executed change.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.18** | **NO-PASS as delivered** | The revised behavioral rules repair the prior contract defects, but §16.1 explicitly selects the submitted checker logic as its initial default. R18-01 to R18-05 demonstrate that this selection does not meet those rules. The rejection is bounded to that unresolved concretization choice; it does not require weakening the repaired contract. |
| **Evidence specification 1.16** | **NO-PASS** | R18-06 demonstrates an overbroad mutation oracle, omitted action discrimination and incomplete coverage of the new containment duties. Correct inventory arithmetic does not close these gaps. |
| **Checker and its tests as the initial default of D4 §16.1** | **NO-PASS** | Static counterexamples admit false `OK` results, unresolved deadline behavior and unmet reporting/read-only requirements. No reviewer execution result is claimed. |
| **Profile 0.20** | **PROPOSED; Gate 0 remains NO-PASS** | The new snapshot reference improves recoverability, but is not live verification or qualification. Secondary-node and OpenBao obligations and P-2, P-3, P-8 and P-10 remain outstanding. |

D4 §16.1’s initial-default selection does not override its behavioral requirements. Correcting or replacing the checker must preserve them.

This review does not withdraw ratification of **D4 0.16 and evidence 1.14**. It grants no product-owner acceptance, implementation acceptance, runtime qualification, deployment authority or Gate 0 passage.

## Evidence strength and coverage limits

The executed checks established package hashes, branch and HEAD identity, documentary differences, inventory counts and test-method count. Checker conclusions are static source deductions and documentary counterexamples, supported where necessary by primary platform sources.

The checker, tests, mutants and service integration were not executed. “56 passing tests” and four earlier mutant kills remain author-reported results. I reviewed one submitted package and its bound predecessor differences; I ran no implementation variants. The author’s complete development and selection history is unavailable.

The examined boundary is host metadata entering inspection, classification and owner-facing reporting. The materially unexamined areas are live storage graphs, native name-service behavior on the pilot, actual hibernation and dump capture, process supervision, scheduler execution, agent-result exclusion and daemon-log routing. No scientific-result conclusion or D1/D2 reassessment was made.

Prior memory was consulted only for review-record conventions; package identities, authority clauses and findings were established from current inputs.

## Questions for the owner

1. Which Linux storage and account-service configurations must the initial checker support? Unsupported or unresolved arrangements can remain explicitly `UNKNOWN`; they must not receive a local/encrypted assurance.
2. Is the retained JSON intended only as a diagnostic snapshot, or as evidence supporting later qualification? The latter needs recoverable invocation, runtime, source identity and execution-time provenance.
3. After these repairs, should the next review include a fresh reviewer in addition to this continuing, non-blind reviewer to reduce accumulated common-mode risk?

