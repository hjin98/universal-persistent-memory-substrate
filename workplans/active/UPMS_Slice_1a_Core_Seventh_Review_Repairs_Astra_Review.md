# UPMS Seventh-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`, high reasoning). The session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex read-only review; requested invocation: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 8 November 2026.  
**Governing protocol:** SSDP 7.2.1.

The reviewer is outside the stated Anthropic author family. Prior OpenAI reviews, shared framing and shared tools limit epistemic independence. Their results were not independently reproduced.

No tests, mutants, probes, application code or database operations were run. No files were written, created, renamed or deleted. This response is the review record for the owner’s harness to save.

## 1. Input identity and coverage

The request was read first. Its SHA-256 matched:

`workplans/active/UPMS_Review_Request_Slice_1a_Core_Seventh_Review_Repairs.md`  
`73dee39528e0befc57c5f1fb27dd989278299b216ced6f0844e8d6eee01c92e7`

All **52 package files matched**, both initially and at the final recheck. Git HEAD was `570e41481a24a6bc2a16e19d63a64babbe1e792d`; the file hashes below identify the reviewed candidate.

Abbreviations: `W/` = `workplans/active/`; `S/` = `src/upms/`; `T/` = `tests/`; `P/` = `probes/gate0/`.

| File | SHA-256 | Matched |
| --- | --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` | Yes |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Yes |
| `W/UPMS_Slice_1a_Core_Sixth_Review_Repairs_Astra_Review.md` | `ccec7e5920aefccf4ee8f1dc325629046bc77ebcbdf20fb8859faa98c82e9b05` | Yes |
| `S/README.md` | `c7e3a715c6e5ade332e41b0cb5cb0d2da5642107035714841e1a1db336c8adab` | Yes |
| `S/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` | Yes |
| `S/authz.py` | `ed76a71bebf3639c47046b4b1529e727f7da122624edfa4a853c5024a4f060e0` | Yes |
| `S/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` | Yes |
| `S/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` | Yes |
| `S/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` | Yes |
| `S/capture.py` | `d58a18a4ee6ac67a58dd55ab4c4ac8e94f50f546c60bb75ec455091cf16e5267` | Yes |
| `S/committer.py` | `9d51afcd97414472daeb60c7c4d1eef16f82bab9bb7df35df3abf99f995b0442` | Yes |
| `S/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` | Yes |
| `S/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes |
| `S/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` | Yes |
| `S/db/migrations/0001_canonical.sql` | `2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5` | Yes |
| `S/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` | Yes |
| `S/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` | Yes |
| `S/lang.py` | `ac2c264b97e1456471751292cf18ed61be53f95240982abcef25f0409366cf75` | Yes |
| `S/logged.py` | `c296bf16af8158297924236ec466677e06cd2fc7c056f13689244dd4083ac3f8` | Yes |
| `S/objectstore.py` | `c514e4866b1c10b58d981435f9cd4dd5188c21d314af5a845b8f931498b4e053` | Yes |
| `S/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` | Yes |
| `S/recovery_log.py` | `b94e84c82e902879f8e78f7fa81309e0c13df144c03b1d2557407ea5d935ede3` | Yes |
| `S/release.py` | `12222dab169932b2bce19ff078fad8d91c8e7dccb9708372729303e1fe80780f` | Yes |
| `S/sessions.py` | `ae1b52e430f08dab464c224f985843803293c2361456b5898d531b2230fe1175` | Yes |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` | Yes |
| `T/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` | Yes |
| `T/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes |
| `T/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` | Yes |
| `T/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` | Yes |
| `T/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | Yes |
| `T/review_mutants.py` | `3ca3d87dcc315de892a1e06fd8e9e7a1ceedabd5f5738813ba959cef2d58877e` | Yes |
| `T/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` | Yes |
| `T/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` | Yes |
| `T/test_capture.py` | `43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce` | Yes |
| `T/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` | Yes |
| `T/test_lang.py` | `a2722044395cbb2712d2ba912ddf8e125131d8b30f430ebd56e614b93889c853` | Yes |
| `T/test_logged.py` | `028203c93e2a92e09bdee8cd8fc747130a139b347c5a726e5a233b3d584e3467` | Yes |
| `T/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` | Yes |
| `T/test_objectstore.py` | `01dae3c9c1ba0cfb1bd0aff0dec6d9ee29b4302db001640d4997b06f634cc509` | Yes |
| `T/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` | Yes |
| `T/test_recovery_log.py` | `57e234d5a2d7f5caef93ac4137b37a25fdc3a41a0667ab61c81ec4cd9a3d8f27` | Yes |
| `T/test_release.py` | `a436d2321a6b6d3a877c91244c8b496cc7b6aa4743b918011900b602753834a9` | Yes |
| `T/test_sessions.py` | `8178fda7b70031b3f69cd8b0979534056c7b46a181842492f3f1a556cae21c79` | Yes |
| `T/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` | Yes |
| `T/review_mutants_result.md` | `6f7878c17707f1ac4b2efe5f09e0cf6b42da57c1d9089bdba3dd99dfd0814836` | Yes |
| `P/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` | Yes |
| `P/results/p1_migrations.json` | `511d56ea8e6af8d7f2c82e753b38d71d3f06b671d8cc91f085be3e0226f646cf` | Yes |
| `P/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` | Yes |

Additional governing sources consulted selectively also matched their ratification bindings:

| File | SHA-256 | Matched |
| --- | --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Yes |

**Read and traced:** the packaged implementation, migration, tests and harness; implementation readings and repair records; mutant definitions and retained report; P-1 source, JSON and index; repository rules, ratification, owner decisions and supplied previous review. Particular attention went to request reservation and replay, log admission and acknowledgement, publication durability, tenant authorization, containment, release transitions, barrier cutoffs and language segmentation.

D4 0.36 was consulted selectively for implemented contracts, principally §§3–9 and §§13–15. Core 6.26 supplied the tenant, commit and barrier contracts. Evidence 1.38 supplied the mapped cases. D4 0.38 and evidence 1.40 were compared with their accepted predecessors for context only.

**Not read exhaustively:** specification chronology, the remainder of the architecture/specification/evidence corpus, D1/D2 texts, annexes, earlier review records beyond the supplied review, dependency implementations, environment locks, host-check files, historical raw test logs and P-1 acknowledgement ledgers. Deferred functionality listed in `S/README.md` remains outside this verdict.

The software-design skill informed the review procedure. Historical memory informed review discipline only; current authority and candidate identities were rebound to repository files.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE.** The findings below are D4 defects under coherent existing tenant and admission contracts.

SC-I2-01 remains resolved **in direction** by D-150, with successor ratification still required. Retaining D4 0.36’s start-up containment is correct for this review. D-151 permits implementation before Gate 0 passes; it does not waive implementation correctness.

## 3. Findings

### F-I8-01 — Blocking: a foreign-tenant permission request enters the recovery log and prevents subsequent log operations from completing

**Owner:** D4 implementation.

**Locations:**

- `src/upms/logged.py:118–168`: admission, append and resolution.
- `src/upms/logged.py:361–385`: permission authorization and preparation without committer-tenant binding.
- `src/upms/logged.py:391–419`: writes using the committing tenant and supplied scope.
- `src/upms/committer.py:338–347`, `465–479`: tenant-filtered epoch update fails outside the terminal-refusal conversion.
- `src/upms/logged.py:267–282`: later operations resolve earlier entries first.

**Contract:** Core 6.26 §9.1 forbids transactions spanning tenants. D4 §14.2 requires authorization and validation before the operation entry is appended, followed by a resolvable canonical outcome.

**Concrete counterexample:**

1. Bootstrap tenants A and B in one database, as `tests/base.py:second_tenant` already does. Let PB own B’s scope SB, with revision 1 and `rwcm`.
2. Construct A’s normal `LoggedOperations` over A’s committer and log.
3. Call its `run` with PB, a fresh request ID, operation `permission_revision`, and valid arguments naming SB, expected revision 1 and a valid permission list.
4. `PermissionRevision.authorize` confirms PB owns SB and has `manage` there. It never checks that either belongs to **committer A**. `prepare` succeeds.
5. The operation entry naming SB and PB becomes durable in **both copies of A’s log**.
6. The canonical attempt inserts provisional A-tenant control and permission rows referring to SB. At `_finish`, the epoch update requires both `scope_id=SB` and `tenant_id=A`; it updates zero rows and raises `not_found_or_unauthorized`.
7. That exception occurs after the `apply` exception handler. The transaction rolls back without an idempotency row or void result, and `_decide` is never called. The entry remains unresolved.
8. Leave B’s revision unchanged. A subsequent valid A permission request, or ordinary start-up resolution, retries this earlier entry and fails the same way. Later log operations cannot complete.

This trajectory needs no shared KMS keys, injected database corruption, concurrency or deferred network service. The failure occurs before result sealing. It is an admission defect that leaves a durable obstruction, not merely a harmless refusal of a wrong-tenant call.

**Evidence gap:** Current tenant tests cover capture, sessions, release scopes and exposure. `test_logged` has no foreign principal/scope pair submitted through another tenant’s committer.

**Bounded repair:** Bind principal and target scope to the committer tenant before log admission, and enforce that binding again in the fenced application path. Ensure unlogged refusal records use a result scope belonging to that tenant: `_scope_exists` and `_personal_scope` at lines 182–192 are currently unscoped, so adding only an authorization refusal is insufficient for a clean failure path.

Add a regression requiring rejection without any log append or foreign-scope effect, followed by successful processing of a valid A request. Preserve the rule that an already appended entry must receive an explicit, safe recovery disposition; do not silently discard authenticated entries.

### F-I8-02 — Blocking: a release without a session can create foreign-owned records and cross-tenant own-record rights

**Owner:** D4 implementation.

**Locations:**

- `src/upms/release.py:129–164`, especially the session-only caller check at lines 136–139 and unchecked owner/principal writes at lines 155–160.
- `src/upms/authz.py:74–80`, `129–139`: foreign-tenant denial becomes an empty rights set, after which own-record entitlement adds `read`.
- `src/upms/db/migrations/0001_canonical.sql:209–227`, `479–490`: no tenant-bound owner/principal constraint prevents these writes.

**Contract:** Core 6.26 §9.1 forbids cross-tenant transactions; D4 §§7.1 and 13.1 require authorization of the release’s recipient. Own-record entitlement does not authorize crossing the tenant boundary.

**Concrete counterexample:**

1. Bootstrap tenants A and B. PB is B’s valid human principal.
2. Hold a release right through A’s committer over A’s scope SA.
3. Call `release.commit(A, held, caller=Caller(PB), operation="recall", items=[])`.
4. Because `session_id` is absent, the caller-binding query is skipped. The empty item set passes the item and scope checks.
5. The transaction commits an A-tenant release record in SA with `owner=PB`, and an A-tenant release row with `principal=PB`. The right becomes `committed`.
6. Evaluate `authz.rights_on(conn, Caller(PB), release_id)`. `scope_rights` returns an empty set because PB belongs to B, but `rights_on` then adds `r` because the newly created record names PB as owner.
7. A second release through A’s committer can include that release revision for PB: the revision belongs to A, and the authorization helper now reports it readable.

Empty releases are already exercised by the containment regression, so this does not depend on an unsupported input shape. The example establishes mixed-tenant durable state and cross-tenant authorization. It does **not** claim disclosure of an existing A event’s payload or execution of the deferred send-owner process.

**Evidence gap:** `tests/test_release.py:TenantBinding` checks foreign scopes, rights, sessions and exposure. It does not check a valid foreign principal with **no session**.

**Bounded repair:** Require the release principal to belong to the committer tenant before creating the release, including empty releases and calls without a session. Make tenant mismatch a hard denial before own-record entitlement in record authorization, while preserving entitlement within a tenant.

Add a regression requiring no release record and no transition from `held` for this call, plus an authorization regression showing that a foreign principal gains no rights from a mismatched owner field.

## 4. Disposition of seventh-review and earlier findings

“Closed” means the bounded counterexample is removed by inspected source. It does not mean independently executed qualification.

| Finding | Disposition | Assessment |
| --- | --- | --- |
| **F-I7-01** | **Closed** | `begin_send` loads the durable right’s scopes and checks containment inside its fenced transaction. Failure leaves the right unsent. |
| **F-I7-02** | **Closed** | Capture binds scope and owner to the committer tenant before processing, again at fenced attempt admission, and during the final commit’s authorization. The original mixed-tenant processing trajectory is removed. |
| **F-I7-03** | **Closed** | `fence` returns fixed cutoff epochs; `wait_for_senders` counts only rights recorded below those cutoffs. Later traffic does not extend the first barrier’s blocking set. |
| **F-I6-04** | **Closed for its outstanding containment counterexample** | The previously missing committed-right admission check is now present. |
| **SC-I2-01** | **Owner-directed resolution; ratification boundary remains open** | D-150 directs the successor rule. The implementation correctly retains 0.36 containment meanwhile. This review does not ratify 0.38. |

The supplied previous review’s closures remain undisturbed for F-I6-01, F-I6-02, F-I6-03, F-I6-05; F-I5-01 through F-I5-07; and the associated outstanding portions of F-I4-01, F-I4-02, F-I4-04 and F-I4-07. These remain bounded closures. F-I8-01 and F-I8-02 are newly identified paths, not claims that the original capture repair failed.

## 5. Decision and readings

**NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired, within their stated scope.**

The decision rests on two concrete source-level counterexamples:

1. A wrong-tenant permission request becomes durable in the recovery log and repeatedly prevents later log operations from resolving.
2. A release without a session accepts a foreign principal, creates foreign-owned canonical state and enables cross-tenant own-record authorization.

The three seventh-review repairs themselves are closed. Neither blocker requires implementation of deferred serving, restore, network-log or send-owner functionality to arise.

All readings remain admissible within the following bounds; admissibility does not excuse the implementation defects.

| Reading | Decision | Bound |
| --- | --- | --- |
| **I-1** | Admissible | Protected-field grouping preserves deletion-unit and associated-data boundaries. |
| **I-2** | Admissible | Scope-keyed equality digests can realize protected uniqueness; rotation remains deferred. |
| **I-3** | Admissible | Terminal outcomes remain distinct from pending completion and delivery failures. F-I8-01 is an implementation failure to reach a terminal outcome, not a reason to change this reading. |
| **I-4** | Admissible | A separate protected result table is consistent with result-record semantics. |
| **I-5** | Admissible | Generation fencing and the disclosed stalled-transaction takeover limitation are explicit. |
| **I-6** | Admissible | `scope_key_ref` concretizes the wrapping-key relationship. |
| **I-7** | Admissible | Supporting principal/session tables and append-only group history realize required identities. |
| **I-8** | Admissible | Fence-time timestamps are distinguished from commit instants; positions order commits. |
| **I-9** | Admissible | Channel and archive-state spellings preserve specified meanings. |
| **I-10** | Admissible | Sorted-key JSON without floats defines a bounded canonical argument domain. |
| **I-11** | Admissible for development | No qualifying-KMS or per-unit-erasure claim follows from `LocalKeyStore`. |
| **I-12** | Admissible as the documented heuristic | Unicode Script classification, sentence/run rules, confidence policy and Chinese-script routing are explicit. The fixtures do not establish general segmentation accuracy or the numerical frequency claimed for residual nondeterminism in `lang.py`. |
| **I-13** | Admissible | Keyed references/digests and log-carried bindings avoid retaining plaintext request IDs or unkeyed argument digests. |
| **I-14** | Admissible | Ingestion equality precedes quota, and differing bytes conflict within the implemented identity domain. |
| **I-15** | Admissible as bounded degraded capture | An excluded language processor receives no content; capture records `und` and reports ineligibility. |

This decision confers no Gate 0, Gate 1a-core, deployment or runtime qualification and does not reopen the prior specification verdict for D4 0.38/evidence 1.40.

## 6. Repair tests and mutant evidence

### Seventh-review repairs

| Repair and mutant | Does the edit undo the repair? | Does the intended test discriminate it? |
| --- | --- | --- |
| F-I7-01 — `i7_01_send_ignores_containment` | Yes. It removes the containment loop immediately before the send transition. | Yes. `StartupContainment.test_failed_precondition_at_startup_is_contained` creates a committed right before actual resolver containment, then requires `begin_send` to raise `restore_unresolved` and the right to remain `committed` (`test_logged.py:315–353`). |
| F-I7-02 — `i7_02_capture_any_tenant` | Yes. It makes both tenant predicates in capture authorization ineffective. | Yes. `test_i7_02_another_tenants_owner_and_scope_are_refused` submits B’s owner/scope through A’s committer and requires refusal, no tagger invocation and no new manifest (`test_capture.py:308–321`). It discriminates admission; it does not separately isolate the fenced recheck from preflight. |
| F-I7-03 — `i7_03_wait_for_every_right` | Yes. Its `OR true` removes the older-than-cutoff restriction while retaining scope/state filtering. | Yes. `test_barrier_does_not_wait_for_newer_rights` keeps an older sender blocking, finishes it, and requires the same cutoff wait to succeed while the newer sender remains active (`test_release.py:86–101`). |

Each retained row lists the named intended test among failures. The mutations are therefore not supported solely by incidental failures elsewhere.

### Retained-run consistency

Read-only parsing and hashing established:

- **39** mutant definitions and **39** retained result rows.
- Every edit anchor occurs exactly once in its current target.
- Every recorded edit digest matches its definition.
- Every killed row lists at least one named intended test among its failures.
- The current source digest matches the retained report:  
  `a1060146bc11895cefa9cf70ffa4c3bbf5011df51b692d75018118f7278f8668`.
- The source declares **153** test methods, consistent with the reported control count.

The other 36 definitions were inspected against their target safeguards and relevant tests. They remove or weaken the named checks, ordering or durability operations; no additional edit-definition mismatch was found. Some are representative reversals rather than literal restorations of all historical code.

The report states a passing control and 39 intended-test kills under Python 3.12.16 and PostgreSQL 16.15 over TCP `127.0.0.1`. These are **author-reported executions**. The retained report contains failing test names rather than assertion tracebacks, and its source digest does not independently bind the historical test tree. Current source/report consistency is not independent reproduction.

### Equivalence claims

- **`i2_06_copy_entry`: accepted within the validated path.** Validation requires exactly `who` and `rights`; copying that validated entry and reconstructing those fields produce equal values.
- **`i3_01_validate_first`: accepted for the identified malformed pending-request trajectory.** The committer’s reservation check prevents the validation-refusal path from claiming the pending reference. This is not a universal statement that validation and pending lookup commute under every possible side effect.

## 7. Evidence mapping and P-1

### Mapped tests

`tests/README.md` correctly presents partial realizations rather than full qualification.

| Mapping | Supported discrimination and remaining limit |
| --- | --- |
| T10(a), T10(b) | Stored-result replay, one captured event and changed-argument conflicts on implemented paths; not complete concurrent service qualification. |
| T10(c) | Direct-capture ingestion identity, conflict and deduplication at full quota; session-bound capture remains absent. |
| T10(d), T10(f) | Transactional deduplication and ordered blocking using a synthetic effect table; no production indexer or worker-role qualification. |
| T10(e) | Canonical generation fencing with two committer instances in one process; not two deployed daemons or full log-writer ownership qualification. |
| S-1, S-5 | Selected database grants, protected-column layout, sealing and digest checks; not deployed credential/process/socket isolation. |
| S-4 and §7 | Selected permission, entitlement, session, tag, tombstone and archive behavior. Foreign-principal release authorization remains uncovered: F-I8-02. |
| C-1 | Inline-text limits, token patterns and quota paths; not file/archive ingestion or complete cleanup. |
| RL-1(d)–(j) | Selected pending, decision, ordering, restart, short-write and synchronization paths using file-backed copies. Foreign-tenant log admission remains uncovered: F-I8-01. Network deadlines and restore remain absent. |
| D4 0.36 start-up containment | The real resolver fixture now checks capture, new holds and pre-existing committed-right admission. Correctly not claimed as RL-1(n). |
| T02/T63 parts | Release states, fencing, fixed cutoff waits, exposure and selected tenant/session checks. No actual send-owner stream oracle or complete release accounting. |
| S-7 part | Cache lifetime, invalidation and overlapping unwrap cases; not full lifecycle integration or qualifying KMS behavior. |
| D4 §5.4 | Initial migration, known-definition checks, atomic DDL failure and synthetic batched resume. |

The language suite supplies 18 fixed evaluation strings and additional coverage, script and boundary examples. It supports regression claims for those cases, not held-out accuracy or a measured rate of rare rounding-dependent outcomes.

### Retained P-1 result

The JSON binds the current migration digest and records:

- Successful migration to version 1 and no changes on repeat application.
- Five interrupted migrations, each recovering at version 0 with no UPMS schemas, then migrating successfully.
- Five postmaster-kill rounds adding 179, 202, 162, 234 and 210 acknowledgements: **987 total**.
- No reported missing acknowledged events or idempotency rows, no differing result references, positions or decrypted results, and increasing positions in acknowledgement order.
- A successful checksum check with zero bad checksums.
- PostgreSQL 16.15, checksums enabled, `fsync=on`, `synchronous_commit=on`, `wal_level=replica`, and empty `listen_addresses`.

The probe source records acknowledged results in an fsync’ed side ledger and compares recovered identities, positions and decrypted results against it. This supports the README’s bounded migration-rollback and process-kill claims.

All five migration interruptions landed before migration commit. The record does not demonstrate every crash boundary. The writer creates synthetic canonical events through the committer; it does not exercise capture’s payload-object publication. No power-loss, node-loss, replica, qualifying-KMS, recovery-log service or release qualification follows.

I did not inspect the historical raw acknowledgement ledger or server logs and did not rerun P-1.

## 8. Reviewer account

**Material findings:** F-I8-01 and F-I8-02, both blocking D4 implementation defects. No new upstream SERIOUS CHALLENGE or empirical scientific-method finding is asserted.

**Realized results reviewed:** the author’s retained control/mutant report and P-1 JSON, compared with their source definitions and bounded claims. I produced read-only hash, count, edit-anchor, digest and source-comparison observations. I ran no tests, mutants, probes, application or database experiments. The counterexamples are static trajectories, not observed executions.

**Variants evaluated:** one pinned repaired implementation; 39 mutation definitions and their reported outcomes; two equivalence claims; and contextual comparisons of D4 0.36/0.38 and evidence 1.38/1.40. No variant was applied or executed. The language fixtures were reviewed; their selection/tuning history was not independently established.

**Persistence:** this record is the authorized deliverable for the owner’s harness to save. No candidate, authority text or retained evidence was changed.

