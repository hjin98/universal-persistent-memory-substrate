# UPMS Owner Ratification of D4 0.60 and Evidence 1.62, and Ruling on SC-11B-01 (D-195, D-196), 29 November 2026

29 November 2026 · ratified and ruled by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification and ruling.** Astra's round four recommended PASS for D4 0.60 and evidence 1.62 as fit for ratification. The author then put two questions in Owner Questions 21 (`UPMS_Owner_Questions_21_2026-11-29.md`, `770cd2665dcd5f3bb5f98baeb2ce195562f1312b20f79317fec4e6ef75099fe7`):
- §1: ratify D4 0.60 and evidence 1.62;
- §2: rule on SC-11B-01, options (a), (b) or (c).

Claude asked in the Code tab: "How do you rule on OQ21 §1 (ratify) and §2 (SC-11B-01)?" The owner answered **"Ratify; SC-11B-01 (a)"** (29 November 2026). That answers §1 and §2. Set 21 §3, 11b's acceptance, was not asked and is not decided.

## 1. D-195: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` | `e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.58 (`e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` | `f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0` | Accepted executable evidence specification, replacing evidence 1.60 (`53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2`). Its retrieval bench plan is still 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`). |

Unchanged and still accepted-current under D-191 and the earlier records: D1 1.22, D2 1.14, core 6.30 with annexes 6.28 and 6.7, profile 0.60 and the host-check files.

**Changes.** The change maps quote every edit. Astra replayed each transition byte for byte in her rounds three and four.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59_Change_History.md` | `a5450dcacdc09ff33a33c159b858d7d63435ac44350978bd6999358b46f44bad` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60_Change_History.md` | `33f6eef55577d35a1dcc535316a68f4c71e15467c9e974d1ecb7e8f476b56c28` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61_Change_History.md` | `fe0966e8093f59642db70f5166f39ec456632cc80b83458346ad4900c8216e96` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62_Change_History.md` | `372eb5ceedf0033ac810f4033754d14ac33a8edcb5fc0d0ecfef57e09d3fef31` |

**What the texts realize.** Owner decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`, `21594763d9b53333316278093a5fff9e2b5a7a8a21a3855fa6e9b3c0eacff8f5`):
- **D-193:**
  - `discover` takes `plan_ref` and re-issues a recorded plan by reference;
  - its recovery, when no cell fits, is that re-issue;
  - reading R-38 and R-37's `discover` envelope state it.
- **D-194:**
  - a request's filters, in their normalized JSON, are at most 256 reference tokens of the pinned tokenizer;
  - a stored plan's filters are judged again on continuation and re-issue;
  - every `discover` call an operation offers on filters is offered only within the bound;
  - R-33's stated limit for `discover` changes accordingly.
- **In the evidence:** case Q3-8 (a) to (h) with its mutants, rows C-10.7-6 to -8, and C-10.3-21 extended.

**What ratification covers.**
- **The texts as written, with their own qualifiers.** The 256-token filter bound is bound now as the texts' initial default. Changing it needs a revision.
- **The Status lines still read "PROPOSED".** This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.60, and evidence for it is judged under evidence 1.62.

## 2. D-196: SC-11B-01, option (a)

**Ruling:** set 21 §2 option (a): "Revise D4 §10.7: no similarity proposals without query text, stated as not evaluated; hub orientation through `get_overview`."

**What follows.**
- **D4 §10.7 is to state:**
  - `discover` serves no similarity proposals. A proposal is defined only against a query vector (§10.3 items 4–5), and `discover` carries no query text.
  - The answer states similarity as `not_evaluated` with reason `no_query_text`, and lists no proposal.
  - `discover` does not compute hub orientation. `get_overview` (§11.1) serves it, and the `discover` answer names it, labeled as the hub orientation, beside the counts.
- **Evidence 1.63 is to state it in X31(n), C-10.7-3 and T159,** replacing "at most 5 proposals, labeled".
- **The D3 reading this implies is the owner's.** Annex R14 item 1 (annex 6.28, `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda`, unchanged) says that "hub orientation and a small sample of similarity proposals are added, labeled". For Slice 1a-core the ruling reads that item as follows:
  - **The sample.** Without query text, the sample is empty and stated as not evaluated.
  - **Hub orientation.** It is added to the broad step by naming `get_overview`, labeled; `discover` does not recompute it.
  - **The annex text stays as it is.** A later annex revision is to state this reading. It is carried as documentary debt, beside F-D122-01, F625-01, F629-01 and F-D451-01.
- **Claude's reading of "through `get_overview`", for Astra's review:** the `discover` answer carries a labeled pointer to `upms_get_overview` in its structure part and its text rendering. It is not an offered next call, so the envelope is unchanged.
- **A query-less sample is not designed.** Option (b), a query-less sample, would need its own design, review and owner decision, so D4 0.61 adds it as a reopen trigger.

**What this does not do.** D-196 rules on direction; it changes no accepted text. D4 0.61 and evidence 1.63, which are to state it, bind only after independent falsification and an owner ratification record that binds them by hash (AGENTS.md).

## 3. Evidence the owner relied on

**Independent reviews.** These are by Astra (GPT-6-based Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_Review_Request_D4_0_59_Evidence_1_61_Increment_11b_Independent_3.md` | `4c70d42371258d2844fab0e31a278fd4cb52eadd59d8786a842910f0258e67ca` | Request for round three |
| `UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md` | `cc7ca8295dc35aee966784590f96ff44698f8cc947a1c8e7384fd70655f752e0` | NO-PASS, NO-PASS (F-I11BR3-01 to -04, repaired) |
| `UPMS_Review_Request_D4_0_60_Evidence_1_62_Increment_11b_Independent_4.md` | `e015e874102896246036db6c6e956aca1d5cc3902d1ed9a277adade793b8c8cf` | Request for round four |
| `UPMS_D4_0_60_Evidence_1_62_Increment_11b_Independent_4_Astra_Review.md` | `8784eeaa44a1188c40a2924cde34643428d32662065b2e6b6e2c0b8f5f76e933` | **(a) PASS** (fit for ratification); (b) NO-PASS for 11b at `20ec19f`, pending a finished suite, SC-11B-01 and ratification. No new SERIOUS CHALLENGE; one Low finding, F-I11BR4-01, repaired at `90ad9e3` |

**The author's runs on increment 11b**, which Astra has not rerun:
- the whole suite at `20ec19f`: 1,043 tests OK, with no leaked directories (`.dev/logs/wt11b_a3_unix.log`);
- the 11b module at `90ad9e3`: 56 tests OK;
- 14 of 14 targeted mutants killed.

**Round four's own limits:**
- **Unexamined:** full regression and mutation reruns, production performance, retrieval quality and assembled gate qualification.
- **No empirical scientific or retrieval-quality finding is claimed.**

## 4. What this does not decide

- **Increment 11b is not accepted.** Its acceptance follows D4 0.61, evidence 1.63, their review by Astra and the owner's ruling.
- **Owner Questions 19 §3 stays open:** the routed recovery defects of other operations. C-10.3-22 stays `partial`.
- **Owner Questions 16 §8 and §11 stay open:**
  - SC-I11A-01 to 03;
  - the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:**
  - any later increment;
  - the assembled contract cases;
  - Gate 1a-core;
  - deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Unchanged:**
  - D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7;
  - bench plan 1.2, profile 0.60 and the host-check files;
  - owner decisions D-1 to D-194.
