# UPMS Third-Review Repairs, Increment 4 and D4 0.38 Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. The requested model is GPT-6 Astra (`gpt-6-astra`, high reasoning); this session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex tool harness, read-only shell inspection, static source analysis and in-memory document comparison. No subagents.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1; software-design independent-review and software-implementation conformance skills.

This review is outside the stated Anthropic author family. The preceding OpenAI reviews introduce common-mode limitations. This is static falsification, not independent experimental replication.

## 1. Inputs, hashes and reading boundary

The request was read first and matched SHA-256:

`9b68549cf32f59675052bb440819a01492cf307d0108fcfab6b802c84d7c13c3`

All **59 package entries matched**, initially and at the final recheck. Repository HEAD was `98286aad13b1a5de19fb7480799ce5c406347f1d`. No files were written, created, renamed or deleted. No implementation tests, mutants, probes or application code were run.

In the tables below, `W/` means `workplans/active/`. Every package entry has verification status **MATCH**.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_37.md` | `3d0bfcc4b634511cebc29e738d6cda410afa6a51be2dd8f090bf688b800730a4` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38_Change_History.md` | `0142877556abf511f692f287dd7060571869baa341d664ea180255c2932ac848` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39.md` | `4d1b36d4912cccde36f574ce27b958441efe6b75864bd295b9e94e7c59e0acf0` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40_Change_History.md` | `a57829cb677c58e80bea78d06708f3a812c331e59a814459d8fc07646b5bc803` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_44.md` | `02176730d6c5807efdfe9063eb7901895d6314b14613ae9ff78d760cb8abb5cb` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_44_Change_History.md` | `9d1df65adafc6a244a14dfac6c7bf4101f1ac7d0aedabd01e28ae5e975231b7c` |
| `W/UPMS_Slice_1a_Core_Increment_2_Astra_Review.md` | `f34a3ddecd70c751b8822d7ee06149fa9ffc5757a1a785c1af05386cb75f94fd` |
| `W/UPMS_Slice_1a_Core_Increment_3_D4_0_37_Astra_Review.md` | `366f3c455afa7f116534c98f49c72402607fbb03a87bdc4be42a008b1cbb2e33` |

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `1e764d5c6352ae8d28c8a6c3d6e0cdd31694b0cffafaf4fcd4e5b11ab83f97a5` |
| `src/upms/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` |
| `src/upms/authz.py` | `b6f237cd114c50665432b3429a22f9336e2afe31f44cdedcee1c6ceb46ea71b6` |
| `src/upms/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` |
| `src/upms/bootstrap.py` | `451f943c0dbb9ea9df582d17f421c2de09da244d06b65ac406a08dccc2733976` |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` |
| `src/upms/capture.py` | `f5ce2f283ee9027798f4d67615c9866a4bf27a263a9735233efb2ae5b564977d` |
| `src/upms/committer.py` | `34189c4238c9d3ebd8c744101934381f6701b3d8945dbc8655d9aa8c8a7ba102` |
| `src/upms/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` |
| `src/upms/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` |
| `src/upms/db/migrations/0001_canonical.sql` | `2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5` |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` |
| `src/upms/lang.py` | `0125dd22666446d51cd8319d40cd1a7cb02e4e0f92f9339c2a665de29d85e706` |
| `src/upms/logged.py` | `5f938312dbed2934dd83fce998a1d942c36798d81839816909b6ceb82a07d17c` |
| `src/upms/objectstore.py` | `53fbfb74088981a3596e1d0cd2fbb657ce9cfc1dd66993a7ca778b5e4af5db58` |
| `src/upms/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` |
| `src/upms/recovery_log.py` | `834e04c157bc0ffa46f8440b74528196f7c523e5eb1370f8495c158bb3e5e111` |
| `src/upms/release.py` | `da965010fc848f9b139deb3e223fdc9b738a73ca4b69fc6fc78dc6eed3ef06d2` |
| `src/upms/sessions.py` | `0ee1c451e7d1a2094bf0705f2f5121301219de26a8376eea668bb583501b5855` |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` |

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `0c7d28db274b792e39df54c8dd6a1ff71a1c09ab59b2187eb8f7eddb211fb5ee` |
| `tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tests/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` |
| `tests/base.py` | `ea5baf05ce8921fff9e48709edacf5628d9ac7165ad6435486ade35f84767f64` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `tests/review_mutants.py` | `a64fc546359b8f5702b097cff3df5b88d70902503edb4ec2d14a12d37b44bcbb` |
| `tests/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` |
| `tests/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` |
| `tests/test_capture.py` | `987584de780228edaafd07dffa79646241c9b0ea997eacb35f34c417b53325ab` |
| `tests/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` |
| `tests/test_lang.py` | `73d0a3469e2266cfdde06660083a1d4679efbf991ec01fd62c7634e829c2154f` |
| `tests/test_logged.py` | `670ceaf4d5e97e0bd074cd6b50d249ed6db36122d74c1bc02f7933da4a8a9ffd` |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` |
| `tests/test_objectstore.py` | `06906f00d9f605d7d6cb140f639db018c57ca241125103e0ce01b02597e97900` |
| `tests/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` |
| `tests/test_recovery_log.py` | `fb41ac5f0ef25fcf09a663a7eb3bbadfad9f14392043e20cae22da2576327408` |
| `tests/test_release.py` | `085df40ade913a6df20b6901fea27abb27a2442666bc07cae289dce291b29b89` |
| `tests/test_sessions.py` | `738566b8a6b8507c6b533be5a89dce3b0d17b54c504a49b6869c88fe4732c635` |
| `tests/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` |
| `tests/review_mutants_result.md` | `00f52ee0df74868129ad1a7dfe42cbc6db56c9c9609456dd9b0b8e66382c1a75` |
| `probes/gate0/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |
| `probes/gate0/results/p1_migrations.json` | `b0008c9a1189dc13cab3e3d16f49f9cf73fcec4d9bb7b7e119bd8f19d07eb383` |
| `probes/gate0/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` |

Additional governing and comparison inputs:

| File | SHA-256 and verification |
| --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` — matches ratification |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` — matches ratification |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_43.md` | `406dba347eff29db68e9cc6abd7d2ed89d1e9f8781d95d55f76db71931c69d9c` — matches change history |

