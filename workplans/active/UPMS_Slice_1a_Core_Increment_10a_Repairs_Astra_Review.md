# UPMS Slice 1a-core Increment 10a Repairs Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex API harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is **additional, same-family review**: Sol and I share the OpenAI family. It does not satisfy the outside-family review requirement.

The review was read-only. I ran no tests, imported no UPMS application modules, changed no files and launched no agents. Counterexamples below are source-derived trajectories, not reproduced execution results.

## 1. Files and hashes checked

All **35 supplied hashes matched**, including at the final recheck. The recomputed source-tree digest matched the reported suite’s subject:

```text
2e0865c129ff04c73077ba9189307a5a7aa58085d3083eb76010f9e510b04e81
```

The repair implementation is commit `e75e98a`; the review request is at `f549705`. I inspected the repair delta against `623fa9e` and the changed-file mutant selection against increment 9’s `8edc206`.

In the lists below, `W/` means `workplans/active/`, `U/` means `src/upms/`, and `T/` means `tests/`.

### Supplied package

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  W/UPMS_Retrieval_Method_D2_Candidate_1_11.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  W/UPMS_Architecture_Manual_Review_Candidate_6_29.md
fdb9c73130bf6630b7b940bed2154c7f51415ec7562a9e959155cf00a5c114d5  W/UPMS_Review_Request_Slice_1a_Core_Increment_10a.md
b1b7bc710ef1d4f2b9cb947bac11e7371c7161cd0f919d86bf5d992a3f350d9b  W/UPMS_Slice_1a_Core_Increment_10a_Claude_Review.md
5e4313f7d81fbc3432febbb10520ab2c90886f862aece6c7e6beec6acaec2a0b  W/UPMS_Slice_1a_Core_Increment_10a_Astra_Review.md
a3339ad6c1fa5752a41c55df6efb652b8ea588401932b798173c91aeae86b193  .dev/runs/s10ar1/brief.md
56aacae4ce7621fe83cc86cd6ddeca77997489d42f40d5c45748792161d9b990  .dev/runs/s10ar1/report.md
b165205e535f5064a2f3d23e840c3d88b5fa9a523efc6e89e94c3cd74749ee56  U/README.md
f5036d02ddedfc949062386e87c06d31a6b7bbe2059b46a2e9c682545c3ea8eb  U/db/migrations/0010_rendering_extent.sql
cb8d40d94cc9c405ff4bda38805327122f053b64517d9cbdbf824d4e440cc88d  U/e2.py
661ea8c9744752d178b0acbd11bc1e53cd5dfa1cbf0e78ed2e3dcbaae9041880  U/eq.py
1a92bd5262a51fb305bcb75fa96ec989eac1da7fd73815b3f76c4425af5463da  U/index.py
e6fa13dc52ef32084c82749c6f318adb00731a667a49955da9fd94c08e5996e6  U/index_reference.py
45ac527369e4944d51e6815d6f7dbe327dcdda80fd7e75fd807cc610a85a1a9a  U/index_jobs.py
66a7f60f8ed03950d3bf9a142252d7acdc639005691e91f352dc6a5f72f3462b  U/lexical.py
3b54c2f1c6f3d8f2f6129a0cc6052e2853126cb7b4d05390545fe402018707c3  U/capture.py
19eb0a3858389d3deb63bc6797bd83e4daeaadf3032627f1436598dfb942ce8a  U/worker.py
a18e5c669d4beeaef9b6dca257795964c624747c5eae87224ac7841200521b28  U/daemon.py
b1a93dea7023c7ca73e26aae2ba05731335bd387995dbed0dfc2ed61789f8f8d  U/cli.py
a1b76729e6c6f1e28b5df41c1c5f4509cf86ae3a212d77bf3b88ee5ec24834e9  U/restore.py
c2a974987485a3891350a382bdcb365f6cc8c8ff2ec88dd4f0272857f0dc2c0b  U/db/migrate.py
40bea02e405dac36736372d78e8a0da3b6eba1edd44c4bc486068e477575ff40  U/rendering.py
cf33fbccb7c2e44a2dd822219aaeda19c0695377fbe1ef8276cabebeae8c814c  U/authz.py
cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599  U/mcp.py
338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65  U/reads.py
4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192  U/analyzer.py
821453374c666b8af2d44e26386e4600ee318b9a39cd59558cd1ef9773a04d82  U/db/migrations/0009_rendering_e2.sql
a6a244a65d3724d328e8d66542b1c79168f4cdb443100de355cbd54ebbf0438f  T/test_index_e2.py
d8a133ad76c4b6889406913bb824c8dbd19b8c1379802d95db3cfc79e63561d0  T/review_mutants.py
a2e7818d95f948f482949dfd8b19e2c8ccc32011aa698400e2ab6325b4cebcfe  T/README.md
423c1ee23e748b76902b31f066900a37ab557673bdd0ba5e02f427b5f4abd166  T/test_index.py
4287403edf73b997f17acb08938ba93bacd678fb00eb34530c2a76580e66b776  T/test_skeleton.py
```

### Additional bindings checked

```text
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
6a8902de734e4a43436caa7009538ba6ce83b8bf14f36e4fa85951df2bcf1a4d  W/UPMS_Owner_Questions_10_2026-11-23.md
024873261b435d08f780d28d8b4d4828943262689b1a879fc64ca2f64e938153  W/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md
9669e32ec43d8343bae478479ebdb9058eecb8e6325b85d570d63cf305d4c0e8  W/UPMS_Slice_1a_Core_Increment_9_Second_Repairs_Astra_Review.md
f3e096c6a07a7e6243ab1005da4282f204991ee40b2a785afa49061e7804efb6  W/UPMS_Slice_1a_Core_Increment_9_Second_Repairs_Claude_Review.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
```

Hash verification establishes identity, not semantic acceptance or successful execution.

## 2. SERIOUS CHALLENGES

**No new upstream Serious Challenge is established.** The decisive new defect violates coherent accepted representation semantics; it does not justify weakening them.

**SC-I10A-01 — partially resolved at implementation level.**

- The out-of-enumeration `via: declaration` is removed.
- Rendered extraction facts now use `rendering_insertion`.
- Recorded terms, referents and tags use `original`, with `kind` identifying the actual field. This is a defensible mapping within the accepted enumeration: it does not assert that a tag was extracted from original text.
- The E2 segment tier and `extractor_version` remain documentary reconciliation for D4 §5.2. I retain the bounded editorial disposition; this review does not amend the accepted schema contract.
- The fallback’s use of `original` is separately defective, as F-I10AR-01 demonstrates. Enumeration membership alone does not establish truthful provenance.

The R-24/§9.2 terminology issue remains editorial. Deterministic extraction with a manifest is not evidence that a model was invoked.

**SC-I9-01 / SC-I9C-01** and **SC-I9-02 / SC-I9C-02** remain with the owner: conflicting delta definitions and the unconditional publication-cadence bound. Nothing in these repairs closes them.

## 3. Disposition of my first-round findings

| Finding | Disposition |
|---|---|
| **F-I10A-01 — double negation loses rendering witnesses and states absence** | **The original counterexample is repaired in source.** `e2.compile_plan` pushes negation to literals; positive literals retain witnesses. The double-negation and both De Morgan fixtures cover the requested insertion-only and mixed cases. The broader truth-to-presentation boundary remains defective under the new fallback: F-I10AR-01. |
| **F-I10A-02 — stale historical mutant anchors** | **Repaired at definition level.** Both originally identified anchors, and the three additionally identified anchors, now bind current enforcing expressions. All 342 definitions have valid sequential anchors. Actual intended-test kills remain unverified. |

For Claude’s blocking finding, **F-I10AC-01 is repaired at source-review level**: extraction covers the whole rendering, structural truth uses confirmed postings independently of reportable facts, and copied facts are suppressed by kind, value and projected range. The two original mixed-plan counterexamples now follow the required truth values.

## 4. New findings

### F-I10AR-01 — High, blocking: the fallback reports a rendering-only satisfaction as an original-text match

**Locations:**

- `src/upms/index.py:257–262`: `original_fact` labels the fact `via: original`, `representation: original`, and names the original revision.
- `src/upms/index.py:340–345`: lexical fallback adds that fact without establishing that the original satisfies the predicate.
- `src/upms/e2.py:340–355`: mixed/structural fallback does the same.
- `src/upms/index_reference.py:193–202, 370–378`: both reference paths reproduce the fallback.
- `tests/test_index_e2.py:215, 250–257`: the new fixture explicitly expects the wrong original identity.

**Authority:** D1 1.22 Definition 16.2; D2 1.11 §§3.1 and 4.3; annex R7.3 and RT13; D4 §9.4. A rendering’s route match is a fact about that rendering, with an original citation. It is not automatically a route match on the original.

**Concrete counterexample:**

1. Original revision E contains `He fixed PR #123.`.
2. Rendering R inserts a space inside `fixed`, producing `He fi xed PR #123.`.
3. Both representations are available and evaluated under the English analyzer.
4. Evaluate:

