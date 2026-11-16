# UPMS Slice 1a-core Increment 5 Fourth Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested model: GPT-6 Astra (`gpt-6-astra`); that execution identity is supplied by the caller, not independently attested here.  
**Harness:** Codex, read-only shell inspection, hashing, static source analysis and read-only consultation of upstream documentation/source. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied for independent implementation review.

This is outside-family review of Claude-authored work. It is not blind: the author’s explanations and four preceding OpenAI-family reviews were available. Same-family continuity between reviews leaves common-mode and anchoring limitations.

## 1. Files, hashes and scope

All **32 supplied hashes match**, including the closing check against the repository’s fourth-repairs request. No file was created, edited, renamed or deleted. No test, mutant, backup, restore or provider probe was run.

`A/` below means `workplans/active/`. Other paths are repository-relative.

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
| `A/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` |
| `src/upms/README.md` | `83b995f9f67cc91c892ad4c71d7b995cfb9e448a096711c2b369de3d12904916` |
| `src/upms/archive.py` | `1b929c5a59163ccbc250a28ee6aca997eb13b13f92aa84d997baeb95ebf5e6ac` |
| `src/upms/backup.py` | `1a3b030562e9a43f2d605bf88226fbbfadf9c72f6a20ca2f017ded3e4ae34e7e` |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `e046ace187400f2dc686736c9fdbb2df504b4db90bb11e3d3847675a1ece19e5` |
| `tests/review_mutants.py` | `ccf1a228fb2e656723d63a1472a8748da49500370702503e9bf048c2ec204e1b` |
| `tests/review_mutants_result_increment_5.md` | `be75f5e7408eca844f395e4de7c7dce329c06ecb4b4e159a0cd2e06f1cb36ccc` |
| `tests/README.md` | `38292d3fbaf00b3fc53c1dd1ef0bb4540c7c57001694ebc96225288070703e20` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

Additional records inspected and hashed:

| File | SHA-256 |
| --- | --- |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_5_Fourth_Repairs.md` | `f1c6613bfa5b7b2142ed6098d95e90c596d3cdacb9077524845fba5f613f90fb` |
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `A/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `A/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `A/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |

D4 0.48 governs the implementation, with core 6.29 §12.7 and evidence 1.50. Profile 0.55 remains proposed. Restore steps 2–5, containment, deletion-copy completion, triggers and the separate `upms-backup` process remain outside this review, except for information or behavior the present code forecloses.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.**

The blocking findings below concern implementation failures against coherent requirements: identifying the storage actually used, preserving writer exclusion, stating actual off-machine protection, and admitting archive-owned local writes.

The explicitly narrowed deadline, reserve and exclusive-folder guarantees remain subject to owner disposition. Under the requested decision rule, **those disclosed limits alone do not cause this NO-PASS**. This review does not ratify them.

The prior repair of SC-I5S-01 remains intact: target cleanup follows a successful build, and a staging reserve refusal does not record an attempt or mutate the targets.

## 3. Findings

All counterexamples are **source-derived trajectories, not executed experiments**.

### F-I5U-01 — High, blocking: alias resolution can identify and admit the wrong local directory

**Owner:** D4 implementation.  
**Location:** `backup.py:183–203` (`_join`, `_resolve`), `206–236` (`storage_dir`, `physical_place`), `1008–1017`, `1148–1158`; README I-31 and I-33.

**Counterexample:**

Use this ordinary rclone configuration:

```ini
[base]
type = local

[via]
type = alias
remote = base:
```

Let the writer’s working directory be `/srv/upms`, and configure a remote target with `remote="via"`, `path="backups"` and `backend="local"`.

Rclone resolves `via:backups` to `base:backups`, a relative local path. UPMS instead computes:

```text
_join("", "backups") = "/backups"
```

Consequently, `storage_dir()` returns `/backups`, while the transfer accesses `/srv/upms/backups`.

This difference follows from rclone’s alias implementation delegating to `JoinRootPath`, whose empty remote-path join preserves the relative path. The inspected version is v1.76.0, the version named by P-14. [Rclone alias source](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/backend/alias/alias.go), [rclone path-joining source](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/fspath/path.go).

There are two consequences:

1. A direct local target at `/srv/upms/backups` and this alias compare as different places. The repaired preflight therefore admits a mixed representation of one directory. The historical current-copy/stale-claim trajectory from the earlier reviews can again reach cleanup instead of being refused.
2. If `/srv/upms` is the allocation, publication checks `/backups` as outside it. When earlier target publications leave allocation headroom below the archive size but host-volume headroom remains sufficient, this copy passes `require_volume()` and exceeds the allocation. No concurrent writer is needed.

The existing alias test uses an alias directly naming an absolute local directory. It does not discriminate this empty-prefix composition.

**Bounded repair:** Preserve rclone’s relative/absolute semantics for every supported alias composition, or classify unsupported compositions as unresolved. Do not return a concrete local path unless it agrees with the path used for transfer. Add discriminating coverage for an alias to `local:`, relative and absolute suffixes, and a chain containing that form. Apply the resulting identity consistently to both alias refusal and admission.

### F-I5U-02 — High, blocking: losing the writer-lock session permits destructive overlap between UPMS writers

**Owner:** D4 implementation.  
**Location:** `backup.py:1172–1180` (`Writer.run`), `948–970` (`recover`), `924–946` (`_remove_claimed`), `1042–1062` (publication), `478–495` (inventory preconditions); `tests/test_backup.py:762–786`.

**Counterexample:**

1. Target T has an earlier current archive O.
2. Writer A uploads N, records it `verified`, and moves it to its final name. A pauses before recording N `current`.
3. A’s dedicated writer-lock PostgreSQL session ends. Its committer connection remains usable. The archive build has already finished.
4. Writer B acquires the released writer lock, completes its build, and enters recovery. B reads N’s inventory row as `verified`, with both names claimed, and reads N’s matching header.
5. A resumes. It records N `current` and deletes O under the single-copy policy.
6. B resumes its already-started cleanup and deletes N.
7. B’s subsequent transition expects `verified`; the actual row is now `current`. The precondition rejects the transition, **after the file has been deleted**.

The resulting inventory still describes N as current, while neither O nor N remains. B need not publish anything.

