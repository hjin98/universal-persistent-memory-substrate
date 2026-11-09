# UPMS Bench Plan 1.2 and D4 0.41 Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer; caller-selected model name **GPT-6 Astra**. The model identifier was supplied by the caller, not independently inspected.  
**Harness:** Codex read-only tool harness; caller-specified invocation `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 9 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.  
**Independence:** Outside the stated Claude/Anthropic author family. This review is not blind: it uses the previous OpenAI review and the author’s change histories. Those prior reviews are same-family evidence, not independent-family corroboration. No subagents were used.

## 1. Inputs, hashes and coverage

Checkout HEAD: `744cc9363e4be3304db8f91595c2c62d76e951d8`.

All **13 supplied hashes matched**. No files were written, created, renamed or deleted. No tests were run. This response is the review record for the caller to save.

In the tables below, `W/` means `workplans/active/`.

### Supplied package

| File | SHA-256 | Check |
| --- | --- | --- |
| `W/UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` | `7b8400b38330f2ced6aa0a4365f42d0d0adde9bf999a8d7a7077b4aafd4ddaed` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_1.md` | `3e6f915f9671d727b42128362741888e2e1d56d293e42056e661bf244fe5fe4f` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_2_Change_History.md` | `ca6d40c40cbb260b33647452147af6fdf399cfb3361cdad6cade668e48357640` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` | `db8e61558475dad297e7327c187e4064ffe9710beda70523134f7a883aa536d1` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41_Change_History.md` | `6cbd5beccc2ea49db26bf743b1828366452c054bc8e7f91709caa6eadb4f3e56` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` | `5aa747e3ddc59fb3ec91d51885dbf454ca423484246fa0ca3eb9a27333eb2665` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43_Change_History.md` | `e2f5706a8a9d56f1031a1c00c5e04fffa4d26ded3b71895a54b23ad79a16e842` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_46.md` | `631c32f9e201823196bbb82022ce5ed59ac7c7c67de691d089e9e694b7ef5b35` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_47.md` | `1cf3f6cbe58bd1916e5404bdd9514c8cbdb2b9bdb6ec763cb197848805d12000` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_47_Change_History.md` | `d9f8da48c2066a50f101b49e90316f1c0c8359f24dfe8034f8f54b344ec5df3d` | Match |

### Governing inputs and predecessor identity checks

These hashes match those recorded in the previous review. D2, core and accepted D4/evidence identities also agree with their inspected ratification bindings.