```python
Not(Term("fixed"))
```

E is false; R is true. R’s successful negative predicate supplies no positive match range. The lexical fallback therefore returns E with:

```text
via: original
representation: original
revision: E
span: (E, 0)
rendering_revision: R
```

The additional `rendering_revision` field does not repair the contradictory primary representation and revision.

The mixed case is equally concrete:

```python
And((Not(Term("fixed")), Structural("issue", "#123")))
```

E is false. R is true, but its copied `#123` fact is suppressed and the negative lexical atom contributes no fact. `e2.evaluate` consequently reports E as an original match. This is precisely the expectation at test line 215.

**Why this defeats the repair rule:** “No reportable positive fact” does not imply “the original satisfies the formula.” An insertion can invalidate a token or phrase. The fallback preserves non-absence by inventing the wrong representation’s match.

**Oracle assessment:** the Boolean repairs use meaningfully different mechanics—production NNF versus reference recursive truth/witness propagation. However, both share this erroneous presentation assumption. Their agreement cannot validate the fallback.

**Bounded repair:** deduplicate onto an original match only after confirming that the original itself satisfies the complete predicate and applicable population constraints. Otherwise retain the rendering as the matched revision, cite its original span, and identify the match as rendering-derived even when it has no positive textual witness. Correct both reference paths and the fixtures’ expected identities and provenance.

