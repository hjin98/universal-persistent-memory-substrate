# UPMS Gate 0 Probe P-13 Stage 1 Script Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer; requested model GPT-6 Astra (`gpt-6-astra`). The model identifier is supplied by the invocation described in the request, not independently attested here.  
**Harness:** Codex, read-only shell inspection. No subagents.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-implementation review skill applied.

This is outside-family review of Claude-authored code and documents. It is not blind: the request supplied the author’s results, and historical OpenAI-family reviews were consulted. Those sources introduce anchoring and common-family limitations.

## 1. Files, hashes and review boundary

All 12 supplied SHA-256 values matched at entry and completion.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `workplans/active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `probes/gate0/p13_stage1_round_trip.py` | `f33ba7454b29e881479ff5c7748dc3c25b7edcc833e2e47d0b906a966fff9f49` |
| `probes/gate0/test_p13_stage1.py` | `27eda9521ce528d19b31d4f6d92a53345e79c12b4445c94e5000197111e41f81` |

Additional repository sources used, by relevant section or search:

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `workplans/active/UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md` | `db637a9ee2cc34838b2c8d1edef2da00577b44c9e9fa79e7d20382f250c78dac` |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `workplans/active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `35213aa106218a839dab69f428acc529778ac2caaf89e9fd462cb0fdfb439554` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |

Repository HEAD: `15bfb1a4b8e08e988f155c1e04d8e2d885b50d9e`.

The script and its five test bodies were inspected completely. Dependency inspection covered capture eligibility, configuration snapshots, target preflight and operations, writer publication and cleanup, archive construction, validation, scratch restoration, and cluster lifetime. Authority inspection concentrated on profile §§3.4–3.6 and §6, D4 §§14.4–14.5, and F-ENV.

**No probe, test, rclone command or fault injection was run. No file was created, edited, renamed or deleted.** This response is the review record for the caller to save.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.**

The blocking defects below belong to the probe’s D4 implementation and evidence instrument. They do not require changing P-13 or weakening accepted authority.

D-168, D-169 and D-172 already qualify disk admission, deadline enforcement and configuration-copy removal. They do not authorize purging a folder whose admission check failed, or treating an exception as a successful probe.

## 3. Findings

All findings below are static conclusions or explicitly constructed counterexamples, asserted by this Codex AI reviewer. None is a reproduced runtime failure.

### F-P13S1-01 — Critical, blocking: an exception can authorize destructive purge before folder admission

**Location:** `p13_stage1_round_trip.py:284–295`, `395–411`, `437–447`; particularly `passed = not reasons` at line 402.

**Concrete counterexample:**

1. The configured probe folder already contains an owner file.
2. `_snapshot_config` succeeds.
3. The initial `rclone lsf` exceeds its 600-second timeout and raises `TimeoutExpired`.
4. No reason has been appended: the return-code checks were never reached.
5. Python enters `run()`’s `finally` before `main()` catches the exception.
6. `passed = not reasons` evaluates to true.
7. The network recovers, and the subsequent `rclone purge --drive-use-trash=false` succeeds.

The owner file is permanently deleted without the script ever establishing that the folder was empty. This needs neither a hostile provider nor a concurrent foreign writer.

The same control-flow error purges an otherwise successfully uploaded probe archive after an exception or `KeyboardInterrupt` during later checking. The output then says `error`, after the failure evidence has been removed.

**Bounded repair:** Initialize an explicit success flag to false. Set it only after all required checks have completed successfully. Permit remote cleanup only from that state, after successful folder admission. Exceptions and cancellation must preserve the remote. Add negative tests for an exception during the initial listing and after publication; assert that purge is never called.

The existing non-empty-folder test covers a completed listing, not this path.

### F-P13S1-02 — High, blocking: a cleanup exception skips configuration-copy and work-directory cleanup

**Location:** `p13_stage1_round_trip.py:403–414`.

**Concrete counterexample:** All checks pass, but the purge subprocess times out at line 407. Execution leaves the `finally` block before line 411 removes the credential-bearing configuration copy and before lines 412–414 remove or report the work directory. `main()` records only the outer exception class; the cleanup fields may be absent.

