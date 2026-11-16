# UPMS Slice 1a-core Increment 5 Fifth Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI GPT-6 family; GPT-6 Astra as identified by the supplied invocation. The backend model identifier is not independently exposed to this review.  
**Harness:** Codex CLI, read-only tools.  
**Date:** 16 November 2026.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied.

This review is outside the stated Claude/Anthropic author family. It is not blind: the repair explanations and preceding reviews were available. Shared assumptions across successive OpenAI-family reviews remain a common-mode limitation.

No repository file was created, edited, renamed or deleted. No tests, mutants, backup operations or provider probes were run. This final message is the review record for the caller to save.

## 1. Files, hashes and authority

**All 33 supplied SHA-256 values match.** The implementation, README, tests and mutant-record hashes were checked again before completion and remained unchanged.

Paths below are relative to the repository root. In the first table, `W/` means `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `W/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `W/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` |
| `W/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `W/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` |
| `W/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md` | `8d213de331e29a6bad144a8e71c17aae744bfb22fedcd224b901f6ed0e286697` |
| `W/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` |
| `W/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` | `fb7f1463ad58911513094fb7db4c6680cfd01adc885a2575585bc25ec34ac8f8` |
| `src/upms/README.md` | `d2b4d35080cfcdc39caac31bff6fb84d96bd9b14a4497da78192da22752e5f65` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `5bcb559ad2a25986ecc95d1990b5e7699ac2570be57147f3f1e5bacc040c5fad` |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `be965213d029284b7bb94dc3977cf13498dbe9013c5117f64caaa3c9828dda90` |
| `tests/review_mutants.py` | `c18a82a0a8852401de9d5fd57b22793e76be99e7409aa48cb1894da0d74b9384` |
| `tests/review_mutants_result_increment_5.md` | `94615e9089df13279753e7e700316c4ff5f4dd42e57a47a55a4ea37f09a73b33` |
| `tests/README.md` | `6141f5fe0f22d40e5cc59ea03d8ebd80f1fb8d052effdad2fb9b5929b42c15a4` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

Additional authority and tension records inspected, with filenames relative to `workplans/active/` unless otherwise shown:

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `history/SEMANTIC_EVOLUTION.md` — repository-relative | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |

The governing implementation contract is D4 0.48, with core 6.29 §12.7 and evidence 1.50. Profile 0.55 remains proposed. The review concentrates on the repaired mechanisms and their immediate consumers; hashing a file does not imply exhaustive review of every clause or function.

## 2. SERIOUS CHALLENGE

**None newly established against accepted D1, D2 or D3 authority.**

The blocking findings below are D4 implementation defects under coherent existing requirements: identify the storage actually used, apply admission there, and report only protection established by a verified write.

The prior repair of SC-I5S-01 remains intact: target recovery follows a successful build, and a staging-reserve refusal does not first mutate inventory or targets.

## 3. Findings

All counterexamples below are **source-derived trajectories, not executed experiments**.

### F-I5V-01 — High, blocking: alias normalization can still identify the wrong local directory

**Owner:** D4 implementation.  
**Location:** `src/upms/backup.py:186–229` (`_join`, `_resolve`, `storage_dir`), `1193–1204` (preflight), `1053–1062` (publication admission); README I-31 and I-33.

The empty-root repair is correct for the reviewed ordinary relative/absolute suffixes. However, `_join` concatenates components without reproducing rclone’s lexical cleaning.

**Concrete counterexample:**

Assume these existing paths:

```text
data directory:       /srv/upms
symlink:              /srv/upms/link -> /mnt/other/child
actual backup folder: /srv/upms/backups
other folder:         /mnt/other/backups
```

Configure:

```ini
[base]
type = local

[via]
type = alias
remote = base:/srv/upms/link/..
```

The UPMS remote target names `via`, path `backups`, backend `local`. Its configured path contains no `..`, so `_check_target` accepts it.

The resulting interpretations differ:

```text
UPMS:
  _join("/srv/upms/link/..", "backups")
  -> "/srv/upms/link/../backups"
  realpath(...)
  -> "/mnt/other/backups"

