# UPMS Fourth-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`, high reasoning). The session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex tool harness; read-only filesystem inspection and in-memory static analysis. No subagents.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1, software-implementation skill.

This review is outside the stated Anthropic author family. Previous OpenAI reviews and their framing introduce common-mode limitations. No tests, mutants, probes, application code or database operations were executed. No files were written, created, renamed or deleted.

## 1. Inputs, hashes and reading boundary

The request was read first. Its SHA-256 matched:

`91622a510ea5909a9181f221cc1a329620bfdd1a7c8f920c478bfa22250f62af`

All **52 package entries matched**, both initially and at the final recheck. Repository HEAD was `972d31388b8228b9fead8fa0c8a00bf5d2563526`. Unrelated untracked files were left untouched.

In the following tables, `W/` means `workplans/active/`. Every listed package hash has status **MATCH**.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |
| `W/UPMS_Slice_1a_Core_Increment_4_D4_0_38_Astra_Review.md` | `5cffb6bbfcef1997a8852d2c14964a05b9f94064fe001eba8691d52e40a6014d` |
| `src/upms/README.md` | `c4f6277d5d96bb35c0f9dc3508fe87f5474e98effa0f700145dd9161f96226da` |
| `src/upms/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` |
| `src/upms/authz.py` | `ed76a71bebf3639c47046b4b1529e727f7da122624edfa4a853c5024a4f060e0` |
| `src/upms/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` |
| `src/upms/bootstrap.py` | `451f943c0dbb9ea9df582d17f421c2de09da244d06b65ac406a08dccc2733976` |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` |
| `src/upms/capture.py` | `adc7dfc676793c1a279edbb319b9f1432b298bc49ab27d16a9bf188c7ee580e0` |
| `src/upms/committer.py` | `c47ba8de091e3b326edf2b02ae941f3c2034833186bc01f0958eddc0875ff325` |
| `src/upms/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` |
| `src/upms/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` |
| `src/upms/db/migrations/0001_canonical.sql` | `2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5` |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` |
| `src/upms/lang.py` | `1512e8db9dfd62e94a33682ab2d4cb718d368662764004939c79391369d60b90` |
| `src/upms/logged.py` | `dc3be8831f04e1dc44c5217f6c3dd3e51740afd36c618dec7746ceee87fbee60` |
| `src/upms/objectstore.py` | `091c4d9bbe4cad42ea1722480822f3849315b5fb7f07f7f5d2aa90fdcf77791d` |
| `src/upms/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` |
| `src/upms/recovery_log.py` | `255cc748d5b5ed3a6a92dfcfc3e9adad870d80045d09c0c79c84d2c81a0ecdc9` |
| `src/upms/release.py` | `4d0d137683c60244056cac76f6d10609d5bb3a721cb712cfc4d8a9d7093f6d66` |
| `src/upms/sessions.py` | `0ee1c451e7d1a2094bf0705f2f5121301219de26a8376eea668bb583501b5855` |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` |

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` |
| `tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tests/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` |
| `tests/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `tests/review_mutants.py` | `5c2c13c1e660859d540c0ccad58a3868b861b32560da89b44e16562cd13a3f94` |
| `tests/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` |
| `tests/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` |
| `tests/test_capture.py` | `dde5611ad9db47df0814cd299a087fcb39b67677e0a19d37436c9bbe803e40cb` |
| `tests/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` |
| `tests/test_lang.py` | `5eed4f246a5d2763a09f5644eec47832973b380cbc7a8798493170021d502a39` |
| `tests/test_logged.py` | `25ad133eee452d441e2024eea1dfc916f61e020191504292d4c51ccd1638d787` |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` |
| `tests/test_objectstore.py` | `06906f00d9f605d7d6cb140f639db018c57ca241125103e0ce01b02597e97900` |
| `tests/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` |
| `tests/test_recovery_log.py` | `fb41ac5f0ef25fcf09a663a7eb3bbadfad9f14392043e20cae22da2576327408` |
| `tests/test_release.py` | `77efe81cf1ce7c949e2f6c3ff15e244dbf1768c658536810fa90c6b2df2cbc39` |
| `tests/test_sessions.py` | `738566b8a6b8507c6b533be5a89dce3b0d17b54c504a49b6869c88fe4732c635` |
| `tests/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` |
| `tests/review_mutants_result.md` | `d02780b4e3117e3f55bd4af11f03ad89fa282ad21d4f5bca9316c7d051c08d11` |
| `probes/gate0/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |
| `probes/gate0/results/p1_migrations.json` | `511d56ea8e6af8d7f2c82e753b38d71d3f06b671d8cc91f085be3e0226f646cf` |
| `probes/gate0/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` |

Additional governing inputs:

| File | SHA-256 and status |
| --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` — matches ratification |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` — matches ratification |

**Read:** all submitted implementation and test source, schema, package configuration, READMEs, mutant definitions and retained report, P-1 source and JSON, authority records, and the fourth review. I inspected the relevant D4 authorization, commit, capture, processing, release, recovery and encryption contracts; corresponding evidence cases; and core ancestry, source-class, processor and permission semantics. I compared the accepted and candidate D4/evidence texts for context.

**Not read exhaustively:** the full unchanged D4/evidence corpus, architecture manual and annexes, D1/D2 texts, earlier reviews beyond the supplied fourth-review account, dependencies, environment lock contents, host-check implementation, historical raw run logs or acknowledgement ledgers. Candidate D4 0.38 and evidence 1.40 were not reopened for acceptance review. Deferred components remain outside this verdict.

## 2. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.** The findings below are implementation failures against sufficiently clear contracts.

SC-I2-01 remains subject to D-150’s accepted direction and pending successor ratification. Keeping D4 0.36’s interim start-up containment is appropriate for this package.

Permission narrowing was not treated as requiring deletion-style sender fencing: accepted core §7.3 explicitly gives it a different effective-time rule. Likewise, an unsent committed release can count conservatively as exposure under accepted D4 reading R-6.

## 3. Findings

All counterexamples are **static trajectories**, not executed failures. New findings use identifiers F-I5-01 onward.

### F-I5-01 — Blocking: pending request ownership is still bypassable

**Locations:** `src/upms/committer.py:439–447,468–479`; `src/upms/logged.py:121–152`; `src/upms/capture.py:202–211,242–247`.  
**Contract:** D4 §§6.2 and 14.2.

The reservation check occurs after authorization. A terminal authorization refusal skips it and stores a new result.

**Counterexample:**

1. Owner P submits permission request R. Its operation entry is pending because the off-site copy is unavailable; no canonical idempotency row exists.
2. P calls `capture_direct` using R, naming an absent scope.
3. Capture obtains its fallback result scope and enters the refusal path.
4. Its authorization callback raises `not_found_or_unauthorized`.
5. `_commit()` raises `_Refused` before reaching `pending_request`, then stores capture’s different digest under R.
6. Permission resolution subsequently reaches `commit_bound()` and conflicts with that row. The original pending entry cannot complete.

This needs neither a forged principal nor a concurrent execution.

There is also an admission race: pause a logged request after its read transaction but before `log.append()`. A nonlogged call with the same reference can observe no pending entry and commit. The logged call then appends its incompatible entry and cannot resolve it. The two Python locks do not serialize this reservation boundary.

**Bounded repair:** Protect pending ownership on every result-writing path, including terminal authorization refusals. Serialize logged reservation/admission with nonlogged identity claims through the existing committer/request owner, without holding a canonical transaction across off-site I/O. Add both trajectories. Preserve authorization-before-result-disclosure.

The named test uses `authorize=lambda t: None`; its mutant discriminates that successful-authorization path only.

### F-I5-02 — Blocking: reconstruction promotes readable log entries to durable acknowledgements

**Locations:** `src/upms/recovery_log.py:279–313,325–335,375–383`; `src/upms/logged.py:190–208,305–310`.  
**Contract:** D4 §14.2: a decision must be durable in both copies before acknowledgement.

**Counterexample:**

1. A permission operation commits canonically.
2. Its decision is durable locally.
3. The off-site `FileLogCopy.append()` writes the complete decision, but its `fsync()` fails. The operation is not acknowledged.
4. Restart the writer process while the filesystem remains running. Both copies’ `frames()` return the same complete authenticated decision.
5. `reconcile()` sees equal prefixes and performs no append or synchronization.
6. The reconstructed `RecoveryLog` initializes `_offsite_head` from the readable prefix length.
7. Start-up finds the entry resolved. On retry, `_stored()` sees its local decision and `flush_pending()` has no positions to send.
8. The caller receives the stored success without any successful off-site durability operation after the failure.

An off-site crash can therefore lose a decision that the restarted writer has acknowledged. The symmetric local-copy uncertainty is also not repaired merely by reconstructing `_head` from readable bytes.

Authenticated presence establishes which entry exists; it does not establish that its failed synchronization has subsequently succeeded.

**Bounded repair:** During reconstruction/reconciliation, re-establish durability of the authenticated prefixes before initializing acknowledged heads or serving results. The copy interface needs a durable-prefix acknowledgement or equivalent idempotent append/synchronization operation. Test reconstruction after complete-write synchronization failures on both copies, including decision entries.

The same-process head repair is sound for its original trajectory. It does not cover this restart path.

### F-I5-03 — Blocking: first-use publication omits durability of the store’s own directory entries

**Locations:** `src/upms/objectstore.py:113–120,153–168,267–279`.  
**Contract:** D4 §8.2 steps 4–6.

The repair synchronizes the object, shard and `objects` directory, but initialization creates `staging` and `objects` without synchronizing their parent.

**Counterexample:**

1. Begin with a durable, empty store root.
2. Construct `ObjectStore(root)`. It creates `root/staging` and `root/objects`.
3. Complete and acknowledge the first capture.
4. All existing publication synchronization calls succeed.
5. A filesystem crash occurs before the root’s new directory entries persist.

No code synchronized `root`. Persistence of the object and its descendants does not establish persistence of the `objects` name in that parent. If the constructor created the root too, its parent introduces the same additional obligation.

**Bounded repair:** Establish durability of every directory entry created during store initialization, including existing entries whose creation may previously have failed synchronization. Alternatively require and verify a durably provisioned hierarchy before accepting captures. Add first-use and interrupted-initialization discriminators.

The current capture test checks the object, shard and `objects` inode, but not the root or any newly created ancestor.

### F-I5-04 — Blocking: distinct unlisted scripts collapse into one unsplit span

**Locations:** `src/upms/lang.py:70–88,91–103,245–257`; `src/upms/README.md`, I-12.  
**Contract:** D4 §8.3.

**Concrete input:** `ক அ` — a Bengali letter, a space and a Tamil letter.

Both letters are category `Lo`. Their Unicode names begin `BENGALI` and `TAMIL`; neither appears in `_NAMED_SCRIPTS`, so both become `Zzzz`. `script_runs()` merges them, and `_segments()` explicitly excludes `Zzzz` from language-run processing. `tag()` receives one segment and emits one script-labelled span regardless of the detector’s answer.

Thus “every alphabetic script” is false, and a script boundary is lost before language detection can help. This is an unconditional implementation exclusion, not a claim about experimentally measured detector accuracy.

**Bounded repair:** Preserve actual script distinctions using a complete, version-bound script classification mechanism, with appropriate treatment of common/inherited characters. Do not coalesce different scripts into an undifferentiated class that bypasses segmentation. Add cases outside the current script table. Any intended restriction of the accepted input domain requires an owning-contract revision.

The short English/French example is now addressed, but F-I4-07 and I-12 remain open overall.

### F-I5-05 — Blocking: exposure ancestry still accepts a foreign-tenant session

**Locations:** `src/upms/release.py:231–251`; `src/upms/sessions.py:105–110`; `src/upms/db/migrations/0001_canonical.sql:414–425`.  
**Contract:** D4 §5.2’s prohibition on foreign-tenant ancestry and §13.3.

**Counterexample:**

1. Tenants A and B have valid sessions and records. B’s session has a release.
2. In an A transaction, call `exposure_edge(txn_A, child_A, session_B)` at a position numerically beyond B’s session membership and release positions.
3. `group_of()` finds B’s group without a tenant check.
4. `exposure_edge()` inserts an A ancestry edge naming B’s group.
5. `releases_covered()` expands that edge to B’s release, comparing positions from different tenant sequences.

The SQL constraints permit the edge. No future session-capture implementation is needed to exercise this already implemented helper; the supplied exposure test invokes the same helper directly.

**Bounded repair:** Bind the session and child revision to the transaction’s tenant before constructing exposure ancestry. Bind expansion to that tenant’s group and position domain. Add a mixed-tenant exposure test alongside the existing release-right tests.

The repaired right admission and transition predicates do remove the original mixed-tenant sender/barrier counterexample.

### F-I5-06 — Blocking: capture sends content to a processor without checking eligibility

**Locations:** `src/upms/bootstrap.py:62–66`; `src/upms/capture.py:235–271`.  
**Contract:** D4 §3.2’s processor boundary; core §7.4.

**Counterexample:** Bootstrap a tenant using the supplied implementation. Its scope configuration has `eligible_processors=[]`. Perform an otherwise valid direct capture. Capture commits an attempt and passes the plaintext to `spans_for()`/lingua without reading or checking the eligible-processor list.

An empty binding does not authorize the processor. The code also has no check that would respond to a later configuration excluding it.

**Bounded repair:** Check the effective scope binding for the exact language processor before it receives content, and bind that configuration in the attempt’s manifest. Provision any required development processor explicitly; do not interpret an empty list as implicit permission. Add an exclusion test whose oracle proves the processor received no input.

This concerns the already implemented language-processing path, not deferred embedding or remote services.

### F-I5-07 — Blocking: language-processing output omits the required M source class

**Locations:** `src/upms/capture.py:249–268,321–329`.  
**Contract:** D4 §9.2’s UPMS-processing rule; accepted evidence 1.38, F1-man.

**Counterexample:** Capture text whose input modes are entirely A. `classes` becomes `["A"]`; the completed `language_tags` processing record also receives `source_classes=["A"]`. For default input, it receives only R. Neither includes M.

D4 explicitly includes language identification in the processing rule requiring outputs to carry M plus their inputs’ classes. The original event’s observed input classes should remain intact; the processing output’s classification is the defective part.

**Bounded repair:** Give the processing output the required union including M, while preserving the captured source classes. Assert the output record’s classes independently of the event’s classes. Complete the corresponding manifest/tag assertions where applicable.

The manifest-ordering test proves invocation ordering only. It cannot establish this separate provenance obligation.

## 4. Disposition of F-I4-01 through F-I4-10

“Closed” below means the original bounded counterexample is removed by inspected source. It does not mean independent execution or component qualification.

| Finding | Disposition | Assessment |
| --- | --- | --- |
| **F-I4-01** | **Open** | Successful-authorization calls now check pending ownership. Terminal authorization refusals and concurrent admission still bypass it: F-I5-01. |
| **F-I4-02** | **Open overall** | `_reload()` repairs the original same-process stale-head trajectory. Restart still substitutes readable presence for durability: F-I5-02. |
| **F-I4-03** | **Closed** | The quota/validation refusal return now passes through `finish()`. The quota-filling retry test and reversal mutant target the original defect. |
| **F-I4-04** | **Open overall** | Object/shard synchronization and the existing-shard parent retry are repaired. Initialization leaves additional directory entries unsynchronized: F-I5-03. |
| **F-I4-05** | **Closed for grants and release commit** | Session grants bind principal and scope tenant; release commit separately binds session, principal and transaction tenant. The named test checks both entry points. Exposure construction has the separate F-I5-05 defect. |
| **F-I4-06** | **Closed for release rights** | Scope admission, right lookup/transitions and item selection now enforce the relevant tenant predicates. The original barrier-escape trajectory is removed. |
| **F-I4-07** | **Open** | Short clause processing and named non-Latin scripts improve; unlisted scripts still bypass segmentation. I-12 remains inadmissible as written. |
| **F-I4-08** | **Closed** | `finish()` passes through a surviving deleted-result receipt. The named test and mutant target the former `KeyError`. |
| **F-I4-09** | **Closed for the submitted bounded mutant claims** | Definitions, intended-test attribution, source digest and control count are repaired. Historical execution is still author-reported; full failure traces are absent. |
| **F-I4-10** | **Closed** | RL-1(n) is explicitly unrealized; interim containment is correctly mapped; release omissions are stated; I-12 is one coherent table entry; 138 declared tests agree with the retained control count. Its substantive language defect is assessed separately. |

## 5. Mutant and test evidence

### Mutants

Static verification established:

- The report’s source-tree digest matches: `5f7018ea29a008548307782675e7449e703707f3bed8aef7d9e93965a41d365b`.
- All **23 definitions** have uniquely occurring anchors.
- All **23 edit digests** match the report.
- Every reported kill lists at least one named intended test.
- The source contains **138 declared test methods**, matching the reported control count.

The definitions were parsed as data; no replacements were applied and no mutant was executed.

| Mutant | Static discrimination assessment |
| --- | --- |
| `i3_02_existing_not_synced` | Removes synchronization from matching-object retries; intended test checks synchronization calls. |
| `i3_02_write_in_place` | Writes directly to the committed name; intended interrupted-write test detects the poisoned name. The former unconditional cleanup deletion is removed. |
| `i3_03_no_runs_in_sentence` | Disables sentence-internal segmentation; intended boundary/evaluation tests target that behavior. |
| `i3_04_no_publication_check` | Skips publication verification on replay; intended replay test targets the omission. |
| `i3_05_unkeyed_content_digest` | Stores a plaintext digest in the existing binary field without breaking `payload_ref` parsing; intended dump assertion directly detects it. |
| `i3_06_owner_only_capture` | Removes current write-right checking; intended revoked-write test discriminates it. |
| `i3_06_owner_only_permissions` | Removes current manage-right checking; intended revoked-manage test discriminates it. |
| `i3_07_existence_only` | Replaces readability with existence; tagged/tombstoned referents discriminate it. |
| `i3_08_unknown_state_allows` | Allows own-record entitlement after unknown permission state; intended test rejects that. |
| `i3_08_services_are_other` | Includes service principals in `other`; intended test rejects that. |
| `i3_09_target_scope_only` | Restores use of an absent result scope; intended refusal-storage test exercises the failure. |
| `i3_10_quota_first` | Reorders quota ahead of ingestion identity; intended full-quota duplicate test discriminates it. |
| `i3_11_old_fallback_group` | Restores the old conservative fallback for an unknown fork parent; intended test requires refusal. |
| `i3_12_owner_any_tenant` | Removes only the owner’s tenant predicate while preserving scalar-query shape; intended mixed-tenant test targets it. |
| `i3_13_tag_before_manifest` | Invokes tagging before the manifest commit; intended processor-interruption test discriminates ordering. |
| `i4_01_no_reservation` | Removes the new reservation guard; intended test covers authorized nonlogged calls, not F-I5-01’s other paths. |
| `i4_02_no_reload` | Removes both head reload sites; intended same-process retry detects the stale head. It does not establish restart durability. |
| `i4_03_refusal_skips_publication` | Restores the exact quota/refusal bypass. |
| `i4_04_readable_is_enough` | Restores verified-read substitution for durability; intended test checks object and directory synchronization. |
| `i4_05_any_principals_session` | Removes grant principal/tenant binding; the intended rights assertion detects it even though release commit has another guard. |
| `i4_06_epochs_any_tenant` | Removes scope-epoch tenant filtering; intended hold-admission test detects it. |
| `i4_07_no_clause_rule` | Removes clause-based splitting; intended evaluation set detects that rule’s contribution, not complete script coverage. |
| `i4_08_receipt_unhandled` | Restores unconditional revision lookup; intended deleted-result replay detects the original exception. |

These are targeted negative implementations; they need not reproduce every historical defective byte exactly.

**Equivalence claims:**

- **`i2_06_copy_entry`: supported within the stated validated representation.** Exact-key validation makes copying and rebuilding the entry equivalent in value.
- **`i3_01_validate_first`: supported for the stated malformed-pending-retry path.** `_refuse_unlogged()` supplies a no-op authorization callback, so the committer reaches the reservation guard and refuses the claim. This does not establish that reservation enforcement is complete elsewhere; F-I5-01 demonstrates otherwise.

The runner distinguishes intended-test failures from failures elsewhere, but it records test names rather than tracebacks or failed assertions. Thus the report supports **23 reported intended-test failures**, strengthened by source inspection, rather than independently reproduced semantic kills. The report also does not bind the historical test tree with its own digest.

### Mapping to evidence cases

| Mapping | Supported by inspected tests | Limits |
| --- | --- | --- |
| T10(a)/(b) | Stored-result replay, one captured event, changed-argument conflict | Pending identity remains defective; replay can create additional processing attempts before reaching idempotency. |
| T10(c) | Equal/conflicting ingestion bytes, including full quota | Direct capture and null source revision only. |
| T10(d)/(f) | Same-database deduplication, failed-position blocking and explicit coverage-effect progression | Synthetic effect table; no postings/search integration or worker-role qualification. |
| T10(e) | Lease exclusion and sequential generation fencing | Two committers in one process; not complete process/concurrency qualification. |
| S-1/S-5 | Role grants, protected-column structure, selected plaintext/hash absence and sealed round trips | Not all process, storage or disclosure boundaries. |
| S-4 | Absent/unreadable refusal equality and selected authorization cases | Deferred correction/barrier evaluation; foreign-session exposure remains unchecked. |
| C-1 | Inline size, UTF-8, selected credential patterns and quota | No file-input qualification; the mapped limits test does not establish all cleanup behavior. |
| RL-1(d)–(j) | Selected outage, interruption, reconciliation and short-write paths | Uneven partial coverage; reconstruction after synchronization failure is not discriminated. |
| RL-1(n) | Correctly marked unrealized | Interim D4 0.36 containment remains intentional. |
| T02/T63 parts | Rights, fencing, bounded waiting and position-based exposure | No real send-owner stream/process oracle; foreign-tenant exposure remains possible. |
| S-7 part | Cache TTL, explicit invalidation and overlapping unwrap handling | Not complete barrier-to-worker/release integration. |
| F1-man-related ordering test | Attempt and manifest precede processor invocation | Processor eligibility and output classes are not asserted: F-I5-06–07. |

The limitations generally match the README’s explicit partial-qualification wording. Green results do not close the uncovered trajectories.

## 6. Retained P-1 assessment

The JSON now binds the **current migration digest**, removing the previous stale-schema limitation.

It reports PostgreSQL 16.15, psycopg 3.3.8, checksums enabled, synchronous commit and fsync enabled, and `listen_addresses=""`. It records:

- Initial migration to version 1 and an empty rerun.
- Five interrupted migrations, all recovering at version 0 with zero UPMS schemas, then remigrating to version 1.
- Five valid process-kill rounds with **987 cumulative acknowledged requests**.
- No missing acknowledged idempotency rows or events; no result-identity, position or decrypted-result differences; increasing acknowledgement positions.
- A successful checksum check.

The probe source compares recovered results with its acknowledgement ledger. These retained results support the README’s bounded migration rollback and committer process-kill claims. All interrupted migrations landed before commit, as the README states.

They do not establish payload publication, power/node/site loss, replication, qualifying KMS recovery, full restore, post-commit migration interruption or release safety. The probe writes synthetic events directly through the committer, not through `capture_direct`. Raw acknowledgement ledgers and full logs were not examined. The JSON binds the migration, but does not independently bind every implementation file used in that historical run.

## 7. Implementation decision

**NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired, within their stated scope.**

This decision rests on concrete counterexamples, particularly:

- A terminal authorization refusal taking a pending request’s identity.
- A restarted recovery writer acknowledging a decision whose failed synchronization was never retried.
- Missing persistence of directory entries created by the object-store constructor.
- Script-boundary loss before language detection.
- Foreign-tenant exposure ancestry.
- Unchecked processor eligibility and incorrect processing-output source classes.

The decision does not depend solely on absent tests or deferred components. It does not reopen the prior bounded specification PASS for D4 0.38/evidence 1.40, ratify those candidates, or convey Gate 0, Gate 1a-core or deployment qualification.

## 8. Readings I-1 to I-14

These judgments concern admissibility as concretization choices, not owner ratification or proof that every consumer implements them correctly.

| Reading | Judgment | Boundary |
| --- | --- | --- |
| **I-1** | **Admissible** | Grouped sealing and the stated deletion units preserve the protected-field contract. |
| **I-2** | **Admissible** | Keyed lookup representation is compatible with protected identifiers; rotation remains owed. |
| **I-3** | **Admissible within its stated scope** | Terminal results are distinguished from pending/delivery outcomes. It does not authorize overwriting a pending identity. |
| **I-4** | **Admissible** | Separate result table and deletion unit are permitted physical choices. |
| **I-5** | **Admissible** | Generation fencing and the disclosed stalled-transaction acquisition delay are consistent. |
| **I-6** | **Admissible** | The wrapping-key reference is a representation detail. |
| **I-7** | **Admissible** | Supporting principal/session tables and append-only membership history are appropriate. |
| **I-8** | **Admissible** | Fence-time timestamps are explicitly distinguished from commit ordering. |
| **I-9** | **Admissible** | Channel/archive spellings preserve the specified meanings. |
| **I-10** | **Admissible for the bounded value domain** | Sorted JSON without floats is a serialization choice, not permission to omit logical arguments. |
| **I-11** | **Admissible for development only** | `LocalKeyStore` remains explicitly nonqualifying. |
| **I-12** | **Not admissible as written** | “Every alphabetic script” is false; distinct scripts can be merged before tagging. Detector calibration, general segmentation adequacy and the stated quantization-frequency estimate are not established here. |
| **I-13** | **Admissible as a cryptographic representation** | Keyed references/comparison preserve the intended representation boundary. Request ownership and log durability still have implementation defects. |
| **I-14** | **Admissible within direct capture’s implemented identity domain** | Identity resolution before quota and equal/conflicting-byte treatment are coherent. Non-null source revisions and deletion lifetime remain later obligations. |

## 9. Disclosure of this review’s own work

**Material findings:** F-I5-01 through F-I5-07 above. No new empirical scientific-method result or upstream SERIOUS CHALLENGE is asserted.

**Realized results:** I reviewed the retained mutant report and P-1 JSON alongside their producing source. I produced hash comparisons, static test counts, mutant-anchor/edit-digest checks, document comparisons and character-metadata observations. I did not execute implementation code, tests, mutants, language detection, PostgreSQL, fault injection or probes. Materiality was assessed against the bound request-identity, durability, authorization, tenant, processor-disclosure and provenance contracts.

**Variants:** I inspected one pinned implementation, 23 submitted mutant definitions and two stated equivalent variants. I compared two document baseline/successor pairs for context. I created and executed zero implementation variants and selected no empirical survivor. The author’s earlier tuning, mutation-selection history and held-out reuse are unknown; the retained records are not a complete experimental lineage.

Memory informed review discipline and disclosure only. Current package identities, authority and findings were established from the repository files inspected in this turn.