This is not adequately handled by a recall limitation: the implementation returns a positive exact fact about a representation that fails the predicate.

### F-I10AR-02 — Medium, bounded migration defect: migration 10 rewrites canonical provenance without retaining its prior state

**Location:** `src/upms/db/migrations/0010_rendering_extent.sql:8–18`; its expected behavior is asserted at `tests/test_index_e2.py:554–561`.

**Concrete counterexample:** an existing rendering revision R has classes `[M]`, and its source has `[R]`. Migration 10 changes R to `[M,R]` while retaining its revision identity and original commit position. No correction revision or history entry preserves the prior canonical class value. Existing processing manifests or recorded results that captured `[M]` are not reconciled.

This changes semantic provenance, rather than merely its serialization. I do **not** find this admissible as a general migration of existing canonical history under core §5 and D4 §§5.2–5.4. Transactionality and additive classes do not preserve the overwritten historical value.

**Bound:** the request states that migration 9 exists only in tests and was never accepted. On that premise, there is no deployed history requiring conversion, and fresh installations have no affected rendering rows. I therefore treat this as **nonblocking within the expressly undeployed migration-9 envelope**, not evidence of actual deployed corruption. I did not independently inventory databases.

**Bounded repair:** retain the E2-readiness invalidation, but remove the semantic rewrite from the supported migration path and recreate disposable fixtures. If conversion of existing histories is later required, specify a history-preserving correction first.

The readiness deletion itself is appropriate: old E2 bodies must not remain ready under the repaired extent. Migration 10 also correctly ends with `RESET ROLE`.

### F-I10AR-03 — Minor: the repaired span-class rule does not reach targeted `expand`

**Locations:**

