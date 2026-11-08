# UPMS Slice 1a-core Repairs, Increment 3 and D4 0.37 Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. The requested runner names GPT-6 Astra (`gpt-6-astra`, high reasoning); this session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex tool harness, read-only shell inspection and in-memory document comparison. No subagents.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design independent-review skill applied.

This review is outside the stated Anthropic author family. It is not independent experimental replication, and the preceding OpenAI reviews introduce common-mode limits.

## 1. Inputs, hashes and reading boundary

The review request was read first. Its SHA-256 matched:

`9bd4cd36afc01793fba220ac60cf2bfc6837c3e29c01c1acad467b543fe2ca86`

All **54 package entries matched**, both initially and at the final recheck. No tests, application code, PostgreSQL cluster, probes or mutants were run. No files were written, created, renamed or deleted.

In the following tables, `W/` means `workplans/active/`. **Every listed package hash has status MATCH.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_37.md` | `3d0bfcc4b634511cebc29e738d6cda410afa6a51be2dd8f090bf688b800730a4` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_37_Change_History.md` | `5570a53a97a2deb96de29e968bd759a9c3c4005867fd3fc0da1c275ad7e305bc` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39.md` | `4d1b36d4912cccde36f574ce27b958441efe6b75864bd295b9e94e7c59e0acf0` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39_Change_History.md` | `6554cc9ec4709234faa9767a29bcc45c2ad452489ee196373be2bba414aeeb11` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_43.md` | `406dba347eff29db68e9cc6abd7d2ed89d1e9f8781d95d55f76db71931c69d9c` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_43_Change_History.md` | `6b037422a92def03640da16a0a40d40f9bbd2622ab64d45eb33c4e67b52edf13` |
| `W/UPMS_Slice_1a_Core_Increment_1_Astra_Review.md` | `5e2b9d0470e5d360673ee2741c90e08182c4755d6a24fe013f8c79f40d7ebec9` |
| `W/UPMS_Slice_1a_Core_Increment_2_Astra_Review.md` | `f34a3ddecd70c751b8822d7ee06149fa9ffc5757a1a785c1af05386cb75f94fd` |

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `79344c5d2d03931893acf305c9300e833b28f3074052dcaf09fdeb731911fe53` |
| `src/upms/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` |
| `src/upms/authz.py` | `0e26436f19a84c2507e73d6e0815dce9112478da7661820f8c0c38835ffed3a4` |
| `src/upms/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` |
| `src/upms/bootstrap.py` | `451f943c0dbb9ea9df582d17f421c2de09da244d06b65ac406a08dccc2733976` |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` |
| `src/upms/capture.py` | `8a2f3c8e3827871613e317e76ec42e99a6c936d248f7b3e8ab3496427634f276` |
| `src/upms/committer.py` | `6eddf40f946878930345252cd15ee524f45c8f6f89e82e4e0fd6d523e788c58e` |
| `src/upms/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` |
| `src/upms/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` |
| `src/upms/db/migrations/0001_canonical.sql` | `6deeedd7eda272a05e0c9d19f899587668a6297ee84f9f12d0f904a4bd9a54b7` |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` |
| `src/upms/lang.py` | `8712a08a0c5433b54acee60b19365343ec15c569b14007070c6c6a7e615068c9` |
| `src/upms/logged.py` | `9731159a9f6446153b1a9c33d73bba4841632395b3539634f02224db65d2a629` |
| `src/upms/objectstore.py` | `1595e1afd6967dfa755edc3769c698cee72945029b02ef80666ae52e46b3de12` |
| `src/upms/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` |
| `src/upms/recovery_log.py` | `834e04c157bc0ffa46f8440b74528196f7c523e5eb1370f8495c158bb3e5e111` |
| `src/upms/sessions.py` | `c439c83793ddd0b7c60f49f04427f35b6f992f636aa04c00297a7db235f6fcb0` |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` |

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `5a1e108a1c74cb257d21d21ec58f3e1025ca2a6424c9d49760e276e666a08786` |
| `tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tests/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` |
| `tests/base.py` | `ea5baf05ce8921fff9e48709edacf5628d9ac7165ad6435486ade35f84767f64` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `tests/test_authz.py` | `ca8ffd16ad313cd05bf86d5dc17a6ef61174289a762ee678f1f1a8a159659ece` |
| `tests/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` |
| `tests/test_capture.py` | `9e040d0fe8a42e83f7f0dc5c875f754343c64ab14d0a428b464d02ba2faee145` |
| `tests/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` |
| `tests/test_lang.py` | `26314034e1b8f432c772992e1fcf8402d1c6e3801bcb2416029e7d775ec2fef8` |
| `tests/test_logged.py` | `2536796ad912a0ea9a1e2a78bf0836c4322638a5f5aa0fda852bac2a5f850b1d` |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` |
| `tests/test_objectstore.py` | `0df258f9d712bd4a62c4eb0521e9230190da48146e679c1f85fcbf44e1c8b5b2` |
| `tests/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` |
| `tests/test_recovery_log.py` | `fb41ac5f0ef25fcf09a663a7eb3bbadfad9f14392043e20cae22da2576327408` |
| `tests/test_sessions.py` | `bab2bb54c9af0f59138761a95c65d964a48d332ec9f020f20671943e0d4c1c13` |
| `tests/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` |
| `probes/gate0/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |
| `probes/gate0/results/p1_migrations.json` | `b0008c9a1189dc13cab3e3d16f49f9cf73fcec4d9bb7b7e119bd8f19d07eb383` |
| `probes/gate0/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` |

Additional governing/comparison inputs:

| File | SHA-256 and verification |
| --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` — matches ratification |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_42.md` | `4e2446991fd61fccf136dd8ac589be7a859f172b23c6b444fb8c510f5418405a` — matches profile change history |

**Reading boundary.** I read all submitted implementation and test source, the implementation/test READMEs, the probe source and retained JSON, the authority/decision records, and the substantive findings and dispositions of both preceding reviews. I reviewed D4 §§3–8 and §§14–15 closely, relevant neighboring contracts, the complete successor differences, relevant evidence cases and inventory rows, and profile session/KMS bindings. I mechanically replayed every replacement in the three change histories against its complete predecessor.

I did **not** perform a fresh clause-by-clause review of the entire unchanged D4/evidence corpus, all D1/D2 texts, architecture annexes, host-check implementation, historical qualification packages, dependency implementations, or live deployment. An unbound `tests/test_release.py` was encountered during source enumeration; its six methods are excluded from this review and the package’s count of **109** test methods.

## 2. SERIOUS CHALLENGES

### SC-I3-01 — Blocking: evidence 1.39 gives RL-1(m) two identities and puts the new oracle in the mutant column

**Owner:** D4 acceptance-evidence specification.  
**Locations:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39.md:143`, table headed at line 126; inventory row `C-14.2-13` at line 1025.

