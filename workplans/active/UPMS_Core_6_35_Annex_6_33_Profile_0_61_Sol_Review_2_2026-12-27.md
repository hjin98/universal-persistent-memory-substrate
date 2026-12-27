# Outside review of core 6.35, annex 6.33 and pilot profile 0.61 · Round 2

27 December 2026 · SSDP 7.2.1 · Codex reviewing Claude’s consolidation. This review checks adoption and effect. Several passages reuse my round 1 words, for which this provides no independent falsification.

| Question | Verdict |
| --- | --- |
| 1. F-C635-01 through -08 and equivalent wording | **NO-PASS** · dispositions below |
| 2. Conditions of use, including the pre-Amendment 21 rule | **NO-PASS** · F-C635-09 to -11. Q3 passes. The builder’s reading of the predecessor removal rules is correct. |
| 3. New binding | **NO-PASS** · F-C635-09 to -12. The remaining expansions come from the scope of carried rules or references. |
| 4. “For the owner” | **PASS with named words** · F-C635-13, once the text repairs are made |
| Whole package | **NO-PASS** |

## F-C635-09 · SERIOUS CHALLENGE to D3 · Pre-Amendment 21 removal rule

D-232 adopts A21 as text with its own implementation and acceptance gate. A21’s “No or blank” and “before use” preserve the prior rule while the gate is unmet. D-242 carries the overlay with that condition. The fallback is core 6.34 §§9.4, 12.4 and 15 and annex 6.32 R5, read with the other independently applicable decisions, including A14’s reply and deadline rules. It is neither a reversion of those decisions nor an election to apply A21 when Q4 starts.

The core §1 pointer does not solve the wording of §9.4. In the introductory conditions paragraph replace “each waits for the texts that it names, and until these are ratified the present texts go on” with “each has the condition below. Until that condition is met, apply the rule previously in force”. Before A21 is in use, a Slice 1a-core removal between transition to `sending` and first byte falls between “In Slice 1a-core” and “Elsewhere” unless the reader retrieves the old text. Moreover, the Slice 1a-core paragraph can be read to cover quarantines although A21 limits the replacement to deletions, redactions and corrections. Make the two branches explicit:

- **§9.4**, replace “They are the next two paragraphs and the Slice 1a-core part of the third. Condition of use: §1.” with “Apply the next two paragraphs and the admitted-send rule below only to those removals after Amendment 21 takes effect under §1.”
- **§9.4**, start the admitted-send paragraph “For those removals after Amendment 21 takes effect, the send is admitted”. Replace “Elsewhere a release” with “Before Amendment 21 takes effect, and for barriers outside that rule, a release” and “Outside the Slice 1a-core rule above, before acknowledging” with “In those cases, before acknowledging”.
- **§12.4, `serving_blocked`**, replace the text before “acknowledged separately” with “No later release or new UPMS derivation can use the target. For a Slice 1a-core deletion, redaction or correction after Amendment 21 takes effect (§1), apply §9.4’s admitted-send and private-act rules.” Keep the separate acknowledgement.
- **§15, invariant D1**, replace its opening through “under those rules” with “Barriers reject every later affected release and UPMS derivation, including after a restore that proves its log position. For a live Slice 1a-core deletion, redaction or correction after Amendment 21 takes effect (§1), apply §9.4’s admitted-send and private-act rules. Neither a send right nor a private check from before restore can be resumed under those rules”. Keep the unproven-restore clause. In **T02 R** start “After Amendment 21 takes effect (§1), run W-90 under the removal rules in force, without the clock test.” In **annex R5** start the added sentence “After Amendment 21 takes effect under core §1, the discarded private act”.
- **§1, A21**, append “Read those predecessor rules with the other decisions applicable to the operation.” Replace “Evidence W-90 says what qualification must show about a late private act” with “Use evidence W-90. At qualification show that no late private act can start on a check that lost its required session or registry authority or was invalidated by restart or restore. Where this cannot be shown, use a path that prevents the late start.” W-90 R2’s check that the restriction remains in force can pass while a discarded act nevertheless starts. Restore A21’s express Limits requirement.

## F-C635-10 · Q1 has a gated witness and an ungated trajectory

The §14.2 parenthetical comes after the added timing rule. In T04 the pause between first commit and opening and the backup made before opening are in the unconditional trajectory. The pointer follows only the last assertion. D-238 supplies the text, reserves service claims until code and evidence acceptance and says today’s program saves and opens in one step. An atomic implementation can satisfy the Q2 restore requirement with no “before opening” cut.

