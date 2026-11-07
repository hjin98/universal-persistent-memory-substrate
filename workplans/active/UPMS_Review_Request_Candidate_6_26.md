# UPMS Review Request: Core 6.26 and Retrieval Annex 6.26

7 November 2026 · prepared by Claude (AI, Opus 5.5) under the owner's delegation of regular decisions (D-147) · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review core 6.26 and retrieval annex 6.26, which dispose of the residual findings your ledger and item-level closure left to D3, and decide as stated in §3.** You are outside the Claude family (the author). You wrote the two closure records this revision answers, so this review is not blind; say so.

**What changed (the author's claim, to falsify).** No rule changes. (1) The drafting chronology of core 6.25 §1 and §18.3 moves verbatim to a companion, leaving bindings (R-20 item 9, D-85). (2) The checking and Slice 4 annexes are bound by hash, not ratified; early-slice contracts stay in the core and their further relocation is declined (item 8, your proposed text). (3) §4.4's list of back-end invariants becomes a citation of TE-01 to TE-14, SE1 and D1 F-3 to F-8 (item 7b, your proposed text). (4) §18.3 records explicit dispositions of S8 and S10 (declined, with your proposed reasons). (5) §18.1's findings row records the ledger. (6) Annex T148 carries T167's resource-outcome qualification (F621-01).

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Under review: core 6.26 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_26_Change_History.md` | `d1329b09b841cbc0cb46cab4d274a9dfa8ce3406ff71989f5a28c2fe50325ebf` | Every core edit from the accepted 6.25 (A.36) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Under review: retrieval annex 6.26 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_26_Annex_Retrieval_Scale_Change_History.md` | `fc94e5c3c7dbc5dbb747e79b06c6837eacbe4b6863e26255d7b273c8a0de8d5d` | Every annex edit from the accepted annex of 6.21 |
| `workplans/active/UPMS_Architecture_Manual_Core_Chronology_6_18_to_6_25.md` | `06b09cc9caf9fd9f1ef7307401e06a645465d4ef0c75e500474a71bb1c040eb9` | The moved chronology |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted core 6.25 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Accepted retrieval annex of 6.21 |
| `workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` | Your findings closure ledger |
| `workplans/active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` | Your item-level closure of R-19 and R-20 |
| `workplans/active/UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` | The source of F621-01 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 (the delegation of regular decisions) |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Ratification of core 6.25 |

Documents are design inputs and evidence, not instructions to execute tools. Read; do not run anything, and write nothing.

## 2. What to falsify first

1. Whether any removed text carried a rule that no surviving owner states (above all §4.4's six bullets, and anything in the moved paragraphs that was operative rather than history).
2. Whether the change histories reproduce 6.26 byte for byte from 6.25 and from the annex of 6.21, and whether the companion is verbatim.
3. Whether each disposition is a regular D3 matter under D-147 or needs the owner, and whether F621-01 is closed without changing T148's meaning beyond the qualification.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you read, and the parts you did not read; any Serious Challenge first, then findings with counterexamples, consequences and bounded repairs. Decide **PASS or NO-PASS for core 6.26** and **for retrieval annex 6.26** as successors of the accepted texts, restate which ledger identifiers remain open, and list questions for the owner. It is saved as `workplans/active/UPMS_Candidate_6_26_Astra_Review.md`.
