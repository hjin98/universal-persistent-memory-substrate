# UPMS Gate 0 Probe P-13 Stage 1 Script Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer; requested model GPT-6 Astra (`gpt-6-astra`). The model identifier comes from the supplied invocation and is not independently attested here.  
**Harness:** Codex, read-only repository inspection; no subagents.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design review and software-implementation evidence guidance applied.

This is outside-family review of Claude-authored material. It is not blind: I read the author’s repair explanations, reported results and the previous OpenAI-family review. Those introduce anchoring and common-family limitations.

## 1. Files, hashes and inspection boundary

All nine supplied hashes matched at entry and completion.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `workplans/active/UPMS_Review_Request_Gate0_Probe_P13_Stage1_Script.md` | `f79c9817d36eb64969b6d15eaaf075026bb73c4eac28f6c0a0f554e6c40e407c` |
| `workplans/active/UPMS_Gate0_Probe_P13_Stage1_Script_Astra_Review.md` | `e113ebd8557553d3998dd3dcce4841f1d2a1d9d16e221af40a0aa1b658c846bf` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `probes/gate0/p13_stage1_round_trip.py` | `46db8ec7e2d79058d9f8541eeb545fc8d95d3ad6d4bc3972e7b64117c952aa8a` |
| `probes/gate0/test_p13_stage1.py` | `f4fa18cf52bb7bbed15875ca782b09d24eb367ede58f881321b684cee622ba24` |

**Repository HEAD:** `8d200475c72be3affe3a8610d48685c8184404d9`.

The comparison commit resolves to `8bc2bcd8e9113276190a299398926c7f6dae3961`. Its subject hashes match the first review:

| Historical subject | SHA-256 |
| --- | --- |
| `probes/gate0/p13_stage1_round_trip.py` at `8bc2bcd` | `f33ba7454b29e881479ff5c7748dc3c25b7edcc833e2e47d0b906a966fff9f49` |
| `probes/gate0/test_p13_stage1.py` at `8bc2bcd` | `27eda9521ce528d19b31d4f6d92a53345e79c12b4445c94e5000197111e41f81` |

Additional repository sources inspected by relevant section or search:

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `workplans/active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `workplans/active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `1994f07da9f61a21b9e16a44c4259b2bfbd0e491de38157b701d726ccf00ca0e` |

I inspected the repaired script, all 14 test methods, their diff against the bound predecessor, and the relevant configuration, publication, discovery, restoration and resource-lifetime dependencies.

**No script, test, rclone command or fault injection was run. No file was created, edited, renamed or deleted.** This response is the review record for the caller to save.

## 2. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.**

The remaining defects concern D4 probe instrumentation and cleanup. They can be repaired without changing the accepted formulation, retrieval method, archive contract or P-13 definition.

The original destructive-purge counterexample is repaired. Under the disclosed exclusive-folder assumption, I found no surviving trajectory in which its initial-listing timeout authorizes deletion of an owner file.

## 3. Findings

These findings are static conclusions and constructed counterexamples asserted by this Codex AI reviewer. None is a reproduced runtime failure. Locations below refer to the repaired subjects unless another file is named.

### F-P13S1R-01 — Medium, blocking: component timings are collected but no longer emitted

**Location:** `p13_stage1_round_trip.py:91–110`, `295–301`, `392–394`, `527–544`; deletion of the predecessor’s `result["times_s"]` assignment. Tests: `test_p13_stage1.py:72–90`.

**Concrete counterexample:** A completely successful envelope run measures `target.put`, `target.verify`, `target.move`, `discover.fetch`, `discover.total`, `test_restore`, generation and digest durations in `clock.spans`. It then removes its work directory and prints JSON containing none of those durations. Only `archive.build_seconds` survives separately.

There is no remaining assignment of `clock.spans` or `clock.points` to the result. Start and finish timestamps cannot recover upload time or separate download, validation and scratch restoration.

This violates the requested preservation of measurement steps and profile §6 P-13’s requirement to record upload time. It occurs on the ordinary successful path, without an injected fault. The tests can all pass because they do not assert the timing output.

