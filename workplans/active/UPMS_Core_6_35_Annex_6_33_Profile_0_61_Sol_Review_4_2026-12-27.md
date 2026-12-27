# Outside review of core 6.35, annex 6.33 and pilot profile 0.61 · Round 4

27 December 2026 · SSDP 7.2.1 · Codex reviewing Claude’s consolidation. Baseline: D1 1.22, D2 1.18, core 6.34 with D-223 and the ratified overlays, annex 6.32, profile 0.60, and D4 0.86 and evidence 1.90 under D-242. This is independent review of Claude’s assembly and a consequence check of reused Codex wording. Reused wording needs separate independent falsification.

| Question | Verdict |
| --- | --- |
| 1. F-C635-14 to -17 and the two departures | **PASS with named words.** -14 and -16 pass. -15’s two proved cuts and admission placement pass, with F-C635-18 and -19 for timing and witness scope. Both departures are right. -17’s K6 and K4 dispositions pass, with the remaining owner wording in F-C635-21. |
| 2. §14 tables and repairs found by the builder | **PASS with named words** in F-C635-18 to -20. All four repairs belong. The tables still omit sentences and misclassify cases. |
| 3. Authority and preserved duties | **PASS with named words** in F-C635-18 and -19. Existing disagreements remain visible under §5. No change to D1 or D2 found. |
| 4. “For the owner” | **PASS with named words** in F-C635-21. |
| Whole | **PASS with named words** in F-C635-18 to -21, on the revised files at their new hashes. Annex 6.33 and profile 0.61 pass as consolidation texts at the hashes below. |

**Standing Serious Challenge to D3.** K10 preserves the conflict between the two restore warnings for the same affected replies. The consolidation vote may carry the conflict forward explicitly. Point 6 of the separate amendment gives the owner the two choices. K1 likewise preserves the D-227/D-236 discrepancy and the separate qualification gates.

## F-C635-18 · The acknowledgement timer before question 1

**Duty and test pass.** §14.2 gives the start only under question 1. Map table 2 row 9 says “2 s; no start named” before that. D-221 had already bound request-based timing and reporting in D4 §13.2 and I-5. D-238 changes the timing detail and the long-redaction cases. D-242 carries the D4 timing and reporting. A run with 0.4 s in the queue and 1.8 s thereafter can appear to meet the target if it times only the latter.

- **Core §14.2, serving-block acknowledgement** — “Target ≤ 2 s. Apply the timing, reporting and case selection in force under D4 §13.2 and evidence I-5. Under question 1 (§1), measure to acknowledgement from receipt of the confirmed request or from when a scheduled removal is due, including the wait for its turn, and report a miss. No success while the fence is unfinished.”
- **Map table 2 row 9, off cell** — “2 s and the request-based timing and reporting in force under D4 §13.2 and I-5.” **Remark** — “Keep the post-commit fence deadline and the separate opening time distinct from the acknowledgement target.”

## F-C635-19 · Independent and combined witnesses

**Test pass.** “Without the clock test” belongs to T02 R’s removal-only run. W-90 also calls for independent time and removal cuts followed by combined cuts, including U2/R1 and U7/R5. Rows 42 and 44 make the in-use flags the test configuration and give T180 no restore case. A run with both rules qualified only in isolation can miss an expired act that the removal rule would otherwise allow. A Q4-only run cannot borrow A21’s permission. A pre-restore check remains unusable in both restore cases.

- **T02 R, first sentence** — “To qualify Amendment 21 (§1), run the removal-only cuts of W-90 with the new removal rule under test and the applicable clock checks satisfied. Run W-90’s separate clock and combined cuts as specified there, including U2 with R1 and U7 with R5.”
- **T180, first two sentences** — “Question 4 witness (§1). Run the clock cuts with the applicable removal rule. In the combined W-90 cuts put Amendment 21 under test and apply both rules to the same act. Restart and restore keep their own authority checks.” Keep the remaining cuts and controls.
- **Map table 1 rows 42 and 44** — Replace the four cells of each row with “Witness configuration below”. In row 42 use “Use N in removal-only qualification, then exercise the separate and combined cuts required by W-90. Neither restore resumes a prior right or check.” In row 44 use “Test K with the applicable removal rule. In the combined W-90 cuts test K with N at a live removal. The restore cuts check invalidation of earlier authority and preserve the applicable replay or containment rule.” This distinguishes the test configuration from all four service configurations.

## F-C635-20 · Missing sentences and wrong cases in the inventory

**Test pass if used as a checklist.** The omissions below leave the operational text intact. They let a walkthrough credit an acknowledgement while the required off-site log copy is absent, or omit the prior-release record entirely. Replace the claim “No cell has two rules or a wrong one after these repairs” with “The table distinguishes live acknowledgement, replay or containment, and the configuration under test. A cell may list multiple duties that apply together.”

