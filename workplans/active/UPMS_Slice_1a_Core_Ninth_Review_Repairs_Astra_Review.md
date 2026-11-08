# UPMS Ninth-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI model family. The requested model is GPT-6 Astra; the exact runtime selector is not independently attested by the tools available in this session.  
**Harness:** Codex read-only tool session in the repository root; shell reads, hashing and static source/AST inspection.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1, using the software-implementation skill. No tests, mutants, probes or database experiments were run. No repository files were changed.

The implementation is attributed to Claude, Anthropic family. This review is outside that family, but shares model-family and supplied-history limitations with earlier Astra reviews.

## 1. Reviewed files and bindings

The request matched SHA-256 `99c751c9696118ca4eb5637b5977c0ecb4cc88f9a4c891fcdc6af80b87fbf72d`.

**All 52 package files matched their requested hashes, including on the final recheck.**

Path abbreviations:

- `W/` = `workplans/active/`
- `S/` = `src/upms/`
- `T/` = `tests/`
- `P/` = `probes/gate0/`

| File | SHA-256 — matched |
| --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |
| `W/UPMS_Slice_1a_Core_Eighth_Review_Repairs_Astra_Review.md` | `f5c17f5892b48bbe420d92f96f60992ea22f7fcf73c24d73d5a4139dab01e481` |
| `S/README.md` | `d99079be982f15b983bc4c801282ad34b9a6ddc9be6b5fdbbe57cb85d668b331` |
| `S/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` |
| `S/authz.py` | `83d2ab850e7317393c1cbed589fe95cc34034ae17c12f5ff778f8e493e6929ec` |
| `S/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` |
| `S/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `S/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` |
| `S/capture.py` | `d58a18a4ee6ac67a58dd55ab4c4ac8e94f50f546c60bb75ec455091cf16e5267` |
| `S/committer.py` | `5d1e5e361a2f42ab42e804050f60c7db33d08053961d59e05f29b9ecc92925aa` |
| `S/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` |
| `S/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `S/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` |
| `S/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `S/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` |
| `S/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` |
| `S/lang.py` | `ac2c264b97e1456471751292cf18ed61be53f95240982abcef25f0409366cf75` |
| `S/logged.py` | `c03ea1b6cd8315d73690369e33677f2d8914d330490a7e81d21ed6795e310f39` |
| `S/objectstore.py` | `67c6b166f2c11405e10ea881a38dbc47d0fdc9e62d960780269b04d95cb712f0` |
| `S/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` |
| `S/recovery_log.py` | `b94e84c82e902879f8e78f7fa81309e0c13df144c03b1d2557407ea5d935ede3` |
| `S/release.py` | `5dc24fc0daf90bc21ca798d3c2358bc5638f2ba5f399c97c2723b0d2862c27c3` |
| `S/sessions.py` | `ae1b52e430f08dab464c224f985843803293c2361456b5898d531b2230fe1175` |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` |
| `T/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` |
| `T/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `T/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` |
| `T/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` |
| `T/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `T/review_mutants.py` | `92bce7707c1cfea3a5405d469b1e7836edba9b756fb3c2187039dde976e30665` |
| `T/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` |
| `T/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` |
| `T/test_capture.py` | `43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce` |
| `T/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` |
| `T/test_lang.py` | `a2722044395cbb2712d2ba912ddf8e125131d8b30f430ebd56e614b93889c853` |
| `T/test_logged.py` | `f24f04bc85ed88e6cea01086d0da5e4f96ac2d00d6bf75598cc587b617d1f7e8` |
| `T/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` |
| `T/test_objectstore.py` | `b19eab90da2591e7fd3280ac411ff39e1c4813092c41db6d8575e24abaf4777f` |
| `T/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` |
| `T/test_recovery_log.py` | `57e234d5a2d7f5caef93ac4137b37a25fdc3a41a0667ab61c81ec4cd9a3d8f27` |
| `T/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` |
| `T/test_sessions.py` | `8178fda7b70031b3f69cd8b0979534056c7b46a181842492f3f1a556cae21c79` |
| `T/test_structure.py` | `ca82152de61189045a9790778e1dd4891b00ab0cbd11e952f2ff8df8a60c4675` |
| `T/review_mutants_result.md` | `90faff31e8bc8d8fe205e7c2c2f7ecc90a4e278a1a66925047f7c5af085ee0b9` |
| `P/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |
| `P/results/p1_migrations.json` | `47698e8b4355ef4fbaf484624cc2d3b1d38254749c71b56fd191027ab4940525` |
| `P/README.md` | `46543bef7fd6bb592bf5eafe1a7984ef0436e21126508033cd924788a72fe1ed` |

Additional governing sources were consulted selectively and matched their ratification bindings:

| File | SHA-256 — matched |
| --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` |