rclone:
  JoinRootPath("base:/srv/upms/link/..", "backups")
  -> "base:/srv/upms/backups"
```

Rclone’s alias implementation delegates to `JoinRootPath`; that function uses Go’s lexical `path.Join` before the local backend accesses the filesystem. UPMS instead lets `realpath` follow the symlink before interpreting the parent component. This conclusion follows from the inspected v1.76.0 source, matching P-14’s rclone version. [Alias implementation](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/backend/alias/alias.go), [path joining implementation](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/fspath/path.go).

Consequences:

- Publication writes **inside the allocation**, but its `storage_dir` identifies the other folder. If that folder is on another device, neither allocation nor host-volume admission runs for the actual destination. If it shares the host volume, only volume admission runs.
- With allocation headroom below `built.size` but adequate host free space, publication proceeds and breaches the allocation’s reserve. No concurrent writer is necessary.
- A direct local target for `/srv/upms/backups` also compares unequal to this alias, defeating the shared-place check.

An alias directly naming `/srv/upms/link/..` has the same issue when joined with a nonempty suffix.

**Bounded repair:** Make supported alias composition use rclone’s normalization order before filesystem resolution, or refuse ambiguous/noncanonical alias roots as unresolved. Preserve the empty-root relative-path repair. Apply one resulting identity to alias checks and admission. Cover parent components in alias roots, symlinks, direct-local aliases and chains.

Given the repeated resolver defects, prefer a deliberately restricted, accurately implemented subset over another isolated string special case.

### F-I5V-02 — High, blocking: current rclone configuration can promote an old local copy to verified off-machine protection

**Owner:** D4 implementation.  
**Location:** `src/upms/backup.py:256–266` (`off_machine`, `_binding`), `269–281` (configuration projection), `1148–1158` (history), `1364–1419` (protection); inventory write at `525–559`; README I-35 and I-37.

The new classification describes where a target name resolves **now**. It is not bound to where a particular copy was written and verified.

**Concrete counterexample:**

1. Target T is class `remote`, naming alias `via`. Its alias resolves to an absolute local directory on the instance’s machine.
2. A normal run writes and verifies archive N there and records N `current`.
3. The owner changes `via` in the external rclone configuration to resolve to `gd:backups`, an empty folder on Google Drive. Alternatively, `protection` is called with another configuration file giving `via` that meaning.
4. No archive is uploaded to Drive. The canonical target locator and all its historical `_binding()` values remain unchanged.
5. `protection` reads N’s old current row. `off_machine(T, dump)` now returns true because the supplied configuration resolves `via` to `drive`.
6. The statement selects N as `newest_verified_off_machine`, returns the `verified_off_machine` loss row, and can suppress the no-off-machine-copy warning.

N still exists only on the original machine. Losing that machine loses everything.

This does not require a localhost provider, so I-37’s disclosed provider-location assumption does not cover it. Nor does the immutable class/locator guard detect it: the rclone name is unchanged while its meaning changes. `_history()` similarly resolves every historical configuration through the current dump.

**Bounded repair:** Do not upgrade a copy’s verified location from present configuration alone. Bind the non-secret resolved target identity and off-machine classification to the verified write, and invalidate or conservatively exclude dependent copies when that binding changes or cannot be established. Preserve historical locations for cleanup. Require a new target incarnation or actual verification at the new location before claiming its protection.

Credential refresh must remain distinguishable from a location change; copying credentials into canonical records or archives is not a repair.

### F-I5V-03 — Medium, nonblocking within the disclosed execution limits: parent lifetime is not transfer lifetime

**Owner:** D4 writer/adapter lifecycle and its documentation.  
**Location:** `src/upms/backup.py:1217–1237` (`Writer.run`), `784–811` (rclone subprocess and upload), `969–991` (cleanup); README I-26 and I-36.

The file lock removes the original lost-advisory-session interleaving while the Python writer remains alive. The stronger statement that its death means its transfers can no longer act is unsupported.

Python launches rclone as a separate process, with the default descriptor-closing behavior and no explicit inheritance of the lock descriptor. Linux `flock` persists while its open-file description remains referenced; the rclone child does not retain this reference under the current invocation. [Python 3.12 subprocess documentation](https://docs.python.org/3.12/library/subprocess.html#subprocess.Popen), [Linux flock documentation](https://man7.org/linux/man-pages/man2/flock.2.html).

**Concrete counterexample:**

1. A records a claimed upload and launches rclone.
2. A’s Python process is killed while rclone is still uploading or awaiting completion. No configured supervision in this module terminates or waits for that child.
3. A’s file descriptor and database session disappear. B acquires both locks and enters recovery.
4. B observes the claimed name absent and records the abandoned remote copy `provider_held`, clears its claims and records `verified_removal`.
5. A’s surviving child completes the upload afterward. A visible archive or partial name appears after recovery has treated the managed name as removed. `recover()` does not revisit a `provider_held` row.

`may_exist=True` remains conservative, so this trajectory does **not** establish loss of the last current archive or a false assertion that all bytes were destroyed. It does refute the unconditional transfer-exclusion statement.

**Bounded repair:** Correct I-36’s claim now. Before claiming process-crash recovery, extend exclusion through outstanding mutating children—for example, explicitly retaining the lock in those children—or provide supervision that establishes their termination before successor cleanup. Address pending provider effects separately where the adapter cannot establish their completion.

I treat this as nonblocking for this review’s explicitly unqualified process-kill envelope, not as closure of crash behavior. The future separate `upms-backup` process must preserve this obligation.

### F-I5V-04 — Low, nonblocking: the combined key-export mutant does not establish both boundary checks

**Owner:** D4 evidence.  
**Location:** `tests/test_backup.py:1870–1890`; `tests/review_mutants.py:588–595`; production checks at `src/upms/archive.py:512` and `525`.

The combined mutant legitimately tests the property “a pin lost during key export prevents the key part from being written.” It does not establish that either individual check prevents **all further reads and writes**.

**Concrete counterexample to the stated masking explanation:**

Remove only the check at line 512. After the test terminates the pin session during key export, execution reads `canonical.backup_config` at lines 513–518 before line 525 detects the loss. The test still passes because it checks for `pin_lost` and absence of the key-part write; it does not observe whether configuration was read.

Conversely, losing the pin during the configuration query or key encryption would distinguish the second check, but the current stimulus loses it earlier.

**Bounded repair:** Describe the combined mutant’s actual discrimination narrowly. If claiming coverage of each boundary, separately observe refusal before the configuration query, and inject loss after the first check but before the key-part write to discriminate the second. No production-code failure follows merely from the current test limitation.

## 4. Disposition of F-I5U-01 through F-I5U-05

| Prior finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5U-01** | **Original empty-root counterexample closed; resolver family remains open** | Relative direct-local and alias-to-bare-local paths are unresolved; ordinary absolute suffixes resolve correctly. F-I5V-01 supplies a different supported composition that still identifies the wrong directory. |
| **F-I5U-02** | **Original advisory-session-loss counterexample closed within the shared-directory scope** | The file lock surrounds `_run`, including build, recovery, publication and policy deletion. Losing the separate advisory session does not release it; unlock errors are suppressed. Parent-death/child-survival remains F-I5V-03. |
| **F-I5U-03** | **Static classification counterexample closed; historical binding remains open** | With an unchanged configuration, local-backed, alias-to-local and unresolved remotes do not count off-machine. No configuration gives conservative classification. F-I5V-02 permits a false upgrade after configuration changes. |
| **F-I5U-04** | **Closed for the identified local-download defect** | Provider-hash verification checks listing size and hash. The fallback streams into a bounded read buffer, counts bytes, requires successful process exit and matching size/hash, and writes no local archive copy. The timer kills a stalled direct child. |
| **F-I5U-05** | **Named missing checks repaired; evidence qualification remains** | Checks precede the configuration read, key-part write and step 5. Both deadline expiry and loss of the pin session fail `_check_deadline`. F-I5V-04 limits what the combined mutant establishes. |

For F-I5U-04, source inspection also covered short, overlong, differing and nonzero-exit streams: each fails verification. The size-mismatch assertion in the new test is rejected by the listing-size check; it does not independently exercise a short streamed body.

For F-I5U-05, inspection covered the check sites before both dumps, each payload iteration, the key stage, configuration read, key-part write, prefix wait, log-part write, step 5, compression, archive encryption, final-file creation and final completion processing. These are checkpoints around groups of operations, not interruption guarantees for each individual call within those groups.

## 5. Claim limits

| Reading | Assessment |
| --- | --- |
| **I-20 — checkpoint enforcement** | Acceptable as a disclosed limit for this scoped review. Blocking calls are not cancelled at the pin deadline. This is not qualification of a strict wall-clock maximum or future purge integration. |
| **I-21 — exclusive target folders** | The restriction and its inability to prove exclusivity are stated honestly. Profile 0.55 remains proposed. Neither blocking counterexample requires a foreign writer. |
| **I-22 — header-based ownership** | The disclosed header-imitation/replacement boundary is understood. Unrecognized claimed files remain retained and reported. No new counterexample to that bounded rule was established. |
| **I-31 — observed space, not reservation** | Acceptable as a stated limitation put to the owner. F-I5V-01 is a wrong-destination observation, not another writer consuming space after a correct check. Streaming verification removes the earlier extra local copy. |
| **I-33 — conservative identity restrictions** | Refusing relative local paths, unresolved holders and listed wrappers is sound. The same-provider restriction is conservative. Accepted alias compositions still require F-I5V-01, and historical resolution requires F-I5V-02. |
| **I-36 — writers sharing one data directory** | The host/directory scope is an honest claim limit and is not itself a NO-PASS. Equating parent death with termination of its child transfers needs F-I5V-03’s qualification. |
| **I-37 — provider assumed off-machine** | I agree this is a claim limit rather than, by itself, a NO-PASS. It does not justify assigning an old copy the location of a newly changed configuration. |

The deferred restore steps, containment, deletion-copy completion states, triggers and credential-isolated backup process remain outside this decision. Their later implementation must not inherit stronger guarantees than these mechanisms supply.

## 6. Evidence assessment and decision

Read-only structural inspection established:

- **96** test methods in `tests/test_backup.py`, including **8** in `FifthRepairs`;
- **73** increment-5 mutant definitions;
- every selected mutant’s original anchor occurs exactly once in the current source;
- every selected mutant’s edit digest matches the committed result row;
- the independently recomputed source-tree digest matches the record:

```text
a7222c56c1fb758a983a1e1898ccae3cd618f6352e416f1fee53ea79403fb08c
```

The committed record reports **257 passing control tests, 72 intended kills, one incidental kill and no survivors**. These are reviewed reported results, not independently reproduced outcomes. `r5_11` remains incidental.

Removing both writer locks is a reasonable mutant for ordinary serialization when either alone masks the other. The session-loss test separately exercises removal of the file lock. Its two threads and three-second exclusion observation do not establish process-death behavior.

The explicit `off_machine_stand_in` contexts clarify the three earlier tests’ assumptions. They do not qualify actual off-machine storage. P-14 remains evidence for its direct-upload sequence and observed provider visibility; it does not exercise this writer’s partial-name/move sequence or historical configuration binding.

**Decision: NO-PASS for increment 5 within its stated scope.**

Two concrete counterexamples independently support that decision:

1. **F-I5V-01:** a permitted alias root makes admission inspect a different directory from the one receiving the archive.
2. **F-I5V-02:** changing an alias’s external configuration causes an archive that remains local to be reported as verified off-machine.

The decision does not rest on rejecting the declared host, provider-location, exclusive-folder, observe-only-reserve or blocking-call limits. It does not ratify profile 0.55, accept implementation, pass Gate 0, qualify deferred behavior or authorize deployment.

## 7. Disclosures for this review

**Material findings.** F-I5V-01 and F-I5V-02 are blocking implementation findings concerning resource admission, target identity and truthful protection. F-I5V-03 is a lifecycle/claim residual; F-I5V-04 is a nonblocking evidence limitation. No new scientific-formulation or numerical-method defect was established.

**Realized results.** I produced and ran no backup, restore, test, mutant or provider execution results. I reviewed the committed mutant summary and P-14’s realized observations and produced this technical review evidence. Executed checks were file reads, hashes, source searches and AST-based enumeration/anchor comparisons; no implementation or test module was imported or executed.

The examined envelope covered target resolution, admission, writer exclusion, publication/recovery consumers, protection projection, streaming verification, pin checkpoints, relevant inventory fields and governing contracts. Material areas not independently exercised include raw test logs, PostgreSQL behavior, actual symlink fixtures, process termination, provider requests, filesystem exhaustion, credentials, full restore and purge/key destruction. Materiality was judged by preservation of recoverable evidence, truthful loss statements and conformance to declared resource and lifetime boundaries.

**Variants.** I assessed one current implementation package, five historical review records and 73 current mutant definitions with their reported outcomes. Source-level comparisons included relative/absolute aliases, chained aliases, lexical versus symlink-aware normalization, unchanged versus changed rclone configuration, session loss versus process death, and verification success/failure paths. I created and ran zero executable variants and performed no experimental survivor selection or held-out evaluation. The author’s full historical trial count and selection history were not reconstructed; the current mutant count is not a total across all rounds.

**Recorded-tension search beyond the previous reviews.** I freshly searched local `workplans/` and `history/` using current D1/D2 owner filenames and predecessor names covering D1 1.20–1.22 and D2 1.3/1.7–1.11, plus the finding identifiers below. I inspected current ratifications, D1’s F-31 restore-incompleteness rule and open challenges, D2’s retrieval-only scope, the closure ledger, item-level closure record, 6.26 review and semantic history. Filename discovery found no separate local native issue/tension home or initialized PEM root.

| Binding / tension | Recorded entries and asserter |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Codex/Astra’s AI review records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next revision. |
| **D2 1.11 §2 — F625-01** | The Codex review/closure ledger records the omitted model-token unit. Owner D-135, recorded by Claude, retains it as editorial debt; the defining equation governs. |
| **D1 propagation and terminal-warrant chain — TE-R11, TE-R17, V4-12** | The Astra ledger records open scope. Owner D-148, recorded by Claude, explicitly defers the capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | The ledger records the missing mapping open. Owner D-149 defers it to the integrating slice; no accepted exchange mapping follows. |
| **R-19 / R-20** | The original ledger records closure gaps. The later Astra item record establishes bounded R-19 closure and retains R-20 residuals. The 6.26 Astra review records documentary disposition of those residuals, including declined recommendations, followed by owner ratification. |
| **Retrieval evidence — F621-01** | Earlier records retain the T148 wording defect. The 6.26 review records its candidate-text repair, subsequently ratified. This is not runtime or scale qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and 6.25 ratification record an owner-decided design response; operational closure remains dependent on implementation and runtime evidence. |

This bounded search found no additional unraised D1/D2 tension changing the backup decision. It did not re-adjudicate every historical finding. External issue trackers, original owner conversations and external integration repositories were not accessed. Attribution above follows each record’s stated asserter, not the account that wrote the file.

Memory supplied review-discipline guidance only. Current authority, package identity and defect conclusions were checked against repository files and the cited upstream sources.

