# UPMS Slice 1a-core Increment 5 Second Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested execution identity: **GPT-6 Astra** (`gpt-6-astra`, high reasoning effort); the caller supplied that identity, which this review cannot independently attest.  
**Harness:** Codex, read-only shell inspection, hashing and static review. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied for independent implementation review.

This is outside-family review of Claude-authored work. It is not blind: previous OpenAI-family reviews, repair explanations and reported outcomes were available. This review supplies neither independent-family corroboration of those earlier reviews nor empirical reproduction.

## 1. Files, hashes and scope

**All 30 supplied hashes matched at entry and at the closing check.** No files were created, written, renamed or deleted. No tests or mutants were run. This response is the review record for the caller to save.

Repository HEAD: `842bf4858397bd06af34dee6e38e542f6effbc5d`, branch `upms-candidate-6-d1-formulation`. Existing untracked local files were left untouched.

Paths beginning `UPMS_` below are relative to `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` |
| `UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` |
| `src/upms/README.md` | `e010b5b68a0fe00ebaa8ecc6444c2f8db47104ed1ac0ff53ed94845507c39d93` |
| `src/upms/archive.py` | `78b3a738fb13b1d9879702c708126319d254b435980a29b4f98806a2513e97ae` |
| `src/upms/backup.py` | `53cad7171635798e6fba2af5159524225efbc7ca41c64dc03d75370f74c32f50` |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `c4ccba09d0932c7ed1a5be6644c2fe726015c94eb0133383c32c122d9abec8ff` |
| `tests/review_mutants.py` | `4c33b4eb9de7fb553014bc98f8520a52708f6a9f4895bc21b37890ee61c24656` |
| `tests/review_mutants_result_increment_5.md` | `feeb040405514fa6c2645fd7cd7153f84e384b2dc7fe6c504fb6a74bcf857920` |
| `tests/README.md` | `141365608b7429dc8cb6c8a511a1503ad56a3ad080aa89ec60f76167f891ab74` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

Additional authority and tension records inspected:

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |
| `workplans/README.md` | `762b9d45a9fd2a61757e24087f435981bf98ae700f8e9cae662211d873070dd5` |

Detailed inspection concentrated on publication, cleanup, target identity, admission, pins, validation, protection and the repair tests. Other files received focused context inspection; hashing does not imply exhaustive semantic review.

Restore steps 2–5, containment, deletion-copy completion, triggers and the separate `upms-backup` process remain outside this verdict, except for interfaces and claims this increment exposes to them.

## 2. SERIOUS CHALLENGE

### SC-I5S-01 — Medium, blocking: I-24 changes the reserve failure’s mutation boundary without accepted authority

**Owner:** D4 contract interpretation; D3 only if resolution changes its protected behavior.

**Location:** `src/upms/README.md:92` (I-24); `backup.py:1034–1057`; accepted D4 0.48 §14.5, “Staging.”

**Observation:** The accepted rule says that if staging would breach the reserve, archiving fails with `archive_failed{disk_reserve}` and no record changes. I-24 now excludes cleanup from that promise, although cleanup remains an automatic part of the same `Writer.run()` invocation. The package contains no owner acceptance of that narrower boundary.

**Concrete counterexample:** Leave two current copies from an interrupted single-copy run. Arrange insufficient headroom for the next build. `run()` first applies policy, deletes the older copy and commits its inventory transition. Only afterwards does line 1056 reject the archive attempt at the reserve. The command therefore fails at the reserve after changing records and target contents.

The previous review explicitly allowed a **separately accepted** recovery boundary. Naming cleanup “its own operation” in an implementation reading does not establish that acceptance.

**Bounded resolution:** Either preserve the accepted no-change boundary for this command, or obtain an explicit owning-contract disposition permitting cleanup to commit independently before reserve refusal, with that behavior reflected in the command and evidence contract. No general architectural impossibility is asserted.

**No new SERIOUS CHALLENGE against D1 or D2 is established.**

## 3. Findings