**Read and traced:** the packaged implementation, SQL, tests and harness; implementation readings and repair tables; mutant definitions and retained outcomes; P-1 source, JSON and claims; repository rules, ratification, owner decisions and the supplied ninth review.

D4 0.36 was read selectively for the implemented contracts, principally §§3–9 and §§13–15. Core 6.26 supplied the transaction, publication and barrier contracts. Evidence 1.38 supplied the mapped case definitions. D4 0.38 and evidence 1.40 were inspected through relevant differences and context; their specification verdicts were not reopened.

**Not read exhaustively:** specification chronology, unrelated specification sections, D1/D2 texts, annexes, earlier reviews beyond the supplied record, dependency internals, environment lock contents, host-check implementation, historical execution tracebacks, server logs and P-1 acknowledgement ledgers. Deferred functionality listed in `S/README.md` remains outside this verdict.

Historical memory informed binding discipline only. Current authority and package identities were verified from repository files.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE.**

SC-I2-01 remains resolved in direction by D-150, with successor ratification outstanding. Retaining D4 0.36’s conservative startup containment is correct for this review. D-151 permits implementation before Gate 0; it does not establish qualification.

## 3. Findings

### F-I10-01 — Nonblocking: startup resolution reauthorizes an already-committed permission change after deciding it

**Owner:** D4 implementation.

**Exact locations:**

- `src/upms/logged.py:236–244`: the existing canonical-row branch appends the decision, then calls `commit_bound` with current authorization.
- `src/upms/logged.py:264–280`: the resolver does not catch that authorization refusal.
- `src/upms/logged.py:358–366`: permission authorization requires the owner’s current `manage` right.
- `tests/test_logged.py:256–265`, `296–304`: self-revocation and recovery from a canonical row are tested separately.

**Concrete counterexample, derived statically:**

1. The owner currently has `rwcm`.
2. A valid permission operation changes the owner’s rights to `rw--`.
3. Its canonical transaction commits, including its idempotency row, but the process stops before `_decide`. This is the crash boundary already used by `test_f02_startup_decides_from_the_canonical_row`.
4. At startup, `resolve_unresolved()` finds the committed row. `_resolve` correctly appends its `commit` decision durably.
5. `_resolve` then calls `commit_bound` solely to obtain a replay result. Its authorization callback now observes `rw--` and raises `forbidden`.
6. The resolution pass exits exceptionally rather than reporting the resolved entry; any later entries in that pass remain unprocessed.

D4 §14.2(d) requires deciding this entry from its recorded outcome. Completing internal reconciliation does not require permission to execute the operation again.

**Severity bound:** nonblocking for this bounded review. The decision is already durable before the exception, the permission change is preserved, and no premature acknowledgement or disclosure follows. A subsequent resolution pass skips that decided entry and can progress. This is a recoverable startup interruption, not demonstrated permanent lockout or data loss.

**Bounded repair:** separate internal decision completion from caller-facing result replay in the existing-row branch. Internal resolution should return the established outcome without reauthorizing execution of the completed operation. Preserve current authorization checks when returning a result to a caller.

Add a regression combining the existing self-revocation fixture with the existing crash-before-decision fixture. Require one resolution pass to finish, exactly one durable decision, unchanged committed effects, and continued processing of subsequent entries.

**Disposition:** open. No implementation change or execution was performed here.

## 4. Ninth-review repairs and prior dispositions

“Closed” means the bounded counterexample is removed by inspected source and applicable retained evidence; it does not mean independently reproduced execution.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-I9-01** | **Closed** | `objectstore.py:250–274` gives each attempt its own exclusively created temporary, links that attempt’s completed file, and makes staged cleanup idempotent after publication durability. |
| **F-I9-02** | **Closed for current applicability** | The retained P-1 JSON names migration digest `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03`, matching the reviewed migration. |
| **F-I9-03** | **Closed for the demonstrated tenant-binding gap** | The context-frame parent and the other nine listed references now have tenant constraints at migration lines 651–660. The README limits the database claim and identifies application-enforced and deliberately exceptional references. |
| **F-I3-02** | **Closed, including the concurrent-publication trajectory reopened by F-I9-01** | Serial interrupted-write protection remains; publication attempts no longer share a temporary pathname. |
| **F-I1-11** | **Closed for result comparison and current-schema applicability** | P-1 compares recovered result identity, position and decrypted value; its retained result now binds the current migration. |
| **SC-I2-01** | **Direction resolved; ratification boundary open** | D-150 governs the interim disposition. This review does not ratify the successor. |
| **F-I8-01, F-I8-02** | **Remain closed for their bounded trajectories** | Pre-append tenant admission, fenced tenant checks, release-recipient binding and authorization tenant denial remain present. |
| **F-I7-01 to F-I7-03; F-I6-04 containment trajectory** | **Remain closed for their bounded trajectories** | Shared containment checks and fixed barrier cutoffs remain present. |
| **F-I2-02** | **Original lost-request-material repair remains closed; recovery coverage is qualified by F-I10-01** | Log-carried bindings still permit recovery without the original request. Current authorization can nevertheless interrupt the existing-row resolution path. |

