# UPMS Slice 1a-core Increment 11a Repairs Review, Independent Round Two (Astra)

**Recommendation: NO-PASS for increment 11a within its stated scope.**

**Reviewer:** Codex, OpenAI GPT-6 family. “Astra” is the requested review label; the precise backend variant is not independently exposed by this harness.  
**Harness:** local shell inspection and read-only Python probes, with bytecode writes disabled. No subagents.  
**Date:** 27 November 2026, America/Chicago; the request is dated 28 November.  
**Governing method:** SSDP **7.2.1**, explicitly assigned by the named implementation workplan.

This review is outside Claude’s family, but is not blind: it uses the first Astra review, Claude’s repair records, and the implementation’s own tests. Those are anchoring and common-mode limits.

No repository files or databases were changed. Existing untracked `.claude/` and `.mcp.json` entries were preserved.

## 1. Subject and decision basis

The inspected worktree remained at:

```text
baseline     9163df5c69e8a60c035f8e965d99aaf4a401daea
tested code  d0a94fea059fedfd08d7a62405f9c54f35ac6de8
subject tip  acce18d1ae2b0a236667adc28ffc1cf5a458f949
```

All **53 hashes supplied in the independent review request match**. Executable source is unchanged between `d0a94fe` and `acce18d`; the latter changes documentation, the mutant inventory and result records.

The repairs substantially improve ordinary window traversal. An independently constructed, read-only probe of the actual `execute` function traversed 601 matching records:

| Window | Items | Cumulative total | Status |
|---|---:|---:|---|
| 1 | 200 | 200 | `lower_bound` |
| 2 | 200 | 400 | `lower_bound` |
| 3 | 200 | 600 | `lower_bound` |
| 4 | 1 | 601 | `exact` |

All 601 identities were reached once. This used substituted storage/evaluation dependencies; it does not establish database integration or rendering correctness.

The NO-PASS rests on remaining concrete counterexamples: hidden-row-dependent coverage, false absence for readable coordination records, unusable orientation responses and their invalid recovery call, incomplete deadline accounting, and the acknowledged continuation failure.

## 2. SERIOUS CHALLENGES

| Challenge | Round-two disposition |
|---|---|
| **SC-I11A-01 — baseline ordering, D2/D3** | **Open.** I-201 still substitutes home scope, constant priority, status, BM25 and recency without an owner-bound realization of the specified task/time dimensions and precedence. Owner Questions 16 §8 requests a decision; it is not that decision. V-32’s discriminating fixtures remain owed. |
| **SC-I11A-02 — absence quantifier, D4** | **Implementation narrowing repaired; wording question open.** `_content` now requires similarity status `evaluated`. This addresses the original unavailable-query-vector counterexample. Whether an unembedded A delta satisfies “no tier unavailable” remains unresolved. |
| **SC-I11A-03 — valid-time capability, D4** | **Open.** Every valid-time filter remains refused. That is safe failure, but does not implement the advertised capability. The owner must define it or revise the slice interface. |

I found no need to declare the entire window architecture impossible. The continuation failure below violates a coherent accepted promise; it is presently a **D4 conformance blocker**, not proof that D3 itself is contradictory.

For Owner Questions 16 §11, the **per-entry reading** of core §7.4 is supported by its explicit “index entry” wording and annex R5’s permission for protected internal shared structures. This does **not** authorize processors to consume tags they cannot satisfy, nor automatically authorize removal of the exclusion. A per-segment ruling would require reconciliation of V-31, T148 and changes to tags after publication. That question remains with D3 and the evidence owner.

## 3. Findings

### F-I11AR2-01 — High, blocking: the new hidden-row checkpoint reintroduces a coverage disclosure

**Owner:** D4, under D1 F-46, D2 §7.2 item 3, annex R5 and T148/T167.  
**Location:** [search.py:701](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:701), `_coordination_population`; projection in `_memory_result`.

**Counterexample, executed with substituted storage and a controlled clock:**

1. Both worlds contain the same readable coordination record.
2. Opening its value moves the clock past recall’s deadline.
3. World A has no trailing hidden coordination records.
4. World B additionally has 256 trailing unreadable coordination records.
5. Both executions report `work_budget`, the same readable population count, the same total and no next cursor.

The actual outcomes differ:

| Field | World A | World B |
|---|---|---|
| `population_records` | 1 | 1 |
| `records_complete` | `true` | `false` |
| Coordination-population skipped part | Absent | Present |
| Projected coordination count status | `exact` | `lower_bound` |

A control with 255 hidden records matches World A.

The deadline was crossed at the **same readable operation**, before the added hidden work. This is not merely hidden work causing one execution to finish and another to become budget-limited: both are budget-limited, but the explanation and count status disclose the hidden-row checkpoint.

R8-1 restored bounded checking, but broke the stronger confidentiality property claimed for R6-1/R7-1.

**Bounded repair:** keep cancellation checkpoints, but make the projected population-completion state independent of whether hidden rows happen to trigger one. Re-derive completion and stop reporting together at this owner; merely moving another check across `authz.readable` repeats the previous defect family. Add same-stop two-world tests with trailing hidden populations across the 256-row boundary, comparing the complete coverage projection.

### F-I11AR2-02 — High, blocking: a readable coordination record disappears when its key is unreadable

**Owner:** D4, under D1 F-46 and D4 §§10.3–10.5.  
**Location:** [search.py:724](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:724); [coordination.py:166](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/coordination.py:166).

`load_key` returns `None` when the key’s record is unreadable. Search then executes `continue` without recording incomplete coverage. The coordination record’s own eligibility does not require eligibility of that key.

**Concrete trajectory:** retain a readable commitment containing the queried text, make its registry key unreadable, and keep the relevant exact and similarity infrastructure available. Search silently removes the commitment before matching it.

A read-only probe through the actual `execute` and `_content` functions, with substituted storage, produced:

```json
{
  "total": {"value": 0, "unit": "item", "status": "exact"},
  "complete": true,
  "coordination_population": 0,
  "skipped": [],
  "absence": "No item of the population satisfies the plan at these versions.",
  "status": "complete"
}
```

This confirms that **F-11B-R2-09 applies to 11a**. The inspected 11b file records `key_unavailable` and clears completeness; that change is absent from this subject and cannot close this finding here.

**Bounded repair:** port or independently implement the incomplete-coverage treatment without exposing the key’s identity or hidden fields. Preserve the distinction between an unreadable key and its readable dependent record. Test text, revision-ID and key-dependent retrieval, including the absence predicate.

### F-I11AR2-03 — Medium, blocking: a one-item orientation response exceeds its bound, and the offered recovery call is invalid

**Owner:** D4 response construction and delivery, consuming D2 §7.3.  
**Locations:** [search.py:1680](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:1680), `_content`; [reads.py:162](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/reads.py:162), `fit_page`; `_memory_result` and `delivery.read`.

I measured the actual JSON and text constructors using:

```text
o200k_base / tiktoken 0.14.0
encoding SHA-256:
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d
```

The fixture used one scope, one exact event, one lexical route, query and excerpt `"x"`, 26-character identifiers, no proposals and no continuation. Tokens were issued with a synthetic public test key, fixed nonce and fixed contemporary timestamp.

| Serialization shape | JSON | Text | Charged content |
|---|---:|---:|---:|
| Favourable shape with all watermark slots null | 1,547 | 156 | **1,703** |
| Three published-tier watermark tokens | 1,988 | 156 | **2,144** |

The null-watermark row is a favourable serialization comparison, not a claim that every other state in that fixture describes a realizable complete search.

The trace is decisive:

1. `_content` offers the one item to `fit_page`.
2. `fit_page` counts **JSON plus text**, correctly.
3. At 1,500 tokens, no page fits.
4. `_content` raises `NothingFits`.
5. `delivery.read` converts that into an envelope-only result.

The offered call is:

```json
{"tool":"upms_search","args":{"page_size":1},"estimated_content_ref":null}
```

Passing those arguments to the actual validator gives:

```text
plan_invalid {reason: query_text}
```

Thus F-11B-R3-07 is **confirmed for an ordinary one-hit response shape**, and the invalid recovery call is confirmed directly. These measurements are not a mathematical proof that every possible identifier, item kind and compliant encoding exceeds 1,500 tokens.

**Bounded repair:** make the recovery call executable and preserve the original search intent or a valid saved-plan reference. Then reduce response overhead or obtain an owner-approved representation/budget change. A `page_size: 1` suggestion cannot solve a failure already measured at one item. Add pinned-tokenizer tests for minimal successful orientation delivery and its failure/recovery path. Do not increase the class bound silently.

