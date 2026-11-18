# UPMS Slice 1a-core Increment 5 Ninth Repairs Closure Check (Astra)

**Reviewer:** OpenAI family; GPT-6 Astra, as specified by the review invocation.  
**Harness:** Codex, read-only.  
**Date:** 18 November 2026.  
**Governing protocol:** SSDP 7.2.1; no task-specific `protocol_version` is assigned.

This is a focused closure check of F-I5Y-01 and F-I5Y-02 and the affected regression paths. The reviewer did not author the repairs. The author is identified as Claude, Anthropic family. This provides cross-family review, but the previous Astra reviews, supplied evidence and current review retain common-mode dependencies. This check is not blind.

No files were written, created, renamed or deleted. No tests or mutants were run.

## 1. Files and hashes

All **37 supplied SHA-256 hashes match** the files read.

In the following tables, `active/` means `workplans/active/`; other paths are repository-relative.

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
| `active/UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` | `6081a9e5b72e8246fda2f5c45c5f9a02f5838768c5f91730eed0533baa81793b` |
| `active/UPMS_Slice_1a_Core_Increment_5_Eighth_Repairs_Astra_Review.md` | `6a516337cb2bae59c766cfce8bc22426828b7922910a7827deeb67b202672aff` |
| `src/upms/README.md` | `bf9043623dfd7c4517de4c6c3ee33bfbda276a7c7640bd94015e49ea4f19b8f4` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `tests/test_backup.py` | `4cef69b1a2b41a77bb157095b8fcbf947e94e75b686fd67e8280724dfe7e681b` |
| `tests/review_mutants.py` | `e9c80a429fd3110a5260264c237ae4e0b650035d7ad2ab71ef922354df82e900` |
| `tests/review_mutants_result_increment_5.md` | `b54933a9278342fffc8e90e8a459afac37259f28634ec2d6aecc2ba6a8db3582` |
| `tests/README.md` | `801c1863ab763e39b5cbe360aadd412bccdb03ac2e3fff54820f2cc84bd57621` |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

**Correction to the frozen ninth review:** the full verified hash of `UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` is:

`6081a9e5b72e8246fda2f5c45c5f9a02f5838768c5f91730eed0533baa81793b`

The two shortened strings in the ninth review are transcription errors. This record supplies the correction without modifying that frozen review.