All trajectories below are **source-derived counterexamples, not executed experiments**.

### F-I5S-01 — High, blocking: an absence observation still becomes destructive ownership across a crash

**Location:** `backup.py:888–904`, `909–920`, `813–824`; `tests/test_backup.py:1022–1055`.

**Counterexample:**

1. On a **local** target, N is absent.
2. The writer durably records `verified`, claiming N`.partial` and N.
3. Another writer creates N.
4. The archive process dies before the move, or after the move raises `FileExistsError` but before line 919 durably withdraws N’s claim.
5. Recovery deletes both claimed names, including the other writer’s N.

The same window exists between the initial absence check and exclusive creation of the first name: a crash before claim withdrawal leaves the foreign file claimed.

This is within the requested race cases. Profile 0.55’s restriction applies to **remote** folders; it does not exclude foreign writers from local targets. The tenant’s database lock does not serialize such writers.

The new tests cover a pre-existing name and a handled move collision followed by failed cleanup. Neither kills the process while the incorrect claim remains durable.

**Bounded repair:** Distinguish an intention to create from established ownership. Cleanup must preserve a name when ownership cannot be established after interruption. Use a recovery-verifiable ownership mechanism, or report uncertain remnants without deleting them. Merely adding another claim-withdrawal path leaves the crash window.

### F-I5S-02 — High, blocking: target rebinding relocates historical copies logically without moving their bytes

**Location:** `backup.py:229–275`, `962–970`, `787–799`, `832–852`, `1163–1187`; migration `0002_backup.sql`, archive inventory fields.

**Counterexample:**

1. Target T points to directory A and has current archive N.
2. An ordinary configuration revision retains T’s ID but changes its locator to empty directory B. Validation does not forbid this.
3. `_places()` overwrites T’s historical A binding with B.
4. `protection()` still finds N by target ID and reports T effective, although B contains no archive.

A destructive sibling follows directly: leave a staged copy under T at A, rebind T to B, and place an unrelated file of its claimed name in B. `recover()` resolves the historical row through the new target and deletes B’s file.

Thus immutable `target_id` is insufficient when the ID’s physical binding remains mutable. This also invalidates the claim that preflight covers every historical place: `_places()` preserves only the last place per ID.

**Bounded repair:** Bind every copy to an immutable target incarnation/location, or reject locator/backend rebinding of an existing target identity and require a new identity. Preserve historical bindings while copies may remain. Protection and cleanup must resolve the copy’s bound location, not the latest configuration carrying the same ID.

### F-I5S-03 — High, blocking: physical alias checking remains incomplete before cleanup

**Location:** `backup.py:160–185`, `978–1021`; README I-33.

**Counterexample A — historical or non-due bind-mount alias:**

1. T1 points to A; T2 points to a bind-mounted path B for the same directory.
2. T1 has current N; T2 has the stale claimed row used in the repair’s own alias scenario.
3. Run only T2.
4. Their real paths differ, so the string-based holder check misses the alias.
5. Device/inode comparison examines only opened **due** `LocalTarget` objects. T1 is absent from that comparison.
6. Recovery through T2 deletes N.

**Counterexample B — two remote names for the same folder:** Configure two rclone names addressing the same provider folder, with the same current/stale-row arrangement. Their place tuples differ. The folder contains only this instance’s archive names, so the exclusive-folder check passes. Cleanup can delete the other target’s current copy.

The second case involves one UPMS instance and its own names. It does **not** violate the proposed exclusion of foreign writers. Therefore I-33’s assertion that exclusivity handles this limitation is false.

There is also a fail-open identification path: unsuccessful `rclone config dump` supplies no backend identity, after which a `local` remote is treated as an unrelated remote tuple.

**Bounded repair:** Apply one physical-place/ownership model to due targets and every relevant historical holder before destructive work. Resolve local device/inode identity for those holders, handle local-backed adapters consistently, and refuse ambiguous remote identity or failed identity resolution where cleanup cannot be proved safe. Unsupported aliases may be an explicit, enforced configuration restriction; a filename-pattern check cannot establish their absence.