This is stronger than the accepted D-172 residual that an attempted removal may fail: here the removal is never attempted because another cleanup operation raised first.

**Bounded repair:** Give configuration-copy cleanup an independent outer `finally`, with work cleanup likewise independent of remote cleanup. Preserve the primary failure and report cleanup outcomes separately. Report removal as attempted/succeeded/failed/unknown rather than claiming it always occurs. Test purge timeout and subprocess-launch failure.

A nonzero purge exit currently leaves `outcome: pass` with `remote_removed: false`. That can be a valid distinction between measurement success and cleanup failure, but the record must state it explicitly.

### F-P13S1-03 — Medium: admission, publication and discovery do not share one frozen destination

**Location:** `p13_stage1_round_trip.py:284`, `322–325`, `352`, `405–407`; `backup.py:1393–1399`.

**Concrete counterexample:** The probe snapshots configuration A and checks its empty folder. During the approximately two-hour corpus generation, the owner repoints the original configuration to an empty location B. `Writer` receives the original configuration path and snapshots B. It publishes successfully there. Discovery uses A, finds nothing, and fails. The retained archive is at B, while the result supplies only the same logical remote name and folder.

The writer’s own per-run snapshot is working correctly; the probe has split one logical round trip across two independently resolved configurations.

**Bounded repair:** Pass the probe’s checked snapshot to `Writer`. The writer may make its private child copy from that snapshot. Use the same bound configuration lineage for admission, publication, discovery and cleanup. Add a test that changes the original configuration between admission and writer construction.

This finding does not assert that the writer would overwrite arbitrary existing files at B: its own preflight and publication checks still apply.

### F-P13S1-04 — High, blocking for the claimed equality evidence: missing manifest tables can pass, including vacuously

**Location:** `p13_stage1_round_trip.py:374–389`; `archive.py:741–765`, `905–907`.

**Concrete counterexample:** A defective builder emits a correctly signed archive whose `row_counts` is `{}`, while retaining the database dump and valid payload/key parts. `check_manifest()` accepts an empty dictionary. `test_restore()` compares `{}` with `{}` for row counts. The probe obtains:

- `manifest_tables = []`;
- `restored = {}`;
- `differ = []`;
- `record_for_record = true`.

The other payload, key, cut and log checks can still succeed. Every live canonical table appears in `live_tables_not_in_archive`, but that field does not fail the run.

Less drastically, omitting `permission_revision` from the manifest prevents the probe from comparing that table, even if its restored contents differ.

**Bounded repair:** Require equality between the independently enumerated live canonical-table set and the manifest table set before accepting digests. D4 §14.5 requires every canonical table; serving-plane exclusions belong outside that set. Add negative tests for an omitted populated table and an empty `row_counts` dictionary.

The existing mutation test usefully detects an altered row in an included `event` table. It does not detect omission of the comparison population.

### F-P13S1-05 — Medium: the publication “sequence” checks presence, not order

**Location:** `p13_stage1_round_trip.py:80–81`, `344–348`; `test_p13_stage1.py:62–71`.

**Concrete counterexample:** All four hook names are emitted, but `archive.after_move` occurs before `archive.after_verify`. Lines 344–345 reconstruct the list in the expected order by iterating a fixed tuple. The reported sequence and `partial_then_move` still pass. Repeated hook occurrences also overwrite earlier timestamps.

The pinned writer’s source does call these hooks in the proper order. The defect is that the evidence instrument cannot discriminate the contrary trajectory.

**Bounded repair:** Record hook occurrences in an append-only ordered list and compare the filtered occurrence sequence exactly, including multiplicity. Add a reordered-hook negative test. Keep target-method timings as timings; hook order alone does not independently establish provider-side atomicity.

### F-P13S1-06 — Medium: retained failure archives lose their recovery kit, and `--keep-work` does not preserve the database

**Location:** `p13_stage1_round_trip.py:305–307`, `397–414`; `backup.py:722–758`; `tests/pgcluster.py:65–69`.

