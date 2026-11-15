# UPMS Slice 1a-core Increment 5 Third Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested model: **GPT-6 Astra** (`gpt-6-astra`); this execution identity is supplied by the caller and is not independently attested here.  
**Harness:** Codex, read-only shell inspection, hashing and static source analysis. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied for independent implementation review.

This is outside-family review of Claude-authored work. It is not blind: the implementation readings and three preceding OpenAI-family reviews were available. Their common-mode and anchoring limitations remain.

## 1. Files, hashes and scope

All **31 supplied hashes matched**, both at entry and at the closing check. No file was created, edited, renamed or deleted. No test, mutant, backup or restore was run.

In the following tables, `A/` means `workplans/active/`; other paths are repository-relative.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `A/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `A/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `A/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `A/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` |
| `A/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `A/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` |
| `A/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md` | `8d213de331e29a6bad144a8e71c17aae744bfb22fedcd224b901f6ed0e286697` |
| `src/upms/README.md` | `065e5e59df7bfcef076196d8d214193c22cda4d838bffa3cc909a3e072cad01b` |
| `src/upms/archive.py` | `51b8027981d2521dbb25d89a64377f1ba10b9fb47aa2c4a47e77b4fb9faeb84f` |
| `src/upms/backup.py` | `0bfb0e79f19df269b07ed3b2055d75441c88e49fffbd07459785872d656f5f41` |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `1cc9d183b0370d08df27abb47d8918ee4e69bae53ee75b5df926e03067310006` |
| `tests/review_mutants.py` | `f1a3e0bc7fd5923eb4d52e90e5b0af641794ca4226f9f05229912d2a1001188a` |
| `tests/review_mutants_result_increment_5.md` | `8290a4d778b62d6cdbdf6654d36e79f3d4ecb52da27e17e8674afc945dd21cac` |
| `tests/README.md` | `bc82207fe6a859178553cdf15e70017757f1069579fc679bb558c16c2766a519` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

Additional authority and tension-disposition records inspected and hashed:

