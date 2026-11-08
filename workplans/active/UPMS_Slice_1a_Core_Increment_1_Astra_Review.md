# UPMS Slice 1a-core Increment 1 Review (Astra)

**Reviewer:** Codex, OpenAI family. GPT-6 Astra is the model named in the supplied invocation; the backend identity is not independently attested by this review’s tools.  
**Harness:** Read-only repository inspection through Codex tools; supplied launch command: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 8 November 2026.  
**Governing method:** SSDP 7.2.1; software-design skill, independent implementation-review route.  
**Independence:** This review authored none of the submitted implementation. The request attributes implementation, tests and probe to Claude, Anthropic family. OpenAI-family reviews of the governing specifications remain a common-mode limitation. No subagents were used.

## Inputs and custody

The request was read first. Its hash and all 23 package hashes matched on initial inspection and final recheck. No repository files were written, created, renamed or deleted. No PostgreSQL instance, tests, probes or mutants were run. This response is the review record for the supplied harness to save.

Paths below are relative to the repository root.

| File | Verified SHA-256 | Match |
| --- | --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_1.md` | `56e1313815c913399557f5807e4b7c8411a8ae73a92700c5683dfa58887ef680` | Yes |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` | Yes |
| `workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Yes |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Yes |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_42.md` | `4e2446991fd61fccf136dd8ac589be7a859f172b23c6b444fb8c510f5418405a` | Yes |
| `src/upms/README.md` | `2ea9e7439c217bce049d678330ea37cf3948f903e22b3ea8421dd275b90a745a` | Yes |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` | Yes |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` | Yes |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` | Yes |
| `src/upms/crypto.py` | `c7366f0ca7d2985f216717a388394114922d9cb43fa9ff101c4fac514e9d343d` | Yes |
| `src/upms/committer.py` | `6b947248c7be2d8c1cdb95a04eb550adb61781816237b8daa59449ef9982c8c6` | Yes |
| `src/upms/bootstrap.py` | `451f943c0dbb9ea9df582d17f421c2de09da244d06b65ac406a08dccc2733976` | Yes |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` | Yes |
| `src/upms/db/migrations/0001_canonical.sql` | `0d3cca0cb02b4f29f7a16bfa05ea056f0a2c25fcc47f0440fd98624efb661ae5` | Yes |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` | Yes |
| `tests/README.md` | `96c79b3293a6777a1dcd6f0215ee67444f18d06ff5e64cae440da16d3165f0e3` | Yes |
| `tests/base.py` | `b32a9ef004de412957eb5564ec1e24f37a531c48b2a38ba21a45aa085c0214be` | Yes |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | Yes |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` | Yes |
| `tests/test_structure.py` | `46755746f59851344feb6f55e87b67fbba9b7c3e06575ce6ac4fef2fcc60d479` | Yes |
| `tests/test_committer.py` | `aabef93ac3d005fd44b7a29b81c56f4b5bc51acad344940454e8ea310fa19c70` | Yes |
| `probes/gate0/p1_migrations.py` | `6e2200a271575557fa331d8bdb155d7ec3356bfb7b45dd8e7f920adcf7c2fa76` | Yes |
| `probes/gate0/results/p1_migrations.json` | `6ebfe61c945f397cf82334f5829639b7826b4c0b92d33decbe72a6ec128786d0` | Yes |

Additional repository inputs:

| File | SHA-256 | Binding/read extent |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Matches ratification; selected clauses of §§5, 9, 12 and 14 |
| `probes/gate0/README.md` | `e999c9f0fef91693e93cb938838141eb25c18ae4a69f019ef9d56b14ed2bcb60` | Fully read; no supplied expected hash |
| `src/upms/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` | Fully read; no supplied expected hash |
| `src/upms/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Empty; no supplied expected hash |
| `tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Empty; no supplied expected hash |
| `tests/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` | Fully read; no supplied expected hash |