The predecessor already uses **(m)** for a canonical `void` row durable before its log decision. The successor adds a different **(m)** trajectory: two undecided operations prepared against the same revision.

The new start-up/restore outcomes appear in the **Mutant** column. The **Oracle** column retains only the old (m) scenario. Consequently, `RL-1(m)` is not a unique trajectory/oracle binding.

**Concrete counterexample:** An evidence realization implements the Oracle-column (m): it restores a durable canonical void row and checks that the operation remains void. A mutant that also contains every no-row failed-precondition operation at ordinary start-up passes that case. The new distinction is never asserted by that oracle, despite `C-14.2-13` now claiming coverage through `RL-1(m)`.

The intended new expectations are understandable to a human reader, but an implementer must repair or reinterpret the specification to obtain the intended executable case.

**Bounded repair:** Preserve old (m), assign the new trajectory a fresh identifier, put its expected outcomes in **Oracle**, and name opposite-disposition mutants in **Mutant**. Bind start-up and restore to independent copies of the same pre-resolution fixture so the first execution’s decisions cannot contaminate the second. Update `C-14.2-13` and the change history.

### SC-I2-01 — The proposed semantic repair is sound; accepted-current closure remains open

D-150 correctly distinguishes ordinary start-up against intact latest committed canonical state from restore against an earlier cut.

For ordinary start-up, the operation’s effect and idempotency row commit atomically. Under that premise, absence of the row rules out its prior canonical application. Failed current preconditions therefore justify a terminal void. This inference does **not** extend to a corrupted database, a lost canonical suffix, or an earlier restored cut; those belong to §14.3/§14.4 recovery.

D4 0.37 removes the conflicting instruction in §14.4 and supplies the matching explanation in §14.2. This preserves §14.1’s replay/receipt requirements and core §12.4’s prohibition on resurrecting restrictions lost from an earlier cut.