**Reading boundary.** I read the submitted implementation and test source, schema, READMEs, mutant definitions and retained result, probe source and retained JSON, authority records, and the preceding reviews’ substantive findings and dispositions. I examined D4 §§3–8, §§13–15 and §24, relevant core authorization/provenance/barrier contracts, relevant evidence cases and inventory rows, and the profile’s instance bindings. I compared all successor differences and mechanically replayed all replacements in the three submitted histories.

I did **not** freshly review every unchanged clause of the full architecture, D4 and evidence corpus; all D1/D2 texts and architecture annexes; host-check code; dependency implementations; historical raw execution logs; or any live deployment. Deferred retrieval, lifecycle, restore, replication, KMS and send-owner implementations were not treated as already implemented.

## 2. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.**

**SC-I3-01 is closed in candidate evidence 1.40.** RL-1(n) has a distinct identity; its stimulus is in the stimulus column, expected outcomes in Oracle, and opposite-disposition mutants in Mutant. Start-up and restore use independent copies of the same pre-resolution fixture. C-14.2-13 names RL-1(n).

**SC-I2-01 remains pending accepted-current replacement, not technical direction.** D-150 and D4 0.38 distinguish ordinary start-up from earlier-cut restore correctly. D4 0.36 remains governing until owner ratification. Retaining its interim containment behavior is therefore not an implementation defect in this package.

I did not classify the inclusion of an unsent committed release as a new specification contradiction: accepted D4 §24 reading **R-6 explicitly counts a crash between release-record commit and write as exposure**. That conservative accounting rule matters when interpreting §13.3 and the release tests.

## 3. Findings

All counterexamples below are **static trajectories**, not executed results.

### F-I4-01 — Blocking: another operation can still take a pending logged request’s identity

**Locations:** `src/upms/logged.py:117–130,209–220,223–250`; `src/upms/committer.py:377–383,424–458`; `src/upms/capture.py:208–211`.  
**Contract:** D4 §§6.2 and 14.2; F-I3-01 and F-I2-03.

The pending-identity repair exists only in `LoggedOperations.run()`. The request namespace is per principal, not per operation.

**Counterexample:**

