# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Two, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record

**Please review the round-one repairs of increment 11a and decide as stated in §5.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. Claude wrote these repairs. Review them as if you had not seen them, and falsify rather than confirm.

## 1. What changed

**Your round-one review was NO-PASS:** eleven findings and three SERIOUS CHALLENGES. The repairs are in `69551a3` on branch `upms-increment-11a` (`.dev/wt11a`). `f362b02` then adds only 10b's closing-evidence files, cherry-picked from `07af29c`. **The subject diff is `9163df5..`596a818``.**

**A second commit, `596a818`, before this review.** While Codex was at its usage limit, a Claude subagent read the round-one repair diff. It is not independent review; it was a bug hunt to save your budget. Claude fixed what it found:
- **H1, candidate counting.** The candidate checkpoint counted matched spans, not distinct new candidates. Windows are now offsets carried by the continuation.
- **H2, proposals across windows.** Similarity proposals are served with the first window only, and a candidate of a later window is never a proposal.
- **H3, ranking under the cap.** The cap had switched off ranking statistics. They now stop for the work budget only.
- **M1, discovery order.** It followed the segment layout; it now follows the population order.
- **M2, rework past the budget.** A continuation that cannot redo its earlier windows within the budget is refused with `processing_deferred{reason: continuation_rework}`.
- **M3, coordination stops.** A budget stop in the coordination scan is now an event.
- **M4, budget checks.** Budget checks were added while fixing the population, per identifier and per A segment. Scopes not reached are named.
- **M5, the served version.** `upmsd` registers its served embedding version per tenant, for status, `expand` and restore coverage.
- **L1 and L2, smaller fixes.** Unembedded spans now include `a_unprocessed` exclusions, and a stop's reason is never hidden.
- **The A tier over unpopulated scopes** now names them instead of claiming to be evaluated.

New tests are in `RepairsTwo`, `RepairsTwoSimilarity` and `ConfigurationTwo`, bringing the total to 36 `c11a` mutants. M1 and M3 have no discriminating test yet; they are stated as limits in `tests/README.md`.

**A fixture change to scrutinize.** `SearchCase` gives every test a 60 s work budget. Under machine load, a complete answer could otherwise become budget-limited and fail an ordering assertion; this was seen once. The budget tests set their own budgets.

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

**Mutants:** 28 `c11a` after the first commit, 36 after the second.
- `c11a_budget_skip_unreported` was removed as equivalent: the in-route checkpoint now reports the same skip.
- Four were re-anchored. The absence mutant now targets exact completeness through the new structural-route test.

## 2. Results so far

- **11a's tests** at `596a818`: running at the time of this request (`.dev/logs/wt11a_t8.log`).
- **The whole suite alone at `596a818`, then all 36 `c11a` mutants** (class-scoped, model and pinned tokenizer bound): running at the time of this request; results will be recorded with the review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c11a` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt11a/`, at `596a818`.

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
| `.dev/wt11a/src/upms/README.md` | `c8839225ad8abeb3dd76c5dd47de2b34fbab4f52c8923bbc8da8f6308b86b87e` | Subject (changed) |
| `.dev/wt11a/src/upms/config.py` | `62e3c2ab4e0e6ca237c181fde29c8719b45995dc268634abb1a7d91cb11e2887` | Subject (changed) |
| `.dev/wt11a/src/upms/daemon.py` | `9e57b6e4324496a3298ea1f9beeb3e5e86b9309edbeeb205bc8a32ff4399c99b` | Subject (changed) |
| `.dev/wt11a/src/upms/e2.py` | `7a8c346f00670fb0bc130fcbdc9e4970d1b1c1559dbd868236f4fe5e859afae3` | Subject (changed) |
| `.dev/wt11a/src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` | Subject (changed) |
| `.dev/wt11a/src/upms/index.py` | `734bf42635ddeecceb545ce6c3e39a12371753c319d50d4a1758a233ab4dfa0d` | Subject (changed) |
| `.dev/wt11a/src/upms/index_jobs.py` | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` | Subject (changed) |
| `.dev/wt11a/src/upms/reads.py` | `3b1b76d5b86abf6f6b0e57a6a39e1ed8c8cd793398b52f9f5fd5bef2722802cd` | Subject (changed) |
| `.dev/wt11a/src/upms/restore.py` | `96560e79b8c869336037b7078a73e39089291aa8e096e78352df0c87cd349841` | Subject (changed) |
| `.dev/wt11a/src/upms/restore_coverage.py` | `d8fcc4dacbdc349dbd30d007106dc715f754b952a995ea264dcd7b651625e6df` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `4d4f9bc50e1f3122d1ca6338810ab11ded20fc96cc740ef7d35c210bf5de6a3c` | Subject (changed) |
| `.dev/wt11a/src/upms/similarity.py` | `a59ac5d2c8145ae57618c960f63399474c66b04cc12430f41098fe48eb1159e8` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `1583d4a0b231b9430f83a2c667868d3db150b108f6c848448e1eb3d5b46601e3` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `7efa7541b14023bc3286994d2d6d782da910b8d002c82458cdf7c3ee740e48e9` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard1.md` | `624d4b867fa001e576b6b95a0d2699161f521b2b0ea353163e65bceed85763ae` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard2.md` | `bb67692fb8bbdd572be2dfe5e4b38e08227f5d4c67a1e6a67a6a4fff13d886e8` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard3.md` | `be48db26f9d2711d74225987cd2ceccf6ed9e3653ad917a991db2371de46b5aa` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard4.md` | `87960ccd7edbc5c2467f2ab914b43cf037d4bd47327a49a32434fedc5cb57b66` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard5.md` | `b6e71251e5189287b8c76e6becbb6ea3e16e478a2a5e2c07fe2f5e99846f7156` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard6.md` | `64157cc00fc00b47d278b59463da8f1c42c06cc663f966b0ed8ae168cfbea370` | Subject (new) |
| `.dev/wt11a/tests/test_increment11a.py` | `42fc62e6032bbd469f380dddf6d2945230fac77380b75dc50701f5f0f9236c83` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `a440c7fdedc4347cdd048c23c69f8236698eea16af8a12f1ddcd8e3b62057c2a` | Subject (changed) |
| `.dev/wt11a/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` | Context (unchanged in 11a) |
| `.dev/wt11a/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` | Context (unchanged in 11a) |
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

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-one finding and challenge;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
