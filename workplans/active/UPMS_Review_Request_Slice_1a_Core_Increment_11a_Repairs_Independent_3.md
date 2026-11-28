# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Independent Round Three)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 11a's repairs since your round-two review and decide as stated in §5.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. Your round-two review is `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md` (NO-PASS: F-I11AR2-01 to -05). Claude wrote every repair since; **your review is the independent one.**

## 1. What happened since your round-two review

Claude repaired your five findings, then four rounds of fresh Claude reviewers followed. **None is independent** (AGENTS.md). Their records, in `workplans/active/`:

| Round | Record | Subject | Recommendation | Main findings |
| --- | --- | --- | --- | --- |
| 10 | `UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md` | `649e6b9` (your five repaired) | NO-PASS | SC-R10-A, SC-R10-B; R10-1: the shared deadline let a slow query embedding starve the exact routes |
| 11 | `..._Repairs_11_Claude_Review.md` | `49f9d51` | NO-PASS | R11-1: a window owed proposals past the first cursor proposed exact items of earlier windows |
| 12 | `..._Repairs_12_Claude_Review.md` | `56dbb5a` | NO-PASS | R12-1: the same for identifier-route items; R12-3: a query-vector cache against core §14.2 |
| 13 | `..._Repairs_13_Claude_Review.md` | `a86cd4a` (owed proposals simplified) | PASS, with R13-1 and R13-2 to fix or state | R13-1: a served vector's page replay; R13-2: non-budget vector failures |

Since rounds ten to twelve each found a new defect in owing similarity proposals past the first cursor, `a86cd4a` withdrew that machinery (a proposals-only window, a query-vector cache) rather than repairing it again. `f01af69` repairs round thirteen's findings.

**The subject diff is `acce18d..8a53773`** on branch `upms-increment-11a` (worktree `.dev/wt11a`).

## 2. The design to falsify

Read `src/upms/README.md`: the Execution and Candidate-windows rows, and readings I-204, I-207, I-208 and I-212. In short:
- **Your findings.** The coordination scan checks the deadline once more at its end (F-I11AR2-01). Readable records whose key the reader cannot read are one counted `key_unavailable` part, never silent (-02). A page no item fits offers `upms_search{plan_ref, page_size: 1}` at the smallest class whose content limit holds it, with the measured size (-03, I-212). The query vector is computed inside the window's execution after the exact routes, with what they left of the engine cap (-04). A budget stop while the first block is evaluated halves the first block and continues at the same cursor (token `b`); a stop in the fixed work is not halved (-05).
- **Proposals.** Served by the first window, or, when the cap cut them there, by a shrunk window still at the first cursor (token `q`), where nothing has been released. Past the first cursor no window serves proposals; every later window of a search whose proposal window evaluated no similarity says so (`first_window_unevaluated`, token `x`). A page of a window without a query vector replays that window's reason (token `v`, a closed set); a page of a window whose vector was served recomputes it under the cap.

## 3. Stated limits, owner questions and serious challenges

`workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` routes them: SC-R10-A (orientation cannot be realized under the content/envelope split; measured sizes), the `plan_ref` re-issue and the optional `query_text`, the terminal window when one group or the fixed work exhausts the cap, SC-R10-B (does the engine cap cover query inference, per build or per request), and the merge of 11a into 11b. **Its §5 and §7 describe a query-vector cache and a proposals-only window that `a86cd4a` withdrew;** the code and README at the tip govern. Owner Questions 16 (`..._16_2026-11-27.md`) still holds SC-I11A-01 to -03 and the §11 reading of core §7.4.

## 4. Evidence

All runs are Claude's (the author's), on Unix sockets with the model and the pinned tokenizer bound. Re-run what you rely on.

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `a86cd4a` | 11a modules (`tests.test_increment11a`, `tests.test_increment11a_db`) | 184 tests OK | `.dev/logs/i11r_r13_mod.log` |
| `a86cd4a` | targeted mutants (round thirteen) | 20 of 20 killed by their intended tests | `tests/review_mutants_result_increment_11a_r13.md` |
| `f01af69` | the whole suite (the control for the shards below) | 957 tests OK | `.dev/logs/wt11a_unix8.log` |
| `f01af69` | every `c11a_` mutant, four shards | 72 of 74 killed by their intended tests; one incidental (`c11a_r5_block_boundary_clamp`, killed only by a neighbouring test), one survivor (`c11a_r7_hidden_count`) | `tests/review_mutants_result_increment_11a_r14_shard1-4.md` |
| `8a53773` | the strengthened R4-1 test, at the tip and against `c11a_r5_block_boundary_clamp` | OK at the tip; fails against the mutant (killed) | `.dev/logs/i11r_r15_tip.log`, `.dev/logs/i11r_r15_clamp.log` |

The two not killed at `f01af69` are dispositioned at the tip (`tests/README.md`, the round-fourteen note). `c11a_r7_hidden_count` is moved to `EQUIVALENT` with its argument: since the F-I11AR2-01 end check, a stop at a hidden row answers as a stop at the next readable row or at the end. **Please falsify that equivalence.** `c11a_r5_block_boundary_clamp`'s intended test now requires the first window to release the groups decided before the first undecided key. The commits after `f01af69` change only tests and the mutant list, not `src`.

## 5. What to falsify, and the output

