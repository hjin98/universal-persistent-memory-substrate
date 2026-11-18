# UPMS Slice 1a-core Increment 5 Eighth Repairs Review (Astra)

**Reviewer:** Codex AI reviewer, OpenAI family. Requested model: **GPT-6 Astra**, as specified by the caller’s invocation; that identifier is not independently attested by this review.  
**Harness:** Codex CLI, read-only review.  
**Date:** 18 November 2026, America/Chicago.  
**Governing protocol:** SSDP 7.2.1; no task-specific `protocol_version` override.

The author is identified as Claude, Anthropic family. This is outside-family review, but it is not blind: the repair explanations, previous reviews and reported test results were available. Repeated use of the same reviewer family leaves common-mode limits.

## 1. Files, hashes and review boundary

**All 36 supplied hashes match**, including a final recheck. No tests or mutants were run. No repository files were created, changed, renamed or deleted. The caller will persist this response as the review record.

In the following tables, `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` |
| `active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` |
| `active/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` |
| `active/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md` | `8d213de331e29a6bad144a8e71c17aae744bfb22fedcd224b901f6ed0e286697` |
| `active/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` |
| `active/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` | `fb7f1463ad58911513094fb7db4c6680cfd01adc885a2575585bc25ec34ac8f8` |
| `active/UPMS_Slice_1a_Core_Increment_5_Fifth_Repairs_Astra_Review.md` | `afbee624c8afc80426e20ad28f92657b05a57b3377a10b7dc8ae585d9229fb06` |
| `active/UPMS_Slice_1a_Core_Increment_5_Sixth_Repairs_Astra_Review.md` | `f105c9ed4c1a6ba63dcf675349214979fa7a1e18b0de970a5a97f32e461098ef` |
| `active/UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` | `6081a9e5b72e8246fda2f5c45c5f91730eed0533baa81793b` |
| `src/upms/README.md` | `8af67c4c7e97dd2b8d6aece1d0035ffbef77c379a01d3aa3611d63febfa5d81e` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `65ec9b9679b648bfe63e06438855c6da9636364184256a636dcd4e90886e4591` |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `e621ae3e8e90d0d6e22dcce98c1d544842565041b51f2c04cd9f70d2214fe0b5` |
| `tests/review_mutants.py` | `12a1b3be3da1a5ff9c97f9c13bb2b0ce831d699b55b0bc21c30d4d8ee70787ae` |
| `tests/review_mutants_result_increment_5.md` | `c41fd29737cf3b4d0589958763a3a9551910b2621c7ca8c9a0232acb6b8e767c` |
| `tests/README.md` | `8ee4935e7a1f260213c241f610062cb85611694e39b52d6ff31dd2b5b7406e31` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

**Correction to the shortened entry above:** the complete verified hash of `UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` is:

`6081a9e5b72e8246fda2f5c45c5f91730eed0533baa81793b`

