# UPMS: Open Questions for the Owner after the Context-Mode Revision, 6 November 2026 (third set)

6 November 2026 · prepared by Claude (AI, Opus 5.5) · **not a decision record**: nothing here is decided

After D-133, the author drafted the context-mode revision and Codex reviewed it four times: core 6.22 to 6.25 with D2 1.8 to 1.11 (`UPMS_Candidate_6_22_Independent_Review.md` to `UPMS_Candidate_6_25_Independent_Review.md`). The last review gives **PASS for core 6.25 and D2 1.11 together** for accepted-current promotion, within its stated coverage. This set replaces questions 1, 3 and 4 of the second set (`UPMS_Gate0_Owner_Questions_2_2026-11-06.md`); its other questions stay open as written there.

## 1. State

| Text | SHA-256 | Codex decision |
| --- | --- | --- |
| Core candidate 6.25 | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | **PASS**, with D2 1.11 |
| D2 candidate 1.11 | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | **PASS**; F625-01 nonblocking (one unit cell omits model tokens for `X_mod`) |
| D4 specification 0.9, evidence specification 1.6 | unchanged | PASS under core 6.21; both must be revised to the modes (§10.10, the tool surface, I-6, T17, retries) before they can be ratified |
| OMP harness | P-11 revision 3 | Candidate for assembled mode only; not qualified |

**What the revision guarantees, in tool-mediated mode (Codex):** each response's memory content is within its class limit and the agent's requested limit; the task budget bounds the content released per task; every response carries a small control envelope (status, counts, how to get the rest) that is always sent, bounded each time and measured, but not capped in total; at most the L0 hub is pushed at session start; reuse of earlier text is off for Codex; context cost per task is measured against outcomes. It makes no claim about the model's context.

## 2. Questions

| # | Question | Author's recommendation |
| --- | --- | --- |
| 1 | **Ratify core 6.25 and D2 1.11 together** at the hashes above, confirming the content-only choice (task allowances exclude envelopes; envelopes are additional, each bounded; the session-start push is bounded separately)? | Yes |
| 2 | Accept **F625-01** as editorial debt, fixed in the next D2 revision, rather than a correction before ratification? | Yes; it is one unit label in a table cell, and the quantity's definition is correct |
| 3 | Then let the author revise the **D4 specification to 0.10 and the evidence specification to 1.7** for the two modes, reviewed by Codex, and the profile to bind tool-mediated mode for Codex with reuse off? | Yes |
| 4 | **OMP:** keep it as an unqualified assembled-mode candidate, with qualification work (complete pre-send accounting, message-level non-persistence, retries and compaction) after Slice 1a-core is running on Codex? | Yes; Codex remains the first integration |
| 5 | Values (reference tokenizer, class and task allowances, envelope and setup limits, `x_max`, `q_x`) after calibration, as D-122 says? | Yes |

The second set's questions 2 and 5 to 10 (the confirmation record, the secondary machine, OpenBao recovery, the encrypted volume, the capture path, D-130's reading and qualification claims) remain open as written.