- **§12.5**, before “Saving the complete replacement”, insert “Before question 1 takes effect under §1, publishing the replacement and applying the original revision’s deletion barrier happen atomically, and neither is acknowledged until both are durable and the release fence is complete. After question 1 takes effect, apply the save and opening rules that follow.” Add at the end of the first-commit paragraph “Where Amendment 21 is in use, apply §9.4’s admission and clearance rules for Slice 1a-core.”
- **§14.2, serving-block acknowledgement**, replace the cell with “Target ≤ 2 s. After question 1 takes effect (§1), measure from receipt of the confirmed request or from when a scheduled removal is due, including the wait for its turn, and report a miss. No success while the fence is unfinished.”
- **T04**, replace its test cell with “Redact a middle span, crash between staging and commit, purge the original and restore an old backup. Retained spans survive only via the replacement, whose recovery outcome is reported under §12.4. Removed spans and old UPMS-derived representations never return. After question 1 takes effect (§1), for a replacement that waits to open also crash between the first commit and opening, restore a backup made before opening and require the behavior in §12.5. Use proved restores here. T176 covers unproven restores.”

## F-C635-11 · Q3 passes. Q4’s local scope and the A21 join need named words

Q3’s §12.4 headings and §14.2 row distinguish the existing four-hour target from the new elapsed-time measure, including waits. Moving the optional-copy prohibition into the in-force redaction rule has the same duty as the earlier proposed insertion. It reaches untimed archives without granting another-copy authority. The missing companions are D4 §§5.2 and 14.3–14.6 and evidence X18, C-14.3-4, T156 and T176. Q4’s three cache rows carry the right before/after limits. D-227 and D-236 are both dated 26 December. The latter names no further Q4 companion and leaves its gate separate. The owner must clarify the records. See the separate Amendment 1 review.

In **§14.2**, start the second Q4 paragraph “**What the check covers after question 4 takes effect (§1).**” Replace its clearance sentence with “Before confirming a barrier, prove worker clearance and send clearance separately. For Slice 1a-core removals after Amendment 21 takes effect, prove holder clearance, workers included, and send clearance separately under §9.4 and D4 §13.2.” The A21 substitution does not apply just because the A15 clock is in use. In **T180**, replace “Condition of use: §1.” with “Question 4 witness (§1). Apply the removal rules in force for the tested cut.” In **profile §3.6**, after the first “takes effect” add “under core §1”.

## F-C635-12 · Profile editions and reference scope

The reverted parent, processor, tokenizer, calibration and probe bindings and the labeled current-rule notes preserve the duties reviewed in F-C635-05/-06. One exception is §2’s A23 insertion. The front and source cells say “core 6.29” while the ratified archive-only change relies on core 6.34 §12.7 as amended, with D4 §14.5. A reader using the older core can credit a previously verified archive without the current dated looks. Keep the other historical bindings in that row and replace the archive-only clause with “**With archives only**, the pilot’s mode (§3.5): for machine loss, what the protection statement under core 6.34 §12.7 as amended by Amendment 23 reports (D-234; D4 §14.5).” After adoption, substitute “core 6.35 §12.7” only if the owner names that successor binding.

## F-C635-13 · Map and owner decision

The K list correctly distinguishes standing conflicts from resolved text, and routes the restore wording to D3. K4’s routing is stale against draft 3. Replace its last cell with “Asked separately in draft 3, points 7b1–7b5. Also see Honest claims in core §12.4 and D2-status in evidence §4.5. The separate review identifies the remaining corrections.” In K7 retain the distinction between managed retention and independent exit rules. In the “Conditions for Amendments 14 and 17” row use “Ratified wording is carried by D4 0.86 and evidence 1.90. The stopped-instance U4 witness and its open findings still follow D-236.” In §13 change the opening to “Round 1’s findings were traced to the ratified sources. Round 2’s review records the remaining scope, witness and reference corrections.” Change the status claim “Round 2 has not been reviewed” to “See the separate round 2 review.”

In **For the owner**, use these replacements:

