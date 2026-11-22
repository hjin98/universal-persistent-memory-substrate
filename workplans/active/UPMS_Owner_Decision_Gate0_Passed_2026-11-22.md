# UPMS Owner Decision D-182: Product Acceptance, and Gate 0 Passed, 22 November 2026

22 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** After D-176 to D-181 (`UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md`), Claude asked the owner: "Do you give product acceptance and pass Gate 0?"

## 1. What the owner said

> "Yes, pass Gate 0"

## 2. Decision

| ID | Decision |
| --- | --- |
| **D-182** | **The product owner gives Gate 0's product acceptance, and Gate 0 is passed,** on 22 November 2026, for the package and evidence below, with every limit and open finding they carry. |

**The package accepted at Gate 0** is the accepted-current texts, at the hashes their ratification records bind:

| Text | Ratification record |
| --- | --- |
| The proposal v0.1, as a direction record only, and D-1 to D-100 | D-138 |
| D1 1.22 | `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` |
| D2 1.11 | `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` |
| Core 6.29, with the retrieval-and-scale annex 6.28 and the anonymous-review annex 6.7 | `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` |
| The Slice 1a-core D4 specification 0.51, its evidence specification 1.53 (bench plan 1.2 included) and the pilot profile 0.60 | `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` |
| The host-check files | `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` |

**The evidence counted for Gate 0**, each item at library level and with the limits of its record:

| Area | Evidence |
| --- | --- |
| Storage | P-1, under D-176 |
| KMS and per-unit keys | P-8, under D-175 and D-179 |
| Backup and restore with the recovery log, including an archive round trip | P-13 (D-174 and D-180), P-14 and P-15 |
| MCP principal, session and capture-path feasibility | P-4 and P-5 (D-177, D-178) |
| Purge-rewrite feasibility | P-9's proxy, for R18's bounded question only (D-179) |
| SC-P6-01's runtime evidence | Scheduled at Gate 1a-core (D-181) |
| The study design | Frozen in evidence 1.53 §6.5 and §6.6 |

The readiness assessment, revision 2 (`UPMS_Gate0_Readiness_Assessment_2026-11-22_Revision_2.md`, SHA-256 `4ad546a7111fc3482b85787f633169b944722a71ac130ce52585d71bb5c2567c`), maps each closure item to that evidence. Astra passed it as fit to put to the owner.

## 3. What this does not decide

- **No implementation is accepted.** Increments 1 to 7 are review results. Slice 1a-core's implementation is accepted only at Gate 1a-core, against core §16's Gate 1a-core closure and evidence 1.53.
- **No deployment is authorized,** and the pilot is not qualified.
- **No open finding is closed or risk-accepted.** These stay attached as limits:
  - F-I7-02 (no exit from `provider_held`);
  - F-P13S1-RUN-01 (P-13's download used 92% of its timeout);
  - F-I7-01;
  - F-P13F-RUN-01;
  - the language-tagging cost finding;
  - F-G0P1R-01;
  - F-D451-01;
  - the documentary debts F-D122-01, F625-01 and F629-01;
  - C-15-16's partial coverage;
  - the open items of D1 §15, D2 §14, core §18.1 and §18.2, and annex R18.
- **Evidence that D-177 to D-181 placed at Gate 1a-core stays owed there:**
  - I-1 (sessions);
  - I-4 (capture coverage);
  - P-9 on real segments, purge debt and the aggregate lifecycle workload;
  - I-6 and CM-1 to CM-8 (SC-P6-01's operational closure).
- **The evaluation freeze record** (evidence 1.53 §6.5, D-122) is still due before any qualifying measurement.
- **Reconciliation:** the next profile revision records D-176 to D-182 against profile 0.60 §6's P-9 and SC-P6-01 rows, with F-D451-01. No ratified text is edited by this record.

## 4. What this means

- **Gate 0 is passed.** The repository's status statements (`AGENTS.md`, `README.md` and `workplans/README.md`) are updated in the same change to say so.
- **Next:** Slice 1a-core toward Gate 1a-core. The evaluation freeze record comes before qualifying measurement.
- **Revisit:** if a ratified revision changes any text in the package above, Gate 0's acceptance of that text is reopened, as the owning domain's acceptance process provides.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-181.
