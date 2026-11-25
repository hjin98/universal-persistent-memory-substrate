# UPMS Slice 1a-core Increment 11a Review (Astra)

## 1. Reviewer, harness and scope

**Reviewer:** Codex, OpenAI GPT-6 family; “Astra” is the requested review label. The precise backend model variant is not independently exposed in this session.  
**Harness:** Codex, local read-only shell inspection.  
**Date:** 25 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1, explicitly assigned by the approved workplan.

This review is outside Claude’s family. It is not blind: I read Claude’s design, tests and evidence digest, and earlier OpenAI reviews. Those create anchoring and common-mode limits.

**Subject:** `e7a5020..0848812`, inspected in `.dev/wt11a` at `9163df5`. No files were created, modified, renamed or deleted. No tests, product workloads or mutation campaigns were executed.

## 2. Checked identities

All **41 supplied file hashes match**. The worktree was clean. The subject diff contains the stated 13 files; `coordination.py` and `label_index.py` are unchanged from `e7a5020`. Commit `9163df5` adds only the three mutant reports.

Full commit identities:

```text
baseline  e7a502059058eb41dbe1763703fc2e6039a68471
subject   0848812eb80ee2f71d52e1b6bd8447190a34917c
package   9163df5c69e8a60c035f8e965d99aaf4a401daea
```

Paths below use:

- `A/` = `workplans/active/`
- `W/` = `.dev/wt11a/`
- Both are relative to `/home/samjin/agent-skills/universal-persistent-memory-substrate`.

### Supplied authority and review inputs

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `A/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `A/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `A/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Eighth_Repairs_Astra_Review.md` | `5ae500563c53d9c988b203e9acf2f0b7866d45794c08d10ffc9ea0f19816bfe0` |
| `.dev/wip/i11/design.md` | `d3e56ef72b464b2d7315f76fde975cb3a44c67e4c1e366f30ce3e327dc01b299` |
| `.dev/wip/i11/evidence_digest.md` | `a90bdba6a3620299501b933e2b0560fcbf2b16da8cf8ad81aad2351159378a80` |

### Supplied source files

| File | SHA-256 |
|---|---|
| `W/src/upms/README.md` | `c036066389c8ac71120b2ad7446d4c00eed56f21edfcaff5b134c703aa499b5f` |
| `W/src/upms/config.py` | `6d5d6966a5a5a837504bf0735d0ca75e8655d2a692fffc5a026db361a0815b69` |
| `W/src/upms/daemon.py` | `4f3e6d56845f1590e227066cd66d4062a3a815b53a3b61f4428ffb8d89fb536e` |
| `W/src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` |
| `W/src/upms/embedding.py` | `34427c9ee37169df599902b556f92dd9db80815c241ff87ba492ebd646f2f633` |
| `W/src/upms/index.py` | `28008e47a1cb5c45ef080ae7d6c3b552e3658cecc04912936c8cf4ddd9ae3785` |
| `W/src/upms/mcp.py` | `9dd4213c4ec6f27f1d2bc33a57aca8ca0f40f8c83f388b94e3b352fb76820ee1` |
| `W/src/upms/search.py` | `1ce1951c450f8f919a27ec81c63278dcf40d46e44efa5071df3d1a1365273512` |
| `W/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` |
| `W/src/upms/e2.py` | `5bed082e991018d0dc6d9b5ff88c33d4567fae7804ef4b85a307895f48946fac` |
| `W/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `W/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `W/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` |
| `W/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `W/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` |
| `W/src/upms/index_jobs.py` | `9fb04992703c9d07898e6248f153dcadef7c09e01e0deb39d348b684cb410053` |
| `W/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `W/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| `W/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |

### Supplied tests and mutation records