- **Add §12.4, “Off-site outage”** — “While the online replica is enabled, acknowledgement of a log-writing commit waits for the off-site entry.” Cells in all four columns: “i S · ii S where log-writing · iii – · iv –”. Remark: “Complements row 24. Neither fence supplies log durability.”
- **Add §8.2, release records, and §15 AC2** — “Commit the release record before crossing the boundary. Apply the recipient permission check and the direct-read fence.” Cells: “all S” in all four columns. Remark: “Independent of removal admission. The record commit alone does not admit an affected send.” §8.4’s input-manifest-before-submission and §8.5’s processor-eligibility sentence also belong in the inventory as “all S”.
- **Row 22** — Replace the four cells, in order, with “i O · ii O · iii – · iv –”, “i N · ii O · iii – · iv –”, “i O · ii O · iii – · iv –”, and “i N · ii O · iii – · iv –”. Remark: “This row is the live acknowledgement and release rule. Rows 25, 27, 28 and 38 cover replay and containment.” “All O” conflates replay with live send clearance and overstates what an unproven log can establish.
- **Row 37, remark** — “Under question 4 the worker and send proofs are separate. O and W refer to the same send fence. For live Slice 1a-core removals under Amendment 21, row 36 substitutes the holder proof, including workers, and retains that send fence. Apply the predecessor worker rule where it governs.” In **row 40** move “i O” to “ii O” in all four columns. AD1 is Slice 4 and “i” is expressly Slice 1a-core.

## F-C635-21 · What the owner is being asked to ratify

**Effect of the vote.** “Already being sent” obscures permission to write the first byte after a live removal. “May finish” leaves out the possible late start. The waiting-note bullet must also allow for the earlier admitted send. Keep the profile’s historical bindings and the questions on unresolved summaries visible.

- **What a removal stops** — “For a live deletion, correction or redaction in Slice 1a-core, a part of the service may start or finish one step it had already checked, using only what it already held. It must discard the result. It cannot start after learning of the removal. A send already admitted may finish within its limits, even if it had written no bytes. Confirmation still waits for the affected holders and sends to clear. The rule needs its own implementation and acceptance. Until then the earlier removal rules apply.”
- **A cleaned note that is saved and waits to open** — “You ratified the texts for saving a long cleaned note before it opens. Once the original is blocked, new reads of it are refused. The saved replacement cannot be read until it opens. The separate rule for a send admitted before removal still applies. The waiting rule needs code and evidence acceptance.”
- **Order and question, add after the order** — “A prior yes to point 6(a) or 8 must be carried into the files you vote on. Choice 6(b) only asks for another draft. Vote on the revised files at their listed hashes. The change map explains the changes. This vote accepts the three texts and leaves code, tests and evidence closure for their own decisions.”

**Realized results and null envelope.** No realized product or scientific result produced, run or evaluated. Examined the supplied text diffs and both endpoints, changed passages, §14’s sentence inventory, the governing clauses and witness oracles, and the companion anchors. Source, executable tests, host and provider, realized probe data and implementation or evidence acceptance were outside the envelope. Materiality was a changed duty, witness pass condition or vote.

**Variants.** Rounds 3 and 4, accepted predecessors, four A21/Q4 service combinations, removal-only and combined witness cuts, live and replayed barriers, proved and unproven restore, and Q1 off/on with Q2 in force. No experimental variants, data selection or delegation.

**Recorded D1/D2 tensions.** Searched local D1 1.22 F-39, F-44–46 and §11, D-209, D2 1.18 §§3.3 and 10.8, D-206/D-208, W22, W26 and the A13/A16 review records by revision, predecessor, clause and finding ID. W22 records Sol’s F-A4-14/-21 on hidden coverage (D-214 text), Claude/Sol’s SC-16C8C-01/F-080-01 on waiting spans (D-209’s F-46.3 reading), Claude/Astra’s open F-D122-01 on F-39, Claude’s single-span mixed-script limitation (D-205/D-216, D2 §10 measurement due), and Astra’s SC-D205-R3-01 (D-207/D-208, study prerequisites retained) and open F-D207-R3-01 (§10.8). A13 records Sol’s F-B21-02 and Claude’s F-P34R-1 on false absence (D-224 text, code separate). D-228 addresses Sol’s F-B28-01/-02 in text, with W-75–W-77 due for code closure. W26 records Claude’s F-W26-01 on markers and F-W26-03 on warning versus objection coverage, and Codex’s predecessor SC-G0-01 on §11 (D-123 for three surfaces). No additional D1/D2 tension found in the renewed search. Hosted issues, discussions and semantic history outside the copy were not reached.

## Closing list