1. Permission request R leaves an operation entry pending while the off-site copy is unavailable.
2. The same principal calls `capture_direct()` using R and otherwise valid capture arguments.
3. Capture consults canonical idempotency only. No row yet exists, so capture commits and stores its different digest under R.
4. When the log copy returns, resolution of the permission entry finds no row for its log position. `commit_bound()` then finds capture’s incompatible request digest and raises `idempotency_conflict`.
5. The original entry remains undecided.

The malformed-permission-retry test now discriminates its original path, but cannot detect this cross-operation path.

**Bounded repair:** Enforce one request-identity reservation across logged and nonlogged mutating operations through the existing request/committer ownership boundary. A nonlogged call must not claim a durable pending binding. Test permission-pending → capture-with-same-ID → autonomous permission resolution.

### F-I4-02 — Blocking: a local append durability failure leaves the recovery writer’s head inconsistent with its authenticated file

**Locations:** `src/upms/recovery_log.py:344–359`; `src/upms/logged.py:125,155–163,223–251`.  
**Contract:** D4 §14.2, particularly steps 2–3 and authenticated presence.

**Counterexample:**

1. `FileLogCopy.append()` writes a complete authenticated operation at position p, then its local `fsync()` raises.
2. `RecoveryLog.append()` never reaches the assignment at line 349. Its in-memory head remains p−1.
3. Retry the same request in the same process. `_pending_for()` reads the actual file and finds p.
4. `flush_pending()` iterates only through the stale in-memory head, so it does not replicate p.
5. `_resolve()` nevertheless commits the operation canonically.
6. `_decide()` tries to append the decision at p, because the writer still believes p is free. The local copy holds the operation there and raises `PositionConflict`.

The operation has crossed the canonical-commit boundary without its operation entry being durable off-site, and ordinary retry cannot finish it.

**Bounded repair:** Reconcile authenticated local presence and writer position after an uncertain append before either replication or canonical resolution proceeds. Re-establish durability before advancing. Add a local post-write synchronization failure through `LoggedOperations`, followed by same-process retry; the existing test exercises the file-copy helper directly.

### F-I4-03 — Blocking: a full-quota replay bypasses the repaired publication check

**Locations:** `src/upms/capture.py:213–216,233–245,332`.  
**Contract:** D4 §8.2 steps 5–6; F-I3-04.

**Counterexample:**

1. Capture text without a `source_message_id`, using exactly the remaining quota.
2. The event and success result commit; publication fails before creating the committed object.
3. Retry the same request and text.
4. `_ingested()` returns no match because no source message ID was supplied.
5. `_quota()` now counts the committed event and rejects adding its size again.
6. The exception branch returns `commit(refuse)` directly at line 245.
7. The committer replays the previously stored success. This return does **not** pass through `finish()`.

The caller receives success while the payload remains unpublished.

**Bounded repair:** Make every capture return of a stored committed result pass through the publication boundary, including validation/quota branches. Prefer resolving request replay before performing work for a new capture. Extend the publication-retry test with a quota-filling first commit and no ingestion identity.

### F-I4-04 — Blocking: publication durability is still bypassed at two directory boundaries

**Locations:** `src/upms/capture.py:160–177`; `src/upms/objectstore.py:123–135,187–256,258–271`.  
**Contract:** D4 §8.2’s durable-publication acknowledgement.

**Capture retry counterexample:**

1. Publication writes and synchronizes the temporary object and links it under the committed name.
2. Synchronizing the shard directory at `objectstore.py:230` fails.
3. A capture retry enters `ensure_published()`.
4. `store.get()` reads matching bytes and returns; `ensure_published()` returns at line 170.
5. Neither the shard synchronization nor `publish()`’s repaired matching-object path runs.

Readable bytes again substitute for established publication durability.

**New-shard counterexample:**

1. `_shard(create=True)` creates a shard directory.
2. Synchronizing its parent, `self._objects`, fails.
3. Retry finds the shard already present and returns its descriptor at line 126.
4. Publication synchronizes the object and shard, but never retries synchronization of the parent that acquired the shard name.

**Bounded repair:** Establish durability through the actual acknowledgement path, including all newly introduced directory entries. A successful verified read must not stand in for durable publication after an uncertain write. Add capture-level post-link failure/retry and new-shard parent-sync failure/retry discriminators.