| File | SHA-256 |
|---|---|
| `W/tests/README.md` | `98732b7cb11d315b46408835873d68f45c74f13b8c0573567f2989026ff8091a` |
| `W/tests/review_mutants.py` | `30f1a063a5e64b4197f88078507b83c67c0949399938ea450217c4a33e71a509` |
| `W/tests/review_mutants_result_increment_11a_shard1.md` | `28a3e72cff0937ff0b7a5fd451a55b61f2fdde710efb193ac08e8d8cc553c85b` |
| `W/tests/review_mutants_result_increment_11a_shard2.md` | `6cf4800c4639edcf71cb23d3bad9fb3c3bbb94386b103a696b819e37dcbbfd3e` |
| `W/tests/review_mutants_result_increment_11a_shard3.md` | `baf3acabc563c663cf8ee3375dd06edc7fa625691a3db6344fc483357b6288bc` |
| `W/tests/test_increment11a.py` | `8020076a0b6bcdd3bfbb8bca94c32de179423e529346b0d02fd66549000cf512` |
| `W/tests/test_increment11a_db.py` | `eb233385d1ffe0e464166ddcced6572cc1c250d35c273ce4fe6d7216ca4945ca` |
| `W/tests/test_skeleton.py` | `be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43` |
| `W/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

### Additional checked bindings

| File | SHA-256 |
|---|---|
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/src/upms/worker.py` | `d2dddf23b0febb92595c1d239e444325a0e6f406477537f4cc2e753cc21b087f` |
| `W/src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `.dev/logs/wt11a_t3.log` | `05598a1837680cb646b05eef3460902a43f28b0bc2f9a566d16094e1cabd2874` |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` |
| `A/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `A/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

The mutation runner’s source-tree digest was independently recomputed and matches all three reports:

```text
6857838045b4de6b412b882e8006a5a16adf20d2db39156da59e9f84abe8b577
```

Other supporting excerpts were inspected without claiming a complete hash-bound historical evidence package.

## 3. SERIOUS CHALLENGES

### SC-I11A-01 — Baseline ordering lacks a decision-sufficient operational binding

**Owner:** D2 §6, with D3 core §10.2 and D4 §10.3 supplying its concrete realization.

I-201 substitutes home-scope preference, constant priority, coordination status, BM25 and finally commit recency for the named baseline dimensions. The accepted texts do not establish that equivalence. Its premise that the slice has no task association is also too broad: D4 §5.2 provides protected context-frame `task_ref` and checkpoint task identity.

**Discriminating trajectory:** two readable events share scope and current status. One belongs to the requested task; the other has stronger lexical frequency. I-201 permits the second to lead because task association is unused. A task-scope-first realization permits the opposite order. Likewise, placing recency after BM25 differs from interpreting “time” as a leading ordering dimension.

This is a material specification gap, not permission to enable author-based ranking or invent priority fields.

**Bounded disposition:** the D2/D3 owners must bind the baseline dimensions, precedence and treatment of absent values; D4/evidence must provide V-32’s decisive adjacent-pair fixtures. I-201 remains proposed.

### SC-I11A-02 — I-205 narrows the accepted absence precondition

**Owner:** D4 §10.4.

D1 Definition 16.4 defines completeness over exact routes, and F-45 says similarity contributes no absence evidence. D4 additionally requires “no tier unavailable.” Neither statement establishes that an unavailable approximate tier must be ignored as a precondition.

**Counterexample:** exact execution completes with zero matches; query embedding is unavailable. The implementation can emit absence because it checks `outcome.complete` and events, while similarity unavailability affects neither.

That conforms to I-205 but fails the literal all-tier reading of accepted D4.

**Bounded disposition:** obtain an owner-bound clarification of the tier quantifier. Until then, apply the stronger accepted precondition. This challenges the D4 wording/reading boundary; it does not establish a defect in D1’s exact-route definition.

### SC-I11A-03 — The promised valid-time filter lacks a slice-level definition

**Owner:** D4 §§5.2 and 10.1, under core §5’s temporal distinctions.

D4 advertises commit- or valid-time filtering but does not bind the valid-time axis to this slice’s fields, missing-value treatment or interval relation. Recorded occurrence time and a decision’s effective interval cannot simply be equated with record valid time.

**Counterexample:** a caller supplies an otherwise valid `filters.time.axis: valid` request. I-206 rejects every such request, although §10.1 advertises that axis.

**Bounded disposition:** define the axis and its evaluation, or explicitly revise the slice’s supported interface. Refusal is a safe implementation limit; it is not conformance to the current advertised capability.

## 4. Judgments of I-200 to I-206

