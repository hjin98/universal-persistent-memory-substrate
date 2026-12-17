# Disposition of Gate B stage B-0

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), integrating session. This disposition is a proposal: it accepts nothing on the owner's behalf.

Inputs:
- the B-0 deliverables by GPT-6.2 Sol (D1–D6 and the exit trace, commit `70d6090`);
- the cross-family Claude review `UPMS_Gate_B_B0_Claude_Review_2026-12-17.md`, verdict **fit with repairs**.

## Determination

1. **D1–D6 stand as the B-0 contracts, with two corrections to D1**, to be made in a D1 revision by Sol:
   - ABANDON's plan first requires reconcile PROCEED;
   - the "observe absent readiness" step of `record_owner_restore` comes from §B0.5, not from the model.

   The D1 revision also adds, per operation, the lone-rollback column that 0.29 §B6.2 requires: detected by a peer, detected by a classified trace, or a crash-equivalent prefix.
2. **The exit trace's "model round" routings are withdrawn.** None of J1–J10 meets candidate 4 §5's model-round criteria. The one exception is conditional: a same-boot instance cycle under J3, needed only if a real restart cannot change the instance's device number (0.29 §B7.3).
3. **D4 clarifications.** The genuine D4 gaps (J1 owner-side model use, the J2 ledger layout, the J5 inventory, the J6 children scope, the J3 interrupted-open precedence, the §B7.5 wording) go to proposal 0.29, for cross-family review and owner ratification (OD-8).
4. **Implementation work, class (a).** J1, J3, J4, J5 and J8, and the producer parts of J2 and J9, are implementation work under 0.28 and 0.29: owner tool revision 8, the host-reader split, the ledger and policy writers, the launcher change, the CLI branch and the inventory.
5. **Already open or owner items.**

   | Item | Status |
   |---|---|
   | J4 interval | §B9.2 / OD-2 |
   | J5 disposition | OD-5 |
   | J7 | OD-2 and live measurement |
   | J9 | §B9.1, §B9.7, Gate A profile and Gate C |
   | J10 | §B9.4 |

6. **Clearance of implementation scope.** This replaces the exit trace's table.

   | Scope | Determination |
   |---|---|
   | B-0b: owner tool revision 8, host-reader lock/readiness split | Cleared for planning; coding after OD-8 |
   | B-1: adapter, ledger and policy writers, parser | Cleared for planning; coding after OD-8 |
   | B-2: nonce, `aid-1` consumers, inventory guard | Cleared for planning; coding after OD-8 |
   | B-3: secrets, sinks, launcher per 0.29 §B3.2, capacity logic | Cleared for planning; coding after OD-8 |
   | B-4: retirement, enrollment, entry routing (including the test-restore admission fix) | Cleared for planning; coding after OD-8 |
   | B-5: 0.15 Gate B row through the adapter | Cleared for planning; a positive live ABANDON needs the Gate A profile and its no-write proof producer |
   | L: live witnesses | Operational holds: OD-2; swap off; revision 8 installed; ledger slot; enrollment authorization; unlocks; restart authorization. D5 class (c) rows also need OD-5 and, where stated, Gate C |
   | Enrolled teardown | Held (§B9.4) |

## Next

1. Sol reviews 0.29.
2. The owner decides OD-8.
3. Claude writes the implementation workplan (candidate 5) from the B-0 contracts, this disposition and 0.29.
4. Sol reviews that workplan.
5. Codex implements stage by stage, with cross-family review at each stage.
