# UPMS Owner Decisions D-176 to D-181: The Gate 0 Readiness Assessment's Options, 22 November 2026

22 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**These are owner decisions.** They answer the decisions that Claude put to the owner on 22 November 2026, from the Gate 0 readiness assessment, revision 2:
- **The assessment:** `workplans/active/UPMS_Gate0_Readiness_Assessment_2026-11-22_Revision_2.md`, SHA-256 `4ad546a7111fc3482b85787f633169b944722a71ac130ce52585d71bb5c2567c`. Astra passed it as fit to put to the owner (`UPMS_Gate0_Readiness_And_P1_Migration_Probe_Repairs_Astra_Review.md`, `6d7f92a27168caa6cebeae425186c7cf48a94c08921e84dc5f12ccebfdb1ab98`).
- **The P-1 run:** `workplans/active/UPMS_Gate0_Probe_P1_Migrations_Five_Versions_2026-11-22.md`, `f496bef4e210ac7c7b11d2f65a6135d8f0fc349f7b88a7263e8c77496501ea38`.

Claude asked: "Take the recommended option on every Gate 0 decision?"

## 1. What the owner said

> "Yes, all recommended"

## 2. Decisions

| ID | Assessment | Decision |
| --- | --- | --- |
| **D-176** | §3.1, row 10 | **P-1 counts as Gate 0's storage evidence:** the 6 November P-1 run with the migration-step run of 22 November 2026 on the five-migration schema, with the limits of that run's record (§3) attached. These are postmaster kills only, a selected catalog projection, and empty databases. |
| **D-177** | §3.2, rows 14 and 15 | **Gate 0's session item is met by P-4's "otherwise" branch:** the conservative rule of core §8.2, already bound in profile §3.2, under which all of the owner's agent sessions count as one for any guarantee that depends on unshared context. Compaction continuity and `_meta` protection stay unestablished; case I-1 checks the conservative grouping at Gate 1a-core. The MCP principal item is accepted as the feasibility argument of §3.2, with its stated limits: no MCP-to-authenticator path exercised, and no protection against code running with the owner's operating-system privileges. |
| **D-178** | §3.3, row 16 | **P-5 is met for Gate 0 by D-141's choice of option (a), MCP-only,** with its stated coverage. Option (b)'s qualification stays with a later profile revision, and case I-4 owes measured coverage at Gate 1a-core. |
| **D-179** | §3.4, row 18, option (A) | **P-9's proxy is accepted as sufficient only for annex R18's bounded Gate 0 feasibility question,** whether purge rewriting is fast enough at the pilot size, with the limits stated there: an extrapolation, a proxy format, purge debt unmeasured. P-9's real-segment measurement, purge debt and the aggregate lifecycle workload (R11, T168) are due at Gate 1a-core, once D4 §12 is built. This is not a P-9 real-segment pass or aggregate-purge qualification. Annex R18's per-unit key feasibility is met at library level by P-8 (D-175). |
| **D-180** | §3.5, option (A) | **D-174 stands after increment 7** as historical feasibility evidence, supported by the increment's regression evidence. Its measured envelope times are not transferred to increment-7 workloads, whose envelope behavior is unmeasured. |
| **D-181** | §3.6, option (A) | **A gate-scheduling decision for SC-P6-01:** Gate 0's residual for SC-P6-01 is discharged by this decision. SC-P6-01's operational closure stays pending until case I-6 and the applicable cases CM-1 to CM-8 run at Gate 1a-core. Nothing at Gate 0 demonstrates the runtime property. |

## 3. What follows

**Reconciliation due in the next profile revision.** Profile 0.60 §6 still states:
- P-9's real-segment measurement as a Gate 0 probe;
- SC-P6-01's operational evidence as "still to run".

The 20 November ratification also lists "the residuals of P-1, P-4, P-5 and P-9" and "the operational closure of SC-P6-01" as needed for Gate 0. The next profile revision records D-176 to D-181 against those rows, together with F-D451-01. This record does not edit any ratified text.

**Not decided here:**
- **Product acceptance and Gate 0 passage.** Gate 0's required closure includes "product acceptance" (core 6.29 §16). With D-176 to D-181, the assessment's other closure items are met or decided. Product acceptance and Gate 0 passage are the owner's separate act, which this record does not presume.
- **The open findings** stay attached as limits of the Gate 0 evidence, and none is closed or risk-accepted:
  - F-I7-02;
  - F-P13S1-RUN-01;
  - F-I7-01;
  - F-P13F-RUN-01;
  - the language-tagging cost finding;
  - F-G0P1R-01;
  - F-D451-01.
- **Acceptance.** No implementation or deployment is accepted.

**Revisit:**
- D-176, if a migration is added or changed;
- D-179, if the real-segment P-9 or the aggregate purge evidence contradicts the proxy's feasibility reading;
- D-177, if Codex's session behavior is shown to differ.

**Unchanged:** every accepted text, and owner decisions D-1 to D-175.
