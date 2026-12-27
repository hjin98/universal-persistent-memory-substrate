# UPMS owner ratification · core 6.35, annex 6.33 and pilot profile 0.61 (D-243)

27 December 2026 · SSDP 7.2.1 · D3, and the pilot profile · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Ratify the three texts and all eight points of Amendment 1, with 6(a)?" The owner answered **"Yes, as recommended"** on 27 December 2026. This record is about the three texts. D-244 records Amendment 1 (`UPMS_Owner_Ratification_D4_0_86_Amendment_1_2026-12-27.md`).

## 1. What is ratified

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |

They are in force from today, **read with points 6(a), 7 and 8 of D-244**, which the owner decided in the same answer and which change some of their sentences. Their status lines still say "PROPOSED", because a ratified file is not edited. This record decides.

They replace:

| Replaced | Ratified by |
| --- | --- |
| Core 6.34 with its Amendment 1 | D-208 and D-223 |
| Retrieval-and-scale annex 6.32 | D-206 |
| Pilot profile 0.60 | the record of 20 November 2026 |
| The changes that Amendments 11, 12, 14 to 16, 19, 21 to 23 and 26 to 28 of D4 0.85 made to these texts (section 7 of the change map of D4 0.86) | D-224 to D-241 |

Changes that amendments of D4 0.85 made to other documents stay with those amendments: the recovery-image proposal (Amendment 8) and two readings in `src/upms/README.md` (Amendment 25). The Gate B capacity amendment of profile 0.60 (round 6, 20 December 2026) is not part of the consolidation. It keeps its own owner record and is now read with profile 0.61.

## 2. What the texts keep

- **The conditions of use stay.** Core §1 lists the rules that are ratified and still wait for their texts, their code or their evidence. This ratification brings none of them into use.
- **The profile keeps its bindings.** Only the key cache (D-227) and the recovery row (D-234) differ from 0.60, and the recovery row also by point 7d of D-244.
- The change map, `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` (SHA-256 `1aef8f517d8bb76e14cd1bbd78b63aea341f37353e8f8f9414cdb8a304f5d5cd`), explains the texts and binds nothing. Its part "Where more was done than to place a ratified text" lists the words that are Claude's or Codex's. The owner's yes covers them as they stand in the three texts.
- The sentences that did not fit together (its section 5) stay as they are where D-244 does not change them. Two gaps that Claude found later also remain: core §§15 and 16 name T174 to T180 and T02 R in no gate, and the annex gives the range T141 to T162 although it runs to T168.

## 3. What it does not do

- It accepts no code and no test, and closes no evidence row.
- It changes nothing in D1, D2, D4 or the evidence specification.
- It merges, pushes and tags nothing.

## 4. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_1_2026-12-27.md` | `8e2b5a3cd5e4b316b528f465580090d253b922494691aa1066165f9b4a0355cc` | round 1 | NO-PASS |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_2_2026-12-27.md` | `fc5f428b75e9efdd427fa59d8b70966abaa47f79a92f099690f7a100e4db6d2a` | round 2 | NO-PASS |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_3_2026-12-27.md` | `2b2a79b6a4338b55c70df1f1f254ec305c7960776c3649dd5af67ceda2952121` | round 3 | NO-PASS |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_4_2026-12-27.md` | `a4ef48ed49f79984563da0356eeefdf85829d7d6a15d9e0da8971bdccca7de7f` | round 4 | PASS with named words |

The ratified texts are round 5. They have the words that review 4 named. Nobody outside read round 5 again. `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Build/apply.py` builds the three texts and the map from their inputs; with `--check` it compares them with the files.

## 5. Independence

Claude compiled the texts. Codex (GPT-6.2 Sol), from another model family, reviewed four rounds, and some of the words are Codex's. This record states the owner's decision and accepts nothing on Claude's own authority.