**Reading boundary.** All submitted implementation, SQL, test and probe files were read in full. D4 §§2–6, §15, §18 and §§22–24 were read, with additional inspection of §§1, 8, 9.5–9.6 and 12–14 and the intervening interface material. Evidence §§1–4.1 were read, particularly S-1, S-5, S-7 and T10. Profile host, storage, KMS, capacity and probe clauses were examined.

Not comprehensively read: the remainder of D4; evidence cases after §4.1 and its clause inventory; the profile’s runtime-integration detail; the complete D3 manual and annexes; D1/D2; underlying ratification evidence; dependency lockfile contents; other probe results; or implementation outside this package, including `recovery_log.py` and its tests. The SQL comment’s referenced `src/upms/db/README.md` does not exist. No live database, raw probe acknowledgement ledger, retained database directory or author mutant artifacts were examined.

## SERIOUS CHALLENGES

No new SERIOUS CHALLENGE to accepted D1–D3 or D4 authority is established by this bounded review. The findings below concern executable conformance, proposed implementation readings, and evidence limits. I-3’s pending-error interpretation must return to D4; it cannot amend the accepted contract by implementation precedent.

## Findings

### F-I1-01 — Blocking: sensitive arguments leave a plaintext guessing oracle

**Owner:** D4 implementation, constrained by core §5.6 and D4 §5.2.

**Location:** `src/upms/canonical.py:39–41`; `src/upms/committer.py:269–272`; `src/upms/db/migrations/0001_canonical.sql:396–407`.

`argument_digest` is an unkeyed SHA-256 of the operation and logical arguments, stored directly in the idempotency row. Core 6.26 §5.6 explicitly prohibits durable plaintext hashes of sensitive values and requires protected, tenant-scoped integrity data.

**Counterexample:** A captured note has one of two known possible texts. Someone possessing a canonical database copy can compute the two public serializations and hashes and identify the text from `idempotency.argument_digest`, without any payload or KMS key. The same digest also links equal arguments across tenants. Sealing the result record does not protect this column.

**Bounded repair:** Replace the durable raw digest with a protected, tenant-bound comparison representation. Reconcile its deletion and retry behavior with core §5.6, using the accepted recovery-log keyed-binding approach where applicable. Include existing rows and retained copies in the repair’s impact analysis. Test low-entropy guesses against the stored representation, rather than scanning only for literal plaintext.

### F-I1-02 — Blocking: cache invalidation and lifetime can be bypassed

**Owner:** D4 implementation; D4 §15.

**Location:** `src/upms/crypto.py:141–157`; `src/upms/committer.py:86,101–123`.

Two independent paths violate the claimed cache boundary:

1. **Barrier race:** Thread A misses the cache and starts `unwrap()` outside the lock. Thread B calls `drop_subject(U)`, which completes. A then inserts the old unwrap’s key into the cache. A subsequent lookup returns that key without a post-barrier unwrap.
2. **Transaction-local lifetime:** `Txn.unit_key()` memoizes raw keys without an unwrap timestamp or expiry. A transaction obtains an existing key at time 0, the KMS revokes access, and the transaction remains alive beyond 60 seconds. Its next `seal()` reuses `_unit_keys[U]` without consulting the bounded cache or KMS.

Neither trajectory requires implementing retrieval or deletion; both arise in the submitted key-handling API.

**Bounded repair:** Serialize invalidation with publication of in-flight unwraps, and preserve/enforce unwrap expiry in transaction-local reuse. Add deterministic tests for an unwrap overlapping invalidation and for transaction-local reuse after expiry. `test_ttl_and_barrier_drop` currently exercises only sequential calls through `KeyCache`.

### F-I1-03 — Blocking: the runtime role cannot perform the schema-version check

**Owner:** D4 implementation; D4 §5.4 and §3.2.

**Location:** `src/upms/db/migrate.py:65–76,87–123`; SQL grants at `0001_canonical.sql:551–583`; `tests/test_structure.py:46–49`; `tests/test_migrate.py:23–26`.

The migration schema is revoked from `PUBLIC`, and `upms_core` receives neither schema usage nor read access to its record table. Yet `require_current()` reads that table and is documented as the daemon’s startup check.

