# Cross-family repair check of Gate B model round 11b

17 December 2026 · Claude agent (Anthropic, Opus 5.5), cross-family checker of GPT-6.2 Sol's round 11b, delegated by the integrating Claude session. Read-only; four small probes; the suites were not run.

**Subject:** the uncommitted diff on `748f3c6`:
- model `cd84e7e8…`
- protocol tests `fbd15829…`
- host tests `7b6bcf14…`
- table `5718a4ff…`

These digests match the evidence and the log headers. The logs report: protocol `Ran 43 tests in 1715.874s OK`; host `Ran 69 tests in 641.903s OK`. The integrating session recorded the agent's report below.

## Verdict

**PASS with repairs.** One Medium finding, with a small repair. Everything else checks out.

## Findings

| Rank | Finding | Disposition |
|---|---|---|
| Medium-1 | **RESCIND accepts an unknown first-write observation as absence.** RESCIND is admitted at an unsettled PREPARED and requires the ABANDON attestation (proved no write), so it depends on absence. But the narrowed scope covers only settled PREPARED. A probe at raw PREPARED with an unknown observation plans `RESCIND_PREPARED`; round 11 refused it, and after the rescission settles the state may serve. A present write is still refused. This contradicts the rule that only positive absence lets a dependent path proceed. The integrating session's brief caused it by qualifying the scope as "settled". | Round 11c: the RESCIND branch requires positive absence; add a focused test (raw PREPARED with unknown: refused; with `()`: admitted) and a mutant. |
| Low-2 | The overlay check copies the model's scope predicate, and compares only reconcile and may-serve, not command admission, so it cannot catch a scope error. | Round 11c: a command-admission comparison under the unknown overlay. Every command whose check is ABANDON, IMAGE (for START) or WRITE must be refused under unknown. |
| Note | Eight new holds on forward or corrected rows with a pending intent are conservative and cannot dead-end once the producer reports the write. | None. |

## Confirmed

- **Scope.** Apart from RESCIND, no absence-dependent decision lies outside the scope:
  - START, ABANDON and WRITE are inside it.
  - Selection, seal and release after the decision, and PREPARE of a new attempt, come after the decision.
  - At ten probed states outside the scope, unknown and positive absence gave identical reconcile, may-serve and admission for every command.
- **Host test.** The six changed lines expand the same steps and only supply positive absence after PREPARE. AUTHORIZE and ENROLL run on the real unknown default. No assertion was removed or weakened.
- **Mutants.** All seven alter their intended guard, and each is killed by its intended test. The subtest swallowing is fixed. Three extra narrowing mutants of the agent's own were also killed. The mismatched-digest test exercises identity at reconcile and at apply.
- **Decision cuts.** The 810 decision cuts are real: incident, suffix and after-release paths. Each asserts completion of the same record, or the authority-rollback hold.
- **Table.** The 11,805 principal rows are unchanged from `748f3c6`. The 11b overlay counts recompute exactly (7,855 reason, 7,662 outcome, 194 serving), and every change is explained.

## Examined and not examined

**Examined:**
- the diffs and the relevant model functions;
- the brief, the report, the evidence and the table;
- the protocol, host and focused logs;
- four probes.

**Not examined:**
- the suites were not run;
- the cut populations were not regenerated;
- the other profiles' tables;
- the host stub internals;
- real producers, storage and containment.

## Required answers

- **Material findings:** Medium-1 and Low-2. No agents were launched.
- **Realized results:** reviewed realized results and ran probes; prepared no gate evidence. The null envelope is the examined and not-examined lists above.
- **Variants:** one subject revision; four probes, each run once; four ad-hoc model mutants (three narrowing, one widening).
- **D1/D2 authority:** none relied on, so no tension search was made.