The accepted-current 0.36 contradiction is not erased by this review: D-150 expressly withholds ratification, and the successor evidence pair has SC-I3-01.

## 3. Implementation findings

All trajectories below are **source-derived counterexamples**, not executed results.

### F-I3-01 — Blocking: a malformed retry can take over a pending logged request’s identity

**Locations:** `src/upms/logged.py:118–142,163–172,209–250`.  
**Contract:** D4 §§6.2 and 14.2; repair F-I2-03.

1. With the off-site copy unavailable, submit valid permission request R. Its operation entry remains pending without a canonical row.
2. Retry R with changed arguments containing an extra permission-entry field.
3. `validate()` rejects before `_pending_for()` runs. `_refuse_unlogged()` stores a terminal `plan_invalid` under R’s request reference and the changed argument digest, with no log position.
4. Restore connectivity. Resolving the original entry reaches `commit_bound()`, which finds the incompatible digest and raises `idempotency_conflict`. The original entry remains undecided.

The valid-to-valid retry test does not cover this path.

**Bounded repair:** Check the durable pending identity and argument binding before any validation-refusal path may create an idempotency row. Changed arguments must conflict without replacing or stranding the pending request. Test valid-to-invalid retries during an outage and subsequent autonomous resolution.

### F-I3-02 — Blocking: publication retries can acknowledge unsynchronized bytes, and interrupted writes poison the committed name

**Location:** `src/upms/objectstore.py:187–224`.  
**Contract:** D4 §8.2 durability/publication; repair F-I2-09.

**Durability trajectory:** The committed file is completely written, but its `fsync()` fails. On retry, `O_EXCL` finds that file. `_check_existing()` compares readable bytes but performs no synchronization. The retry removes staging, synchronizes only the staging directory and returns success. The committed file’s durability was never established.

The same omission applies when the first attempt fails synchronizing the committed shard directory.

**Interrupted-write trajectory:** A partial write followed by an error leaves a partial file under the committed name. The intact staged object survives, but every later `publish()` finds the partial target and raises `ObjectConflict`; publication cannot complete through its own API.

**Bounded repair:** Publish through a verified, durable temporary object and an atomic put-if-absent publication step, or provide equivalent recovery of interrupted owned writes. Matching-existing retries must establish file and directory durability before success. Add short-write-plus-failure and file/directory-fsync-failure retry cases.

The original “publish changed staged bytes” defect is removed, but its replacement introduces these failure paths.

### F-I3-03 — Blocking: I-12 still omits required language-run boundaries

**Locations:** `src/upms/lang.py:168–195`; `src/upms/README.md:62`.  
**Contract:** D4 §8.3; F-I2-11.

**Counterexample:**

> The recovery log is durable, le journal de récupération est durable et fiable

This is one Latin script run with no sentence-ending separator recognized by `_SENTENCE_END`. `_segments()` necessarily supplies the entire string to one detection call, and `tag()` emits one span regardless of the detector’s answer.

Changing the punctuation from a full stop to a comma therefore removes the English/French boundary. Emitting `und` would not supply the required segmentation either.

**Bounded repair:** Implement language-run segmentation beyond sentence boundaries, with a fixed within-sentence multilingual discriminator. If the intended product deliberately omits those boundaries, revise the owning contract rather than accepting I-12 as an equivalent reading.

The Chinese script distinction and the earlier two-sentence example have useful repairs; the overall finding remains open.

### F-I3-04 — Blocking: capture can acknowledge a committed event whose payload was never published

**Locations:** `src/upms/capture.py:172–176,247–253`; `src/upms/committer.py:414–415`.  
**Contract:** D4 §8.2 steps 5–6.

1. A capture commits its event and stored success.
2. `store.publish()` fails before creating the committed object.
3. Retry the same request in the same process after the transient failure.
4. The committer returns the stored success without executing `apply()`. The retry’s `published` dictionary is empty, so `capture_direct()` skips publication and returns success.

The ingestion-identity reuse branch likewise returns an existing event without establishing its publication.

This does not require the deferred start-up recovery implementation: the failure occurs on an ordinary same-process retry.

**Bounded repair:** Separate canonical operation success from publication completion at the existing capture acknowledgement boundary. A replay or ingestion duplicate must complete or verify publication of the original revision before acknowledgement. Preserve the original result; do not create another event.

