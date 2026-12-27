# Outside review of core 6.35, annex 6.33 and pilot profile 0.61 · Round 3

27 December 2026 · SSDP 7.2.1 · Codex reviewing Claude’s consolidation. This review tests the assembled rules against D1 1.22, D2 1.18, core 6.34 and its Amendment 1, annex 6.32, profile 0.60 and their ratified overlays, and D4 0.86 and evidence 1.90 (D-242). It supplies outside review of Claude’s work and a placement and consequence check of reused Codex wording. That wording still needs independent falsification.

| Question | Verdict |
| --- | --- |
| 1. Prior findings and placement | **NO-PASS**. F-C635-09 to -11 need F-C635-14 to -16 below. F-C635-12 and the remainder of -06 pass. F-C635-13 passes with the named map words in F-C635-17. |
| 2. Before and after the conditions | **NO-PASS**. The removal scope, clearance join and qualification timing still allow conflicting readings. |
| 3. Owner authority and preserved duties | **NO-PASS**. The joins can reinstate an old prohibition under A21 or defer a required witness. The existing recovery conflict stays visible for a separate owner decision. |
| 4. “For the owner” | **PASS with named words** in F-C635-17, for a revised package identified by its revised hashes. |
| Whole | **NO-PASS** |

## F-C635-14 · SERIOUS CHALLENGE to D3 · The removal exception must qualify the ban

Before A21 takes effect, a send paused after its last check and before writing must still obey the predecessor release rule. After A21 takes effect, a live Slice 1a-core redaction can allow that send to finish under an already admitted right, within its bounds, even when the first byte comes after the barrier. The first sentences of §12.4 and invariant D1 still prohibit every later affected release. A following instruction to apply §9.4 leaves the literal ban standing. D-232 distinguishes **new** releases and derivations from the two limited exceptions. It also leaves quarantines under their predecessor rule.

- **§9.4, scope above “What a removal stops”** — Replace both introductory sentences with “After Amendment 21 takes effect under §1, the next two paragraphs and the admitted-send rule apply only to live deletions, redactions and corrections in Slice 1a-core.” Start a new paragraph at “Before Amendment 21 takes effect” and replace that opening through “a release” with “At every other barrier, including those removals before Amendment 21 takes effect, a release”. The opening rules on epochs, ancestry and containment apply to all barriers.
- **§12.4, `serving_blocked`** — Replace the description cell with “Acknowledged separately (barrier, §9.4). For a live Slice 1a-core deletion, redaction or correction after Amendment 21 takes effect (§1), the barrier rejects new affected releases and derivations subject to §9.4’s admitted-send and discarded-private-act rules. In every other case no later release or new UPMS derivation can use the target.”
- **§15, invariant D1** — Replace the invariant statement with “For a live Slice 1a-core deletion, redaction or correction after Amendment 21 takes effect (§1), barriers reject new affected releases and derivations subject to §9.4’s admitted-send and discarded-private-act rules. Every other barrier rejects every later affected release and UPMS derivation, including after a restore that proves its log position. No pre-restore send right or private check can be resumed under the exceptions. After an unproven restore, the interval is disclosed and the instance stays contained until the restore review (§12.7).”

Core §1’s A21 predecessor reference and Limits requirement now fit. Annex R5 applies the discarded-output exclusion only under A21 and retains ordinary eligibility before it and after it. The annex header now puts the 6.21 review in its historical setting.

## F-C635-15 · Activation of service rules and execution of their witnesses

“After … takes effect” in T02 R and T04 can require code and evidence acceptance before the very runs needed to support acceptance. D-232 requires W-90 at qualification. D-236 requires two proved Q2 restores. The current T04 mentions only an old backup outside the Q1 branch. Its §12.4 pointer gives the recovery rules but does not select both cuts. D-238 keeps the Q2 witness and adds cuts for the waiting replacement. The old atomic publish rule and the new first commit are correctly distinguished. The last §12.5 sentence is within the paragraph introduced as Q1’s save rule, so it looks Q1-gated even though A21’s admission and clearance govern an atomic redaction as soon as A21 is in use.

