# UPMS owner ratification · Amendment 1 of D4 0.86 and evidence 1.90 (D-244)

27 December 2026 · SSDP 7.2.1 · D3, D4, evidence and the pilot profile · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Ratify the three texts and all eight points of Amendment 1, with 6(a)?" The owner answered **"Yes, as recommended"** on 27 December 2026. The three texts are recorded in D-243 (`UPMS_Owner_Ratification_Core_6_35_Annex_6_33_Profile_0_61_2026-12-27.md`). They were decided first, as the amendment asks for a joint vote.

## 1. What is ratified

`UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md`, SHA-256 `6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`: the words marked "New" in all eight points, with **choice (a) in point 6**. The page that was put to the owner has SHA-256 `6528b23786185cb58feb90444214f732013266ed074233aa5183cc67d2c2a991`; its text stands in section 4.

| Point | Effect | Text changed by reading |
| --- | --- | --- |
| 1 | A change without its request number is refused before any effect. The short accounting entry of the refusal may remain | Evidence W-11 |
| 2 | A removal is confirmed after sends and holders have both cleared, as D4 §13.2 says | D4 §18 |
| 3 | W-58 runs on the build under review | Evidence W-58 |
| 4 | W-64 tests the two-sentence warning | Evidence W-64 |
| 5 | W-56 runs with the adopted search rules | Evidence W-56 |
| 6(a) | After a restore that cannot prove its log is complete, affected coverage and history answers say that deletions, restrictive controls and objections may be missing | Core 6.35 §12.4; D4 §14.4 step 4; evidence C-14.4-17, BK-3 and T13 |
| 7 | Old sentences on deletion status, backups, protection and replies follow the newer decisions | Core 6.35 §§10.4.2, 12.4, 12.7, 13, 14.2, invariant D2, T13; profile 0.61 §2, Recovery; evidence T13, D2-status, C-12.6-22 |
| 8 | D-227 supplied all companion texts of question 4 (the 60 seconds as a check before use) | Core 6.35 §1. It settles the sentence of D-236 for question 4 only |

The files themselves are not edited. Contradictions C1 to C3, which D-242 left open, are settled by points 1 to 3.

## 2. What it does not do

- **Point 6(a) needs a change of the program and new tests.** Until they are accepted, the program still gives the general gap line in those answers.
- Point 8 does not bring question 4 into use. Its checks, its code and its acceptance are still due; until then the old 60-second limit applies.
- It accepts no code and no test, and closes no evidence row.
- It merges, pushes and tags nothing.

## 3. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md` | `bf44cb5c71e15bcd2cb38fd520c3097974dba353d2f90cc41082d9dc1ea33687` | draft 1 | NO-PASS |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_2_2026-12-27.md` | `fcce35f919185b6ca25e75d3f735d4e43a329d8fbd8ec43109d8b87e5a8b8723` | draft 2 | NO-PASS as a whole |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_3_2026-12-27.md` | `08be94cacd85cb3de274564c4175956dd90d49f5a819414a041713723af00eac` | draft 3 | NO-PASS as a whole; points 1 to 5 PASS |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_4_2026-12-27.md` | `e7575ce10fc9c323a3591f7f5d5bbc17003e9142ebd78b954f0c85a638ef2439` | draft 4 | NO-PASS as a whole |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_5_2026-12-27.md` | `0e8cfc39d07db91184161e79bd9cdb901f95324ec20c9730fc708ed52d8e51f2` | draft 5 | PASS with named words |

Draft 6 has the words that review 5 named. Nobody outside read it again.

## 4. The owner's page

> **Decisions on Amendment 1 of D4 0.86 and evidence 1.90**
>
> 27 December 2026 · Proposed. Please decide each point separately.
>
> 1. **Request number.** Refuse a change that needs a request number when the number is missing. The change has no effect. Some replies still require a short record of the reply's size.
> 2. **Removal confirmation.** The error table should name the checks required by the removal rule in use. Under §13.2 those checks prove that affected sends have cleared and that affected components holding keys or opened material have cleared. The holder check includes components other than index workers.
> 3. **Search after a correction to Chinese.** Run the test on the build being reviewed under the current rules. Keep its search and fault checks.
> 4. **Hidden-checkpoint warning.** Test the current two-sentence warning and keep the checks for when only one sentence belongs or no notice fits.
> 5. **Chinese-fragment test.** Run under the search rules you adopted in vote 2. Keep the checks that distinguish an incomplete search from true absence.
> 6. **Answers after a restore that cannot prove its log is complete.** The core says that affected coverage and history answers name deletions, restrictive controls and objections among the records that may be missing. The specification gives that warning in the restore line and uses a general gap line in those answers. (a) Adopt the core's warning for both affected surfaces. This needs a code change and new checks. Recommended. (b) Keep the specification's division. The gap lines in affected coverage and history would lose the three examples promised by the core. A vote for this direction asks for exact words to review before deciding whether to ratify them.
> 7. **Deletion status, backup protection and replies.** A yes updates the evidence rules for deletion status now. Those checks still have to run. If you also adopt the named core and pilot profile with these edits, their summaries will use the current rules for finishing a deletion, reporting backup protection, retiring old archives and sending replies.
> 8. **The 60-second check.** D-227 ratified the annex, worker, specification and test texts. D-236 still says the texts are due. Please confirm that D-227 supplied them all. The old limit applies until the required checks pass and each of the approved texts has been implemented and accepted. Both clearance checks and the deadline after removal still apply. The separate decision on what a removal stops keeps its own conditions.
>
> If you decide both proposals together, decide the consolidation first. You can decide points 1–6 and 8 without adopting it. A later consolidation must include any earlier decision on 6(a) or 8.
>
> Please answer each point separately against the listed draft and file hashes. A yes adopts that point's words under its stated conditions. For point 6 choose (a) to adopt the warning words and their checks together, or (b) to request another draft. A yes to point 8 settles which companion texts are due. Code acceptance and evidence closure remain separate decisions.

## 5. Independence

Claude wrote the drafts; most of the new words are Codex's (GPT-6.2 Sol, another model family), from its reviews. Codex cannot review its own words independently. This record states the owner's decision and accepts nothing on Claude's own authority.