**Concrete counterexample:** The existing restored-row mutation test fails and leaves the remote archive. On process exit, its recovery private key disappears: `KitOffer` and `kit_text` existed only in memory, and `offer_kit()` stored the signing private key, not the recovery private key. The default cleanup removes local data as well.

Even with `--keep-work`, `Cluster.stop()` unconditionally removes the cluster root, including live and scratch databases. The remote ciphertext can be listed or hashed, but a later investigator cannot repeat discovery/decryption using the discarded kit.

**Bounded repair:** Either explicitly limit “kept for inspection” to ciphertext-level inspection and record that limitation, or retain the **synthetic probe kit** securely with failure artifacts under the private work directory. For useful failure diagnosis, preserve the cluster data when requested and separate stopping PostgreSQL from deleting its files. Never print the kit in JSON or progress output.

This is a probe-evidence retention issue, not permission to retain an owner’s recovery kit.

### F-P13S1-07 — Medium: partial setup and shutdown failures lack reliable process cleanup and reporting

**Location:** `p13_stage1_round_trip.py:214–245`, `298`, `397–414`; `tests/pgcluster.py:65–69`.

**Concrete counterexample:** `cl.start()` succeeds, then `migrate.migrate()` raises. `start_instance()` never returns, so `env` remains `None`. The outer cleanup skips `cluster.stop()` and recursively removes the work directory without first stopping the running server.

On the ordinary teardown path, a stop failure is suppressed, while `Cluster.stop()` removes its directory in its own `finally`. `work_removed: true` therefore does not establish that PostgreSQL stopped successfully.

**Bounded repair:** Make `start_instance()` clean up resources acquired before any failure, or register each resource immediately with an enclosing cleanup context. Report cluster-stop success independently of directory removal. Test a post-start setup exception and a stop failure.

SIGTERM, SIGKILL and host failure also need an explicit operational residual: the script installs no signal handling that guarantees final JSON or cleanup for those cases.

### F-P13S1-08 — Low: two stated pass properties are observations rather than enforced checks

**Location:** `p13_stage1_round_trip.py:341–348`, `353–364`, `382–394`.

**Concrete counterexamples:**

- Discovery returns the expected archive plus an additional rejected candidate. `found` is true, and the run can pass; neither `len(seen) == 1` nor an empty rejection list is required. This is weaker than the request’s “discovery found exactly that archive.”
- `within_pin_bound` is false, but all entries in `checks` are true. The run can pass because the bound observation is not a pass predicate.

These are not evidence that the current writer necessarily produces either situation.

**Bounded repair:** Enforce the intended candidate cardinality, or narrow the wording to “selected the expected archive.” Explicitly classify `within_pin_bound` as either a required observation or a pass condition. Preserve D-169’s accepted boundary-check limitation; do not relabel total wrapper duration as exact pin lifetime.

## 4. Scope, oracle, safety and resource assessment

### Scope

Stage 1 is a useful and honestly separable experiment. Its module documentation clearly excludes destruction, operational restore, proof of the latest log position, acknowledgement and containment. The JSON identifies `P-13 stage 1`.

The resulting evidence must nevertheless say **“stage-1 archive round trip”**, never simply “P-13 passed.” The implemented scratch load also does not satisfy the full D4 §14.5 test-restore contract, which calls for steps 1–3. Nor does it perform every operational action in §14.4 step 1, such as establishing a fresh usable instance and its unresolved-copy record.

The disclosed corpus is adequate for the narrow archive-volume experiment: real captures, protected payloads, real canonical rows, some language-processing records and logged operations. Disabling the identifier is not a reason to reject this archive experiment. It excludes language-processing throughput and realistic fully tagged schema growth from its conclusions.

The configuration revision inserted directly in SQL reuses a commit position and timestamp without the ordinary logged operation. Its preservation tests fixture-state copying, not configuration-change recovery semantics.

### Digest and decryption evidence

