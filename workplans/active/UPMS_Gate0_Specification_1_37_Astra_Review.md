# UPMS Gate 0 Specification Package 1.37 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `e98295ec2d08e94eea396552d858307ce38cc347`

## File identities and review boundaries

The request’s own SHA-256 and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. All matched again at completion. Branch and HEAD matched the requested identity; HEAD was rechecked at completion.

Repository files reviewed, including partially read documents:

```text
ab95c421c0b48da5683f76871c7b9456ea44a2c3898612146a589930e8ea8962  workplans/active/UPMS_Review_Request_Gate0_Specification_1_37.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
e78b92574ee557e36b97dac4dde1d12e9fdf0bf3b0a2f327cc596fde50e16576  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_33.md
881f5bf702f789cc9276756bcb589707028ef2015cdcbe1c0e29bcc41ee3980a  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_33_Change_History.md
442e8582953d61c540557c22a9a53fb747afa6c6807d5a7c579f6890cc48b2d7  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_35.md
456dde4e635ebe1592f2340e16e9b88701cd0afe7c9959c2480bc87d43bb8c9a  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_35_Change_History.md
5e18e87f3fc473df4235fe1de0445948e45e19fc74c12ccb6bcf2eb63eb7e480  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_39.md
c5816b0c08f0baa1b3a15814398f5843ee317cf3c99a30ea02148ffa13675aea  tools/hostcheck/upms_hostcheck.py
588bebed60665e679753d28a22802a3a0b766e529b3487a93aa58adaf3a658b2  tools/hostcheck/test_upms_hostcheck.py
64f954eb2b13e226ed7c477d08b7daac5b52b8409deb07ca33e0806f4b9c02c6  tools/hostcheck/TEST_MATRIX.md
cff13b1a85a3f0c5009ba123daed4ac6bf5bc12bd5bfa7560f236ae253f82599  tools/hostcheck/mutants.py
d202fa956e73dcbb8aefb8f486c54a70c082ce0997b4d74e9e820ada6de76983  tools/hostcheck/README.md
4622d76a2c4596e3bf25f2ab3615681e33436e6aa6bcc1a398a864204adca43d  probes/gate0/results/hostcheck_mutants_2026-11-06.md
319595ab2d977c0bad5161b7b9cf2b2393120745343d7bc5c355527591d75ca3  probes/gate0/results/hostcheck_2026-11-06.json
dab82fff1256a3797c2635a8bdf502397c0c918a0edbec3cd95e7a7a721e2c57  workplans/active/UPMS_Gate0_Specification_1_36_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Supplementary local files consulted, without UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-implementation/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-implementation/references/python-engineering.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
```

**Read:** the checker; the runner’s mutation definitions, assembly, phase instrumentation, classifier and classifier controls; README and matrix; test inventory and selected bodies covering fixture infrastructure, numeric validation, encryption, mount escapes, administrators, supervision, read-only guards and entry points; D4 §16.1 and surrounding resource context; evidence HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and replacement passages; profile status, bindings and outstanding obligations; package 1.36’s review; D-147; diagnostic JSON; mutation-record provenance, classifier outcomes, counts and selected catch records.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; substantial portions of the older swap, hibernation, coredump, storage-topology and client-search test bodies; the complete repeated evidence change-history inventory and its byte-for-byte reconstruction claim; every detailed mutant outcome; accepted D1–D3 texts and ratification records; underlying feasibility-probe artifacts; live host configuration and physical storage. Supplementary methodology and Python sources were consulted selectively. Memory supplied review discipline, not current technical conclusions.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. All counterexample outcomes below are **static predictions**, not reproduced results.

I am not blind to package 1.36. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md` states:

> “Same-model-family review is not independent review.”

This record therefore does **not** satisfy the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC37-EV-01 — Framework handling can still become a scored body failure or hang

**Severity:** material evidence-classification defect.  
**Earliest owner:** evidence 1.35 §4.11, HC-1(a).  
**Realization:** `mutants.py`, `_mark`, lines 188–190; `_part_run`, lines 225–236; `_body_run`, lines 245–259; `body_failures` and `classify`, lines 343–407.

HC-1(a) requires:

> “from the moment an exception leaves a test part (setup, body, teardown, a cleanup or a subtest) until unittest has finished handling it the test is in no phase”

It also requires:

> “the phase being tagged on each exception where it was raised”

The new wrapper does not establish either property completely.

#### Counterexample A: recording the framework phase itself stalls

Use the runner’s existing marked-variant convention:

```python
variant = src + '\nUPMS_VARIANT = 1\n'
```

At the beginning of `test_zram_identified_by_number_not_name`, before its checker calls, insert this documentary classifier control:

```python
if hasattr(hc, "UPMS_VARIANT"):
    class SlowRepr:
        def __repr__(self):
            time.sleep(600)
            return "unavailable"

    with self.subTest(stage=SlowRepr()):
        raise unittest.SkipTest("fixture unavailable")
