# UPMS Sixth-Review Repairs Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`, high reasoning). This session does not expose an independently verifiable backend model identifier.  
**Harness:** Codex read-only review session; requested invocation: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 8 November 2026.  
**Protocol:** SSDP 7.2.1.  
**Decision:** **NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired.**

The reviewer is outside the stated Anthropic author family. Earlier OpenAI reviews introduce common-mode limitations; this is not independent replication of their experiments.

No tests, mutants, probes, application code or database operations were executed. No files were written, created, renamed or deleted. The final response constitutes the review record for the owner’s harness to save.

## 1. Input identity, authority and coverage

The review request was read first and its SHA-256 matched:

`workplans/active/UPMS_Review_Request_Slice_1a_Core_Sixth_Review_Repairs.md`  
`3906cfb6739477aaf98b5b27cb8f913ed3ed6d707d83ccdae3cc7896e3ba999f`

All **52 package entries matched** their requested hashes. A final recheck found no mismatches. Git HEAD was `400bbf658f167d6263693c0074383d1c9de2bb31`. Pre-existing untracked local configuration files were left untouched.

In the following tables, `W/` means `workplans/active/`, `S/` means `src/upms/`, `T/` means `tests/`, and `P/` means `probes/gate0/`.

### Governing documents and implementation

| File | SHA-256 | Match |
| --- | --- | --- |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` | Yes |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `W/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Yes |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Yes |
| `W/UPMS_Slice_1a_Core_Fifth_Review_Repairs_Astra_Review.md` | `7e6b2472e5ee8879c60c9bf8c5dcb6b705d1041f6f7066777e93e63ecf8ed9a7` | Yes |
| `S/README.md` | `c3c40d084e7c3b141d827651378f97dee83e345b57d2fc59f35283751bc863fd` | Yes |
| `S/__init__.py` | `2d564ffd8397f8fc50cfa2da4587cd73dc22efef9a37b0f892361302240cdd6f` | Yes |
| `S/authz.py` | `ed76a71bebf3639c47046b4b1529e727f7da122624edfa4a853c5024a4f060e0` | Yes |
| `S/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` | Yes |
| `S/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` | Yes |
| `S/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` | Yes |
| `S/capture.py` | `f980eba17f970403873309d8caa540396e3819cc1e0080173b3566f8fe610c93` | Yes |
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
| `S/release.py` | `a78d8a075bc84e0d7ef3d246c7d9d038cf70d26f5a3f7c35f32f3f8354fa12a4` | Yes |
| `S/sessions.py` | `ae1b52e430f08dab464c224f985843803293c2361456b5898d531b2230fe1175` | Yes |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` | Yes |

### Tests and retained results

| File | SHA-256 | Match |
| --- | --- | --- |
| `T/README.md` | `e695be2e51679833760d91ebed44a27e8bdbe62230798a522d27312d03c039ca` | Yes |
| `T/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes |
| `T/__main__.py` | `c4484069bbdc697e7a441fb0d9d21f8f45a29c29f19614cd00197b091841069b` | Yes |
| `T/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` | Yes |
| `T/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | Yes |
| `T/review_mutants.py` | `746764d69f4c5b037c15e945ec53dd2fd296d20f85d67166f6cfa1f577161fe8` | Yes |
| `T/test_authz.py` | `2ced98d822076b24ee111b70530fa5d4daa3dd26c3546aec4f4513e580467406` | Yes |
| `T/test_bcp47.py` | `a19595f58a876875aaa3f3c61c3eb7b93d73edf4536f9f60045c22169411d0fe` | Yes |
| `T/test_capture.py` | `61bdc7ba3d199d223174b13c877b83dc69ab2373fed10e012ad20e0cc67f3414` | Yes |
| `T/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` | Yes |
| `T/test_lang.py` | `a2722044395cbb2712d2ba912ddf8e125131d8b30f430ebd56e614b93889c853` | Yes |
| `T/test_logged.py` | `19c23407f2cd44a060281822665f4556e10408f65dcec96e62b931f9d0f8b863` | Yes |
| `T/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` | Yes |
| `T/test_objectstore.py` | `01dae3c9c1ba0cfb1bd0aff0dec6d9ee29b4302db001640d4997b06f634cc509` | Yes |
| `T/test_outbox.py` | `94b5e2ca7ca1ebd232de11e6af834e8b3637c79495f960a0d9cadaaf881ffc4d` | Yes |
| `T/test_recovery_log.py` | `57e234d5a2d7f5caef93ac4137b37a25fdc3a41a0667ab61c81ec4cd9a3d8f27` | Yes |
| `T/test_release.py` | `d6291ede15269e288eae71e0a9839f5e4ddfeef111f359200e3bb19a38638950` | Yes |
| `T/test_sessions.py` | `8178fda7b70031b3f69cd8b0979534056c7b46a181842492f3f1a556cae21c79` | Yes |
| `T/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` | Yes |
| `T/review_mutants_result.md` | `9b31e55b7818d089dda5d87c23a86458ec208baec4288afee87bbed05de7286f` | Yes |
| `P/p1_migrations.py` | `255bb27992a09e033f6044d1fb34d1060d5b0bb00825f655e245943dc4dd83a1` | Yes |
| `P/results/p1_migrations.json` | `511d56ea8e6af8d7f2c82e753b38d71d3f06b671d8cc91f085be3e0226f646cf` | Yes |
| `P/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` | Yes |

Two additional governing sources were consulted selectively and matched their ratification bindings:

| File | SHA-256 | Match |
| --- | --- | --- |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Yes |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Yes |

**Coverage.** I read the packaged implementation and test source, migration, implementation/test records, mutant definitions and report, P-1 source/result/index, repository rules, owner decisions, ratification record and supplied previous review. I traced request identity, log acknowledgement and reconciliation, object publication, authorization, tenant binding, release transitions, barrier waits, processor admission and language segmentation.

D4 0.36 was read selectively for the implemented contracts, principally §§3–9 and §§12–15. Core 6.26 and evidence 1.38 were consulted for the corresponding authority and evidence clauses. D4 0.38 and evidence 1.40 were compared with their accepted predecessors for relevant context; their prior specification verdict was not reopened.

**Not read exhaustively:** the remainder of the architecture/specification/evidence corpus, D1/D2 texts, annexes, earlier review records beyond the supplied previous review, dependency implementations, environment locks, host-check code, historical raw test logs and P-1 acknowledgement ledgers. Deferred components listed in `src/upms/README.md` remain outside this verdict.

The software-design and software-implementation review guidance informed the procedure. Historical memory informed review discipline only; current authority and package identities were checked against repository files.

## 2. SERIOUS CHALLENGES

**No new upstream SERIOUS CHALLENGE.** The counterexamples below are D4 implementation defects under the existing contracts. They do not require changing D1, D2 or D3.

D-150 retains D4 0.36’s start-up containment pending successor ratification. D-151 permits implementation work before Gate 0 passes. Neither decision waives the containment, tenant or release-barrier contracts.

## 3. Material findings

### F-I7-01 — Blocking: a committed release can begin sending after its scope is contained

**Location:** `src/upms/release.py:167–175`, particularly the unconditional `committed → sending` transition through `_move` at lines 75–80. Contrast the containment checks at lines 93–94 and 134–135. Containment is established at `src/upms/logged.py:254–257` and exposed through `src/upms/committer.py:379–382`.

**Contract:** D4 0.36 §14.4 closes a contained scope, including under its retained start-up rule. Under §13.2, entering `sending` grants permission to write the release.

**Concrete counterexample:**

1. Before start-up resolution, capture an event in scope S, hold a right R over S and commit its release record. R is durably `committed`.
2. Establish the unresolved, stale-precondition state exercised by `StartupContainment.test_failed_precondition_at_startup_is_contained`: a pending permission operation’s expected revision is no longer current, with the current owner still having `rwcm`.
3. Resolve at start-up. The resolver places S in the shared containment map. R remains `committed`; containment does not fence it.
4. Call `release.begin_send(committer, R)`.
5. `_move` changes R to `sending`, and `begin_send` succeeds without consulting S’s containment.

The new checks prevent capture, new holds and committing held rights. They do not close this existing committed-right path.

This finding concerns the implemented admission transition. It does not claim that the deferred send-owner process was executed.

**Evidence gap:** `tests/test_logged.py:315–345` checks capture and a new `hold` after containment. It does not create a committed right before containment and then attempt `begin_send`. The recorded containment mutant can therefore be killed while this defect remains.

**Bounded repair:** Check the durable right’s scopes against containment inside the same fenced transaction that admits `sending`, or invalidate affected unsent rights when containment is established and enforce that invalidation at admission. Preserve cancellation/cleanup paths. Add a regression extending the real resolver fixture with a pre-existing committed right; the send transition must be refused and remain unsent.

**Disposition consequence:** F-I6-04 remains **open overall**.

### F-I7-02 — Blocking: capture can commit a processing attempt across tenant boundaries

**Location:** `src/upms/capture.py:213–218`, `247–255`, `270–298` and `373–378`; `src/upms/committer.py:121–126`, `351–359` and `362–377`. The `record.home_scope` foreign key in `src/upms/db/migrations/0001_canonical.sql:209–228` does not enforce equality with `record.tenant_id`.

**Contract:** Core 6.26 §9.1 states that transactions never span tenants. Capture authorization and processing admission must respect the committing tenant.

**Concrete counterexample:**

1. Bootstrap tenants A and B in the same database, as the existing tenant tests do. B has its valid human owner PB, personal scope SB, write permission and the default `upms.lang` binding.
2. Invoke `capture_direct` with A’s committer, PB as principal, SB as scope, a fresh request ID and ordinary valid UTF-8 text.
3. `result_scope_for` sees that SB is outside A and selects A’s personal result scope. It does not reject the caller/target combination.
4. Capture’s `_authorize` checks that PB owns SB and has write permission there. Both are true. `authz.scope_rights` binds PB to SB’s tenant, but neither check binds them to **committer A**.
5. `record_attempt` runs through A’s `internal` transaction. `Txn.insert` supplies `tenant_id=A`, while the processing record supplies `home_scope=SB` and `owner=PB`.
6. The schema accepts that combination. The manifest and processing attempt commit under A, and `spans_for` receives the input.

A later KMS lookup may fail if A’s key store cannot wrap under B’s scope key. That does not undo the already committed mixed-tenant processing attempt or the processor invocation. The counterexample does not depend on shared KMS access or successful event acknowledgement.

**Evidence gap:** Existing tenant tests exercise sessions, release scopes, session grants and exposure edges. They do not submit a mutually consistent foreign principal/scope pair to the wrong tenant’s capture committer.

**Bounded repair:** Bind both the principal and target scope to the committer tenant before processing admission or staging. Enforce the binding again in the fenced admission/write path. Tenant-aware referential constraints may provide additional protection, but do not replace admission checks. A regression should assert rejection, no new manifest/processing record and no processor invocation for this cross-tenant combination.

This is a capture-path defect. It does not negate the bounded repairs to session creation and exposure lookup.

### F-I7-03 — Blocking: a barrier waits for rights created after that barrier

**Location:** `src/upms/release.py:213–232`, especially the query at lines 224–227. The function receives scopes but no fixed barrier epoch or equivalent cutoff.

**Contract:** D4 0.36 §13.2 fences older rights and waits until no **such** right is `sending` or `uncertain`. Core §9.4 likewise concerns older release rights.

**Concrete counterexample:**

1. Commit a barrier for scope S, advancing its barrier epoch from e to e+1. All rights older than that barrier have already finished or been fenced.
2. Before `wait_for_senders` checks, hold and commit a new right N at e+1 for an unaffected, currently readable item in S, then begin sending it.
3. The wait counts N because its query filters only tenant, state and scope membership.
4. New lawful sends can overlap throughout the wait interval, each respecting its own bounded write duration. Alternatively, a new right can become `uncertain`.
5. The barrier returns `barrier_deadline_failed` despite having no remaining older blocking rights.

This is an erroneous dependency on future traffic and a false barrier timeout. It does not falsely acknowledge a restriction or demonstrate disclosure.

**Evidence gap:** `tests/test_release.py:48–66` establishes that a post-barrier right can send, but finishes it before any wait. Lines 68–84 test blocking states without distinguishing pre-barrier and post-barrier rights.

**Bounded repair:** Carry the barrier’s fixed scope-epoch cutoff, or an equivalent durable identity of its blocking rights, from the committing transaction into the wait. Count only relevant older rights. Do not substitute the latest epoch at each poll, which would change the wait’s meaning under subsequent barriers. Add regressions in which an older sending/uncertain right blocks and a newer right does not.

## 4. Disposition of previous findings

“Closed” below means that the bounded counterexample is removed by the inspected source. It does not mean independently executed qualification.

| Finding | Disposition | Assessment |
| --- | --- | --- |
| **F-I6-01** | **Closed** | Unicode Script properties replace name-prefix classification. Old Italic and Old Persian no longer collapse to the same script key. Revised I-12 is admissible within its declared heuristic limits. |
| **F-I6-02** | **Closed** | Object-store construction requires an existing parent and creates only its own root/subdirectories. Root and parent synchronization is repeated on construction. The store no longer creates unsynchronized ancestor chains. |
| **F-I6-03** | **Closed** | `FileLogCopy` synchronizes its directory on every open, including an existing path; `sync` covers file and directory. Reconstruction/reconciliation no longer treats a readable file name as sufficient durability. |
| **F-I6-04** | **Open overall** | Capture, new holds and held-right commit are checked. Existing committed-right admission remains open: F-I7-01. |
| **F-I6-05** | **Closed** | Eligibility and its configuration revision are read in the fenced attempt-admission transaction; an excluded processor receives no input on the original stale-preflight trajectory. F-I7-02 is a separate tenant-binding defect. |
| **F-I5-02; F-I4-02** | **Closed** | Previously repaired head/file-content recovery is now complemented by directory durability, closing the outstanding log-path counterexample. |
| **F-I5-03; F-I4-04** | **Closed** | Object/shard durability and shallow initialization repairs remain; recursive ancestor creation is removed. Existing ancestors must be provisioned durably by their owner. |
| **F-I5-04; F-I4-07** | **Closed** | Script-property classification removes the remaining script-boundary collision; the sentence/clause rules remain. |
| **F-I5-06** | **Closed** | Both exclusion at entry and exclusion before fenced attempt admission are handled. |

The supplied previous review’s closures of F-I5-01, F-I5-05, F-I5-07 and F-I4-01 remain undisturbed by this inspection. Those are bounded closures, not a blanket claim that all identity or tenant paths are correct.

SC-I2-01’s owner-directed resolution remains subject to the stated ratification boundary. The implementation must retain 0.36’s containment meanwhile.

## 5. Mutant and regression evidence

### Identity and retained-run checks

Static inspection found:

- 36 mutant definitions and 36 retained result rows.
- Every edit anchor occurs exactly once in the current target source.
- Every recorded edit digest matches the corresponding definition.
- Every row marked killed lists its named intended test among the failing tests.
- The current source digest, computed using the runner’s path/content convention, matches the report:  
  `119ab1aed4f1f3d31c689b8a8fac59ff787c7225ccc4d068dd01e82d34aac5e4`.
- The source declares 151 test methods, consistent with the reported control count.

The retained report states that the control passed 151 tests under Python 3.12.16 and PostgreSQL 16.15, using TCP on `127.0.0.1`.

These checks establish consistency between the current definitions, source and retained report. They do **not** independently reproduce the kills. The report retains failing test names, not full assertion tracebacks, and its source digest does not independently bind the historical test tree.

### Sixth-review repair mutants

| Mutant | Does the edit undo the repair? | What the named test discriminates |
| --- | --- | --- |
| `i6_01_name_prefix_scripts` | Yes, as a representative reintroduction of name-prefix classification; it is not a literal restoration of every earlier classifier detail. | `test_scripts_are_unicode_scripts` checks proper script codes and includes the Old Italic/Old Persian case. The mutant also fails earlier code assertions, so its retained failure does not establish that execution reached the Old-script collision assertion. The explicit regression remains present in source. |
| `i6_02_recursive_store` | Yes: removes parent rejection and reinstates recursive creation. | `test_store_root_needs_an_existing_parent` requires rejection without creating the missing ancestor. |
| `i6_03_no_directory_sync_on_open` | Yes: removes unconditional directory synchronization on open. | `test_reopen_after_failed_directory_sync` expects the injected directory-sync failure to be observed, then checks recovery. The mutant can fail at that first expectation. |
| `i6_03_sync_file_only` | Yes: removes directory synchronization from `sync`. | The same test checks that synchronization covers the directory as well as the file. |
| `i6_04_containment_local_only` | Yes: disables the shared containment guard. | The named resolver test discriminates capture/new-hold rejection. It does not discriminate the pre-existing committed-right path in F-I7-01. |
| `i6_05_preflight_eligibility_only` | Yes for the admission decision: it ignores the fenced eligibility result, although the query itself remains. | The test changes configuration after preflight and requires no tagger call plus the degraded/ineligible result. |

### Retained earlier mutants

Each edit below reverses the named safeguard, and its intended test contains a relevant oracle. “Reported intended-test failure” retains the execution limitation stated above.

| Mutant | Reversed safeguard and discriminating oracle |
| --- | --- |
| `i3_02_existing_not_synced` | Removes synchronization of an existing matching object; retry test checks synchronization after failure. |
| `i3_02_write_in_place` | Writes into the committed name before completion; interruption test checks that partial bytes do not poison that name. |
| `i3_03_no_runs_in_sentence` | Bypasses within-sentence language runs; mixed-language and evaluation fixtures check resulting boundaries/tags. |
| `i3_04_no_publication_check` | Omits replay publication completion; test requires the previously unpublished payload to become available. |
| `i3_05_unkeyed_content_digest` | Restores an unkeyed content digest; test inspects stored material for the plaintext digest. |
| `i3_06_owner_only_capture` | Removes the write-right check; revoked-write test requires refusal. |
| `i3_06_owner_only_permissions` | Removes the manage-right check; revoked-manage test requires refusal. |
| `i3_07_existence_only` | Replaces readable-referent authorization with existence; unreadable-referent test requires refusal. |
| `i3_08_unknown_state_allows` | Permits unknown permission state; test requires denial before entitlement. |
| `i3_08_services_are_other` | Removes the human-principal restriction; test distinguishes service principals from tenant humans. |
| `i3_09_target_scope_only` | Removes result-scope fallback; absent-scope test requires a stored terminal refusal. |
| `i3_10_quota_first` | Charges quota before ingestion deduplication; full-quota duplicate test requires the existing event. |
| `i3_11_old_fallback_group` | Restores fallback for an unknown fork parent; session test requires refusal. |
| `i3_12_owner_any_tenant` | Removes session-owner tenant binding; test supplies another tenant’s owner. |
| `i3_13_tag_before_manifest` | Invokes tagging before attempt/manifest commit; test inspects committed admission evidence at invocation. |
| `i4_01_no_reservation` | Removes the shared pending-request reservation check; another-operation test attempts to claim that identity. |
| `i4_02_no_reload` | Removes uncertain-append head reloads; test retries after an uncertain local append. |
| `i4_03_refusal_skips_publication` | Lets the refusal/replay branch bypass publication; full-quota replay test requires publication completion. |
| `i4_04_readable_is_enough` | Substitutes readability for durability; injected-failure retry test checks synchronization. |
| `i4_05_any_principals_session` | Removes caller/tenant predicates from session-grant lookup; another-principal session test requires no grant. |
| `i4_06_epochs_any_tenant` | Removes tenant filtering from scope epochs; foreign-scope right test requires refusal. |
| `i4_07_no_clause_rule` | Removes clause-boundary processing; fixed evaluation examples discriminate that rule. |
| `i4_08_receipt_unhandled` | Assumes all committed replays contain event-result content; deleted-result test requires the surviving receipt. |
| `i5_01_reservation_after_authorize` | Moves reservation enforcement behind authorization; refused-call test attempts to claim a pending identity. |
| `i5_01_admission_unchecked` | Removes the stored-result recheck during locked log admission; racing-claim test exercises that interval. |
| `i5_02_no_restart_sync` | Omits off-site synchronization during reconstruction; restart tests inject synchronization failure. |
| `i5_03_no_init_sync` | Removes constructor directory synchronization; test checks root and parent synchronization. |
| `i5_05_group_any_tenant` | Removes tenant filtering from session-group lookup; exposure test names another tenant’s session. |
| `i5_06_no_eligibility_check` | Invokes tagging despite exclusion; test requires no processor call. |
| `i5_07_no_m_class` | Omits M from processing output classes; test checks processing-class inheritance. |

The retained report supplies an intended-test failure for each of these mutants. None is justified solely by an incidental failure elsewhere.

### Equivalence claims

- **`i2_06_copy_entry`: admissible equivalence within the validated path.** Validation requires exactly `who` and `rights`; copying that validated entry and reconstructing those fields produce equal values. This does not establish equivalence if validation is bypassed or widened.
- **`i3_01_validate_first`: admissible for the identified malformed pending-request trajectory.** The committer’s reservation check prevents the validation-refusal path from claiming the pending reference. This is not a universal claim that validation and pending-entry lookup commute under every possible future side effect.

## 6. Evidence mapping and P-1

### Tests against mapped claims

`tests/README.md` appropriately calls the mappings partial realizations. Inspection supports the following bounds:

| Mapping | Supported discrimination and limit |
| --- | --- |
| T10(a), T10(b) | Same-request replay and changed-argument conflict on implemented in-process paths; not a full multi-process concurrency qualification. |
| T10(c) | Direct-capture ingestion identity, including duplicate delivery at full quota. Session-bound capture remains absent. |
| T10(d), T10(f) | Consumer deduplication and ordered blocking using a synthetic effect table; no production indexer or worker-role qualification. |
| T10(e) | Generation fencing with two committer instances in one process; not two deployed `upmsd` processes. |
| S-1, S-5 | Selected schema grants, protected-field storage and digest checks; not deployed process/socket/credential isolation. |
| S-4 | Implemented permission, entitlement, session, tag, tombstone and archive cases. Capture’s committer/foreign-principal/foreign-scope combination is missing: F-I7-02. |
| C-1 | Inline-text limits and selected rejection paths; not file/archive ingestion or its full cleanup lifecycle. |
| RL-1(d)–(j) | Selected ordering, pending, retry, short-write and reconstruction paths with file-backed copies. No networked off-site deadline or full restore qualification. |
| D4 0.36 start-up containment | Resolver containment plus capture/new-hold rejection. Existing committed-right admission is missing: F-I7-01. Correctly not claimed as RL-1(n). |
| T02/T63 parts | Rights, fencing, state transitions, wait timeout, exposure and selected tenant/session checks. The wait lacks older/newer discrimination: F-I7-03. Sender process and release accounting remain deferred. |
| S-7 part | Cache lifetime/drop and overlapping unwrap cases; not complete lifecycle/barrier integration. |

The language evaluation set is a fixed regression set of 18 strings, supplemented by script/boundary cases. It is useful for those examples. It does not establish held-out language-switch accuracy or a quantitative frequency bound on residual nondeterminism.

The eligibility-race test deliberately inserts a changed configuration after preflight and then exercises the real admission query and invocation guard. It discriminates F-I6-05’s ordering defect. It is not a qualification of a complete concurrent scope-configuration operation.

### Retained P-1 result

The JSON binds the current migration hash. It records:

- Successful initial migration and an empty repeat-application result.
- Five interrupted migration runs, each observing version 0 and no created schemas after interruption, then successful migration to version 1.
- Five process-kill recovery rounds with 179, 202, 162, 234 and 210 acknowledgements: **987 total**.
- No reported missing acknowledged events, idempotency rows or result references; recovered result content and positions matching the acknowledgement ledger; ordered positions.
- A successful checksum check with no bad checksums.
- PostgreSQL 16.15 with `fsync` and synchronous commit enabled, checksums enabled, `wal_level=replica`, and empty `listen_addresses`.

The probe source writes and synchronizes an acknowledgement ledger, kills the PostgreSQL process, checks recovery and compares recovered results with that ledger.

This supports the probe README’s bounded migration-rollback and process-kill claims. All recorded migration interruptions landed before commit; the record does not demonstrate every migration crash boundary.

The writer uses synthetic canonical events through the committer. It does not exercise the complete capture/object-store path. The result does not establish power-loss, node-loss, site-loss, recovery-log service, mirror, KMS, release or deployment qualification. I did not inspect the historical raw acknowledgement ledger or server logs, and did not rerun the probe.

## 7. Readings I-1 to I-15

Admissibility here concerns the stated concretization. It does not excuse implementation defects or ratify deferred behavior.

| Reading | Decision | Bound |
| --- | --- | --- |
| **I-1** | **Admissible** | Grouping protected fields under their specified deletion unit preserves the stated protection boundary. |
| **I-2** | **Admissible** | A scope-keyed identifier digest can realize protected equality/uniqueness; rotation remains deferred. |
| **I-3** | **Admissible** | Stored terminal outcomes remain distinct from pending completion and delivery failures. Barrier acknowledgement must still follow its own contract. |
| **I-4** | **Admissible** | A separate result table and deletion unit are consistent with result-record semantics. |
| **I-5** | **Admissible** | Generation fencing is explicit, including the disclosed stalled-transaction takeover limit. |
| **I-6** | **Admissible** | `scope_key_ref` names the wrapping-key relationship without changing key ownership. |
| **I-7** | **Admissible** | Supporting principal/session tables and append-only group history realize required identities. |
| **I-8** | **Admissible** | Fence-time timestamps are distinguished from commit instants; positions govern order. |
| **I-9** | **Admissible** | The channel and archive-state spellings preserve their specified meanings. |
| **I-10** | **Admissible** | Sorted-key JSON without floats defines a bounded canonical argument domain. |
| **I-11** | **Admissible for development only** | The reading explicitly excludes qualifying-KMS and per-unit-erasure claims for `LocalKeyStore`. |
| **I-12** | **Admissible as revised** | Unicode Script classification removes the concrete name-prefix defect. The documented detector, clause, confidence and Chinese-script rules remain bounded heuristics, not universal segmentation accuracy or an empirically established determinism-frequency bound. |
| **I-13** | **Admissible** | Keyed request references/digests and log-carried bindings preserve request identity without retaining plaintext request IDs. |
| **I-14** | **Admissible** | Equality before quota and conflict on unequal bytes are consistent within the implemented ingestion-identity domain. |
| **I-15** | **Admissible as a bounded degraded-capture policy** | An excluded processor receives no content; capture retains explicit `und` output and reports ineligibility. This does not authorize cross-tenant admission. |

## 8. Decision and reviewer account

**NO-PASS for the Slice 1a-core implementation, increments 1 to 4 as repaired.**

The decision rests on three concrete source-level counterexamples:

1. A committed release right can enter `sending` after its scope is contained.
2. Capture can durably admit a processing attempt under tenant A using tenant B’s principal and scope.
3. A barrier wait can fail because of rights created after that barrier.

F-I6-01, F-I6-02, F-I6-03 and F-I6-05 are closed within the inspected scope. F-I6-04 remains open overall. The earlier open script, object-directory, log-directory and processor-eligibility findings listed above are closed.

The decision does not reopen the prior specification review of D4 0.38/evidence 1.40, ratify those candidates, or confer Gate 0, Gate 1a-core or deployment qualification.

**Material findings from this work:** F-I7-01 through F-I7-03. No new upstream SERIOUS CHALLENGE or empirical scientific-method result is asserted.

**Realized results:** I reviewed the author’s retained control/mutant report and P-1 JSON against their source definitions and bounded claims. I produced static hash, count, digest and source-comparison observations. I produced or ran no realized test, mutant, probe, application or database experiment. The counterexamples in this record are static trajectories, not observed executions.

**Variants evaluated:** One pinned repaired implementation; 36 mutation definitions and their reported outcomes; two claimed equivalent mutants; and contextual comparisons of D4 0.36 with 0.38 and evidence 1.38 with 1.40. No variant was applied or executed. The fixed language examples were reviewed as regression fixtures; their prior selection/tuning history was not independently established.