### F-I3-05 — Blocking: the payload reference exposes a plaintext guessing oracle and carries the wrong digest for the object-store interface

**Locations:** `src/upms/capture.py:139,175,184,211`; `src/upms/objectstore.py:226–238`; `tests/test_capture.py`, `test_capture_stores_sealed_payload_spans_and_frame`.  
**Contract:** Core §5.6; D4 §§5.2, 8.2 and 15.

`payload_ref` stores `revision_id:SHA256(plaintext)` in a readable canonical column.

**Confidentiality counterexample:** A database reader knows a note is either “approved” or “rejected”. Computing those two public hashes identifies the stored text without a payload key. The worker role can read `payload_ref` too. This recreates the class of defect previously removed from the argument digest.

**Interface counterexample:** Split a successful capture’s stored `payload_ref` and pass its unit and digest to `ObjectStore.get()`. That method hashes the **ciphertext**, so it rejects the reference’s **plaintext** digest. The capture test avoids this boundary by opening `_committed_path()` directly. The staged ciphertext digest and run identity are not recorded by capture as durable publication metadata.

**Bounded repair:** Store the correct ciphertext integrity/publication locator and use a separate protected, tenant-bound comparison representation for ingestion equality. Reconcile its deletion lifetime. Test reads through `ObjectStore.get()` using only durable capture metadata, and test low-entropy guesses rather than literal-marker absence alone.

### F-I3-06 — Blocking: ownership substitutes for the operation’s required permission

**Locations:** `src/upms/capture.py:146–151`; `src/upms/logged.py`, `PermissionRevision.authorize()` at lines 345–351.  
**Contract:** D4 §§6.1 and 7.1; core §§7.3.3–7.3.4.

**Counterexample:** While holding `manage`, the owner sets their permission entry to `r---`. Subsequently:

- `capture_direct()` still writes, because its authorization checks only scope ownership.
- Another permission revision still succeeds, because `PermissionRevision.authorize()` also checks only ownership.

The specified owner entitlement adds **read on owned records**, not unconditional write or manage.

**Bounded repair:** Retain the direct-entry/owner restriction and additionally evaluate the required current operation right before logging and under the commit fence. Add revoked-write and revoked-manage cases.

Do not repair this by blindly calling the existing `require_scope()`: at `authz.py:150–153` it also requires `read` for a write operation, whereas core §7.3.3 explicitly permits write without read. Test that boundary separately.

### F-I3-07 — Blocking: declarations accept existing but unreadable referents

**Location:** `src/upms/capture.py:188–195`.  
**Contract:** D4 §8.4.

**Counterexample:** A record in the owner’s scope carries an unknown restriction tag, or has a tombstone. `authz.rights_on()` correctly denies reading it. A new direct capture nevertheless declares it as a referent successfully: capture checks only existence in an owner-owned scope.

**Bounded repair:** Use the actual current read-eligibility evaluation at commit for each referent, translating refusal to `declaration_referent_unreadable` without existence disclosure. Add tagged and tombstoned referents alongside the existing absent-ID case.

### F-I3-08 — Blocking: authorization does not consistently fail closed and misinterprets `other`

**Locations:** `src/upms/authz.py:60–73,109–132`; `tests/test_authz.py`, `test_other_entry_and_own_record_entitlement`.  
**Contract:** D4 §7.1(4); core §§7.3.1 and 7.3.4.

Two concrete cases:

- A record and scope survive, but their permission revision is unavailable. `scope_rights()` returns an empty set; `rights_on()` then adds owner read and permits access. Unknown permission state is thereby indistinguishable from a known empty grant, despite the explicit fail-closed rule.
- Set `other` to `r---`. `scope_rights()` grants that right to the `cli` service principal; the submitted test expressly expects this. Core §7.3.1 defines `other` as tenant human users and governs service/front-end principals through component roles.

**Bounded repair:** Preserve “unknown state” separately from known rights and deny before adding entitlements when state is unknown. Apply the actual principal-kind/tenant membership definition of `other`; keep service-role authorization distinct. Correct the test that currently endorses the service-principal grant.

### F-I3-09 — Blocking: a nonexistent capture scope prevents storage of the terminal refusal

