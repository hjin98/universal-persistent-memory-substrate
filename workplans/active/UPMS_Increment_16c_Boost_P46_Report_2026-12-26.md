# UPMS P46 implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89, with ratified Amendments 1–10, 12 and 13. The specification and evidence hashes match their owner records. Amendments 11 and 14–21 were outside the implementation. Independent Claude review and owner acceptance are pending.

| Finding | Repair and exercised behavior |
| --- | --- |
| D4 §6.2, stale revisions | `record_coordination` rejected the explicit precondition as an unknown argument and omitted the readable current revision when supersession named a stale target. `close_coordination` correctly filtered a fresh conflict but repeated its stored revision after read access was removed. Both coordination writes now use the same lookup for the target's applied action or the original revision, and conflict accounting rechecks read access on fresh replies and retries. The fixture checks both writes before and after narrowing. |
| F-P36R3-01, D4 §14.6 | The containment exception and capture's first ownership check required the scope owner. The exception now uses the tenant owner after ordinary rights are checked. The two-scope acknowledged-restore fixture exercises direct capture with deferred tagging, expand, and history by the tenant owner, and refuses the readable target to the other direct entrant. D4 §14.6 and R-21 and core 6.34 §12.7 agree on tenant ownership. The ratified amendments supply no scope-owner exception for this path. Amendment 9 A8 still closes unresolved scopes, checked separately. |
| F-B39-08, repeated offers | A newly published vector could clear the warning on an old, still-incomplete match set. The existing encrypted result now records which inputs lacked a usable vector at preparation or commit. Release rechecks candidate and key readability and reports the reason without identities or counts. Retrying by request ID or offer reference retains applicable coverage after publication, including when the processor has since been disabled. Fixtures exercise both candidate and named-key gaps, a fresh comparison that finds the match, and withdrawal of read access. |
| F-B40-08, `get_context` hint | Context copied the skipped reason but omitted the Chinese fragment hint. It now carries the same hint as `search` in the structured retrieval coverage and next to the skipped reason in the text. The fixture runs the exact route for a skipped one-character fragment and a representable two-character control. |

The conflict inventory included lifecycle writes (`correct`, `redact`, `suppress`, `lift_suppression`) and the numbered controls (`set_permissions`, `set_scope_config`, `set_session_grant`, `backup_config_set`, `restore_review`). Lifecycle already checked the current record on the first result. Numbered controls already return their revision to the authorized direct caller. Duplicate registry keys intentionally disclose equality alone under §12.1. Deletion scheduling, reconciliation, rotation, archive, restore-resolution, index and publication conflicts also use the code for state transitions, leases or races that have no caller-supplied stale record revision. Their distinct meanings remain in their owning paths.

## Limits and findings

- No schema change. Older offers lack original comparison coverage and still report live availability. A gap observed only during delivery is recomputed on later delivery. Original comparison gaps remain visible while the corresponding inputs are readable and still in the open comparison population. The new stored fields contain revision references only, inside the existing protected result. The released diagnostic contains only a criterion and reason.
- The P43R evidence gaps remain open, including Amendment 13 RL-1(d)/(j), X22, X10 V4, and W-58's concurrent label-generation and missing-payload restore branches. The contained multi-scope fixture is synthetic. It establishes neither multi-user production support nor restore qualification.
- The four issues above are the material P46 findings from code inspection and fixture execution. A wider intermediate skeleton run also logged a background payload-publication `AttributeError` involving `publication_ready` while the instance's logged service was absent. Causality remains open. No agents were launched.

## Realized results and authority search

Produced, ran and reviewed synthetic software results with PostgreSQL, the pinned label model and the reference tokenizer. The null envelope was the unmodified merged code on the same fixtures, plus readable and restricted records, fresh offers versus retries, and representable versus skipped fragments. Realized results were judged by returned fields, text, recorded state and intended mutant failures. No production inputs, live-owner recovery, held-out model evaluation, whole-suite or gate result were examined.

The four executable product states were the supplied baseline, the first repair, the revision that moved conflict visibility into accounting, and the final offer projection that preserves original gaps across processor-policy changes. An additional attempt stopped on a syntax error. The same synthetic fixtures were reused to discriminate those code changes and the hand mutants. There were no model, threshold, analyzer or parameter variants and no score-based selection. Earlier product search history is outside this count.