- `src/upms/lexical.py:176–182`: rendering spans obtain the record union for the lexical snapshot.
- `src/upms/reads.py:112–114`: targeted reads still load the stored scalar span class.
- `src/upms/reads.py:287–301`: `expand` exposes that scalar as `span_classes`.
- `src/upms/README.md:301`: I-99 says the single rendering span uses the record union “at read time.”

**Concrete counterexample:** use the new no-prior-release R-source fixture. The rendering record correctly has `[M,R]`, and its lexical span has `(M,R)`. Directly expanding the rendering revision still reads its stored scalar M marker and reports `span_classes: [M]`, alongside record classes `[M,R]`.

**Bound:** the important record-class propagation defect is repaired; R is retained in the record and subsequent release-derived class union. The remaining defect is inconsistent span presentation and an overbroad reading.

**Bounded repair:** apply the effective rendering-span class rule in targeted reads and check the actual `expand` result, or explicitly limit I-99 to the lexical/index surface and retain this presentation limitation.

## 5. Other repairs, mutants and regression

| Area | Assessment |
|---|---|
| Copied E2 identifiers | Whole-rendering truth and per-occurrence reporting are now separated. The copied-identifier positive and negated mixed cases are repaired. |
| Split words | Removing strict insertion overlap allows `fi` from `fi xed` to be reported as a rendering hit. |
| Classes | The copied revision’s classes reach the record and lexical span. Targeted-read residue is F-I10AR-03. |
| Recognizers and cap | The revised patterns remove the identified repeated scanning; URL overlap handling advances monotonically, and candidates are capped at 4,096 UTF-8 bytes before trimming. I inspected the spelling and timing fixtures but did not run them or establish a general performance bound. |
| Worker inputs | The daemon now supplies insertion ranges, declaration locators and needed values, referent identities, and tags. The inspected serialization excludes basis, mention, context and marks. Manifest membership and barrier checks remain. |
| Coordinates and barriers | The nonzero-span fixture checks original versus rendered offsets. The added `redaction_of` fixture exercises the existing retirement relation; it does not qualify future lifecycle commands or physical purge. |
| Status | The CLI/daemon path exposes E1 and E2 readiness. |
| Regression | I inspected the repair delta through capture, lexical/E2 evaluation, reference matching, job inputs, worker consumption, readiness, CLI and migration registration. Beyond the findings above, I established no additional concrete regression. This was not an executed regression suite. |

**Static mutant checks performed:**

- **342 definitions; zero invalid anchors.**
- All mutated Python sources parsed successfully.
- All **59 `c10a_` definitions** name existing intended test methods.
- Selection by the stated changed-file rule yields exactly **173 mutants**: 59 `c10a_`, 50 `c9_`, 26 `c8b_`, 16 `c8a_`, 4 `c6a_`, and 18 earlier definitions.
- Every selected intended method occurs in the listed test modules.
- The five rebound definitions preserve the relevant enforcement targets.
- The preflight checks sequential replacements and runs before the control suite.

The 16 added mutants cover the stated repair mechanisms, but the two fallback mutants protect the erroneous expectation in F-I10AR-01. Their being killed would not establish correct provenance.

At the final check, **`tests/review_mutants_result_increment_10a_repair1.md` did not exist**. I reviewed no realized kill results. The runner also treats an intended test’s error as a kill; its failure details require interpretation before attributing a semantic claim.

The reported 468-test suite, 132-test socket run and Sol’s offline checks remain **reported development evidence**. The matching digest establishes applicability to this candidate, not independent confirmation of their outcomes.

## 6. Revised readings I-99 to I-104

| Reading | Disposition |
|---|---|
| **I-99** | Supported for repaired record-class propagation and the lexical span union. “At read time” is too broad: F-I10AR-03. |
| **I-100** | Supported for positive rendering hits, split-word detection, coordinate conventions and inspected retirement paths. It does not validate the negative-predicate fallback. |
| **I-101** | Supported as a bounded version-1 recognizer description and recorded spelling envelope. No universal recognition or performance qualification follows. |
| **I-102** | Supported for full keyed values, canonical confirmation, copied-extraction suppression, field-kind identification and empty assessments. The ordinary `via` mapping is within the enumeration; the separate fallback is not truthful. |
| **I-103** | **Not supported in full.** NNF, three-valued truth and positive-witness preservation are repaired. Its unconditional original-span fallback is false under F-I10AR-01. |
| **I-104** | Supported for narrowed worker inputs, manifest ordering, publication, readiness and the stated segment-tag limitation. The canonical-class migration needs F-I10AR-02’s restriction. |

