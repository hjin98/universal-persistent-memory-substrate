# Cross-family review of Gate B model round 11

17 December 2026 · Claude agent (Anthropic, Opus 5.5), cross-family reviewer of GPT-6.2 Sol's round 11, delegated by the integrating Claude session. Read-only.

**Subject.** Round 11, uncommitted on `c104baa`:
- model `a48da25a…`;
- tests `02c1a8a5…`;
- table `e370fcd9…`;
- the round 11 evidence.

The digests match the evidence and the log header; the log shows `Ran 36 tests in 1728.308s OK`. The integrating session recorded the agent's report below. The probe scripts were temporary and are not retained.

## Verdict

**PASS with repairs.** The write-ahead intent fix is correct and not vacuous. There is no High finding. One Medium finding (the scope of the "unknown" hold) needs a narrower model before binding. The Lows do not block.

## Confirmed

**Every START and selection append goes through the intent.**
- Only `_begin` builds such records, and both sites publish an intent.
- The ledger append happens only in `_complete_phase_intent`, which appends the stored record byte-exact (kind, attempt, data, `previous = tail`; for selections: value, role, predecessor digest and proof).
- No other path appends either kind. This covers second attempts, retained-original, corrected selections and re-registration.

**Supersession is atomic.** One container replace sets the authority to the head digest and clears the matching intent, so there is no window with neither.

**Every cut completes the same decision or holds.**

| Cut | Outcome |
|---|---|
| Crash after the intent, or ledger rollback to the immediate predecessor (the harness checks these produce the same state) | The same record is completed. |
| Ledger rollback to an older document with the intent present | Hold: `phase_intent_prefix_unproved` |
| Authority rollback with the raw append present | Hold: `phase_intent_missing_after_append` |

All commands except RESOLVE_UNBOUND (attempt-0 owner tuples only, no ledger effect) are refused while an intent exists. Neither ABANDON-as-never-entered nor a different selection is ever admitted. A stale intent survives only through a container rollback or restore, and every such case holds. No false hold or dead end was found on the normal path. Completion requires current proof at plan and at apply.

**Cut matrix.** The 14 cuts per setting are exactly the principal's intent edges: 2 START, 8 no-write, 2 forward and 2 corrected. An exact-count assertion guards against vacuity.

**Tri-state first write.** `None` holds; only `()` lets dependent paths proceed. No omitted observation is treated as absence.

**Re-registration refusal.** It is correct and minimal:
- It applies to persistent changed roles only, so scratch is excluded.
- It moves 0.28 §B1.4's "both nonce paths empty at intent" rule forward to authorization.
- OD-7 continuation goes through `_nonce_step` with a surviving binding, so no owner-accepted behaviour is removed.

**Principal table.** Collapsing each intent edge maps the 11,791 non-intent rows one-to-one onto round 10b, with identical decision, reason and may-serve. Only the rollback summaries of the 14 raw-append rows differ, as the evidence states. The exit-target change from 14 to 16 is justified, and no assertion was weakened.

**Round 10b Lows.** All are closed: restart-probe equality, the renamed joint-rollback test, owner refusal at rollback holds.

## Findings

| Rank | Finding | Disposition |
|---|---|---|
| Medium-1 | The unknown-observation hold is global. It applies whenever the current attempt has no write row: before any attempt (ordinary serving stops and PREPARE is refused), in the initial state, on every owner command, and after a released no-write attempt, but not after a released forward attempt. Before any attempt there is no pinned target, so the producer's observation is undefined. | Repaired in round 11b: restrict the hold to states that decide on absence (head PREPARED or STARTED without a write row, or a pending intent). |
| Low-2 | The selection proof-identity check is untested, because harness attestation digests are constant. No round 11 guard has a counterfactual mutant. | Round 11b: a mismatched-digest test, and mutants for the new guards. |
| Low-3 | Completion admits the fixed decision before the bound-scratch, nonce, retention and exchange checks, so the restart window toward `started_recovery_path_unproved` starts at the intent. This is correct (indistinguishable from append plus rollback). | Stated in 0.31 §B6.3. |
| Low-4 | Decision cuts cover only the principal path. | Round 11b: decision cuts on an attempt after a released attempt and on intents in the incident and suffix sweeps, or a recorded bound. |

## Examined and not examined

**Examined:**
- the full model and test diffs, with the surrounding reconcile, projection, begin, loss/restore and rollback code;
- the evidence, the brief and Sol's report;
- the OD-7 record and 0.28 §B1.4;
- the round 10b repair check and the log;
- a full crosswalk of the principal table;
- behavioural probes: restart equivalence, proof mismatch, the unknown hold at enrolled and post-abandon states, a policy taint during an intent, and the initial state.

**Not examined:**
- the suite was not run;
- the incident, suffix and restore sweep counts and the comparator profiles;
- exit counts beyond the assertions;
- the host and owner-tool files;
- real producers, storage and sync.

## Required answers

- **Material findings:** as above. No agents were launched.
- **Realized results:** reviewed realized results and ran small probes. No gate evidence was prepared. The null envelope is the examined and not-examined lists above.
- **Variants:** one subject revision; three probe scripts, each run once. The Low-2 mutant was argued from the code and not executed.
- **D1/D2 authority:** none relied on, so no tension search.