**Locations:** `src/upms/capture.py:153–170`; `src/upms/committer.py:432–440`, `_store_result()` and `Txn.unit_key()`.  
**Contract:** D4 §6.2.

**Counterexample:** An authenticated owner submits a capture with a fresh request ID and a nonexistent scope. Capture selects `not_found_or_unauthorized`, but the committer tries to encrypt that refusal using the nonexistent target scope. Scope-key lookup fails, rolling back the refusal record and idempotency row.

A retry with the same request ID but changed arguments targeting the real personal scope can then succeed instead of encountering the stored first result’s argument conflict.

**Bounded repair:** Give refusal results a valid authorized storage scope independent of whether the target exists. Keep the target’s absence concealed and preserve the original request binding. Test that the refusal has a durable result identity and that changed-argument reuse conflicts.

### F-I3-10 — Blocking: quota admission precedes ingestion deduplication

**Location:** `src/upms/capture.py:163–170,178–187`.  
**Contract:** D4 §6.2, ingestion identity, and capture quota semantics.

**Counterexample:** Capture an event that fills the scope’s quota. Submit the same ingestion identity and identical bytes under a new request ID. This needs no additional payload, but the preliminary quota check adds the full payload size and stores `quota_exceeded` before the existing event can be found.

For different bytes under that same identity, the same precheck can mask the required ingestion conflict with a quota result.

**Bounded repair:** Resolve existing ingestion identity before charging new storage, while retaining the final serialized quota check for genuinely new events. Test identical and conflicting deliveries at full quota.

### F-I3-11 — Blocking: the unknown-fork fallback does not actually group the owner’s sessions together

**Locations:** `src/upms/sessions.py:79–90,103–108`; `tests/test_sessions.py`, `test_per_session_resume_and_fork`.  
**Contract:** D4 §4.3; core §8.2.

**Counterexample:** Under `per_session`, existing sessions A and B have groups `session:A` and `session:B`. Open C with an unknown parent key. C receives `all-sessions-of:<owner>`, but A and B keep their separate groups. `group_of()` returns those distinct identities and implements no wildcard expansion.

Naming C’s group “all sessions” does not establish shared membership or conservative exposure with A and B. The test checks only the chosen string.

**Bounded repair:** Fail closed on an unresolved parent, or implement conservative grouping through the existing append-only membership semantics, including its position/history consequences. Test the actual relationship to pre-existing sessions, not merely C’s label.

### F-I3-12 — Blocking: session creation can mix tenant identities

**Locations:** `src/upms/sessions.py:51–57,74–78,93–100`; supporting `canonical.session` foreign keys in `0001_canonical.sql`.  
**Contract:** Core §9.1’s prohibition on cross-tenant transactions; D4 §§4 and 5.1.

**Counterexample:** In a database containing bootstrapped tenants A and B, call `session_open()` through A’s committer with A’s MCP transmitter and B’s human owner. Authorization verifies only “human” and service name “mcp”; personal-scope lookup is not tenant-scoped. It can write an A-tenant session naming B’s principal and protect the result through B’s scope.

The foreign keys prove identity existence, not tenant agreement.

**Bounded repair:** Bind owner, transmitter, scope, resumed session and parent to the committer’s tenant before mutation. Enforce corresponding principal/session bindings when applying session grants. If the deployment supports only one tenant per database, enforce that boundary rather than silently accepting mixed state.

### F-I3-13 — Blocking: language-processing provenance is recorded after the processor receives input

**Locations:** `src/upms/capture.py:162,231–244`; `src/upms/capture.py`, `spans_for()`; D4 §5.2 `input_manifest`; evidence case `F1-man`.

**Counterexample:** Capture calls `lang.tag()` before staging or committing a manifest. Only after tagging completes does `apply()` insert the input manifest and completed processing record. A crash during tagging leaves no committed manifest for the invocation.

The current test checks that a completed processing row exists after success; it does not discriminate invocation-before-manifest ordering.

**Bounded repair:** Reconcile the capture processor invocation with the existing committed-manifest owner and required ordering. Record the actual invocation/input identity before giving the processor input, with failure/attempt handling. If inline initial tagging is intended to be exempt, obtain an explicit owning-contract revision; the current table and `F1-man` provide no such exemption.

### F-I3-14 — Nonblocking: the test mapping still describes increment 3 cases as future work

**Location:** `tests/README.md:29–39`; `src/upms/capture.py` module docstring’s reference to “reading I-14”.