- **§12.5** — Move its final sentence before “Before question 1 takes effect under §1.” Use “For a Slice 1a-core redaction, apply the admission and clearance rules in force under §9.4.” The paragraph then gives the atomic and split-commit cases.
- **§14.2, serving-block acknowledgement** — Use “Target ≤ 2 s. After question 1 takes effect (§1), measure to acknowledgement from receipt of the confirmed request or from when a scheduled removal is due, including the wait for its turn, and report a miss. No success while the fence is unfinished.” D-223 and D-238 name the end as well as the start. The time to open is reported separately under D4 §13.2.
- **T02 R** — Replace the first sentence with “To qualify Amendment 21 (§1), run W-90 with the new removal rule under test, without the clock test.”
- **T04** — Use “Redact a middle span and crash between staging and commit. Purge the original. For question 2 run both proved restores in evidence T04: one with the verified, still-eligible replacement and one with an older cut whose applied log proves the redaction but whose selected recovery state lacks the replacement. Require byte-identical retained spans in the first and the protected not-recovered outcome in the second. Removed spans and old UPMS-derived representations never return. When qualifying or checking question 1 (§1), also crash between the first commit and opening, restore a backup made while the replacement waits to open, and require the behavior in §12.5. T176 covers unproven restores.”

## F-C635-16 · The question 4 clearance branches must be exclusive

With neither change active, the predecessor rules apply. With A21 alone, §9.4 requires holder and send clearance and the old key-cache lifetime continues. With Q4 alone, §14.2 requires worker and send clearance. With both active, the paragraph first requires worker proof for every barrier and then adds holder proof and another send proof for a Slice 1a-core removal. A21 makes the holder wording a substitution, with workers included.

In **§14.2, “What the check covers”**, replace the two clearance sentences with “For a live Slice 1a-core deletion, redaction or correction after Amendment 21 takes effect, prove holder clearance, workers included, and send clearance separately under §9.4 and D4 §13.2. For every other barrier under question 4, prove worker clearance and send clearance separately before confirming.” Keep the next sentence on a stop request. T180, R11 and profile §3.6 carry the Q4 condition correctly. Q3’s old and future recovery rules still fit. D-227 and D-236’s Q4 text discrepancy remains for the owner, independently of A21.

## F-C635-17 · Map and owner vote

K1–K11 still record the inherited tensions. K4 points to 7b1–7b7, and the map correctly retains the stopped-instance U4 duty under D-236. The archive-only profile clause now names the D-234 reading. Route the old “With neither” gloss in K6 to the proposed profile repair in the companion review. Once that repair is in the amendment, use “Asked separately, point 7d for the core and its companion profile edit.” Keep the consolidation faithful to the inherited wording pending that decision.

- **For the owner, opening** — “These three files put your decisions in one place. The outside review found further corrections to when the removal rules and their checks apply. Please decide on the revised files at their listed hashes once those corrections are in. Each waiting rule still has its own conditions for use.”
- **60-second bullet** — “You ratified the companion texts in D-227. D-236 still says they are due. Please settle that question separately. The old 60-second limit applies until the required checks pass and each approved text has been implemented and accepted. Barrier invalidation follows the removal rule then in force.”
- **Cleaned note bullet** — “You ratified the texts for saving a long cleaned note before it opens. After the original is blocked and while the replacement waits, neither text is readable. This rule still needs code and evidence acceptance.”
- **Order and question** — “For a joint vote, decide the consolidation first and the amendment points separately. Carry any earlier decisions on the restore wording or the 60-second texts into the voted revision. Do you ratify the three revised files at the hashes in §1 as the successors to core 6.34 with its Amendment 1, annex 6.32 and profile 0.60 for the changes listed here? The listed activation conditions and historical bindings continue to govern.”
- **Map corrections without a duty change** — In the A19 input filename use `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md`. In §10 replace the “No case was found” claim and its four bullets with “The round 3 outside review found overlaps in the removal and clearance clauses and a timing ambiguity in two witnesses.” In the Status line replace “Round 3, this text, has not been reviewed” with “See the separate round 3 outside review.”

**Realized results and null envelope.** No realized product or scientific result was produced, run or evaluated. The review compared local text and hashes, verified all four diffs against both endpoints, and traced the affected conditions, notices and witness cuts on paper. Code, test bodies, provider and host behavior, probe data and implementation acceptance were outside the envelope. Materiality was a change in duty, activation, witness oracle or ratification scope.

**Variants.** Two supplied consolidation rounds and their accepted predecessors. Paper cases covered each gate on and off, the four A21/Q4 combinations, before-first-byte and quarantine, atomic and waiting redactions, and proved and unproven recovery. No executable, data, model or parameter variant was run or selected. No delegation.

