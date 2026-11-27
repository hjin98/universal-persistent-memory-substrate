# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Two)

26 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-one repairs of increment 11a and decide as stated in §5.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. Claude wrote these repairs; **your review is the independent one.**

## 1. What changed

**Your round-one review was NO-PASS:** eleven findings and three SERIOUS CHALLENGES. The repairs are in `69551a3` on branch `upms-increment-11a` (`.dev/wt11a`). `f362b02` then adds only 10b's closing-evidence files, cherry-picked from `07af29c`. **The subject diff is `9163df5..`f362b02``.**

**Per finding:**

- **F-I11A-01, the configuration.**
  - Configuration 2 is now embedding 2, ordering 1, guidance, as D4 §9.7 item 6 binds it.
  - Ordering version 2 serves only when the instance names it in `retrieval_ordering`, for evaluation, and every plan records it.
  - `IndexJobs.served` carries the served embedding version into scheduling (A work entries now carry `embedding_version`), building and status. `similarity.ready_scopes` takes a version.
- **F-I11A-02 and F-I11A-03, the caps.** One checkpoint, the work budget and then the candidate cap, now runs inside the E1 scan (before every span and segment), inside E2 lookups, in the ranking statistics and in the vector scan.
  - On reaching either, the work stops with what was checked; the rest is reported unevaluated with that reason.
  - The candidate cap resumes by window over the deterministic discovery order. A window's continuation carries a digest of the candidates already answered, so a changed history is refused.
- **F-I11A-04, page size.** At most `min(page_size, 5)` places go to proposals, and the exact allowance is never negative.
- **F-I11A-05, suppression.** `current_state` and `task_continuation` run on the proactive route, the existing eligibility owner, so suppressed records leave them. The explicit-recall intents return them labeled.
- **F-I11A-06, coordination records.** They are a population of their own: readable, active, and narrowed by the filters. Their key labels, identifier and value are matched canonically, and they are reached by revision or key identifier. Status comes from the coordination row, which closing updates.
- **F-I11A-07, source classes.** The canonical classes `A`, `R`, `X`, `C`, `M`.
- **F-I11A-08, continuations.**
  - A continuation answers from the plan's original snapshot position, with current eligibility revalidated.
  - `min_position` is checked on every path. A floor beyond a continuation's snapshot is refused with `position_unsatisfied{reason: restart_required}`.
- **F-I11A-09, coverage.**
  - A similarity route that did not run is a skipped part and appears in the text.
  - Unembedded spans of the served version are counted whatever the route did.
  - Quantities not established are `not_evaluated`.
  - Unavailable parts and coordination records are counted.
  - `index_watermarks` carries opaque per-scope, per-tier watermark tokens.
- **F-I11A-10, proposals.** They are built through the common item fields, and their text cites attribution and spans.
- **F-I11A-11, the compiler.**
  - "this session" resolves.
  - A unit with no lexical character is left out of natural text.
  - Formula terms are compiled where they stand and refused with their position.
  - Every exact predicate is compiled before the plan is recorded.
  - One point in your counterexample did not reproduce: `!!!` is a legal term, through the fallback trigram stream. The test uses an em dash, which no analyzer can take.
- **SC-I11A-02, absence.** The strict reading now applies until the owner rules. Absence also needs the similarity tier evaluated: a bound model, a ready served A tier in every scope, and the query embedding computed.
- **SC-I11A-01 and SC-I11A-03.** Both are recorded as owner questions, and readings I-201 and I-206 now say so. No implementation change.

**Readings** I-200 to I-206 are revised and I-207 to I-209 added: candidate windows, coordination records, and the limits left for later.

**Tests:** `RepairsOne` and `RepairsSimilarity`, a configuration-2 test through the ordinary scheduler and worker, an incomplete-structural-route absence test, and the I-203 Chinese-query regression. T143 moved to `SimilaritySearch` because absence now needs a built A tier.

**Mutants:** 28 `c11a`.
- `c11a_budget_skip_unreported` was removed as equivalent: the in-route checkpoint now reports the same skip.
- Four were re-anchored. The absence mutant now targets exact completeness through the new structural-route test.

## 2. Results so far

