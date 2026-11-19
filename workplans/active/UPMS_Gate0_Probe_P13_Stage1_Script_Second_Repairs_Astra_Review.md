# UPMS Gate 0 Probe P-13 Stage 1 Script Second Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer; requested model GPT-6 Astra (`gpt-6-astra`). The exact model identifier is supplied by the invocation, not independently attested here.  
**Harness:** Codex, read-only repository inspection; no subagents.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design and software-implementation review guidance applied.

This is outside-family review of Claude-authored code. It is not blind: I read the repair explanations, reported test results and previous OpenAI-family review. Those introduce anchoring and common-family limitations.

## 1. Files, hashes and inspection boundary

All nine supplied hashes matched at entry and completion.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `workplans/active/UPMS_Review_Request_Gate0_Probe_P13_Stage1_Script_Repairs.md` | `576380324fc95e7575cbe43461604b88614857feaf2ec4b348a0e03bc3be332f` |
| `workplans/active/UPMS_Gate0_Probe_P13_Stage1_Script_Repairs_Astra_Review.md` | `c6398b651f44f26879a5e34594ca8193e10b009f8005abfc03b96cff4453f83c` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/test_p13_stage1.py` | `6461dde984eca9dc880ad25ab687d680fbe8e807f25ef36b760f801abb046735` |

**Repository HEAD:** `bb517cb61eeb8c9da8bda33667fb63050ed60684`.

The comparison commit is `8d200475c72be3affe3a8610d48685c8184404d9`. Its subject hashes match the previous review:

| Subject at `8d20047` | SHA-256 |
| --- | --- |
| `probes/gate0/p13_stage1_round_trip.py` | `46db8ec7e2d79058d9f8541eeb545fc8d95d3ad6d4bc3972e7b64117c952aa8a` |
| `probes/gate0/test_p13_stage1.py` | `f4fa18cf52bb7bbed15875ca782b09d24eb367ede58f881321b684cee622ba24` |

Additional sources inspected by relevant section, diff or search are bound below. Document filenames in this table are relative to `workplans/active/` unless another directory is shown.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Probe_P13_Stage1_Script_Second_Repairs.md` | `9efad638a1112a41818996d63a5e9a31c5fb24ec89b908c620db2a34bcb37959` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `fc8698db6a502408d6a48b74e3ba3003814eaef701c4349de0660c3298db297d` |

I inspected both complete subjects, all 16 test methods, their predecessor diff, and the relevant startup, configuration, publication, validation, restoration and cleanup dependencies.

**No probe, test, rclone command or fault injection was run. No file was created, modified, renamed or deleted.** The final response is the review record for the caller to save.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.**

The repairs preserve the accepted archive contract and the explicitly partial stage-1 scope. The remaining findings below concern the precision of cleanup claims and reporting. They require no change to D1, D2 or D3.

## 3. Findings

These are static findings and constructed counterexamples asserted by this Codex AI reviewer, not reproduced failures.

### F-P13S1RR-01 — Low, nonblocking: cleanup-entry interruption remains outside the guarantee

**Location:** `probes/gate0/p13_stage1_round_trip.py:327–332`, `483–496`, `564–585`; second-repairs request, line 30.

**Concrete counterexample:**

1. The body has finished and `run()` enters its `finally`.
2. `cleanup()` executes line 487, creating the empty cleanup result.
3. SIGTERM arrives before the blocking operation at line 488 takes effect.
4. The handler raises `SystemExit`.
5. Cleanup exits before its enclosing `try` at line 496. No resource cleanup or configuration-copy removal is attempted.
6. The timing `finally` still runs; `main()` reports an error, potentially with an empty cleanup object.

There is no outer retry of cleanup. Consequently, the request’s statement that a signal before cleanup’s first line “takes the ordinary exception path into cleanup” is not generally true once execution is already entering that cleanup call.

**Bounded disposition:** State this as an interruption limit, as the request permits. Suitable wording:

> Cleanup defers SIGINT, SIGTERM and SIGHUP after its signal mask takes effect. Interruption during cleanup entry, resource handoff or final result emission can leave resources or omit final output; arbitrary-instruction interruption safety is not claimed.

This also avoids extending the repair into a guarantee over every acquisition-to-registration boundary, such as the configuration snapshot handoff at lines 362–363.

I recommend this scope correction rather than another repair cycle for the narrow entry window. The old, much larger counterexample—an ordinary signal between cleanup steps after cleanup is established—is removed.

The signal-result wording also needs precision: deferred SIGTERM/SIGHUP produce `error_SystemExit`; ordinary SIGINT produces `error_KeyboardInterrupt`. A deferred signal can be reported **after** successful purge, so an eventual error outcome does not itself prove the archive was retained.

### F-P13S1RR-02 — Low, nonblocking: the retained-kit flag reports a retention condition, not necessarily actual presence

**Location:** `probes/gate0/p13_stage1_round_trip.py:517–536`; second-repairs request, lines 20–25.

**Concrete counterexample:** A successful remote run uses `--keep-work`. Purge confirms removal, making `archive_may_remain=False`, and line 519 reports `probe_kit_retained=False`. `remove_work()` then returns `"kept"` at line 523. The kit created before publication remains inside the kept work directory.

The same discrepancy can occur without `--keep-work` when PostgreSQL shutdown is not confirmed: the work directory is correctly preserved, including its kit, while the flag can be false.

This does **not** lose the kit or justify deleting live database files. It can mislead a reader treating the flag as proof that the private kit was removed.

**Bounded repair:** In a future revision, distinguish “kit required because an archive may remain” from observed kit presence after work cleanup. Alternatively, document the present flag’s narrower meaning.

For this run’s evidence, `probe_kit_retained=False` must not be read as deletion confirmation when `cleanup.work` reports retention or incomplete removal. The request’s “only the kit” and “work directory goes entirely” statements also need the existing `--keep-work`, shutdown-failure and filesystem-failure exceptions.

## 4. Disposition of prior findings

“Closed” means the prior concrete counterexample is removed by inspected source. It does not mean I executed the regression test.

| Finding | Disposition |
| --- | --- |
| **F-P13S1-01** | **Closed within the exclusive-folder boundary.** Admission and success start false; purge requires both, no keep request, and a fresh listing containing only this archive. Initial-listing failure cannot authorize purge. |
| **F-P13S1-02** | **Closed for ordinary cleanup failures and signals after masking.** Guarded failures do not skip later steps; configuration removal has an enclosing `finally`. Universal interruption safety remains explicitly excluded by F-P13S1RR-01. |
| **F-P13S1-03** | **Closed.** Admission, writer, discovery and purge retain the same configuration-snapshot lineage. |
| **F-P13S1-04** | **Closed.** Nonempty equality of the canonical table sets remains mandatory; missing or empty manifest populations cannot pass `record_for_record`. |
| **F-P13S1-05** | **Closed.** Publication hooks retain occurrence order and repetition; exact sequence comparison remains intact. |
| **F-P13S1-06** | **Closed for recoverability and database preservation.** The kit precedes publication and survives when a copy may remain. `--keep-work` preserves stopped databases. F-P13S1RR-02 concerns reporting, not loss of the kit. |
| **F-P13S1-07** | **Closed for the identified startup failure.** The cluster is registered before startup; startup no longer deletes its files on failure; work removal requires confirmed shutdown when a cluster is registered. |
| **F-P13S1-08** | **Closed for the stated predicates.** Candidate count, rejection count and measured build duration still affect success. Build duration remains distinct from exact pin lifetime. |
| **F-P13S1R-01** | **Closed.** The nested `finally` serializes accumulated spans, points and ordered events after cleanup, including when cleanup raises. This is not a guarantee of final JSON after process death or interruption during emission. |
| **F-P13S1R-02** | **Closed.** Registration precedes `start_cluster()` and committer `acquire()`. The startup helper preserves files; shutdown failure prevents removal. |
| **F-P13S1R-03** | **Closed for both prior counterexamples.** Kit persistence failure stops execution before publication. Purge failure, `--keep-remote`, non-pass publication paths and local targets preserve the already-written kit. The revised test invokes actual decryption and validation. |
| **F-P13S1R-04** | **Closed for the original between-steps counterexample.** Masking and the enclosing configuration-removal `finally` protect the established cleanup sequence. The residual entry window is scoped under F-P13S1RR-01 rather than claimed repaired. |