| File | SHA-256 |
| --- | --- |
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `A/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `A/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `A/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |

The governing implementation contract is D4 0.48, with core 6.29 §12.7 and evidence 1.50. Profile 0.55 remains proposed. Restore steps 2–5, containment, deletion-copy completion, triggers and process separation remain excluded, except where present behavior loses information they will need.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE is established.**

**SC-I5S-01 is closed for its named counterexample.** In `backup.py:1129–1171`, preflight precedes the build, and target recovery occurs only after the build succeeds. A `disk_reserve` refusal before or during staging bypasses attempt recording and target cleanup. The earlier interrupted-run trajectory therefore no longer changes canonical backup inventory or target contents before that refusal.

The observe-only reserve and between-step deadline remain narrower than the strongest reading of accepted D4. Their explicit disclosure and submission to the owner are acknowledged. Under the requested decision rule, **those claim limits alone are not grounds for this NO-PASS**, and this review does not ratify them.

The findings below identify failures of the remaining implementation claims, including failures that do not depend on concurrent space consumption or an uninterrupted blocking call.

## 3. Findings

All counterexamples below are **source-derived trajectories, not executed experiments**.

### F-I5T-01 — High, blocking: observing ownership does not bind the object subsequently deleted

**Location:** `backup.py:876–889`, `LocalTarget.head` at `620–625`, `LocalTarget.delete` at `661–671`; `archive.py:636–655`; README I-22.

**Counterexample A — replacement between checking and deletion:**

1. An interrupted local publication leaves a claimed partial containing this archive’s header.
2. Recovery reads that header at line 882 and obtains `ours`.
3. Another writer replaces the directory entry with an unrelated file.
4. Line 884 calls `delete(name)`, which unlinks the replacement by pathname.
5. The subsequent listing confirms absence, and recovery records successful removal.

The unrelated file need not imitate an archive at all. Local targets have no accepted exclusive-writer restriction, and the tenant advisory lock does not exclude this writer. The repair closes the earlier *foreign file present before inspection* trajectory, but leaves a destructive check/use race.

**Counterexample B — the stated byte-copy exclusion is narrower than the classifier:**

A foreign file contains this archive’s public header followed by unrelated bytes. `ownership()` returns `ours` without checking anything after the first newline. Cleanup deletes it. This file is not a byte-for-byte copy of the archive, the exclusion stated in I-22.

Recognizing an archive header is useful evidence about content. It is not proof of exclusive ownership of a mutable directory entry.

**Bounded repair:** Establish an exclusion or ownership boundary that remains valid through deletion, or preserve uncertain names without automatic deletion. Repeating a pathname/inode check immediately before `unlink` merely moves the race. If an exclusive local namespace is the chosen solution, make that operating restriction explicit and obtain its owning-contract disposition. State the header-imitation limitation accurately; a full-archive-copy exclusion is insufficient.

### F-I5T-02 — High, blocking: a damaged header makes an actual local copy disappear from presence accounting

**Location:** `archive.py:642–655`; `backup.py:882–898`, `909–911`, `983–984`, `1015–1022`.

**Contract:** The inventory’s `may_exist` meaning; core §12.7/B1’s copy accounting; D4 §14.5’s failed-copy lifecycle.

**Counterexample:**

1. A local publication writes the archive under its claimed partial name.
2. Only the first magic byte is corrupted. The remaining header, encrypted archive, encrypted key material and signature remain on disk.
3. Verification fails.
4. `_abandon()` invokes `_remove_claimed()`.
5. `ownership()` returns `other`, because the magic no longer matches.
6. Cleanup leaves the file untouched, but records `failed`, `may_exist=False`, and `claimed=[]`.
7. Later recovery skips it because it is failed and supposedly absent.

No foreign writer or copied-header exclusion is needed. A damaged archive can retain the content it was supposed to protect; corrupting its outer magic does not erase its ciphertext. Here even repairing that one framing byte restores the original archive.

The inference **“not recognized as ours” ⇒ “none of our copy may remain”** is unsound. This also forecloses truthful later deletion-copy accounting, which is why it falls within this review despite the deferred deletion implementation.

The current local verification-failure test substitutes `False` while leaving a recognizable header. The remote corruption test changes bytes at offset 100. Neither establishes this boundary.

**Bounded repair:** Separate permission to delete from evidence that the copy is absent. When a claimed name still exists and its contents cannot exclude a damaged/partial copy, retain the name and `may_exist=True` as an uncertain remnant. Do not automatically delete it, and do not clear the obligation merely because its header fails recognition.

### F-I5T-03 — High, blocking: unresolved and wrapped remotes still bypass the common physical-place check

**Location:** `backup.py:178–197`, `205–215`, `1043–1052`, `1071–1098`; `tests/test_backup.py:1333–1348`, `1493–1505`; `tests/review_mutants.py:510–512`.

**Counterexample A — unresolved historical local-backed remote:**

1. Remote identity R uses rclone’s local backend to reach directory A and has current archive N.
2. Local identity L also names A and has the stale claimed row for N used by the preceding alias counterexamples.
3. R is historical or non-due; only L is run.
4. The rclone configuration is now missing, so R’s place becomes `("unresolved", ...)`.
5. L’s place is `("inode", device, inode)`.
6. The equality comparison fails. The conservative unresolved comparison also fails, because line 1088 applies it only when **the due place is `remote`**.
7. Recovery through L recognizes N’s header and deletes R’s current archive. A crash before publication leaves that recorded copy gone.

Thus missing configuration fails closed for a due remote, but not for a due local target that could alias an unresolved remote holder.

**Counterexample B — an adapter type is not necessarily the physical provider type:**

The test configuration itself demonstrates rclone `alias` remotes pointing at local directories. `physical_place()` resolves only literal type `local`; type `alias` becomes a remote tuple. A direct local target and an alias remote to the same directory therefore compare unequal. Likewise, an alias wrapper and a directly configured provider can have different reported types while reaching the same storage.

The two-`alias` test exercises equal wrapper types. It does not establish that wrapper type identifies the underlying provider or physical place.

**Evidence limitation:** Killing `t5_03_provider_type_ignored` with the two-same-type test establishes that the combined predicate matters for that case. It does **not** establish coverage of its unresolved-historical branch. The explicit unresolved test concerns the due remote.

**Bounded repair:** Treat an unresolved relevant holder conservatively for local due targets too. Resolve supported adapter chains to their actual storage identity, or reject unsupported wrappers before destructive work. Use the same resolved model for due and historical identities. Do not treat arbitrary rclone type strings as proven distinct physical backends.

### F-I5T-04 — Medium, nonblocking: preflight checks a different definition of rebinding from configuration and protection

**Location:** `backup.py:200–202`, `304–310`, `1043–1052`, `1076–1079`, `1245–1270`; README I-35.

**Counterexample:**

1. T is configured as `local` at A.
2. A revision written past configuration validation changes T to `declared_off_machine`, retaining A.
3. `_binding()` differs, so configuration validation would reject the change and protection correctly marks T rebound.
4. `_places()` discards the class and produces the same inode tuple for both revisions.
5. Preflight sees one place and accepts T. It performs cleanup and publication, although I-35 promises `target_rebound`.
6. Protection continues to count none of T’s copies, including the newly published one.

Changing a locator spelling to another path for the same directory produces the same inconsistency.

This does not recreate the original A-to-empty-B false-effectiveness case: that case is repaired, and protection remains conservative here. It does leave the promised defense against an invalid historical binding incomplete.

**Bounded repair:** Use the existing `_binding()` definition consistently to detect rebinding in preflight. Keep physical-place comparison as the separate alias check. No new durable registry is needed.

### F-I5T-05 — High, blocking: some archive-owned local writes receive no publication admission check

**Location:** `backup.py:947–975`, `1011–1013`; `archive.py:279–290`; README I-31.

**Counterexample A — several local targets on the protected host volume:**

Configure distinct local directories outside `data_dir` but on its filesystem. A build succeeds. Publication copies its B-byte archive to every target, but line 960 skips admission for all of them because their paths are outside the allocation subtree.

With enough targets, the writer’s own successive copies consume the remaining host-volume headroom and cross the reserve. No concurrent writer is required. The initial estimate covers one build, not arbitrarily many target copies.

**Counterexample B — rclone local target inside the allocation:**

An rclone remote of type `local` points inside `data_dir`. `physical_place()` recognizes it as local storage, but publication skips admission because `target.remote` is true. Its copy consumes the allocation without the newly added check.

These are omitted observations, not the disclosed race between an observation and another writer’s consumption.

**Bounded repair:** Apply publication admission according to the physical storage affected: allocation admission for writes within the allocation, and host-volume admission for writes sharing its protected volume, including supported local-backed adapters. Re-evaluate before each successive copy and account for archive-owned intervening writes. This repair can preserve the explicitly disclosed observe-only guarantee; enforceable reservation remains a separate owner decision.

### F-I5T-06 — Medium, blocking: the promised between-step pin/deadline check is missing before key export

**Location:** `archive.py:410–424`, `471–512`; README I-20.

**Counterexample:**

1. The check before the final payload passes.
2. During that payload read, the pin session is lost, or the deadline passes.
3. The read returns.
4. The build writes the payload and enters **step 3**, querying key references and calling `kms.export_scope_keys()` at line 488 without another check.
5. It encrypts and writes the key part, then enters the decision-prefix operation.
6. Only line 512 checks again.

Thus a *new step* can start after the deadline or after loss of protection. The accepted-for-review claim limit allows a call already in progress to finish late; it does not explain starting key export after that call returns.

The new test terminates the session immediately before the payload loop, where a check exists. It does not discriminate the missing transition from the last payload to keys.

**Bounded repair:** Check deadline and pin ownership before entering each protected-input step, particularly key export, and before starting the prefix wait. Preserve the explicit limitation on interrupting an individual call. This finding does not demand a new cancellation architecture merely to satisfy the narrower claim.

### F-I5T-07 — Low, nonblocking: some summaries still overstate the repaired behavior

**Location:** `archive.py:204–210`, `293–297`, `459`; README I-24 at line 92; `backup.py:1148–1149`, `1252–1285`.

**Concrete discrepancies:**

- `pinned()` still says the pin cannot lapse under a running build. Session loss releases it while the worker may still be running; the new checks detect that condition later.
- The dump-admission comment says a data-only dump is no larger than the database, while `staging_estimate()` explicitly says that is not a proven bound. Its statement that checks “stop a build at the reserve” also needs the observe-only qualification.
- I-24 says a non-reserve build failure is recorded on every target that preflight passed. `_failed_attempt([t for t, _, _ in checked], ...)` includes refused targets too.
- I-22’s remnant disclosure needs a scope qualification: `protection()` projects remnants only for currently configured targets. Removing a target hides its unproven remnants from that statement, although inventory retains them.

**Bounded repair:** Reconcile these descriptions with the actual checks and projection scope. Describe unproven historical remnants’ remaining inventory home explicitly; do not imply they disappear physically when a target leaves configuration. Preserve frozen authority and review records.

## 4. Disposition of SC-I5S-01 and F-I5S-01 through F-I5S-06

“Closed” means the named counterexample is removed by inspected source within its stated boundary, not that execution evidence was independently reproduced.

| Previous finding | Disposition | Basis |
| --- | --- | --- |
| **SC-I5S-01** | **Closed** | Build precedes target cleanup; reserve refusal before or during staging does not mutate backup inventory or targets. |
| **F-I5S-01** | **Partially repaired; open** | A foreign nonmatching file already present at inspection survives, and empty/prefix remnants are retained. Check/delete replacement and damaged-copy accounting remain: F-I5T-01/02. |
| **F-I5S-02** | **Original relocation counterexample closed; residual open** | Normal class/locator rebinding is refused; protection excludes rebound identities. Preflight uses a different identity definition: F-I5T-04. |
| **F-I5S-03** | **Partially repaired; open** | Existing local bind-mount aliases across due and historical holders compare by inode. Same resolved remote types are conservatively refused. Unresolved historical local-backed holders and adapter wrappers remain: F-I5T-03. |
| **F-I5S-04** | **Partially repaired; open** | Successive ordinary local targets inside `data_dir` receive checks. Observe-only behavior is honestly disclosed as such. Other archive-owned local writes bypass admission: F-I5T-05. |
| **F-I5S-05** | **Partially repaired; open** | `_check_deadline()` checks the actual session’s lock and converts detected session loss to `pin_lost`. The blocking-call limit is explicit. Checks are missing at a material step boundary: F-I5T-06. |
| **F-I5S-06** | **Mostly repaired; low-severity residue** | Principal module summaries now describe the new order and limitations. F-I5T-07 identifies remaining discrepancies. |

## 5. Stated limits and consequences of the new order

| Reading | Assessment |
| --- | --- |
| **I-20: deadline enforced between steps** | A meaningful, honestly stated limitation on cancellation within a call. It does not establish D4’s absolute two-hour maximum and remains for owner disposition. It is not independently a NO-PASS here. F-I5T-06 violates even the narrower boundary. |
| **I-22: byte-for-byte copied archive under a claimed name** | Such a copy cannot be distinguished by its content alone. A stated exclusion can describe that limitation. The implementation accepts a much larger class—matching headers with arbitrary suffixes—and has an independent pathname race. The exclusion therefore does not cover F-I5T-01. |
| **I-31: observation rather than reservation** | The concurrent-consumption limitation is explicit and accurate. The dump estimate is also explicitly unproven. Neither is alone a NO-PASS under the requested rule. Missing admission paths remain ordinary implementation defects. |
| **I-33: one remote per provider type** | Conservative rejection is a defensible bounded restriction, not itself a defect requiring support for more targets in this increment. It unnecessarily refuses demonstrably separate folders and accounts of one provider. Historical `provider_held` copies with unknown retention can keep the restriction active after target removal. Its safety claim still needs F-I5T-03. |

For a stable file, the new classifier handles an empty file or an incomplete matching magic/header prefix conservatively: it becomes `ownership_unproven`, remains `may_exist`, and is skipped thereafter. Later completion of that file does not automatically reopen cleanup. That is consistent with “never deleted automatically,” although it leaves an operational reconciliation obligation.

Delaying cleanup removes the earlier mutation-boundary violation. It also has a nonblocking availability cost: an abandoned target copy inside the allocation can occupy enough space to prevent the next build, while automatic target cleanup waits for a successful build. Repeated runs then refuse until space is supplied or recovery is separately performed. This is not evidence of data loss, and the review does not authorize silently moving cleanup ahead of admission again.

Profile 0.55’s exclusive-remote-folder restriction remains proposed. A matching listing detects some violations; it does not prove exclusivity, particularly under the recorded limited visibility of `drive.file`. D-166 chooses Google Drive; it does not ratify every new implementation restriction.

## 6. Evidence assessment and decision

Read-only source enumeration confirms:

- **79** backup test methods, including **11** in `ThirdRepairs`.
- **56** increment-5 mutant definitions.
- Every selected mutant edit anchor occurs exactly once in current source.
- Every selected mutant’s edit digest matches its row in the committed record.
- The independently recomputed source-tree digest matches the recorded digest:

  `b003cd59c1a78d8a044e1878df78df14860b884f968c1ef36321d4422aef9a09`

The committed record reports **240 passing control tests, 55 intended mutant kills and one incidental kill**, with no survivors. These are reviewed reported outcomes, not outcomes reproduced here. `r5_11` remains incidental. The six re-anchored definitions remain recognizable as removals of their named rules, and their current anchors and recorded edit identities match.

The two omitted mutants are described as equivalent **for the existing tests**. That wording should remain: removing the permanent skip of `ownership_unproven` is not behaviorally equivalent for every future change to the retained file. Similarly, a kill caused by a same-provider comparison does not establish testing of an unresolved-holder comparison sharing the same line.

The tests do not cover the decisive new trajectories:

- replacement after ownership inspection but before unlink;
- local header corruption with surviving encrypted contents;
- an unresolved historical remote aliasing a due local target;
- mixed direct/wrapped representations of one physical place;
- unchecked publication to local-backed adapters or other directories on the protected volume;
- session loss or deadline expiry across the last-payload-to-key-export boundary.

P-14 remains useful recorded evidence for direct uploads, hash verification, immediate observed deletion visibility and one interrupted transfer. It does not qualify the implementation’s partial-upload/server-side-move sequence, every interruption point, provider erasure or corpus-scale operation.

**Decision: NO-PASS for increment 5 within its stated scope.**

F-I5T-01 supplies a concrete local race that deletes an unrelated replacement file. F-I5T-02 independently leaves actual archive content on disk while recording that no copy may remain. F-I5T-03 retains a destructive historical-alias trajectory. These are sufficient grounds regardless of the owner’s eventual disposition of reserve and deadline claim limits.

The next repair should keep three questions separate: whether deletion is safe, whether copy bytes may remain, and which physical storage a target identity reaches. A negative answer to the first is not evidence of absence, and an adapter name or type is not necessarily a physical identity.

This verdict does not ratify profile 0.55, accept implementation, pass Gate 0, qualify complete restore/deletion behavior, or authorize deployment.

## 7. Disclosures for this review

**Material findings.** F-I5T-01, F-I5T-02, F-I5T-03, F-I5T-05 and F-I5T-06 are material correctness, retained-evidence or resource/lifetime findings. F-I5T-04 is a nonblocking inconsistency in the historical-binding defense. F-I5T-07 is documentation and disclosure debt. No new scientific-formulation or numerical-method defect was established.

**Realized results.** I produced no backup, restore, test or mutant execution results. I reviewed the committed test/mutant result record and P-14’s realized provider observations, and produced this technical review evidence. Executed checks were filesystem reads, hashes, source parsing/enumeration and static anchor/digest comparisons; no implementation or mutant module was imported or executed.

The examined envelope was the repaired ownership, target-binding, alias, run-order, admission, pin and reporting paths, with focused checks of their parent contracts and supporting inventory/log/storage behavior. Material areas not independently exercised include raw test logs, real process kills, power loss, mounts, filesystem races, actual resource exhaustion, provider behavior, credentials, full restore and future purge/key destruction. Findings were judged material by their effect on preservation of unrelated files, retained-copy accounting, truthful protection and the stated resource/lifetime boundaries.

**Variants.** I assessed one current implementation package, compared its behavior with three historical review records, and inspected 56 current mutant definitions and their reported outcomes. I considered multiple source-level failure trajectories but created and ran zero code variants. No implementation was selected from experiments in this review. Earlier author trial counts and selection history were not reconstructed; 56 is the current recorded mutant set, not a total historical-trials claim. No held-out evaluation was performed.

**Recorded-tension search beyond the previous increment reviews.** I freshly searched local `workplans/` and `history/` by current D1/D2 filenames, D1 1.20–1.22 and D2 1.3/1.7–1.11 predecessor references, and identifiers including F-D122-01, F625-01, TE-R11, TE-R17, V4-12, V4-15, R-19, R-20, F621-01 and SC-P6-01. Focused reading covered the current ratifications, D1’s historical-read/restore disclosure and scope, D2’s retrieval scope and units, the findings ledger, subsequent item-closure record, 6.26 review/ratification, and index/history entries. Repository filename discovery found no separate issue/tension home or initialized PEM root.

The relevant recorded entries are:

| Binding and records | Recorded status and asserter |
| --- | --- |
| **D1 1.22 §0.1, F-D122-01** | Codex/Astra AI review records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next revision. |
| **D2 1.11 §2, F625-01** | Codex AI review identifies the omitted model-token unit in a grouped cell. Owner D-135, recorded by Claude, classifies it as editorial debt; the defining equation remains the governing meaning. |
| **Earlier D1/D3 propagation and terminal-warrant chain: TE-R11, TE-R17, V4-12** | The Astra closure ledger records these open. The later owner ratification’s **D-148** explicitly defers them and requires reopening before reliance on those capabilities. Deferred does not mean technically closed. |
| **SSDS exchange chain: V4-15** | The ledger records it open. **D-149**, recorded by Claude for the owner, defers it to the integrating slice. No accepted exchange mapping is inferred. |
| **R-19 and R-20 closure-evidence chain** | The original ledger records incomplete closure. The later Astra item record establishes R-19’s bounded closure; the 6.26 Astra review records R-20’s residual dispositions at candidate-text level, followed by the 6.26 owner ratification. These later records refine the earlier ledger’s status; they do not certify all historical recommendations as implemented. |
| **Retrieval evidence, F621-01** | The original ledger and 6.25 ratification retain it open. The 6.26 Astra review records the T148 wording repair in annex 6.26, subsequently ratified. This is documentary disposition, not execution or scale qualification. |
| **SC-P6-01 and D2/D3 context allocation** | The recorded challenge, raised by Claude and sustained by Codex, is answered at accepted design level by the 6.25 ratification. Its operational/runtime qualification obligations remain distinct. |

Native external issue trackers, original owner conversations and external integration repositories were not accessed. Asserters above follow the records’ own attribution; a writing account was not treated as proof of the human or agent behind it. This was a bounded search, not universal historical closure. No additional unraised D1/D2 tension established in that search changes this backup verdict.

Memory supplied review-discipline guidance only. Package identities, authority bindings and defect conclusions were checked against repository files during this review.