```

This is a proposed fixture, not a reviewer modification.

**Static trajectory:**

1. `_body_run` flushes the ordinary test ID with phase `body`.
2. Opening the subtest records its phase in `_upms_phase`; it does not write a progress record.
3. The subtest raises `SkipTest`.
4. `_part_run` calls `_mark(test_case, 'framework')`, where `test_case` is the `_SubTest` object.
5. `_mark` updates `CUR`, but constructs its JSON using `test.id()` **before** writing or flushing it.
6. The inspected Python 3.10 `_SubTest.id()` calls `_subDescription()`, which formats parameter values with `!r` (`case.py`, lines 1431–1443).
7. `SlowRepr.__repr__` stalls during this instrumentation. The last flushed progress record remains the enclosing test’s `body` record.
8. Both the full run and the isolated mutant rerun time out with that same record. Against the unchanged checker, the conditional is false and the original test completes.
9. The timeout branch consequently returns:

```text
caught (hung) by test_zram_identified_by_number_not_name
```

The stall occurs while the runner is attempting to record framework handling, after the guarded subtest raised. It is not a checker hang or execution continuing in the test body.

The new `slow_subtest_skip` control uses the plain string `stage="skip"`. Its identity formatting completes, so it does not discriminate this construction.

#### Counterexample B: framework handling raises a replacement exception

At the same injection point, use a cleanup skip whose first string conversion raises an ordinary exception:

```python
if hasattr(hc, "UPMS_VARIANT"):
    class BrokenSkip(unittest.SkipTest):
        def __str__(self):
            if not getattr(self, "format_failed", False):
                self.format_failed = True
                raise RuntimeError("skip formatting failed")
            return "cleanup unavailable"

    def cleanup():
        raise BrokenSkip()

    self.addCleanup(cleanup)
    self.doCleanups()
```

**Static trajectory:**

1. The cleanup callback raises `BrokenSkip`; `_tagged` correctly gives that exception phase `cleanup`.
2. The inner `_part_run` marks framework handling.
3. Python 3.10’s `_Outcome.testPartExecutor` handles the skip by calling `str(e)` (`case.py`, lines 62–64).
4. That call raises a **new** `RuntimeError`. It is raised by framework handling, outside `_part_run`’s `try: yield … except` region.
5. Nothing tags this replacement exception as framework-originated.
6. It propagates through `doCleanups()` into `_body_run`, which tags any still-untagged exception `body`.
7. The outer unittest outcome records a normal test error. Its fingerprint contains the test method’s call to `doCleanups()` and the `__str__` frame.
8. The same error recurs in the isolated mutant rerun; the unchanged-checker body completes. The suite still runs the control’s number of tests.
9. `body_failures` admits the error, and `classify` predicts:

```text
caught by test_zram_identified_by_number_not_name
```

The original cleanup exception’s correct tag does not transfer to the replacement exception. Marking progress as `framework` does not help the ordinary-failure classifier, which uses the exception tag instead.

These constructions preserve the runner’s fresh-directory assumptions. They challenge **phase discrimination**, independently of the explicitly bounded causal-attribution claim.

#### Related regression: successful subtests do not restore the owning body’s progress

`_part_run` obtains `before` from `CUR[id(test_case)]`. For a newly created `_SubTest`, that entry is normally absent, so `before` is `unknown`. After successful subtest completion, it writes the subtest’s ID and that phase:

```python
_mark(test_case, before)
```

For example, prepend:

```python
with self.subTest(stage="ready"):
    pass