### F-I11AR2-04 — High, blocking: query embedding receives a separate time allowance before the search clock starts

**Owner:** D4, under D2 §7.4 and D4 §10.3 item 7.  
**Locations:** [search.py:1480](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:1480), `_query_vector`; [search.py:794](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:794), timer initialization; `embedding.request_vector`.

`search` computes its query vector before calling `execute`. `execute` starts a fresh class deadline. The embedding owner separately permits `FOREGROUND_SECONDS = 1.0`; it receives no remaining search deadline.

**Controlled-clock counterexample:** substitute a successful query inference that advances time by 0.8 seconds, then enter orientation execution.

```text
query inference:          0.8 s
orientation engine cap:   0.2 s
execute elapsed:          0.0 s
budget events:            []
```

This was an in-memory control-flow probe, not a measured model latency. It demonstrates that the elapsed time is excluded from the class-cap accounting. The 1-second inference timeout is neither orientation’s 0.2-second cap nor a shared remaining allowance.

I found no accepted exemption for this stage. I-207’s block-decode, sort and connection limits do not state this separate allowance.

**Bounded repair:** establish the effective deadline before query work and propagate its remaining allowance into cancellable inference and subsequent execution. Test expiry during query embedding and cumulative expiry across embedding plus scanning. Retain the separately measured processing-accounting quantities.

### F-I11AR2-05 — Medium, blocking: the first-block continuation failure remains a contract exception without ratification

**Owner:** D4 against core §9.5 and D4 §16.  
**Location:** [search.py:1003](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt11a/src/upms/search.py:1003), through the unordered-window handling at line 1051; `_content` continuation construction.

This is the unresolved portion of **R5-1**, now described accurately in I-207.

**Concrete trajectory at the default 256-item first block:**

1. An indexed segment contains earlier keys `r0–r2`; the delta contains `r3–r4`.
2. All match the query and fit inside the first block.
3. E1 scans the delta first, confirms `r3`, then reaches the budget before deciding `r4`.
4. The earlier segment is also undecided.
5. The smallest undecided group is the first group, so the window becomes unordered.
6. Search keeps `r3`, reports a lower bound and `work_budget`, but clears both continuation positions.

The remaining keys are unreachable through this answer’s continuation chain. A repeated identical request can reproduce the same boundary.

Reporting the loss honestly is an improvement. It does not satisfy core §9.5’s promised continuation, or D4 §16 when the unordered window also trims checked candidates at the candidate cap.

**Bounded repair:** retain resumable progress sufficient to avoid repeating the same indivisible work, or obtain an explicit owner revision permitting this terminal partial-result outcome. An identical non-progressing cursor is not a repair; neither is an unapproved cap increase.

## 4. Disposition of the first Astra findings

“Repaired” below means the identified mechanism is addressed by inspection, with the stated probe or recorded-test evidence. It does not mean an entire evidence case is accepted.

| Finding | Disposition at `acce18d` |
|---|---|
| **F-I11A-01** configuration and indexing | **Repaired for the identified defect.** Configuration 2 is `(embedding 2, ordering 1, guidance)`. The served version reaches scheduling, worker requests, status and read coverage. The ordinary-scheduling test supplies materially better evidence. |
| **F-I11A-02** candidate cap and lost tail | **Substantially repaired; not fully closed.** The normal key-ordered chain works, including the 601-record probe. F-I11AR2-05 preserves a terminal continuation failure. Oversized groups remain a separately disclosed presentation limit. |
| **F-I11A-03** elapsed caps | **Partly repaired; open.** E1/E2, statistics and similarity have checkpoints. Blocking work and population preparation still have stated limits; F-I11AR2-04 identifies an additional unshared query-inference allowance. Hard-cap conformance is not established. |
| **F-I11A-04** page-size overrun | **Repaired.** Proposal places are bounded by `min(page_size, 5)` and exact allocation is nonnegative. Tests cover sizes 1–5 with both groups. |
| **F-I11A-05** suppression intent | **Repaired for the identified defect.** Suppressing intents select the proactive eligibility route before population construction; explicit recall retains labeling. Tests cover all five intents and similarity. |
| **F-I11A-06** missing coordination population | **Partly repaired; open.** Native coordination records now participate in text and identifier retrieval, but F-I11AR2-02 still silently removes readable records. |
| **F-I11A-07** source-class vocabulary | **Repaired.** Direct validation accepted `A,R,X,C,M` and rejected `U,D`. |
| **F-I11A-08** snapshot and minimum position | **Repaired for the original examples.** Continuations bind position, constrain later commits and reject a later minimum with restart required. Current eligibility changes and rendering-key movement remain disclosed limitations, not a proved general stable-snapshot result. |
| **F-I11A-09** dishonest/silent coverage | **Original mechanisms repaired; broader property open.** Unestablished quantities use `not_evaluated`, similarity omissions are named, and watermarks are projected. F-I11AR2-01 and -02 are remaining coverage failures. |
| **F-I11A-10** proposal schema/rendering | **Repaired for the listed omissions.** Proposals use the common item fields and text includes attribution and spans. Full X24 remains deferred. |
| **F-I11A-11** compiler resolution/validation | **Repaired for the actionable mechanisms.** `this session` resolves; semantic compilation precedes plan recording; `x AND —` is refused at position 6. **Correction to the first review:** `!!!` is a representable fallback trigram here, so that particular example did not demonstrate an invalid lexical leaf. Declared-referent coverage remains deferred. |