**Counterexample:** The package contains capture ingestion tests and outbox duplicate/blocking tests, while the mapping says T10(c), (d) and (f) need later increments. The capture docstring also cites I-14, but the implementation reading table ends at I-13.

**Bounded repair:** Update the existing mapping to identify the new partial realizations and their remaining integration boundaries; correct or define the reading reference. Do not promote those partial tests to complete T10 qualification.

## 4. Disposition of the preceding findings

“Closed” below means the cited counterexample is removed in the inspected source. It is not a reproduced test result or whole-component acceptance.

| Finding | Disposition | Repair and discriminator assessment |
| --- | --- | --- |
| **SC-I2-01** | **Open in accepted-current authority** | D-150 and candidate 0.37 resolve the semantic direction correctly. Ratification remains absent; evidence 1.39 has SC-I3-01. `StartupContainment` discriminates the expressly retained interim rule only. |
| **F-I2-01**, including **F-I1-08** | **Closed** | The SQL span constraint now invokes `canonical.bcp47_well_formed`. `test_invalid_tag_cannot_be_written` would fail if the permissive constraint returned: invalid inserts would stop raising `CheckViolation`. |
| **F-I2-02** | **Closed for its original defect** | Start-up uses the durable request binding, without lost plaintext request material. The no-callback completion and canonical-row tests discriminate the former implementation. F-I3-01 identifies a different way to strand that identity. |
| **F-I2-03** | **Open** | Valid changed arguments now conflict while pending; the named test discriminates that repair. Malformed changed arguments bypass it and can claim the identity: F-I3-01. |
| **F-I2-04** | **Closed for the inspected ordering path** | `_resolve_before()` resolves earlier pending operations before the requested one. Reverse-order retry assertions would fail if that call were removed. This does not cure F-I3-01’s permanently incompatible entry. |
| **F-I2-05** | **Closed for the log-copy paths** | Complete-write loops, zero-progress refusal, synchronization on matching append retries, and verified replacement remove the cited paths. Short-write and fsync-retry tests discriminate their corresponding reversions. Replacement failure/crash boundaries are not comprehensively tested. |
| **F-I2-06** | **Closed for the submitted permission operation** | Exact argument/entry fields and rebuilt state exclude the extra payload. Binding checks exclude plaintext request fields. Typed receipt selection replaces the former “all strings” rule. The named tests discriminate extra-field/binding regressions, but do not directly exercise a string-preview void receipt. |
| **F-I2-07** | **Closed for the original three counterexamples** | Invalid request identity, nonowner calls and stale caller revisions are checked before logging. The named test exercises these. Effective-right authorization remains defective independently: F-I3-06. |
| **F-I2-08** | **Closed for the submitted replay handler** | `apply_decided()` handles missing revisions and repeated application separately from live preconditions; newer revision state is retained by inspection. The missing-revision tests would fail under the former live-only handler. Full restore remains deferred. |
| **F-I2-09** | **Open overall** | Staged corruption is now rejected, and its named test discriminates the old path. The replacement publication algorithm has F-I3-02’s new durability/interruption failures. |
| **F-I2-10** | **Closed for the cited confinement paths** | Run/unit names, directory-relative operations and no-follow reads prevent the arbitrary-path/symlink examples. Path, cross-store and forged-handle tests target those paths. This is not a general proof against every filesystem race. |
| **F-I2-11** | **Open** | The old sentence-separated example and Chinese route are repaired. Within-sentence language runs remain omitted: F-I3-03. |
| **F-I2-12** | **Closed** | I-5 now correctly says an old transaction holding the row lock can delay `acquire()` itself. No stronger takeover-liveness result is claimed or tested. |

The earlier increment-1 repairs remain supported in their previously bounded areas: keyed request comparison, cache invalidation/expiry checks, runtime schema access, authorization hook placement, preallocated result identity, terminal-outcome classification, release-record schema support, surviving result receipts and corrected declaration-unit reading. F-I3-05 introduces a new plaintext-digest leak through capture; it does not undo the corrected idempotency digest implementation.

The author’s blanket hand-mutant claim was **not independently verified**. No retained per-mutant definitions and execution records for this implementation repair campaign were supplied. The stated equivalent permission-copy mutant is plausibly equivalent after exact-key validation; that does not establish the other claimed kills.

## 5. Decisions