### Repair discrimination

**F-I9-01.** `test_two_publishers_of_one_staged_object` pauses A at its link, invokes B through the real publisher, makes B write a prefix and fail, then requires A’s publication, verified read and later retry to succeed. The filesystem owner remains real; the injected hooks control the interleaving and failure.

`i9_01_shared_temporary` restores the shared name and pre-emptive unlink. Under this fixture B removes A’s completed temporary, so A cannot complete its expected publication. The retained report names the intended test as failing. This is causal discrimination, although the fixture does not reproduce every step of the original partial-inode corruption trajectory or exercise two operating-system threads.

**F-I9-02.** This is an evidence-binding repair, not an executable safeguard with a meaningful “undo” mutant. Direct digest comparison discriminates it. The JSON and README now agree on the current migration.

**F-I9-03.** `i9_03_frame_not_tenant_bound` removes exactly the new context-frame/event tenant constraint. The intended catalog test detects the missing binding, and its failure is retained. The test checks single-column canonical references for tenant-bound companions; it does not independently validate every foreign-key column mapping or every JSON/text reference. I inspected the actual mappings. The rendering-to-span composite reference is tenant-safe transitively through its record references.

The literal phrase “every foreign key … has a tenant-bound twin” should be read with that transitive exception; the demonstrated mixed-context-frame counterexample is removed.

## 5. Mutation and test evidence

Read-only AST extraction, hashing and report comparison established:

- **45** mutant definitions and corresponding report rows.
- Every edit anchor occurs exactly once in its current target.
- Every recorded edit digest matches its definition.
- Every reported kill names at least one intended test among its failures.
- Source digest matches the report: `72a0e8fc43dda535c2f5dd2ec4db3aa421caa6b034f5feeae9711f13a542f4ab`.
- The current test source declares **159** test methods, consistent with the reported control count.

The mutations remove or weaken the named checks, ordering or synchronization. They are representative reversals, not necessarily complete restorations of historical implementations.

The report retains test names, not assertion tracebacks. Its aggregate digest binds production source, not the historical test tree. Consequently, the reported passing control and intended-test kills remain author-reported executions with checked internal consistency.

**Equivalence claims:**

- **`i2_06_copy_entry`: admissible within the validated path.** Validation requires exactly `who` and `rights`; copying or reconstructing those fields gives equal values.
- **`i3_01_validate_first`: admissible for the identified malformed pending-request trajectory.** The committer reservation prevents the refusal path from claiming the pending reference. This does not establish universal equivalence of validation and pending lookup.

### Evidence mapping

`tests/README.md` correctly describes partial realizations rather than complete case qualification.

| Mapping | Discrimination and limit |
| --- | --- |
| T10(a)–(c) | Stored-result replay, changed arguments and direct-capture ingestion identity, including quota ordering. Session-bound capture remains deferred. |
| T10(d), T10(f) | Transactional consumer deduplication and predecessor blocking, using a synthetic database effect table. No production indexer qualification. |
| T10(e) | Generation fencing between two committer instances. No deployed two-daemon qualification. |
| S-1, S-5 | Selected grants, protected-column layout and retained-plaintext/digest checks. No deployed credential or process-isolation qualification. |
| S-4 and D4 §7 | Selected rights, entitlement, session grants, tags, tombstones, archive behavior and tenant denial. Deferred correction/barrier eligibility is not covered. |
| C-1 | Inline byte limits, UTF-8, selected never-store patterns and quota. No file/archive ingestion or complete cleanup qualification. |
| RL-1(d)–(j) parts | File-backed copies, ordering, pending decisions, restart and write/synchronization failures. Network deadlines and restore remain deferred; F-I10-01 identifies an additional recovery combination. |
| D4 0.36 containment | Failed-precondition containment reaches capture and release paths. Correctly distinguished from unrealized RL-1(n). |
| T02/T63 parts | Release transitions, fencing, fixed cutoff waits and exposure ancestry. No actual send-owner stream oracle or complete accounting. |
| S-7 part | Cache expiry and invalidation, including overlapping unwrap. No qualifying-KMS or full lifecycle evidence. |
| D4 §5.4 | Initial migration, definition checks, transactional failure and synthetic batched resume. |

The language tests supply 18 fixed evaluation strings plus script, segmentation and coverage examples. They support those regressions, not held-out accuracy, confidence calibration or the asserted frequency of residual rounding nondeterminism.

## 6. P-1 assessment

The retained JSON supports the README’s bounded current-schema account:

- Migration to version 1 and a no-op rerun.
- Five interrupted migrations recovering at version 0 with no UPMS schemas, followed by successful migration.
- Five postmaster-kill rounds with **94, 100, 85, 120 and 103** new acknowledgements: **502 total**.
- No reported missing acknowledged event or idempotency row.
- No reported differing result reference, commit position or decrypted result.
- Increasing positions in acknowledgement order.
- Zero reported bad checksums.
- PostgreSQL 16.15 with checksums, `fsync`, synchronous commit and replica WAL settings enabled; empty `listen_addresses`.

The probe records acknowledgements in an fsync’ed side ledger and compares recovered identities, positions and decrypted values. Its migration digest matches the current schema.

All five migration interruptions occurred before migration commit. The writer constructs synthetic canonical events through the committer without payload-object publication. These observations therefore establish neither post-commit migration interruption coverage nor payload, power-loss, node-loss, replica, recovery-log-service, qualifying-KMS or release qualification. Raw acknowledgement ledgers and server logs were not examined.

## 7. Decision and readings

**PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired, within their stated scope, with nonblocking F-I10-01 open.**

The three requested ninth-review findings are closed for their bounded counterexamples. I found no blocking counterexample in the inspected scope.

This PASS rests on inspection of:

- Request identity, cross-operation reservation and admission ordering.
- Log-first operation/decision ordering and acknowledgement retry paths.
- Publication integrity, synchronization, concurrent temporary ownership and staged-copy cleanup.
- Authentication, authorization, tenant constraints and session binding.
- Release-right transitions, containment, fencing, fixed cutoff waits and exposure ancestry.
- Language segmentation, confidence handling and degraded processing eligibility.
- Test oracles, mutation definitions, retained results and P-1 applicability.

It is a bounded source-review decision. It does not grant owner acceptance, Gate 0, Gate 1a-core, deployment or runtime qualification, and does not ratify D4 0.38/evidence 1.40.

| Reading | Admissibility |
| --- | --- |
| **I-1** | **Admissible.** Grouped sealing preserves the stated deletion-unit and associated-data boundaries. |
| **I-2** | **Admissible.** Scope-keyed equality digests can realize protected uniqueness; rotation remains deferred. |
| **I-3** | **Admissible.** Terminal outcomes remain distinct from pending completion and delivery failures. It does not justify F-I10-01. |
| **I-4** | **Admissible.** A separate protected result table realizes result-record semantics. |
| **I-5** | **Admissible.** Generation fencing and the disclosed stalled-transaction takeover limitation are explicit. |
| **I-6** | **Admissible.** The scope-key reference concretizes the wrapping-key relationship. |
| **I-7** | **Admissible.** Principal/session tables and append-only group history support the required identities. |
| **I-8** | **Admissible.** Fence-time timestamps are distinguished from commit instants; positions order commits. |
| **I-9** | **Admissible.** Channel and archive spellings preserve the specified meanings. |
| **I-10** | **Admissible.** Sorted-key JSON without floats defines a bounded canonical argument domain. |
| **I-11** | **Admissible for development.** The local key store establishes neither qualifying-KMS nor per-unit-erasure claims. |
| **I-12** | **Admissible as the documented heuristic.** Script/run segmentation and confidence rules are explicit; general detection accuracy and the numerical nondeterminism-frequency claim are unestablished. |
| **I-13** | **Admissible.** Keyed references/digests and log-carried bindings avoid retained plaintext request IDs and unkeyed argument digests. |
| **I-14** | **Admissible.** Ingestion equality precedes quota, and changed bytes conflict within the implemented identity domain. |
| **I-15** | **Admissible as bounded degraded capture.** An excluded language processor receives no input; capture uses `und` and reports ineligibility. |

## 8. Reviewer account

**Material findings:** F-I10-01, a nonblocking recovery interruption. No new upstream SERIOUS CHALLENGE or empirical scientific-method finding is asserted.

**Realized results:** I reviewed the retained control/mutant report and P-1 JSON against their source definitions and claims. I produced hash, AST-count, edit-anchor, digest and source-difference observations. I ran no tests, mutants, probes or database experiments. The new counterexample is a static trajectory, not an observed execution.

**Examination limits:** historical raw execution logs, acknowledgement ledgers, deployed services, dependency internals, deferred functionality and complete gate evidence were not examined. Materiality was assessed against identity, authorization, tenant isolation, publication, recovery and evidence applicability.

**Variants:** yes—one pinned implementation, 45 mutation definitions and their reported outcomes, two equivalence claims, and contextual comparisons of D4 0.36/0.38 and evidence 1.38/1.40. No variant was applied or executed. These counts describe this review only; earlier implementation selection and language-fixture tuning history were not reconstructed. No held-out evaluation is claimed.

**Persistence:** this response is the review record for the owner’s harness to save. No candidate, authority text, code, test or retained evidence was modified.