| Reading | Judgment |
|---|---|
| **I-200** | **Supported for eligibility-scoped statistics.** “Segment statistics” must be constrained by R5; it does not authorize hidden records to influence ordering. Byte length and the chosen BM25 constants remain disclosed implementation choices requiring bench evaluation. This review does not establish their retrieval quality. |
| **I-201** | **Not established; SC-I11A-01.** The proposed key sequence is not yet a demonstrated realization of the accepted baseline. |
| **I-202** | **Acceptable as a bounded deterministic compiler choice.** AND within a span is a plan interpretation, not a claim to capture natural-language meaning. The answer must expose that interpretation. The reading should explicitly acknowledge the compiler’s removal of resolved mention/identifier units. Alternative Boolean interpretations belong to recorded development variants. |
| **I-203** | **Supported for the identified single-language-plan defect, by source inspection.** `und` supplies all analyzer paths and removes the specific “compile Chinese text only as English” cause of I-95. It does not prove exhaustive multilingual correctness or close unrelated absence defects. A discriminating F-I9CR-01 search regression is still needed. |
| **I-204** | **Partly supported, implementation not conforming.** Cold-start prediction unavailability follows D2. Actual hard caps, candidate continuation and honest reporting do not follow from the present code; findings below apply. The reading also overstates “every cap gives lower_bound”: `_total` excludes `internal_tokens`. Exact-total status should follow whether exact counting stopped, under an explicit owner-consistent rule. |
| **I-205** | **Not accepted as a narrowing of D4; SC-I11A-02.** |
| **I-206** | **Split judgment.** Refusing `mutating_command` is supported by §10.1. Blanket valid-time refusal is the unratified capability limit in SC-I11A-03. |

These are review judgments, not owner ratification.

## 5. Implementation findings

All counterexamples below are **static execution traces**, not observed product runs.

### F-I11A-01 — High, blocking: configuration identity and indexing disagree with the contract

**Locations:** [search.py:40](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:40); `embedding.py:53`; `index_jobs.py:305–349`; `worker.py:104–148`; configuration assertions in both increment-11a test files.

D4 §9.7 item 6 defines configuration 2 as **embedding 2, ordering 1, guidance**. The implementation and tests bind it to **embedding 2, ordering 2, guidance**.

Additionally, ordinary index scheduling still selects `embedding.SERVED`, fixed at version 1, and worker defaults remain version 1.

**Counterexample:** configure the instance as 2 and let its ordinary worker build A segments. Search requests version-2 vectors while scheduling/building continues to target version 1. Existing version-1 segments are reported incompatible. The configuration-2 test builds E1 and checks recorded version fields, so it does not detect this failure.

**Bounded repair:** use one effective configuration binding across search, scheduling, indexing and reporting; restore configuration 2’s specified tuple. Represent the separately permitted ordering-2 combination explicitly for evaluation. Add an ordinary-worker configuration-2 similarity test.

### F-I11A-02 — High, blocking: candidate cap truncates completed results and loses the continuation beyond 200

**Locations:** [search.py:913](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:913), through the post-order truncation; `:1087–1117`.

D4 §16 requires candidate generation to stop at the cap and report a continuation. Here, all hits are collected and ordered first; only then is the list sliced.

**Counterexample:** 201 eligible exact matches complete within budget, with no similarity-only proposals. Search computes all 201 and retains 200. Paging eventually exhausts those 200; `more` becomes false and no continuation reaches item 201. With only `candidate_cap`, the envelope can say `complete`, because `limited` excludes that event.

**Bounded repair:** enforce the cap during candidate generation with resumable progress; distinguish the remaining search from paging already-found matches. Report the cap-limited state accurately. Test work performed, the 201st match’s reachability and the final continuation—not only the event label.

### F-I11A-03 — High, blocking: elapsed-engine caps are not hard caps

**Locations:** [search.py:578](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:578), especially population construction, `jobs.evaluate`, statistics and similarity loops; `index_jobs.py:203–216`; `index.py:471` onward.

The clock is checked before each member/scope and before each similarity scope. No search deadline is passed into population enumeration, a route evaluation, BM25 statistics or the per-vector scan.

**Counterexample:** a route begins just before its class deadline and scans a large eligible delta. It continues confirming spans after the deadline because only key-lease deadlines govern that work. BM25 then runs without a search-budget check. One similarity scope can likewise exceed the budget while iterating vectors.

The zero-budget test exercises refusal to start a route; it does not exercise stopping inside one.

