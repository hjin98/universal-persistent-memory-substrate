# UPMS Fifth-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`, high reasoning). The session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex tool harness, read-only filesystem inspection and in-memory static analysis; no subagents.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1; software-design and software-implementation skills.

This review is outside the stated Anthropic author family. Earlier OpenAI reviews introduce common-mode limitations. No tests, mutants, probes, application code or database operations were executed. No files were written, created, renamed or deleted.

## 1. Inputs, hashes and reading boundary

The request was read first. Its SHA-256 matched:

`136ee0443021c972853fa2f2f19863541b0604963dde8c5a72c1e12d5e081ef8`

All **52 package entries matched**, initially and at the final recheck. Repository HEAD remained `9a38533ce7c1047394b173fc3ae8bbd89584f302`. Unrelated untracked files were untouched.

In the tables below, `W/` means `workplans/active/`. **Every listed package hash has status MATCH.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |
| `W/UPMS_Slice_1a_Core_Fourth_Review_Repairs_Astra_Review.md` | `c6e1f12a8b3039ef32d4d0001ba2f5d418db0a2bcd1ba3b5ce88d77970e3c719` |
| `src/upms/README.md` | `508680ec1644f538730583ed0821b3bd8feb0481a7b8adddef6e7b668b766082` |
| `src/upms/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` |
| `src/upms/authz.py` | `ed76a71bebf3639c47046b4b1529e727f7da122624edfa4a853c5024a4f060e0` |
| `src/upms/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` |
| `src/upms/capture.py` | `0a25d713a2ce297de15ecc49cd4080a7a74fcd367e645a8d5a7c9c6fd743c19d` |
| `src/upms/committer.py` | `f74d0372d89f2268cae649d1cf61227a9145c5f1bfb7a1fa4581a41bd034b6a5` |
| `src/upms/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` |
| `src/upms/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` |
| `src/upms/db/migrations/0001_canonical.sql` | `2265da5e61f87d9a52d179ddc4fe0b431e58bfc712782c88de8cd4eb38cb97a5` |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` |
| `src/upms/lang.py` | `f7279963ed6f7e0c98b2aaea14df4e7ed4086c04046c6f3582152cfd791bd360` |
| `src/upms/logged.py` | `4d94f8262eea71640711eb3b18849f2aedcb6243c5de884d1a647ea0d9ec84b0` |
| `src/upms/objectstore.py` | `c6a739381ac4adcb576683c0d11e3ceeb57ef693acf3a6060a79f5ebd282c075` |
| `src/upms/outbox.py` | `1b89a02441edce65ad7a55eba32e0705f9285b465c73a9e85e1fcc082b20ab01` |
| `src/upms/recovery_log.py` | `9d0ee2b128096d4a6fecbb476dcfd4e91166b5e5a5e31c1b0a046b4aa5fb207b` |
| `src/upms/release.py` | `a8cb79a3cd99cca7a4c306f7735a48ebd44280c694827c8dafa5b4373678afb6` |
| `src/upms/sessions.py` | `ae1b52e430f08dab464c224f985843803293c2361456b5898d531b2230fe1175` |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` |

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` |
| `tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tests/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` |
| `tests/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `tests/review_mutants.py` | `4b4519d55b1fdc6af1c9310134e0371321648404e9434b812fb804f7d3c8e973` |
| `tests/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` |
| `tests/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` |
| `tests/test_capture.py` | `2cb99f7ce8067250e48dd740a5f062b2ca6f122c076a1e20ac8c9f419af4534f` |
| `tests/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` |
| `tests/test_lang.py` | `fa1f1e1af20e34ca05ad25408674bf82b9c07ad5632d6ffe02fabb4ec0e83453` |
| `tests/test_logged.py` | `f07bddd51f928895d870e004df776a9a69c098f14f53ab01e01d4ed66028f311` |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` |
| `tests/test_objectstore.py` | `2fdd4d8212b1fe6c9b82723765bb2f58c6f74fe143b3c10b2ef435302c887c07` |
| `tests/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` |
| `tests/test_recovery_log.py` | `011d0bc514693c7d551b3044d1676105504ffda6c96241fc2faf3c8cc4b43401` |
| `tests/test_release.py` | `d6291ede15269e288eae71e0a9839f5e4ddfeef111f359200e3bb19a38638950` |
| `tests/test_sessions.py` | `8178fda7b70031b3f69cd8b0979534056c7b46a181842492f3f1a556cae21c79` |
| `tests/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` |
| `tests/review_mutants_result.md` | `49d6a2c99874dc17353acd3e0718f31ad5ce01b7f7d7677d075137af6f6e7e02` |
| `probes/gate0/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` |
| `probes/gate0/results/p1_migrations.json` | `511d56ea8e6af8d7f2c82e753b38d71d3f06b671d8cc91f085be3e0226f646cf` |
| `probes/gate0/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` |

Additional governing inputs:

| File | SHA-256 and status |
| --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` — matches ratification |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` — matches ratification |

**Read:** all submitted implementation and test source, schema, package configuration, READMEs, mutant definitions and retained report, P-1 source and JSON, authority records, and the supplied fifth review. I inspected the governing authorization, commit, capture, processing, release, recovery and encryption clauses; corresponding evidence cases; and core ancestry, source-class, processor and permission semantics. I compared accepted and candidate D4/evidence texts for context.

**Not read exhaustively:** unchanged portions of the D4/evidence corpus, the architecture manual and annexes, D1/D2 texts, earlier reviews beyond the supplied account, dependency implementations, environment locks, host-check implementation, historical raw test logs, and P-1 acknowledgement ledgers. D4 0.38/evidence 1.40 were not reopened for acceptance review. Deferred components remain outside this verdict.

## 2. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.** The findings below concern implementation failures against sufficiently clear contracts.

D-150 resolves SC-I2-01 in direction, while retaining D4 0.36’s containment until successor ratification. This review does not substitute candidate 0.38’s ordinary-start-up rule.

## 3. Findings

All counterexamples below are **static trajectories**, not executed failures. Their earliest affected owner is D4 implementation.

### F-I6-01 — Blocking: Unicode-name prefixes still merge distinct scripts

**Locations:** `src/upms/lang.py:84–107,110–122,195–208,264–274,281–300`; I-12 in `src/upms/README.md`.  
**Contract:** D4 §8.3, script-boundary segmentation.

**Concrete input:** `"\U00010300\U000103A0"` — U+10300 OLD ITALIC LETTER A followed immediately by U+103A0 OLD PERSIAN SIGN A.

Both characters have Unicode category `Lo`. Their names begin with `OLD`, so `_script()` assigns both `Zzzz:OLD`. `script_runs()` therefore constructs one run. With no whitespace, `_language_runs()` returns that run unchanged. Tagging produces one span, regardless of which language the detector selects.

The repair distinguishes Bengali from Tamil and Gothic from Egyptian, but the first word of a Unicode name is not a script identity. I-12’s assertion that scripts outside the table stay distinct remains false.

**Bounded repair:** Replace the name-prefix heuristic with a complete, version-bound Unicode script classification, with an explicit common/inherited-character policy. Preserve actual distinctions throughout segmentation. Add distinct scripts sharing a name prefix to the discriminator.

The existing test and mutant demonstrate separation of the particular unlisted scripts tested; neither covers this collision.

### F-I6-02 — Blocking: recursive store initialization leaves newly created ancestors unsynchronized

**Location:** `src/upms/objectstore.py:113–129`.  
**Contract:** D4 §8.2 steps 4–6.

**Counterexample:**

1. `/data` is a durable existing directory; `/data/new` does not exist.
2. Construct `ObjectStore("/data/new/store")`.
3. `os.makedirs()` creates both `new` and `store`, then the staging and objects directories.
4. The constructor synchronizes `/data/new` and `/data/new/store`, but never `/data`.
5. Complete and acknowledge a capture.
6. A filesystem crash loses the unsynchronized `new` directory entry in `/data`.

Synchronization of descendants does not establish persistence of that ancestor’s name. The acknowledged object can become unreachable.

**Bounded repair:** Either require and verify an already provisioned parent hierarchy, creating only the store root, or establish durability of every directory entry created recursively. Handle retries after interrupted initialization too.

`test_initialization_makes_its_directories_durable` supplies an existing immediate parent and checks only that parent and the root. Its mutant discriminates those calls, not the recursive-creation case.

### F-I6-03 — Blocking: log synchronization does not repair uncertain file-name durability

**Locations:** `src/upms/recovery_log.py:206–225,251–272,315–316,340–350`.  
**Contract:** D4 §14.2, durability of both log copies before acknowledgement.

The new `sync()` repairs file-content uncertainty, but only synchronizes the file.

**Counterexample:**

1. Creating an off-site `FileLogCopy` creates its file and successfully synchronizes the file.
2. Synchronizing its parent directory fails at line 215. Construction raises, but the file remains visible.
3. Retry construction. `os.path.exists(path)` is true, so the constructor skips all initialization synchronization.
4. Construct the recovery writer and complete a permission operation. Constructor `sync()`, operation appends and decision appends synchronize the file, never its parent.
5. The operation is acknowledged.
6. A filesystem crash loses the off-site file’s still-unestablished directory entry.

The same distinction matters after `replace_from()` replaces the local log and its parent synchronization fails: a later reconciliation of equal readable prefixes calls file-only `sync()`, which does not repair the uncertain replacement’s directory entry.

**Bounded repair:** Make the copy’s durability contract include the path that makes its contents recoverable. Re-establish parent-directory durability after uncertain creation or replacement, including existing-file retries, before reporting a durable prefix.

The original complete-write/file-`fsync` restart counterexample is repaired. `RestartDurability` does not exercise failed directory synchronization during creation or replacement. Thus the acknowledgement rule remains open overall.

### F-I6-04 — Blocking: start-up containment does not close capture or release

**Locations:** `src/upms/logged.py:112,133–134,254–257,267–314`; `src/upms/capture.py:240–289,301–361`; `src/upms/authz.py:129–180`; `src/upms/release.py:89–171`.  
**Contract:** D4 0.36 §14.4’s contained scope, retained at ordinary start-up by D-150.

**Counterexample using implemented operations:**

1. A scope contains a captured event and has permission revision 1.
2. During an off-site outage, submit two different permission requests, both prepared against revision 1. Keep the owner’s `rwcm` rights in both.
3. Restart, reconcile, and call `resolve_unresolved(startup=True)`.
4. The first operation commits revision 2. The second’s revision-1 precondition fails, so the resolver records the scope in `self.contained` and returns its `contained` outcome.
5. Call `capture_direct` on that scope, or hold and commit a release of the existing event.

Neither path consults `self.contained`. Capture can process and store content; release can commit and enter `sending`. Only subsequent calls through that `LoggedOperations` object are refused.

This is not the deferred restore implementation: the submitted code and test explicitly claim the interim start-up containment.

**Bounded repair:** Enforce the resolver’s containment through the existing common admission/authorization boundary for affected capture, processing and release paths before they resume service. Preserve the contained entry and operator-visible reason. Add a discriminator that attempts capture and release after the actual resolver contains a scope.

`StartupContainment` checks another permission call only; that permits a green test while the scope remains usable elsewhere.

### F-I6-05 — Blocking: processor eligibility can be stale before the processing attempt is admitted

**Locations:** `src/upms/capture.py:78–85,246–253,268–289`.  
**Contract:** D4 §3.2; core §7.4; I-15’s current-configuration condition.

**Counterexample:**

1. Capture’s preflight reads configuration revision N, which includes `upms.lang`, and saves `eligible=True`.
2. Before `record_attempt` runs, a canonical configuration transaction commits revision N+1 excluding that processor.
3. Capture enters its fenced `record_attempt` transaction. It neither rereads eligibility nor checks the saved revision.
4. It commits a manifest naming revision N but assigning the attempt’s later `snapshot_position`.
5. It passes plaintext to `spans_for()`.

The excluded configuration can be represented by the existing `scope_config` schema and canonical transaction machinery; no future configuration-command implementation is needed to establish the stale-read trajectory. The supplied exclusion test likewise constructs a configuration revision directly, but always does so before capture’s preflight.

**Bounded repair:** Check and bind processor eligibility at the fenced processing-admission boundary alongside the manifest, rather than carrying an unchecked preflight boolean into it. Ensure invocation uses that admission consistently. Exercise exclusion committed between preflight and attempt admission.

The empty-list-at-entry counterexample is repaired. Current eligibility across this interleaving is not.

## 4. Finding dispositions

“Closed” means the bounded defect is removed by inspected source. It does not mean independent execution or qualification.

| Finding | Disposition | Assessment |
| --- | --- | --- |
| **F-I5-01** | **Closed** | Reservation enforcement precedes terminal authorization refusals. Logged admission rechecks the stored row and appends locally under the same commit lock used by nonlogged claims. Off-site I/O follows outside that lock. |
| **F-I5-02** | **Open overall** | Reconstruction now synchronizes both file contents before trusting their heads, fixing the original trajectory. File-name durability remains defective: F-I6-03. |
| **F-I5-03** | **Open** | Immediate-parent/root synchronization fixes the supplied shallow hierarchy. Recursive ancestor creation remains unsafe: F-I6-02. |
| **F-I5-04** | **Open** | The original Bengali/Tamil input is fixed, but distinct scripts sharing a name prefix still collapse: F-I6-01. |
| **F-I5-05** | **Closed** | Child revision and session-group lookup bind to the transaction tenant; release expansion binds releases and membership to that tenant’s position domain. |
| **F-I5-06** | **Open overall** | Explicit default binding and exclusion-at-entry are repaired. Eligibility can become stale before attempt admission: F-I6-05. |
| **F-I5-07** | **Closed** | Attempt and completed processing records carry M union input classes; the captured event retains its observed classes. |
| **F-I4-01** | **Closed** | The pending-identity refusal and local admission races identified in the preceding review are addressed. |
| **F-I4-02** | **Open overall** | Same-process head recovery and file-content synchronization after reconstruction are repaired; log-path durability remains open. |
| **F-I4-04** | **Open overall** | Object, shard and immediate initialization-directory repairs are present; recursively created ancestor durability remains open. |
| **F-I4-07** | **Open** | Clause processing is retained, but script classification still loses a concrete boundary. |

F-I6-04 is an additional implementation finding, not a reopening of candidate D4 0.38/evidence 1.40.

## 5. Tests and mutant evidence

Static checks established:

- **148 declared test methods**, agreeing with the reported control count.
- **31 mutant definitions**, all with uniquely occurring source anchors.
- All **31 edit digests** match the retained report.
- Every reported kill names at least one intended test among the failures.
- The source-tree digest matches the report:  
  `f553928158039340b6d1f75153506358e7ffd9f2e85dbdef06dc1191a39c076b`.

Definitions were parsed as data. No replacements were applied and no mutants were run.

### Fifth-review repair mutants

| Mutant | Does its edit undo the repair? | Discrimination and limit |
| --- | --- | --- |
| `i5_01_reservation_after_authorize` | Yes: disables the early guard and reinstates it after authorization. | The intended test supplies a terminal authorization refusal and checks that the pending identity remains unclaimed. |
| `i5_01_admission_unchecked` | Yes: removes the admission-time stored-row recheck. | The intended test commits a competing request between preparation and admission. It discriminates the recheck, not removal of the lock itself; it is a controlled sequential interleaving, not a threaded race test. |
| `i5_02_no_restart_sync` | Yes, for off-site reconstruction synchronization. | The intended test leaves complete decision bytes after a reported failure and requires off-site synchronization on reconstruction. It does not reverse local or reconciliation synchronization, or test directory durability. |
| `i5_03_no_init_sync` | Yes: skips the constructor’s directory-sync loop. | The intended test checks root and immediate-parent inode synchronization. It misses F-I6-02. |
| `i5_04_unlisted_scripts_merge` | Yes: replaces distinct fallback keys with one `Zzzz`. | Gothic/Egyptian separation discriminates it. Shared-prefix scripts remain untested. |
| `i5_05_group_any_tenant` | Yes: bypasses the group lookup’s tenant predicate. | The mixed-tenant exposure call must return a refusal. Expansion filtering and foreign-child rejection are established here by inspection, not this mutant. |
| `i5_06_no_eligibility_check` | Yes, for the invocation guard. | The intended test verifies that neither tagging entry point receives a call when eligibility was already excluded. It misses F-I6-05. |
| `i5_07_no_m_class` | Yes: removes M from processing classes. | The intended test separately checks event A and completed processing output A+M. |

### Retained earlier mutants

Each still targets the claimed defective behavior in the submitted source:

| Mutant | Static assessment |
| --- | --- |
| `i3_02_existing_not_synced` | Removes matching-object retry synchronization; intended test observes object/shard synchronization. |
| `i3_02_write_in_place` | Writes into the committed name; intended interrupted-write test detects a poisoned name. |
| `i3_03_no_runs_in_sentence` | Disables sentence-internal language segmentation; intended tests exercise its boundaries. |
| `i3_04_no_publication_check` | Skips publication assurance on replay; intended test requires recovery of the unpublished payload. |
| `i3_05_unkeyed_content_digest` | Substitutes a plaintext digest in the existing digest field; intended dump check detects it. |
| `i3_06_owner_only_capture` | Removes the current write-right check; intended revoked-write test discriminates it. |
| `i3_06_owner_only_permissions` | Removes the manage-right check; intended revoked-manage test discriminates it. |
| `i3_07_existence_only` | Substitutes existence for referent readability; tagged/tombstoned fixtures discriminate it. |
| `i3_08_unknown_state_allows` | Allows entitlement after unknown permission state; intended test requires denial. |
| `i3_08_services_are_other` | Allows service principals to match `other`; intended test rejects that. |
| `i3_09_target_scope_only` | Selects an absent target as the result scope; intended refusal-storage test exercises the failure. |
| `i3_10_quota_first` | Checks quota before ingestion identity; intended full-quota duplicate test discriminates it. |
| `i3_11_old_fallback_group` | Restores fallback for an unknown fork parent; intended test requires refusal. |
| `i3_12_owner_any_tenant` | Removes owner tenant binding; intended mixed-tenant session test discriminates it. |
| `i3_13_tag_before_manifest` | Invokes tagging before committing the attempt; intended interruption test detects ordering. |
| `i4_01_no_reservation` | Disables pending reservation enforcement; intended cross-operation claim test discriminates it. |
| `i4_02_no_reload` | Disables both uncertain-head reload sites; intended same-process retry exercises the stale head. |
| `i4_03_refusal_skips_publication` | Removes `finish()` from the refusal branch; intended full-quota replay detects the bypass. |
| `i4_04_readable_is_enough` | Replaces durability assurance with a read; intended test checks the missing synchronization. |
| `i4_05_any_principals_session` | Removes session principal/tenant predicates; intended rights assertion discriminates it. |
| `i4_06_epochs_any_tenant` | Removes scope-epoch tenant filtering; intended foreign-scope admission test discriminates it. |
| `i4_07_no_clause_rule` | Removes clause-based cuts; the evaluation set discriminates that rule’s contribution. |
| `i4_08_receipt_unhandled` | Restores unconditional revision lookup on committed receipts; intended deleted-result test detects the exception. |

**Equivalence claims:**

- **`i2_06_copy_entry`: supported within the validated representation.** Exact-key validation makes copying and rebuilding the permission entry equal in value.
- **`i3_01_validate_first`: supported for the stated malformed-pending-retry trajectory.** The refusal path reaches the committer’s reservation guard, so it cannot claim the pending reference. This is a bounded equivalence claim, not proof that arbitrary validation reorderings are equivalent.

The runner attributes failures by test name, counting both test failures and errors. The report retains neither tracebacks nor failed assertions, and does not independently bind the historical test tree with its own digest. Accordingly, this is evidence of **31 reported intended-test failures**, supported by static discrimination analysis, not 31 independently reproduced semantic kills.

### Evidence-case mapping

| Mapping | Supported bounded claim | Remaining limit |
| --- | --- | --- |
| T10(a)/(b) | One captured event, stored-result replay and changed-argument conflict | Not full concurrent/process qualification; successful capture retries may perform additional processing attempts before replay resolution. |
| T10(c) | Equal/conflicting ingestion bytes, including full-quota duplicate handling | Direct capture with null source revision only. |
| T10(d)/(f) | Same-database effect deduplication, failed-position blocking and recorded coverage effect | Synthetic effect table; no postings/search integration or worker-role qualification. |
| T10(e) | Lease exclusion and generation fencing | Two committers in one process; sequential takeover. |
| S-1/S-5 | Role restrictions, protected-column structure, selected plaintext/hash absence and sealing | Not complete process, deployment or disclosure-boundary qualification. |
| S-4 | Selected authorization cases and absent/unreadable refusal equality | Deferred correction/barrier evaluation; contained-scope admission is not tested. |
| C-1 | Inline limit, UTF-8 rejection, selected credential patterns and quota | No file-input qualification; mapped limits test checks staging count, not the whole cleanup contract. |
| RL-1(d)–(j) | Selected interruption, outage, reconciliation and write-failure paths | File stand-ins; no network deadline qualification, and directory durability remains uncovered. |
| Start-up containment | Resolver identifies containment and rejects another logged operation | Does not establish that the scope is closed across capture and release. |
| RL-1(n) | Correctly marked unrealized | Candidate ordinary-start-up semantics remain unratified. |
| T02/T63 parts | Rights transitions, fencing, waiting and position-based exposure | No real send-owner process/stream oracle; accounting and revoked-control omissions remain explicit. |
| S-7 part | Cache TTL, explicit invalidation and overlapping unwrap handling | Not complete barrier-to-worker/release integration. |
| F1-man-related tests | Manifest-before-invocation and M on completed processing output | No eligibility-change interleaving; no general tagged-input propagation qualification. |

The README appropriately labels these as partial realizations. Its containment mapping needs qualification by F-I6-04.

## 6. Retained P-1 assessment

The JSON’s migration digest matches the current schema.

It reports PostgreSQL 16.15, psycopg 3.3.8, checksums enabled, `synchronous_commit=on`, `fsync=on`, and `listen_addresses=""`. It records:

- Initial migration to version 1 and an empty rerun.
- Five interrupted migrations, all recovering at version 0 with zero UPMS schemas, then remigrating to version 1.
- Five valid process-kill rounds with **987 cumulative acknowledged requests**.
- No missing acknowledged idempotency rows or events, no result-identity or position differences, no decrypted-result differences, and increasing acknowledgement positions.
- A successful checksum check.

The probe source compares recovered results against its acknowledgement ledger. These retained observations support the README’s bounded migration-rollback and committer process-kill claims. All migration interruptions landed before commit, as disclosed.

They do **not** establish payload publication, recovery-log durability, power/node/site-loss behavior, replication, qualifying KMS recovery, full restore, post-commit migration interruption or release safety. The writer creates synthetic events through the committer, bypassing `capture_direct` and the payload store. Raw acknowledgement ledgers and full logs were not examined. The JSON binds the schema, not every implementation byte used during that historical run.

## 7. Implementation decision

**NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired, within their stated scope.**

The decision rests on concrete counterexamples:

- Distinct scripts collapse before language detection.
- Recursively created store ancestors can remain nondurable after acknowledgement.
- Log-copy reconstruction can trust file contents without establishing recoverability of their file name.
- A scope reported contained at start-up remains usable by capture and release.
- Processor eligibility can be obsolete before the processing attempt is admitted.

The decision does not depend solely on missing tests or deferred components. It does not reopen the prior bounded specification PASS for D4 0.38/evidence 1.40, ratify those candidates, or confer Gate 0, Gate 1a-core or deployment qualification.

## 8. Readings I-1 to I-15

These judgments address admissibility as concretization choices, not ratification or implementation qualification.

| Reading | Judgment | Boundary |
| --- | --- | --- |
| **I-1** | **Admissible** | Grouped sealing and the stated deletion units preserve protected-field ownership. |
| **I-2** | **Admissible** | Keyed lookup representation is compatible with protected identifiers; rotation remains owed. |
| **I-3** | **Admissible within its stated scope** | Terminal results remain distinct from pending and delivery outcomes. |
| **I-4** | **Admissible** | A separate result table and deletion unit are permitted physical choices. |
| **I-5** | **Admissible** | Generation fencing and the disclosed stalled-transaction acquisition limit are consistent. |
| **I-6** | **Admissible** | The wrapping-key reference is a representation detail. |
| **I-7** | **Admissible** | Supporting principal/session tables and append-only membership history are appropriate. |
| **I-8** | **Admissible** | Fence-time timestamps are distinguished from commit ordering. |
| **I-9** | **Admissible** | Channel/archive spellings preserve their meanings. |
| **I-10** | **Admissible for the bounded value domain** | Sorted JSON without floats is a serialization choice. |
| **I-11** | **Admissible for development only** | `LocalKeyStore` remains explicitly nonqualifying. |
| **I-12** | **Not admissible as written** | Unicode-name prefixes do not preserve all script boundaries: F-I6-01. General detector adequacy and the claimed quantization-frequency estimate are also not established by this review. |
| **I-13** | **Admissible as a cryptographic representation** | Keyed request references and digests preserve the intended representation boundary; log durability defects are separate. |
| **I-14** | **Admissible within direct capture’s implemented identity domain** | Identity-before-quota and equal/conflicting-byte handling are coherent. Non-null source revisions and deletion lifetime remain later obligations. |
| **I-15** | **Admissible as a bounded degraded-capture policy** | Keeping content with explicit `und`, no claimed processor execution and an ineligibility indication is consistent with denied processor access and unknown-language fallback. It does not authorize use of stale eligibility; F-I6-05 remains open. |

## 9. Disclosure of this review’s own work

**Material findings:** F-I6-01 through F-I6-05 above. No new empirical scientific-method result or upstream SERIOUS CHALLENGE is asserted.

**Realized results:** I reviewed the retained mutant report and P-1 JSON alongside their producing source. I produced hash comparisons, static test counts, mutant-anchor/edit-digest checks, document comparisons and Unicode character-metadata observations. I did not execute implementation code, tests, mutants, language detection, PostgreSQL, fault injection or probes. Materiality was assessed against the bound request-identity, durability, containment, authorization, processor-disclosure and provenance contracts.

**Variants:** I inspected one pinned implementation, 31 submitted mutant definitions and two stated equivalent variants. I compared two document baseline/successor pairs. I created and executed zero implementation variants and selected no empirical survivor. The author’s earlier tuning, mutation-selection history and held-out reuse are unknown; the retained package is not a complete experimental lineage.

Memory informed review discipline and disclosure only. Current authority, package identities and findings were established from repository files inspected in this turn. This final response is the review record for the owner’s stated save mechanism; I did not write it to the filesystem.