## 5. Disposition of Claude-round findings

| Record/finding family | Independent disposition |
|---|---|
| **N-1** unstable windows; **N-2** cap on formula leaves | The replacement key stream and cap on combined candidates address these causes. Normal traversal is supported by the probe and recorded tests. |
| **N-3** later exact candidates proposed as similarity-only | `_exact_elsewhere` checks undecided candidates; uncertain proposals are withheld and reported. The identified cause is repaired. |
| **N-4**, **N-7** population cost and deep-window reachability | Improved, with remaining resource limits. They do not establish a hard cap or universal progress; F-I11AR2-04/-05 apply. |
| **N-5** structural coordination absence | The structural-member guard addresses the original example. It does not cover records silently removed before that guard: F-I11AR2-02. |
| **N-6** A delta and absence | Open owner question, retained under SC-I11A-02. |
| **N-8**, **N-9** ordering identity and later-window embedding | Addressed by explicit evaluation-ordering metadata and no query-vector computation for later windows. |
| **N-10**, **R3-7**, **R4-8**, **R5-6**, **R6-6** test weaknesses | Several discriminators were strengthened, and later mutant results support those repairs. They are not blanket test adequacy: the hidden-row boundary, real class budgets and orientation response size remained uncovered. |
| **R3-1**, **R4-1**, **R4-2** frontier and identifier loss | Frontier clamping and identifier-first resolution repair the ordinary cases. Keeping checked first-block hits is repaired. The no-continuation residue remains blocking as F-I11AR2-05. |
| **R3-2** carried unknown | Repaired: the continuation carries prior incompleteness. R4-7’s conservative persistence of `unknown` is an acceptable limitation. |
| **R3-3**, **R4-3** rendering/source separation | Repaired for ordinary groups by shared keys and group-end cuts. This does not close the explicitly exceptional oversized-group case or prove stability when eligibility changes. |
| **R3-4**, **R6-3** repeated block cost | Correctly disclosed, unmeasured. Acceptable as a development-performance limitation; insufficient evidence for the hard-cap claim. |
| **R3-5**, **R5-3** pruning incidents | Within-evaluation undecided marking is repaired. Cross-block containment remains a stated limit; it cannot support complete-execution claims after an incident. |
| **R3-6**, **R3-9**, **R4-6** omitted proposal/coverage fields | Addressed by reporting withheld proposals, record counts and null fields. |
| **R3-8**, **R8-1** checkpoint coverage | Checkpoints were added. R8-1’s particular repair causes F-I11AR2-01. |
| **R3-10**, **R4-4** eligibility and moving keys | Disclosed limits, not an independently demonstrated no-skip/no-duplicate guarantee. A reachable duplicate or silently omitted eligible item still requires repair or owner-bound continuation semantics. |
| **R4-5**, **R5-4** BM25 query-unit treatment | The word-position sum and best-ngram rule implement the revised I-200 reading. No retrieval-quality conclusion follows. |
| **R5-1** terminal unordered window | **Still blocking**, F-I11AR2-05. |
| **R5-2** other incompleteness clamping budget progress | Improved across evaluations; conservative extra work within a stopped evaluation is an acceptable disclosed limitation. |
| **R5-5** oversized group | Later keys are no longer simply discarded, but the disclosed copied-text/rendering-label residue is not accepted as faithful presentation. Retain source comparison across the cut or withhold uncertain presentation. |
| **R6-1**, **R7-1** hidden coordination coverage | Earlier count/scope leaks are repaired, but the confidentiality claim is **not closed**: F-I11AR2-01. |
| **R6-2**, **R6-5**, **R7-2** ahead identifiers and unordered trimming | The identified cap accounting and trim-count defects are repaired. |
| **R6-4**, **R7-3** documentation | I-207 now states the first-block exception accurately. Owner Questions 16 §§5–6 still contain older summaries; §§8–11 must not be mistaken for ratification. |
| **R8-2** tagged record poisons E2 segment | Addressed for newly built segments under the current empty tag registry. Existing pre-repair segments, caller-less evaluation, later tag authorization and mixed tag audiences remain outside that closure. |
| **O-1**, **R8-3** hidden-only A segments | The `covers` predicate now precedes body fetching and version diagnostics. This is a substantive repair; its dedicated regression remains absent. |
| **R8-4** whole-suite regressions | Recorded repaired: the later whole suite reports 944 tests OK. |
| **R7-4**, **R8-5**, **R9-3** remaining evidence gaps | Still material in the named branches. The new checkpoint counterexample demonstrates why the missing boundary test matters. |
| **R9-1** excluded E2 records in caller-less evaluation | Retained internal-path limitation; not a demonstrated reader disclosure under the current registry. Must be repaired before that path supplies reference correctness or excluded records become readable. |
| **R9-2** V-31 and tag interpretation | Owner/evidence issue remains. Tests with a patched satisfiable-tag registry do not realize the production configuration’s positive-tag branch. |
| **O-2**, **O-3** layout and existing-segment residues | Not closed. Their recorded observations remain applicable limits; this review did not independently realize the merge-layout trajectory. |