The temporary-file publication repair does remove the original partial committed-name poisoning path.

### F-I4-05 — Blocking: session grants do not bind the session to its principal and tenant

**Locations:** `src/upms/authz.py:89–97,122–140,159–169`; `src/upms/release.py:126–148`.  
**Contract:** D4 §§4.3–4.4 and 7.1; remaining F-I3-12 boundary.

`session_grant()` checks only that a session ID exists. It never checks its `principal_id` or tenant.

**Counterexample:** Bootstrap tenants A and B and open B’s session S. Evaluate A’s record with `Caller(A_owner, S)`. `scope_rights()` supplies A’s rights, `session_grant()` finds S and returns A’s scope default grant, and `rights_on()` grants read.

`release.commit()` can then record A’s content as released to B’s session. The release’s session foreign key accepts S, and `releases_covered()` can subsequently associate that release with B’s group.

The creation-path repair prevents opening an A session with B’s owner, but does not prevent this later recombination of individually valid identities.

**Bounded repair:** Bind caller principal, session owner, session tenant and target tenant before applying a grant or committing a release. Add mismatched existing-session cases, not only unknown-session and session-creation cases.

### F-I4-06 — Blocking: release rights can escape the affected tenant’s barrier scan

**Locations:** `src/upms/release.py:59–68,88–104,126–150,182–219`; release and release-right tables in `src/upms/db/migrations/0001_canonical.sql`.  
**Contract:** D4 §§5.1, 6.1 and 13.2; core prohibition on cross-tenant transactions.

The release entry points do not bind scopes, rights or items to the committer’s tenant. Barrier scans and waits, however, filter by that tenant.

**Counterexample:**

1. With valid tenants A and B, call `hold(A_committer, scopes=[B_scope], …)`.
2. `_epochs()` finds B’s scope without a tenant predicate. The inserted right belongs to A but names B’s scope.
3. Commit B’s readable item using B’s owner as caller. The item’s home scope is in the held set, so the release commits under A.
4. Begin sending that right.
5. B commits a barrier on B’s scope and calls `wait_for_senders()`.
6. Both B’s fencing scan and wait exclude the A-tenant right. The barrier can acknowledge while that right remains `sending` over B’s affected content.

This is a failure of the implemented internal API boundary; no claim of an already deployed external exploit is made. A one-tenant profile does not enforce one-tenant database state, and the package itself constructs multiple tenants.

**Bounded repair:** Validate tenant agreement at release admission and every right lookup/transition, including session and item identities. Alternatively enforce a genuine single-tenant database boundary. Test the mixed-tenant right through the barrier and wait APIs.

### F-I4-07 — Blocking: language-run segmentation still has unconditional omissions

**Locations:** `src/upms/lang.py:155–160,199–211`; `src/upms/README.md:68`.  
**Contract:** D4 §8.3; F-I3-03.

**Counterexample:**

> Hello friend, bonjour monsieur

This is one Latin sentence containing fewer than six whitespace-separated words. `_language_runs()` returns the whole sentence immediately, without asking the multilingual detector for boundaries. `tag()` therefore has only one segment to classify, regardless of the detector’s answer.

The repair handles the previous long English/French example but retains an explicit short-text exemption that D4 does not provide. Other same-script language runs outside Latin also never enter `_language_runs()`.

I-12 additionally retains “A language change inside one sentence is not split” and appends the opposite statement as a fourth cell in a three-column table.

**Bounded repair:** Remove unconditional segmentation exclusions or obtain an owning-contract qualification that explicitly permits them. Add short multilingual and relevant non-Latin same-script cases. Replace I-12 with one coherent statement rather than appending contradictory text.

This review does not assert an experimentally observed detector misclassification.

### F-I4-08 — Blocking foreclosure: capture replay cannot return a surviving deleted-result receipt

**Locations:** `src/upms/capture.py:213–215`; `src/upms/committer.py:279–301,442–447`.  
**Contract:** D4 §6.2; previously repaired F-I1-09.

**Counterexample:** A capture’s stored result content is deleted, leaving its required surviving receipt. On an otherwise valid identical retry, `open_result()` correctly returns:

```json
{"outcome": "committed", "result_content_deleted": "<result-id>"}
```

`finish()` assumes every committed result contains `revision_id` and raises `KeyError`.

The deletion operation remains deferred, but the committer already supports this result representation. Capture’s new acknowledgement wrapper cannot consume it, foreclosing that required later lifecycle state.

**Bounded repair:** Distinguish a content-bearing capture success from its surviving receipt. Preserve the receipt without reconstructing deleted result content. Add a successful capture replay with deleted result content, alongside the existing committer-only refusal-receipt test.

### F-I4-09 — Blocking for the claimed mutation evidence: several “kills” do not discriminate the named repair

**Locations:** `tests/review_mutants.py:31–41,60–65,77–82,103–113`; `tests/review_mutants_result.md:9,12,22`.

All 16 anchors occur exactly once in the pinned source. That establishes applicability of the textual replacement, not validity of the mutant’s failure.

**Concrete counterexamples to the evidence interpretation:**

- **`i3_05_plaintext_ref`:** Appends a fourth colon-separated field. `parse_payload_ref()` unpacks exactly three fields. Capture fails with a parsing exception before the confidentiality assertion is reached. The recorded result is eleven errors and no assertion failures. A test suite without a plaintext-hash oracle could still kill this mutant.
- **`i3_12_any_tenant`:** Replaces `principal_id = … AND tenant_id = …` with `OR`. A normal bootstrapped tenant has multiple principals. The scalar subquery therefore returns multiple rows even for valid calls. The recorded five errors do not establish detection of mixed-tenant session admission.
- **`i3_02_write_in_place`:** Changes the temporary name to the final name while retaining temporary-file cleanup. That cleanup unlinks the committed name even on an otherwise successful path. This introduces a separate unconditional publication failure.
- **`i3_11_fallback_group`:** Does not restore the old `all-sessions-of:` fallback. It permits an unknown parent and creates an ordinary independent group. This is a useful negative test for refusal, but is inaccurately described as undoing the original repair exactly.

The runner classifies every nonzero suite exit as a kill and retains only the last output line. It cannot attribute failure to the intended behavioral assertion.

**Bounded repair:** Use executable mutants that preserve unrelated interfaces and fail at the named semantic oracle. Retain per-mutant failing test identities and relevant failure output, control counts, candidate hashes and environment binding. Distinguish intended behavioral detection from setup, parsing and SQL-shape failures.

This does not negate source-supported repairs such as the replacement of the plaintext digest; it limits the evidence claimed for them.

### F-I4-10 — Nonblocking: the evidence mapping and implementation account remain inconsistent

**Locations:** `tests/README.md:41`; `tests/test_logged.py:238–257`; `src/upms/README.md:68,135`; request’s reported test count.

**Counterexamples:**

- The mapping claims RL-1(n)’s start-up half is realized. Its oracle requires ordinary start-up to void the second stale entry. The submitted `StartupContainment` test instead requires containment under the intentionally retained D4 0.36 rule. Runtime reverse-order resolution is not that start-up case.
- The implementation README lists “release records with exposure” as not implemented while its increment table identifies them as increment 4.
- I-12 is contradictory and malformed as described in F-I4-07.
- The pinned test source contains **131 declared test methods**, whereas the request reports 130 passing tests. The retained mutant report does not preserve a control test count sufficient to reconcile this difference.

**Bounded repair:** Map interim containment to its actual governing rule, mark RL-1(n) unimplemented pending the successor transition, state increment 4’s exact remaining boundaries, correct I-12, and reconcile the reported test count with a hash-bound execution record. Do not alter the interim behavior merely to match the candidate oracle before ratification.

## 4. Disposition of the third-review findings

“Closed” means the original counterexample is removed within the inspected scope. It does not mean independent execution or whole-component qualification. Where the protected outcome still fails through a closely related path, the overall finding remains open.

