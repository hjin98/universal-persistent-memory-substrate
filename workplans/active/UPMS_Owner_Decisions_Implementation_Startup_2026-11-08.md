# UPMS Owner Decisions on Implementation, the Start-up Rule and Usage, 8 November 2026

8 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

The author put four recommendations to the owner in the Claude Code session that is implementing Slice 1a-core. The owner answered: **"I approve your recommendations. Proceed."**

This record does not ratify any text. D-150 sets the direction of a D4 revision. That revision needs independent review and the owner's ratification before it becomes accepted-current; until then D4 0.36 governs.

## Decisions

| ID | Decision (the recommendation as shown) | Basis |
| --- | --- | --- |
| **D-150** | **SERIOUS CHALLENGE SC-I2-01 is resolved in direction by distinguishing ordinary start-up from restore.** Take an operation entry that has no decision and no canonical idempotency row, and whose preconditions fail. At **ordinary start-up** it is decided `void`, with its reason class and terminal receipt. During **restore**, it is contained (`restore_unresolved`). The author drafts D4 0.37 and evidence 1.39 with only this change, for independent review and ratification. Until then the implementation keeps the more conservative containment at start-up. | Ordinary start-up runs against the latest committed canonical state. A canonical commit writes its idempotency row in the same transaction, so "no row and preconditions fail" shows that the operation never applied and that a later commit changed the state. Restore replays over an earlier cut that may lack effects committed after it, so a failed precondition there establishes nothing. SC-I2-01 is in `UPMS_Slice_1a_Core_Increment_2_Astra_Review.md`. |
| **D-151** | **Implementation of Slice 1a-core continues before Gate 0 passes.** | The ratification of D4 0.36 is the owner acceptance its status line requires before implementation starts (core §1.3). Gate 0's remaining probes need parts of the implementation: D4 migrations for P-1, the log writer for P-3. The risk is rework if a probe fails. |
| **D-152** | **Gate 0 question 5 is answered in direction:** <ul><li>the owner names a second machine they control on another site, reachable by the author over SSH;</li><li>the owner states whether it also hosts the recovery-log copy or whether that goes to a third location;</li><li>the author may install OpenBao on both nodes, with the unseal material held by the owner as D-139 states.</li></ul> | Profile 0.42 §3.5–§3.6; D-125, D-126, D-139. **Not yet actionable:** the machine is not yet named, so probes P-2, P-3, P-8 and P-10 stay blocked, and the implementation keeps the non-qualifying local key store. |
| **D-153** | **The usage split continues.** Whichever of Claude and Codex has more weekly usage remaining does most of the work. Both keep a reserve for cross-family review: Codex (Astra) reviews what Claude writes, and Claude reviews what Codex writes. | The owner's instruction of 8 November 2026. Claude had used about 19% of its week and Codex about 44% at the last check. |

## Unchanged

- D1 1.20, D2 1.11, core 6.26 with its annexes, and D4 0.36 with evidence 1.38 remain accepted-current.
- Owner decisions D-1 to D-149 are unchanged.
- Gate 0 is not passed.
