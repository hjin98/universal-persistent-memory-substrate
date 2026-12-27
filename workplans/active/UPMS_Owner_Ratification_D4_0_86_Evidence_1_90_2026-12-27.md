# UPMS owner ratification · D4 0.86 and evidence 1.90 (D-242)

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you want to ratify D4 0.86 and evidence 1.90 as the single text in force, replacing D4 0.85, evidence 1.89 and their amendments?" The owner answered **"Yes, ratify"** on 27 December 2026.

## 1. What is ratified

These two texts, at exactly these hashes. The files are in `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |

They are in force from today. Their status lines still say "PROPOSED" and "not ratified", because a ratified file is not edited. This record decides.

They replace, as the D4 and evidence text in force:

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (D-209) | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (D-209) | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| Amendments 1 to 23 and 25 to 28 (of 27, part A only), D-210 to D-241 | in their owner records, and in `UPMS_D4_0_86_Evidence_1_90_Build/records/inputs.txt` |

## 2. What stays with the amendments

The amendments also changed other documents. **Those changes stay in force, and their text still stands only in the amendments.** Section 7 of the change map lists each place: the core 6.34 (Amendments 12, 14, 16, 19, 21, 22, 23, 26, 27 part A and 28), its Amendment 1 (11, 15, 16 and 21), the annex 6.32 (15 and 21), the pilot profile 0.60 (15 and 23), the recovery-image proposal (8) and two readings in `src/upms/README.md` (25, part A).

The other owner records stay as they are, among them D-209's reading of D1 F-46.3 and the decision on full-size runs.

## 3. What the yes covers beyond merging

The change map, `UPMS_D4_0_86_Evidence_1_90_Change_Map_2026-12-27.md` (SHA-256 `6bec5511020fd6c5c8814740d28674d42bdac2a296fc3e63fa188681b9a9f960`), explains the texts and binds nothing. Its part "For the owner" has 31 numbered rows where the new texts do more than put a ratified sentence in its place. The owner's yes covers those words. The most important:

- **The start of the rule on outside copies** (rows 8 to 10). Amendment 22 said "when Amendment 22 takes effect". The text now says "when this installation begins applying the outside-copy answer requirement".
- **Removals before saves** (row 11). The owner had decided the rule, but no sentence existed. D4 §16 has one now.
- **Sentences from "Limits" and "Evidence" paragraphs** (rows 1 to 6, 21 to 23 and 30) that bind now stand in the texts.
- **References** (rows 7, 28 and 29) point to core 6.34 and D2 1.18.

## 4. What it does not do

- **It does not solve the three contradictions C1 to C3** that the ratified texts already had: W-11 on the accounting commit of a refusal; D4 §18 beside §13.2 on who must clear before a deletion is confirmed; and the base of W-58. Each needs its own decision.
- It accepts no code and no test, and closes no evidence row. Neither text was compared with the code.
- Each text that Amendment 15 approved still needs its own implementation and acceptance before use.
- It merges, pushes and tags nothing.

## 5. What the owner was told before deciding

Early on 27 December the owner got the change map and a message with the four review rounds, the four points of section 3, the three contradictions that remain, and the fact that neither text had been compared with the code. The message asked for a correction if the owner had meant the day of the decision for the outside-copy rule. The question was repeated twice in shorter form, the last time with Claude's recommendation to ratify; the answer followed that one. The owner corrected nothing.

No message said that some changes stay with the amendments (section 2); the change map has them in its section 7.

## 6. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Evidence_1_90_Sol_Review_2026-12-27.md` | `f07e7855eccd246d05d65329db757664ac18d08efb2d17d2f65bda407a10bc3b` | the first build | NO-PASS, ten findings |
| `UPMS_D4_0_86_Evidence_1_90_Sol_Review_2_2026-12-27.md` | `3aac74313c19b1691d3ed253bddbec811f541703b2acdde0f57d3efd711b4e5c` | the second build | NO-PASS, four findings |
| `UPMS_D4_0_86_Evidence_1_90_Sol_Review_3_2026-12-27.md` | `b1d671c7ee7fa9a6b2748bf02440c32afbc1848d2c5f57d33b9ecdafff8a1b08` | the third build | NO-PASS, five findings |
| `UPMS_D4_0_86_Evidence_1_90_Sol_Review_4_2026-12-27.md` | `27ffe09e7f4a3819c24da28b428ed40facdb7027e4be739d6a76b1b30e4f0c00` | the fourth build, both texts read whole | PASS with named words |

The ratified texts are the fifth build. They have the words that review 4 named; these and the status lines are the only changes since the fourth. Nobody outside read the fifth build again.

`UPMS_D4_0_86_Evidence_1_90_Build/apply.py --check` builds both texts and the map from the inputs and compares them with the files.

## 7. Independence

Claude compiled the texts. Codex (GPT-6.2 Sol), from another model family, reviewed four builds, and some of the final words are Codex's. This record states the owner's decision and accepts nothing on Claude's own authority.
