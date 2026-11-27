# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Independent Round Two)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 11a's repairs since your first review and decide as stated in §5.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. Your first review is `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` (NO-PASS: F-I11A-01 to F-I11A-11 and SC-I11A-01 to -03). Claude wrote every repair since; **your review is the independent one.**

## 1. What happened since your first review

The owner asked for Claude review rounds while the Codex account's usage refreshed. Nine rounds of fresh Claude reviewers followed; **none is independent** (AGENTS.md). Their records, in order, in `workplans/active/`:

| Round | Record | Recommendation | Main findings |
| --- | --- | --- | --- |
| 1 | `UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md` | NO-PASS | N-1 to N-10: windows across segments, the cap on leaves, proposals |
| 3 | `..._Repairs_3_Claude_Review.md` | NO-PASS | R3-1 to R3-10: budget stops and the cursor, carried unknown, rendering keys |
| 4 | `..._Repairs_4_Claude_Review.md` | NO-PASS | R4-1 to R4-8: first-block stops, identifiers, group cuts |
| 5 | `..._Repairs_5_Claude_Review.md` | NO-PASS | R5-1 to R5-6: continuations after unordered stops |
| 6 | `..._Repairs_6_Claude_Review.md` | NO-PASS | R6-1: a hidden-record count; block costs |
| 7 | `..._Repairs_7_Claude_Review.md` | NO-PASS | R7-1: hidden-record presence in a stop part; O-1 |
| 8 | `..._Repairs_8_Claude_Review.md` | NO-PASS | R8-2: a tagged record made its E2 segment unavailable to all readers; the whole suite failed |
| 9 | `..._Repairs_9_Claude_Review.md` | PASS, conditional on the whole suite and mutants (both since met) | R9-1, R9-2 stated as limits |

