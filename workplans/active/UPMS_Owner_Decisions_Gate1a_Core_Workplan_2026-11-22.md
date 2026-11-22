# UPMS Owner Decisions D-183 and D-184: The Gate 1a-core Workplan and the Replica Contract, 22 November 2026

22 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**These are owner decisions.** Claude asked: "Approve candidate 4 with the replica built against the test setup (A)?"

They answer two of the decisions in §6 of the Gate 1a-core workplan, candidate 4 (`workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md`, SHA-256 `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df`). Astra passed it in its fourth round as fit to put to the owner and to begin increment 8 under (`UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4_Astra_Review.md`, `15a2bbe449134f0238f640c07a075ceeb33ce135919827d004ce239f7d64a430`).

## 1. What the owner said

> "Yes, approve with (A)"

## 2. Decisions

| ID | Decision |
| --- | --- |
| **D-183** | **The Gate 1a-core workplan, candidate 4, at the hash above, is the approved cycle plan for Slice 1a-core.** Increment 8, the walking skeleton, may begin. The plan sequences work within delegated D4 space and changes no accepted text. |
| **D-184** | **Option (A) for the replica contract:** the online replica's contract behavior is built and tested against evidence 1.53's F-MODE `replica` fixture, a second PostgreSQL cluster, payload mirror and log-copy service on the test host (workplan increment 15). The pilot is still deployed in archive mode (D-163). Fixture success does not qualify a physical secondary: P-2, P-3 and P-10 stay unrun, and C-15-16 stays partial. Option (B), a revision moving the replica branches out of Gate 1a-core, is not taken. |

## 3. What this does not decide

- **Acceptance.** No implementation is accepted. Each increment still needs its outside-family review, and Gate 1a-core needs the owner's acceptance of the assembled package.
- **The workplan's later decisions** (§6), each at its point:
  - whether to establish an applicable Google Drive retention bound (optional, before increment 14);
  - configuration adoption, and the remaining owner values (at increment 18);
  - F-P13S1-RUN-01, only if a D4 §14 transfer change is proposed;
  - the next profile revision's reconciliation of §6 with D-176 to D-184.
- **Open findings.** None is closed. D-182 §3 lists them.

**Revisit D-183:** if a review of an increment finds that the plan's sequence cannot meet a D4 clause. The plan is then revised as a new candidate.

**Unchanged:** every accepted text, and owner decisions D-1 to D-182.