**Bounded repair:** Restore timing serialization on both success and failure paths, before final JSON serialization. Preserve accumulated spans and hook timestamps, alongside the ordered occurrence list. Add output assertions for the required measurements on a successful run and for measurements accumulated before a controlled failure.

### F-P13S1R-02 — Medium, blocking: startup can leave PostgreSQL unregistered and delete its live files

**Location:** `p13_stage1_round_trip.py:241–245`, `459–460`, `483–495`; `tests/pgcluster.py:43–63`. The added test injects failure later, at `test_p13_stage1.py:229–239`.

**Concrete counterexample:**

1. `Cluster()` returns and `cl.start()` invokes `pg_ctl start`.
2. PostgreSQL launches.
3. SIGTERM reaches the probe while `cl.start()` has not returned.
4. The new handler raises `SystemExit`.
5. `res["cluster"] = cl` has not executed.
6. Cleanup sees no registered cluster, skips shutdown, and its work-removal guard also sees no cluster.
7. It recursively removes the work directory without establishing that PostgreSQL stopped.

This is a catchable interruption during acquisition, not SIGKILL or host failure. Registering the cluster after `start()` returns closes the migration-failure counterexample but not the acquisition boundary itself.

The helper also deletes its root on `CalledProcessError` during startup; that deletion cannot establish shutdown.

**Bounded repair:** Register the cluster before invoking startup, and make startup-error handling preserve files until shutdown or absence of the server is confirmed. Apply the same acquisition discipline to the committer before `acquire()`. Add a fault case after the server has launched but before startup returns; assert a stop attempt and prohibit work removal without confirmation.

### F-P13S1R-03 — Medium: retained archives still have paths that lose their recovery kit

**Location:** `p13_stage1_round_trip.py:474–499`; `test_p13_stage1.py:123–142`, `164–177`; `backup.py:722–758`.

There are two distinct cases.

**Counterexample A — retention fails:** Publication has occurred, and discovery fails. `retain()` creates the kit file, but its write or close raises `OSError`, for example because the volume is full. `attempt()` records `error_OSError`. Cleanup then chooses an empty preservation set because `probe_kit_retained is True` is false, and deletes the remaining work directory, including any partial kit and diagnostic material. The recovery private key otherwise existed only in memory.

**Counterexample B — measurement succeeds but the archive remains:** The purge-timeout test itself establishes this path. `success` remains true; purge raises before deleting the archive; kit retention is skipped; work is removed. A successful `--keep-remote` run without `--keep-work` has the same kit-loss outcome.

Separating measurement success from cleanup failure is valid. It does not establish that a surviving archive can be reopened.

The interrupt test checks the signature with the retained kit. Signature verification exercises its signing public key; it does not demonstrate decryption using the recovery private key.

**Bounded repair:** Persist the private synthetic kit before publication begins, aborting before publication if that fails. Keep it whenever an archive may remain, including purge failure and `--keep-remote`; remove it after confirmed removal when retention was not requested. Preserve diagnostic work when retention fails. Exercise decryption or validation with the retained kit, not signature verification alone.

Alternatively, explicitly narrow the retained-artifact promise to ciphertext inspection for named paths. That would not support the current general statement that a kept archive can be reopened.

### F-P13S1R-04 — Medium: a catchable signal between cleanup guards can still skip configuration-copy removal

**Location:** `p13_stage1_round_trip.py:447–504`, particularly unguarded control flow at `483` and `500`; signal handler at `523–526`.

**Concrete counterexample:** The body completes, and ordinary cleanup begins. The first SIGTERM arrives while cleanup executes the unguarded `if res.get("work") is not None` at line 483. The handler raises `SystemExit` outside `attempt()`’s protected call. Cleanup exits immediately; lines 500–504 never attempt removal of the credential-bearing copy. `main()` catches the exception and emits an error result.

This does not require repeated interruption, SIGKILL or an exception inside a cleanup operation. The guards isolate exceptions raised by their callbacks, but do not protect the cleanup sequence itself.

**Bounded repair:** Put configuration-copy removal in an enclosing `finally` around the other cleanup control flow. Define a bounded signal policy during cleanup—such as recording cancellation while completing cleanup—and explicitly retain a residual for repeated interruption or process death. Add a controlled interruption between cleanup steps.