**Bounded repair:** propagate the effective search deadline through the actual work owners, with bounded checkpoints and cancellation of blocking work. Preserve checked results and identify the unfinished portion. Test expiry during E1/E2 scanning, statistics and similarity scoring.

### F-I11A-04 — High, blocking: small pages can exceed `page_size`

**Location:** [search.py:1077](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:1077), lines 1077–1081.

Proposal allocation is bounded by five but not by `request.page_size`. The exact allocation can become negative.

**Counterexample:** `page_size=1`, ten exact items and five proposals, with sufficient content allowance:

```text
page_props = five proposals
page_exact = ordered[0 : 1 - 5] = ordered[:-4] = six exact items
```

The page can contain **eleven items**. Even with no exact items, it can return five proposals for a one-item page.

**Bounded repair:** allocate at most `min(page_size, 5, remaining_proposals)` proposal places, then a nonnegative exact allowance. Exercise page sizes 1–5 with both groups and continuations.

### F-I11A-05 — High, blocking: suppression intent is not applied

**Locations:** [search.py:507](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:507), `execute`, and suppression labeling at `:930–931`; `daemon.py:907–912`; `authz.py:194`.

The search caller retains route `explicit`. Neither request intent nor suppression changes its population. Suppression is checked only later for a returned label.

**Counterexample:** suppress a readable event containing a unique term, then search that term with `intent: current_state` or `task_continuation`. The event remains eligible for exact and similarity routes and can be returned. D4 §12.4 excludes it for those intents.

**Bounded repair:** apply intent-dependent suppression before candidate generation, statistics and scoring, using the existing eligibility owner. Preserve explicit-recall access with its suppression label. Test all five intents and both result groups.

### F-I11A-06 — High, blocking: coordination records disappear from search’s population

**Locations:** [lexical.py:153](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/lexical.py:153), `SURVIVING` and `spans`; `index.py:321–323`; `search.py:731–753`; `coordination.py:624–635`.

Search obtains its entire population through spans joined to `canonical.event`. Coordination writes create a coordination record, not an event/span representation. Identifier lookup still requires the target to be in that span population.

**Counterexample:** create an authorized open commitment, then search its exact revision ID. `_identifiers` finds no population entry. With no lexical member, `outcome.complete` remains true; the result can report zero exact items and absence. Searching its key ID similarly enumerates coordination revisions and then discards them.

This also makes the advertised coordination ordering/status branches unreachable for ordinary coordination records.

**Bounded repair:** supply a governed searchable representation for coordination fields and exact identifiers, retaining their native identity. Reuse the existing coordination projection for current status, decision qualifications and conflicts. Do not synthesize misleading event semantics. Test revision/key/text retrieval and closure/supersession.

### F-I11A-07 — Medium, blocking: the source-class filter uses the wrong vocabulary

**Location:** [search.py:148](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:148).

The accepted classes and canonical schema use `A, R, X, C, M`; search accepts `A, M, U, D, X`.

**Counterexample:** a valid request for relayed/pasted material, `filters: {"source_classes":["R"]}`, receives `plan_invalid`. Conversely, nonexistent classes `U` and `D` are accepted and can produce a misleading empty result.

**Bounded repair:** bind validation to the canonical class enumeration. Test valid `R` filtering and rejection of unsupported classes.

### F-I11A-08 — High, blocking: continuation ignores `min_position` and does not bind the original snapshot

**Locations:** [search.py:875](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:875), through `:927`; continuation issuance at `:1095–1098`.

`min_position` is checked only on the initial-request branch. Continuation tokens contain `position=0`; their fingerprint covers ordered identities and events, not the original population/snapshot.

**Counterexamples:**

1. Obtain a valid continuation, then supply it with a valid snapshot token whose position is beyond the reached position. The continuation branch ignores that floor and returns a result, violating POS-1.
2. Between pages, append an eligible nonmatching event that leaves the old match order and proposals unchanged. The fingerprint still matches, but the continued answer uses a new population and snapshot.

Current eligibility is re-evaluated, which is useful, but does not supply the missing snapshot binding.

**Bounded repair:** bind the continuation to the plan’s original search snapshot/progress and revalidate current restrictions. Apply `min_position` on every accepted request path; define explicit refusal/restart behavior when it cannot be reconciled with the continuation.

### F-I11A-09 — High, blocking: coverage silently reports unavailable or unevaluated work as zero/absent