### F-I5S-04 — High, blocking: reserve checks observe space but do not reserve it

**Location:** `archive.py:274–297`, `435–458`, `483–551`; `backup.py:1055–1089`; README I-31.

**Concrete counterexample:** A staged payload of S bytes passes `require(S)` when headroom is S plus a small margin. An ordinary concurrent recovery-log write consumes more than that margin before `_write_file()` completes. The payload write then breaches the reserve. There is no reservation or bounded writer coordinating these consumers. A later check can detect the breach, but cannot make the earlier write conform.

The README now states this residual honestly. That improves the claim’s transparency; it does not satisfy the accepted staging guarantee.

Publication has a related accounting omission: the estimate is independent of target count, and `LocalTarget.put()` has no admission check. Multiple distinct local target directories inside the data allocation are accepted. With enough targets, their accumulated copies can exceed the allocation’s reserve even when the one build passed every staging check.

**Bounded repair:** Account for concurrent allocation use and every archive-owned write that consumes the protected allocation/volume. Use an enforceable budget or equivalent bounded I/O mechanism; handle local publication explicitly. If best-effort checks are the intended guarantee, submit that weaker guarantee to the owning authority rather than treating I-31 as acceptance of it.

### F-I5S-05 — Medium, blocking: the session pin repairs expiry safety, but the two-hour build bound remains unenforced

**Location:** `archive.py:199–210`, `367–397`, `450–469`, `527–558`; README I-20; D4 0.48 §14.5 step 2.

**Counterexample:** A payload read or key export begins just before the deadline and blocks for three hours. No timeout or supervising cancellation terminates that call. The session lock remains held, so the build stays open and the future purge consumer keeps deferring beyond D4’s stated two-hour maximum.

Keeping the pin is the safe choice compared with the predecessor’s expiring protection. It closes the original **expiry-driven removal** trajectory. It does not establish bounded build lifetime.

Moreover, the exact claim “the pin lives exactly as long as its build” is too strong: it follows the database session. Loss of that session can release the lock while the Python worker is still executing a file or KMS operation. No worker-fencing mechanism is shown here.

The new test changes `expires_at`; it does not exercise a blocking call, actual cancellation or independent session loss.

**Bounded repair:** Provide bounded cancellation that terminates protected-input work before releasing protection, and define the response to loss of the pin-owning session. Alternatively, obtain an accepted change to the maximum-lifetime promise. Until then, describe the implemented property narrowly: protection persists past the timestamp **while the owning database session remains alive**.

### F-I5S-06 — Low, nonblocking: several implementation summaries still describe the predecessor

**Location:** `backup.py:52–57`; `archive.py:12–26`, `288–297`; `src/upms/README.md:116–117`.

**Counterexamples:** A reader following the module docstring is still told that profile **0.54** requires exclusivity. Another reader is told that the build aborts before its pin lapses and that the staging estimate is an upper bound, while I-20/I-31 explicitly describe a session pin and an unproven estimate.

These contradictions matter because the summaries are used to justify the repairs.

**Bounded repair:** Reconcile those summaries with the final implementation and accepted claim boundaries. Preserve frozen review and authority files.

## 4. Disposition of the previous findings

“Closed” below means the named counterexample is removed by inspected source within the stated boundary; it does not mean the tests were independently run.