## 5. Regression and evidence assessment

**Measurement:** Timing output is restored. The successful remote test asserts ten important spans and the publication event sequence; the interruption test asserts preservation of `target.put`. Source inspection additionally covers generation, setup and writer spans, hook points and `target.names`.

These durations are **overlapping method measurements**, not additive phases. For example, `target.put` can include a nested `target.names` call, and `discover.total` includes fetch and validation. `target.names` covers calls while the writer wrappers are installed, not every listing in admission, discovery and cleanup. Upload timing includes the target method’s checks.

**Resources and retention:** The new startup helper preserves the previous initialization and server options while removing deletion on startup failure. Cluster and committer registration occur before the respective operations. The kit is written with private permissions and file fsync before the writer can publish. Its preservation decision is conservative because `published` means “publication may have begun,” not confirmed publication.

**Checks and remote safety:** The substantive pass predicates and configuration lineage are unchanged. No regression was found in publication ordering, complete canonical-table comparison, payload checks, discovery selection or purge admission. The pre-purge listing remains a check, not a reservation; folder exclusivity must hold throughout the operation.

**Corpus:** Generation and digest functions are unchanged. Defaults remain 100,000 events, requested payload size 10 GiB, seed 13 and 1,000 small tagged events. The SQL configuration fixture, untagged bulk and three permission revisions remain disclosed.

**Test evidence:** The author reports **16 tests, OK, 438 s**. I inspected the tests but did not inspect raw execution logs or reproduce that result. They use small corpora and local storage, including rclone’s local backend; they do not establish Google Drive behavior or envelope completion.

The startup test raises after the real startup helper returns, before `start_instance()` proceeds. It supports the repaired registration boundary but does not exercise every instant of subprocess launch. The cleanup test sends SIGTERM after masking is established; it does not cover F-P13S1RR-01. No dedicated new test exercises kit-write failure or `--keep-remote`; their disposition here rests on control-flow inspection.

## 6. Decision

**PASS for running this exact script once against the owner’s `upms-gdrive:` remote at the envelope, within the stated stage-1 and exclusive-folder limits.**

I checked the supplied identities, predecessor diff, all four repairs, all twelve prior finding dispositions, all 16 test methods, the real writer/discovery/validation/scratch-restore paths, the pass predicates, remote purge guards, configuration lineage, resource lifetimes, kit retention, timing output and corpus preservation.

No remaining concrete counterexample blocks that bounded execution. F-P13S1RR-01 is an explicitly stated interruption limit; F-P13S1RR-02 is a reporting caveat. Neither requires changing the frozen script before this one run. This PASS does not certify universal cleanup or convert the author’s test report into independently reproduced evidence.

The resulting evidence record must state:

- **Stage-1 archive round trip only.** It does not pass full P-13, Gate 0, operational restore, deployment or the four-hour restore target.
- Scratch restoration omits the complete §14.4 restore workflow, unresolved-copy handling, replay and containment, and does not establish §14.5’s full operational test-restore behavior.
- Table digests are multiset fingerprints under quiescence, not concurrent-cut proofs or literal row-by-row witnesses. Serving-plane tables and `upms_meta.tenant` beyond `cut_matches` are outside the comparison.
- The SQL configuration fixture and untagged bulk remain explicit.
- Default disk admission observes 50 GiB free; it neither reserves capacity nor measures peak consumption. The writer has no pilot `allocation_bytes`, so this does not qualify allocation policy.
- Build timing is not exact pin lifetime; D-169’s boundary-check limitation remains. Component timings overlap as described above.
- Transfers retain their 3600-second per-call timeout. Envelope completion is to be observed, not inferred from earlier estimates.
- Measurement and cleanup outcomes are separate. Preserve the complete cleanup object, retention exceptions and F-P13S1RR-02’s interpretation.
- Folder exclusivity, private configuration custody, refresh-token assumptions and failed-removal residuals remain. This run does not establish P-15.
- Cleanup’s signal protection begins when masking takes effect. Entry/handoff/final-output interruption, SIGKILL and host failure can leave artifacts or processes and can prevent complete JSON. Deferred cancellation may be reported after successful deletion.
- A retained kit supports reopening an available valid archive; it does not make an interrupted partial upload valid. File fsync is not a host-failure durability qualification.