| File | SHA-256 | Check |
| --- | --- | --- |
| `AGENTS.md` | `db8ca5c167c97b8057356786127a194fa64c17938724a665221616100adf8b63` | Match |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Match |
| `W/UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md` | `cc04af7605644fb84b2f22d231a2a05c9bf1880c249603e97341d9af72d2e49f` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_44.md` | `02176730d6c5807efdfe9063eb7901895d6314b14613ae9ff78d760cb8abb5cb` | Match |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Match |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Match |
| `W/UPMS_Owner_Ratification_D4_0_38_Evidence_1_40_2026-11-08.md` | `38bc907d8766239f0099b80c3c9fa7a778cb627b0e7a1c54ec7ebbfca7a05831` | Match |

**Semantic coverage:** the previous review, bench plan 1.2, all four change histories, affected predecessor passages, profile §2, core §14.2, D-154/D-155, relevant ratification passages, and D2’s development/held-out separation, ordering, class budgets, runtime caps and calibration/qualification rules.

**Mechanical coverage:** complete predecessor and successor bytes for all four change-history replays.

**Not reread exhaustively:** D4 0.40/0.41, evidence 1.42/1.43, profile 0.46/0.47 outside the changed passages and profile §2; the accepted predecessor bodies; unchanged D1/D3 annexes; implementation, tests, benchmark assets and historical result artifacts. Earlier finding closures are carried forward from the hash-bound prior review, not represented as fresh execution or exhaustive re-review.

**Authority clarification:** the 8 November ratification explicitly leaves profile 0.44 a **proposal**. D4 0.38 and evidence 1.40 are accepted-current. The requested successor comparison does not change that distinction.

## 2. SERIOUS CHALLENGE

**None remaining within this repair scope.** SC-A40-01 is closed for the reasons below. I found no new counterexample requiring an upstream challenge.

## 3. Findings and repair verification

**No new material findings, blocking or nonblocking.** No additional repair is required within this review’s scope.

### Development admissibility and freeze

**Locations:** bench 1.2 §5 item 1, line 73; item 8, lines 80–87.

The repaired procedure establishes an unambiguous order:

1. A challenger must clear the development improvement margin, language constraint and latency constraints against the stage’s current choice.
2. Cost compares only admissible challengers within `δ` of the best admissible challenger.
3. Each removal must lose less than `δ` and leave the resulting configuration admissible against the incumbent.
4. The complete configuration must pass the same incumbent comparison before freezing. Otherwise the incumbent remains and nothing is frozen.

Thus a cheap inadmissible challenger cannot enter through the cost rule. Stage wins also cannot substitute for the final incumbent comparison. That final comparison includes language and latency constraints, so cumulative language degradation across individually acceptable stages cannot evade it.

The four normative examples agree with the rule:

| Example | Checked consequence |
| --- | --- |
| Cheaper nonwinner: 60% versus 60% | Zero improvement fails the 2-point margin. Cost cannot promote it. |
| Eligible cheaper winner: A 63%, B 62.5% | Both exceed the incumbent by at least 2 points. B is 0.5 points below A, within `δ`, so its lower cost can select it. |
| Removal: 62.5% → 61.9% or 62.1% | Removing A fails incumbent admissibility despite losing only 0.6 points. Keeping A and removing B loses 0.4 points and retains a 2.1-point incumbent margin. |
| Final configuration at 61.5% | Its 1.5-point incumbent margin fails; no freeze occurs. |

These are documentary deductions, not measured outcomes. I found no development outcome permitted by the repaired procedure that freezes a configuration failing its incumbent admissibility conditions.

### Warm/cold targets and class caps

**Locations:** bench §5 items 6–7, lines 78–79; §2 O4 row, line 33; §9 question 3, line 107; profile §2; core §14.2 “Retrieval latency”; D2 §7.3.

The bench now requires, for every served class:

- retrieval p95 **≤ 500 ms warm**;
- retrieval p95 **≤ 2 s cold**;
- the same exclusions as core §14.2: remote inference and source fetch;
- both checks on development data and held-out confirmation.

The O4 restricted-class variant receives no exception. The prior counterexample—1 second warm and 1.5 seconds cold—now fails the warm predicate. A configuration meeting the warm target but exceeding 2 seconds cold also fails.

D2 §7.3’s execution budgets remain separate: orientation 0.2 seconds, recall 1 second, explanation 2 seconds, and decision basis 2 seconds absent separately authorized deep retrieval. The effective cap remains bounded by the profile. A percentile target does not authorize exceeding a stricter execution cap, and a larger class cap does not relax the warm target.

Profile §2 retains the family constraints unchanged. The inspected core 6.26 ratification states that it changes no rule of 6.25, reconciling the profile’s retained 6.25 reference.

### Exact change-history replay

Each replacement anchor occurred exactly once. Sequential replacement **in memory** reproduced each successor byte for byte, with the successor SHA-256 shown above.

| Transition | Edits | Replay |
| --- | ---: | --- |
| Bench 1.1 → 1.2 | 8 | Exact |
| D4 0.40 → 0.41 | 3 | Exact |
| Evidence 1.42 → 1.43 | 6 | Exact |
| Profile 0.46 → 0.47 | 4 | Exact |

Inspection of every replacement confirms that the companion changes contain revision titles, revision descriptions and references only, including evidence §8.1’s stale-number correction. No additional rule or case body changed outside the bench plan. Evidence’s reference update deliberately incorporates the repaired bench as §6.10.

## 4. Finding dispositions

| Finding | Disposition | Basis |
| --- | --- | --- |
| **SC-A40-01** | **Closed** | Admissibility precedes cost; removal preserves incumbent admissibility; the complete configuration must pass before freezing. All four examples agree. |
| **F-A40-01** | **Closed** | Both core latency targets apply to every served class on development and confirmation; D2 caps remain separate and unchanged. |
| **F-A39-03** | **Closed** | The prior review closed the automatic-default exemption. This revision closes its remaining development-win defect. Configuration 1 remains incumbent pending admissible development selection, fresh held-out confirmation and the required owner ratification. |

The prior closures of **SC-A39-01, SC-A39-02, F-A39-01, F-A39-02, F-A39-04, F-A39-05, F-A39-06, F-A39-07 and F-B39-01** remain applicable within their recorded coverage and limitations. Exact companion replay establishes that this round does not alter their repaired rule or case bodies. The bench changes preserve development-only selection and removal, fresh held-out confirmation, and the separate qualification lineage.

## 5. Decision

**PASS for D4 0.41 with evidence 1.43, profile 0.47 and bench plan 1.2, as the proposed successors of D4 0.38 with evidence 1.40 and profile 0.44.**

This is a bounded documentary successor-review PASS. It rests on:

- verified package identities and exact replay of all four change histories;
- closure of the cheaper-nonwinner and post-removal freeze counterexamples;
- agreement of all four selection examples with the repaired rule;
- warm/cold latency conformance to core §14.2 and profile §2, preserving D2’s separate class caps;
- unchanged applicability of the previous review’s other closures.

The PASS does not ratify the candidates or profile, demonstrate a retrieval improvement, qualify an implementation, pass Gate 0 or Gate 1a-core, or authorize deployment. Proposed study values and configuration adoption retain their stated owner decisions and evidence requirements.

## 6. Review disclosures

**Material findings:** none new. The material outcome is closure of SC-A40-01, F-A40-01 and the remaining part of F-A39-03.

**Realized results:** I produced read-only hash and text-replay verification results. I produced and ran no product, benchmark, model or statistical results. I read the previous review’s summaries of historical results but did not inspect or reassess their underlying artifacts in this round. This record provides documentary review evidence only.

**Variants:** yes, I compared four predecessor/successor document pairs and evaluated the four written decision examples plus warm/cold failure cases conceptually. I executed zero empirical retrieval variants, used no development or held-out dataset, and selected no empirical survivor. The bench’s planned variants are not executed results; historical experiment counts were not audited here.

**Coverage and materiality:** a defect was material if it could permit adoption without the required development win, evade the bound latency constraints, change a companion rule outside the declared repair, or invalidate an inherited closure. Implementation fidelity, achieved performance, statistical behavior on realized data and operational qualification remain unexamined.

**Recorded tensions:** inspection was bounded to the supplied prior review, its recorded dispositions, D-154/D-155 and the applicable ratification records. No new tension against accepted D2 was identified there. No repository-wide historical or external issue-tracker search was performed; this is not a global claim that no other tension exists.

Historical memory informed review-binding discipline only. Current package identities and the authority distinctions used here were checked against repository files.

