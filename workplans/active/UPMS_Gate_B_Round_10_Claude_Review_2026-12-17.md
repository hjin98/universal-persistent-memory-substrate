# Cross-family review of Gate B model round 10

17 December 2026 · Claude agent (Anthropic, Opus 5.5), cross-family reviewer of GPT-6.2 Sol's round 10, delegated by the integrating Claude session. Read-only. Subject: model round 10, uncommitted on `1343d41`: `src/upms/gateb_protocol.py` (`e53a98c0…`), `tests/test_gateb_protocol.py` (`9c3f9bf1…`), `UPMS_Gate_B_Round_10_Evidence_2026-12-17.md`, `UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md` (`d226e64f…`). The integrating session recorded the agent's report below; its synthetic probe scripts were temporary and are not retained.

## Verdict

**PASS with repairs.** The model logic held under every falsification probe. The repairs concern the harness, the evidence scope and the 0.30 text, not the model's decisions.

## Confirmed

- Bound digests match the evidence; the final log shows `Ran 32 tests in 1042.202s OK`.
- All 11,791 principal rows and every incident group are identical to round 9; only the rollback column and summary are new. The record codec is unchanged.
- The test diff adds assertions and removes none. The seven existing reasons added to `EVIDENCE_LOSS_HOLDS` tighten the assertion.
- Rollback counts add up: 350,931 + 3,149 + 5,772 = 359,852 per setting.
- The injector (`rollback_ledger_document`) applies the rollback to the state itself; every peer is untouched; branches, the current document and a bad tail are refused.
- The cut set covers every ledger prefix on each state's path; with an empty policy chain it is complete for the explored schedule. The stated bound is honest.
- Crash equivalence compares the whole reconciled state of `crash(rolled)` against `crash(before)` for the actual pre-append state; it is strict. In all 5,772 crash-equivalent cuts the live continuation also equalled the continuation from `before`.
- SC-1: the residue check covers the sealed name, `.partial`, working copy and `scratch:decompress` staging, needs the effective prepared, settled, inventory and reader records with exact digests, and cannot fire after a rescission (rescission precedes `prepared_settled`).
- SC-2: the owner's receipts bind witness digests at `PROJECT_POLICY` and at `clear_policy_guard`; a substituted witness and a repeated incident both hold; no false holds on the normal path.
- Completion authorization, disposition scope plus phase barrier and the rescission cause binding are minimal and consistent with 0.28. Nothing outside the brief changed.

## Findings

| Rank | Finding | Repair |
|---|---|---|
| Medium-1 | No model transition sets `capture_residue`, `migration_writes` or `capture_staging`, and the policy chain is empty on all principal states, so the 359,852-cut matrix shows nothing about SC-1, SC-2 or the first write; those rest on single-state tests. The reviewer's own injection sweeps (6,784 residue injections, 3,836 target-write injections, 55 sampled policy states × 4 orders, 7,292 cuts) found no defect. | Add environment edges for capture publication after READER and an observed target write after WRITE, or fold an injection sweep into the exploration test; add a sampled policy-order × rollback sweep; report the counts in the evidence. |
| Medium-2 | The evidence says that if storage keeps the chains in separate files, a single-file cut retains the other chain. Such cuts reach owner-actionable holds not tagged as rollback causes, and after a restart the owner tool can resolve or dispose generations the lost attempt had bound. | 0.30 requires both chains in one atomically replaced document, and the evidence sentence goes; otherwise add a single-chain sweep and a hold. |
| Low-1 | The harness accepts any of 27 rollback reasons as a hold and does not check that the hold refuses commands. The reviewer found no command admitted at any rollback hold; after a restart, admitted disposals at two traced cuts were safe. | Assert command refusal at each rollback hold; add one post-restart probe. |
| Low-2 | `owner_disposition_authorization_missing` covers both lost ledger scope and lost fences. Not found reachable in the matrix. | Use a distinct reason, or check fences under the existing fence reasons first. |
| Low-3 | Owner tool revision 7 keeps no witness-digest receipts and does not check completions or dispositions against their ledger authorization. | 0.30 lists these as owner-tool and producer obligations, with the first-write and residue producers. |

## The possible SERIOUS CHALLENGE (irrevocability at an unwitnessed append)

In the model no outside effect is possible between a `migration_started` or `selected` append and its first peer projection: the reconciler's next effect is the authority projection; WRITE needs a settled start; disposal needs a settled head or selection; owner policy and boot effects do not depend on these records. The equivalence to a crash before the append is genuine, and after rolling back an unprojected FORWARD selection a different choice does become available.

This is a wording tension, not a safety conflict. 0.28 says the first synced selection record fixes the choice irrevocably, yet makes no-write selection depend on the authority's proof that the attempt never durably entered `migration_started`, a peer-based test. Proposed D4 reading for the owner: irrevocability means no surviving dependent effect (peer projection, trace or report) is ever reinterpreted, and every cut leaving one holds; a lone rollback that removes the record before any dependent effect is a crash before the append; and the supervisor reports a start or selection to an operator, caller or Gate C only after its first peer projection is synced, since such reports are the only outside effects the model does not represent. Route to D3 only if irrevocability is wanted as a historical fact independent of peers, which needs a monotonic anchor outside the document.

## Examined and not examined

Examined: the full diff, brief, Sol's report, the evidence, the round 9 and 10 tables, the relevant 0.28 and B-0 text, the owner tool's policy handling; 14 read-only synthetic probes on the owner-selected setting (residue and target-write injections, sampled policy orders, single-chain cuts, post-restart admission, live continuation). Not examined: the other two settings in probes, incidents crossed with rollback, second-attempt and re-registration histories beyond Sol's tests, repeated rollbacks, real producers, storage durability, the owner tool's behaviour, Gate C.

## Required answers

- Material findings: as above; no agents launched.
- Realized results: synthetic model probes and review of realized model results; null envelope as above.
- Variants: 14 probe scripts (injection and admission sweeps); the first residue probe was corrected after it produced oracle artifacts; the policy sweep sampled every 40th qualifying state; nothing selected on results.
- D1/D2 authority: none relied on; no tension search.