| Prior finding | Disposition | Repair and discriminator assessment |
| --- | --- | --- |
| **SC-I3-01** | **Closed** | RL-1(n), its columns, independent fixtures and C-14.2-13 are repaired. Exact history replay succeeds. |
| **F-I3-01** | **Open overall** | Pending malformed permission retries now conflict before validation can store a refusal. The named test and `i3_01_validate_first` target that path. Cross-operation identity takeover survives: F-I4-01. |
| **F-I3-02** | **Open overall** | Temporary publication removes partial final-name poisoning; matching `publish()` retries synchronize the object and shard. The synchronization-removal mutant is targeted. Parent-directory and capture-consumer bypasses remain: F-I4-04. The write-in-place mutant has incidental breakage. |
| **F-I3-03** | **Open** | The long within-sentence example has a targeted test and mutant. Short runs and non-Latin same-script runs still bypass segmentation; I-12 remains contradictory: F-I4-07. |
| **F-I3-04** | **Open** | Normal replay and ingestion-duplicate paths invoke `finish()`; named tests and `i3_04_no_publication_check` discriminate those paths. The quota-refusal branch bypasses it, and successful reads bypass uncertain publication durability: F-I4-03–04. |
| **F-I3-05** | **Closed for the original defect** | `payload_ref` now carries ciphertext digest and run identity; ingestion equality is keyed and tenant-bound. The successful capture test reads through `ObjectStore.get()`. The submitted mutant does not establish confidentiality discrimination: F-I4-09. Purge/rotation remains deferred. |
| **F-I3-06** | **Closed** | Capture checks current `write`; permission revision checks current `manage`. The two owner-only mutants and the named revoked-right tests target those checks. `require_scope()` preserves write-without-read. |
| **F-I3-07** | **Closed** | Referents use `rights_on()` at commit. Tagged and tombstoned fixtures discriminate the existence-only mutant. |
| **F-I3-08** | **Closed for its reported cases** | Unknown permission state denies before entitlement, and `other` excludes services. Both named tests and mutants target these distinctions. Session identity binding is a separate remaining failure. |
| **F-I3-09** | **Closed** | An absent target scope uses a valid tenant-local result scope. The test checks the durable refusal and changed-argument conflict. Reverting to the absent target fails that storage path; a runtime error is the original defect here. |
| **F-I3-10** | **Closed for ingestion identity** | Existing ingestion identity is checked before quota, with equal and conflicting bytes tested at full quota. `i3_10_quota_first` directly reverses the ordering. Request-ID replay without an ingestion identity has F-I4-03. |
| **F-I3-11** | **Closed** | Unknown parents are refused rather than assigned an ineffective fallback group. The named test distinguishes refusal from acceptance. The mutant tests that distinction but does not reproduce the old fallback literally. |
| **F-I3-12** | **Open overall** | Session creation now binds owner, transmitter and lookup predicates to the committer’s tenant. The original creation counterexample is removed. Applying session grants still accepts mismatched existing sessions: F-I4-05. The recorded tenant mutant is not discriminating. |
| **F-I3-13** | **Closed for invocation ordering** | `record_attempt` commits before `spans_for()` receives input. The crash-at-processor test and order-reversal mutant discriminate that ordering. This does not qualify the complete F1-man provenance/class/tag contract or all abandoned-attempt lifecycle states. |
| **F-I3-14** | **Closed for the original omissions** | T10(c)/(d)/(f) now name their partial realizations, and I-14 is defined. New mapping/account inconsistencies are F-I4-10. No executable mutant is applicable to this documentary repair. |

The earlier foundational repairs remain supported in their previously bounded areas, including keyed request comparison, BCP 47 enforcement on writes, mandatory replay authorization, preallocated result identities, terminal-outcome classification and separate result records. F-I4-02 identifies an additional integration failure beyond the repaired file-copy helper; F-I4-08 identifies a consumer regression beyond the repaired result decoder.

## 5. Decisions

| Subject | Decision |
| --- | --- |
| **Increments 1–3 as repaired, within their stated scope** | **NO-PASS.** F-I4-01–05 and F-I4-07–08 provide concrete request-identity, recovery, publication, authorization and contract-consumption counterexamples. |
| **Increment 4, within its stated scope** | **NO-PASS.** F-I4-06 allows a barrier to acknowledge while a mixed-tenant right remains sending over the affected scope. F-I4-05 also permits content to be attributed to a session belonging to another principal/tenant. |
| **D4 0.38 with evidence 1.40 as the successor pair of 0.36 and 1.38** | **PASS for the bounded specification revision.** I checked the complete predecessor/successor differences, D-150’s atomic-row argument, ordinary start-up versus earlier-cut restore, preservation of RL-1(m), unique RL-1(n), oracle/mutant placement, independent fixtures, inventory mapping and exact histories. This is technical review of the proposed pair, not ratification or executable qualification. |
| **Profile 0.44** | Changes no operational binding beyond its companion references. Its title, chronology and change-history endpoint also change. Proposal status, deployment bindings and open qualification obligations remain. |

