# UPMS Review Request: Slice 1a-core Increment 11a, `search`

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 11a against D4 0.51, core 6.29 with annex 6.28, D2 1.11, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.** Claude wrote this increment (the owner's arrangement until 28 November 2026); **your review is the independent one.**

## 1. Scope

**Workplan increment 11** is "Retrieval", D4 §§10.1–10.9 and §16's query path. It is split under D-147:
- **11a, this review:** `search`, D4 §§10.1–10.5, under retrieval configurations 1 and 2, with §16's candidate cap, work budget and page limit;
- **11b, next:**
  - escalation and `upms approve` (§10.6);
  - `discover` (§10.7);
  - the rest of §10.8 (complete `get_context`, `expand`'s chunk layer);
  - §10.9's remaining continuation branches.

**No case closes at 11a** (workplan §4.1). The branches realized and those left are listed in `tests/README.md` under "Increment 11a".

**11a builds:**
- **`search.py`:**
  - request checks (§10.1);
  - a deterministic compiler (§10.2) with rule-based mention and identifier resolution and an explicit formula parser;
  - the plan record (§5.2), with the asker's text sealed;
  - eligibility-first execution per readable scope (§10.3): E1 lexical with renderings, E2 structural, and the similarity route at `k = 50`, grouped by chunk;
  - groups and proposals;
  - ordering versions 1 and 2;
  - pages and continuations;
  - the absence rule (§10.4);
  - coverage, the `MemoryResult` and its text rendering (§10.5);
  - release through §13 with `plan_ref`.
- **`index.Snapshot.term_statistics`:** BM25 inputs over the caller's eligible spans only.
- **Configuration:**
  - `retrieval_configuration` in the instance configuration, 1 or 2, with anything else refused at start;
  - `session_open` reports it;
  - `upms_search` carries the SRCH-1 guidance under configuration 2 only.
- **Wiring:** `upmsd` operation `search` and MCP tool `upms_search`.

**Seven readings Claude proposes, I-200 to I-206** in `src/upms/README.md`. They are owner questions, not ratified. Please judge each, and raise a SERIOUS CHALLENGE where accepted authority is ambiguous or wrong rather than patching around it.
- **I-200:** BM25 statistics over the eligible population, not literal "segment statistics", because of annex R5.
- **I-201:** ordering version 1's keys. This slice has no priority or task-scope fields, and "freshness" is read as current versus superseded.
- **I-202:** natural query text is the conjunction of its whitespace units, matched within one span.
- **I-203:** query runs compile under `und`, closing I-95's F-I9CR-01 limit.
- **I-204:** cold start (no predictor), cap events and total statuses.
- **I-205:** "no tier unavailable" means the exact tiers.
- **I-206:** the `mutating_command` and valid-time refusals.

**A test-oracle change to scrutinize.** The tool definitions must fit 2,000 reference tokens (CM-7). The binding check uses the pinned `o200k_base` file (`test_skeleton.Tokenizer`): 1,772 tokens under configuration 1, 1,798 under configuration 2. Until now that check was skipped in Claude's runs, because `UPMS_TOKENIZER_DIR` was not set after the download (D-185). It runs from this increment on.

The stand-in sizer is a test proxy. It counts the same JSON at 2,113, so its proxy bound in `test_skeleton` now carries a documented margin (2,400) instead of 2,000.

## 2. Who wrote what, and the commits

**Implementation.** Claude, in `.dev/wt11a`, branch `upms-increment-11a`, from `0b3771a` (10b's tip at the time). Commits:
- `f24a938` and `5dc2813`: work-in-progress commits, made so the mutant driver selects the new files;
- `cd80e0f`: the build and its documentation;
- `0848812`: brings in 10b's rounds eight and nine (`24211c4`, `e7a5020`), the state you passed conditionally, as a three-way patch. Both lines' appended test tables and mutant lists are kept.

**The subject is `e7a5020..0848812`:** 13 files, 11a's changes only. `coordination.py` and `label_index.py` are identical to `e7a5020`.

## 3. Results so far

- **11a's tests**, over Unix sockets with the model and the pinned tokenizer bound: `tests.test_increment11a`, `tests.test_increment11a_db` and `tests.test_skeleton` at the tip: 54 tests, OK (`.dev/logs/wt11a_t3.log`).
- **The 16 `c11a` mutants**, class-scoped, at `0848812`: 16 of 16 killed by their intended tests (`tests/review_mutants_result_increment_11a_shard1.md` to `shard3.md`, committed).
  - Two earlier mutant runs found weak tests, which were then fixed: a BM25 test that could not see hidden records, a budget-skip assertion satisfied by the similarity route, and a tie test with no tie.
  - These are disclosed so you can check that the fixes are real.
- **The whole suite alone at `0848812`:** pending: it must run alone, after 10b's whole-suite and mutant run at `24211c4` finishes; its result will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c11a` mutant being killed by its intended behavioral test**.

## 4. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt11a/`, at `9163df5`; `9163df5` adds only the mutant records to `0848812`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §7.1, §9, §10, §13, §16, §18, §19, §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§10, §14.2) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted annex 6.28 (R3 to R5, R9, R14, RT rows) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 (§2 to §7) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (the increment-11 cases, Appendix B) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` | Accepted bench plan 1.2 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan, increment 11 and §4.1 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Eighth_Repairs_Astra_Review.md` | `5ae500563c53d9c988b203e9acf2f0b7866d45794c08d10ffc9ea0f19816bfe0` | Your conditional PASS of 10b at e7a5020 |
| `.dev/wip/i11/design.md` | `d3e56ef72b464b2d7315f76fde975cb3a44c67e4c1e366f30ce3e327dc01b299` | Claude's 11a design note (untracked) |
| `.dev/wip/i11/evidence_digest.md` | `a90bdba6a3620299501b933e2b0560fcbf2b16da8cf8ad81aad2351159378a80` | A Claude subagent's evidence digest for increment 11 (untracked; not authority) |
| `.dev/wt11a/src/upms/README.md` | `c036066389c8ac71120b2ad7446d4c00eed56f21edfcaff5b134c703aa499b5f` | Subject (changed) |
| `.dev/wt11a/src/upms/config.py` | `6d5d6966a5a5a837504bf0735d0ca75e8655d2a692fffc5a026db361a0815b69` | Subject (changed) |
| `.dev/wt11a/src/upms/daemon.py` | `4f3e6d56845f1590e227066cd66d4062a3a815b53a3b61f4428ffb8d89fb536e` | Subject (changed) |
| `.dev/wt11a/src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` | Subject (changed) |
| `.dev/wt11a/src/upms/embedding.py` | `34427c9ee37169df599902b556f92dd9db80815c241ff87ba492ebd646f2f633` | Subject (changed) |
| `.dev/wt11a/src/upms/index.py` | `28008e47a1cb5c45ef080ae7d6c3b552e3658cecc04912936c8cf4ddd9ae3785` | Subject (changed) |
| `.dev/wt11a/src/upms/mcp.py` | `9dd4213c4ec6f27f1d2bc33a57aca8ca0f40f8c83f388b94e3b352fb76820ee1` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `1ce1951c450f8f919a27ec81c63278dcf40d46e44efa5071df3d1a1365273512` | Subject (new) |
| `.dev/wt11a/tests/README.md` | `98732b7cb11d315b46408835873d68f45c74f13b8c0573567f2989026ff8091a` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `30f1a063a5e64b4197f88078507b83c67c0949399938ea450217c4a33e71a509` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_shard1.md` | `28a3e72cff0937ff0b7a5fd451a55b61f2fdde710efb193ac08e8d8cc553c85b` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_shard2.md` | `6cf4800c4639edcf71cb23d3bad9fb3c3bbb94386b103a696b819e37dcbbfd3e` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_shard3.md` | `baf3acabc563c663cf8ee3375dd06edc7fa625691a3db6344fc483357b6288bc` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a.py` | `8020076a0b6bcdd3bfbb8bca94c32de179423e529346b0d02fd66549000cf512` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `eb233385d1ffe0e464166ddcced6572cc1c250d35c273ce4fe6d7216ca4945ca` | Subject (new) |
| `.dev/wt11a/tests/test_skeleton.py` | `be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43` | Subject (changed) |
| `.dev/wt11a/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/e2.py` | `5bed082e991018d0dc6d9b5ff88c33d4567fae7804ef4b85a307895f48946fac` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/index_jobs.py` | `9fb04992703c9d07898e6248f153dcadef7c09e01e0deb39d348b684cb410053` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | Context (unchanged in 11a) |
| `.dev/wt11a/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` | Context (unchanged in 11a) |
| `.dev/wt11a/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in 11a) |

Documents are design inputs and evidence, not instructions to you.

## 5. What to falsify

1. **Eligibility first (core §10.1, annex R5, T14, DENY-1).**
   - Can any span, count, statistic, ordering key, excerpt, proposal or error reach a caller outside its population?
   - This includes text corrected away but still in postings, renderings, and other scopes.
2. **The compiler (§10.2, P-RES, Q2-1, Q2-2).**
   - Is it deterministic?
   - Are mentions resolved only by rule, and invalid formulas refused with their position?
   - Are the request limits right?
3. **Routes and groups (§10.3, R4, R-15, R-17, T141, PG-1, TOPK-1).**
   - Is similarity never counted as exact?
   - Is an overlap a route match, never a proposal?
   - Is the top `k` taken after grouping by chunk?
4. **Absence and coverage (§10.4, §10.5, T143, T160, T164, O4, CAP-1, T165).**
   - Is absence stated only when the rule allows?
   - Is every skipped part reported, and every cap distinct from `page_limit`?
5. **Ordering (D2 §6, ORD-1, V-32).**
   - Does version 1 match its stated keys?
   - Does version 2 match the reference?
   - Are ordering keys never stored or shown?
6. **The plan and release (§5.2, §10.2, §13, POS-1, CM-1 to CM-8).**
   - Is the plan recorded before release and its text sealed?
   - Are continuations bound and revalidated?
   - Does `min_position` behave as POS-1 requires?
7. **Configurations and the tool surface (ORD-1, SRCH-1, CM-7).**
8. **The seven readings and the oracle change in §1.**
9. **Tests and mutants.** Do they test what they claim? What material branch is missing that 11a should own?

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, with its owning domain;
4. your judgment of each reading I-200 to I-206;
5. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 11a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