The named Claude records are useful repair evidence. Their PASS recommendations do not supply independent acceptance.

## 6. Judgments of readings and owner questions

- **I-200:** eligibility-scoped statistics are supported by R5. The revised unit treatment is coherent; constants and byte-length normalization remain bench choices.
- **I-201:** remains proposed under SC-I11A-01.
- **I-202/I-203:** acceptable bounded compiler choices. The Chinese-query regression improves the evidence for the earlier analyzer defect.
- **I-204:** cold-start uncertainty and distinct cap events are appropriate. Actual deadline coverage and continuation remain incomplete.
- **I-205:** the stronger absence check repairs the original narrowing. The A-delta question remains.
- **I-206:** mutating-command refusal is supported. Blanket valid-time refusal remains SC-I11A-03.
- **I-207:** ordinary stable-population windows are substantially improved. Conservative `unknown`, disclosed repeated work and explicitly incomplete incident results are acceptable development limits. Terminal loss of required continuation is **not an accepted interpretation of the current contract**.
- **I-208:** native coordination matching is useful and explicit structural incompleteness is appropriate. Silent removal because of an unreadable key is unacceptable.
- **I-209:** later case closure and qualification may remain deferred. Defects in currently served 11a behavior cannot be deferred merely by naming 11b.

**Owner Questions 16 §9:** do not accept the current exception as conformance without revising the governing promise. Measure first-block frequency, but measurement cannot itself authorize omission of continuation.

**Owner Questions 16 §11:** prefer the per-entry interpretation, while preserving processor eligibility and reader-output noninterference. Keep the current exclusion bounded to its actual guarantee. An eventual tag-registry change needs explicit invalidation/rebuild or another mechanism preventing excluded-but-now-readable records from being treated as exact nonmatches.

## 7. Tests, mutants and applicability

The source digest recomputed from the actual `.py` and `.sql` tree matches all four round-nine reports:

```text
7cd297bedca622ceae85ec1fb06226f06370d5da59f9a7bb6547b9a10943faec
```

The recorded outcomes are:

| Evidence | Observed record |
|---|---|
| Whole suite, `wt11a_unix7.log` | **944 tests**, 3320.759 seconds, `OK`, `unix exit 0` |
| Earlier `r5` mutant records | 51 rows, **47 killed**, four survivors |
| `r9` mutant records | 58 rows, **57 killed**, one survivor |