Additional bindings inspected for the request, governing parents and recorded tensions:

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_5_Ninth_Repairs.md` | `8b5a41d915ce64e0b2dfbaf430721d986761e44fa44423f095fdf1a26025d909` |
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

Comparison with commit `9f76960`, which records the preceding PASS, confirms the six stated implementation/evidence changes. Git additionally records the ninth-repairs request and its `workplans/README.md` index entry. Those coordination additions do not expand the executable delta.

## 2. SERIOUS CHALLENGE

**None established by this closure check.**

The repairs do not introduce a demonstrated contradiction in the accepted protection, credential-confinement or recovery contracts. D1 1.22, D2 1.11, core 6.29 and D4 0.48/evidence 1.50 remain the governing accepted bindings. Profile 0.55 remains proposed.

## 3. Findings

**No new findings.**

No concrete counterexample was established that reopens F-I5X-01 through F-I5X-04 or F-I5W-01, or requires withdrawing the preceding PASS.

### Source-close failure and rejection equivalence

At `src/upms/backup.py:334–351`, `chunks` begins as `None`. Reading begins only when all three descriptor checks succeed:

- the descriptor identifies a regular file;
- its UID equals the current user’s UID;
- no group or other permission bits are set.

This conjunction is the logical complement of the previous rejection condition. A rejected descriptor leaves `chunks` as `None`; it is closed once and returns no configuration.

An `OSError` from `fstat` or reading sets `chunks` to `None`. The original descriptor’s close now has its own `except OSError` inside the `finally`; a close error also sets `chunks` to `None`. The following rejection return executes before directory creation. There is no retry and no path that uses an unassigned `st` after failed `fstat`.

For the previously identified counterexample—successful acquisition followed by a close that raises EIO—the repaired trajectory is therefore:

`read → close raises → chunks = None → (None, None)`

No output copy is begun, and no original pathname is returned.

The remaining ordinary filesystem-error paths in acquisition and output creation retain their failure handlers. Output close remains inside the outer output-creation failure boundary. Failed output creation reaches the helper’s cleanup attempt. I found no remaining ordinary `OSError` escape in the helper’s supported execution envelope.

Successful handover still requires the collected bytes to match the original reported size, complete writing with partial progress resumed, synchronization, output close and the final size check. This establishes a complete copy of the collected bytes. It does not establish an atomic source revision under concurrent same-size rewriting; that existing limitation is unchanged.

### Lifecycle descriptions

The changed descriptions now match the implementation:

- `src/upms/README.md:94`, I-26, and `src/upms/backup.py:874–878`, the `RcloneTarget` docstring, describe the per-run copy.
- I-38 at `src/upms/README.md:106` and `_snapshot_config` at `src/upms/backup.py:312–327` describe attempted removal and suppressed removal failures.
- I-38 explicitly discloses credential-bearing residue, the current-parent restriction and the sweep’s reliance on reserved names rather than authenticated creation provenance.

The precise retry boundary remains: a later run that reaches `_sweep_snapshots`, with a configuration path in that parent, attempts removal of matching tenant directories. A disabled or otherwise rejected run need not reach the sweep. Moving the configuration to another parent does not sweep the former parent. Legacy names without the tenant identifier are excluded. Persistent removal failure can retain both the copied configuration and credentials refreshed into it.

Read with those explicit limits, the descriptions do not promise successful deletion or credential erasure. The new wording closes the identified overstatement; it does not add cleanup observability or strengthen deployment isolation.

## 4. Dispositions

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-I5Y-01** | **Closed** | Source-close `OSError` is caught, rejects acquisition and is not retried. The descriptor predicates preserve the previous rejection set. |
| **F-I5Y-02** | **Closed** | The identified descriptions now state per-run copying, attempted cleanup, suppressed failure, current-parent scope and persistent private residue. |
| **F-I5X-01** | **Remains closed** | Rejection returns `(None, None)`. Later repair or creation of the original cannot make it usable by that run. |
| **F-I5X-02** | **Remains closed** | Complete-write loop, synchronization, output close and size guard are unchanged. |
| **F-I5X-03** | **Remains closed for the identified cleanup-ownership defect** | Helper cleanup owns failures before handover; caller cleanup owns the handed-over copy. Removal success remains explicitly conditional. |
| **F-I5X-04** | **Remains closed** | `O_NONBLOCK` and descriptor-based nonregular-file rejection remain intact. |
| **F-I5W-01** | **Remains closed within the stated scope** | Preflight and target operations receive the same acquired copy; rejected acquisition supplies no operational configuration. |
| **F-I5W-02** | **Remains closed within its previous scope** | The relevant-copy and empty-attempt recovery mechanisms are unchanged. |

## 5. Evidence and decision

Read-only structural checks established:

- **108** backup test methods, including **two** in `NinthRepairs`.
- **87** increment-5 mutant definitions.
- Every mutation anchor occurs exactly once in the current source.
- Every recorded edit digest matches its definition.
- The source-tree digest matches the committed mutant record:

  `46abe1a38e53e7db560f7540968b13877ee841357a420304eb2d537174e6d09b`

The committed record reports **269 passing control tests**, **86 intended kills**, **one incidental kill** and **no survivors**. Those execution outcomes were reviewed as author-reported evidence, not reproduced.

`test_y01_a_failed_close_of_the_original_gives_no_configuration`, at `tests/test_backup.py:2175–2188`, executes the real helper with a close wrapper that releases the descriptor and then raises EIO. Its assertions discriminate the old escaping-close behavior, a retry and leftover snapshot creation. `y9_01_close_escapes` restores the identified defective close boundary.

`test_y02_a_failed_removal_leaves_the_copy_and_the_next_run_retries`, at `tests/test_backup.py:2192–2206`, exercises the writer with snapshot removal suppressed, then a subsequent run with removal working. Its assertions support the stated residual-and-retry trajectory. They do not establish successful removal under a persistent filesystem fault.

The re-anchored `x8_01_rejected_falls_back` changes the current `chunks is None` rejection into an original-path fallback. The existing mode-0644 case makes that original valid before preflight, so the intended test remains relevant to the defect. The separate missing-file mutation remains present.

**Decision: the PASS for increment 5 within its stated scope stands for the repaired code. F-I5Y-01 and F-I5Y-02 are closed.**

This does not enlarge the preceding PASS. In particular, `r5_11` remains killed only incidentally; refresh-token compatibility, persistent credential residue, process-kill/power-loss behavior, surviving transfer children, real-provider publication behavior, full restore equality and live-cut completeness remain outside the established evidence. BK-8’s complete scan and configuration authorization, schema-version-2 migration qualification and the previously deferred components remain unqualified.

This review is not owner acceptance, profile ratification, Gate 0 passage or deployment authorization.

## 6. Reviewer disclosures

**Material findings:** None newly established. The previously disclosed qualification and credential-lifecycle limits remain material to any broader acceptance or deployment decision.

**Realized results:** I produced and ran no backup, test or mutant results. I reviewed the committed mutant-result summary and its source/test correspondence. I produced read-only hash, delta and structural-consistency results and this closure record.

The examined envelope covered source-descriptor acquisition and closing, rejection equivalence, complete-copy handover, cleanup ownership and wording, configuration routing, the two new tests and the affected mutation definitions. Materially unexamined areas include raw execution logs, live PostgreSQL behavior, actual filesystem fault injection, provider refresh behavior, process termination and complete restore behavior. Materiality was assessed against truthful protection, credential confinement, retained evidence and recoverable failure behavior.

**Variants:** Yes, at source-review level. I compared the current implementation with the preceding PASS baseline and inspected all 87 mutant definitions for anchor/digest consistency, with semantic attention to the new close mutant and re-anchored fallback mutant. I created and ran **zero executable variants**. There was no held-out evaluation or empirical survivor selection in my work. The author’s complete historical trial count, selection process and data-reuse lineage were not reconstructed; the 87 definitions are not a claim about that total history.

### Recorded-tension search beyond previous reviews

I freshly searched local `workplans/` and `history/` for current D1/D2 owner filenames, predecessors D1 1.20–1.21 and D2 1.3/1.7–1.10, F-31/V4-20c and relevant finding identifiers. The search matched **319 files**; this is discovery coverage, not 319 full reviews.

I inspected the relevant D1 F-31 and D2 quantity clauses, ratifications, closure-ledger entries, item-level closure record, 6.26 review, D1 1.22 review and semantic-history entries. The relevant recorded entries remain:

| Binding / tension | Recorded entries and asserters |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Astra records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2 — F625-01** | Astra records the omitted model-token unit. Owner D-135, recorded by Claude, retains editorial debt with the defining equation governing. |
| **D1 propagation and terminal warrants — TE-R11, TE-R17, V4-12** | The Astra ledger and 6.26 review retain open scope. Owner D-148, recorded by Claude, explicitly defers those capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | The Astra ledger retains the mapping obligation. Owner D-149, recorded by Claude, defers it to the integrating slice. |
| **R-19 / R-20** | The Astra ledger records closure gaps. The item-level successor records bounded R-19 closure, preserving D-39, and open R-20 residuals. The 6.26 Astra review records documentary disposition of those residuals; the subsequent owner ratification accepts the successor. |
| **Retrieval evidence — F621-01** | The Astra ledger retains the T148 defect. The 6.26 review records its candidate-text repair, subsequently ratified. This establishes no runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and 6.25 ratification record the owner-decided design response while retaining operational qualification obligations. |

D1 1.22 F-31’s requirement to disclose restore incompleteness remains relevant through the backup/restore contracts. This closure check neither revises nor qualifies D2 retrieval behavior.

No additional unraised D1/D2 tension changing this bounded closure decision was found in the searched and inspected material. These entries retain their recorded scopes; this review does not independently declare them closed or inapplicable.

No initialized PEM root or separate local issue/tension home was identified by filename discovery. No suitable connected issue-search tool was available. External issue trackers, original owner conversations, integration repositories and the complete historical evidence chains were not accessed. Asserter attribution above follows the records’ content, not the account that wrote them.

Memory was used only for review-discipline guidance. Current package identities, authority bindings and closure conclusions were checked against repository files.