With the script’s single synthetic writer and no external writes, the pre-build digest is a reasonable baseline. Inspection found no intended canonical write between that baseline and the archive snapshot: archive-pin bookkeeping is in `upms_meta`; publication inventory writes occur after building.

However:

- The digest queries use separate statements, not the archive’s exported snapshot. The result assumes quiescence; it does not establish concurrent-cut correctness.
- Count plus sorted row-text MD5s is a multiset fingerprint. It is useful accidental-corruption evidence, not literal row-by-row comparison or collision-resistant proof against crafted input.
- Text representation depends on database/session formatting. Using one cluster reduces that concern here; it is not a cross-platform normalization result.
- Serving-plane tables are deliberately excluded and their rebuilding is not exercised.
- `upms_meta.tenant` is restored, but the probe does not digest it in full; `cut_matches` checks the tenant’s position.
- F-P13S1-04 must be repaired before claiming complete canonical-table comparison.

Payload checking is materially stronger than a manifest count: `test_restore()` checks object digests, unwraps restored keys and decrypts referenced payloads. The explicit event-count comparison prevents an empty payload population from passing at the default envelope. Sealed records are also decrypted. Neither operation compares plaintext against an independently retained generator oracle; corruption already present before the baseline is outside this experiment.

### Remote and output safety

The normal non-empty-folder refusal and the writer’s unique-name checks are useful safeguards. They are defeated by F-P13S1-01’s exception path.

A successful initial empty listing is not a reservation. Recursive purge is safe only under the exclusive-folder/no-other-writer assumption for the entire run. The accepted profile states that boundary; this probe must carry it into its run record.

No concrete normal-path token or configuration-content leak was found in the inspected code. Rclone output is captured; raw exception messages and subprocess diagnostics are not emitted by `main()` without `--debug`. The kit is not printed. This is a source-inspection result, not an output-security qualification.

Configuration-copy removal is neither unconditional nor assured. F-P13S1-02 adds an avoidable skipped-cleanup path to the already accepted residuals for failed deletion and killed processes.

### Resources and interruption

The default admission threshold is **50 GiB free**. It is an initial heuristic, not a measured peak or reserved capacity. The run also needs database/index/WAL space, archive intermediates, downloaded ciphertext, decrypted compressed data, extracted payloads and the scratch database.

The archive writer has its own admission checks. However, the probe supplies no `allocation_bytes`, so the writer uses the default 2 GiB reserve rather than exercising the pilot’s complete 64 GiB allocation and 12.8 GiB reserve. Generation, discovery extraction and scratch loading are not covered by the writer’s build admission. Stage 1 therefore cannot qualify the pilot allocation policy.

The build’s pin starts after corpus generation; a two-hour generation does not itself consume the build’s two-hour pin allowance. D-169 permits checks at boundaries rather than interruption inside every blocking step. Record measured build duration and the limitation separately.

The 3600-second per-call transfer timeout is real. For a 10 GiB archive, approximately 2.84 MiB/s is the transfer-only threshold, before overhead and retries. Actual archive bytes determine the threshold. Verification may require an additional full stream if a matching provider hash is unavailable. P-14’s earlier throughput is an estimate for planning, not evidence that this run will finish.

After catchable failures, cleanup currently has the defects above. After SIGTERM, SIGKILL or host failure, configuration copies, PostgreSQL processes, work files and remote partial or complete objects may remain, with no final JSON. That must be stated rather than inferred from the happy-path cleanup test.

## 5. Decision

**NO-PASS for running this exact script once against the owner’s remote at the envelope.**

F-P13S1-01 alone decides this: an initial listing timeout can lead directly to hard deletion of a non-empty owner folder. F-P13S1-02 independently leaves credential-bearing copies without even attempting their cleanup. F-P13S1-04 prevents the advertised complete comparison from being a discriminating pass condition.

This decision does not rest on the deferred implementation of full restore, the disclosed untagged bulk corpus, speculative MD5 attacks, or a demand to exceed the accepted D-168–D-172 boundaries.