```

to `test_next_run_does_not_wait_for_a_still_pending_process`, then use the runner’s existing blocking-`waitpid` mutant. The subsequent genuine body hang can retain the subtest’s `unknown` progress record and be rejected as a harness timeout. The positive control for a hang after cleanup does not cover a hang after subtest completion.

This is a conservative false negative, unlike counterexamples A and B, but it demonstrates that the replacement mechanism does not preserve the enclosing phase consistently.

**Consequence and limit.** SC36-EV-01’s specific cleanup-skip stall is addressed. Its claimed general closure is not. The runner can still score a non-body failure or hang as a catch, and its new subtest handling can also reject a genuine body hang. These static constructions do **not** establish that any retained one of the 91 mutant results was contaminated.

**Bounded repair.**

Repair phase ownership and provenance at the existing instrumentation boundary:

- Record progress using the owning test’s stable identity, without formatting subtest parameters before the phase is flushed.
- Preserve framework provenance for exceptions raised during outcome handling, so an enclosing body wrapper cannot relabel them.
- Restore the enclosing test’s phase after subtest completion.
- Add negative controls for both constructions above and a positive control for a genuine hang after a completed subtest.

Keep the existing failure-fingerprint and differential-rerun limits explicit. Reconcile HC-1, README and retained mutation evidence. No host-software emulation or D1–D3 change is required.

## Other findings

### R37-01 — Accepted decimal group numbers are compared by spelling, omitting primary members

**Severity:** D4 conformance and evidence-coverage defect.  
**Owner:** D4 0.33 §16.1, “External backups, administrators.”  
**Locations:** `upms_hostcheck.py`, `read_table`, lines 702–710; `check_admins`, lines 713–727.  
**Evidence affected:** HC-1(a), C-16.1-4 and the account-file matrix row.

D4 §16.1 requires reporting:

> “accounts in the sudo, wheel or admin groups (named or primary) in the local account files”

The new decimal predicate accepts leading zeroes. `test_is_decimal_ascii_only` expressly accepts `"00012"`, and `test_devkey_ascii_only` accepts `"0253:000"`.

Nevertheless, `check_admins` compares account and group numbers as raw strings:

```python
gids.add(r[2])
...
admins.update(r[0] for r in pw if r[3] in gids)
```

**Concrete counterexample.**

With the caller’s UID controlled as 1000, supply these local account files:

```text
# /etc/passwd
root:x:0:0:root:/root:/bin/sh
me:x:1000:1000::/home/me:/bin/sh
bob:x:424242:027::/home/bob:/bin/sh

