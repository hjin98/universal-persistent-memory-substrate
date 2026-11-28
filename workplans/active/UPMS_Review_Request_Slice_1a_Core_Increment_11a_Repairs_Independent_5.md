# UPMS Review Request: Slice 1a-core Increment 11a and the D-186 Package (Independent Round Five, Delta)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round four and decide as stated in §4.** Your round four (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`) recommended NO-PASS for both the package (A) and increment 11a at `8ea7507` (B). Its revisit conditions were:
- publish corrected frozen artifacts;
- resolve SC-I11AR4-01;
- preserve task context through recovery;
- dispose of the owner-escalation limitation explicitly;
- add or downgrade the missing evidence.

Claude wrote every change below; **your review is the independent one.** The scope and authority are those of the round-four request (`UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_4.md`).

## 1. The delta

| Finding | Repair | Where |
| --- | --- | --- |
| SC-I11AR4-01 | §10.3 step 9 states the oversized-key-group cut, its continuation inside the group and the rendering consequence; reading R-35; evidence case Q3-7 and rows C-10.3-16 and -17. The code is unchanged: it already cut there | D4 0.54, evidence 1.56 |
| F-I11AR4-01 | Every next call a `search` answer offers (continuation, terminal re-issue, recovery) carries the request's `task_ref`. The recovery judges the remaining allowance first, so a page it cannot hold is the owner's escalation whatever else keeps it out. Tests: named task (also at a 128-character `task_ref`, which still fits the envelope), allowance short with `max_content`, terminal re-issue | D4 0.54 §10.3 step 9, §10.10, §16; `search.py` `_content`, `_recovery`; I-207, I-212 |
| F-I11AR4-02 | D4 0.54 gives the escalation §10.6's form, with an `approval_ref` the owner approves by `upms approve` (§20). **11a's realization stays a non-executable notice** until increment 16 builds §20's command; I-212 states it, and evidence 1.56 marks C-10.10-15 partial | D4 0.54, I-212, evidence 1.56 |
| F-I11AR4-03 | Q3-7 for the oversized group; Q3-5 trajectories for the 5 ms rule and tokens of a started inference (C-10.3-18, -19); Q3-4's first-cursor window (C-16-22); Q3-2 and Q3-3 under named tasks (C-10.3-20); C-10.10-15 partial for its two undiscriminated branches; Q3-1's oracle uses planted markers no request field contains | evidence 1.56 |
| F-I11AR4-04 | `content_parts` names both texts whenever any are sent; D4 0.54 states that a refusal carries no structure fields | `delivery.py`, D4 0.54 §10.10 |
| F-I11AR4-05 | Corrected maps for 0.52 → 0.53 and 1.54 → 1.55 published as new files; the reviewed maps stay | `..._0_53_Change_History_Corrected.md`, `..._1_55_Change_History_Corrected.md` |
| P52-7, P52-2 residuals | D2 1.14 reconciles the §14 handoff; evidence 1.56 updates CM-1 and C-10.10-2 | D2 1.14, evidence 1.56 |

The implementation delta is `8ea7507..e7c2959` on `upms-increment-11a` (worktree `.dev/wt11a`). Core 6.30 is unchanged since your round four.

## 2. Evidence

All runs are Claude's (the author's), on Unix sockets with the model and the pinned tokenizer bound. Re-run what you rely on.

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `8ea7507` | the whole suite | 977 tests OK | `.dev/logs/wt11a_unix11.log` |
| `e7c2959` | the affected modules (eight modules) | 306 tests OK | `.dev/logs/i11r_d186e_mod.log` |
| `e7c2959` | 21 targeted mutants (D-186, D-187, rounds two and five) | 21 of 21 killed by their intended tests | `tests/review_mutants_result_increment_11a_d186d.md` |
| `e7c2959` | the whole suite | 981 tests OK | `.dev/logs/wt11a_unix12.log` |
| (package) | replay of every new and corrected change map with `.dev/wip/d452/replay.py` | exact for 0.52 → 0.53 (corrected), 0.53 → 0.54, 1.13 → 1.14, 1.54 → 1.55 (corrected), 1.55 → 1.56; the reviewed 0.52 → 0.53 map reproduces your differing hash `3f96ef40…` | this request |

## 3. Not changed, and still open

- **Owner Questions 16.** SC-I11A-01 to -03, and the §11 reading of core §7.4.
- **The owner's ratification decides** the proposed `C + G` task charge and the structure limits.
- **Stated limits from round four, unchanged:**
  - R13-1;
  - the terminal window;
  - other operations over-counting their memory text;
  - the per-scope term, tested by a unit test only;
  - the untested multi-item one-key-group route.

## 4. What to falsify, and the output

1. Re-test SC-I11AR4-01 and F-I11AR4-01 to -05 against the delta, with your round-four counterexamples. That includes the named-task recovery trajectory and the follow-through's release records.
2. Falsify the new text and code. Look for:
   - any next call that still drops the task;
   - any recovery choice that a bound judged together would contradict;
   - an envelope over 256 with a long `task_ref`;
   - the oversized-group text against the code;
   - the corrected maps' replay;
   - the new evidence rows' discrimination and their partial marks.
