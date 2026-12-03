# UPMS Review Request: the D-205 Package (D4 0.70, Evidence 1.72, Core and Annex 6.31, D2 1.15, Bench Plan 1.3), Independent

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please falsify six candidate texts, as one package.** The owner adopted a register of rulings as recommended (D-205, `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`, sha `4f2ac490079a77ff57b24aed112ad0194bb55f70e71813a8866a6e62fb92ffb6`; the register is `UPMS_Owner_Questions_25_2026-12-03.md`, sha `497f3789860e098109c3c1c45c00022d936d132ca4cd83187c372aae446ed6c4`). Claude wrote the register and these texts. D-205 gives direction; it ratifies nothing.

## 1. Subject (all under `workplans/active/`)

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` | `afdc8708e41370e589e904dde298bd64267a7bf354125bcb79fac2e404db058a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70_Change_History.md` | `c5ec3083d2bf36a3028bcf83293862fcac1da16ee8b5a9069f8211aeb0564851` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` | `b29fce26fe159bd2b08a03667581a6740da4466daf37627e383b16afa6844702` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72_Change_History.md` | `66ac8b81566bf4e4dcf6ffd5038f21bca0318f3c39f5ca7a4b377f870b9e950a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31.md` | `7b963209f14a223ef2dddeca8927bcd38b7c025eb09a4baf7832640e96635709` |
| `UPMS_Architecture_Manual_Candidate_6_31_Change_History.md` | `36e8259932029a59510ad7123621de6149a16b4172a711bed769b5909cc8ddcb` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31_Annex_Retrieval_Scale.md` | `479f2fdd1a9fa4a88c0aec70c9b71dec6993060b2c2550ecdf499b2485675aee` |
| `UPMS_Architecture_Manual_Candidate_6_31_Annex_Retrieval_Scale_Change_History.md` | `d7bd01ef622b66a87dfba12408c5154f5f17d8aab2b56a3f071701dfa29d96e9` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md` | `5189073cc8138da091c823480f3a34cafac00790ba8f18ea39343be5b85ef70f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` | `6295d75a0c346a7653c38c88983702a38ddc108875ef59ad90087c43075e372b` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3_Change_History.md` | `01e94ff87bba9dc729445e8a9092cd4e390348ea8bc930a02ddc697d45d43070` |

The predecessors are the accepted-current texts `AGENTS.md` lists. Each change map replays byte for byte and lists every edit, and the D4 map places each register row. Review the edits and what they touch, not the whole texts.

## 2. What deserves the hardest attack

1. **Large operation entries written in parts** (D4 §14.2, A1). Look for a crash, a restore cut, a torn tail, a replica that lags, or an interleaved operation under which a deletion applies in part, is lost after acknowledgement, or blocks the log. Check it against §14.2's resolution, decision-closed prefixes (§14.5) and start-up.
2. **Removing a purged unit's wrapped key** (D4 §15, A2, R-45). **The owner adopted a separate key store outside the backups; the author wrote something simpler.** Is it equivalent in effect? Is anything able to need the key after `purged_live`: a failed or repeated purge, the archive pin, result records, a redaction's replacement, segment or index keys, restore? Does it contradict annex R11, or claim an erasure falsely? Is the rule for physical backups realizable?
3. **The delta's one definition** (D4 §§2, 9.3, annex R6, D2 §2, B1), with merges, gaps and several versions.
4. **Search order, absence and tags** (A5, A6, A8). Does any rule let a hidden record change what a reader sees (core §7.4, annex R5, D1 F-46)?
5. **Payload repair** (§8.2, A4): can it put back deleted, redacted or foreign content, or weaken containment?
6. **Language-tag correction** (§12.3, A11), replay included: does §14.1 carry enough state for it?
7. **§9.7's clarified chunker rules**, which no register row asked for. The author chose CommonMark 0.31.2 and the rest after an independent reference chunker's comparison. Are they complete, deterministic and compatible with version 1?
8. **Evidence:** does each new or restated case discriminate its mutant? Is each restated expectation derived from D4, and not from what the code does? Check Appendix B's counts.
9. **Anything the register promised that the texts do not deliver,** or deliver differently.

## 3. Please decide

- **PASS or NO-PASS**, separately for: (a) D4 0.70 with evidence 1.72 and bench plan 1.3; (b) core and annex 6.31; (c) D2 1.15. PASS means fit for the owner's ratification.
- Findings with severity, location, a concrete failing trajectory, and a bounded repair. Any SERIOUS CHALLENGE goes first.
- Which recorded tensions you searched for and where, per the standing questions.

**Limits.** Read-only. Run no database suite. Three implementation runs (11e, 16c-1, 16c-2) are in progress in `.dev/wt*`; do not judge code here.