**Counterexample:** Migrate a fresh database successfully, connect as `upms_core`, and call `require_current()`. The role cannot complete `_recorded()`’s metadata access. Tests conceal this integration failure by invoking version checks as the bootstrap superuser; another test expressly requires that the runtime role lack schema usage.

The submitted committer also does not call `require_current()`, so its existing startup path does not reject a database carrying an unknown recorded schema version.

**Bounded repair:** Provide narrowly scoped read-only access to version metadata, keep migration mutation privileged, and enforce the check before canonical access. Test current, pending, unknown and changed-definition cases through the actual runtime role.

### F-I1-04 — Blocking: replay precedes the authorization hook

**Owner:** D4 implementation; D4 §6.1 ordering, with §7 implementation deferred.

**Location:** `src/upms/committer.py:12–16,293–295,308–321`.

The documented operation hook owns authorization, but the committer resolves and decrypts an existing result before invoking that hook.

**Counterexample:** A first request succeeds. Its authorization is subsequently withdrawn. The same request is retried with an `apply` implementation that would now raise `forbidden`. The replay branch returns the protected stored result without ever executing that authorization check.

This is a defect in the existing transaction interface and ordering, not a demand to implement the complete authorization service now. A later release check remains necessary but does not satisfy §6.1’s authorization-before-idempotency ordering.

**Bounded repair:** Give the transaction owner a mandatory authorization phase before idempotency lookup, distinct from the mutation hook that replay must skip. Keep expected-revision and mutation checks in their specified subsequent positions. Test replay after authorization changes and verify that the authorization phase actually runs.

### F-I1-05 — Blocking foreclosure: log-first callers cannot supply the result record’s pre-allocated identity

**Owner:** D4 implementation; D4 §§14.1–14.2.

**Location:** `src/upms/committer.py:260–273,288–300,327–344`.

The API accepts `log_position`, but `_store_result()` unconditionally generates a new result identity inside the canonical transaction.

**Counterexample:** A future log-first operation pre-allocates result identity `R0` and durably records it in its operation entry. Passing that entry’s `log_position` to the current committer creates result `R1` instead. There is no parameter by which either the successful or void path can use `R0`.

Thus the existing foundation cannot satisfy the requirement to pre-allocate identities for every created record without reworking this code.

**Bounded repair:** Accept and validate the pre-allocated result identity for log-bound operations, use it on both terminal paths, and preserve it during resolution/replay. Keep allocation internal for operations that do not require log-first allocation. Full recovery-log implementation remains deferred.

### F-I1-06 — Blocking reading defect: I-3 turns a pending barrier into a permanent void result

**Owner:** D4 interpretation and dependent implementation.

**Location:** `src/upms/README.md:30`; `src/upms/committer.py:49–52,320–345`. Governing clauses: D4 §§12.3 and 13.2.

I-3’s exhaustive exception list omits `barrier_deadline_failed`. The generic handler consequently treats it as terminal.

**Counterexample:** An operation reports `UpmsError("barrier_deadline_failed")` because an older release right remains blocking. The committer rolls back the operation, stores a void result, and subsequently replays that void result forever. The accepted contract instead keeps the request pending; a published restriction must not be undone merely because its acknowledgement fence is unfinished.

**Bounded repair:** Revise I-3 at D4 to distinguish terminal operation outcomes from pending completion and delivery failures. Represent the barrier’s committed effect and pending acknowledgement separately. Merely adding this error to `NOT_RECORDED` is insufficient if doing so still rolls back an already-required restriction.

### F-I1-07 — Blocking: the record-kind constraint excludes release records

**Owner:** D4 schema; D4 §§5.2–5.3.

**Location:** `src/upms/db/migrations/0001_canonical.sql:168–186,420–431`.

D4 §5.2 requires one `record` row per revision of every specified record kind, and §5.3 explicitly includes release records. The SQL’s closed `record.kind` enumeration excludes releases. The separate release table does not carry the omitted common record fields.

**Counterexample:** A release can be inserted into `canonical.release`, but its corresponding `record` row with kind `release` is rejected. Omitting that row loses the required common representation, including logical/revision identity, home scope, owner, schema version, source classes, restrictions and archive state. Relabeling it as an event or control changes its specified kind.