If the author instead scopes this out, the record must say that catchable interruption during cleanup can skip removal entirely. “Removed last, whatever happened before” is not supported.

## 4. Disposition of the original findings

“Closed” here means the original static counterexample is removed in this candidate. It does not mean I executed its regression test.

| Original finding | Disposition |
| --- | --- |
| **F-P13S1-01** | **Closed within the exclusive-folder boundary.** Admission and success start false; success is established only after all checks; purge requires both and a fresh listing containing only this archive. Initial-listing exceptions and body failures no longer authorize purge. |
| **F-P13S1-02** | **Partially closed.** A purge timeout or another guarded cleanup exception no longer skips subsequent cleanup. F-P13S1R-04 leaves the broader catchable-interruption claim open. |
| **F-P13S1-03** | **Closed.** Admission, writer input, discovery and purge use the same snapshot lineage. The original-configuration mutation test exercises the relevant boundary. |
| **F-P13S1-04** | **Closed.** Nonempty equality of the live and manifest table sets is required, and `record_for_record` depends on it. Missing-table and empty-manifest counterexamples now fail. |
| **F-P13S1-05** | **Closed.** Hook occurrences are appended and filtered in occurrence order, preserving repetition. Exact equality rejects reordered and repeated publication hooks. |
| **F-P13S1-06** | **Partially closed.** Ordinary body failure retains the kit, and `--keep-work` no longer invokes the helper that deletes databases. Retention failure and successful runs leaving an archive remain open under F-P13S1R-03. The test demonstrates signature verification, not reopening by decryption. |
| **F-P13S1-07** | **Partially closed.** Migration failure now stops the registered cluster; failed shutdown prevents work deletion. Failure during startup remains open under F-P13S1R-02. |
| **F-P13S1-08** | **Closed for the stated predicates.** Candidate cardinality/rejections and measured build duration now affect success. The duration remains a wrapper measurement, not exact pin lifetime. |

## 5. Regression assessment and evidence limits

**Corpus:** The generator and digest functions are unchanged by the repair diff. The default corpus remains 100,000 events and a requested 10 GiB of payloads, with 1,000 small tagged events, the disclosed SQL configuration fixture, untagged bulk capture and three logged permission revisions. I found no corpus regression in this revision.

**Measurement and oracle:** The real writer, discovery and scratch-restore calls remain. Table population and publication ordering are stronger. The timing-output regression is material. No surviving empty-manifest or reordered-hook vacuity was found in the repaired checks.

**Remote safety:** The initial-listing-timeout deletion defect is removed. The fresh pre-purge listing is useful additional protection, but is not a reservation. Folder exclusivity must hold throughout the run, including between listing and purge. No normal-path disclosure of configuration contents or tokens was found in the inspected output paths; this is source evidence, not security qualification.

Any eventual evidence record must retain these limits:

- It establishes a **stage-1 archive round trip**, never “P-13 passed.”
- The scratch load does not implement §14.5’s full test restore or §14.4’s fresh-instance restore with its unresolved-copy record, replay and containment.
- Table digests are multiset fingerprints under the disclosed quiescence assumption, not concurrent-cut proofs or literal row-by-row witnesses.
- Serving-plane tables and `upms_meta.tenant` beyond `cut_matches` are outside the comparison.
- The SQL configuration fixture and untagged bulk remain explicit.
- The default initial disk check is 50 GiB free; it is neither reserved capacity nor measured peak usage. The writer receives no pilot `allocation_bytes`, so this does not qualify the pilot allocation policy.
- Build duration is not exact pin lifetime; D-169’s boundary-check limitation remains.
- Transfers retain the 3600-second per-call timeout. Earlier throughput estimates do not guarantee completion.
- Measurement outcome and cleanup outcome must be read separately. Retained artifacts and whether their kit is usable must be stated.
- Credential refresh assumptions, failed-removal residuals and folder exclusivity remain. Catchable interruption has the additional gaps identified above.
- SIGKILL or host failure can leave artifacts and processes without final JSON.
- Full P-13, operational restore, the four-hour restore target, Gate 0 and deployment remain unestablished.

## 6. Decision

**NO-PASS for running this exact repaired script once against the owner’s remote at the envelope.**