**Locations:** [search.py:653](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:653), similarity handling; `:1123–1165`; `_rendering` at `:1170`.

**Counterexamples:**

- An eligible span’s payload becomes unavailable. Exact execution reports an unevaluated part, but `coverage.availability.unavailable_bytes` remains hard-coded **exact zero**.
- Query embedding is unavailable. The JSON’s similarity status records a reason, but no corresponding skipped entry is added. The text renderer can say `skipped: none` without stating that the similarity route did not run.
- Unembedded spans are counted only inside the vector-present path. With the model unavailable, `processing.unprocessed.embedding` can be empty despite eligible unembedded text.

The response also always emits `index_watermarks: null`, rather than the available index positions used by the execution.

**Bounded repair:** project coverage from actual per-route, per-version execution and availability records. Use unknown/null where a quantity was not established; never substitute exact zero. Carry material limitations into the text rendering. Include loss and unavailable-model cases in X24/T160 tests.

### F-I11A-10 — Medium, blocking: proposals violate the item schema and text-citation contract

**Locations:** [search.py:1051](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:1051), `_proposal_item`; proposal rendering inside `:1170–1198`.

A proposal lacks required common item fields, including `selected_span`, `modality`, `act_state`, and `exact_facts.source_integrity`, `eligible_at` and `population_member`. Its text line supplies record/chunk and source classes but omits attribution and span identity.

**Counterexample:** the existing “sessions stall during sign-in” similarity-only fixture produces precisely this shortened item. It is labeled correctly as a proposal but still fails D4 §10.5’s every-field and rendering requirements.

**Bounded repair:** construct proposals through the common item schema with nulls where appropriate, while retaining `similarity_only` and no inferred support. Render attribution and covered spans. Validate both result groups against X24.

### F-I11A-11 — Medium, blocking: compiler validation and deterministic resolution are incomplete

**Locations:** [search.py:328](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:328), `compile_request`; `search.py:202`, `:899–901`, `:609–613`; `lexical.py:94–123`.

**Counterexamples:**

- `"this session"` is a required deterministic mention in §10.2. The compiler handles only the single word `"you"`; it leaves `"this session"` unresolved and searches those words.
- An explicit formula consisting of `"!!!"` passes `parse_formula`, and a plan is recorded. Later lexical compilation rejects it with `plan_invalid{reason: no_lexical_terms}` without the required position.

The declared-referent branch is also explicitly unfinished in the test inventory; it is a disclosed 11a capability limit.

**Bounded repair:** implement the specified phrase resolution and validate the fully compiled exact predicates before recording/executing the plan, preserving source positions for errors. Add the missing deterministic-resolution and semantic-formula-validation cases.

## 6. Tests, mutants and the token oracle

The three reports record **16/16 `c11a` mutants killed by their intended tests**. Their source digest matches this package. I inspected the mutation definitions and intended assertions; I did not reproduce the executions.

The three disclosed test repairs are substantive:

- The BM25 fixture now corrects away records while leaving their old postings, creating a real ordering discriminator.
- The budget assertion now requires the exact `query_text` route’s skip.
- The tie fixture now gives both items score `1/61`, so version-1 tie order matters.

However, mutation success cannot validate a mistaken oracle. The configuration tests explicitly assert the wrong configuration-2 tuple. The candidate-cap test asserts the post-truncation count/event but never checks that generation stopped or that the omitted candidate remains reachable.

The focused log records **54 tests, OK, no reported skips**. All three mutant shards say their control was omitted and recorded by shard 1—including shard 1 itself. Thus the reports do not provide the promised whole-suite control. No passing whole-suite result at `0848812` was established in this review.

**Token-oracle change:** using the pinned tokenizer for the binding 2,000-token limit is correct. The 2,400 proxy threshold is acceptable as a documented development heuristic; it is not a 2,000-reference-token guarantee. `Tokenizer` still skips when its file is absent, so required evidence runs must explicitly establish that it executed. I verified the test implementation and the focused log, but did not independently recompute the reported 1,772/1,798 counts.

**Missing material 11a evidence:** mixed-group small pages; candidate-cap continuation and bounded work; mid-route deadlines; suppression by intent; coordination retrieval; configuration-2 indexing; valid source-class filters; unavailable-source/model coverage; proposal schema/rendering; continuation snapshot/minimum-position behavior; and the F-I9CR-01 regression. TOPK-1, full PG-1, T148/T167 and the other disclosed unfinished branches remain limits. The workplan’s later case-closure point does not make currently served, nonconforming branches pass.