- “These three texts are meant to put your decisions in one place. The review found places where the old rule or the condition for using the new one needs to be stated more clearly. The vote below is for the corrected consolidation. Code acceptance, passing checks and the start of each waiting rule still follow their own decisions.”
- Replace the fourth waiting-rule bullet with “*What a removal stops.* It needs its own implementation and acceptance. Until then, use the earlier removal rules and the other decisions that already apply to the operation.”
- Replace the profile paragraph with “The profile keeps its original bindings except for the key-cache and archive-recovery changes you ratified in D-227 and D-234. The text identifies those changes and names current rules beside the older references. The vote does not rebind historical probes or adopt new query, context or backup settings.”
- Replace the question with “Do you ratify the three corrected files at their listed hashes as the successors to core 6.34 with its Amendment 1, annex 6.32 and profile 0.60 and their external overlays? Keep the listed activation conditions and historical bindings. Please name any additional reference that you want to rebind.”

## Disposition of round 1

| Finding | Round 2 disposition |
| --- | --- |
| F-C635-01 | **PASS with named words.** The shorter §1 and three before/after rows have the same duty. See the local gate and A21 join in F-C635-11. |
| F-C635-02 | **PASS.** The moved sentence, old target, future clock and questions are in the right branches. |
| F-C635-03 | **NO-PASS.** Q1 timing and T04 scope and the A21 limit still need F-C635-09/-10. Q1’s age and authorized reason are in §12.5. Q2’s fixed warning and entitlement remain in §12.4 and D4 §14.4. Q4’s retry outcome is in T180 and D4 §15. Q5’s warnings, measurements, finite cap and unchecked coverage are carried by §§10.5.3, 10.5.5 and 12.5 and D4 §11.3. A19’s unsealed-result limit and F-B33-01 are recorded. |
| F-C635-04 | **PASS with named words.** First step and first commit are distinct. The A14, A19 and A26 prose, combined T177/T169, and the reproduction-vs-completeness claims have equivalent force. The independent A21 condition on the holder-proof join needs F-C635-11. |
| F-C635-05 | **PASS with named words.** The edition rebindings are withdrawn. Repair the surviving A23 reference under F-C635-12. |
| F-C635-06 | **PASS with named words.** The core and profile mark historical authority. In the annex header replace “, and is reviewed with the core, D1 1.20 and the D2 retrieval method candidate 1.3. It realizes D1 1.20 §16 (F-43 to F-55) and consumes D2 candidate 1.3” with “. Revision 6.21 was reviewed with its core, D1 1.20 and D2 candidate 1.3. It realized D1 1.20 §16 (F-43 to F-55) and used that D2 method.” |
| F-C635-07 | **PASS with named words.** K1–K11 account for the prior issues. Update the routing and carry the remaining evidence discrepancy under F-C635-13. |
| F-C635-08 | **PASS with named words.** The revised page reflects the withdrawn profile rebindings. Use F-C635-13 for the owner’s question and remaining limits. |

**Material findings and realized results.** F-C635-09 to -13. No realized product or scientific result produced, run or reviewed. The null envelope covers the affected clauses, predecessor text, recorded decisions, hashes and four text diffs. All four supplied diffs match their named endpoints. Source, product runs, provider and host behavior, probe data and implementation acceptance are outside the envelope. A difference is material if it changes a duty, when it applies, or the result that would satisfy a witness.

**Variants.** Two consolidation rounds and their accepted predecessors, and paper readings on either side of each gate. No executable, dataset, model or parameter variant was run or selected. No delegation.

**D1/D2 tensions.** Searched local D1 1.22 F-44–46 and §11, D-209, D2 1.18 §§2, 3.3, 7.3, 10.3/6–8 and 13, D-206/D-208, W22/W26 and the A13/A16 records by clause, predecessor and finding ID. W22 binds Sol’s F-A4-14/F-A4-21 to F-46.2 (text ratified in D-214), and Claude/Sol’s SC-16C8C-01/F-080-01 to F-46.3 (D-209 reading). A13 review 5 records Sol’s F-B21-02 and Claude’s F-P34R-1 against F-46 (D-224 text repair, limited implementation evidence). D-228 addresses Sol’s F-B28-01/-02, with program closure through W-75–W-77 outstanding in those records. W26 records Claude’s F-W26-03 on the difference between warning text and D1 §11 objection coverage, Claude’s F-W26-01 on the same inspectability paragraph as unreviewed there, and Codex’s predecessor SC-G0-01 as answered by D-123 for three surfaces. W22 and D-208 carry Astra’s low open F-D207-R3-01 (D2 §10.8) and the D-207/D-208 answer to SC-D205-R3-01 with study prerequisites retained. W22 also records the open editorial F-D122-01 on D1 F-39 (Claude, repeated by Astra), and Claude’s ratified A6 mixed-script single-span limit under D-205/D-216. The latter remains to measure under D2 §10. No further recorded tension found within this search. Hosted issues, discussion threads and semantic history outside the copy were not reached.

