# UPMS Eighth-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`, high reasoning); this session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex read-only review, using file reads, hashing and static source inspection. Requested invocation: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 8 November 2026.  
**Governing protocol:** SSDP 7.2.1.

The reviewer is outside the stated Anthropic author family. Shared framing, tools and prior OpenAI reviews limit epistemic independence.

No tests, mutants, probes, application code or database operations were run. No files were written, created, renamed or deleted. This response is the review record for the owner’s harness to save.

## 1. Input identity and coverage

The review request was read first. Its SHA-256 matched:

`workplans/active/UPMS_Review_Request_Slice_1a_Core_Eighth_Review_Repairs.md`  
`485e422cb8f37407cde2b41ca5c7b3d1c2fa7555368ac720d0948fc1d15765b6`

All **52 package files matched**, initially and at the final recheck. Matching the package manifest does not establish that retained evidence applies to the current implementation; F-I9-02 identifies such a mismatch.

Abbreviations: `W/` = `workplans/active/`; `S/` = `src/upms/`; `T/` = `tests/`; `P/` = `probes/gate0/`.

| File | SHA-256 | Matched |
| --- | --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` | Yes |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Yes |
| `W/UPMS_Slice_1a_Core_Seventh_Review_Repairs_Astra_Review.md` | `4eee764e1f3970c20c1281f2ecba35fb83f0dae38c8b0a54fdbe9d615514915c` | Yes |
| `S/README.md` | `1ce7035fe798ab59c5457ef1361cae86b51b8d270cabb8e56ac0732e64d54148` | Yes |
| `S/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` | Yes |
| `S/authz.py` | `83d2ab850e7317393c1cbed589fe95cc34034ae17c12f5ff778f8e493e6929ec` | Yes |
| `S/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` | Yes |
| `S/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` | Yes |
| `S/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` | Yes |
| `S/capture.py` | `d58a18a4ee6ac67a58dd55ab4c4ac8e94f50f546c60bb75ec455091cf16e5267` | Yes |
| `S/committer.py` | `5d1e5e361a2f42ab42e804050f60c7db33d08053961d59e05f29b9ecc92925aa` | Yes |
| `S/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` | Yes |
| `S/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes |
| `S/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` | Yes |
| `S/db/migrations/0001_canonical.sql` | `184994cd7e1c719124379e4c0db24eb80e1c48e2695a3f9a414f14d20d08d0c6` | Yes |
| `S/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` | Yes |
| `S/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` | Yes |
| `S/lang.py` | `ac2c264b97e1456471751292cf18ed61be53f95240982abcef25f0409366cf75` | Yes |
| `S/logged.py` | `c03ea1b6cd8315d73690369e33677f2d8914d330490a7e81d21ed6795e310f39` | Yes |
| `S/objectstore.py` | `c514e4866b1c10b58d981435f9cd4dd5188c21d314af5a845b8f931498b4e053` | Yes |
| `S/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` | Yes |
| `S/recovery_log.py` | `b94e84c82e902879f8e78f7fa81309e0c13df144c03b1d2557407ea5d935ede3` | Yes |
| `S/release.py` | `5dc24fc0daf90bc21ca798d3c2358bc5638f2ba5f399c97c2723b0d2862c27c3` | Yes |
| `S/sessions.py` | `ae1b52e430f08dab464c224f985843803293c2361456b5898d531b2230fe1175` | Yes |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` | Yes |
| `T/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` | Yes |
| `T/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes |
| `T/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` | Yes |
| `T/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` | Yes |
| `T/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | Yes |
| `T/review_mutants.py` | `1d31e3b5eb4b665a862ae8f2e82d6ad484ec45b667854a2a2bfa26817b7d62dd` | Yes |
| `T/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` | Yes |
| `T/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` | Yes |
| `T/test_capture.py` | `43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce` | Yes |
| `T/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` | Yes |
| `T/test_lang.py` | `a2722044395cbb2712d2ba912ddf8e125131d8b30f430ebd56e614b93889c853` | Yes |
| `T/test_logged.py` | `f24f04bc85ed88e6cea01086d0da5e4f96ac2d00d6bf75598cc587b617d1f7e8` | Yes |
| `T/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` | Yes |
| `T/test_objectstore.py` | `01dae3c9c1ba0cfb1bd0aff0dec6d9ee29b4302db001640d4997b06f634cc509` | Yes |
| `T/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` | Yes |
| `T/test_recovery_log.py` | `57e234d5a2d7f5caef93ac4137b37a25fdc3a41a0667ab61c81ec4cd9a3d8f27` | Yes |
| `T/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` | Yes |
| `T/test_sessions.py` | `8178fda7b70031b3f69cd8b0979534056c7b46a181842492f3f1a556cae21c79` | Yes |
| `T/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` | Yes |
| `T/review_mutants_result.md` | `c3757ed1d107a9c8556a8f99dfd45d8495449d5e26606c6b25b602136b6ef5be` | Yes |
| `P/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` | Yes |
| `P/results/p1_migrations.json` | `511d56ea8e6af8d7f2c82e753b38d71d3f06b671d8cc91f085be3e0226f646cf` | Yes |
| `P/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` | Yes |

Additional governing sources were consulted selectively and matched their ratification bindings:

| File | SHA-256 | Matched |
| --- | --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Yes |

**Read and traced:** packaged implementation and SQL, tests and harness, implementation readings and repair tables, mutant definitions and retained outcomes, P-1 source and retained result, repository rules, ratification, owner decisions and the supplied previous review. Particular attention went to tenant binding, request reservation, log acknowledgement, publication, authorization, release transitions and language segmentation.

D4 0.36 was read selectively for implemented contracts, principally §§3–9 and §§13–15. Core 6.26 supplied the commit, publication and barrier contracts. Evidence 1.38 supplied mapped case definitions. D4 0.38 and evidence 1.40 were compared with their accepted predecessors for context, without reopening their specification verdicts.

**Not read exhaustively:** specification chronology, the rest of the authority corpus, D1/D2 texts, annexes, earlier review records beyond the supplied review, dependency implementations, environment locks, host-check files, historical assertion tracebacks, server logs and P-1 acknowledgement ledgers. Deferred functionality in `S/README.md` remains outside this verdict.

The software-design skill informed the review procedure. Historical memory informed review discipline only; current authority and candidate identities were checked from repository files.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE.** The blocking finding below is a D4 publication defect under coherent existing contracts.

**SC-I2-01 remains resolved in direction by D-150, with successor ratification outstanding.** Keeping D4 0.36’s conservative start-up containment is correct for this review. D-151 permits continued implementation before Gate 0; it does not establish qualification.

## 3. Findings

### F-I9-01 — Blocking: concurrent publication retries can publish an unfinished temporary file and delete the good staged copy

**Owner:** D4 implementation.

**Exact locations:**

- `src/upms/objectstore.py:235–258`: shared temporary name, unconditional removal, pathname-based link and staged-copy removal.
- `src/upms/objectstore.py:262–278`: an existing object with the wrong digest raises `ObjectConflict`.
- `src/upms/capture.py:171–188`, `225–230`: retries publish the original event’s staged object after leaving the canonical commit.

**Contract:** Core 6.26 §9.2 and D4 0.36 §8.2 require integrity-preserving publication. The repaired publisher specifically promises that an interrupted write cannot leave a partial object under the committed name (`objectstore.py:216–220`).

**Concrete counterexample, derived statically:**

1. A capture commits event E, but publication fails before creating its committed object. Its verified, durable staged ciphertext S remains. This is the existing retry fixture’s state.
2. Two retries reach `ensure_published(E)`. Their canonical transactions can run serially; publication runs afterward, outside the committer lock. Both find the same S and enter `publish`.
3. Publisher A creates `.tmp.<E>.<run>`, writes all ciphertext, synchronizes it and closes its descriptor. Pause A immediately before line 248.
4. Publisher B reaches line 237 and unlinks A’s temporary file, treating it as an interrupted attempt. B creates the **same pathname**, writes only a prefix and pauses before completing `_write_all`.
5. A resumes. Its `os.link(tmp, staged.unit, …)` links **B’s unfinished inode**, not the inode A wrote and synchronized. The committed name was absent, so the link succeeds.
6. A removes the temporary pathname, synchronizes the shard, then removes and synchronizes away the good staged copy S.
7. B’s remaining write fails with an I/O error, or the process crashes before completing it. The committed name now refers to a partial object; S has been removed. A’s complete temporary inode was already unlinked in step 4.
8. Capture’s final `make_durable` detects the wrong digest and raises `ObjectConflict`. Subsequent retries encounter the poisoned committed name. They cannot complete publication from S because S is gone.

No hostile filesystem actor or concurrent canonical transactions are required. Both publishers are legitimate retries of the same committed event.

The final digest check prevents a false successful capture acknowledgement in this trajectory. The defect is nevertheless material: publication itself destroys the available recovery copy and installs an incomplete committed object. This is stronger than a harmless duplicate-publisher exception.

**Evidence gap:** `test_interrupted_write_does_not_poison_the_name` exercises one publisher. The publication and capture retry tests do not interleave two publishers using the same staged run and unit. The corresponding serial-write mutant therefore does not discriminate this failure.

**Bounded repair:** Give each publication attempt exclusive ownership of its temporary file, and link only the inode that attempt completed and synchronized. Never unlink another live attempt’s temporary file. Preserve the verified staged copy until a matching committed object is established, and make concurrent staged-name cleanup idempotent. Add a deterministic two-publisher regression with the interleaving above, including failure of B’s partial write and successful later recovery.

### F-I9-02 — Nonblocking for this static implementation verdict: retained P-1 evidence binds the previous schema

**Owner:** D4 evidence applicability.

**Exact locations:**

- `probes/gate0/results/p1_migrations.json:6`.
- `src/upms/README.md:186`.
- `probes/gate0/README.md:8`.
- Review request §1, the current-schema P-1 claim.

**Concrete contradiction:**

The retained JSON records migration digest:

`2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5`

The reviewed migration’s actual digest is:

`184994cd7e1c719124379e4c0db24eb80e1c48e2695a3f9a414f14d20d08d0c6`

The former is also the migration hash in the supplied preceding review. The implementation README explicitly records that the eighth-review repair changed schema version 1 in place.

Consequently, this retained artifact does **not** substantiate the request’s claim that P-1 was rerun on the current schema. Its successful observations remain historical evidence for the schema it names. This does not establish whether another, unretained run occurred.

**Bounded repair:** Preserve the existing result as historical evidence. Retain a new P-1 result against the repaired migration, with the actual migration digest, and update the evidence reference and claim accordingly. Until then, current-schema P-1 execution is unestablished. No probe was run during this review.

### F-I9-03 — Nonblocking: the database tenant-binding claim is broader than the constraints

**Owner:** D4 schema/evidence description.

**Exact locations:**

- `src/upms/README.md:180`.
- `src/upms/db/migrations/0001_canonical.sql:285–299`, `610–642`.
- `tests/test_release.py`, `TenantBinding.test_mixed_tenant_rows_are_refused_by_the_database`.

**Concrete counterexample to the database claim:**

Take a valid direct-entry event EB and its context frame in tenant B, with a null session. With both tenants A and B present, an ordinary privileged canonical write can change that frame’s `tenant_id` to A while leaving `revision_id=EB`.

The existing constraints permit this:

- `context_frame.revision_id` has a single-column foreign key to `event`.
- `context_frame.tenant_id` independently references an existing tenant.
- The new composite constraint on `context_frame` covers only `session_id`; a null session imposes no tenant agreement.
- No composite constraint binds the frame’s revision to its tenant.

Thus the statement that the database refuses mixed-tenant state “whatever the code above it does” is false. Other references, including `record.prior_revision`, also lack the claimed composite binding.

The named database test checks one mixed **record owner**, not every relational reference. I found no ordinary `capture_direct` input that creates the mixed context frame; its current writer uses its own new event identity. This is therefore a nonblocking defense-in-depth and claim-accuracy finding, not a demonstrated caller-level tenant escape.

**Bounded repair:** Complete the intended tenant constraints for ordinary relational references, including the context frame’s parent event, and expand the structural regression accordingly. Document application-enforced or deliberately exceptional references explicitly instead of claiming universal database enforcement. Preserve the intended ability to record refusals involving a foreign supplied principal; adding indiscriminate foreign keys to refusal metadata would change that behavior.

## 4. Disposition of prior findings

“Closed” below means the bounded counterexample is removed by inspected source, without independent execution.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-I8-01** | **Closed** | `logged.py:143` checks principal and scope against the committer tenant before append; lines 260–262 repeat the check during fenced application. Unlogged refusals choose a local result scope. The original foreign request cannot enter and obstruct the log. |
| **F-I8-02** | **Closed** | `release.py:138` checks the recipient with or without a session. Record authorization denies a foreign principal before entitlement at `authz.py:136–144`. Composite record-owner and release-principal constraints also reject the original mixed rows. |
| **F-I3-02** | **Reopened for concurrent publication**, under F-I9-01 | The serial interrupted-write repair remains effective, but its temporary-name ownership fails when two retries overlap. |
| **F-I7-01, F-I7-02, F-I7-03** | **Remain closed for their bounded trajectories** | Containment is checked before sending; capture admission binds tenant identities; barrier waits retain their fixed cutoff. |
| **F-I6-04** | **Remains closed for its outstanding containment trajectory** | Capture, release admission and committed-right sending consult the shared containment state. |
| **SC-I2-01** | **Direction resolved; ratification boundary open** | D-150 directs the successor rule. Accepted-current 0.36 containment remains in force. |
| **F-I1-11** | **Result-comparison repair remains closed; current applicability open under F-I9-02** | P-1 compares recovered identities, positions and decrypted results, but its retained run names the previous migration. |

The supplied prior review’s other bounded closures remain undisturbed. F-I9-03 limits the new blanket database claim; it does not reopen either original F-I8 caller trajectory.

## 5. Decision and readings

**NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired, within their stated scope.**

The decision rests on **F-I9-01’s concrete concurrent-publication trajectory**: a retry can link another retry’s incomplete temporary file and delete the verified staged copy. This occurs in implemented publication and retry paths, without relying on deferred restore, replica, network-log or send-owner functionality.

Both specifically requested eighth-review repairs are closed. Their closure does not establish correctness of the assembled implementation.

| Reading | Admissibility | Bound |
| --- | --- | --- |
| **I-1** | Admissible | Grouped sealing preserves the specified deletion-unit and associated-data boundaries. |
| **I-2** | Admissible | Scope-keyed equality digests can support protected uniqueness; rotation remains deferred. |
| **I-3** | Admissible | Terminal results remain distinct from pending completion and delivery failures. |
| **I-4** | Admissible | A separate protected result table realizes result-record semantics. |
| **I-5** | Admissible | Generation fencing and the disclosed stalled-transaction takeover limitation are explicit. |
| **I-6** | Admissible | `scope_key_ref` concretizes the wrapping-key relationship. |
| **I-7** | Admissible | Principal/session tables and append-only group history support the required identities. |
| **I-8** | Admissible | Fence-time timestamps are distinguished from commit instants; positions order commits. |
| **I-9** | Admissible | Channel and archive-state spellings preserve specified meanings. |
| **I-10** | Admissible | Sorted-key JSON without floats defines a bounded canonical argument domain. |
| **I-11** | Admissible for development | `LocalKeyStore` establishes neither qualifying-KMS nor per-unit-erasure claims. |
| **I-12** | Admissible as the documented heuristic | Script/run segmentation, confidence policy and Chinese-script fallback are explicit. Fixed fixtures do not establish general accuracy or the numerical frequency asserted for residual nondeterminism. |
| **I-13** | Admissible | Keyed references/digests and log-carried bindings avoid retained plaintext request IDs and unkeyed argument digests. |
| **I-14** | Admissible | Ingestion equality precedes quota, and different bytes conflict within the implemented identity domain. |
| **I-15** | Admissible as bounded degraded capture | An excluded language processor receives no input; capture uses `und` and reports ineligibility. |

Reading admissibility does not excuse F-I9-01. This review grants no Gate 0, Gate 1a-core, deployment or runtime qualification and does not ratify D4 0.38/evidence 1.40.

## 6. Repair tests and mutation evidence

### Eighth-review repairs

| Mutant | Edit assessment | Intended-test discrimination |
| --- | --- | --- |
| `i8_01_log_admission_any_tenant` | Removes the pre-append tenant check; leaves the fenced check. | The intended test requires no log growth, unchanged foreign permission revision and a successful later local operation. It discriminates admission even though the remaining fenced check prevents the original foreign effect. |
| `i8_02_release_any_principal` | Removes the release caller’s `require_local` check. | The intended test requires `not_found_or_unauthorized`, no release record and a still-held right. The remaining database constraint rejects the mixed owner and becomes `release_unavailable`, so the test discriminates the admission/error contract. This mutant does **not** recreate durable foreign-owned state with the new database guard intact. |
| `i8_02_entitlement_across_tenants` | Disables the hard tenant denial in `rights_on`. | The fixture deliberately bypasses foreign-key enforcement to create a mixed-owner record. It isolates authorization: removing the check allows own-record entitlement. |
| `i8_db_owner_any_tenant` | Removes the composite record-owner foreign key. | The intended insert now lacks that rejection. This isolates the owner constraint, not the entire tenant-reference graph. |

Each retained row lists its named intended test among failures. The evidence is therefore not solely failure in unrelated tests.

The pre-append tenant check is directly discriminated. The log’s **step-3 tenant recheck** was inspected but is not independently isolated by a new mutant/test in this package.

### Retained-run consistency

Read-only AST parsing and hashing established:

- **43** mutant definitions and corresponding retained rows.
- Every edit anchor occurs exactly once in its current target.
- Every recorded edit digest matches its definition.
- Every killed row names at least one intended test among its failures.
- Current source digest matches the report:  
  `66b6d8e34d3a56628a196f21885a717230b6821feef11bfad88f0c481ef2a490`.
- The test source declares **157** test methods, consistent with the reported control count.

The definitions remove or weaken the named safeguards, ordering or synchronization operations. Some are representative reversals, not literal restoration of an entire historical implementation.

The report describes a passing control and 43 intended-test kills under Python 3.12.16 and PostgreSQL 16.15 over TCP `127.0.0.1`. These remain **author-reported executions**. Failing test names are retained, but assertion tracebacks are not; the report’s source digest also does not independently bind the historical test tree. Static consistency is not reproduction.

### Equivalence claims

- **`i2_06_copy_entry`: admissible within the validated path.** Validation requires exactly `who` and `rights`; copying the validated entry and reconstructing those fields produce equal values.
- **`i3_01_validate_first`: admissible for the identified malformed pending-request trajectory.** The committer’s reservation prevents the refusal path from claiming the pending reference. This is a bounded equivalence, not a universal claim that validation and pending lookup commute.

## 7. Evidence mapping and P-1

### Mapped tests

`tests/README.md` appropriately labels partial realizations. Inspection supports these bounds:

| Mapping | Supported discrimination and limit |
| --- | --- |
| T10(a)–(c) | Stored-result replay, changed arguments, direct-capture ingestion identity and quota deduplication. No concurrent-publication coverage: F-I9-01. |
| T10(d), T10(f) | Transactional deduplication and ordered blocking with a synthetic database effect table; no production indexer qualification. |
| T10(e) | Two committer instances exercise generation fencing; not two deployed daemons or log-writer ownership qualification. |
| S-1, S-5 | Selected grants, protected-column layout and plaintext/digest checks; not deployed credential, process or socket isolation. |
| S-4 and §7 | Selected permissions, own-record entitlement, session grants, tags, tombstones and archive behavior. The new foreign-owner fixture isolates tenant denial. |
| C-1 | Inline text limits, selected never-store patterns and quota paths; not file/archive ingestion or complete cleanup. |
| RL-1(d)–(j) parts | File-backed log copies, pending decisions, ordering, restart and write/synchronization failures; not network deadlines or restore qualification. |
| D4 0.36 containment | Resolver containment exercised against capture, new release holds and a previously committed right. Correctly not presented as RL-1(n). |
| T02/T63 parts | Release transitions, fencing, fixed cutoff waits and exposure; no actual send-owner stream oracle or complete accounting. |
| S-7 part | Cache lifetime and invalidation, including overlapping unwrap; not full lifecycle or qualifying-KMS integration. |
| D4 §5.4 | Initial migration, definition checks, transactional DDL failure and synthetic batched resume. |

The language suite contains 18 fixed evaluation strings plus script, boundary and coverage examples. It supports those regression expectations. It does not provide held-out accuracy, calibration or a measured rate of quantization-boundary nondeterminism.

### Retained P-1

For **the previous migration identified in its JSON**, the retained result records:

- Successful migration to version 1 and a no-op rerun.
- Five interrupted migrations recovering at version 0 with no UPMS schemas, then migrating successfully.
- Five postmaster-kill rounds adding 179, 202, 162, 234 and 210 acknowledgements: **987 total**.
- No reported missing acknowledged events or idempotency rows, differing result references, positions or decrypted results.
- Increasing positions in acknowledgement order.
- Zero reported bad checksums.
- PostgreSQL 16.15 with checksums, `fsync`, synchronous commit and replica WAL settings enabled, and empty `listen_addresses`.

The probe source writes acknowledged results to an fsync’ed side ledger and compares recovered result identities, positions and decrypted values. Its observations support the README’s bounded historical migration-rollback and process-kill account.

They do **not** establish a current-schema run, because of F-I9-02. All five migration interruptions also landed before migration commit. The writer creates synthetic canonical events through the committer, without capture’s object publication. Consequently P-1 cannot answer F-I9-01 and establishes no power-loss, node-loss, replica, qualifying-KMS, recovery-log-service or release qualification.

## 8. Reviewer account

**Material findings:** F-I9-01 is blocking; F-I9-02 and F-I9-03 are nonblocking within this static review’s scope. No new upstream SERIOUS CHALLENGE or empirical scientific-method finding is asserted.

**Realized results reviewed:** the retained control/mutant report and P-1 JSON, compared with their source definitions, bindings and bounded claims. I produced read-only hash, count, edit-anchor, digest and specification-difference observations. I ran no tests, mutants, probes or database experiments. The publication and schema counterexamples are static trajectories, not observed executions.

**Material areas unexamined:** historical raw execution logs and acknowledgement ledgers, deployed services, external dependencies’ internals, deferred functionality and full gate evidence. Materiality was assessed against the requested contracts for identity, authorization, tenant isolation, publication, recovery and evidence applicability.

**Variants evaluated:** yes—one pinned implementation, 43 mutation definitions and their reported outcomes, two equivalence claims, and contextual comparisons of D4 0.36/0.38 and evidence 1.38/1.40. No variant was applied or executed. The earlier implementation campaign and language-fixture selection/tuning history were not reconstructed; these counts are local to this review.

**Persistence:** this response is the authorized review record for the owner’s harness to save. No candidate, authority text or retained evidence was changed.