- T04’s retained-spans sentence is conditional on recovery of the selected replacement. The two proved cuts supply its positive and negative outcomes. Keeping it preserves D-223 and D-236.
- Invariant D1 is right to spell out every proved replay. Neither a replayed deletion nor a replayed quarantine inherits a live send or a private check.
- §1’s added clearance location and qualification sentence, §9.4’s separate guarantee paragraph and §12.3’s pointer are faithful joins. T180’s added words allow pre-use qualification, with the combined cuts made explicit above.
- K4 and K6 point to draft 5. The A19 filename in the map is already correct. In the map status replace “Round 4, this text, has not been reviewed” with “See the separate round 4 outside review.”
- §16’s scenario inventory still has the omissions recorded in map §10(h). The named §1, D4 and evidence obligations govern those witnesses. The scenario inventory is an open documentation follow-up.
- K10, K11 and other recorded inherited tensions stay visible for their designated decisions. T04, W-42 and the stopped-instance U4 witness retain their separate evidence obligations.

## Input SHA-256

Bare filenames are in `workplans/active`. Hashes cover the complete files.

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `60ee46c6f035643fb413b00c6b90063b5aaa1cd2f7cfd6a8bf02ba3bbff40e9c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `a1447e92fe60276f8b708f09a663c2bf43fc2d60fda17db3e3a77f91538044db` |

<details>
<summary>Companion texts, authority, comparison inputs and protocol references</summary>

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_1_Draft_5_2026-12-27.md` | `a81947c7a3dd5f0579f506d7252809702f6da711b7e5eaeebf23ce793b3af4cb` |
| `owner-page-5.md` | `893d044d62e2c635e4624229bd800a3a7fdc12b5859f2f495f9506e4880c8525` |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_3_2026-12-27.md` | `2b2a79b6a4338b55c70df1f1f254ec305c7960776c3649dd5af67ceda2952121` |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_4_2026-12-27.md` | `e7575ce10fc9c323a3591f7f5d5bbc17003e9142ebd78b954f0c85a638ef2439` |
| `UPMS_D4_0_86_Amendment_1_Draft_4_2026-12-27.md` | `cf24830a676bf3b4709eace5af82ac49d26b884f1a0545aee87679311dca9066` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_D4_0_86_Evidence_1_90_Change_Map_2026-12-27.md` | `6bec5511020fd6c5c8814740d28674d42bdac2a296fc3e63fa188681b9a9f960` |
| `UPMS_Owner_Ratification_D4_0_86_Evidence_1_90_2026-12-27.md` | `95cb299cfffc495ee15e44b6ecddb11c1305476f54ec921fa01bc1a5edb8244f` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` | `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md` | `69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md` | `f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_18_2026-12-26.md` | `22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6` |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` |
| `UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md` | `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519` |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` |
| `UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` |
| `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |
| `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` | `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b` |
| `UPMS_Increment_16c_Beyond_Deliverable_Checklist_W26_2026-12-24.md` | `f106a1d7ec6963127a359b8e65231ddaf3d0686b8cac7107dc4a7c3accfbae9e` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_5_2026-12-25.md` | `9bd556b0e57099cbaa09af4f085faf5e0abaa80e6b65ec329b3b3bb5a55e07c9` |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_11_2026-12-25.md` | `25cf53692cff9656ddc52ff50df2164b38fcee5c5235eb0d9ec7541372b842a7` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `scratch/UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.diff` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `scratch/UPMS_Architecture_Manual_Review_Candidate_6_35.diff` | `1768800aefeb7155f8ab78bdf5b12b233f077f5ec3e7e7c36f8448d4b1ca839b` |
| `scratch/UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.diff` | `b0ca29ae88926f2b6e4be85c5da307bb8e4368ad193a1a8001164774898e1144` |
| `scratch/UPMS_Pilot_Profile_Binding_Candidate_0_61.diff` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `scratch/amendment.diff` | `0f7ff95c408d0c0da21d7c81a7b0ebb140ef41c61c0d7096d76b1a308c34857c` |
| `scratch/owner-page.diff` | `be5174bb6ff9ad46bdde2c9620a7718a09b3be49a8aaa80ca2d8051c6cb5637f` |
| `scratch/round3/UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `scratch/round3/UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `65c74018dc11ccc56668d0b38bf4814f4516100b119af35dca22b9b4c289ff0d` |
| `scratch/round3/UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `9e35e4c41cc0eccc276ab0ec0358773356bc78b2a40c46dfc930f1dae3c1c3a0` |
| `scratch/round3/UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |
| `owner-page-4.md` (reconstructed) | `2fb34c7413ea1982b072d0f0530fbcbdcbaef199c2615fdd71e090128e1e0def` |
| `SSDP 7.2.1/PROTOCOL-RELEASE-STATE.yaml` | `fdb96f45068e29eef9ce9cee410c289cecd481391786619e906f6c4bae0b9404` |
| `SSDP 7.2.1/dist/skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `SSDP 7.2.1/dist/skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `SSDP 7.2.1/dist/skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `SSDP 7.2.1/dist/skills/software-design/references/workflow-and-workplans.md` | `7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1` |
| `SSDP 7.2.1/dist/skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `SSDP 7.2.1/dist/skills/software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `SSDP 7.2.1/dist/skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |

</details>