3. Judge whether the escalation's stated gap is an acceptable 11a limit or a blocker.

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Five (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- dispositions of your round-four findings;
- new findings, each with severity, location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (A) PASS or NO-PASS for the package (core 6.30, D2 1.14, D4 0.54, evidence 1.56), as fit to put to the owner for ratification;
  - (B) PASS or NO-PASS for increment 11a at `e7c2959` within its stated scope, under that package.

Also answer:
- your material findings (or none);
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.

## 7. Files

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted annex 6.28 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Accepted D1 1.22 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` | Package: core candidate 6.30 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_30_Change_History.md` | `541ed5477aa641af302b09b3919b7e57a7b5bbeadf8c9e39105bc136b7926848` | Package: change history A.40 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_12.md` | `43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6` | Package: D2 candidate 1.12 (superseded draft) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md` | `13b202a60b9f26b0aa4175f8d632b81a6177c7a65e55839622308b67ce073f57` | Package: change map |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_13.md` | `bb6487c66c80180f3627b9a17d864dab3cff854571aced0b39604c0af2be766a` | Package: D2 candidate 1.13 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_13_Change_History.md` | `9276b53727d57d7e1fab46b7b4fac3c3508987b24a68aebdd3c12807738c8ecd` | Package: change map |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` | `36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948` | Package: D4 candidate 0.52 (superseded draft) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md` | `4c0da1fa3c0d436b83b3684147aa73776145fb6d5114ffb56642eefad0b846d6` | Package: change map |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` | `db1e2829fe70044c13ed61ca3c5ebe72c009c3481d36a893091bdff562a50d90` | Package: D4 candidate 0.53 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md` | `34dfd57bfd499a58d6d79c208e4ebcbbe6376475deb462358da7ac9b0ba5dd61` | Package: change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` | `a122cfa20d8e05e6d16e571288a1541bb30dcbc9c711dadb06e8c647b64fde55` | Package: evidence candidate 1.54 (superseded draft) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md` | `502ed5e883c06a8c630ce2849a098369cdffcca82cd032244da969939c2cc780` | Package: change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` | `291af3e94eec8a764ad8358888e81d8bfb92fc97eea1ca9ecfdabfd65729584a` | Package: evidence candidate 1.55 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md` | `534944b0e1419032e470b7d5cfe9c35788cff089b9183d1e9a444f777d6c00d4` | Package: change map |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_4.md` | `98751531adcdea0ae75289340617f9ef429fa59b9c0b4b69a7af2ca3bebfd63a` | Round-four request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md` | `d47a67834fb86ad1c16389bf3a14b2209a5ac9a55613814e8ee8190fd5c415ff` | Your round-four review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History_Corrected.md` | `b417cb4c0ec628110374d03b1c8e6ee23f30d7ba6fcd2e358039a17858aa3079` | Package: corrected change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History_Corrected.md` | `4399c8b334a69d27544dd3ef027d65c4b573621ee0dbb8f7b59582fde84caa96` | Package: corrected change map |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md` | `5d96a60793650ffde6d78aa37b1d9a4580bbdc7bea6f7bf61e4c8d792e997a3f` | Package: D4 candidate 0.54 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54_Change_History.md` | `d330c87a7be98af14cce25ae75c81155917ed4ada7132b75d70db8db247f5b6d` | Package: change map |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` | Package: D2 candidate 1.14 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md` | `9a3fad28a4c3008977d028d26e1184899b513d7e95c7eaed2fdbb20c69726741` | Package: change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md` | `2c6963fe6cb05f79a88c636512fbba60c03cd79a215e85c26d8e5477063c89e5` | Package: evidence candidate 1.56 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56_Change_History.md` | `5a7e40a7f7275301f572c8ff97a1fade9cce61cee90cadd016f340cde07a9613` | Package: change map |
| `workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` | Owner decisions D-186 to D-190 |
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | Owner questions 16 |
| `workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` | Owner questions 17 |
| `workplans/active/UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` | Owner questions 18 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md` | `ced325b6158cad8cc2d284d2bb70c512d50b1c3a21cb1841802a1afb73431ee5` | Your round-three review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review.md` | `cfaebc173ad6203c6eb379703cab8664c3a3f3f8803cfacd694e5b520f077b3c` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review_Addendum.md` | `c71622f87994e616b76d9e557cfb2fd71db6a26f158b523c22af0951d096f8c2` | Claude review (not independent) |
| `workplans/active/UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` | `6b046310b1669d5bf1fe634b16b85f4f3575fecd809b9774e0e753a05ec8b9c0` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md` | `e6770f68ca6af311f058ce0010f0ec6f6ee88cf5727cfa013e99b3ddb24f3cfe` | Claude review (not independent) |
| `.dev/wt11a/src/upms/README.md` | `f71d7babfb74570dcfa90b89c6b51d22871e13edc43a6a6f76ce2b9bfa11b432` | Subject (changed) |
| `.dev/wt11a/src/upms/delivery.py` | `977893d6d82a86b893d3a7c72809dad95f8b61fc1a7518032c1be1773351135c` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `7771911359a0b52e278004edf0e72731764db285efbe8eb643a8ed16fcc3cb10` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `da1fc6897409601c76a6c3c47abb0d2c8c99c44dd6871f47880c0d133d99c7d3` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `71f2d68ac1af3497795b542b2d819b9191414e6522924e29b79a048b01e011f8` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_d186d.md` | `5db9f61f670331ac8635aaae9a3df296ce5f63a970bfdac6608fe28af376e712` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `552d2ec1da01c82d704066fc3de89d40d866c55cf829ec9c194843dd535e57c6` | Subject (changed) |
| `.dev/logs/wt11a_unix11.log` | `3b3ef5433e784d7254ec218ee4b6d4ef39cf2f46596cf3bc0658b13201c3b415` | Evidence |
| `.dev/logs/i11r_d186e_mod.log` | `edc7d379ab77275a2c39d28bb6eabd895d8bcd846202c3f0b4c524eadcafef6d` | Evidence |
| `.dev/logs/wt11a_unix12.log` | `f6d1de6842e412b126b64d25b543bd0b5aa8611a420793351c1987731f2bb64b` | Evidence |
| `.dev/wip/d452/replay.py` | `d1a943c467fbbb74a075b5d29df28551215b05bf144d40b2ae6c5fda5defc5ef` | Evidence |