## 7. Decision

**NO-PASS for increment 11a within its stated scope.**

The decision rests on concrete counterexamples in §§3–5, particularly the wrong configuration binding, ineffective hard caps, lost candidates, oversized pages, suppression bypass and missing coordination population. It does not depend on withholding a verdict merely because the whole suite is pending.

I checked package identity, parent authority, compiler and request handling, eligibility/statistics flow, exact and similarity grouping, ordering, cap/page construction, continuation handling, plan sealing/release wiring, response rendering, configuration wiring, tests and mutation records.

Useful implemented properties remain: eligibility-scoped BM25 inputs, grouping vectors before top-k in `similarity.best`, separate proposal totals, empty support assessments, sealed request text, and release `plan_ref` propagation. These do not discharge the findings above.

Whole-suite success and the intended mutant kills remain required evidence after repair. No contract case closes here; this review grants no owner acceptance, deployment or qualification.

## 8. Required disclosures

**Material findings.** SC-I11A-01–03 and F-I11A-01–11 are the material findings. Their materiality follows from altered retrieval populations, incorrect absence/coverage, violated resource or page bounds, broken continuation, and authority/configuration mismatch.

**Realized results and null envelope.** I produced hash and Git observations, reviewed recorded test/mutation outcomes, and prepared this decision record. I ran no product workload. I did not establish production latency, retrieval quality, concurrency/revocation behavior, complete multilingual correctness, full-suite success, physical confidentiality, host qualification or comparative bench performance. No implementation or retention/projection behavior changed.

**Variants.** I inspected two configured retrieval variants and 16 documented mutation variants, and compared baseline, implementation and report-only commit states. I executed zero variants and selected no model, parameter or configuration. No held-out data was used by me. The author discloses two earlier mutation rounds and subsequent test repairs; their complete attempt count and selection history were not reconstructed. The final 16 reports are not the whole development history.

**Recorded tensions against D1/D2.** I searched local workplans, semantic history, the workplan index, implementation readings and local finding/issue filenames using current/predecessor identities and anchors including D1 1.22/1.20, D2 1.11/1.7/1.3, F-39, F-44, F-49, F-I9CR-01, F625-01, F-D122-01, SC618-02 and SC619-01. I followed relevant ratifications, the core-6.25 ledger, increment-9/10b records and Owner Questions 14. No external native issue tracker or unpublished discussion was reached.

| Record / attributed asserter | Binding and recorded entries retained |
|---|---|
| D1 1.22 ratification, owner decision recorded by Claude | F-D122-01 remains historical-label debt. F-39 requires an accepted D2 realization before author-aware retrieval; the stricter current D2/D3 restriction remains operative. |
| Core-6.25 ledger, Astra | SC618-02, SC619-01 and SC-D2110-01 are recorded closed through cost, budget and unit repairs. Those dispositions do not establish this implementation’s caps. |
| D2 ratification and ledger, owner decision recorded by Claude / Astra | F625-01 remains owner-decided editorial debt under D-135. |
| Ledger and evidence 1.53 | F621-01 is open in the older ledger; evidence §4.2 binds T148 to T167’s same-resource-outcome case, and §4.10 records documentary resolution without an executed pass. |
| Increment-9 review and I-95, Astra / implementation authors | F-I9CR-01 was carried to increment 11 before agent-facing absence. I-203 addresses its identified compilation cause; executed search regression evidence remains missing. |
| Owner Questions 14, Claude reporting reviewer dispositions | SC-I16B-01 remains a scheduling/evidence limit against D2’s sweep-share rule, assigned to 16c. |
| Language-tagging cost finding, Claude | Recorded open, based on single synthetic timings; bears on capture latency and qualification. This review neither reproduces nor closes it. |
| Core-6.25 ledger, Astra | TE-R11, TE-R17, V4-12 and V4-15 retain their recorded upstream/integration limits. This search review does not adjudicate them. |

This message is the review artifact. Filesystem persistence remains unresolved under the requested read-only boundary; the authorized review custodian should retain it. Memory informed review discipline only; current authority and candidate identities were checked afresh.