The 10a/10b split remains reasonable within the approved plan. Embeddings, chunks, tier A and similarity qualification remain outside this review. No complete contract case closes here.

## 7. Decision

**NO-PASS for increment 10a within its stated scope.**

The decisive counterexample is **F-I10AR-01**: an insertion changes predicate satisfaction, but the fallback reports an exact match against the original representation that does not satisfy it. The reference matcher and new fixture share that error.

Re-review needs the presentation repair, corrected independent expectations, and a disposition of the two bounded findings. Any subsequent PASS remains conditional on every required mutant being killed by its intended test on the revised, hash-bound tree.

This decision grants no implementation acceptance, case closure or deployment authority.

## 8. Findings, null envelope, variants and tension search

**Material findings:** F-I10AR-01, F-I10AR-02 and F-I10AR-03. No new empirical scientific finding or defect in D2’s covering-summary proposition was established.

**Realized results and null envelope:** I reviewed reported development results and prepared review evidence. My own realized observations were hashes, source differences, tree digest, static anchor/syntax checks, and selection/test-location accounting. I produced no UPMS execution results.

The examined envelope covers the repaired matching and presentation boundaries, provenance, classes, worker inputs, migration, readiness, fixtures and mutant definitions. Materially unexamined areas include live PostgreSQL and socket behavior, races, cancellation timing, actual mutant failures, physical purge, deployment inventories, model behavior and performance qualification. Materiality was judged against truthful exact facts, absence, provenance preservation, confidentiality and the increment boundary.

**Variants:** I compared one repair candidate with its first-round predecessor and considered alternative predicates and mutations statically. I executed zero application, model or parameter variants and selected no implementation experimentally. The static audit examined 342 fault definitions, with 173 in the required selection. Sol reports three repair states tested on overlapping fixtures; I did not reconstruct the complete author/integrator trial history. No held-out qualification claim follows.

**Recorded-tension search:** I searched local active/archive workplans and semantic history using current and predecessor D1/D2 identities, F-43/F-45, Definitions 16.2/16.10, rendering/extraction terms, and the increment-9/10a finding identifiers. I followed relevant entries into ratifications, owner questions, prior reviews and the core-6.25 closure ledger.

| Record / content-stated asserter | Binding and recorded dispositions |
|---|---|
| Increment-9 reviews; owner questions 10 recorded by Claude | Delta-definition and cadence challenges remain open against D2 §2, D4 §§2/9.3 and annex R6/R15. Proposed amendments are not ratification. |
| Claude’s increment-9 repair reviews; Astra’s subsequent review | F-I9CR-01 bears on D2 1.11 §4.3/§4.5 and D1 absence semantics. Claude records it “closed as a stated limit”; Astra retains it as a limit. Increment 11 still owes query-run tagging. |
| Core-6.25 closure ledger; Astra | SC618-02 and SC619-01 are recorded closed through cost/budget corrections; SC-D2110-01 through unit separation. F625-01 remains owner-decided editorial debt under D-135. |
| D1 1.22 review and ratification; Astra and owner decision recorded by Claude | F-D122-01 remains editorial debt. The accepted formulation does not establish implementation correctness or qualify author-aware retrieval. |
| First-round 10a reviews and repair brief; Astra, Claude and Sol | The earlier matching findings are implementation tensions with the relied-on exactness contracts. The present fallback creates a further implementation violation of D1 Definition 16.2 and D2 §4.3; it does not warrant changing those authorities. |

These are reported status entries, not fresh closure of their historical homes. Remote native issues, private review channels and original owner conversations were not accessed; the historical search was selective. No additional unraised D1/D2 authority contradiction was established within that envelope.

This message is the review record. Repository persistence remains with the integrator under the read-only instruction.