**Bounded repair:** Reconcile release identity with the common record representation and extend the closed enumeration appropriately. Add a schema test that constructs every governed record kind and verifies its common fields and subtype linkage; table-name equality alone cannot establish this.

### F-I1-08 — Blocking: the span language constraint is not BCP 47

**Owner:** D4 schema; D4 §5.2.

**Location:** `src/upms/db/migrations/0001_canonical.sql:226`.

**Counterexample:** Valid private-use tag `x-whatever` is rejected because the expression requires a two- or three-letter initial subtag. Conversely, `de-419-DE`, which contains two region subtags, is accepted by the expression. RFC 5646 explicitly gives these as valid and invalid examples respectively. [RFC 5646, Appendix A](https://www.rfc-editor.org/rfc/rfc5646.html#appendix-A)

**Bounded repair:** Use a BCP 47-conforming validation boundary and ensure the SQL constraint does not reject valid tags that boundary accepts. Include private-use, grandfathered, extension and invalid repeated-component cases. This is a correction to the currently claimed schema contract, not a request to implement language detection.

### F-I1-09 — Blocking foreclosure: deleting result content discards the surviving error on replay

**Owner:** D4 implementation; D4 §6.2, with lifecycle execution deferred.

**Location:** `src/upms/committer.py:233–242,309–318`; `src/upms/db/migrations/0001_canonical.sql:382–394`.

The schema deliberately permits `result_record.sealed = NULL` after content deletion and retains `outcome` and `error_code`. `open_result()` does not select those surviving fields.

**Counterexample:** A stored void result is `preview_changed` with protected preview content. The later lifecycle removes that content by setting `sealed` to null. Retrying the original request returns only `{"result_missing": result_id}` as its structured result. The surviving `preview_changed` error code is not returned; deliberate content deletion is conflated with a missing result.

**Bounded repair:** Read and return the surviving receipt fields when content is deleted, distinguishing that state from restore-related absence or corruption. Test the lifecycle-permitted null-content state directly; implementing the purge scheduler is unnecessary for this discriminator.

### F-I1-10 — Nonblocking implementation-documentation defect: I-1 assigns every declaration to an event

**Owner:** D4 reading.

**Location:** `src/upms/README.md:28`; contrast SQL `0001_canonical.sql:254–264` and D4 §8.4.

**Counterexample:** An agent writes a coordination record with required declarations. There need be no enclosing event revision. I-1 nevertheless says declarations use “the event revision” as their deletion unit. The SQL correctly allows their `revision_id` to reference any record.

**Bounded repair:** State that a declaration belongs to its enclosing record revision, which is an event revision for event declarations. The shared sealed-column approach is admissible; this universal event-only mapping is not. This textual repair need not change the existing SQL.

### F-I1-11 — Nonblocking evidence limitation: the probe does not compare recovered results with acknowledged results

**Owner:** Evidence realization and claims.

**Location:** `probes/gate0/p1_migrations.py:190–222`; `probes/gate0/README.md:8`.

**Counterexample:** After recovery, an acknowledged request still has an idempotency row joined to a result record, and its acknowledged event still exists, but the result record contains the wrong ciphertext or references another existing result. The probe’s missing-row counts remain zero and `no_acknowledged_commit_lost` remains true.

Similarly, `positions_unique` establishes uniqueness of the retained set, not order relative to acknowledgements, and is not included in the verdict predicate.

**Bounded repair:** Describe this result as preservation of the checked rows, or strengthen the probe to replay each acknowledged request and compare its decrypted result and receipt with the fsynced acknowledgement record. Record and verify position order if claiming monotonicity through restart.

## Readings I-1 through I-11

These are interpretation judgments, not owner ratification.

| Reading | Admissible? | Judgment |
| --- | --- | --- |
| **I-1** | **Not wholly as written** | Grouping protected fields into authenticated ciphertext is admissible. Declarations must use their enclosing record revision, not invariably an event revision: F-I1-10. |
| **I-2** | **Yes** | Keyed lookup values are supported by §9.6. Their key version, rotation and exact-identity behavior still need later realization. This does not authorize F-I1-01’s unkeyed argument hash. |
| **I-3** | **No, as an exhaustive outcome rule** | Its treatment of `barrier_deadline_failed` contradicts pending completion: F-I1-06. Authentication/fencing failures and delivery failures cannot be collapsed into one terminal-result rule. |
| **I-4** | **Yes** | A dedicated result table and deletion unit are compatible with delegated physical layout. It must retain and return the specified surviving receipt: F-I1-09. |
| **I-5** | **Yes, as a fencing strategy** | Generation validation under the tenant row lock is consistent with §6.1. This is not proof of unconditional liveness: an old transaction holding that row lock can stall takeover because only its separate advisory-lock session is terminated. |
| **I-6** | **Yes** | A scope wrapping-key reference is an admissible physical detail. |
| **I-7** | **Yes** | Principal/session tables implement required state; restricting history to insert/read is appropriate for the service role. |
| **I-8** | **Yes** | The database timestamp is a transaction timestamp, with commit positions providing ordering. It must not be represented as a measurement of the exact COMMIT instant. |
| **I-9** | **Yes** | These spellings preserve the specified channel and archive-state meanings. |
| **I-10** | **Yes, as a serialization choice** | Sorted JSON with an explicitly bounded value domain is admissible. Operation-specific input contracts must preserve their values within that domain. It does not justify storing a plaintext digest. |
| **I-11** | **Yes, for this development-only scope** | The local implementation is explicitly nonqualifying. It does not replace D-126’s OpenBao decision or establish secondary-key durability, KMS qualification or erasure. |

## Concurrency, failures and later-contract compatibility

The principal serialization mechanism is sound in the inspected normal path: `_begin()` checks generation while holding the tenant’s committer row lock, then advances the transactional position counter. A successor cannot advance the generation past an existing transaction’s held row lock. A transaction starting after the successor’s generation change is fenced. Rolled-back position allocations are not committed positions.

I found **no concrete trajectory in that inspected path proving two superseded-generation committers successfully commit, or committed tenant positions repeat or decrease**. This is source analysis, not an executed concurrency result. Existing fencing tests cover sequential takeover; they do not stall a live canonical transaction during takeover or exercise competing takeover attempts.

Epoch changes, outbox inserts, the result record and idempotency row occur inside the same successful canonical transaction. Refusal rolls back operation writes before a separately fenced void transaction. A return from inside the transaction context is not delivered until context exit completes. These are useful positive findings, bounded by the outcome-classification and interface defects above.

Later-contract assessment:

- **Log-first:** `log_position` and separate void storage are useful preparation. Pre-allocated result identities are not supported: F-I1-05.
- **Release rights:** The listed states and barrier-epoch fields are represented. Authorization-before-replay and pending barrier completion require rework: F-I1-04 and F-I1-06.
- **Result deletion:** Nullable ciphertext and surviving receipt columns are useful preparation, but replay does not honor that state: F-I1-09.
- **Key rotation:** The live-key uniqueness index explicitly lacks the contract’s rotation/rebuild exception. Rotation is deferred, but that index must be reconciled before implementing concurrent live versions.

Absence of the deferred recovery log, capture pipeline, consumers, retrieval and lifecycle engines is not itself used to justify this increment’s NO-PASS.

## Evidence assessment

The submitted tests provide useful focused checks, but do not close their complete evidence-specification cases. In particular:

| Claimed area | What inspection supports | Remaining discriminator |
| --- | --- | --- |
| T10(a), (b) | Same-process repeat and changed-argument checks; event count and result equality | Restart replay, changed authorization, deleted result content, log-bound identities |
| T10(e) | Live-lease rejection and sequential expired-lease takeover | Actual separate daemon processes, in-flight transaction takeover, competing contenders |
| S-1 database portion | Canonical table-write denial, selected forbidden reads, history mutation denial | Complete effective column-read allowlist and runtime schema-check privileges |
| S-5 | Protected-column-name exclusion; plaintext-marker scans of context frames and results | Protected content under other column names, other record kinds, low-entropy hashes |
| §5.4 | Initial DDL, rerun, unknown/changed metadata, synthetic batch resume and DDL rollback | Runtime-role checks; preservation of real restriction, tombstone, barrier and history data |
| S-7 cache portion | Sequential TTL and drop behavior | Concurrent unwrap/invalidation and transaction-local cached-key expiry |

Five hypothetical wrong variants illustrate the limits; none was built or run:

1. Grant the worker `SELECT` on principal credential hashes. The tested forbidden-read list does not include that column.
2. Add a plaintext coordination column under a different name. The column-name check and current context/result marker scan miss it.
3. Perform epoch/outbox writes on a separate autocommit connection during successful `_finish()`. The success assertions do not prove atomicity, and the refusal test raises before `_finish()`.
4. Use a destructive migration batch that drops protected-state rows while correctly updating its cursor. The synthetic integer-copy test does not inspect those preservation obligations.
5. Corrupt recovered result contents while preserving the rows and event identities counted by P-1. The probe still reports no checked rows missing.

The author’s **28 passing tests and four caught hand mutants are reported evidence**, not independently reproduced observations. Their run logs and mutant definitions were not supplied in this package.

### What `p1_migrations.json` supports

The retained JSON reports:

- PostgreSQL 16.15, psycopg 3.3.8 and the matching migration digest;
- checksums, `fsync` and synchronous commit enabled, `wal_level=replica`, and an empty network-listen setting;
- initial migration to version 1 in 0.8 seconds and an empty rerun;
- five interrupted-migration rounds, all recovering at version 0 with zero UPMS schemas, followed by migration to version 1;
- five writer-crash rounds with **173, 200, 146, 234 and 197** newly acknowledged requests, **950 total**;
- zero missing checked request/result joins and zero missing acknowledged event identities;
- unique retained positions and a successful checksum scan reporting zero bad checksums.

The probe README correctly states that all five migration kills landed before migration commit. The checks support rollback/retry at the sampled boundaries; schema-count checks do not independently establish complete schema equivalence, and the probe does not record a failpoint proving which migration statement was active.

This is bounded support for the README’s P-1 migration and process-kill claims. It is not evidence of power-loss, node-loss, payload-object, secondary-replica, qualifying-KMS, quota or full recovery-log durability. Result-content preservation has the additional limit in F-I1-11.

## Decision

**NO-PASS for increment 1 as a conforming realization of D4 0.36 §3.2, §5, §6.1–§6.3 and §15 within its stated scope.**

The verdict rests on concrete source-level counterexamples, notably the durable plaintext argument digest, cache invalidation/lifetime bypasses, unusable runtime schema check, authorization-after-replay ordering, and incorrect terminalization of a pending barrier. Schema and later-contract findings provide additional independent grounds.

Repair and re-review should remain bounded to these affected owners and their discriminating evidence. This decision neither revokes accepted specifications nor supplies implementation acceptance, owner ratification or Gate 0/Gate 1a-core qualification.

## Disclosure of this review’s own work

**Material findings:** F-I1-01 through F-I1-11 above. No scientific-method or empirical scientific-result finding is asserted.

**Realized results:** I reviewed the supplied probe JSON and the code that generated its reported quantities. I did not produce or rerun those results. I examined counts, settings, migration digest, sampled crash outcomes, checksum output and verdict predicates. I did not examine raw acknowledgement files, recovered database contents, live host state, result decryptability after crashes, or earlier probe executions. Materiality was assessed against the requested conformance and P-1 claims.

**Variants:** I reviewed one supplied implementation and one retained probe result artifact. I also compared the baseline analytically with the five explicitly hypothetical broken variants listed above. No modified executable variant, experiment, parameter sweep or data-selection procedure was run. The author reports four hand mutants; their full selection history and any earlier attempts are unknown from this package. No claim of an exhaustive variant history is made.

Historical memory was consulted only for review discipline; current input hashes and authority were independently rebound.