Additional inspected bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_5_Eighth_Repairs.md` | `f17f94cd91258a45b37c6ac2a16cf0c9d6d1cb94475de321bbdfcbb8d500e712` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |

The review concentrates on the repaired configuration lifecycle and its consumers. Comparison with the preceding package confirms that only `backup.py`, the implementation README, backup tests, mutant definitions/result and tests README changed among its supplied files. Previous findings and dispositions support the unchanged surfaces; this is not a fresh exhaustive audit of every implementation line.

Accepted-current authority remains the owner-bound D1 1.22, D2 1.11, core 6.29 and D4 0.48/evidence 1.50. Profile 0.55 remains proposed.

## 2. SERIOUS CHALLENGE

**None newly established.**

The repairs preserve the accepted distinction between a declared destination, a verified destination and the recorded protection of an existing copy. They introduce no demonstrated contradiction requiring D1, D2 or D3 reopening.

The claim limits discussed below remain limits for the owner’s decision. This review does not ratify them as replacements for the complete deployment contract.

## 3. Findings

### F-I5Y-01 — Low, nonblocking: closing the original descriptor can escape the advertised failure return

**Owner:** D4 implementation.  
**Location:** `src/upms/backup.py:330–340`, especially `os.close(fd)` at line 340; caller at line 1384.

**Concrete counterexample:** The original opens and passes its checks, but closing its descriptor raises `OSError`, for example an I/O error. The close occurs in the `finally` outside the preceding `except OSError` handler. The helper therefore raises instead of returning `(None, None)`. `_run_with` is never entered, so the run aborts instead of reaching its ordinary unresolved-target outcomes. `close(2)` documents error returns, including `EIO`. [Linux close documentation](https://man7.org/linux/man-pages/man2/close.2.html).

This does **not** recreate F-I5X-01: no usable original pathname escapes. It also leaves no temporary credential copy, because directory creation has not begun. Its consequence is an exceptional API outcome and loss of that attempt, not false protection or unsafe publication.

**Bounded repair:** Include the source-descriptor close in the acquisition failure boundary and return no configuration when it fails. Do not blindly retry `close` on Linux. Add a focused close-error check if this failure-return contract is retained.

### F-I5Y-02 — Low, nonblocking: configuration-lifecycle descriptions still overstate the implementation

**Owner:** D4 implementation documentation.  
**Locations:** `src/upms/README.md:94` (I-26), `:106` (I-38); `src/upms/backup.py:315–318`, `:374–377`, `:868`. Relevant implementation: `:370–371`, `:382–395`, `:1387–1389`.

**Concrete counterexamples:**

- I-26 and the adapter docstring still say the configuration is “never copied.” An ordinary successful run now creates precisely such a copy.
- A copy remains after removal fails with a persistent filesystem error. The next run’s `rmtree(..., ignore_errors=True)` encounters the same error and returns without removing it. I-38’s statement that the next run removes the leftover is stronger than the implemented retry.
- If the supplied configuration moves to another parent, the sweep visits only the new parent. It does not reclaim leftovers beside the old configuration.

These are documentation and observability limitations. Cleanup is attempted, and the request explicitly permits residue where removal itself fails. They do not reopen the original failure-before-cleanup defect.

**Bounded repair:** Replace “never copied” with the current per-run-copy description. Describe cleanup as an attempted removal, retried by a later enabled run using the same parent and recognized tenant-name format. State that persistent failures can leave private residuals and are currently suppressed. Legacy directories without a tenant identifier are likewise not covered by this sweep; they must not be deleted indiscriminately to strengthen the claim.

## 4. Dispositions

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5X-01** | **Closed** | Every ordinary rejection returns `(None, None)`; no branch returns the original configuration path. Later creation or permission correction cannot make the rejected original usable by this run. F-I5Y-01 can abort acquisition but cannot restore fallback. |
| **F-I5X-02** | **Closed** | The write loop advances by the returned count, rejects no progress, synchronizes and closes the output, and checks its size before handover. Read-size mismatch rejects acquisition. The identified valid-prefix short-write trajectory no longer publishes. |
| **F-I5X-03** | **Closed for the identified cleanup-ownership defect** | The helper owns cleanup after directory creation until handover; `_run` owns it afterward. Output-open, write, synchronization, output-close and size-check failures reach helper cleanup. Actual removal remains conditional on filesystem success; F-I5Y-02 records the wording limitation. |
| **F-I5X-04** | **Closed** | Nonblocking acquisition reaches the descriptor-based nonregular-file rejection without waiting for a FIFO writer. Type, owner and group/other-permission checks remain. |
| **F-I5W-01** | **Closed within the stated scope** | Preflight and target operations use the same successfully acquired copy; rejected acquisition supplies no operational configuration. The fallback and incomplete-write routes identified by the eighth review are removed. |
| **F-I5W-02** | **Remains closed within its previous envelope** | The relevant-copy filter and empty-attempt recovery are unchanged. This repair does not reintroduce placeholder classifications as evidence of retained bytes. |

## 5. Mechanisms and limits checked

### Configuration acquisition and handover

The return-path inspection supports the following:

- Missing configuration, failed open, failed descriptor checks, read errors, size mismatch and directory-creation errors yield no usable path.
- The source bytes come from the checked descriptor.
- A successful output consists of the entire collected byte sequence. Short reads are accumulated; short writes are resumed.
- No output path is returned until synchronization, output close and the size check succeed.
- Failures after directory creation enter the helper’s cleanup `finally`.
- Successful handover is followed immediately by the caller’s `try/finally` around `_run_with`.

There is one ordinary failure-return asymmetry, F-I5Y-01. It fails closed.

The source is read **to EOF and then compared with its initially reported size**. This is not a size-bounded read or proof of an atomic source revision under concurrent in-place rewriting. A same-size rewrite need not be detected. The property established here is that subsequent preflight and transfers share the copied bytes; this review does not promote the size comparison into a filesystem snapshot guarantee.

`O_NONBLOCK` repairs the FIFO-open problem. On Linux it does not make regular-file I/O nonblocking or impose a deadline. It therefore does not undermine the ordinary regular-file read loop, but it also supplies no general storage-stall guarantee. [Linux open documentation](https://man7.org/linux/man-pages/man2/open.2.html).

### Sweep ownership and confinement

`_sweep_snapshots` uses:

1. The supplied configuration’s parent.
2. An escaped exact tenant prefix.
3. A full match with exactly eight suffix characters.
4. `lstat`, followed by a directory-type check.
5. `rmtree` only on the selected directory.

Other tenants’ names, partial prefix matches, wrong-length suffixes, ordinary files and top-level symbolic links are skipped. A symbolic link inside a genuine selected directory is removed as a link rather than traversed. Python uses a descriptor-based, symlink-attack-resistant `rmtree` where the platform supports it; that behavior is platform-dependent. [Python 3.12 shutil documentation](https://docs.python.org/3.12/library/shutil.html#shutil.rmtree).

The ownership basis is the reserved naming convention inside the private backup directory. The sweep does not authenticate creation provenance or check the selected directory’s UID. It is not a safe general-purpose cleaner for a directory writable by unrelated actors, nor a confinement proof against privileged mount manipulation. I-38’s private-parent precondition matters.

The sweep executes under the same tenant archive lock as acquisition and publication. Within I-36’s shared-data-directory execution envelope, another live writer of the tenant cannot own a snapshot while this sweep runs. Different tenants are excluded by the name filter.

A killed writer’s surviving rclone child is different: it may still refer to the old copy after the parent’s lock disappears. The sweep does not fix that lifecycle. I-36 expressly excludes it, and the deferred process supervisor remains its owner.

### Run ordering and consumers

The inspected order is:

`archive locks → configuration lookup → sweep → copy → _run_with → copy-removal attempt → lock release`

The sweep precedes creation of this run’s copy, so it cannot select that newly created directory. Its housekeeping does not change an archive target or canonical record before reserve admission.

The preflight dump, historical resolution, alias checks, adapter construction and local-space classification receive the copied configuration. All four rclone subprocess-launch sites use their supplied `--config` and the restricted environment. Recovery, publication, verification and policy deletion use the resulting adapter. No consumer silently substitutes the original path or a default configuration after rejection.

### Stated limits

| Reading | Assessment |
| --- | --- |
| **I-20** | Agree it is an explicit checkpoint/deadline claim limit. Strict cancellation inside blocking operations and future purge/key-destruction integration remain unqualified. |
| **I-21** | Exclusive folders and the limits of listing-based detection are stated honestly. Profile 0.55 still needs owner acceptance. |
| **I-22** | Header-based ownership and the copied-header/replacement exclusions remain explicit. No new in-envelope counterexample was established. |
| **I-31** | Agree that observed space is not reserved space. The enforced-budget question remains with the owner; it does not reopen the repaired configuration write. |
| **I-33** | Conservative unresolved-holder refusal and the one-provider-type restriction remain accurately described. Definitely empty attempts remain excluded from retained-copy evidence. |
| **I-36** | Shared-directory exclusion and parent-death/child-survival limits remain explicit. The new sweep inherits them. |
| **I-37** | On/off classification is not full destination identity. Between-run provider/account/folder and local-to-local repoints remain disclosed limits, as does a provider hosted locally. |
| **I-38** | The private-parent deployment precondition and unprobed refresh-token assumption are honestly stated limits. Cleanup wording needs F-I5Y-02, and the universal failure-return wording has F-I5Y-01. |

I agree that these expressly bounded claims, put to the owner, are not independently reasons for NO-PASS under this request. None establishes deployment qualification.

## 6. Evidence and decision

Static checks independently established:

- **106** backup test methods, including **four** in `EighthRepairs`.
- **86** increment-5 mutant definitions.
- Every mutation anchor occurs exactly once in the current source.
- Every recorded edit digest matches its definition.
- The current source-tree digest matches the committed record:

  `460f028d5434f77a34839d82854625453bf325bbd78a5142d9d1ec46fdec06c9`

The record reports **267 passing control tests, 85 intended mutant kills, one incidental kill and no survivors**. These outcomes were reviewed as reported evidence, not reproduced.

The new tests directly exercise rejected acquisition becoming valid, resumed writing, failure after partial writing, failed synchronization, failed output creation, tenant-selective sweeping and FIFO rejection. The six `x8_` mutants undo the corresponding mechanisms. The short-write mutant leaves the final size guard in place, so its result supports the resumption behavior; it is not separate evidence isolating every completeness guard.

The new tests do not independently exercise every sweep name/type case, symlink behavior, persistent cleanup failure, source-close failure or surviving child. Those coverage limits remain visible rather than being inferred away from the mutant count.

**Decision: PASS for increment 5 within its stated scope, with nonblocking F-I5Y-01 and F-I5Y-02.**

The four blocking counterexamples are removed. I checked acquisition rejection, complete writing, handover ownership, cleanup paths, sweep selection, lock ordering, configuration routing and the affected evidence. The unchanged implementation remains subject to the earlier reviews’ bounded dispositions. No new blocking counterexample was established within the declared execution and deployment envelope.

Still open:

- F-I5Y-01 and F-I5Y-02.
- `r5_11`’s intended-test discrimination; its kill remains incidental.
- Refresh-token compatibility with disposable configurations.
- Process-kill and power-loss behavior, including surviving transfer children.
- Real-provider partial-upload/server-side-move qualification; P-14 exercised direct uploads.
- Full restore equality and completeness against the live cut.
- BK-8’s whole-instance scan and configuration authorization.
- P-1 applicability to schema version 2.
- Deferred restore steps 2–5, containment, deletion-copy states, triggers and the separate `upms-backup` process.

This PASS does not accept the implementation on the owner’s behalf, ratify profile 0.55, pass Gate 0 or authorize deployment.

## 7. Reviewer disclosures and recorded-tension search

**Material findings:** No new blocking or material scientific/numerical defect was established. F-I5Y-01 records a low-severity failure-contract mismatch; F-I5Y-02 records low-severity documentation and residual-observability debt. Existing qualification limits remain material to any broader claim.

**Realized results:** I produced and ran no backup results, tests or mutants. I reviewed the committed mutant-result summary, P-14’s reported observations and the relevant test/source oracles. I produced read-only hash and source-consistency results and this review evidence for the owner.

The examined envelope covered configuration acquisition and lifetime, sweep ownership, locking, preflight classification, subprocess routing and affected evidence. Materially unexamined areas include raw test logs, live PostgreSQL behavior, actual fault injection, provider refresh, process termination, full restore and corpus-scale operation. Materiality was judged by truthful protection, retained evidence, credential confinement and recoverable failure behavior.

**Variants:** Yes, at source-review level. I examined one current candidate, its repair delta, eight predecessor review records and 86 mutant definitions structurally. Counterexample analysis compared successful and rejected acquisition, partial/no-progress/failed writes, cleanup failures, tenant/name/type cases and the disclosed concurrency boundaries. I created and ran **zero executable variants**. There was no held-out evaluation or empirical survivor selection in my work. The author’s complete historical trial and selection lineage was not reconstructed.

**Recorded-tension search beyond previous reviews:** I freshly searched local `workplans/` and `history/` using current D1/D2 filenames, predecessor revisions D1 1.20–1.21 and D2 1.3/1.7–1.10, F-31/V4-20c, and the finding identifiers below. The search matched 405 Markdown files; that is discovery coverage, not 405 full reviews. I inspected relevant authority clauses, ratifications, closure-ledger entries, the item-level closure record, the 6.26 review and semantic history.

| Binding / tension | Recorded status entries and content-stated asserters |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Codex/Astra records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2 — F625-01** | Codex/Astra records the omitted model-token unit. Owner D-135, recorded by Claude, retains editorial debt with the defining equation governing. |
| **D1 propagation and terminal warrants — TE-R11, TE-R17, V4-12** | The Astra ledger and 6.26 review retain open scope. Owner D-148, recorded by Claude, defers those capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | The Astra ledger retains the mapping obligation. Owner D-149, recorded by Claude, defers it to the integrating slice. |
| **R-19 / R-20** | The Astra ledger records closure gaps. Its item-level successor records bounded R-19 closure, preserving D-39, and open R-20 residuals. The 6.26 Astra review records documentary disposition of those residuals; subsequent owner ratification accepts that successor. |
| **Retrieval evidence — F621-01** | The ledger retains the T148 defect. The 6.26 Astra review records its candidate-text repair, subsequently ratified. This supplies no runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and 6.25 ratification record an owner-decided design response while retaining downstream operational qualification. |

D1 1.22 F-31’s disclosure of restore incompleteness remains relevant through the accepted backup/restore architecture. D2 1.11 owns retrieval methods; this review makes no retrieval-method acceptance claim.

No additional unraised D1/D2 tension changing this bounded backup decision was found. No initialized PEM root or separate local issue/tension home was found by filename discovery, and no suitable connected issue-search tool was available. External trackers, original owner conversations and integration repositories were not accessed. Attribution follows each record’s stated asserter, not its writing account.

Memory supplied review-discipline guidance only. Current authority, package identity and findings were checked against repository files.