## 7. Findings, realized results, variants and tension search

**Material findings:** F-P13S1RR-01 and F-P13S1RR-02 are the new residual findings. No new scientific or numerical result, upstream contradiction or blocking executable defect was established. Materiality was assessed against owner-data preservation, credential cleanup, measurement completeness and recoverability of retained evidence.

**Realized results:** I produced hash and source-comparison observations, but ran no probe or tests. I reviewed the author-reported test summaries and the language-tagging finding’s recorded timings and interpretations. I did not verify raw logs, remote state, runtime measurements or envelope performance. This record prepares an execution decision; its empirical coverage is limited accordingly.

**Variants:** I compared two script/test revisions and examined the candidate’s multiple test and failure trajectories statically. I executed zero experimental variants, changed no code or parameters, and selected no empirical winner. The author’s complete trial and selection history is not established by the supplied summaries.

**Fresh tension search beyond the previous reviews:** I re-read the current D1/D2 ratification records, D1 1.22 §§9, 11 and 15, and D2 1.11 §14. I searched the local workplan index, semantic history, finding/closure records and ratifications for current and predecessor identities—D1 1.22/1.20/1.16 and D2 1.11/1.7/1.3—and for `F-D122-01`, `F625-01`, `SC-P6-01`, `TE-R11`, `TE-R17`, `V4-12`, `V4-15`, `R64-04` and `F621-01`. I followed the item-closure and 6.26 records where the older ledger alone was incomplete, read the language-tagging finding, and checked the repository delta since `8d20047`.

| Recorded tension and asserter | Recorded status and consequence retained here |
| --- | --- |
| **F-D122-01**, Astra review carried by the owner ratification recorded by Claude | D1 1.22 historical-label editorial debt, carried to the next revision. |
| **F625-01**, Astra ledger/review and owner D-135 recorded by Claude | D2 1.11 §2 unit-cell omission remains editorial debt; its correct defining equation governs. |
| **SC-P6-01**, Codex/Astra records and owner ratifications recorded by Claude | Answered at design level by the context modes; operational closure still needs runtime evidence. Stage 1 supplies none. |
| **TE-R11, TE-R17, V4-12 and V4-15**, inherited OpenAI findings carried by Astra’s ledger; owner D-148/D-149 recorded by Claude | Open substantive obligations with explicit scope deferral. No complete type-specific propagation, domain terminal warrant or SSDS exchange mapping is claimed here. |
| **R-19, R-20 and F621-01**, Astra ledger, item-closure and 6.26 review | Older ledger entries remain historically open; later records establish bounded R-19 closure, then documentary R-20 disposition and T148 repair in 6.26, followed by ratification. These are not runtime qualification. |
| **R64-04**, Astra’s historical ledger | Recorded closed against its historical recovery contract; it does not establish current operational restore. |
| **Language-tagging cost**, Claude, Opus 5.5 | Open performance finding bound to capture, D4 0.48 §§8.2–8.3 and core 6.29 latency qualification. Single-host synthetic observations explain a corpus limitation; they are not reproduced here. |

No newly located D1/D2 tension changes this bounded execution decision. D2’s retrieval guarantees are not exercised or qualified by this probe.

**Search limits:** External/native issue services, original owner conversations and the complete historical review corpus were not inspected; no `.github` directory was present. The local search is not proof that no other tensions exist. Historical assistant memory informed review discipline only; current authority and candidate identities were checked directly.