PostgreSQL session advisory locks end when their session ends. Here the lock connection is not consulted during `_run`; the next access is the final unlock. The archive-pin checks concern a different connection and cannot protect publication. [PostgreSQL 16 advisory-lock documentation](https://www.postgresql.org/docs/16/explicit-locking.html#ADVISORY-LOCKS).

This uses only UPMS writers in an exclusive target folder. It is therefore **inside**, not excluded by, I-21’s operating restriction. The existing serialization test keeps A’s lock session alive throughout.

**Bounded repair:** Make writer exclusion survive for the lifetime of the worker performing filesystem/provider operations, or prevent a successor from entering cleanup until the predecessor’s I/O has stopped. For the single-host writer, an exclusion mechanism tied to the live worker can satisfy that requirement. A database-lock health poll alone leaves another check/use window. Preserve inventory preconditions, but do not treat their rejection after deletion as protection of the deleted object.

### F-I5U-03 — High, blocking: a local-backed rclone target is reported as verified off-machine protection

**Owner:** D4 implementation against core 6.29 §12.7.  
**Location:** `backup.py:154–163`, `206–212`, `1157–1158`, `1333–1357`, `1360–1363`, `1389–1403`.

**Counterexample:**

1. Configure one target with class `remote`, using an rclone `local` backend and an absolute directory on the same disk as the instance.
2. The new resolver correctly identifies that directory as local storage. Preflight and publication allow it.
3. Publication succeeds and records a current copy.
4. `protection()` sets `verified_off_machine=True` solely because the configured class is `remote`.
5. It selects that copy as `newest_verified_off_machine`, suppresses `no_verified_off_machine_copy`, and reports that loss of the machine loses only commits after the archive cut.

Loss of that machine actually loses the instance and this archive. Core §12.7 requires the “only targets on this machine” row: **everything**.

An alias resolving to an absolute local directory has the same problem. This counterexample does not depend on F-I5U-01.

The tests’ use of rclone-local as an F-REMOTE stand-in is disclosed in `tests/README.md`; production code contains no corresponding restriction separating that fixture from a real configuration.

**Bounded repair:** Do not grant off-machine eligibility from the transport label alone. At minimum, reject local-backed remotes as production off-machine targets, or carry their actual local classification into the protection calculation. Keep test stand-ins explicit. Supporting an additional transport/class combination must preserve the accepted physical protection meaning.

### F-I5U-04 — High, blocking: remote download verification writes an unadmitted local archive copy

**Owner:** D4 implementation.  
**Location:** `backup.py:788–798` (`RcloneTarget.verify`), `810–811` (`fetch`), `1008–1017`, `1037`; README I-31.

**Counterexample:**

1. A run builds an archive of size B.
2. It publishes earlier local targets successfully. Those copies leave less than B bytes above the host-volume reserve.
3. A later remote target accepts its upload but offers no SHA-256 hash.
4. `verify()` creates a temporary directory on the host volume and downloads the complete archive into it.
5. That B-byte write receives no allocation or volume admission check and crosses the reserve.

This is an expressly supported verification branch, not an unsupported provider behavior. It can occur with no concurrent writer: earlier copies of the same run consume the headroom.

The new publication check covers a target whose resolved storage is local. It does not cover the local scratch copy used to verify a genuinely remote target.

**Bounded repair:** Admit verification scratch writes against the storage actually used, after earlier copies, or hash a bounded download stream without materializing another full local archive. Preserve the rule that an unverified upload cannot become current. A refusal or failure must retain the existing conservative cleanup/accounting behavior.

### F-I5U-05 — Medium, nonblocking: “before every step” remains broader than the actual deadline/pin checks

**Owner:** D4 implementation/documentation.  
**Location:** `archive.py:16–18`, `375–376`, `502–511`, `527–555`; README I-20.

**Counterexample:**

1. The deadline/pin check before writing the log part passes at line 527.
2. Writing and fsyncing that part blocks until after the deadline, or the pin session is lost during that call.
3. The call returns.
4. Step 5 starts immediately: configuration and instance files are written, all part digests are computed, and the manifest is written.
5. The next deadline/pin check is at line 555, before compression.

The already-running log write may finish late under I-20. Starting step 5 afterwards is a separate matter. Similarly, the snapshot configuration query at lines 505–511 can start after a key export returns late.

The new checks before key export and the prefix wait remove the previous named counterexample. They do not establish the module’s complete “before every step” statement.

**Bounded repair:** Check before entering the configuration work and its materialized step, and reconcile the actual boundary list with the documentation. Keep the accepted distinction between stopping at boundaries and interrupting an individual call.

I classify this residue as nonblocking here because the later check prevents progression to compression/publication in these trajectories, and no additional unprotected payload/key read is established by this example. It remains an inaccurate lifetime claim requiring closure.

## 4. Disposition of F-I5T-01 through F-I5T-07

“Closed” below means the named counterexample is removed by inspected source within the stated boundary. It does not mean execution evidence was independently reproduced.

| Previous finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5T-01** | **Named foreign-writer cases addressed by explicit claim limits; internal exclusion remains open** | Local folders now undergo the exclusive-name check, and replacement/header imitation are explicitly excluded. I accept those as claim limits under the requested rule. F-I5U-02 shows that UPMS’s own writers can nevertheless overlap. |
| **F-I5T-02** | **Closed for abandoned-copy accounting** | Every listed claimed name not recognized as this archive is retained with `failed`, `may_exist=True`, `ownership_unproven` and its claim. Later recovery skips it. |
| **F-I5T-03** | **Partially repaired; open** | Unresolved relevant holders now refuse local, declared and remote due targets; the listed wrappers fail closed; ordinary absolute aliases resolve. Relative alias composition remains incorrect: F-I5U-01. |
| **F-I5T-04** | **Closed** | Preflight uses historical `_binding()` values separately from physical-place comparison. A class change or locator-spelling change past validation is refused even when both revisions reach the same inode. |
| **F-I5T-05** | **Named paths repaired; overall local-write coverage remains open** | Direct local publication inside the allocation, beside it on the protected volume, and correctly resolved local-backed remotes receive successive checks. F-I5U-01 misdirects some checks; F-I5U-04 omits verification scratch writes. |
| **F-I5T-06** | **Named key-export and prefix-wait gaps closed; boundary wording remains open** | Checks exist before both operations. F-I5U-05 identifies the remaining configuration-step gap. |
| **F-I5T-07** | **Closed for the enumerated discrepancies** | `pinned()`, the dump estimate, I-24’s every-due-target scope and the protocol’s `head()` operation are reconciled. Unconfigured unproven remnants are projected explicitly. |

For damaged, truncated and foreign files on the abandoned-copy path, the repair no longer mistakes failure to recognize ownership for evidence of absence. Removing the target from configuration does not erase the remnant from the protection result. Its inventory remains relevant to alias refusal while `may_exist` is true.

The permanent skip of `ownership_unproven` also means that later completion, repair or external removal of that file does not automatically reconcile the row. This is conservative retained uncertainty, not a new claim of absence; an eventual authorized reconciliation path remains necessary.

## 5. Assessment of the mechanisms and stated limits

| Mechanism or reading | Assessment |
| --- | --- |
| **I-20: bound between steps** | A legitimate, explicitly limited cancellation claim, not proof of D4’s absolute maximum. The two new checks work at their named boundaries. F-I5U-05 prevents claiming complete boundary coverage. |
| **I-21: exclusive local folder** | The restriction is explicit and identified as beyond proposed profile §3.5. The check runs before each run’s build/cleanup. It observes names, not exclusive access. |
| **I-22: replacement window and header imitation** | The current wording covers arbitrary suffixes following a matching header and replacement between inspection and deletion. I agree those are disclosed claim limits, not independent grounds for NO-PASS here. Header recognition must still not be described as cryptographic ownership proof. |
| **I-31: observed, not reserved, space** | The concurrency limitation and unproven estimate are honestly stated. F-I5U-01 and F-I5U-04 concern wrong or omitted observations, not consumption racing a valid observation. |
| **I-33: one remote per provider type** | A conservative restriction rather than proof of physical identity. It can refuse independent accounts/folders, and historical provider-held copies can keep that refusal active. Those availability costs are disclosed. |
| **Unresolved identity** | The relevant-holder predicate now covers configured identities and historical identities with live or possible copies. Its unresolved branch applies regardless of the due target’s kind. |
| **Wrappers and alias chains** | The listed wrappers, missing names/configuration, excessive alias depth and ordinary unsupported connection-string/on-the-fly forms become unresolved. Supported alias composition still needs F-I5U-01. |
| **`_on_host_volume()`** | For the correctly resolved path, comparing `st_dev` detects the protected filesystem; failure to stat conservatively requests a host-volume check. No independent defect was established in this helper. It cannot compensate for a wrong `storage_dir`. |
| **Preflight rebinding comparison** | `_binding()` consistently detects the configured class/locator changes reviewed here. Physical alias detection remains a separate operation. |

The local exclusive-folder check also refuses harmless unrelated entries, such as a `notes.txt` file or a `lost+found` directory. That is stricter than necessary for an exclusive create, but consistent with the newly stated folder restriction. It is a nonblocking availability cost for owner disposition.

The earlier build-before-cleanup availability cost remains: abandoned copies inside the allocation can prevent the next build from fitting, while automatic cleanup waits for a successful build. The review does not authorize moving cleanup before admission again.

## 6. Evidence assessment and decision

Static enumeration and digest checks establish:

- **88** backup test methods, including **9** in `FourthRepairs`.
- **65** selected increment-5 mutant definitions.
- Every selected edit anchor occurs exactly once in current source.
- Every selected mutant’s edit digest matches its committed record row.
- The recomputed source-tree digest matches the record:

  `004043f8632070a4fc2a8fd046c0dccc5a2655bae0c82a19803a2824726ed4cc`

The committed record reports **249 passing control tests, 64 intended kills, one incidental kill and no survivors**. These are reviewed reported results, not independently reproduced results. `r5_11` remains incidental.

The four re-anchored mutants still remove their named rules. In particular, `t5_03_provider_type_ignored` retains the unresolved-holder predicate, so it now isolates the same-provider restriction as described.

The existing evidence does not discriminate:

- alias-to-`local:` composition with a relative suffix;
- loss of the writer-lock session while its worker continues publication;
- production protection classification of a local-backed rclone target;
- reserve admission for the local download-verification fallback;
- expiry/session loss across the log-to-configuration boundary.

P-14 remains useful evidence for its recorded direct-upload sequence, immediate visibility, one interrupted transfer and the owner’s subsequent web-view observation. It does not qualify this writer’s partial-name/move sequence, corpus-scale archives, all interruption points or physical provider erasure.

**Decision: NO-PASS for increment 5 within its stated scope.**

F-I5U-02 supplies a concrete trajectory that deletes the last current archive while leaving its current inventory row. F-I5U-03 independently reports machine-loss protection for a copy on that same machine. F-I5U-01 and F-I5U-04 leave archive-owned local writes outside the intended admission checks.

This decision does not depend on rejecting the disclosed exclusive-folder, observe-only-reserve or blocking-call limits. It does not ratify profile 0.55, accept implementation, pass Gate 0, qualify the deferred restore/deletion behavior, or authorize deployment.

## 7. Disclosures for this review

**Material findings.** F-I5U-01 through F-I5U-04 are material implementation findings concerning copy preservation, truthful protection and resource admission. F-I5U-05 is nonblocking lifetime-contract residue. No new scientific-formulation or numerical-method defect was established.

**Realized results.** I produced no backup, restore, test, mutant or provider execution results. I reviewed the committed test/mutant summary and P-14’s realized observations, and produced this technical review evidence. Executed local checks were file reads, hashes, AST-based enumeration and static anchor/digest comparisons; no implementation or mutant module was imported or executed.

The examined envelope covered repaired ownership/accounting, configuration binding, target identity, local-space admission, build boundaries, writer exclusion, protection projection and the relevant parent contracts. Material areas not independently exercised include raw execution logs, real session termination, concurrent I/O, resource exhaustion, actual mounts, credentials, provider behavior, complete restore, purge/key destruction and process isolation. Materiality was judged by preservation of recoverable evidence, truthful loss statements and conformance to the stated resource/lifetime boundaries.

**Variants.** I assessed one current implementation package against four historical review records and inspected 65 mutant definitions and their reported outcomes. I considered multiple source-level trajectories, including relative/absolute aliases, local/remote storage and session-loss interleavings. I created and ran zero code variants and performed no experimental survivor selection or held-out evaluation. The author’s complete earlier trial and selection history was not reconstructed; 65 is the current recorded mutant set, not a historical trial total.

**Recorded-tension search beyond the preceding reviews.** I freshly searched local `workplans/` and `history/` using current D1/D2 filenames, D1 1.20–1.22 and D2 1.3/1.7–1.11 predecessor names, and finding identifiers including TE-R11, TE-R17, V4-12, V4-15, F-D122-01, F625-01 and SC-P6-01. I also followed R-19, R-20 and F621-01 through the closure ledger, item-level record, 6.26 review and owner ratification. Filename discovery did not establish a separate native issue/tension home or initialized PEM root.

Focused reading covered D1’s historical-read/restore incompleteness rule, its scope and open challenges; D2’s retrieval scope and units; the current ratifications; and the following recorded dispositions:

| Binding and records | Recorded entries and asserter |
| --- | --- |
| **D1 1.22 §0.1, F-D122-01** | Codex/Astra’s AI review records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next revision. |
| **D2 1.11 §2, F625-01** | Codex’s AI review records the omitted model-token unit in a grouped cell. Owner D-135, recorded by Claude, treats it as editorial debt; the defining equation governs. |
| **Earlier D1/D3 propagation and terminal-warrant chain: TE-R11, TE-R17, V4-12** | The Astra closure ledger records these open. Owner D-148, recorded by Claude, explicitly defers them and requires D1 reopening before reliance on those capabilities. Deferral is not technical closure. |
| **SSDS exchange chain: V4-15** | The ledger records it open. Owner D-149 defers it to the integrating slice; no accepted exchange mapping follows. |
| **R-19 and R-20** | The original ledger records incomplete closure. The later Astra item record establishes bounded R-19 closure and retains R-20 residuals. The 6.26 Astra review records the latter’s candidate-text dispositions, followed by owner ratification. These are documentary dispositions, including declined recommendations. |
| **Retrieval evidence: F621-01** | The earlier ledger and 6.25 ratification retain it open. The 6.26 review records the T148 wording repair, subsequently ratified. Runtime or scale qualification does not follow. |
| **SC-P6-01 and D2/D3 context allocation** | The recorded challenge is answered at accepted design level by the 6.25 ratification; operational/runtime qualification remains separate. |

The search found no additional unraised D1/D2 tension that changes this backup decision. It was a bounded search, not a reconciliation of every historical match. Native external issue trackers, original owner conversations and external integration repositories were not accessed. Asserters above follow the records’ attribution; a writing account was not treated as proof of the human or agent behind it.

Memory supplied review-discipline guidance only. Current package identities, authority bindings and defect conclusions were checked against repository files and the cited upstream sources.