## Input SHA-256

Bare file names are relative to `workplans/active`. Hashes identify whole files. Review scope is given above.

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `42d1ab969b21819ca7430add59d73875e2bf5d7d9330db11ca90aecfe443c116` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `6cfc2ed87b2ec9fc8707be6a9500fb6be0acf4eecbc5ee9019c365c649106cf9` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `eb50fd571ae0b7f7b3ccd6a8d7c1c6058ea01f6c76a7e8279b5567d81d69bcdf` |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `551be6b11e7af71e109d2db86ec4f143745580343152b9c2eb07feee18122cd3` |

<details>
<summary>Predecessors, diffs and authority records consulted</summary>

| File | SHA-256 |
| --- | --- |
| `scratch/round1/UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `41c2d4359cde031c84b2e13d615285c40261a3f2a64ed2ff1b074f80baa01e31` |
| `scratch/round1/UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `a3fbefdef24056876fd58d94a929ce5ec3d772c4ecc2287bd5c53d0443e1d863` |
| `scratch/round1/UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `90a46386a723e5aa611d3b2cd46ef68c2a3155e89d79c919647bd4a27dd4b545` |
| `scratch/round1/UPMS_Core_6_35_Annex_6_33_Profile_0_61_Change_Map_2026-12-27.md` | `771a857d4a0c95f1877ac8bf5f3529a3eb101317c5ebbfabb7307b6786f0953d` |
| `scratch/6_33_Annex_Retrieval_Scale.diff` | `c5c88be4d504eb608ab4e32d34d5fff944f01cf07137e70ffa2612a0ed350f4e` |
| `scratch/6_35.diff` | `2d404dfbc8ee78f58a68acfdfab5bd296b73d19f0a0b97e8b2ebee9b371e925f` |
| `scratch/amendment.diff` | `d05bec47dd082f8b4dc19f03d804a8f45823a66a12be5a346718d416085e03a6` |
| `scratch/profile.diff` | `62ee72f7a7ec1e6d5e0b08ab3ab9f7735268d39d9c9dfc067901cc5c0cf7585e` |
| `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_1_2026-12-27.md` | `8e2b5a3cd5e4b316b528f465580090d253b922494691aa1066165f9b4a0355cc` |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md` | `bf44cb5c71e15bcd2cb38fd520c3097974dba353d2f90cc41082d9dc1ea33687` |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_2_2026-12-27.md` | `fcce35f919185b6ca25e75d3f735d4e43a329d8fbd8ec43109d8b87e5a8b8723` |
| `UPMS_D4_0_86_Amendment_1_Draft_3_2026-12-27.md` | `58e792c77a4569dd864f2778b2e7de0a0308c4612cf2c99b72566181c607fb15` |
| `UPMS_D4_0_86_Amendment_1_Draft_2_2026-12-27.md` | `0acb7b5e1b4e6dcec3cc4a381db48d1b861f3925f1b14b29bde9bc6f39b7874e` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_18_2026-12-26.md` | `22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6` |
| `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_D4_0_86_Evidence_1_90_Change_Map_2026-12-27.md` | `6bec5511020fd6c5c8814740d28674d42bdac2a296fc3e63fa188681b9a9f960` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` |
| `UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` |
| `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md` | `f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` | `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d` |
| `UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md` | `69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215` |
| `UPMS_Owner_Ratification_D4_0_86_Evidence_1_90_2026-12-27.md` | `95cb299cfffc495ee15e44b6ecddb11c1305476f54ec921fa01bc1a5edb8244f` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |
| `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md` | `56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b` |
| `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` | `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b` |
| `UPMS_Increment_16c_Beyond_Deliverable_Checklist_W26_2026-12-24.md` | `f106a1d7ec6963127a359b8e65231ddaf3d0686b8cac7107dc4a7c3accfbae9e` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_5_2026-12-25.md` | `9bd556b0e57099cbaa09af4f085faf5e0abaa80e6b65ec329b3b3bb5a55e07c9` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |

</details>
