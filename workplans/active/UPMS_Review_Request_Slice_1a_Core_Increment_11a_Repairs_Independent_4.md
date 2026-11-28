# UPMS Review Request: Slice 1a-core Increment 11a and the D-186 Package (Independent Round Four)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review two things and decide each as stated in §6:** the authority package that realizes the owner's rulings D-186 to D-190, and increment 11a at `8ea7507` under it. Claude wrote both. **Your review is the independent one;** every Claude review named here is from the author's family and is not independent (AGENTS.md).

## 1. What happened since your round three

Your round three (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md`) was a NO-PASS on `8a53773`, for three reasons:
- F-I11AR3-01 (new): the similarity state of later windows;
- F-I11AR2-03: orientation, SC-R10-A;
- F-I11AR2-05: the terminal window.

The last two were owner items.
- **Repairs.** F-I11AR3-01 and -02 were repaired at `4f73e41`. Claude round sixteen then found R16-1 to R16-4, repaired at `263a629`. Its addendum found R16A-1, tested at `ea0fc53`.
- **The owner ruled** (`workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`, D-186 to D-190):
  - orientation counts only memory text as content, and the structure gets a bounded part of its own (SC-R10-A, option a);
  - `plan_ref` and an optional `query_text` are ratified in direction;
  - the terminal window is a stated budget limit, with one re-issue at the next larger class;
  - the engine cap covers inference per build, and R13-1 is a stated limit (SC-R10-B);
  - 11a may be merged into 11b once it converges;
  - no similarity past the first cursor;
  - the D4 0.52 readings.
- **Realized** at `a32291a`, with drafts D4 0.52, D2 1.12 and evidence 1.54.
- **Two Claude reviews, both NO-PASS:**
  - `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` found SC-P52-01: a third response part against core 6.29 §10.4.2 item 2.
  - `UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md` found SC-D186R-A: the structure grows with the readable scopes.
- **Both repaired:**
  - the authority in core candidate 6.30, D2 1.13, D4 0.53 and evidence 1.55 (`c9e2bc9`), each with a verbatim change map;
  - the code at `8ea7507`.

## 2. The authority package to falsify

| Candidate | From | Change map |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | core 6.29 (accepted) | `UPMS_Architecture_Manual_Candidate_6_30_Change_History.md` (A.40) |
| `UPMS_Retrieval_Method_D2_Candidate_1_13.md` | D2 1.11 (accepted) via 1.12 | `..._1_12_Change_History.md`, `..._1_13_Change_History.md` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` | D4 0.51 (accepted) via 0.52 | `..._0_52_Change_History.md`, `..._0_53_Change_History.md` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` | evidence 1.53 (accepted) via 1.54 | `..._1_54_Change_History.md`, `..._1_55_Change_History.md` |

**In short:**
- **Content and structure.** A response has a control envelope and, when it returns memory, content. A `search` answer also has a **structure part**: identities, counts, coverage and continuations, outside the content limit. Its limit is per class, plus 600 per further scope. It is charged with the content to the task allowance. **That charge is the author's proposal, not part of D-186:** please judge it.
- **The envelope.** Every read's envelope states the scope statement of D1 F-46.2.
- **The cap.** The work budget bounds each build of a response, the query embedding included.
- **Search behavior.** D4 0.53 defines candidate windows (§10.3 step 9), the page cut by structure, the terminal window and its escalating re-issue (§16), and the `plan_ref` re-issue (§10.1, §10.10). Readings R-27 to R-34 record the rest.

## 3. The implementation to falsify

The subject diff is `8a53773..8ea7507` on branch `upms-increment-11a` (worktree `.dev/wt11a`). Read `src/upms/README.md` readings I-77, I-204, I-207, I-212 and I-213, and `tests/README.md`'s notes from Astra round three on. The code of D-186 and D-187 is mainly in:
- `search.py`: `structure_limit`, `_content`'s `accept`, `_recovery`, `_escalation`, `out.terminal`;
- `delivery.py`: `Bounds`, the split checks, `envelope_only`, `scope_note`;
- `release.py`: `g_ref` and the allowance;
- `db/migrations/0023_structure_size.sql`.

## 4. Stated limits and open owner items

- **Owner items still open:**
  - Owner Questions 16 (`UPMS_Owner_Questions_16_2026-11-27.md`): SC-I11A-01 to -03, and the §11 reading of core §7.4.
  - Owner Questions 18 §1–§3, now ruled by D-186 to D-190.
- **Stated limits:**
  - **R13-1:** a page whose timing changed is refused, and the search restarts.
  - **The terminal window:** no window continuation; a re-issue where a larger cap exists.
  - **Other operations** still count their whole content as `C_ref`, which over-counts memory text. `discover` and `get_context` may overflow orientation (R-33).
  - **One untested route to the terminal window:** a stop inside a one-key-group first block (D187R-2).
  - **The per-scope term** is tested by a unit test only, since the 11a tests run one readable scope.

## 5. Evidence

All runs are Claude's (the author's), on Unix sockets with the model and the pinned tokenizer bound. Re-run what you rely on.

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `263a629` | the whole suite (round sixteen's repairs) | 965 tests OK | `.dev/logs/wt11a_unix9.log` |
| `a32291a` | the affected modules (D-186, D-187 first realization) | 158 tests OK | `.dev/logs/i11r_d186b_mod.log` |
| `a32291a` | 12 targeted mutants, then 3 renamed (`g_ref`) | 12 of 12 and 3 of 3 killed by their intended tests | `tests/review_mutants_result_increment_11a_d186.md`, `..._d186b.md` |
| `a32291a` | the whole suite | 973 tests OK | `.dev/logs/wt11a_unix10.log` |
| `8ea7507` | the affected modules (eight modules) | 302 tests OK | `.dev/logs/i11r_d186d_mod.log` |
| `8ea7507` | 17 targeted mutants of D-186, D-187 and the second round | 17 of 17 killed by their intended tests | `tests/review_mutants_result_increment_11a_d186c.md` |
| `8ea7507` | the whole suite | 977 tests OK | `.dev/logs/wt11a_unix11.log` |
| (pinned tokenizer) | one-item answer measured field by field, one scope | JSON about 1,782, text 193 reference tokens | `.dev/logs/i11r_measure.log` |

## 6. What to falsify, and the output

1. **The package.**
   - Do the change maps replay byte for byte against their predecessors?
   - Do the candidates realize D-186 to D-190 without widening them, and do they repair SC-P52-01, SC-D186R-A and P52-1 to P52-13?
   - Is the core delta coherent with core 6.29's other clauses, with annex 6.28 and with D1 F-46?
   - Do D2 1.13's method rules (§7.2–§7.4, §10.1, §10.7) still hold with `G`?
   - Does the evidence discriminate each new clause?
   - Raise a SERIOUS CHALLENGE for anything materially false, contradictory or unrealizable, routed to its owner.
2. **Your round three's findings:** re-test F-I11AR3-01 and -02 and the owner-ruled F-I11AR2-03 and -05 against the tip.
3. **The implementation.** Falsify memory-text counting, the three bounds and their agreement between `accept` and delivery, the recovery's choices, the per-scope limit, envelope sizes under 256 with the new fields, the terminal window and its re-issue, the migration, and confidentiality across hidden records. Then the tests and mutants.

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Four (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- dispositions of your round-three findings and of the Claude reviews' blocking findings;
- new findings, each with severity, location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (A) PASS or NO-PASS for the package (core 6.30, D2 1.13, D4 0.53, evidence 1.55), as fit to put to the owner for ratification;
  - (B) PASS or NO-PASS for increment 11a within its stated scope, under that package.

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
| `workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` | Owner decisions D-186 to D-190 |
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | Owner questions 16 |
| `workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` | Owner questions 17 |
| `workplans/active/UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` | Owner questions 18 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md` | `ced325b6158cad8cc2d284d2bb70c512d50b1c3a21cb1841802a1afb73431ee5` | Your round-three review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review.md` | `cfaebc173ad6203c6eb379703cab8664c3a3f3f8803cfacd694e5b520f077b3c` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review_Addendum.md` | `c71622f87994e616b76d9e557cfb2fd71db6a26f158b523c22af0951d096f8c2` | Claude review (not independent) |
| `workplans/active/UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` | `6b046310b1669d5bf1fe634b16b85f4f3575fecd809b9774e0e753a05ec8b9c0` | Claude review (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md` | `e6770f68ca6af311f058ce0010f0ec6f6ee88cf5727cfa013e99b3ddb24f3cfe` | Claude review (not independent) |
| `.dev/wt11a/src/upms/README.md` | `6cb43df60d1b00ff12397dd14b0a8dd0751e3e1bf69a4fc6d1768fd6c503e9ff` | Subject (changed) |
| `.dev/wt11a/src/upms/db/migrate.py` | `2c091c947b2b799404e1b5d79791c4f21ad6329c3b6fc516ed26a86998daf70d` | Subject (changed) |
| `.dev/wt11a/src/upms/db/migrations/0023_structure_size.sql` | `891fc9fdec23ae30bed2a0f9ad6591d563b7d0e6c6d8d265190089b3f187bd7c` | Subject (new) |
| `.dev/wt11a/src/upms/delivery.py` | `afce0931d00f05b614bb7f84a585ca299338b87ebe1fd13841580edeaace01c4` | Subject (changed) |
| `.dev/wt11a/src/upms/reads.py` | `e55e0da72974b0ac948527afd7d0ae03ed3b3a9476ac5198ec0eb88cf3e734ab` | Subject (changed) |
| `.dev/wt11a/src/upms/release.py` | `b24500d0d427302921d4347a9f8c4754a5fc416bcbd16f8a2ea9f33324bfa80c` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `ac02b442053251ae9b079c61433f68869045c0f5259f390bf8006ff43138b4b4` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `d15a42c47a6b9d97e4e73366121ad8820986f4b0aec7ecaa1b5cb0bbea0b8a5b` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `be73fb1173b512b4d828fd08876cadf1d7e795b2949e714311ef9e5cf2bc1f7c` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_d186.md` | `d4055b289b2971ac2ad16ba46ed9131e65a1825a6a3a50ee383b6116c6596731` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_d186b.md` | `a1d0f73d47d93f84978ce4845e75cefbd0841237f367f880e66f3cc3b9835613` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_d186c.md` | `e24c54a9091192ecea32bf4b14d9ec5bc5a41eaadd36fafba1d6f006ee036e9d` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r16.md` | `3b2ad7480bcd6b70366f7932e997ba6c369445831b4d1cee2e3f0c59ff1e0235` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r16b.md` | `d2e89e34124eb8ed422794b65e106787abf1aac4134d0b0238676f6f809d706f` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r17.md` | `d7e4ce70c6c3da754a6184ce195eb70c7f7e3306171209f400208a4c34443d03` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r18.md` | `ed39bd870774f6185dea2ee08a4d695e4dce3ceb015db1955b7cc21d4dcaa075` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a.py` | `56c36130311e2689a8202440ce72b6802e58d3476e6e914d318f164719af0a69` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `95c78ee036dc5e57bdac7702d58d328f9f81a49b1b2154f31f31fe96021d0791` | Subject (changed) |
| `.dev/logs/wt11a_unix9.log` | `1d88fcd0f0d87785751ed13c716c603c6ac18903c8e360cd926b4a9fbb0052e3` | Evidence |
| `.dev/logs/i11r_d186b_mod.log` | `279d567765314e0d073ba794bc3caf1c4583ba874c8f909cf1357ea92f3d3e08` | Evidence |
| `.dev/logs/wt11a_unix10.log` | `62ff30d870528b3903329385fefb6d7055b74c76af09fc064804b44403d85f4e` | Evidence |
| `.dev/logs/i11r_d186d_mod.log` | `b42ecdc273db0823c04544640c8ffdf4601b90c5f79d792fb9269f69b0a482e1` | Evidence |
| `.dev/logs/wt11a_unix11.log` | `3b3ef5433e784d7254ec218ee4b6d4ef39cf2f46596cf3bc0658b13201c3b415` | Evidence |
| `.dev/logs/i11r_measure.log` | `1562a147bbb9f82cb73ee3f70b723a0cf76334bfc28619752b1ef6f059995d4e` | Evidence |