| Subject | Decision |
| --- | --- |
| **Increments 1 and 2 as repaired, within their stated scope** | **NO-PASS.** F-I3-01 strands an unresolved log operation; F-I3-02 defeats publication durability/retry; F-I3-03 retains the language-boundary violation. The permission-operation portion of F-I3-06 is another concrete blocker. |
| **Increment 3, within its stated scope** | **NO-PASS.** F-I3-04–F-I3-13 identify failures in acknowledgement, confidentiality, effective authorization, declarations, stored refusals, ingestion identity, session grouping/tenant binding and processing evidence ordering. Deferred retrieval, restore, replication and session-bound capture were not themselves counted as defects. |
| **D4 0.37 with evidence 1.39 as the successor pair** | **NO-PASS**, because SC-I3-01 leaves the new acceptance case ambiguously identified and incorrectly bound to its oracle. |
| **D4 0.37’s semantic change considered separately** | **PASS for this bounded textual revision.** I checked the atomic-row argument, ordinary-start-up versus earlier-cut restore, §§14.1–14.4, core §12.4, and every predecessor/successor difference. No additional behavioral change was found. This is not ratification or executable qualification. |

**Profile 0.43:** It changes no deployment or session binding. Compared byte-for-byte with 0.42, changes are the title, historical description/change-history pointer and companion references. Its proposal status and open qualification obligations remain.

**Change histories:** All replacements had exactly one match and replayed to the supplied successor bytes:

| History | Replacements | Result |
| --- | ---: | --- |
| D4 0.36 → 0.37 | 6 | Exact successor match |
| Evidence 1.38 → 1.39 | 8 | Exact successor match |
| Profile 0.42 → 0.43 | 3 | Exact successor match |

Exact replay confirms custody and completeness of the recorded edits. It does not correct SC-I3-01’s semantic defect.

## 6. Admissibility of readings I-1 to I-13

| Reading | Decision | Scope |
| --- | --- | --- |
| **I-1** | **Admissible** | Grouped sealing and the enclosing-record deletion-unit mapping preserve the stated protected-field semantics. |
| **I-2** | **Admissible** | Keyed lookup representation is compatible with protected identifiers; rotation remains a later obligation. |
| **I-3** | **Admissible within its stated scope** | Terminal operation results are distinguished from pending completion and delivery/availability outcomes. F-I3-09 is a realization failure, not permission to omit a terminal result. |
| **I-4** | **Admissible** | Separate result records and deletion units are a permitted physical layout. |
| **I-5** | **Admissible as revised** | Generation fencing is preserved and the stalled-transaction liveness limit is now stated accurately. |
| **I-6** | **Admissible** | The scope wrapping-key reference is a delegated physical detail. |
| **I-7** | **Admissible** | Supporting principal/session tables and append-only group history realize required state. This does not validate the grouping algorithm. |
| **I-8** | **Admissible** | The timestamp is explicitly a fence-time database observation; positions order commits. |
| **I-9** | **Admissible** | Channel/archive spellings preserve the specified meanings. |
| **I-10** | **Admissible** | Canonical sorted JSON over the stated bounded value domain is a valid serialization choice. |
| **I-11** | **Admissible for development only** | The local key store remains explicitly nonqualifying; no KMS durability or erasure qualification follows. |
| **I-12** | **Not admissible as written** | The explicit omission of within-sentence language boundaries changes §8.3: F-I3-03. The confidence procedure is not independently calibrated by this review. |
| **I-13** | **Admissible as a cryptographic representation** | Domain-separated keyed references/digests under an HKDF-derived request key are a reasonable realization of “under the log key”; sharing the exact binding with idempotency supports log-only resolution. |

For **I-13**, the specification does not prescribe raw use of the root key as the HMAC key or prohibit key derivation. Including tenant/principal in the request reference and binding the argument digest to that reference preserves request identity and avoids the plaintext guessing oracle.

This judgment assumes stable, correctly provisioned derivation and recovery of the relevant key. The current constructors accept caller-supplied keys; tests use independently supplied request/log keys and do not establish deployment provisioning, rotation or secondary recovery. Those remain implementation/qualification obligations. I-13 does not authorize the raw payload digest in F-I3-05.

## 7. Evidence assessment

The submitted package contains **109 test methods**, consistent with the author’s reported count. A source count is not evidence that those tests passed.