| Prior finding | Disposition | Basis |
| --- | --- | --- |
| **SC-I5R-01** | **Substantially repaired as a proposal; acceptance remains open** | Profile 0.55 now contains and labels the restriction. The README corrects its earlier attribution. Listing is a useful violation detector, not proof of exclusivity; F-I5S-03 and F-I5S-06 remain. |
| **F-I5R-01** | **Open** | Persisted names repair reconstruction after handled collision/cleanup failure. Crash before withdrawal still permits foreign-name deletion: F-I5S-01. |
| **F-I5R-02** | **Partially repaired; open** | Preflight now precedes cleanup and includes historical target IDs. Mutable bindings and incomplete physical identity leave F-I5S-02/03. |
| **F-I5R-03** | **Closed for the named direct-upload trajectory** | The direct final name is claimed before transfer. Interrupted claimed remote transfers remain conservatively provider-held after verified cleanup. Ownership limitations remain under F-I5S-01/03. |
| **F-I5R-04** | **Closed for the named lifecycle trajectories** | Effectiveness uses current rows; attempt outcome/time survive transition to provider-held. Target rebinding creates a separate false-effectiveness case, F-I5S-02. |
| **F-I5R-05** | **Closed** | `cut_at` is read before snapshot export, giving a conservative wall-clock boundary for the requested racing commit. The commit-position cut remains authoritative. |
| **F-I5R-06** | **Partially repaired; open** | Per-part checks now precede the identified writes. Cleanup’s changed boundary requires disposition, and checks do not enforce reservation: SC-I5S-01 and F-I5S-04. |
| **F-I5R-07** | **Expiry counterexample repaired; broader finding remains open** | A live session pin no longer expires by timestamp. Bounded lifetime and session-loss semantics remain unresolved: F-I5S-05. |
| **F-I5R-08** | **Closed for the reported malformed-manifest failure** | Required cut/time types are checked before ordering. Missing `cut` is rejected within the candidate boundary. This is not certification of every malformed archive or semantic manifest inconsistency. |
| **F-I5R-09** | **Closed for the reported omission** | Removing a payload consistently from the manifest while retaining its database reference now fails comparison against the dump. |
| **F-I5R-10** | **Closed for currently implemented sealed result records** | The scratch helper decrypts every non-null `result_record.sealed`, counts failures and includes them in `ok`. This does not qualify future sealed record classes or restore replay. |

## 5. Profile 0.55 and claim limits

The exclusive-folder row is a reasonable **proposed operating restriction**, provided its meaning remains contractual: the owner dedicates the folder and excludes other writers. Its proposed status and the absence of conditional creation are now explicit.

Three qualifications remain:

- A listing establishes only what that adapter can presently see. The profile itself describes `drive.file` visibility as limited to files the application creates. An empty or matching listing therefore does not establish that the entire provider folder is exclusive.
- Matching this instance’s filename pattern establishes neither object ownership nor distinct physical targets. Same-instance aliases remain inside the stated binding.
- D-166 chooses Google Drive; it does not ratify this new restriction. The owner still owns acceptance and maintenance of the exclusivity assumption.

The remote foreign-writer race is appropriately stated as a claim limit under an accepted exclusivity restriction. It is not an adequate explanation for the local crash or same-instance alias counterexamples.

`snapshot_payload_units()` establishes agreement with the **supplied dump**. If a defective producer omits both an event from the dump and its payload, while adjusting the signed summaries consistently, this comparison cannot reconstruct the missing live event. That is a producer/snapshot-completeness evidence boundary, not a provider-signature attack. The strengthened check should not be described as independent proof of completeness to the live cut.

The parser also assumes this implementation’s dump representation and event-unit convention. This review did not qualify arbitrary historical schemas, malformed COPY streams, other PostgreSQL versions or future payload-bearing tables.

## 6. Evidence reviewed and decision

The committed mutant record reports **229 passing control tests**, with **46 mutants: 44 intended kills and two incidental kills**. I independently recomputed its source-tree digest:

`7e1f5c51f919c99c9dc21ceb897bbc4a46d25325db64dab8615f363e6157ba30`

It matches the record. Static enumeration also confirms 68 backup tests, including 17 in `SecondRepairs`.

This establishes source applicability and the presence of the reported tests. It does not reproduce their outcomes. The two incidental kills remain incidental; none of these counts establishes coverage of the counterexamples above.

P-14 is recorded provider evidence for direct uploads, immediate visibility and one interruption point. Its later section records the owner’s web-view observation and cleanup. It does not qualify this writer’s partial-name/move sequence, corpus-scale archives, all interruption points or provider erasure. The package correctly leaves P-13 and relevant qualification work outstanding.