**D1/D2 tensions.** Searched the local D1 1.22 F-39, F-44–46 and §11, D-209, D2 1.18 §§3.3 and 10.8, D-206/D-208, W22/W26, A13 review 5 and the A16 disposition by authority, finding ID and predecessor. W22 records Sol’s F-A4-14/-21 on hidden coverage, with D-214’s text disposition, and Claude/Sol’s SC-16C8C-01/F-080-01 on waiting spans, with D-209’s F-46.3 reading. A13 review 5 records Sol’s F-B21-02 and Claude’s F-P34R-1 on F-46 false absence, with D-224’s text disposition and separate code closure. D-228 answers Sol’s F-B28-01/-02 in text, with W-75–W-77 still due for code closure. W26 records Claude’s F-W26-01 on D1 §11 markers (unreviewed there) and F-W26-03 on the limits of restore wording as objection coverage. It records Codex’s SC-G0-01 on the predecessor §11 as answered by D-123 for three surfaces. W22 records Claude’s F-D122-01 (repeated by Astra, open editorial debt against F-39), Claude’s single-span mixed-script limit (D-205/D-216, measurement due under D2 §10), and Astra’s SC-D205-R3-01 (D-207/D-208 answer with study prerequisites retained) and F-D207-R3-01 (D2 §10.8, low and open). No additional tension found in this search. Hosted issues, discussion threads and semantic history outside this copy were not reached.

## Input SHA-256

Bare filenames are relative to `workplans/active`. Hashes cover whole files.

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `65c74018dc11ccc56668d0b38bf4814f4516100b119af35dca22b9b4c289ff0d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `9e35e4c41cc0eccc276ab0ec0358773356bc78b2a40c46dfc930f1dae3c1c3a0` |

<details>
<summary>Prior reviews, authority, comparison inputs and SSDP references</summary>

| File | SHA-256 |
| --- | --- |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_2_2026-12-27.md` | `fc5f428b75e9efdd427fa59d8b70966abaa47f79a92f099690f7a100e4db6d2a` |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_3_2026-12-27.md` | `08be94cacd85cb3de274564c4175956dd90d49f5a819414a041713723af00eac` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_D4_0_86_Evidence_1_90_Change_Map_2026-12-27.md` | `6bec5511020fd6c5c8814740d28674d42bdac2a296fc3e63fa188681b9a9f960` |
| `UPMS_Owner_Ratification_D4_0_86_Evidence_1_90_2026-12-27.md` | `95cb299cfffc495ee15e44b6ecddb11c1305476f54ec921fa01bc1a5edb8244f` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` | `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md` | `69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md` | `f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` |
| `UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` |
| `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |
| `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` | `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b` |
| `UPMS_Increment_16c_Beyond_Deliverable_Checklist_W26_2026-12-24.md` | `f106a1d7ec6963127a359b8e65231ddaf3d0686b8cac7107dc4a7c3accfbae9e` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_5_2026-12-25.md` | `9bd556b0e57099cbaa09af4f085faf5e0abaa80e6b65ec329b3b3bb5a55e07c9` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_11_2026-12-25.md` | `25cf53692cff9656ddc52ff50df2164b38fcee5c5235eb0d9ec7541372b842a7` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md` | `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519` |
| `UPMS_D4_0_85_Amendment_18_Draft_1_2026-12-26.md` | `0ee6e677968a3e0e91cd4a529a9605a2da381cae5e938e41e3c5909cf00b946a` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_18_2026-12-26.md` | `22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6` |
| `UPMS_D4_0_86_Amendment_1_Draft_4_2026-12-27.md` | `cf24830a676bf3b4709eace5af82ac49d26b884f1a0545aee87679311dca9066` |
| `scratch/UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.diff` | `5a2a394b27f5d3175cdf0dbbcf072e81fefa95acd8d8759f9bb8af5bc33ebafd` |
| `scratch/UPMS_Architecture_Manual_Review_Candidate_6_35.diff` | `4e5c363083ca770f64880b0368b29f293cbb730395934ffcf4d2d93895196a5b` |
| `scratch/UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.diff` | `af801403b1b888b24d4cb12f62b0c7507fd5c79b6dd9f989ce8356920882b54e` |
| `scratch/UPMS_Pilot_Profile_Binding_Candidate_0_61.diff` | `a6bc52abb72c858508b43b513a8e71508f00ca8d394a7049bedb8872781ae58e` |
| `scratch/round2/UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `6cfc2ed87b2ec9fc8707be6a9500fb6be0acf4eecbc5ee9019c365c649106cf9` |
| `scratch/round2/UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `42d1ab969b21819ca7430add59d73875e2bf5d7d9330db11ca90aecfe443c116` |
| `scratch/round2/UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `551be6b11e7af71e109d2db86ec4f143745580343152b9c2eb07feee18122cd3` |
| `scratch/round2/UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `eb50fd571ae0b7f7b3ccd6a8d7c1c6058ea01f6c76a7e8279b5567d81d69bcdf` |
| `software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `software-design/references/workflow-and-workplans.md` | `7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1` |
| `software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |

</details>