The implementation verdicts do not depend merely on unexecuted tests or deferred components.

### Change histories

Every replacement matched exactly once and replayed to the supplied successor bytes.

| History | Replacements | Result |
| --- | ---: | --- |
| D4 0.37 → 0.38 | 3 | Exact match |
| Evidence 1.39 → 1.40 | 8 | Exact match |
| Profile 0.43 → 0.44 | 3 | Exact match |

Comparison against accepted D4 0.36 and evidence 1.38 confirmed that the substantive successor change remains the D-150 start-up/restore distinction and its repaired evidence case. D4 0.38 adds no rule beyond 0.37.

## 6. Admissibility of readings I-1 to I-14

| Reading | Judgment | Boundary |
| --- | --- | --- |
| **I-1** | **Admissible** | Grouped sealing and the stated enclosing-record deletion units preserve protected-field semantics. |
| **I-2** | **Admissible** | Keyed lookup representation is compatible with protected identifiers; rotation remains owed. |
| **I-3** | **Admissible within its stated scope** | Separates terminal operation results from pending completion and delivery failures. It does not excuse bypassing publication or losing surviving receipts. |
| **I-4** | **Admissible** | A separate result table and deletion unit are permitted physical choices. |
| **I-5** | **Admissible** | The generation fence and the acquisition delay caused by a stalled row-lock holder are described accurately. |
| **I-6** | **Admissible** | The scope wrapping-key reference is a delegated representation detail. |
| **I-7** | **Admissible** | Principal/session support tables and append-only group history realize required state; this does not validate all identity checks. |
| **I-8** | **Admissible** | The timestamp is explicitly a fence-time observation; commit positions provide ordering. |
| **I-9** | **Admissible** | Channel/archive spellings preserve the specified meanings. |
| **I-10** | **Admissible for the stated bounded value domain** | Sorted canonical JSON without floats is a serialization choice, not permission to discard logical arguments. |
| **I-11** | **Admissible for development only** | The local key store remains explicitly nonqualifying. |
| **I-12** | **Not admissible as written** | Contradictory table text and unconditional segmentation omissions remain: F-I4-07. Detector calibration and determinism-frequency claims are not established by this review. |
| **I-13** | **Admissible as a cryptographic representation** | Domain-separated keyed request identity and comparison under a derived key preserve the intended confidentiality boundary. Provisioning, recovery and rotation remain unqualified; request ownership still has F-I4-01. |
| **I-14** | **Admissible within direct capture’s implemented identity domain** | Resolve ingestion identity before charging storage; equal bytes reuse the event, conflicting bytes refuse. Current direct capture implements the null `source_revision` case. Other revisions and deletion lifetime remain later obligations. |

## 7. Evidence assessment

The source contains **131 declared test methods**, including six release tests. This is a static count, not a reproduced run.

### What the mapped tests establish by inspection