**Decision: NO-PASS for increment 5 within its stated scope.**

The decision does not depend solely on unresolved proposal acceptance or missing qualification. **F-I5S-01 supplies a concrete local crash trajectory that deletes another writer’s file. F-I5S-02 supplies an ordinary configuration trajectory that mislocates historical copies and overstates protection.** F-I5S-03 provides additional destructive alias paths.

The next repair should address the shared ownership problem: a copy must remain bound to its physical target and to evidence supporting deletion of particular objects. Further lifecycle labels or exception handlers alone will not close that problem.

This verdict neither ratifies profile 0.55 nor passes Gate 0, deployment, complete restore or deletion qualification.

## 7. Disclosures for this review

**Material findings.** SC-I5S-01 and F-I5S-01 through F-I5S-05 are material authority, correctness or resource/lifetime findings. F-I5S-06 is documentation debt. No new scientific or numerical-method defect was established.

**Realized results.** I produced no backup, restore, test or mutant execution results. I reviewed the committed test/mutant result summary and P-14’s realized-result record, and produced this review evidence. My executed checks were read-only hashes, source enumeration and inspection. I did not inspect raw test execution logs, reproduce the provider probe, inspect credentials, run PostgreSQL, or exercise process kills, concurrent disk consumption, bind mounts or provider aliases. Materiality was assessed against preservation of unrelated files, truthful protection, reserve behavior and the accepted build/restore contracts.

**Variants.** I reviewed one current implementation package and compared it with two prior review records and the documented profile predecessor/change map. I evaluated multiple source-level failure trajectories, including initial versus final-name collisions and path, inode and remote-name aliases; none was executed or selected as an empirical result. I reviewed a record of 46 mutants and the author’s account of an earlier run followed by test refinement. The full earlier execution/selection history was not reconstructed, so 46 is the current recorded mutant set, not a claim about total historical trials. No held-out evaluation was performed.

**Recorded-tension search beyond the previous increment reviews.** I freshly searched local `workplans/` and `history/` by current D1/D2 filenames and revisions, predecessor references and finding identifiers; inspected the two ratifications, D1 1.22 review, core/D2 6.25 review, historical findings-closure ledger, index and semantic-evolution entries; and looked for repository-native issue/tension files and a PEM discovery root. No external issue tracker, original owner conversation or external integration repository was searched.

The records retain:

| Binding / record | Recorded entries and asserter |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Codex AI review: low, nonblocking historical-predecessor label. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2 — F625-01** | Codex AI review: grouped unit cell omits model tokens for `X_mod`. D-135 records it as editorial debt; the current ratification carries it. |
| **Earlier D1/D3 transfer chain — TE-R11, TE-R17, V4-12, V4-15** | The Astra/Codex closure ledger records them open: type-specific propagation, transferred obligations, terminal-warrant scope and SSDS vocabulary. Its bindings concern D1 1.20/core 6.25 and their predecessors. This review does not establish their closure under D1 1.22/core 6.29. |
| **Earlier D3 review chain — R-19, R-20** | The same ledger records incomplete whole-finding disposition of wording/contract subitems and simplification recommendations. No blanket closure is inferred. |
| **Retrieval evidence chain — F621-01** | The ledger records an open T148/T167 resource-outcome qualification; the 6.25 ratification preserves it. Its later full disposition was not reconstructed here. |
| **SC-P6-01** | The 6.25 review records an answer at proposed D2/D3 design level; its ratification records the accepted-current answer while retaining downstream operational obligations. This is not runtime qualification. |

These entries constrain broader claims; this review makes no universal D1/D2 closure claim. No additional recorded tension found in this bounded search changes the concrete backup verdict above. Account identity was not treated as proof of the human or agent behind a record; asserters above follow the records’ own attribution.

Memory supplied review-discipline guidance only. All package identities and current authority relied upon for this verdict were checked against repository files in this turn.

