# UPMS Slice 1a-core Increment 5 Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested model: **GPT-6 Astra** (`gpt-6-astra`); the caller supplied that execution identity, which this review cannot independently attest.  
**Harness:** Codex, read-only shell inspection, hashing and static source review. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied for independent implementation review.

This is outside-family review of Claude-authored work. It is not blind: the request, implementation readings and earlier OpenAI-family review records were available. Shared-family and anchoring limitations remain.

## 1. Files, hashes and review boundary

All **27 supplied hashes matched at entry**. At the closing check, 26 still matched; `tests/test_backup.py` had changed externally. I made no file changes and ran no tests.

Repository HEAD: `14b57e05b9915e64b7fb6ca6f504d900bcaaae69`, branch `upms-candidate-6-d1-formulation`.

### Supplied package

Paths beginning `UPMS_` below are relative to `workplans/active/`.

| File | Supplied and entry-verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` | `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c` |
| `UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `src/upms/README.md` | `d636455260fa72e228d21c68ba6cea6761f6b8fa7a93dfef21fee921cc4c0c17` |
| `src/upms/archive.py` | `5b01f83ad8d4be6d82f722e514f9e9abdb8b68f5e26b80dd4794785e07004f67` |
| `src/upms/backup.py` | `c66a84f1d4f8fece1f7c6e5154125e7558bfcada9ef04e802017f1f39450f210` |
| `src/upms/db/migrations/0002_backup.sql` | `97806eae47b48aa493707230bb959f25010f63c78ba07ee3b3796bddf64d18d0` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `tests/test_backup.py` | `2b43d12e4a3676fc74441f59d7fcaba8d6401761986ce9859f8ce4189f2b60d6` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `tests/README.md` | `74c3c709f5efcf061575b74e2c8480f77f781bf2753dca5c5af51bfe95592af2` |
| `tests/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

**Test-file drift.** The closing working-tree hash was `324734e29c3e082916046590641947c7343411c0f7d0c082d69cb281d093cc01`. The supplied version remains recoverable from `HEAD:tests/test_backup.py`, whose hash matches the request. The observed change adds `base64` and expands the recovery-private-key scan to additional text encodings. It does not repair the findings below. Test references use function names to disambiguate the four-line shift. Neither version was executed here.

### Additional authority and tension records inspected

Paths are relative to `workplans/active/`, except the final two rows.

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |
| `workplans/README.md` | `d4bf2498a0f36c3daf0c16b0ad5e374171af681ede1f728554233bb7731da696` |

The new implementation modules and backup tests received detailed static review. Context modules, schemas and governing documents received focused inspection of the affected paths and contracts. Hashing a complete file does not imply exhaustive semantic review of every unrelated section.

## 2. SERIOUS CHALLENGE

**None newly established against accepted D1, D2 or D3 authority.** The counterexamples below violate coherent accepted contracts and route to D4 implementation.

In particular, I-21 cannot replace “never overwrite” with a collision-probability argument, and I-20 cannot replace a bounded, protected build with an independently expiring pin. If those weakenings are intended product behavior, they require a separately reviewed specification revision; this review does not accept them as readings.

## 3. Findings

These are source-derived counterexample trajectories, **not observed test executions**. “Blocking” means blocking PASS for this increment, not a claim about deployed incidents.

### F-I5B-01 — High, blocking: recovery can delete another target’s recorded current archive

**Location:** `backup.py:185–187`, `619–634`, `661–690`; migration `0002_backup.sql:57–58`.

**Contract:** D4 §14.5 publication, recovery and copy ownership; I-21 and I-22.

**Counterexample:**

1. Configure distinct target IDs T1 and T2 with the same local directory. Validation rejects duplicate IDs, but accepts this configuration.
2. A single run builds archive A and publishes it to T1. A is recorded `current`.
3. Publication to T2 writes A’s `.partial`, verifies it and records T2’s copy `verified`.
4. Moving onto A’s existing final name raises `FileExistsError`. The handler catches only `UpmsError`, leaving T2’s row `verified`.
5. On the next run, recovery for T2 deletes both names belonging to that row—including A’s final name, which is T1’s recorded current archive.
6. A crash before another publication leaves no complete archive in the directory, although T1 still records A as current.

This needs neither a random collision nor concurrent execution.

**Bounded repair:** Establish physical target ownership and reject or safely unify aliases. Cleanup must distinguish objects this publication created from pre-existing names; a name collision must never grant deletion authority over the existing object. Exercise the whole publication/recovery path with two accepted locators naming one directory.

### F-I5B-02 — High, blocking: publication and recovery lack lifecycle exclusion

**Location:** `backup.py:619–655`, `661–705`; `logged.py:117–120`.

**Contract:** D4 §14.5’s crash guarantee and “never over a name”; I-21 and I-22.

**Counterexample:** Two calls use the same writer/committer:

1. Writer A has new copy N in state `verified`; old copy O is current.
2. Writer B’s `recover()` reads N as `verified` and pauses.
3. A moves N, records it current and deletes O.
4. B resumes, deletes N using its stale observation, then attempts the transition from `verified` to `failed`.
5. The transition is refused because N is now current—but the filesystem deletion has already happened.

The log-operation lock serializes individual records, not the target lifecycle. Neither O nor N remains.

Separately, `RcloneTarget.put()` and `move()` (`517–537`) check a listing and then issue an unconditional operation. Another writer can occupy the name between those steps. I-21 expressly acknowledges the absence of put-if-absent; randomness does not establish the required invariant.

**Bounded repair:** Serialize publication, recovery and policy deletion for the same physical target under the archive writer, without holding the canonical commit lock across transfers. Bind cleanup to publication ownership. For remote publication, establish an enforceable exclusive namespace or conditional no-replacement mechanism; otherwise refuse the unsupported publication guarantee. A second listing alone does not close the race.

### F-I5B-03 — High, blocking: the build persists an unwrapped archive key bundle

**Location:** `archive.py:361–363`, `386–407`, `298–302`.

**Contract:** D4 §§9.6, 14.5 step 3 and 15; core §12.7 encryption boundary; I-18.

**Counterexample:** After `keys/keys.json` is fsynced, kill the process before encryption. The staging directory contains raw scope keys, the log key and the signing private key. During compression, the unencrypted `archive.tar.zst` also contains this bundle alongside the database and payloads. A process kill bypasses Python cleanup.

Thus a copy of archive staging can disclose the protected records and signing capability without the recovery private key. Permissions `0700`/`0600` restrict ordinary access but do not provide the application-level encryption-at-rest contract.

**Bounded repair:** Stream the key bundle through compression and encryption without persisting an unwrapped intermediate, or protect intermediate storage with an independently justified encryption mechanism. Ensure crash leftovers contain only encrypted material. The final age envelope is a reasonable realization of I-18; it does not protect earlier plaintext files.

### F-I5B-04 — High, blocking: a recovery key becomes active before its private half can reach the owner

**Location:** `backup.py:370–395`; `logged.py:248–253`, `281–301`.

**Contract:** D4 §15’s usable recovery kit and continued recoverability under §14.5.

**Counterexample:**

1. `new_recovery_key()` generates a private recovery key held only in the local `kit`.
2. `set_config()` commits its public half as the active configuration.
3. The process dies before `enable_archives()` returns the kit, or the decision append fails after the canonical commit.
4. On restart, the public key remains configured, but nobody received or retained its private half.
5. Unattended archives use that public key. Under the single-copy policy, they can replace the last archive that the owner can decrypt.

The outer signature still verifies, so publication verification does not detect the loss of recoverability.

**Bounded repair:** Separate generation/delivery from activation. Keep the old configuration effective until the owner has received and confirmed custody of the new kit; make activation an identifiable, retryable logged operation. Do not repair this by persisting the recovery private key in UPMS. The current API returns the kit too late for a future CLI alone to enforce this ordering.

### F-I5B-05 — High, blocking: failed publications leave copies outside cleanup and retention accounting

**Location:** `backup.py:619–635`, `667–690`, `637–655`.

**Contract:** D4 §14.5 publication and copy policy; forward compatibility with §12.6.

**Counterexample:** On a target without move support, upload of N to its final name succeeds. Verification then raises `archive_failed{target_unavailable}`, for example because the verification listing cannot be obtained. The exception handler records N as `failed` without removing it. Later recovery ignores failed rows, and policy deletion considers only current rows. N remains indefinitely beside subsequent single-policy archives.

A second path loses retention information: recovery deletes a complete remote copy left `verified` by a crash and records it merely `failed{interrupted}`. It neither verifies that deletion by a subsequent listing nor records the possible provider-held copy. Verification-failure cleanup has the same missing provider-retention accounting.

**Bounded repair:** Preserve whether bytes may exist independently of attempt outcome. Retry verified cleanup of owned objects, and retain remote residuals until their authorized exit basis is established. Apply the same deletion-verification and provider-held rules to abandoned publications as to superseded current copies. Do not classify unknown storage presence as absence.

### F-I5B-06 — High, blocking: the protection statement overstates recoverability

**Location:** `backup.py:317–337`, `799–868`.

**Contract:** Core §12.7’s protection table; D4 §14.5 protection and closure projections.

**Counterexamples:**

- **Wrong loss boundary:** The snapshot is taken at 03:00, and publication becomes current at 03:20. A capture acknowledged at 03:10 is absent from the snapshot. Status uses `current_at` and says loss affects everything committed after **03:20**. It understates the missing interval. Archive age is likewise measured from publication rather than archive creation/cut time.
- **Historical success counted as present protection:** A current copy transitions to `unreachable`, `removed` or `provider_held`. Its retained `current_at` still makes it a candidate for `newest_verified_off_machine` and makes the target effective.
- **Declared-only protection:** With a successful declared-off-machine folder and no remote target, `_would_lose()` returns “everything.” Core §12.7 requires “unknown to UPMS; shown as declared.”
- **Closure omitted:** `newest_verified_off_machine` and `last_verified_success` omit closure; only the separate `current` list includes it. An undecided archive’s main protection projection therefore lacks the required qualification.

**Bounded repair:** Store and distinguish archive creation/cut time, verification/publication time and lifecycle state. Derive available protection from eligible surviving copies, carry closure in every archive projection, and implement the declared-only row explicitly. Keep historical success visible as history without treating it as a presently available recovery source.

### F-I5B-07 — High, blocking: disk admission neither protects the allocation nor preserves “no record changes”

**Location:** `archive.py:276–290`, `364–418`; `backup.py:699–723`.

**Contract:** D4 §§14.5 “Staging” and 16; I-24.

**Counterexamples:**

1. The UPMS allocation is near its reserve, while the host filesystem has ample free space. Admission checks only `statvfs(staging_root)`, so it permits staging beyond the instance allocation.
2. The estimate includes database size and event payload bytes, but omits the recovery-log copy. A sufficiently large retained log makes actual staging exceed the reserve despite passing the estimate. There is no growth enforcement during the build.
3. A previous crash after `current` leaves two current copies. A retry first runs `recover()`, deletes the older copy and updates inventory. Only afterwards does `build()` return `archive_failed{disk_reserve}`. Records have already changed, contrary to the claimed behavior.

**Bounded repair:** Perform allocation-aware admission before mutation attributed to the attempted run. Account for all staged parts and simultaneous representations, including the log, and enforce the space budget during writing. Make recovery cleanup a separately defined operation if it must run despite failed archive admission. Add a reserve case seeded with interrupted publication state; the current empty-state test cannot detect this ordering defect.

### F-I5B-08 — Medium, blocking: the pin expires while a build may continue

**Location:** `archive.py:183–190`, `224–227`, `287–302`, `306–418`; migration `0002_backup.sql:68–76`.

**Contract:** D4 §14.5 step 2; I-20.

**Counterexample:** A dump or payload copy lasts longer than two hours. `pinned()` becomes false when `expires_at` passes, but nothing cancels `_build()` or its subprocess. A future purge implementation following the documented helper may now remove snapshot-referenced objects while the build is still open.

There is also a binding discrepancy: the pin’s stored cut is read before the exported snapshot. A commit between those operations makes that cut older than the actual snapshot cut. The helper currently pins the whole tenant, but the migration comment tells future removal code to use the pinned cut.

**Bounded repair:** Make the build deadline and pin lifetime one enforced lifecycle: abort the build before its protection expires, including bounded subprocess handling. Ensure the recorded cut agrees with the exported snapshot, or explicitly retain tenant-wide pin semantics without advertising the earlier cut as a removal boundary. Purge/key-destruction integration remains deferred; this increment must provide a sound contract for it.

### F-I5B-09 — High, blocking: `archive_copy` accepts payload and contradictory closure metadata into the log

**Location:** `backup.py:270–286`, `302–337`; migration `0002_backup.sql:47–48`.

**Contract:** D4 §14.1 content-free entries and §14.5 closure preservation; I-23.

**Counterexample:** An authorized recovery-service request supplies:

```json
{"closure": "undecided", "positions": [17], "note": "sensitive payload"}
```

`ArchiveCopy.validate()` checks only the value of `closure["closure"]`. It accepts this object, and `prepare()` copies it into the authenticated recovery log and inventory. Even `positions` itself need not be a list of positions.

A later transition can supply `{"closure":"closed"}` for that same copy. The log records the supplied closed value, while `_write()` deliberately preserves the database’s original undecided closure. The same transition therefore produces conflicting durable accounts.

The transition also does not verify that its archive identity, target, name and cut match the existing copy.

**Bounded repair:** Use closed schemas for each closure variant and validate position types and invariants. On transitions, obtain immutable copy metadata from the existing row and reject contradictory arguments before logging. Preserve the same closure and copy identity in both durable representations.

### F-I5B-10 — Medium, blocking: an unauthenticated filename can abort discovery

**Location:** `archive.py:100`, `121–125`; `backup.py:758–772`.

**Contract:** D4 §14.5 discovery must validate candidates and offer a valid surviving archive.

**Counterexample:** Alongside an older valid archive, a target lists:

```text
upms-inst-99999999T999999Z-01234567.upmsarc
```

The name passes `NAME.fullmatch()`. Sorting calls `name_time()`, whose `strptime()` raises `ValueError`. This happens before the per-candidate exception handler and before signature verification. Discovery aborts instead of rejecting the bad candidate and offering the valid archive. No signing key is needed.

**Bounded repair:** Treat names as untrusted hints. Reject impossible dates without aborting the scan, and isolate malformed candidate failures. Select among successfully validated manifests.

### F-I5B-11 — Medium, blocking: discovery can accept an archive missing a required payload

**Location:** `archive.py:97–101`, `554–568`; `backup.py:768–781`.

**Contract:** D4 §14.5 complete discovery validation and archive completeness.

**Counterexample:** Start with an archive whose database references three payloads. In a test-only re-signed archive, remove one payload member and its `manifest.parts` entry, while retaining the database and `payloads: 3`.

`validate()` accepts it: the listed files equal the present files, the six fixed required files exist, and all remaining digests match. Discovery can offer it as its newest valid candidate. Only the separate scratch-load helper would detect the missing referenced object.

This is a producer/validation negative fixture, not a claim that an untrusted provider can forge a signature.

**Bounded repair:** Bind and validate the required payload set, not merely the self-listed existing files. At minimum reject count/set inconsistencies; complete validation must establish that the archive contains the payload objects required by its database snapshot. Include a missing-member fixture whose remaining signature and digests are valid.

### F-I5B-12 — Medium, evidence limitation: the archived-key test does not decrypt a payload

**Location:** `tests/test_backup.py`, `KitAndBuild.test_payloads_decrypt_with_the_archived_keys`—supplied version lines 170–179, observed revision lines 174–183; `archive.py:599–633`.

**Claim affected:** BK-1/BK-8 recoverability and the test’s stated purpose.

**Counterexample:** Export an incorrect 32-byte scope key under the correct scope-key reference. The test still sees the expected reference and matching ciphertext digest. The scratch report also checks only whether references are present, not whether the archived scope keys unwrap the archived data keys and decrypt the protected records. Those assertions can pass for an unusable key bundle.

**Bounded repair:** Restore the archived key material into a fresh key store, unwrap archived data keys with their actual associated data, and decrypt representative payloads and protected database fields against independently retained synthetic expectations. A wrong-value/right-reference key fixture must fail. Until then, describe the existing checks as ciphertext integrity and key-reference coverage.

## 4. Requested checks and readings

### What the static review supports

- The database dump and canonical cut use one exported repeatable-read snapshot.
- Payloads selected by the implemented live-event query are read through object-store digest verification; a missing selected object fails the build.
- The prefix algorithm initializes `P = H` before waiting, uses one deadline, extends to received decisions and returns undecided operations relative to the frozen prefix. This holds for the currently implemented `commit`/`void` kinds.
- Closure from a normal build is carried into the writer’s inventory requests and current-copy status.
- The normal sequential publication path verifies before current and deletes older current copies afterwards.
- The outer signature binds ciphertext digest and archive identity. Validation checks it before decryption, then checks manifest identities and listed-file digests.
- Tar extraction rejects absolute paths, `..`, empty/dot components, links and special members; regular-file creation uses exclusive creation in the extraction tree.
- The recovery private key has no explicit persistence path in the reviewed implementation. **F-I5B-04 concerns losing it before delivery, not storing it.**
- The signing private key is included in the encrypted final archive, and recovery-key replacement retains the existing signing key. Earlier archives are not re-encrypted.
- With `offsite=None`, the log uses local durability and does not wait for a replica. Static inspection found no new removal of the existing replica-enabled append/reconciliation behavior.

These are bounded source findings, not runtime qualification.

### I-16 through I-29

| Reading | Assessment |
| --- | --- |
| I-16 | Acceptable caller-supplied instance-identity boundary for this increment; `upms init` must establish opacity. |
| I-17 | Reasonable error classification; complete rejection behavior is deficient under F-I5B-10 and F-I5B-11. |
| I-18 | Reasonable final-envelope interpretation; does not authorize plaintext key staging, F-I5B-03. |
| I-19 | Reasonable logical-dump/rebuild choice for the stated single-user slice. Record-for-record recovery and operational reconstruction remain unqualified. |
| I-20 | Not established: expiry and cut binding need F-I5B-08’s repair. |
| I-21 | Not a conforming replacement for the absolute no-overwrite rule; F-I5B-01 and F-I5B-02. |
| I-22 | Abandonment is a permissible policy only with correct ownership, exclusion and residual accounting; currently fails F-I5B-01, F-I5B-02 and F-I5B-05. |
| I-23 | Log-first routing is present; immutable metadata and closure are insufficiently enforced, F-I5B-09. |
| I-24 | Not established on all failure paths. KMS exceptions and ordinary filesystem errors can also escape without an attempt record; disk admission is F-I5B-07. |
| I-25 | Appropriate explicit refusal while the online replica is unimplemented. |
| I-26 | Explicitly deferred process isolation, not conformance to the complete §3.2 boundary. The constructor does not establish configuration-file mode or placement. |
| I-27 | Re-authentication is explicitly deferred. The present API also does not carry the stated reason. This cannot be credited as completed BK-8 configuration authorization. |
| I-28 | Correct direction for successfully replaced current remote copies; abandoned/failed copies need F-I5B-05’s accounting. |
| I-29 | Warning categories and declared-versus-verified distinction are reasonable; the actual protection calculation fails F-I5B-06. |

No reading is promoted to authority by this review.

### Forward compatibility and security limits

Restore steps 2–5, containment, deletion-copy completion states, triggers and `upms-backup` remain excluded as requested. Their absence alone is not a finding.

Their future implementation must, however, preserve the repaired publication ownership, copy-presence accounting, closure and pin contracts. `restore_resolution` and `disposition` are not yet recognized by the log-kind sets; archive closure must be extended with their owning restore work before accepting logs containing them.

The target receives the signed encrypted archive under the intended naming form on the normal path. The reviewed rclone invocation passes the configuration path rather than copying its contents and supplies only `PATH` in the environment. This does not qualify credential-file placement, token refresh behavior or process isolation. The rclone-local tests contain no real provider credentials.

## 5. Test and evidence assessment

There are 35 backup test methods. I reviewed their assertions; I did not run them or independently verify the reported 196-test pass.

The mapping is appropriately explicit about several limits: no real provider in the remote tests, no replica configuration tests, no restore replay, no re-authentication, and no process-kill realization of the one-copy log cases. Those qualifications should remain.

Additional limits matter:

- Publication “crashes” are Python exceptions at selected hooks. They execute `finally` cleanup and do not establish process-kill or power-loss behavior.
- The seeded crash test is sequential. It does not cover physical target aliases, overlapping publication/recovery or collision ownership.
- The pin test observes a Boolean during a short build. It does not exercise purge exclusion, key destruction, pin expiry or build cancellation.
- The reserve test uses an enormous requested reserve on a clean target. It does not exercise allocation accounting, actual growth or recovery mutations before admission.
- The closure tests exercise current `commit`/`void` paths, not disposition closure.
- The kit scan covers selected filesystem trees and encodings. It is not BK-8’s whole-instance, temporary-directory and process-environment scan.
- Scratch restoration compares row counts, ciphertext digests, key references and log authentication. It does not establish record-for-record equality, actual payload decryption, complete restored-instance operation or scratch lifecycle isolation.
- P-14 records a real provider probe, but explicitly used unique direct uploads, not this implementation’s partial-upload/server-side-move sequence. Its observations do not qualify that sequence.
- The retained P-1 result predates schema version 2. Its applicability cannot be extended to migration 2 by the reported unit-test pass.

The externally modified test file requires a newly frozen package binding for a subsequent review. Its added encoding scans do not resolve these limitations.

## 6. Decision

**NO-PASS for increment 5 within its stated scope.**

F-I5B-01 alone supplies a deterministic accepted-configuration counterexample: two target IDs naming one directory cause recovery to delete the only recorded current archive. F-I5B-04 independently permits activation of an unrecoverable encryption key, and F-I5B-06 understates the loss interval. The remaining blocking findings identify additional violations of the claimed archive, publication, confidentiality and protection contracts.

This decision does not reject the explicitly deferred restore/process work merely for being absent. It does not alter accepted authority, accept implementation, pass Gate 0, or authorize deployment.

## 7. Reviewer disclosures and recorded-tension search

**Material findings:** F-I5B-01 through F-I5B-11 are material implementation findings; F-I5B-12 is an evidence limitation. The package’s test-file mutation is separately recorded above. No new empirical scientific result was produced.

**Realized results:** I produced no runtime results and ran no tests, probes, benchmarks or provider operations. I reviewed the retained P-14 report as an attributed realized-result record and reviewed the author’s test-pass claim without reproducing it. The null envelope is static contract/source/assertion inspection plus package identity checks. It excludes actual archive round trips, failure injection, provider behavior, latency, resource consumption, purge/key destruction and restored-instance operation. Materiality was judged by recoverability, confidentiality, faithful protection reporting and preservation of later restore/deletion obligations.

**Variants:** I evaluated one supplied implementation, with one externally modified test-file revision observed and its diff inspected. I made no implementation variants and selected no empirical survivor. The constructed counterexamples are analytical trajectories, not experimental trials. The author’s broader development, mutation and test-selection history was not reconstructed.

**Recorded tensions against D1/D2:** I searched the local workplan index and semantic history by the exact current D1/D2 filenames and revisions, their ratifications, predecessor references and known finding IDs; inspected D1’s ownership/open-challenge material, D2’s ownership/validity/open-question material, and the bound D1 1.22 and core 6.25/D2 1.11 reviews.

The inspected records report:

- **F-D122-01**, asserted by Codex AI against D1 1.22 §0.1: editorial predecessor-label debt; the owner’s D1 ratification carries it forward.
- **F625-01**, asserted by Codex AI against D2 1.11 §2: the grouped unit cell omits model tokens for `X_mod`; D-135 records it as editorial debt.
- **SC-D121-01**, asserted in the D1 review lineage: the 1.22 review records closure for that successor. This review does not independently reopen or close it.
- **SC-P6-01**, raised by Claude AI and sustained by Codex AI: the earlier review records design-level repair with ratification then pending; the later ratification and semantic history record acceptance of the replacement while retaining operational obligations.
- The core 6.25 review also carries status entries for **SC-D2110-01**, **F624-01**, **F-G0-65**, **F621-01** and the **D-101 larger-scale adequacy challenge**. These were inspected as attributed historical entries, not independently dispositioned here.

No additional unraised material tension against the relied-on D1/D2 meaning was established in that bounded search. Native issue trackers, original owner conversations and the complete predecessor-review corpus were not accessed; their absence from this search is not evidence that they contain no tensions. This NO-PASS rests on direct D4 counterexamples and makes no retrieval-method, larger-scale or scientific-adequacy acceptance claim.

Prior memory was used only to locate review-binding and evidence-scope conventions; current authority and package identities were rebound from repository records.