| Mapping | Discrimination present | Material limits |
| --- | --- | --- |
| T10(a)/(b) | Stored-result replay, one event for an identical capture, changed arguments after a canonical row exists | Pending cross-operation identity is absent; capture replay’s publication and deleted-receipt consumers remain defective |
| T10(c) | Same ingestion identity with equal/conflicting bytes, including full quota | Direct capture only; not the request-ID-only quota trajectory |
| T10(d)/(f) | Same-database effect deduplication, failed-position blocking, retry and explicit coverage-effect progression | Synthetic effect table, no actual postings/search-delta integration or worker-role qualification |
| T10(e) | Lease exclusion and sequential takeover fencing | Two committers in one process; no stalled-transaction takeover or complete process qualification |
| S-1/S-5 | Role grants, protected-column structure, selected plaintext-marker/hash absence and sealed round trips | Not all process/storage surfaces; plaintext-reference mutant fails incidentally |
| S-4 | Absent/unreadable error equality, default rights, unknown permission state, service exclusion, tags/tombstones | Existing-session owner/tenant mismatch is absent |
| C-1 | Inline size, UTF-8, credential-pattern and quota refusals | No file-input qualification; the cited limits test does not alone establish every storage/cleanup clause |
| RL-1(d)–(j) | Selected copy outages, canonical/decision interruption, reconciliation, short writes and helper-level sync retry | Local append failure through the assembled writer/resolver is absent; no network-copy deadline or full restore |
| RL-1(n) | Runtime ordering and interim start-up containment tests exist | Candidate ordinary-start-up oracle is not realized; mapping is wrong |
| T02/T63 parts | Sequential record/right transitions, unsent fencing, sender/uncertain waiting, deadline failure and group/position lookup | No real send owner, byte-stream oracle, process-exit observation, mixed-tenant barrier case, complete lifecycle or hub/span release integration |
| S-7 part | Key-cache TTL, explicit invalidation, overlapping unwrap and transaction-copy expiry | No complete barrier-to-worker/release cache integration |

For the single-tenant sequential path, release records and `held → committed` occur in one fenced transaction; `begin_send()` requires the committed/sending path; fencing and begin-send use the same tenant committer serialization; `uncertain` remains blocking. These are useful properties, but F-I4-06 defeats the assumed tenant boundary.

For exposure, the inspected query uses release commit positions and the latest group membership effective at each release position. Inclusion of a committed release without a completed send is consistent with accepted R-6’s conservative accounting; it is not proof of receipt or reading. Session misbinding, however, can put the release into the wrong group.

### Recorded mutants

The retained record reports a passing control and **16 killed mutants**. I inspected all definitions and confirmed unique anchors, but did not execute any. The repair-disposition table identifies which are targeted; F-I4-09 explains why the aggregate cannot be read as sixteen independently demonstrated semantic detections.

The one listed equivalent F-I2-06 copy-versus-rebuild mutant is plausibly equivalent after exact-key validation. Its listing does not supply the missing execution records for the earlier blanket hand-mutant campaign.

### Retained P-1

The JSON reports PostgreSQL 16.15, psycopg 3.3.8, five interrupted migrations recovering at version 0 without UPMS schemas, and five crash rounds totaling **525 distinct acknowledged requests**. It reports no missing acknowledged rows/events, result-identity differences, position differences or decrypted-result mismatches; acknowledgement positions increase; checksum checking succeeds.

The probe source compares recovered results against its acknowledgement ledger. Those are bounded historical results.

Its recorded migration digest is:

`6deeedd7eda272a05e0c9d19f899587668a6297ee84f9f12d0f904a4bd9a54b7`

The current migration digest is:

`2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5`

Thus P-1 does **not** establish migration/crash qualification of the current schema. The request correctly discloses this mismatch. No rerun was performed.

The retained result also does not establish payload publication, power/node/site loss, replication, qualifying KMS recovery, complete restore, or migration interruption after commit. Raw acknowledgement ledgers and full execution logs were not examined.

## 8. Disclosure of this review’s own work

**Material findings:** F-I4-01 through F-I4-10 above. No new SERIOUS CHALLENGE or empirical scientific-method result is asserted.

**Realized results:** I reviewed the committed mutant outcome summary and retained P-1 JSON alongside their producing source. I produced hash comparisons, static source/anchor counts and exact in-memory history-replay results. I did not run implementation tests, mutants, PostgreSQL, language detection, fault injection, probes or deployment qualification. Materiality was assessed against the bound confidentiality, authorization, durability, request identity, provenance and evidence-discrimination contracts.

**Variants:** I inspected one pinned implementation package and sixteen submitted executable mutant definitions, plus one stated equivalent mutant. I compared three immediate document predecessor/successor pairs and the D4/evidence successors against their accepted baselines. I executed **zero implementation variants** and selected no empirical survivor. The author’s full earlier tuning, mutant-selection history and held-out reuse are unknown; the retained summary is not a complete experimental lineage.

Memory informed review discipline only. Current package identities and governing authority were verified from repository files. No acceptance, Gate 0 pass, Gate 1a-core qualification, deployment authorization or owner ratification is conveyed.

