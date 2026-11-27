# UPMS Slice 1a-core Increment 11a Repairs Review (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The author of the repairs is also Claude, so under AGENTS.md this review is **not independent**. It cannot stand in for the Codex (Astra) pass that has to come before any PASS of record.
- **Harness:** Claude Code subagent, read-only shell inspection.
- **Date:** 27 November 2026.
- **Subject:** `9163df5..596a818` on branch `upms-increment-11a`, worktree `.dev/wt11a`, HEAD `596a8184539d5b93d314bca2401fec75974c7eb1`.
- **What I did and did not do:** I created, modified, renamed or deleted no file. I ran no test, mutant, database or server. Every counterexample below is a static execution trace through the code at `596a818`; none was observed in a run.
- **Anchoring:** I read the author's request, the README readings and the round-one review, so this review is anchored on them.

## 2. Files and hashes checked

All 44 hashes listed in the request match.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` | `118a57bdbd0b5f57c96577809ad0b3e73c5f83d89465d6d28c02e0676103450a` |
| `.dev/wip/i11/design.md` | `d3e56ef72b464b2d7315f76fde975cb3a44c67e4c1e366f30ce3e327dc01b299` |
| `.dev/wip/i11/evidence_digest.md` | `a90bdba6a3620299501b933e2b0560fcbf2b16da8cf8ad81aad2351159378a80` |
| `.dev/wt11a/src/upms/README.md` | `c8839225ad8abeb3dd76c5dd47de2b34fbab4f52c8923bbc8da8f6308b86b87e` |
| `.dev/wt11a/src/upms/config.py` | `62e3c2ab4e0e6ca237c181fde29c8719b45995dc268634abb1a7d91cb11e2887` |
| `.dev/wt11a/src/upms/daemon.py` | `9e57b6e4324496a3298ea1f9beeb3e5e86b9309edbeeb205bc8a32ff4399c99b` |
| `.dev/wt11a/src/upms/e2.py` | `7a8c346f00670fb0bc130fcbdc9e4970d1b1c1559dbd868236f4fe5e859afae3` |
| `.dev/wt11a/src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` |
| `.dev/wt11a/src/upms/index.py` | `734bf42635ddeecceb545ce6c3e39a12371753c319d50d4a1758a233ab4dfa0d` |
| `.dev/wt11a/src/upms/index_jobs.py` | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` |
| `.dev/wt11a/src/upms/reads.py` | `3b1b76d5b86abf6f6b0e57a6a39e1ed8c8cd793398b52f9f5fd5bef2722802cd` |
| `.dev/wt11a/src/upms/restore.py` | `96560e79b8c869336037b7078a73e39089291aa8e096e78352df0c87cd349841` |
| `.dev/wt11a/src/upms/restore_coverage.py` | `d8fcc4dacbdc349dbd30d007106dc715f754b952a995ea264dcd7b651625e6df` |
| `.dev/wt11a/src/upms/search.py` | `4d4f9bc50e1f3122d1ca6338810ab11ded20fc96cc740ef7d35c210bf5de6a3c` |
| `.dev/wt11a/src/upms/similarity.py` | `a59ac5d2c8145ae57618c960f63399474c66b04cc12430f41098fe48eb1159e8` |
| `.dev/wt11a/tests/README.md` | `1583d4a0b231b9430f83a2c667868d3db150b108f6c848448e1eb3d5b46601e3` |
| `.dev/wt11a/tests/review_mutants.py` | `7efa7541b14023bc3286994d2d6d782da910b8d002c82458cdf7c3ee740e48e9` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard1.md` | `624d4b867fa001e576b6b95a0d2699161f521b2b0ea353163e65bceed85763ae` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard2.md` | `bb67692fb8bbdd572be2dfe5e4b38e08227f5d4c67a1e6a67a6a4fff13d886e8` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard3.md` | `be48db26f9d2711d74225987cd2ceccf6ed9e3653ad917a991db2371de46b5aa` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard4.md` | `87960ccd7edbc5c2467f2ab914b43cf037d4bd47327a49a32434fedc5cb57b66` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard5.md` | `b6e71251e5189287b8c76e6becbb6ea3e16e478a2a5e2c07fe2f5e99846f7156` |
| `.dev/wt11a/tests/review_mutants_result_increment_10b_r8_shard6.md` | `64157cc00fc00b47d278b59463da8f1c42c06cc663f966b0ed8ae168cfbea370` |
| `.dev/wt11a/tests/test_increment11a.py` | `42fc62e6032bbd469f380dddf6d2945230fac77380b75dc50701f5f0f9236c83` |
| `.dev/wt11a/tests/test_increment11a_db.py` | `a440c7fdedc4347cdd048c23c69f8236698eea16af8a12f1ddcd8e3b62057c2a` |
| `.dev/wt11a/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt11a/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `.dev/wt11a/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `.dev/wt11a/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` |
| `.dev/wt11a/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `.dev/wt11a/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| `.dev/wt11a/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `.dev/wt11a/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` |
| `.dev/wt11a/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

**Additional observations:**
- `git diff --stat 9163df5 HEAD` shows the 22 changed files the request describes. Commit `f362b02` adds only the six 10b result records.
- **Not hash-bound by the request:** I read `.dev/wt11a/src/upms/worker.py`, `rendering.py`, `eq.py` and `errors.py` for context.
- **Focused test log:** `.dev/logs/wt11a_t8.log` (`302e4d9d2e2b6771a9be781fd4104c7bcb17c82df3ad78051253a4e7a2be32a5`) ends "Ran 71 tests … OK, exit 0". The log does not name its commit, so I do not count it as evidence for `596a818`.
- **Pending results:** the whole-suite and 36-mutant results were not available to me.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.**
- SC-I11A-01 and SC-I11A-03 remain with their owners as owner questions.
- SC-I11A-02 stays open. Its owner question should also cover a point raised under N-6: whether an unembedded A delta counts as an "unavailable" or "not evaluated" part.

## 4. Disposition of the round-one findings and challenges

| Item | Disposition |
| --- | --- |
| **F-I11A-01** configuration | **Repaired.** The tuple `(2, 2, 1, True)` matches D4 §9.7 item 6. `IndexJobs.served` carries the served version through `schedule` (the A entry's `embedding_version`), `run_scheduled` → `index_begin` → `_begin_a`, `unprocessed_embeddings`, status, `reads.target`, restore status and restore coverage. Search uses `VERSIONS[conf.embedding]` for vectors, readiness, unprocessed counts and watermarks. Residues are N-8 and the disclosed label-index limit (I-209). |
| **F-I11A-02** candidate cap | **Not repaired.** The window and continuation design (H1, M1) is in place, but N-1, N-2 and N-3 show candidates that stay unreachable, continuations that never progress, and exact items shown as proposals. |
| **F-I11A-03** hard caps | **Partly repaired.** Checkpoints now run in the E1 scan, E2 lookups, the statistics, the coordination scan, identifiers and vectors. Building the population within a scope is still unbounded (N-4). |
| **F-I11A-04** page size | **Repaired.** `page_props ≤ min(page_size, 5)` and `page_exact ≥ 0`. Under D4 §10.3 item 8, a small page may be filled entirely by proposals; that is a permitted reading, not a defect. |
| **F-I11A-05** suppression | **Repaired.** The proactive route excludes suppressed records in `Snapshot`, so suppression applies to E1, E2, statistics, similarity eligibility, coordination (`authz.readable`) and identifiers (which go through the population). Renderings of a suppressed source are blocked through `_rendering_blocked`'s recursive `readable`. I found no leak. |
| **F-I11A-06** coordination | **Partly repaired.** Coordination records are now reached by revision, by key (readability checked before listing) and by text. I found no confidentiality leak: scope, record and key readability are all checked before any payload is opened. However, a member with a structural atom silently skips coordination records, which produces a false absence (N-5). |
| **F-I11A-07** source classes | **Repaired.** |
| **F-I11A-08** continuations | **Repaired.** The population, coordination records and `out.position` are bound to the token's snapshot, and the floor is checked on both paths. Coordination `act_state` is read from the current row, not as of the snapshot; that is a minor mixed-time residue. |
| **F-I11A-09** coverage | **Repaired.** The similarity skip appears in the JSON and the text, unembedded spans are counted on every path, quantities not established are `not_evaluated`, and watermarks are opaque tokens. |
| **F-I11A-10** proposals | **Repaired.** Proposals go through `_common`, and their text carries attribution, chunk and spans. |
| **F-I11A-11** compiler | **Repaired** as stated; the declared-referent branch remains a disclosed limit. A minor asymmetry: in natural text a unit such as `!!!` is dropped as having no lexical character, while the same unit is a legal formula term. |
| **SC-I11A-01** | Open with the D2 and D3 owners (I-201 says so). |
| **SC-I11A-02** | Implemented as stated: `exact_routes ∧ ¬ordered ∧ offset=0 ∧ complete ∧ ¬events ∧ similarity.status = evaluated`, which requires a bound model, a ready served A tier and an eligible policy in every scope, and the query embedding computed. Still open with the owner; see N-6. |
| **SC-I11A-03** | Open with the D4 owner (I-206 says so). Refusing valid-time filters remains a safe limit. |

## 5. New findings

### N-1 — High, blocking: the window prefix is not stable when E1 has a delta or more than one segment, so continuations are refused and candidates are lost

**Location:** `index.py:382,584` (`_evaluate` scans `delta`, every span past the lowest segment's watermark, before the segments) and `search.py:801–803` (matches are sorted by position only after the scan stopped), with the digest checks at `search.py:838` and `:1213–1215`.

**Cause:** the cap stops the scan in *scan order* (delta first). Discovery order is then *position order*. So the set found before a stop is not a position-ordered prefix. A later window, which scans further, inserts older segment matches ahead of delta matches, and `discovered[:offset]` changes.

**Counterexample** (cap patched to 2, as CAP-1 does):
1. Put r0, r1, r2 containing `w`, then build E1. Put r3 and r4 containing `w`; they are in the delta.
2. **Window 0:** the delta gives r3 and r4. The segment then confirms r0, and the checkpoint stops before r1. Sorted, discovered is `[r0, r3, r4]`, the window keeps `[r0, r3]`, and `pd = digest([r0, r3])`.
3. **Window 1** (limit 4): all five are found and sorted, so `window_prefix = [r0, r1]` and the digest differs. The response is `position_unsatisfied{reason: search_projection_changed}`.
4. **Result:** r1, r2 and r4 are never reachable. Restarting reproduces the same window 0.

The same happens at the real cap 200 whenever more than 201 matches are split between delta and segments, and after any APPEND, since a scope with two segments has `lowest` equal to the first segment's watermark. The README claim ("never the segment layout") and the M1 limit ("staging a segment compaction") misdescribe this: no layout change between pages is needed.

`Search.test_CAP_1` passes only because all five records are built into one segment with no delta.

**Bounded repair:** make the scan order and the discovery order the same order, independent of layout:
- either scan the delta and segments merged by position, so the stop truncates a position prefix;
- or better, carry a resumable cursor per (member, scope) in the continuation, which also removes the rework of N-7.

Add CAP-1 variants with a delta and with two segments.

### N-2 — High, blocking: under a formula with a structural atom, the candidate cap counts leaf matches, so continuations never progress and the matching candidate is lost

**Location:** `e2.py:327,331`. `e2.evaluate` passes the search checkpoint to every leaf: `lookup(..., stop=stop)` and `jobs.evaluate(snapshot, node.atom, stop=stop)`. `search.stop` counts the leaf's own matches as "new candidates" (`search.py:732–741`).

**Counterexample** (cap 2):
1. Put four events containing `alpha`; only the fourth also contains `src/a.py`. Build E1 and E2.
2. Search with `routes: {lexical: "alpha AND path:src/a.py"}`.
3. The `alpha` leaf stops at the cap after three revisions, and its segment is reported `candidate_cap`. The path atom finds r3. The conjunction for r3 is `None`, so r3 is unknown; no item matches and `discovered = []`.
4. `capped` holds, so the continuation is `o = next_offset = 0` with `pd = digest([])`. Window "1" re-executes identically.
5. **Result:** the continuation chain repeats forever with zero items, and r3 is never returned.

At cap 200 this needs only a common term combined with a structural atom. The same applies to `NOT`-ed leaves and to `path:a AND path:b`.

**Bounded repair:** apply the candidate cap only to the formula's combined result, never to its leaves. Leaves get the work budget only, as the statistics do (H3). Also refuse to issue a window continuation whose `next_offset` does not exceed `offset`. Add a test for this formula shape under the cap.

### N-3 — Medium, blocking: H2 is false for exact candidates not yet discovered when window 0 stopped

**Location:** `search.py:975`. The guard excludes only *discovered* revisions.

**Counterexample:** `RepairsTwoSimilarity.test_R2_H2` with four exact items instead of three (cap 2, A built, K=50 over fewer than 10 chunks):
1. Window 0 discovers r0, r1 and r2 and stops before r3.
2. r3's chunk is not overlapping and not discovered, so it is served as a `similarity_only` proposal.
3. Window 1 then serves r3 as an exact item.
4. **Result:** one record is shown in both groups. Window 0 labels as "found only by similarity" an item that is an exact match (D4 §10.3 item 5; R4).

**Bounded repair:** while exact generation is capped, serve proposals only when the exact search is no longer capped (the final window), or confirm each proposal's revision against the exact plan before proposing it. Extend the test to more than `cap + 1` exact items.

### N-4 — Medium (blocking unless stated as a limit): population construction within a scope is not under the hard cap

**Location:** `search.py:744–753`; `index.py:321`. `index.Snapshot.__init__` runs `authz.readable` per span, which is several queries each. The work budget is checked only between scopes.

**Counterexample:** one readable scope with tens of thousands of spans. Building the eligibility filter alone takes longer than 2 s, and only afterwards are every route and A reported `work_budget`.

This is engine work that D2 §7.1 counts (`W_elig`) and that §7.4 puts under the hard cap, so the cap is exceeded by O(|population|). The README discloses the between-scopes checkpoint but not that the cap is exceeded.

**Bounded repair:** either pass the checkpoint into `Snapshot` construction and report the scope's population as unevaluated, or compute eligibility as a set-based query. Otherwise record it in I-209 as a limit for the owner (D-147).

### N-5 — Medium, blocking: false absence over coordination records for formulas with structural atoms and for `key:` atoms

**Location:** `search.py:818`. Members with a structural atom skip coordination records without marking anything unevaluated. `_content` (`search.py:1414`) then ignores this.

**Counterexample:**
1. Create an open commitment whose value contains `zebra`, with no event containing `zebra`. E1, E2 and A are built, the E2 delta is empty and the model is bound.
2. Search `routes: {lexical: "zebra OR path:nowhere.py"}`.
3. **Result:** the exact group is empty, `complete` is true, there are no events and similarity is evaluated, so the answer states "No item of the population satisfies the plan at these versions". Yet a population member (coordination records count in `coordination_records`) satisfies the `zebra` disjunct.

Similar cases:
- `NOT path:x` alone gives a false absence over every coordination record.
- `routes.structural: ["key:<key_id>"]` gives absence for an existing readable record with that key. I-208 discloses that structural atoms do not reach coordination records, but absence does not take that into account.

**Bounded repair:** evaluate formulas over coordination records with structural leaves as `False` (or as matching on the record's own key for `key:`), or mark coordination records unevaluated for that member so absence is withheld. Add the OR and `key:` cases.

### N-6 — Low (owner question): the strict reading admits absence while the A tier has unembedded spans

**Location:** `search.py:1414` and `:866–876`.

Absence requires A to be "evaluated", but eligible spans that A has not embedded (the A "delta") do not prevent that status. Under the strict, all-tiers reading of D4 §10.4 ("every segment and the delta evaluated … no tier unavailable"), the A delta is arguably unevaluated. It is consistent with the stated I-205 and so not a defect against the request. The owner's ruling on SC-I11A-02 should settle it.

### N-7 — Medium (better stated as a limit): deep windows can be unreachable by design

**Location:** `search.py:1209–1212`.

Every window re-executes the search from the start within one request's budget (recall: 1 s). When rediscovering `offset` candidates costs more than the budget, every retry returns `processing_deferred{continuation_rework}` deterministically, so windows past that depth are never reachable, although the error says the request "may be retried". D4 §16 requires the cap to come "with a continuation". I-207 mentions the rework cost but not that the windows become unreachable.

**Repair:** use the cursor from N-1, or state the limit and its depth bound in I-207.

The M2 check also applies only on a window's first page. A later page of a deep window that hits the budget is refused as `search_projection_changed`, which reports a changed history where there was only load.

### N-8 — Low: an evaluation ordering is recorded under the wrong configuration identity

**Location:** `search.py:47–49`, `record_plan`.

With `retrieval_ordering = 2`, plans record `configuration: 1, ordering_version: 2`, while D4 §9.7 item 6 defines configuration 1 as ordering 1. `session_open` reports only `retrieval_configuration`, so the agent and the release trail cannot tell that an unadopted ordering is being served.

**Repair:** record a distinct evaluation-combination identity, and report the ordering at session open.

### N-9 — Low: later windows compute and charge the query embedding although similarity does not run

**Location:** `search.py:1201–1203`, `:893–895`.

In a window past the first, the query embedding is still computed and its tokens charged, though similarity is `first_window_only`. An `internal_tokens` refusal there adds an event and marks the window `budget_limited` for a route that did not run.

**Repair:** skip `_query_vector` when the continuation's offset is past the first window.

### N-10 — Low, tests

- **Fixture budget:**
  - The 60 s budgets in `SearchCase` are also written into every plan's `caps`.
  - No test pins D4 §16's 2 s or D2 §7.3's class engine caps. A mutant changing `WORK_BUDGET` or a `CLASS_CAPS` engine value would survive.
  - Separately, a complete answer exceeding the 1 s recall cap on tiny test data under load is itself latency evidence. The fixture now hides it from the suite; record it for the bench and latency work.
- **Tests that do not discriminate:**
  - `test_CAP_1` uses no delta and one segment (N-1).
  - `test_R2_H2` has fewer than `cap + 2` exact items (N-3).
  - No test combines a formula, a structural atom and the cap (N-2).
  - `test_R2_M5` checks the registry directly (white box), not status, `expand` or restore coverage.
- **Kill mechanisms:**
  - `c11a_r2_continuation_population_unbound` is killed through the fingerprint refusal; the test then errors on `result is None`, so the intended `assertNotIn` assertion never runs.
  - `c11a_r2_cap_counts_spans` probably makes the H1 test loop without progress (offset stuck at 3 with two-span records), so it is killed only by the runner's timeout, if the runner has one.
- **Fragile test:** `c11a_r1_no_checkpoint_inside_routes` is killed only because the fake clock's tick count happens to cross the deadline inside the delta.

### Limit to record

Ordering applies only within a window. A window-1 item can outrank window-0 items under the ordering; this is inherent once generation stops at the cap. I-207 should say so.

## Recommendation

**NO-PASS for increment 11a within its stated scope** (not a PASS of record).

The decision rests on these concrete counterexamples:
- **N-1:** candidates are unreachable after a continuation refusal in the ordinary case where E1 has a delta or more than one segment.
- **N-2:** a non-progressing continuation chain that loses the matching candidate.
- **N-3:** an exact item is presented as a similarity-only proposal.
- **N-5:** a false absence statement.

N-4 and N-7 may be resolved as stated limits.

**What I checked:**
- package identity and the diff;
- configuration and served-version wiring through `daemon`, `index_jobs`, `worker`, `similarity`, `reads` and `restore`;
- compiler and formula validation;
- eligibility and suppression on every search path (E1, E2, statistics, similarity, coordination, identifiers) and coordination readability, with no leak found;
- every checkpoint site in `index.py`, `e2.py` and `search.py`;
- window and digest logic and continuation binding;
- page allocation, totals, absence, coverage and rendering;
- tests and the 36 mutant definitions.

## Disclosures

- **Material findings:** N-1, N-2, N-3, N-5 (blocking); N-4 and N-7 (blocking unless stated as limits); N-6, N-8, N-9, N-10 (low).
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces.
  - I ran no test, mutant, product workload or database, and reviewed no realized result beyond reading the tail of an unbound focused log.
  - I establish nothing about suite success, mutant kills, latency, retrieval quality, concurrency, or behavior at scale.
- **Variants:**
  - I evaluated no variants by execution.
  - I reasoned about the mutant variants as written, the two configurations and the `retrieval_ordering` option.
  - I traced cap values 2 and 200, and layouts with one segment, a segment plus a delta, and two segments.
- **Recorded tensions against D1 and D2:**
  - I searched the D2 1.11 sections on ordering and caps (§§6–7), annex 6.28 (R4, R5), evidence 1.53 (CAP-1, C-10.3-10, C-10.5-7, C-16-9/10), D4 0.51 (§§10, 12, 16, 18), and `workplans/active` for `F-I11A`, `SC-I11A` and candidate-cap records.
  - The only increment-11a records found are the round-one review and its two repair requests.
  - I relied on the round-one review's tension table (D1 F-39, F-D122-01, F625-01, F621-01, F-I9CR-01, SC-I16B-01) and did not re-derive it.
  - I found no new recorded tension against D1 or D2. D2 §7.1 (`W_elig`) and §7.4 support N-4; D2 §6 item 3 and R4 support N-1 to N-3.