F-P13S1R-01 independently decides the requested measurement-preservation question: an ordinary successful run loses its upload and other component timings from the delivered result. F-P13S1R-02 supplies a concrete catchable-interruption path that deletes cluster files without confirming shutdown. F-P13S1R-04 retains a path that skips credential-copy removal entirely.

The original critical purge defect is repaired. This decision does not reinstate it, demand full restore now, or reject the disclosed corpus and allocation limits.

Before reconsideration, restore timing output, close the startup-registration boundary, protect configuration-copy cleanup across the cleanup sequence, and repair or explicitly narrow the retained-kit claims. The focused tests described above are proposed follow-up evidence; none was executed in this review.

## 7. Findings, realized results, variants and tension search

**Material findings:** F-P13S1R-01 through F-P13S1R-04 are the material instrumentation, resource-lifetime and retention findings of this review. No new scientific or numerical result is claimed.

**Realized results:** I produced no execution results and ran no probe or tests. I reviewed the author-reported 14-test result and rerun statement, historical summaries in the first request/review, and the recorded language-tagging observations. I did not inspect raw execution logs or independently verify their measurements. This record prepares an execution decision, not empirical qualification. Materiality was assessed against owner-data preservation, credential cleanup, completeness of the stage-1 measurements and recoverability of failure evidence.

**Variants:** I inspected two source revisions—the repaired candidate and its bound predecessor—and the candidate’s multiple test and failure trajectories. None was executed or selected as an empirical winner. I changed no code, parameters or pipeline. The author reports a suite run and a rerun after a test-file-close change; the complete author trial and selection history is not established here.

**Fresh recorded-tension search beyond the previous review:** I re-read the current D1/D2 ratifications, relevant D1 1.22 handoff/inspectability/open-challenge sections and D2 1.11 handoff/validity section. I searched the workplan index, semantic history, findings ledger and the current language-tagging finding using current and predecessor identities and locators including D1 1.20/1.22, D2 1.7/1.11, `F-D122-01`, `F625-01`, `SC-P6-01`, `TE-R11`, `TE-R17`, `V4-12`, `V4-15`, `R64-04` and `F621-01`. I followed later 6.26 review and ratification entries where the older ledger alone would give an incomplete disposition.

Relevant recorded entries were:

| Record and recorded asserter | Status and applicability retained by this review |
| --- | --- |
| D1 1.22 ratification; owner decision recorded by Claude | `F-D122-01` remains editorial debt for a historical predecessor label. No semantic closure claim is inferred. |
| D2 1.11 ratification and core-6.25 ledger; owner decision recorded by Claude, ledger by Astra | `F625-01` remains editorial debt under D-135. `SC-P6-01` is answered at design level; operational closure remains dependent on runtime evidence. |
| Core-6.25 ledger and D-148/D-149 ratification; Astra and owner decisions recorded by Claude | `TE-R11`, `TE-R17`, `V4-12` and `V4-15` remain open with explicit scope deferral. Deferral is not closure. Stage 1 establishes none of those capabilities. |
| Core-6.25 ledger, later 6.26 review and ratification; Astra and owner record | The older ledger leaves `R-19`, `R-20` and `F621-01` open. Later records report item-level R-19 closure, documentary R-20 disposition and the T148 repair, followed by 6.26 ratification. These entries are not runtime qualification. |
| Core-6.25 ledger; Astra | `R64-04` is recorded closed against that historical recovery contract. This is not evidence that stage 1 implements current operational restore. |
| Language-tagging finding of 19 November; Claude, Opus 5.5 | Open performance finding bound to capture code, D4 0.48 §§8.2–8.3 and core 6.29 latency qualification. Its single-host synthetic observations explain a corpus limitation; this review neither reproduces them nor promotes them to a new D1/D2 challenge. |

No new recorded D1/D2 tension was established that changes this bounded execution decision. D2 owns retrieval here; this probe does not qualify retrieval or its numerical guarantees.

**Search limits:** Native/external issue services, original owner conversations and the complete historical review corpus were not inspected. The local search is bounded and is not a claim that no other tensions exist. The NO-PASS rests on the inspected executable paths, independently of that coverage limit.