Before reconsideration, repair the destructive exception path and cleanup nesting, bind one configuration lineage, enforce the canonical-table population, and make the sequence check observe actual order. Resolve or explicitly narrow the failure-retention claims. Focused negative tests should cover these counterexamples; the existing five tests do not.

Any eventual stage-1 evidence record must retain:

- exact script/dependency identities, profile, parameters and actual corpus sizes;
- the fixture configuration change and untagged bulk;
- observed table population, digest method and quiescence assumption;
- ordered publication observations, archive size and component timings;
- decryption counts and checks;
- cleanup outcomes and surviving-artifact limitations;
- the accepted disk, pin, transfer, credential-refresh and exclusivity limits;
- an explicit statement that full P-13, operational restore, the four-hour restore target, Gate 0 and deployment qualification remain unestablished.

## 6. Findings, realized results, variants and tension search

**Material findings:** F-P13S1-01 through F-P13S1-07 are material safety, oracle or diagnostic defects; F-P13S1-08 is a reporting/check mismatch. No new scientific or numerical result is claimed. The author’s language-tagging finding is already recorded as open in `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md`; I did not reproduce or expand its performance claim.

**Realized results:** I produced no execution results and ran no probe or tests. I reviewed the author-reported five-test/two-smoke summary, the P-14 narrative evidence record, and the recorded language-tagging observations. I did not inspect their raw execution logs or independently verify those measurements. This review prepares a bounded execution decision, not empirical qualification. Materiality was assessed against owner-data preservation, credential handling, validity of the stage-1 oracle and recoverability of failure evidence.

**Variants:** One supplied script revision was reviewed. I inspected its local-target and rclone-local test paths and considered multiple static fault trajectories; none was executed or selected as an empirical winner. I made no parameter, pipeline or implementation changes. The author reports three execution groups—one test-suite run and two smoke runs—but their complete trial/selection history is not established by this review.

**Recorded tensions searched beyond previous reviews:** I freshly inspected the current D1/D2 ratifications, D1 1.22 §§9 and 14–15, D2 1.11 §§11–14, the workplan index, semantic history, the core-6.25 findings ledger, the current profile/ratification and increment-5 owner limits. Searches used current identities and historical locators including D1 1.20, D2 1.7, `SC-P6-01`, `F625-01`, `F-D122-01`, `TE-R11`, `TE-R17`, `V4-12`, `V4-15` and `R64-04`.

The relevant recorded dispositions found were:

| Record / asserter | Recorded entry and applicability |
| --- | --- |
| Core-6.25 findings ledger / Astra, OpenAI | `TE-R11`, `TE-R17`, `V4-12` and `V4-15` remain open semantic/integration scope. Semantic history subsequently records owner decisions D-148/D-149 deferring that scope. Deferral is not closure. |
| Same ledger / Astra | `R-19`, `R-20` and `F621-01` retain documentary/design/oracle obligations in that ledger. This review does not establish their later closure or rely on them to qualify retrieval. |
| D2 ratification / owner decision recorded by Claude | D-135 carries `F625-01` as editorial debt; the defined quantities govern. `SC-P6-01` has an authority-level disposition, with operational closure still required. |
| D1 1.22 review and ratification / Astra; owner decision recorded by Claude | `F-D122-01` remains editorial debt. Author-aware retrieval still requires an accepted D2 realization before enablement. |
| Language-tagging finding / Claude, Opus 5.5 | Open capture-cost finding against D4 0.48 and core latency targets, based on single-host synthetic timings. It motivates the disclosed fixture limitation, not a claim of qualified capture throughput. |

A read-only attempt to list the repository’s GitHub issues failed with `error connecting to api.github.com`. Native issue coverage is therefore unavailable, not “no issues.” No initialized PEM discovery root was found. The local search was targeted, not an exhaustive rereview of every historical authority.

No newly established D1/D2 tension changes this narrow decision. The NO-PASS follows directly from the probe’s control flow and oracle, without assuming D1 adequacy, retrieval qualification or closure of the historical findings.

Memory supplied review discipline and historical search leads only; current bindings and findings above were checked against repository files.