1. Re-test F-I11AR2-01 to -05 against the tip, with your round-two counterexamples.
2. Falsify the proposal rule: any proposal served twice or by a window past the first cursor, any exact item (member or identifier route) proposed, any wrong similarity state on a window or page.
3. Falsify the windows: any key skipped or released twice, any chain that does not end, any dishonest total or absence, any cap or budget overrun the readings do not state; and the continuation token's fields and validation.
4. Falsify confidentiality: any field of a `search` answer that differs between two worlds differing only by records hidden from the reader, at the same stop point.
5. Judge the stated limits and the routed owner items: acceptable limits, or blockers of the implementation?
6. Check the tests and mutants (`tests/README.md`, the 11a sections) and the evidence above.

## 6. Files

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted annex 6.28 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Accepted D1 1.22 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` | First-round request (scope, authority) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` | `118a57bdbd0b5f57c96577809ad0b3e73c5f83d89465d6d28c02e0676103450a` | Your first-round review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md` | `ff06b9a0b2890908ac997d619220325d3a2de5a00d545f3eb3326cd0c044d4fc` | Your round-two review |
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | Owner questions 16 |
| `workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` | Owner questions 17 (routed challenges) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md` | `070857940604d07ff78fea79694d6f8a340c57b22c4df2d13a011ad62667df18` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_11_Claude_Review.md` | `5024f1bb65982f5e26f64dc16b33977d8f23424e16601dd286a31175a7037ea1` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_12_Claude_Review.md` | `4910b338060f300c86a1fabe1488817f7828b5f6d86cb424b80eb97a48673a42` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_13_Claude_Review.md` | `caf9fae104e091fe3f6a05a4677038b36420ae4ddba8681bbb6f13987d2688e3` | Claude review round (not independent) |
| `.dev/wt11a/src/upms/README.md` | `220d89589b3cb56d6c52985a165b2ed2045dd88bec2c908b8051d072b5a8cb9d` | Subject (changed) |
| `.dev/wt11a/src/upms/embedding.py` | `69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c` | Subject (changed) |
| `.dev/wt11a/src/upms/mcp.py` | `dc84ddf042839cd71ad670e57412da0fe55d7328114eae1ee0afe708455b1197` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `312f9867cb9e697a378ca42a1e186250285e7957016724dc03da7c7e572bcf53` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `3b7cf8940122d5268499de4c513b41f9bb30001c8156976575737c594bcbc6f4` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `c87d30942cf5d675fbdc2f8d2ca0deadfe527ae4d93f28da9296646791d0588f` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r10.md` | `ad32bab2faddc441925cbf2bf7545cdffae00f991f2267eaa40f869db6115f9c` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r11.md` | `4250ce62ea5bdc4220306e557e49cb73df45abbeb330160902835c0b8c104c82` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r12.md` | `7fec126167d03b89188a7c92a12ad5c18f697948587dca1e62c18228a61b6ee1` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r13.md` | `3b9afc80c28124b0c0b87b966db35fd426dce63f60af730bb550bceb534e7548` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r14_shard1.md` | `9a94ba32323bfcdceecd78df07687135c4fd8c3c6c96662b9728245b9c05e483` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r14_shard2.md` | `7eacacf18087c559b676cc85eed05d08926672c09d386c1d8127e7df7dcf606f` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r14_shard3.md` | `b338c91c184cab333d756c9e15f68b997794701247424ced8e560372a1305c49` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r14_shard4.md` | `791df270479dd6d4205318f849e8742e6cbe96650df0d6ebd68282af9141c3b8` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a.py` | `968aaaf2189ae2bcdb04887cbc92d379fea498600a6cbb4118b82d7745270837` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `9ce02f555bdd4cff70d2ae35113c56c7ada97e0effecb90a0846ebd14ca9a8f7` | Subject (changed) |
| `.dev/logs/i11r_r13_mod.log` | `6b860047f65f502df9da9e0fb87bbba40e33a49dd96ab25fb2f9d2c4067631c3` | Evidence |
| `.dev/logs/wt11a_unix8.log` | `146fc7b0afea0fb5bebeb786aeae976cabb89685ee28ec0c5f01be2f34f64e22` | Evidence |
| `.dev/logs/i11r_r15_tip.log` | `f953c127e55cfc4a5c9e9f96b6936aedf61dcf83c5098b0d6db44b155f680847` | Evidence |
| `.dev/logs/i11r_r15_clamp.log` | `4524e107320eabc329e46c3ec92bc0d51b03a72365eac56458f47a6ce8007c0b` | Evidence |
| `.dev/logs/m11a14_s1.log` | `329b070de3a4142afca00523ea1bb086e2f91d73118565ede79686011458a261` | Evidence |
| `.dev/logs/m11a14_s2.log` | `17bb3c0a89ba3faf4454be710f8bde576e8b7f5238245dfd46993e0fe2d4f767` | Evidence |
| `.dev/logs/m11a14_s3.log` | `34ffc261bab90233d58c7c5635f72d1bf81f173d9e6133afaf8a9b779dc5c19b` | Evidence |
| `.dev/logs/m11a14_s4.log` | `a9791d190cbed8cb14819a0f193df9fea43c02a9ad64598aadc4555d45651346` | Evidence |

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11a Repairs Review, Independent Round Three (Astra)`, with: your model and harness; files read with SHA-256; any SERIOUS CHALLENGE; a disposition of F-I11AR2-01 to -05 and of the Claude rounds' blocking findings; new findings with severity, location, a concrete counterexample and a bounded repair; and a recommendation, **PASS or NO-PASS for increment 11a within its stated scope**. Also answer: your material findings (or none); whether you produced, ran or reviewed realized results, with your null envelope; whether you evaluated more than one variant; and what you searched for recorded tensions against the relied-on D1 and D2 authority.