Searched hash-bound D1 1.22 F-43–F-46 and F-49–F-50 and D2 1.18 §§3–4, 7.4, 9.4 and 10.8, their predecessor references in W22 r2, W26, the P32R, P34R, P37R3, P42R and P43R records, I-199 and semantic history. Queries covered hidden coverage, absent results, pruning, waiting spans, and stored-vector availability. Hosted issues, private discussions and exhaustive predecessor-branch records were outside reach.

- Sol's F-B33-07 and its F-B39-08 remainder bear on D1 F-46 and F-49. The before-commit vector race is addressed by the predecessor repair. P46 exercises the remaining retry projection. Sol's F-B21-02 and Claude's F-P34R-1 concern Chinese coverage under D1 F-46 and D2's exact routes. D-224 orders the coverage rule. P46 carries its hint into context and leaves the other P43R evidence gaps open.
- The records also carry Claude/Sol's waiting-span SC-16C8C-01 and F-080-01 (D1 F-46.3, D-209), Sol's hidden-coverage F-A4-14 (F-46.2, D-214), Claude's marker question F-W26-01 (D1 §11, routed by D-220), and Sol's hidden projection F-B28-01/-02 (D1 F-46.2, core question 5 under D-223 with activation conditions). W22 r2 retains the single-span limit under D-216 and Claude's F-FS7-04 on the D2 §9.4 fixture size. D-208 settles Astra's SC-D205-R3-01 paired-study issue and carries F-D207-R3-01 as a §10.8 wording issue. The register also carries F-D122-01 on D1 F-39 wording. No new contradiction in accepted D1 or D2 authority was found.

## Verification

- The baseline runs showed an intended assertion failure for all four points. A separate baseline conflict run isolated the invalid explicit precondition, missing supersession revision and replay disclosure. Logs `baseline-a.log`, `baseline-b.log` and `baseline-conflicts.log` retain the witnesses.
- 95 targeted tests passed under `nice -n 19` over Unix sockets. Coordination, capture, MCP and logged operations passed 76 tests. Offer and Chinese-fragment coverage passed 11. Context paging, context budgets and size-only accounting passed 3. Acknowledged and unresolved restores and lifecycle grants passed 5 before the final offer-only change. The P46 containment control also passed on the final code. The test runs used the requested pinned fixture environment and each reported zero real-host probes.
- All 11 P46 mutants and five existing mutants failed an intended assertion in the focused runs. The existing mutants covered missing and late vectors, an empty comparison population, and changes to candidate and named-key vectors at commit. The hidden-limit mutant initially survived because the single candidate became unreadable. A readable peer in the revised fixture exposed the leak and the rerun killed it. See `mutants-final-a.log`, `mutants-final-b.log` and `mutants-final-offer.log` for the controls and assertions. `python tests/review_mutants.py --check-anchors` reported **3,240 definitions, 0 invalid anchors**.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `46240182daf17ca598159e1d037302358bc793f5ef03702db51da96b733e6d0f` |
| `src/upms/authz.py` | `275c3962b36319907c35e029650ef1bc1b0b8546ccecc098fbc40252476f1c7a` |
| `src/upms/capture.py` | `3300622e129dfb7bb284b881fea1fca1037f1baa1dad8cba3f98f647d38b3103` |
| `src/upms/coordination.py` | `e05bd64ab68833a0426fb8b0a150e74696072c4f8743259fb835af560187c869` |
| `src/upms/delivery.py` | `51368bca222462a6a401aad940ca232322ec28a8f10113a6cf99e62be01a8d43` |
| `src/upms/mcp.py` | `7d9c5bdb3891f3a645bff5959633b70c22975c71991dac53c63d4fafd6e5796e` |
| `src/upms/overview.py` | `45f2fc9388a7ac1e315e1c8c1b69637983d569cbda3afbf4619285dc6a2edda0` |
| `src/upms/search.py` | `57518c965c220b7ad57daeb502400578f507481a9b1d6649e97ef489d331af3c` |
| `tests/review_mutants.py` | `05049996a369998e74c2ef6345827f61d7b4f780dcf143585f390f8b22b43d7e` |
| `tests/test_contained_restore_db.py` | `e00ad687da57a2eaf3c860aec25a13abe0768c8d1e333db39daf03c900ee134d` |
| `tests/test_coordination.py` | `5d3f13dfe2d9da95b31b4c4db52a16b39033a292d8f189e15af7cad095c820ff` |
| `tests/test_increment10b_db.py` | `10059d5b5e4e3de117a14ca15fb9dce103789644895e55fe3f196422780746d9` |
| `tests/test_increment16c8a_db.py` | `0941ce0ba4eb6658ddc73b9076963bfc913d36063996eb3668a1436eb02f07a2` |
