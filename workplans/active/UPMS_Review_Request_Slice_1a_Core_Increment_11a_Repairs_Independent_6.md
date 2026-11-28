# UPMS Review Request: Slice 1a-core Increment 11a and the D-186 Package (Independent Round Six, Delta)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round five and decide as stated in §4.** Your round five (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`) recommended NO-PASS for both, on SC-I11AR5-01 and F-I11AR5-01 to -03. It judged the deferred escalation an acceptable 11a limit. Claude wrote every change below; **your review is the independent one.** The scope and authority are those of the round-four request (`UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_4.md`).

## 1. The delta

| Finding | Repair | Where |
| --- | --- | --- |
| SC-I11AR5-01 | A `search` request's `task_ref` is at most 32 reference tokens (`TASK_REF_TOKENS`, pinned sizer) as well as 128 characters; a longer one is refused with `plan_invalid{reason: task_ref}` before any work. So every next call carrying it fits the 256-token envelope. Tests: your emoji reference is refused, and a reference of the densest text at the bound keeps the recovery call. The latter replaces the random 128-character fixture you found flaky | D4 0.55 §10.3 step 9, §22; `search.py` `search`; I-212 |
| F-I11AR5-01 | The recovery chooses its call for the one-item page's `G_ref` plus a re-issue margin (`reissue_margin`: 5% and 32 reference tokens), both for the allowance and for the class's structure limit. A follow-up that still does not fit answers with its own recovery (R-36). Test: an allowance one token above the measured page gives the escalation, not a re-issue | D4 0.55 §10.10, §22, R-36; `search.py` `_recovery`, `reissue_margin` |
| F-I11AR5-02 | A query refused for its embedding tokens before inference returns 0 internal tokens. Test: your trajectory, with the inference entry instrumented | `search.py` `_query_vector`; I-204 |
| F-I11AR5-03 | Q3-1's quantifier excepts refusals, and its trajectories name the empty answer and the refused search | evidence 1.57 |

The implementation delta is `e7c2959..dd1b64e` on `upms-increment-11a` (worktree `.dev/wt11a`). Core 6.30 and D2 1.14 are unchanged since your round five.

## 2. Evidence

All runs are Claude's (the author's), on Unix sockets with the model and the pinned tokenizer bound. Re-run what you rely on.

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `e7c2959` | the whole suite | 981 tests OK | `.dev/logs/wt11a_unix12.log` |
| `dd1b64e` | the affected modules (eight modules) | 309 tests OK | `.dev/logs/i11r_d186f_mod.log` |
| `dd1b64e` | 24 targeted mutants (D-186, D-187, rounds two, five and six) | 24 of 24 killed by their intended tests | `tests/review_mutants_result_increment_11a_d186e.md` |
| `dd1b64e` | the whole suite | 984 tests OK | `.dev/logs/wt11a_unix13.log` |
| (package) | replay of the new change maps with `.dev/wip/d452/replay.py` | exact for 0.54 → 0.55 and 1.56 → 1.57 | this request |

## 3. Not changed, and still open

- **Owner Questions 16.** SC-I11A-01 to -03, and the §11 reading of core §7.4.
- **The owner's ratification decides** the proposed `C + G` task charge, the structure limits, the task-reference bound and the margin.
- **Stated limits, unchanged:**
  - the escalation notice until increment 16;
  - R13-1;
  - the terminal window;
  - other operations over-counting their memory text;
  - the per-scope term, tested by a unit test only;
  - the untested multi-item one-key-group route.

## 4. What to falsify, and the output

1. Re-test SC-I11AR5-01 and F-I11AR5-01 to -03 against the delta, with your round-five counterexamples.
2. Falsify the new text and code. Look for:
   - any accepted `task_ref` whose call still leaves the envelope;
   - any other operation the bound should cover;
   - a re-issued page the margin does not cover in your trajectories;
   - any refusal or recovery now wrongly chosen.

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Six (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- dispositions of your round-five findings;
- new findings, each with severity, location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (A) PASS or NO-PASS for the package (core 6.30, D2 1.14, D4 0.55, evidence 1.57), as fit to put to the owner for ratification;
  - (B) PASS or NO-PASS for increment 11a at `dd1b64e` within its stated scope, under that package.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_5.md` | `84bf087eb6d6f2f46d83a6095b40d39307619bd062ecbc085cd07fa7d30da1e7` | Round-five request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md` | `95ed6757160afbadbaf59b90fb9626eb8baed7506be58cf2e170ae9cf7e1f5b3` | Your round-five review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55.md` | `ef2bb4a215a57d6dedc9cca11d2d2e768c966efe566619e79dfe6d63a686ba6e` | Package: D4 candidate 0.55 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55_Change_History.md` | `31ec6b3b479a01f051ccf38c3962bbd6df4649ef6ac6db0ceeb40d4f74afb8a3` | Package: change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57.md` | `670a059248d00979472207b6602581b525e9c7e6923c38f61a7c0a3e520bdc13` | Package: evidence candidate 1.57 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57_Change_History.md` | `ef42dff11e8dab47b619aa80ffa90a178e030fc402601a17e2f3f1db22c6965d` | Package: change map |
| `workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` | Owner decisions D-186 to D-190 |
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | Owner questions 16 |
| `workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` | Owner questions 17 |
| `workplans/active/UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` | Owner questions 18 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md` | `ced325b6158cad8cc2d284d2bb70c512d50b1c3a21cb1841802a1afb73431ee5` | Your round-three review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review.md` | `cfaebc173ad6203c6eb379703cab8664c3a3f3f8803cfacd694e5b520f077b3c` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review_Addendum.md` | `c71622f87994e616b76d9e557cfb2fd71db6a26f158b523c22af0951d096f8c2` | Claude review (not independent) |
| `workplans/active/UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` | `6b046310b1669d5bf1fe634b16b85f4f3575fecd809b9774e0e753a05ec8b9c0` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md` | `e6770f68ca6af311f058ce0010f0ec6f6ee88cf5727cfa013e99b3ddb24f3cfe` | Claude review (not independent) |
| `.dev/wt11a/src/upms/README.md` | `8d8c92dc5e18de1e4100612e6f378687086f94138bc6c08cde94e0bfba030fa7` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `628ca6c8bfc132dbcc646004d6fd033b1305348e633f13e5068d73d19f5a60eb` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `0f825c8d18f7c768a609df15b557b8042ecb26de040385a5f9ae0d95073e7a89` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `4f33c8238832473e37587ea71dc9d722de3edcbf6f63158f3a36ec58b5076390` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_d186e.md` | `066fb7a4a9bd27a1249dd3be0cd1cbf55c7c0f4f6d1cb6a0e6c74986b255398e` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `3d9e28409d835783f0bde9c21e9978e324137b2a1da57b83ca4d04b2ecd2d2d9` | Subject (changed) |
| `.dev/logs/wt11a_unix12.log` | `f6d1de6842e412b126b64d25b543bd0b5aa8611a420793351c1987731f2bb64b` | Evidence |
| `.dev/logs/i11r_d186f_mod.log` | `345f0e272895b87dc0d75f4fc134fbb3dbd8fbac8382eaf0d71f2364046ebcf8` | Evidence |
| `.dev/logs/wt11a_unix13.log` | `4b624a7ef9618b3ae147c6a8287dc00f8265244c53c49f2d56225961121523a6` | Evidence |
| `.dev/wip/d452/replay.py` | `d1a943c467fbbb74a075b5d29df28551215b05bf144d40b2ae6c5fda5defc5ef` | Evidence |