(Round two's request was `..._Repairs_2.md`; its record is the round-one Claude record above.)

**The subject diff is `9163df5..acce18d`** on branch `upms-increment-11a` (worktree `.dev/wt11a`). It contains your round-one repairs (`69551a3`) and everything after.

## 2. The design to falsify

Read `src/upms/README.md` readings I-104 and I-200 to I-209 at `acce18d`; I-207 states the candidate-window design whole. In short:
- **Candidates and windows.** Keys `(position, group, revision)`, a rendering grouped with its source; key-ordered blocks after a cursor, growing from 256 items to 20,000, never cutting a group; the 200-candidate cap stops generation after the block that reaches it; cuts at group ends; identifiers resolved first; nothing released past the generation frontier.
- **Budget stops.** A window keeps the groups before the smallest key the stop left undecided and resumes there. When its fixed work or first block exhausts the cap, the window keeps what it found up to the cap, names what it trimmed and offers no window continuation (a stated limit and an owner question, below).
- **Totals.** `lower_bound` under a cap or budget stop; `unknown` when any window left a part unevaluated for another reason (carried in the continuation).
- **Ranking.** BM25 over the eligible population; a query unit counts once (word paths sum their positions, n-gram paths count their best n-gram).
- **Confidentiality.** Coverage parts carry no scope or count computed from hidden rows; A segments not covering the reader's population are neither fetched nor named; E2 builds leave out records whose tags no reader can satisfy (I-104).

## 3. Stated limits and owner questions

- Owner questions 16: `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md`. §8 your three SERIOUS CHALLENGES; §9 the window limit (core §9.5's continuation token when a first block exhausts the cap); §11 the per-entry and per-segment readings of core §7.4 for E2.
- I-207 and I-104 list the other limits (block decode cost, pruning-incident containment, eligibility changes between windows, oversized groups, the tag cases).

## 4. Evidence

- **The whole suite alone at `d0a94fe`**, Unix sockets, embedding model and pinned tokenizer bound: 944 tests OK (`.dev/logs/wt11a_unix7.log`). `acce18d` differs from `d0a94fe` only in documentation and the mutant list.
- **58 `c11a` mutants at `d0a94fe`** in four shards: 57 killed by their intended tests (`tests/review_mutants_result_increment_11a_r9_shard1-4.md`). The survivor, `c11a_r5_identifier_past_frontier`, is removed as equivalent; `tests/README.md` gives the reason.
- **Earlier evidence:** the whole suite at `3ef0bfc` failed (3 failures, 11 errors in earlier increments' tests), repaired in `93a3939`; its mutant results are `tests/review_mutants_result_increment_11a_r5_shard1-4.md`.
- **Not established:** latency, the per-block cost (I-207), how often a first-block stop occurs at the class caps, retrieval quality, concurrency.

## 5. What to falsify, and the output

1. Re-test your round-one findings F-I11A-01 to F-I11A-11 against the tip.
2. Falsify the window design: any key skipped or released twice, any dishonest total or absence, any cap or budget overrun the readings do not state.
3. Falsify confidentiality: any field of a `search` answer that differs between two worlds differing only by records hidden from the reader, at the same stop point.
4. Judge the stated limits and the two owner questions: acceptable limits, or blockers?
5. Check the tests and mutants (`tests/README.md`, the 11a sections) and the evidence above.
6. Judge an observation from 11b's Claude reviews (F-11B-R3-07; `.dev/wip/oq17/draft.md`): whether a `search` answer with even one exact item can fit orientation's 1,500 reference tokens (D2 §7.3) with the pinned tokenizer, by tracing `_content`, `fit_page` and `_memory_result`; and whether the offered next call (`page_size: 1` without `query_text`) is valid. Note that branch `upms-increment-11b` (not in your subject) also changes `search._coordination_population` to name a coordination record whose key the reader cannot read as a skipped part (F-11B-R2-09).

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
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | Owner questions 16 (readings, limits) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md` | `dab0a0bbf5cf7d5c5033596f1a48b9e90d954ba0056cb913f9ff7e7b11d20d16` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md` | `ce9bd37f67efe82339763c09cc1c70a358b96bcdf82aaf66ac86cb247d5bc5e3` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_4_Claude_Review.md` | `ecd5274c57ef359022aac0dbc5db64aec0298ea0ac951417454c128f19a2968e` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_5_Claude_Review.md` | `dce65c4e6746158de3d9b983c35084c1082a25147e1c8e786ab5c7c86ecb75f2` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_6_Claude_Review.md` | `f6811aa3775e2db2e075367f1c810a07feea8579a9a464c6e8fd7bd809b95b46` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_7_Claude_Review.md` | `8fd2d3d80817f2352a906c1da142c3f1eb5af2f34764a528d13c07362b9d403b` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_8_Claude_Review.md` | `753f99c63b24612f20b0ecbbfb64f99fc8ecfe4711055b8987d1b1f4b31737e3` | Claude review round (not independent) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_9_Claude_Review.md` | `0f45ce28d3e635fbe56afc3fd505171265d25eb70850e2fe4d435c38e6de79a3` | Claude review round (not independent) |
| `.dev/wt11a/src/upms/README.md` | `02d1d2cb04f9866afb713602b63931777ac8aff5f34f92bddec02bb7b2067717` | Subject (changed) |
| `.dev/wt11a/src/upms/config.py` | `62e3c2ab4e0e6ca237c181fde29c8719b45995dc268634abb1a7d91cb11e2887` | Subject (changed) |
| `.dev/wt11a/src/upms/daemon.py` | `54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a` | Subject (changed) |
| `.dev/wt11a/src/upms/e2.py` | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` | Subject (changed) |
| `.dev/wt11a/src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` | Subject (changed) |
| `.dev/wt11a/src/upms/index.py` | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` | Subject (changed) |
| `.dev/wt11a/src/upms/index_jobs.py` | `997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d` | Subject (changed) |
| `.dev/wt11a/src/upms/mcp.py` | `f994b9bc416c8337d147a1c47e359aff4dae1f8cafba496d2f5ebdc073add070` | Subject (changed) |
| `.dev/wt11a/src/upms/reads.py` | `3b1b76d5b86abf6f6b0e57a6a39e1ed8c8cd793398b52f9f5fd5bef2722802cd` | Subject (changed) |
| `.dev/wt11a/src/upms/restore.py` | `96560e79b8c869336037b7078a73e39089291aa8e096e78352df0c87cd349841` | Subject (changed) |
| `.dev/wt11a/src/upms/restore_coverage.py` | `d8fcc4dacbdc349dbd30d007106dc715f754b952a995ea264dcd7b651625e6df` | Subject (changed) |
| `.dev/wt11a/src/upms/search.py` | `8a0bfc45fd8933203800d26138da48013fda62950631f584c167b6633cdeeccd` | Subject (changed) |
| `.dev/wt11a/src/upms/similarity.py` | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` | Subject (changed) |
| `.dev/wt11a/src/upms/worker.py` | `c302e37973352dc5d67d571d77746f72faaca0af17fc7ddfa5fd218e5bcd95f3` | Subject (changed) |
| `.dev/wt11a/tests/README.md` | `4101df2009eea32ac336a492e61d8c4bb6da3c3890f58452f8da263f55a2ef48` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants.py` | `cb2bf2169ad42cea48bfb703b87a81770d0eb5e644869284480ee7bab1e49ed1` | Subject (changed) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard1.md` | `624d4b867fa001e576b6b95a0d2699161f521b2b0ea353163e65bceed85763ae` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard2.md` | `bb67692fb8bbdd572be2dfe5e4b38e08227f5d4c67a1e6a67a6a4fff13d886e8` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard3.md` | `be48db26f9d2711d74225987cd2ceccf6ed9e3653ad917a991db2371de46b5aa` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard4.md` | `87960ccd7edbc5c2467f2ab914b43cf037d4bd47327a49a32434fedc5cb57b66` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard5.md` | `b6e71251e5189287b8c76e6becbb6ea3e16e478a2a5e2c07fe2f5e99846f7156` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard6.md` | `64157cc00fc00b47d278b59463da8f1c42c06cc663f966b0ed8ae168cfbea370` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r5_shard1.md` | `1f73bc951ff4da01b5b8ccccf8627a32ef223d8f79ea4bf69780557bb1c81bd7` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r5_shard2.md` | `1304bb9d092c057228d5a7209f6e0d8c5d187f51ff56a8bce124c7d4fa713840` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r5_shard3.md` | `6261fb61ca76527893354039d20927ab16c63f48c79a45ecebbebec24b5f44ec` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r5_shard4.md` | `cc419a78fe008c53e67b32155ff334a5b616e97a8c507e0c05a2159a140726d7` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r9_shard1.md` | `31c30eb499a537d9021a2ea9441280e1465803bb15507446ba7f88401f3a6141` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r9_shard2.md` | `9ad195100d1f0896a8b840e33d05dc38bfea43112fcb53184639ba37a130e655` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r9_shard3.md` | `48365184468473a90de0dfd0b33be8f74a6774bbc7f56660a33e1729881b0431` | Subject (new) |
| `.dev/wt11a/tests/review_mutants_result_increment_11a_r9_shard4.md` | `51296ea2a644d49d9420b8fd8c25c94044c4c611030b5753151fb51107f68951` | Subject (new) |
| `.dev/wt11a/tests/test_coordination.py` | `fd1d32ada089386223964a06e79eb177d52f3a6720da061bc72ab1018586e352` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a.py` | `4e480e4aa49f6fc672dbd6dad22351c3891e463280860618719e2d305ffe9ba7` | Subject (changed) |
| `.dev/wt11a/tests/test_increment11a_db.py` | `b04a853b756fac58dae8cfcb04e654561e73b4cd26e05b76cc2f7bc048572ee9` | Subject (changed) |
| `.dev/wt11a/tests/test_index_e2.py` | `9e449b4734f686c899cc5cbee03224a74f879780a759918fc3e58b28f23f280e` | Subject (changed) |
| `.dev/wt11a/tests/test_lifecycle.py` | `cf401e8643a1c72325744dbd1d391e515012ce680b1ec175c0801cf83c51bc26` | Subject (changed) |

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11a Repairs Review, Independent Round Two (Astra)`, with: your model and harness; files read with SHA-256; any SERIOUS CHALLENGE; a disposition of F-I11A-01 to -11 and of the Claude rounds' blocking findings; new findings with severity, location, a concrete counterexample and a bounded repair; and a recommendation, **PASS or NO-PASS for increment 11a within its stated scope**. Also answer: your material findings (or none); whether you produced, ran or reviewed realized results, with your null envelope; whether you evaluated more than one variant; and what you searched for recorded tensions against the relied-on D1 and D2 authority.