The four earlier survivors correspond to the documented strengthened discriminators. The later records identify intended-test failures for the 57 kills.

The removed `c11a_r5_identifier_past_frontier` mutation preserves the capped-window answer set in the explained trimming case. Its removal is defensible as redundant coverage of that specific answer-set property. However, “more re-work” is not universal equivalence under a time budget: continuation position and resource behavior are observable. The raw outcome remains **57/58**, not 58 executed kills.

All four mutant reports, including shard 1, say the control was recorded by shard 1 while omitting it there. The separate whole-suite log supplies the reported control evidence, but the reports’ control-reference wording remains inaccurate. The compact log does not itself bind the source hash or enumerate every test’s environment; commit and model/tokenizer attribution also rely on the accompanying records.

Material evidence limits:

- `SearchCase` ordinarily substitutes **60-second** work budgets.
- The R7-1 test stops before population scanning; it does not exercise the newly failing trailing-hidden-row boundary.
- The E2 two-world test excludes similarity parts and covers a new build, not every publication/tag-transition case.
- CM-7’s pinned-tokenizer check bounds **tool definitions**, not search answers.
- TOPK-1, full PG-1, T165, X24, DENY-1 and complete T148/T167 remain incompletely realized as documented.

I did not rerun database tests or mutants because their fixtures write databases and temporary files, contrary to this review’s read-only boundary. I also avoided importing the ordinary test stack: `test_daemon` performs a temporary-directory/socket probe at import time.

## 8. File bindings

Paths use `A/ = workplans/active/` and `W/ = .dev/wt11a/`, relative to the repository root. “Read” includes relevant excerpts and diffs; it does not imply every line was exhaustively reviewed.

The complete supplied 53-file manifest was verified against:

```text
A/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent.md
05ee9051056efaefaa4f8eb7b92d141f5d5083b7c8655257002943d2db5f0811
```

The six supplied increment-10b mutant reports were hash-checked only and do not support the substantive conclusions here.

### Authority and review material read

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `A/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` | `118a57bdbd0b5f57c96577809ad0b3e73c5f83d89465d6d28c02e0676103450a` |
| `A/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md` | `dab0a0bbf5cf7d5c5033596f1a48b9e90d954ba0056cb913f9ff7e7b11d20d16` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md` | `ce9bd37f67efe82339763c09cc1c70a358b96dcdf82aaf66ac86cb247d5bc5e3` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_4_Claude_Review.md` | `ecd5274c57ef359022aac0dbc5db64aec0298ea0ac951417454c128f19a2968e` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_5_Claude_Review.md` | `dce65c4e6746158de3d9b983c35084c1082a25147e1c8e786ab5c7c86ecb75f2` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_6_Claude_Review.md` | `f6811aa3775e2db2e075367f1c810a07feea8579a9a464c6e8fd7bd809b95b46` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_7_Claude_Review.md` | `8fd2d3d80817f2352a906c1da142c3f1eb5af2f34764a528d13c07362b9d403b` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_8_Claude_Review.md` | `753f99c63b24612f20b0ecbbfb64f99fc8ecfe4711055b8987d1b1f4b31737e3` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Repairs_9_Claude_Review.md` | `0f45ce28d3e635fbe56afc3fd505171265d25eb70850e2fe4d435c38e6de79a3` |

### Implementation and tests read

| File | SHA-256 |
|---|---|
| `W/src/upms/README.md` | `02d1d2cb04f9866afb713602b63931777ac8aff5f34f92bddec02bb7b2067717` |
| `W/src/upms/config.py` | `62e3c2ab4e0e6ca237c181fde29c8719b45995dc268634abb1a7d91cb11e2887` |
| `W/src/upms/daemon.py` | `54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a` |
| `W/src/upms/e2.py` | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `W/src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` |
| `W/src/upms/index.py` | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` |
| `W/src/upms/index_jobs.py` | `997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d` |
| `W/src/upms/mcp.py` | `f994b9bc416c8337d147a1c47e359aff4dae1f8cafba496d2f5ebdc073add070` |
| `W/src/upms/reads.py` | `3b1b76d5b86abf6f6b0e57a6a39e1ed8c8cd793398b52f9f5fd5bef2722802cd` |
| `W/src/upms/restore.py` | `96560e79b8c869336037b7078a73e39089291aa8e096e78352df0c87cd349841` |
| `W/src/upms/restore_coverage.py` | `d8fcc4dacbdc349dbd30d007106dc715f754b952a995ea264dcd7b651625e6df` |
| `W/src/upms/search.py` | `8a0bfc45fd8933203800d26138da48013fda62950631f584c167b6633cdeeccd` |
| `W/src/upms/similarity.py` | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` |
| `W/src/upms/worker.py` | `c302e37973352dc5d67d571d77746f72faaca0af17fc7ddfa5fd218e5bcd95f3` |
| `W/src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` |
| `W/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| `W/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `W/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `W/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `W/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `W/src/upms/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` |
| `W/tests/README.md` | `4101df2009eea32ac336a492e61d8c4bb6da3c3890f58452f8da263f55a2ef48` |
| `W/tests/review_mutants.py` | `cb2bf2169ad42cea48bfb703b87a81770d0eb5e644869284480ee7bab1e49ed1` |
| `W/tests/test_coordination.py` | `fd1d32ada089386223964a06e79eb177d52f3a6720da061bc72ab1018586e352` |
| `W/tests/test_increment11a.py` | `4e480e4aa49f6fc672dbd6dad22351c3891e463280860618719e2d305ffe9ba7` |
| `W/tests/test_increment11a_db.py` | `b04a853b756fac58dae8cfcb04e654561e73b4cd26e05b76cc2f7bc048572ee9` |
| `W/tests/test_index_e2.py` | `9e449b4734f686c899cc5cbee03224a74f879780a759918fc3e58b28f23f280e` |
| `W/tests/test_lifecycle.py` | `cf401e8643a1c72325744dbd1d391e515012ce680b1ec175c0801cf83c51bc26` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |
| `W/tests/test_skeleton.py` | `be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43` |
| `W/tests/test_daemon.py` | `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1` |