# /etc/group
sudo:x:27:
```

The comment labels above identify the files; they need not be fixture contents.

**Static trajectory:**

1. Both tables have the required field counts and pass the ASCII decimal predicate.
2. `me` is identified as the caller.
3. The sudo group contributes the string `"27"` to `gids`.
4. Bob’s primary-group field is `"027"`. As an ASCII decimal number it denotes the same group ID, but string membership rejects it.
5. No explicit member is listed in the group row.
6. The checker returns `INFO` with:

```text
No other account is in the sudo, wheel or admin group
```

The inverse spelling arrangement—group ID `"027"` and primary-group ID `"27"`—has the same defect.

**Why the existing limitation does not cover it.** The reported limitation excludes network-directory accounts, sudoers rules and other privileges. This construction concerns precisely the local primary-group relation the checker says it examines. D-147 permits an honest `UNKNOWN` or stated residual; it does not justify a negative result after silently comparing accepted numeric identifiers as text.

**Coverage gap.** `test_admins_named_and_primary` uses identical `"27"` spellings. The new account-number tests distinguish malformed Unicode digits from words, but do not distinguish numeric identity from textual identity.

**Bounded repair.** Compare validated UID/GID fields by their decimal value, including the caller-identity comparison. Alternatively, if noncanonical spellings are deliberately unsupported, return `UNKNOWN` for that account table and state the supported form. Add both zero-prefix directions alongside ordinary named-member, primary-member and self-exclusion positives.

This is a static counterexample within the accepted input grammar. It is not evidence that the pilot account files contain such entries or that an actual administrator was omitted from the retained snapshot.

## Disposition of package 1.36 findings

“Addressed” means statically addressed in the inspected bytes, not reviewer-executed qualification.

| Package 1.36 finding | Disposition | Basis |
| --- | --- | --- |
| **SC36-EV-01** | **Original construction addressed; general closure incomplete** | `_part_run` marks framework handling before unittest converts the cleanup skip reason. The retained control reports that case as a harness timeout. SC37-EV-01 exposes identity-formatting and replacement-exception paths that still produce false catches, plus incorrect restoration after subtests. |
| **R36-01** | **Reported predicate defect addressed** | `is_decimal` uses ASCII `[0-9]+`; device keys, swap numeric fields, mount IDs and account numbers use the narrower validation. Tests include superscript and Arabic-Indic digits beside reassuring inputs and resolving slave aliases. The octal decoder rejects non-octal numeric escapes. R37-01 is a separate numeric-identity defect, not continued acceptance of those Unicode digits. |

The claim that every package 1.36 finding is closed in its full stated scope is therefore **falsified**.

No new contradiction was identified in the inspected D-147 null-cipher disclosure, conservative systemd-coredump classification or physical-backing limitation. Those policies are not reopened by these findings.

## Evidence assessment

Static accounting of the supplied files gives:

| Item | Count |
| --- | ---: |
| Unit-test methods | 185 |
| Reported control test count | 185 |
| Classifier-success lines | 31 |
| Scored catch lines | 91 |

No result line beginning `SURVIVED`, `HARNESS` or `classifier WRONG` was found. The retained mutation record binds the reviewed checker, tests, matrix and runner hashes. These are author-retained results, not reviewer-reproduced results.

The reported non-ASCII-digit mutant is caught by six test methods, including the account, mount, swap and resolving-slave cases. The non-octal escape mutant is reported caught by `test_non_ascii_mount_escape_kept_literal`. These records support the particular R36-01 repairs; they do not establish numeric-identity completeness.

The diagnostic JSON binds the reviewed checker and records Python 3.10.12 at `2026-11-08T00:22:33+0000`, which is 7 November in America/Chicago. Its eight warnings and zero unknowns agree with profile §3.1. It reports apport as the active user crash handler and states the physical-backing limitation. It is a historical, home-redacted snapshot, not live host verification.

The runner counterexamples were traced against the inspected local Python 3.10 unittest source. The retained run identifies Python 3.10.12 but does not bind its standard-library file digest. Compatibility with the profile’s proposed Python 3.12 deployment was not established by this review.

Evidence Appendix B states:

> “**No status records execution**”

The C-16.1 `covered` labels describe designed evidence. Standalone tests and mutation records do not establish daemon scheduling, nonblocking service startup, HC-1(c)’s syscall tracer, one-time notices, restricted logging or exclusion of findings from agent-facing results. HC-1 correctly distinguishes its future tracer from the weaker standalone guards.

Materiality was assessed against truthful confidentiality reporting and defensible evidence classification. One supplied package was reviewed. No executable variants or experiments were run; all new constructions are documentary. The retained inventory contains 91 mutants and 31 classifier checks. Earlier development, discarded variants and selection history were not reconstructed, so these are not counts of the complete development search. No D1 or D2 acceptance conclusion is drawn.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.33 §16.1 with its selected initial default** | **NO-PASS** | R37-01 violates the required local primary-group reporting. The underlying requirement remains coherent; weakening it is unnecessary. |
| **Evidence 1.35 HC-1 and C-16.1 rows** | **NO-PASS** | SC37-EV-01 defeats the claimed phase discrimination. R37-01 exposes an omitted discriminating account-identity case. |
| **Checker and its tests as §16.1’s initial default, including mutation evidence** | **NO-PASS** | A local primary member can be omitted, and the runner can still score framework behavior as a body catch. |

The prohibition on execution is not the reason for these decisions. The specific static trajectories are.

`AGENTS.md` identifies D4 0.22/evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Current source bytes do not become ratified through repository presence, successful diagnostics or this review. Corrections require new candidate identities and affected evidence; this record authorizes no changes to frozen artifacts.

## Profile 0.39 and Gate 0

Profile 0.39 remains **PROPOSED, unaccepted and unratified**. Its opening status states:

> “It binds nothing until the product owner accepts it after independent review.”

Its host-check summary agrees with the supplied diagnostic snapshot. The owner’s intention to disable `/swapfile` remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. P-4’s session-identity residuals and other operational-evidence obligations remain. Their underlying artifacts were not requalified here.

## Questions for the owner

1. Who will provide review of the corrected checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure domains will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

The technical findings need no new policy decision: their bounded repairs fit the existing D4 and evidence scope under D-147. Ratification and Gate 0 passage remain the owner’s decisions.