- **11a's tests** at `69551a3`'s tree: `tests.test_increment11a` and `tests.test_increment11a_db`: 28 tests, OK (`.dev/logs/wt11a_t4.log`), with the pinned tokenizer bound.
- **The whole suite alone at `f362b02`, then all 28 `c11a` mutants** (class-scoped, model and pinned tokenizer bound): running at the time of this request; their results will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c11a` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt11a/`, at `f362b02`.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` | First-round request (scope, authority) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` | `118a57bdbd0b5f57c96577809ad0b3e73c5f83d89465d6d28c02e0676103450a` | Your first-round review |
| `.dev/wip/i11/design.md` | `d3e56ef72b464b2d7315f76fde975cb3a44c67e4c1e366f30ce3e327dc01b299` | Claude's 11a design note (untracked) |
| `.dev/wip/i11/evidence_digest.md` | `a90bdba6a3620299501b933e2b0560fcbf2b16da8cf8ad81aad2351159378a80` | A Claude subagent's evidence digest for increment 11 (untracked; not authority) |
| `.dev/wt11a/src/upms/README.md` | `22832876ee2a7d6ce73943eda2960fc40424e3b78f2e1be90221ca6c1c4bd402` | Subject (changed) |
| `.dev/wt11a/src/upms/config.py` | `62e3c2ab4e0e6ca237c181fde29c8719b45995dc268634abb1a7d91cb11e2887` | Subject (changed) |
| `.dev/wt11a/src/upms/daemon.py` | `aaeb26f27163ae304cd79b267f3e2b2099f7ee2d22cd7e38e537951a7003c912` | Subject (changed) |
| `.dev/wt11a/src/upms/e2.py` | `869873d97dccb89a819175b76c3ddfc004cfe25bf47035301778218d3918925e` | Subject (changed) |
| `.dev/wt11a/src/upms/index.py` | `f5bf6d2df864de04d242bc6224129e22402582fc577df9518d28f73fb79817b4` | Subject (changed) |
| `.dev/wt11a/src/upms/index_jobs.py` | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `7ed495e881c82c5202afe9a9b3e65d903b4780699435dbf8f8b95aa06586abeb` | Subject (changed) |
| `.dev/wt11a/src/upms/similarity.py` | `a59ac5d2c8145ae57618c960f63399474c66b04cc12430f41098fe48eb1159e8` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `44a071bd51b37b565940383fc8b3595c94d16f7f520c2a303019e5a06fe3e6e6` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `de1f6272eea8106290382d65a5fc4bcedb9e91b7fb545ce8ab8dcc86005c607a` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard1.md` | `624d4b867fa001e576b6b95a0d2699161f521b2b0ea353163e65bceed85763ae` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard2.md` | `bb67692fb8bbdd572be2dfe5e4b38e08227f5d4c67a1e6a67a6a4fff13d886e8` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard3.md` | `be48db26f9d2711d74225987cd2ceccf6ed9e3653ad917a991db2371de46b5aa` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard4.md` | `87960ccd7edbc5c2467f2ab914b43cf037d4bd47327a49a32434fedc5cb57b66` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard5.md` | `b6e71251e5189287b8c76e6becbb6ea3e16e478a2a5e2c07fe2f5e99846f7156` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard6.md` | `64157cc00fc00b47d278b59463da8f1c42c06cc663f966b0ed8ae168cfbea370` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a.py` | `42fc62e6032bbd469f380dddf6d2945230fac77380b75dc50701f5f0f9236c83` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `a6f44540784ca5b1667dafb33e251733115776bbfc870b171df803d9f9748832` | Subject (changed) |
| `.dev/wt11a/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | Context (unchanged in 11a) |
| `.dev/wt11a/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` | Context (unchanged in 11a) |
| `.dev/wt11a/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in 11a) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Each finding.** Is it repaired, against your own counterexample and its neighbors?
2. **The checkpoint.** Can work still continue past the deadline in any owner: population construction, E1, E2, statistics, coordination or vectors? Is what was checked kept, and the rest reported?
3. **Candidate windows.** Is every candidate reachable exactly once? Is the discovery order deterministic under the bound snapshot? Does the digest catch a changed history? Can a window's cut ever happen without the cap event?
4. **The coordination population.** Does it respect eligibility, suppression by intent and the filters? Does it leak anything through its text matching?
5. **The served-version binding.** Does it hold through scheduling, building, status and search, and in a mixed instance?
6. **The strict absence reading.** Is it implemented as stated?
7. **Regressions** elsewhere, including `index`, `e2`, `index_jobs`, `similarity`, `config` and `daemon`, which these repairs touch.
8. **Tests and mutants.** Do they test what they claim?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-one finding and challenge;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 11a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
