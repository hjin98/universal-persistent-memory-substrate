# UPMS Gate 0 Probe P-13 Full Script Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation names GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex, read-only repository inspection. No subagents.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-implementation review skill used.

This is outside-family review of the stated Claude-authored package. It is not blind and shares model-family and documentary dependencies with earlier Astra reviews.

## 1. Files and hashes

All eleven supplied hashes matched at entry and completion.

Paths are repository-relative; `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md` | `4e02acbc9c50dfc78e55341dc20b86a7415a180ad3f2fae2e8543c760c9aef55` |
| `src/upms/README.md` | `a823fdbf84e07adac109760097394e9305ee26d08870764d3c3399c0b7da98e0` |
| `src/upms/restore.py` | `1c035adffb67ba97f1626a13ef8c5cd3f8f96e1004e36393bfb9366610685c10` |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/p13_full_round_trip.py` | `3c517c30a79f17f7d42454ae2524d74e293aef3b353c18cb3e45df6ffec4254c` |
| `probes/gate0/test_p13_full.py` | `54e657f57dc6055c2b922ce031fc70d5295cb56ecbea4b2ecae3b8e4ec4a2af6` |

**Observed HEAD:** `df3c02babe589206e34e816bf4d9e38e6d0aae68`, the commit adding the probe, tests, review request and index rows after `bf147a3`. The request’s description of the files as uncommitted is stale; their supplied bytes match. This review binds those bytes.

Additional authority and supporting sources inspected by relevant section, search or diff:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `src/upms/capture.py` | `f7a87f9311ae7e801f380b7e747dbbc851696ae7592e7f678c0aace060649882` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `tests/test_restore.py` | `6f6232a4b2265e6155d52457b832253903e24b8d0a90587b63be6d5c3fef2634` |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| `active/UPMS_Gate0_Probe_P13_Stage1_Script_Second_Repairs_Astra_Review.md` | `9d03eae56807d161031c66c4102becbc03300659bfad056206f4549abd6e1fba` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `bb4da5246f2e21d219ff5a06a2c23bdccb2d95644f93d0e13d9689efd16e7c8e` |

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained; high; D4; excluded from this execution claim

**Locations:** D4 0.48 §§4.2, 14.4–14.6 and 15; README I-52; the fifth-repairs review §2; full probe lines 88–94.

**Concrete counterexample:** Machine loss removes the credential-verification server key. Restoring credential HMACs without that key does not establish authentication using the original credentials.

**Bounded repair:** D4 must specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation.

**Disposition:** Open. The probe explicitly declares trusted identities, confirmations and the surviving-log assertion. It can supply library-level restore evidence; it cannot establish authenticated machine-loss recovery.

No new Serious Challenge to D1, D2 or D3 is established.

## 3. Findings

The counterexamples below are source-derived, not executed.

### F-P13F-01 — Low, nonblocking: containment is observed as state, not exercised at its consumers

**Locations:** `p13_full_round_trip.py:408–425,467–471`; comparison exclusions at lines 81–85; `authz.py:163–224`; `capture.py:78–88`.

**Concrete counterexample to the probe’s discrimination:** Replace `authz.containment()` with a function returning `None`, leaving restore’s writes intact. Restore A still writes the expected scope markers and restore line. The probe calls no denied agent read after acknowledgment, so its checks can all remain true despite broken authorization enforcement. Removing the processor-containment check is likewise not distinguished by this probe: it invokes no post-restore capture, and the archived bulk configuration already has no eligible processor. Session termination is also not exercised by this corpus.

**Bounded repair/disposition:** For this run, describe `a_opens_contained` as evidence of the open state and stored containment markers. Do not claim this run independently qualifies denied-caller behavior, processor suppression or termination of earlier sessions. If that stronger claim is later needed, add focused calls through the actual authorization and processor gates, with a pre-existing session and an eligible processor.

**Why nonblocking:** The inspected consumer implementations retain their containment checks, and `tests/test_restore.py` separately contains relevant behavioral tests. This is an evidence-coverage limit, not an established defect in the pinned implementation. The envelope run need not become a complete requalification of increment 6.

### Carried findings

| Finding and severity | Exact location | Concrete counterexample and bounded disposition |
| --- | --- | --- |
| **F-P13S1RR-01 — Low, nonblocking** | Stage-1 cleanup lines 483–496; full-probe cleanup lines 210–225 | A signal during entry to stage-1 cleanup, before its mask and enclosing cleanup `try` are established, can skip cleanup and configuration-copy removal. Preserve the existing exclusion of arbitrary-instruction interruption, acquisition/handoff windows, SIGKILL and host failure. The full wrapper does not remove it. |
| **F-P13S1RR-02 — Low, nonblocking** | Stage-1 cleanup lines 517–535 | After successful purge, `--keep-work` can leave the kit present while `probe_kit_retained` is false. Treat that flag as the retention requirement, not observed absence; consult `cleanup.work`. A later revision can report actual presence separately. |
| **F-P13S1-RUN-01 — Low, nonblocking execution risk** | `backup.py:883–890,910–918,981–982`; stage-1 evidence §6 | At the recorded archive size, a sustained download below approximately 2.89 MiB/s exceeds the 3600-second per-call timeout even though a four-hour restore might otherwise be possible. Keep the timeout and prior 2885-second observation explicit. Any future timeout or resumability change needs its own bounded review. |

## 4. Fidelity, checks and safety assessment

### Profile procedure and PR-1 to PR-3

**PR-1 is acceptable within the stated comparison scope.** Digests are collected before the writer starts, and `digest_at_the_cut` requires the resulting archive cut to equal the position used for those digests. The comparison uses the source database’s canonical table list rather than trusting a reduced manifest list. Missing populated source tables therefore cause a mismatch or error.

Excluding `scope.containment`, `session.ended_by_restore` and `epoch` avoids treating required restore transitions as corruption. Scope containment is checked separately for both branches. Session termination and epoch correctness are not separately established by this probe.

The digests are counts plus MD5 multiset fingerprints of PostgreSQL row text under quiescence. They are not literal record-by-record witnesses or adversarial collision resistance.

**PR-2 is acceptable as a library-input substitution.** The original database is dropped; source objects, staging and on-disk keys are removed. Restore A receives no surviving-log argument. Restore B receives the original log at its original path. Restore A writes its own log beneath its fresh data directory and does not modify B’s surviving source log.

This realizes the two library branches without physically deleting the sole log needed for B. It does not demonstrate a new process or machine discovering its recovery resources after actual loss. The retained source Python objects are not used as restored key stores: `restore.begin()` loads keys from the validated archive, and `restore.instance()` creates the restored committer from that instance’s key file.

**One discovery is acceptable for this paired experiment.** Both restores consume the same validated archive; neither inspected restore path modifies its extracted parts. Charging the measured discovery duration to each restore gives two computed restore totals. It does not provide two independent downloads or two cold-cache recovery measurements.

**PR-3 is an admission heuristic.** At defaults it asks for 70 GiB free. It does not reserve that capacity, measure peak use or qualify the pilot allocation policy. The writer is still constructed without `allocation_bytes`.

### Pass predicates

I checked the predicates against their producing paths:

- Publication requires a current outcome, the exact ordered publication-hook sequence and a target listing containing only the expected archive.
- Discovery must select the expected archive, with exactly one candidate and no rejection.
- Restore A must return `restore_unproven`, and a real ordinary committer acquisition must refuse with that code before acknowledgment.
- Successful subsequent `restore.instance()` acquisition exercises the open-state admission path.
- Restore A requires a nonempty scope population, every scope marked by this restore, and one restore line.
- Restore B requires the proven/open result, no contained scope and no unresolved operation entry.
- Both comparisons use the original nonempty table list.
- Both payload checks require zero decryption failures **and exactly the corpus event count**; an empty join cannot pass at the envelope.
- The three post-archive permission revisions are absent from A and checked by revision number and exact entries in B.
- The two post-archive capture identities must be absent from both restored canonical record tables.

B’s empty `unresolved_entries` concerns uncertain **log operations**. It does not mean that archive restore creates no **unresolved-copy inventory entry**; the implementation deliberately creates that separate entry.

The “every payload” measurement here covers event payload objects. Unlike stage 1’s scratch checker, this helper does not separately decrypt every protected canonical field or result record.

### Cleanup and owner-data safety

The extra databases belong to the same registered throwaway PostgreSQL cluster. Restored committers are closed individually before stage-1 cleanup; an exception from one close is recorded and does not intentionally skip later closes or the enclosing cleanup call.

The reused cleanup:

- stops or confirms absence of that cluster before removing its files;
- requires successful checks, empty-folder admission and a fresh listing containing only this archive before purge;
- keeps the kit while an archive may remain;
- attempts configuration-copy removal in its `finally`, once cleanup is established.

The writer’s internal configuration snapshot also has its own removal `finally`. Its only source change since the reviewed stage-1 dependency is the restore-unresolved inventory guard before writer activity; that change does not redirect the target or remove these cleanup guards.

**Folder exclusivity remains a necessary precondition.** A new owner file appearing after the final listing but before `purge` could be deleted. The listing is not a reservation. No new owner-data deletion counterexample was established within the existing exclusive-folder assumption.

**Credential-copy removal is not universal under interruption.** Established cleanup attempts it despite ordinary step failures, but F-P13S1RR-01 and resource-handoff windows remain. A failed filesystem removal can also leave a private residual despite an attempt.

## 5. Test assessment

I inspected all six tests without running them.

They exercise the real small-corpus pipeline for local and rclone-local targets, failure retention, interruption at acknowledgment, nonempty-folder refusal and existing-workdir refusal. The injected digest mismatch is appropriate for testing fail-result routing and retention; it is not an independent validation of the digest algorithm.

The interruption test raises `KeyboardInterrupt` from `acknowledge_unproven`. It exercises cleanup after restore A’s load, but does not qualify arbitrary signal timing or interruption inside `pg_restore`, payload publication or configuration handoff.

The author’s **six tests, OK in 97 seconds**, and small-run outcomes remain author-reported evidence. I did not inspect raw execution logs or reproduce those results.

## 6. Decision

**PASS for running the exact pinned script once against the owner’s `upms-gdrive:` remote at the envelope, within its declared library-level and exclusive-folder scope.**

I checked package identities, governing P-13 requirements, both complete submitted files, reused corpus and cleanup paths, the relevant writer/discovery/validation dependencies, restore loading and proof classification, acknowledgment and committer admission, replay, comparison and decryption checks, resource ownership, timing arithmetic and all six test methods.

No remaining concrete counterexample blocks that bounded execution. F-P13F-01 limits what its containment result establishes; the carried findings remain explicit limits.

The resulting evidence record must preserve:

1. **SC-R6A-01 and the trusted-caller assumptions.** Authenticated machine-loss recovery, serving-plane recovery and deployment remain unestablished.
2. **The paired-experiment substitutions:** the source log physically survives for B; A is denied it as an input; one downloaded and validated archive serves both restores in one process and cluster.
3. **Comparison coverage:** quiescent canonical fingerprints at the cut, the exact excluded columns/table, event-payload decryption coverage, and F-P13F-01. Empty tables do not supply behavioral evidence for their record kinds.
4. **Timing boundaries:** each reported total is discovery/validation plus `restore.begin`, with acknowledgment additionally counted for A. Fresh-database setup, subsequent instance opening, comparison and decryption are outside that sum. Report these as the measured library phases, not a complete operational RTO. Retain component spans, their overlap and the fact that B reuses downloaded material.
5. **Corpus and resource limits:** synthetic data, the SQL configuration fixture, 1000 tagged events and untagged bulk, the 70 GiB heuristic, no peak-space measurement and no allocation-policy qualification.
6. **Transfer and cleanup limits:** the 3600-second timeout, exclusive-folder assumption, configuration custody and refresh-token assumptions, all cleanup outcomes, retained-kit interpretation and interruption exclusions.
7. **Evidence status:** one host, account, network path and run. A probe success is not Gate 0 passage, implementation acceptance or deployment authorization.

## 7. Findings, realized results, variants and fresh tension search

**Material findings:** F-P13F-01 is a new, nonblocking evidence-coverage finding. SC-R6A-01 and the three carried findings remain as stated. No new empirical scientific result or upstream contradiction was established. Materiality was assessed against owner-data preservation, credential cleanup, recovery fidelity and the claims the eventual evidence could support.

**Realized results:** I produced hash, source-search and comparison observations and this review record. I ran no script, test, rclone command, restore or fault injection. I reviewed the recorded stage-1 results, language-tagging observations and author-reported small-test outcomes as documentary evidence. I did not independently evaluate cloud state, runtime timing, envelope restoration, process-failure behavior or raw experimental logs.

**Variants:** I reviewed one submitted full-probe candidate and its six test scenarios. I compared the changed backup dependency with the stage-1-reviewed source and reasoned about counterfactual failure paths, including F-P13F-01. I created and executed zero variants, selected no empirical winner and used no held-out data. The author’s complete development and selection history was not reconstructed.

**Fresh recorded-tension search beyond previous reviews:** I searched the current workplan index, semantic history, local finding and closure records using current and predecessor D1/D2 identities, including D1 1.22/1.20 and D2 1.11/1.7/1.3, recovery/history terms and the named findings below. I read the current ratifications, D1 F-31, D2 §0.2, relevant recovery contracts, the core-6.25 ledger and later item/successor dispositions.

| Records and native asserter stated in their contents | Recorded status and applicability retained |
| --- | --- |
| **TE-R09, TE-R20, R-03, R-14, F62-07** — Astra’s ledger, carrying earlier findings | Historical closure against earlier recovery/history contracts. Those closures are not transferred wholesale to archive-only recovery. Current D1 F-31 requires incomplete-history disclosure; core 6.29 and D4 0.48 govern acknowledged-unproven recovery. |
| **TE-R11, TE-R17, V4-12, V4-15** — inherited findings recorded by Astra’s ledger | Open propagation, terminal-warrant and exchange obligations remain. This probe supplies no closure. |
| **R-19, R-20, F621-01** — Astra’s ledger, item-closure record and 6.26 review | The older ledger records open obligations. Later records establish bounded R-19 closure, documentary R-20 disposition and T148 repair in 6.26. These later entries do not constitute runtime qualification. |
| **F-D122-01** — Astra finding carried by the owner ratification recorded by Claude | D1 1.22’s predecessor-label editorial debt remains carried to the next revision. |
| **F625-01** — Astra ledger/review; owner D-135 recorded by Claude | Owner-decided editorial debt in D2 1.11’s unit cell; the explicit definition governs meanwhile. |
| **SC-P6-01** — Codex/Astra records and owner ratification recorded by Claude | Design response adopted; operational context-mode qualification remains outstanding. |
| **F-P13S1-RUN-01 and language-tagging cost** — Claude’s evidence records | Open transfer-timeout and capture-performance concerns. They constrain this run and its interpretation; their observations were not reproduced here. |

Within that searched scope, I found no additional unraised D1/D2 tension changing this execution decision. D2 expressly assigns recovery structures and product behavior to D3/D4; this probe does not qualify retrieval guarantees.

No suitable connected issue-search tool was available. A fresh native GitHub issue-list query failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and the complete historical evidence corpus were not accessed. Attribution follows record contents, not independently verified identities.

No file was created, edited, renamed or deleted. This response is the review record for the invoking process to save.