### Results and supporting records read

| File | SHA-256 |
|---|---|
| `W/tests/review_mutants_result_increment_11a_r5_shard1.md` | `1f73bc951ff4da01b5b8ccccf8627a32ef223d8f79ea4bf69780557bb1c81bd7` |
| `W/tests/review_mutants_result_increment_11a_r5_shard2.md` | `1304bb9d092c057228d5a7209f6e0d8c5d187f51ff56a8bce124c7d4fa713840` |
| `W/tests/review_mutants_result_increment_11a_r5_shard3.md` | `6261fb61ca76527893354039d20927ab16c63f48c79a45ecebbebec24b5f44ec` |
| `W/tests/review_mutants_result_increment_11a_r5_shard4.md` | `cc419a78fe008c53e67b32155ff334a5b616e97a8c507e0c05a2159a140726d7` |
| `W/tests/review_mutants_result_increment_11a_r9_shard1.md` | `31c30eb499a537d9021a2ea9441280e1465803bb15507446ba7f88401f3a6141` |
| `W/tests/review_mutants_result_increment_11a_r9_shard2.md` | `9ad195100d1f0896a8b840e33d05dc38bfea43112fcb53184639ba37a130e655` |
| `W/tests/review_mutants_result_increment_11a_r9_shard3.md` | `48365184468473a90de0dfd0b33be8f74a6774bbc7f56660a33e1729881b0431` |
| `W/tests/review_mutants_result_increment_11a_r9_shard4.md` | `51296ea2a644d49d9420b8fd8c25c94044c4c611030b5753151fb51107f68951` |
| `.dev/logs/wt11a_unix7.log` | `a93198846961bc9c0b3f3d455bcb729456ff4b40cb44721f034935dfd5d48a90` |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` |
| `.dev/wip/oq17/draft.md` | `026063dcf33d5458b08be6a2b4fc851eefff6317c7d6e4049155af18c25f00ca` |
| `.dev/wt11b/src/upms/search.py` — cited comparison only | `f04318b4fc52b8181ecd96016b8e6c4cd64b3163ec3dbc5f53812a899bc38d1d` |
| `A/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `A/UPMS_Owner_Questions_14_2026-11-25.md` | `f9179a2281a12bcaaa9c5d84013d0845a2174942ea415759301ab365d17282c7` |
| `A/UPMS_Owner_Questions_15_2026-11-25.md` | `540cf51b56b8a92cae1c878d5b35a2479fac407e9a9e05a77af689e889092c6d` |
| `A/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `workplans/README.md` | `90e1726cf2140b152f624aa30510bdfa3c8074470cae6471195e9d277253d3ea` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

## 9. Required disclosures and recorded tensions

**Material findings:** F-I11AR2-01 through -05, together with the retained challenges and explicitly unclosed residues above. Materiality follows from confidentiality, false absence, unreachable results, unusable response/recovery behavior and resource-contract violations.

**Realized results and null envelope:** I produced hash/Git observations, controlled in-memory executions, validator results and pinned-tokenizer measurements; reviewed recorded test/mutant results; and prepared this decision record. The probes exercised actual product functions with explicitly substituted dependencies. They are not daemon/database integration runs.

I did not establish production latency, first-block-stop frequency, model inference timing, retrieval quality, concurrent revocation behavior, complete E2 migration/tag-transition behavior, full T148/T167, physical confidentiality, deployment qualification or full-suite reproducibility. No retention or projection behavior was changed.

**Variants and selection:** yes. This review evaluated:

- three hidden-row populations—0, 255 and 256—under two controlled class/clock settings;
- six token-size configurations: two watermark shapes under three identifier/timestamp settings;
- one 601-record window trajectory;
- one unreadable-key trajectory;
- one query-inference deadline trajectory, after correcting an incomplete storage stub in its first harness attempt;
- direct configuration, class-vocabulary and compiler cases.

No implementation variant was installed or selected. No held-out workload was used. Cases were chosen adaptively to distinguish mechanisms, not to estimate prevalence. The author’s full development search is unknown; the 51 earlier and 58 later mutant rows overlap and are not 109 independent trials.

**Tension search:** I searched active workplans, the workplan index, semantic history, review headings, implementation readings and local issue/tension filenames using the current D1/D2 identities, predecessor references exposed by ratifications, and anchors including F-39, F-46, F621-01, F625-01, F-D122-01, SC618-02, SC619-01, SC-I11A, SC-I16B-01 and SC-I10B-04. I also followed the specifically supplied 11b observations.

| Recorded home / asserter stated by the record | Binding and retained status |
|---|---|
| D1 1.22 ratification; owner decision recorded by Claude | F-39 permits only an accepted D2 realization of author-aware retrieval. Current stricter D2 remains operative. F-D122-01 is carried editorial debt. |
| Core-6.25 ledger; Astra | SC618-02, SC619-01 and SC-D2110-01 are recorded closed at the documentary level. Those entries do not establish this implementation’s deadline accounting. |
| D2 ratification and ledger; owner decision recorded by Claude / Astra | F625-01 remains owner-decided editorial debt under D-135. |
| Ledger, annex 6.28 and evidence 1.53 | F621-01 is open in the older ledger; the later annex binds both complete and same-stop comparisons, while evidence records documentary reconciliation without an executed pass. The same-stop clause directly applies to F-I11AR2-01. |
| Owner Questions 16 and the first Astra review; Claude reporting Astra / Astra | SC-I11A-01–03 remain owner questions; no ratification closing them was found. |
| Owner Questions 15 and round-nine review; Claude | SC-I10B-04’s processor/tag issue and the E2/V-31 extension remain relevant. Test-only satisfiable tags do not resolve production authorization. |
| Owner Questions 14; Claude reporting review findings | SC-I16B-01’s sweep-share realization/evidence questions remain assigned downstream; not adjudicated here. |
| Language-tagging cost finding; Claude | Recorded open, based on synthetic single timings. It remains a capture/qualification limitation, not evidence of search performance. |
| OQ17 draft and inspected 11b comparison; Claude | The response-size observation was provisional; this review supplies measurements. The unreadable-key defect is present in 11a despite the 11b repair. |

No external native issue tracker or unpublished owner discussion was available through the discovered tools. This limits the tension search; it is not a claim that no other tension exists. Recorded asserters and owner decisions are attributed as their files state, not inferred from filesystem ownership.

**Final decision:** **NO-PASS for increment 11a within its stated scope.** The recorded suite success and substantial repairs do not close the counterexamples above. This grants no contract-case closure, owner acceptance, deployment approval or qualification.

This message is the review artifact. Under the requested read-only boundary, filesystem persistence remains for the authorized review custodian. Memory informed review discipline only; candidate and authority identities were checked afresh.

