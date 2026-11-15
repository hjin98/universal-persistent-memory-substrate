# UPMS Slice 1a-core Increment 5 Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested execution identity: **GPT-6 Astra**, `gpt-6-astra`, high reasoning effort; the caller supplied that identity, which this review cannot independently attest.  
**Harness:** Codex; read-only shell inspection, hashing and static source review. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-implementation review workflow applied.

This is outside-family review of Claude-authored repairs. It is not blind: the repair explanations, prior OpenAI-family review and reported test outcomes were available.

## 1. Files, hashes and scope

**All 26 supplied hashes matched at entry and at the closing check.** No files were written, created, renamed or deleted. No tests or mutants were executed. This response is the review record for the caller to save.

Repository HEAD: `23c56173cb8b094ea4be8d764dd7d946001d72f3`, branch `upms-candidate-6-d1-formulation`.

Paths beginning `UPMS_` in the following tables are relative to `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` | `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c` |
| `UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `src/upms/README.md` | `372dd235e262e29b82f8078b20cc47a24711dc3ec6352b7294f80624c758c273` |
| `src/upms/archive.py` | `eeaaffac933f2dcbc685d2de609682148a7d61041fc649fb5713546ba5818738` |
| `src/upms/backup.py` | `7c048898f7bd00c5f552219c09e36f71aaedb66f9264e5280f57b5819a3fa9de` |
| `src/upms/db/migrations/0002_backup.sql` | `6dfd474f9548851cec4bda747474be1a308b924851011d1265b611e49fd14420` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `f8dfb81058c7a26f57a624cc9385202ff955be798d4bd742021b030645bf5cdf` |
| `tests/review_mutants.py` | `e25c893e7bef3e2c147f0bb94c6d96806c04e541fad0acc29972a2d339eb8acd` |
| `tests/review_mutants_result_increment_5.md` | `b8553fe73474853855bd53b4ac2a19988e94c7b7df61f4d2cfb1d177d23388cc` |
| `tests/README.md` | `8b736f7b0922fdef64d4834640757675ed6ec3bc75c686836216a06e91e214a6` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

I independently recomputed the mutant runner’s source-tree digest using its documented path-and-byte hashing procedure:

`9c6a8450d38ca58b70a2bb9f9f4bd4efa3789012283b2470d160e5eb40d38984`

It matches the committed result record. That establishes source applicability, not independent reproduction of its outcomes.

Additional authority and tension records inspected:

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |
| `workplans/README.md` | `78fe2b19c56c70654ec4f4342b841edc5af1eca6215f506a6ed6b6bd1a57b9da` |

Detailed review covered the repaired archive, publication, recovery, inventory, protection and test paths. Context and authority files received focused inspection; hashing does not imply exhaustive semantic review.

Restore steps 2–5, containment, deletion-copy completion, triggers and the separate `upms-backup` process remain outside this verdict, except for contracts this increment exposes to them.

## 2. SERIOUS CHALLENGE

### SC-I5R-01 — High, blocking: I-21 introduces an unsupported operating precondition

**Owner:** D4 contract interpretation; escalate to D3 if resolving it changes the target or failure model.

**Location:** `src/upms/README.md:89`; `backup.py:52–57`, `655–675`; profile 0.54 §3.5, lines 75–88; accepted D4 0.48 §14.5, “Targets.”

**Observation:** The implementation says profile 0.54 §3.5 requires a remote folder exclusive to this instance. **That section contains no such requirement.** The profile is also expressly unratified. Accepted D4 prohibits writing over or renaming onto an existing name without this qualification.

**Counterexample:** An owner configures an otherwise conforming remote folder also used by another writer. The implementation accepts it. Its correctness argument then excludes that writer, although the accepted contract and cited profile never established the exclusion. A per-tenant database lock does not establish remote namespace exclusivity.

The added `--ignore-existing` is useful defensive behavior, but it does not itself establish ownership of a destination or authorize cleanup of it. F-I5R-01 below demonstrates an ownership failure even with no concurrent foreign writer.

**Bounded resolution:** Correct the attribution and establish the required invariant through the implementation, or submit the exclusive-folder restriction as an explicit contract/profile proposal with its enforcement or verification limits. Do not treat the README reading as accepted authority. This review establishes no impossibility of satisfying the accepted contract.

**No new Serious Challenge against accepted D1 or D2 is established.** The remaining findings concern D4 concretization and evidence.

## 3. Findings

All counterexamples below are **source-derived trajectories, not executed experiments**. “Blocking” means blocking PASS for this increment.

### F-I5R-01 — High, blocking: collision ownership is lost when cleanup fails or the process dies

**Location:** `backup.py:774–792`, `803–815`, `845–880`, `885–893`.

**Counterexample:**

1. Final name N already exists and belongs to someone else; N`.partial` is free.
2. Publication creates and verifies N`.partial`.
3. The move encounters N and raises `FileExistsError`.
4. `_abandon()` correctly initially receives only the owned partial name.
5. Deleting that partial fails. The row becomes `failed`, `may_exist=True`, `failure=name_exists`.
6. Next recovery reconstructs both N`.partial` **and N** for every failed row. It ignores the collision distinction and deletes N.

Thus the repair’s statement “a name found taken is never deleted” is false. The failure reason is not even selected by `copies()`.

There is another crash window: after recording `staged`, a put encounters an existing partial name, but the process dies before recording `failed{name_exists}`. Recovery treats the pre-existing partial as owned.

**Bounded repair:** Preserve crash-recoverable ownership separately for each possible name, and never infer ownership solely from an attempted publication or lifecycle state. Recovery must retain the exclusion of a colliding name across failures and restarts. Where ownership cannot be established, preserve the object and report uncertainty.

### F-I5R-02 — High, blocking: alias detection occurs after destructive recovery and covers only due targets

**Location:** `backup.py:160–165`, `628–629`, `934–946`; `tests/test_backup.py:734–759`.

**Counterexample:** Use the expressly requested configuration-written-past-validation case. T1 and T2 name the same directory. T1 has current archive A; T2 has a stale `verified` row for A left by the predecessor’s failed publication.

Run only T2, or order T2 first:

1. The `places` dictionary is initially empty.
2. T2 is admitted.
3. `recover(T2)` deletes A.
4. T1 is either outside the due list or detected as an alias only afterwards.

T1’s recorded current archive is gone. The new test introduces a fresh alias with no stale publication state, so it does not discriminate this trajectory.

Remote identity has an additional limitation: two rclone remote names for one folder, or a local target and an rclone `local` target for that directory, receive different place tuples.

**Bounded repair:** Complete target-identity and ownership preflight before any recovery or publication. Account for all relevant configured and historical copy owners, not only targets selected for this run. Refuse ambiguous cleanup. Resolve or explicitly reject unsupported cross-adapter aliases.

### F-I5R-03 — High, blocking: an interrupted direct upload becomes falsely absent

**Location:** `backup.py:787–792`, `803–807`, `845–861`; repair tests `test_05_a_failed_direct_upload_is_cleaned_up_or_kept_listed` and `test_05_an_interrupted_remote_copy_becomes_provider_held`.

**Counterexample:**

1. A target has `can_move=False`.
2. Publication records `staged`, `may_exist=True`, then uploads directly to N.
3. Kill the process after upload and before the `verified` record—for example at `archive.after_partial`.
4. Recovery examines **only N`.partial`** for a staged row.
5. It finds nothing. Because the row is neither verified nor failed, `ever_present=False`.
6. It records `failed`, `may_exist=False`.

N remains on the target indefinitely, outside retry cleanup and accurate copy accounting. The direct-upload repair test reaches the exception handler and creates a failed row; it does not cover this staged crash.

Similarly, a staged remote attempt whose current listing is empty can have left provider-held bytes. An empty listing does not prove that no bytes were ever received.

**Bounded repair:** Persist the publication mode and possible owned names before transfer, reconcile the direct final name after interruption, and preserve remote residual uncertainty whenever transfer may have reached the provider. Coordinate this with F-I5R-01; simply adding every final name to cleanup would expand unauthorized deletion.

### F-I5R-04 — High, blocking: protection status still counts historical success and hides failed remote attempts

**Location:** `backup.py:1065–1086`; `_remove_owned()` at `787–792`.

**Counterexamples:**

- After the sole current copy transitions to `unreachable`, `removed` or `provider_held`, `last_success` still exists. The target remains `"effective": True` because line 1078 uses historical success. The newest-off-machine calculation is repaired, but the target’s effective-protection field contradicts it.
- A remote upload fails verification and cleanup succeeds. `_remove_owned()` records `provider_held` with a failure reason and no `current_at`. `protection()` includes attempts only when state is `failed` or `current_at` exists. This failed attempt disappears. With an earlier successful archive, status reports that earlier success as the latest attempt and omits `last_attempt_failed`.

The second trajectory is ordinary handled failure, not an exceptional crash window.

**Bounded repair:** Derive effective protection from eligible current copies. Preserve attempt outcome and time independently of the copy’s retention lifecycle, so moving a failed attempt to `provider_held` cannot erase its failure from status. Extend the existing repair test to assert `effective` and the remote-failure warning.

### F-I5R-05 — Medium, blocking: `cut_at` is measured after the snapshot it describes

**Location:** `archive.py:399–403`; `backup.py:1121–1127`.

**Counterexample:** The exported snapshot is established at 03:00. The archive process is delayed before its next query. An ordinary capture commits at 03:02. At 03:05 the writer reads the old snapshot’s `last_position` alongside live `clock_timestamp()`.

The archive excludes that capture but records `cut_at=03:05`; protection says everything committed after 03:05 may be lost. The missing 03:02 capture precedes the advertised loss boundary.

Changing publication time to a later query’s wall-clock time narrows the old error but does not eliminate it.

**Bounded repair:** Bind a conservative time boundary to snapshot acquisition, while retaining the exact commit-position cut as authoritative. Do not label a later wall-clock observation as the snapshot time. Add an interleaving between snapshot export and the subsequent cut query.

### F-I5R-06 — High, blocking: admission still permits record changes before reserve failure and does not enforce writing bounds

**Location:** `backup.py:930–945`, `957–967`; `archive.py:280–289`, `358`, `412–436`, `458–518`; README I-31.

**Counterexamples:**

1. Seed two current copies from an interrupted run, with the target outside the data directory. Set allocation headroom just above the initial estimate. Initial admission passes. Recovery deletes the old copy and writes inventory/log records. Those records consume allocation and enlarge the next estimate. `build()` then repeats admission and fails `disk_reserve`. **Records and target files have already changed.**
2. After initial admission, concurrent legitimate work enlarges the recovery log. The build writes its later prefix at line 464 without reserving its actual size. It checks `require(0)` only later, after the write. The reserve can already have been breached.

The implementation does not check “before each staged part” as I-31 claims. Database checks occur after dumps; payload checks occur after groups of 256 writes; key, log and configuration writes have no immediate admission checks. Compression/encryption also write without a reserved output budget.

Moreover, `3 * parts` is an estimate based on mutable inputs, not a demonstrated upper bound including all framing and file overhead.

**Bounded repair:** Admit and account for the complete operation before its mutations, including recovery bookkeeping, or give recovery a separately accepted boundary. Enforce a reserved byte budget before and during writes, with concurrent allocation consumption accounted for. Correct I-31 until the implementation supports its claim.

### F-I5R-07 — Medium, blocking: the deadline bounds `pg_dump`, but not the build lifetime

**Location:** `archive.py:195–202`, `356–379`, `425–445`, `488–520`; migration `0002_backup.sql`, archive-pin comments.

**Counterexample:** A payload read/write or key export begins before the deadline and blocks beyond the pin’s expiry. No watchdog or timeout bounds it. For fewer than 256 payloads, no deadline check occurs inside that loop at all.

At expiry, `pinned()` returns false while the build is still open and may still require payloads or keys. A purge implementation following this helper can remove them. A later deadline check may reject publication, but it does not establish the advertised invariant that a lapsed pin belongs only to a finished or crashed build.

Compression and encryption likewise can continue beyond the stated lifetime, although their data dependencies differ.

**Bounded repair:** Couple pin protection to the actual worker lifetime, with bounded cancellation or another mechanism that cannot release protection while the worker still reads protected inputs. Preserve tenant-wide semantics and the corrected diagnostic cut. A timeout on `pg_dump` alone is insufficient.

### F-I5R-08 — Medium, blocking: malformed candidate metadata can still abort discovery

**Location:** `archive.py:658–688`; `backup.py:1009–1027`.

**Counterexample:** Take a test-only re-signed archive with correct identities, parts, digests, payload list and encrypted keys, but remove the manifest’s `cut`.

`validate()` accepts it. After leaving the candidate’s exception handler, discovery evaluates:

```python
key = (v.manifest["cut"], v.manifest["created_at"])
```

This raises `KeyError` and aborts the scan instead of rejecting that candidate and offering an older valid archive. Invalid types can similarly fail candidate comparison.

The impossible-name-date counterexample is repaired. The broader claim that every candidate’s failure is isolated is not.

**Bounded repair:** Validate the complete required manifest schema, including cut, times and closure, before returning `Validated`. Keep candidate interpretation and ordering inside the candidate failure boundary. Use deliberate rejection codes rather than letting malformed metadata escape.

### F-I5R-09 — Medium, blocking: payload completeness is checked against another self-description, not the snapshot

**Location:** `archive.py:680–685`; `archive.py:724–733`; `tests/test_backup.py`, `test_11_a_missing_payload_member_is_refused`.

**Counterexample:** Start with a database snapshot referencing three payloads. In a test-only re-signed archive:

- remove one payload member and its `parts` entry;
- remove its unit from `payload_units`;
- change `payloads` to two;
- leave the database dump unchanged.

All new set/count checks pass. Discovery accepts and can offer the archive. Only the separate scratch database check discovers the missing database-referenced object.

This is a producer/validator negative fixture, not a claim that a provider can forge the signature.

**Bounded repair:** Establish agreement between required payload references in the database snapshot and the actual archive set before treating discovery validation as complete. The added list is useful, but two agreeing manifest fields do not establish snapshot completeness. Extend the negative fixture to omit the object consistently from all manifest summaries.

### F-I5R-10 — Medium, nonblocking evidence limitation: payload decryption does not establish protected-database recoverability

**Location:** `archive.py:724–760`, `772–776`; `tests/test_backup.py:184–193` and `test_12_a_wrong_scope_key_fails_the_test_restore`.

**Counterexample:** An archived scope key has the correct reference but the wrong value, and that scope protects sealed result records without a live event payload. The new loop decrypts event payloads only. Scope-key coverage checks presence, not value. Counts and ciphertext digests can match, while those protected database records cannot be opened.

The new wrong-key test changes every scope key in a fixture containing payloads, so it correctly catches that fixture but does not distinguish this case. The older test still named `test_payloads_decrypt_with_the_archived_keys` itself checks only references and ciphertext integrity; actual decryption now occurs in the scratch helper.

**Bounded repair:** Add representative protected database fields and a wrong-key fixture whose affected scope has no event payload. Compare decrypted synthetic values with retained expectations. Until then, claim payload-key usability and key-reference coverage, not complete protected-record recoverability.

## 4. Disposition of F-I5B-01 to F-I5B-12

“Closed” below means the particular defect is removed by static inspection, not runtime qualification.

| Prior finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5B-01** | **Partially repaired; remains open** | Normal local alias rejection improves safety. Collision ownership and preflight/recovery ordering remain unsafe: F-I5R-01, F-I5R-02. |
| **F-I5B-02** | **Partially repaired; remains open** | `Writer.run()` now serializes same-tenant runs across recovery, build, publication and policy deletion. Remote namespace authority is unresolved: SC-I5R-01. |
| **F-I5B-03** | **Closed for the identified staging-key defect** | The key bundle is encrypted in memory before its first write. Later compression intermediates contain the encrypted key part. Process-kill behavior was not executed. |
| **F-I5B-04** | **Closed for the activation-before-delivery defect** | Offering a kit does not activate its recovery key. Activation requires the kit-derived code. A pre-activation crash retains the earlier configuration; a post-activation crash follows delivery and confirmation. External custody and the future CLI remain unqualified. |
| **F-I5B-05** | **Partially repaired; remains open** | Handled failed uploads can retain `may_exist` and retry. Direct-upload crashes and collision cleanup remain incorrect: F-I5R-01, F-I5R-03. |
| **F-I5B-06** | **Partially repaired; remains open** | Current-only newest selection, declared-only wording and closure in archive summaries improve the projection. Effective status, failed-attempt history and exact loss-time binding remain wrong: F-I5R-04, F-I5R-05. |
| **F-I5B-07** | **Partially repaired; remains open** | Initial admission now considers allocation and precedes recovery. Subsequent admission and unbounded writes still violate the contract: F-I5R-06. |
| **F-I5B-08** | **Partially repaired; remains open** | Snapshot cut recording and tenant-wide pin semantics are corrected; `pg_dump` has a timeout. Other build work can outlive the pin: F-I5R-07. |
| **F-I5B-09** | **Closed for the reported defect** | Closure variants reject extra fields and malformed positions. Immutable copy metadata is checked against the row during preparation, before operation logging. |
| **F-I5B-10** | **Original date case closed; broader isolation remains open** | Impossible dates become unusable hints without aborting sorting. Manifest interpretation can still abort discovery: F-I5R-08. |
| **F-I5B-11** | **Partially repaired; remains open** | The original inconsistent missing-member fixture is rejected. Snapshot-to-payload completeness remains unestablished: F-I5R-09. |
| **F-I5B-12** | **Payload defect closed; residual evidence limitation** | The scratch helper now unwraps data keys and decrypts payloads, and the wrong-key fixture discriminates this. Protected database fields remain outside that oracle: F-I5R-10. |

The archive advisory-lock key uses a different namespace from the committer lease key. Within the inspected `Writer.run()` path, transfers do not hold the canonical commit lock, and the new lock closes the prior two-run recovery/publication interleaving. `publish()` and `recover()` themselves rely on their caller holding that lock; they do not acquire or assert it.

The confirmation code is derived from the recovery private key and is adequate as an explicit acknowledgment mechanism for the scoped repair. It is not evidence that a durable external copy was actually stored; that remains the owner-facing custody workflow.

`TRANSITIONS` supplies useful lifecycle constraints, but lifecycle state alone cannot represent both transfer ownership and attempt outcome. F-I5R-01, F-I5R-03 and F-I5R-04 arise precisely where those meanings are reconstructed from state.

I-32’s in-place migration correction is explicitly conditioned on no deployed database existing. I found no additional migration blocker within that stated condition; an already migrated development database still requires deliberate reconciliation with the changed migration digest.

## 5. Decision

**NO-PASS for increment 5 within its stated scope.**

A sufficient counterexample is F-I5R-03: interrupt a direct upload after bytes reach its final name but before verification is recorded. Recovery searches only the partial name and records the copy as absent while the final archive remains.

Independently, F-I5R-01 permits deletion of a pre-existing final name after collision cleanup fails. Neither counterexample depends on deferred restore, containment, triggers or deletion-completion implementation.

The encrypted key part, two-phase activation, closure validation and payload decryption are substantial repairs. They do not close the remaining publication, inventory, protection, resource, lifetime and discovery obligations.

## 6. Evidence and review disclosures

**Material findings.** SC-I5R-01 and F-I5R-01 through F-I5R-10 are this review’s findings. Their materiality is loss or unauthorized removal of archive bytes, inaccurate copy/protection statements, violation of resource or pin contracts, acceptance or selection failure during discovery, or overstatement of recoverability evidence. No new scientific or numerical result was produced.

**Realized results.** I reviewed the author’s committed realized-result summary: 212 passing control tests and 32 mutants reported killed by intended tests. I inspected the mutant definitions, classifier, relevant test oracles and matching source-tree digest. I did not reproduce those outcomes or inspect complete raw per-run execution logs. The four earlier survivors and their reworking are author-reported history, not independently reconstructed results.

The reported kills demonstrate discrimination against those edits. They do not cover the combinations identified here: collision plus cleanup failure, direct upload plus interruption before verification, recovery mutation plus later admission failure, or consistently omitted payload metadata.

**Coverage limits.** No live PostgreSQL, rclone provider, process-kill, power-loss, slow-I/O or concurrency experiment was run. No operational qualification is claimed. Record-for-record restored equality, protected-database decryption, whole-instance recovery-key scanning, configuration re-authentication and the deferred restore/process boundaries remain unqualified.

**Variants.** Yes: documentary comparison included the predecessor’s recorded behavior and this repaired candidate, plus inspection of 32 final mutant definitions and their reported outcomes. I authored and executed zero code variants and selected no implementation from experiments. Counterexample trajectories were reasoned about, not materialized. Earlier author trial history beyond the supplied account is unknown; no held-out evaluation or independence claim is made for it.

**Tension search beyond the previous review.** I freshly searched local `workplans/` and `history/` for current D1/D2 owner names and paths, D1 1.20–1.22 and D2 1.7–1.11 references, and recorded identifiers including F-D122-01, F625-01, SC-P6-01, TE-R11, TE-R17, V4-12 and V4-15. Focused reading covered current ratifications, D1 §§9 and 13–16, D2’s scope and §14, the named reviews, the findings ledger and semantic-history/index entries.

The material recorded statuses found were:

| Record and binding | Recorded asserter and status | Consequence here |
| --- | --- | --- |
| **F-D122-01**, D1 1.22 §0.1 | Codex AI review: nonblocking predecessor-label defect. Owner ratification, recorded by Claude, carries it to the next revision. | Still carried; not silently repaired or closed here. |
| **F625-01**, D2 1.11 §2 | Codex AI review: nonblocking unit-cell defect. Owner D-135, recorded by Claude, accepts editorial debt. | Still carried; no numerical method is qualified by this backup review. |
| **SC-P6-01**, predecessor context-allocation contracts | Claude-origin challenge, sustained by Codex; the 6.25 review records a proposed design-level answer. Subsequent owner ratification records accepted replacement authority while retaining operational qualification limits. | Historical challenge and later status remain distinct; this review adds no runtime closure. |
| **TE-R11, TE-R17, V4-12**, D1/D3 propagation and terminal-warrant scope | Codex findings ledger: open. Owner D-148, recorded by Claude: explicitly deferred, with reopening before reliance. | Remain deferred, not closed; no such capability is relied on here. |
| **V4-15**, SSDS exchange semantics | Codex findings ledger: open. Owner D-149, recorded by Claude: deferred to the integrating slice. | No accepted exchange mapping is claimed here. |

D1’s remaining adequacy questions and D2’s measurement/calibration questions remain open as their owners state. I found no additional unraised tension in the inspected local records that changes this bounded backup verdict. This was a targeted search, not an exhaustive rereview of all historical candidates.

Native issue trackers and original owner conversations were not accessed. Native account identity therefore was not established; the attributions above are those stated in the records. General review-boundary guidance was consulted from memory, but current authority and defect conclusions were checked against repository files.

This record is technical review evidence. It does not ratify a contract restriction, accept the implementation, pass Gate 0, or authorize deployment.