| Area | What the inspected tests discriminate | Material limits |
| --- | --- | --- |
| Committer | Duplicate requests, changed arguments, sealed results, terminal rollback, epoch/outbox atomicity, sequential fencing, selected key-cache cases | No independent execution; no complete concurrent takeover qualification |
| Logged operations | Valid pending conflicts, reverse-order retry, log-only resolution, pre-log checks, missing permission-row replay | Malformed pending retry absent; no full restore or network-copy qualification |
| Object store | Round trip, staged corruption, path/link confinement, expiry | No interrupted publication or publication-fsync retry discrimination |
| Capture | Basic pipeline success, literal plaintext marker absence, limits, quota, simple deduplication, absent declaration referent | No failed-publish replay, low-entropy digest attack, full-quota duplicate, revoked rights, unreadable referent or absent-scope result persistence |
| Authorization | Default owner/session rights, tagged/tombstoned denial, absent/unreadable error equality | Unknown permission state not tested; service `other` test asserts the wrong rule |
| Sessions | Conservative equality, known-key resume, known-parent fork | Unknown-parent test checks a label rather than conservative group membership; tenant mixing absent |
| Outbox | Same-database duplicate-effect suppression, predecessor blocking, retry and explicit failure-with-coverage progression | Synthetic effects under `upms_core`; no actual postings/search-delta integration, worker grants or external-effect crash qualification |
| Language | Fixed positive/ambiguous examples, script coverage, two-sentence language split, selected Chinese/Japanese cases | Within-sentence runs omitted; calibration and the claimed frequency of rounding-boundary nondeterminism are not established |

For the inspected outbox path, the handler effect, done row and watermark share a transaction, and progress is serialized per tenant/consumer. I found no concrete violation of its documented same-database effect model. Effects outside that transaction still require their own position-based idempotence, as the module states. These tests do not complete all of T10(d)/(f), particularly actual postings and search coverage.

### Retained P-1 result

The JSON and inspected probe support the README’s bounded claims:

- PostgreSQL **16.15**, psycopg **3.3.8**, schema version **1**, with the current migration digest.
- Initial migration and no-op rerun.
- Five interrupted migrations, **all recovering at version 0 with no UPMS schemas**, followed by successful remigration.
- Five postmaster-kill rounds, with **525 distinct acknowledged requests cumulatively**.
- Reported zero missing acknowledged rows/events and zero result-identity, position or decrypted-result mismatches.
- Reported increasing positions in acknowledgement order.
- Socket-only listening (`listen_addresses=""`) and the recorded durability settings.
- Checksum command exit 0 and zero reported bad checksums.

The probe source actually compares recovered result identity, position and decrypted content against its acknowledgement ledger; this closes the earlier result-comparison omission.

It does **not** establish power-loss durability, node/site loss, payload-object durability, replica behavior, qualifying KMS recovery, capture publication, full migration lifecycle preservation, or a crash after migration commit. The README correctly excludes the principal overclaims. The retained JSON does not include the raw acknowledgement ledger, full logs or full build/environment provenance, so I inspected the reported aggregates and their producing code rather than independently reconstructing every comparison.

## 8. Disclosure of this review’s own work

**Material findings:** SC-I3-01 and F-I3-01 through F-I3-14. SC-I2-01’s candidate semantic repair is sound, but accepted-current closure remains pending. No empirical scientific-method finding is asserted.

**Realized results:** I reviewed the retained P-1 JSON and its producing source. I produced hash comparisons, a source-level test count and exact in-memory change-history replay results. I did not run implementation tests, mutants, a database, language detection, fault injection, the probe, or deployment qualification. The counterexamples are static trajectories. Materiality was assessed against the bound durability, confidentiality, authorization, identity, provenance and evidence-discrimination contracts.

**Variants:** I compared three predecessor/successor document pairs and examined alternative failure trajectories against one frozen implementation package. I executed zero implementation variants and selected no empirical survivor. The author’s prior language-rule tuning and hand-mutant campaign are known only through the supplied records; their complete variant count, selection history and held-out reuse are unknown. The fixed language examples are regression fixtures, not demonstrated held-out validation.

Current authority and package identities were verified from the repository. Prior memory was used only for review discipline, not as current project authority. No acceptance, Gate 0 pass, Gate 1a-core qualification, deployment authorization or owner ratification is conveyed.

