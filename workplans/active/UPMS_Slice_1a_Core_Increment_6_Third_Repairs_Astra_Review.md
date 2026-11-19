# UPMS Slice 1a-core Increment 6 Third Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation names `gpt-6-astra`; that deployment identifier is not independently attested here.  
**Harness:** Codex read-only tools. No subagents, tests, mutants or application execution.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design and software-implementation review workflows used.  
**Independence:** Outside the stated Anthropic author family. This review is not blind and shares model-family and documentary dependencies with the earlier Astra reviews.

## 1. Files and hashes

All **ten supplied hashes match**, including a completion recheck.

Reviewed HEAD: `de28203493563c32d18f2729b0f38ea9dfe99367`.  
Comparison baseline: `4b4f2d7070bc61e76e521b8f7e0202d9a0db8416`.

Paths are repository-relative; `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6_Second_Repairs.md` | `94e0d3f6e7f17b041c3cb76cc971375c5c87bc0d70aead4f01c19b8aa693f2c9` |
| `active/UPMS_Slice_1a_Core_Increment_6_Second_Repairs_Astra_Review.md` | `00494cfa4255ded4f105cb373c01ee3e42cdf0d6806313470be810e35a405a50` |
| `src/upms/README.md` | `e43dc721f4371528a5ec76bb9bbb6ad2892537c5e985a75ad78c42b734e15eb3` |
| `src/upms/restore.py` | `c41115e1e3b01f65932574e0b0a873447ed5b1a3ff550c8eaca6c89502245c85` |
| `src/upms/logged.py` | `0473b02049a34fb1119b37fe8092606a0479a64ec929d124e9bef951a08a2edf` |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `tests/test_restore.py` | `215bc574f4d278470492e63566c20c24a8890cb8de8ab12061f3cb6267daea67` |
| `tests/README.md` | `2bf70b59de64eaeb2bbc60951faccae9c42ae62106c81cb2e3ef0fa112734042` |

Additional authority, dependency and review bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `active/UPMS_Slice_1a_Core_Increment_6_Astra_Review.md` | `3f52488351a24acd49070daa9637abc822761278987794b561ed894963437b16` |
| `active/UPMS_Slice_1a_Core_Increment_6_Repairs_Astra_Review.md` | `7b9319db9c41abb52a4df935e6e466ef5f8dcfddb94f81e0636f8c3bddb002ac` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `593b745cd1dffc711d8e8a17176f7f934b9fc3793540909bfe769af9fd9eb8e7` |

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained, high, D4; library scope exclusion remains adequate

**Locations:** D4 0.48 §§4.2, 14.4–14.6 and 15; `archive.py:522–524`; `bootstrap.py:30–32,53–60`; `authz.py:56–62`; implementation README I-52.

The archive restores credential HMACs without their verification server key. Following machine loss, possession of the original credentials therefore does not establish authentication.

The declared library boundary remains adequate for this review: owner identities, confirmation callbacks and the assertion that a surviving log is the live log in place are trusted caller inputs. They must remain explicit assumptions in probe reporting.

**Disposition:** Open at D4. Specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation. This review neither repairs nor waives that obligation.

No new Serious Challenge to D1, D2 or D3 is established.

## 3. Findings

### F-R6T-01 — Medium, blocking regression: an unlogged terminal child result is mistaken for a request never submitted

**Locations:** `restore.py:721–727,737–746`; `logged.py:188–198,228–245,485–490`; `committer.py:489–494,511–519`; README I-50.

**Contract:** D4 0.48 §6.2 preserves the first terminal result; §14.4 step 3 preserves R’s same-argument retry and N’s separate request identity.

**Concrete counterexample, derived from source and not executed:**

1. Resolve an unresolved permission operation O with `choice="reissue"` and request identity R. R commits and dispositions O, clearing its unresolved containment.
2. `_reissue()` reads the scope’s current permission revision, **k**, at `restore.py:742–743`.
3. Before `_reissue()` enters `ops.run()`, another authorized permission request P commits revision **k+1**, retaining the owner’s manage right. This interleaving needs no overlapping database transaction: pause the first call after its query, complete P, then resume it.
4. N enters `ops.run()` with `expected_revision=k`. `PermissionRevision.prepare()` detects the stale revision and raises `revision_conflict`.
5. `_refuse_unlogged()` stores N’s terminal **void** result and idempotency row with `log_position=NULL`. No operation entry for N is appended. The first `resolve()` returns R’s committed result and N’s void result.
6. Retry R with exactly the same identity and arguments.
7. `_deliver_reissue()` searches only operation entries. It finds none for N and calls `_reissue()` again, now constructing N with `expected_revision=k+1`.
8. N’s reference is unchanged but its digest has changed. The existing canonical row causes `idempotency_conflict`. The exception prevents `resolve()` from returning R’s established result.

The caller changed no arguments to R. The convenience delivery code changed N’s arguments after N had already completed.

The previous implementation’s canonical-row lookup covered this unlogged-result case. Replacing that lookup with an operation-entry-only existence test introduces this regression. **Absence of an operation entry does not establish absence of a submitted request.**

**Consequence:** This does not establish duplicate mutation or loss of O’s disposition. It does break terminal-result delivery and same-argument retry within the claimed API.

**Bounded repair:** Preserve the entry-based completion for logged N, and separately recognize N’s stored unlogged terminal result before constructing a new request. Return that result without rebuilding its arguments, preserving applicable authorization and containment checks.

**Acceptable narrower repair under D-147:** On retry, return R’s established result and identify N separately, without promising automatic child continuation. Make the child-delivery status explicit. This is preferable to introducing new persistent state solely to coordinate the convenience API.

**Discriminating check:** Interleave P between `_reissue()`’s revision read and N’s admission. Establish that N has a void row with `log_position=NULL`; then retry R unchanged. Require R’s established result and either N’s original void result, with the same result identity, or the explicitly narrowed child-delivery response. There must be no reconstructed N producing `idempotency_conflict`.

## 4. Disposition of earlier findings

“Closed” below means the stated counterexample is removed by source inspection, not independently demonstrated runtime closure.

| Item | Disposition |
| --- | --- |
| **SC-R6A-01** | **Open at D4; library scope exclusion accepted.** Authenticated recovery remains unestablished. |
| **F-R6A-01** | **Original counterexamples remain closed.** The unresolved-position guards remain in `run()` and `_resolve()`; scope-less admission checks are unchanged. |
| **F-R6A-02** | **Original counterexample remains closed.** Stored R delivery and start-up retain completion of its implied disposition. |
| **F-R6A-03** | **Original counterexamples remain closed.** R’s authorization, changed-argument conflict and repeated-target routing remain. F-R6T-01 concerns unchanged R arguments and an unlogged child result. |
| **F-R6A-04** | **Prior bounded closure retained.** Closed grant validation and processor restrictions are unchanged. |
| **F-R6A-05** | **Prior undeployed-schema closure retained.** No new migration-compatibility claim. |
| **F-R6A-06** | **Prior damage-case closure retained.** The framing and authentication checks are unchanged. |
| **F-R6A-07** | **Prior closure retained.** Visibility-before-containment behavior is unchanged. |
| **F-R6A-08** | **Prior closure retained.** Unsupported known commits still refuse restore instead of becoming unknown outcomes. |
| **F-R6R-01** | **Closed.** The oversized complete length-header rejection remains. |
| **F-R6R-02** | **Successful logged-child counterexample remains closed.** Existing N is completed by its entry without rebuilding it. The broader no-rebuilding claim now fails for an unlogged terminal N: F-R6T-01. |
| **F-R6R-03** | **Closed.** N’s identity still comes from R’s logged state, including when R’s result survives only as a receipt. |
| **F-R6R-04** | **Closed.** Replay still checks canonical outcome evidence before classifying an entry as unknown. |
| **F-R6S-01** | **Closed for its counterexample.** Existing N with a committed row and missing decision reaches `_resolve()`, which appends its decision before returning. |
| **F-R6S-02** | **Closed within the declared writer limit.** `Writer.run()` refuses any unresolved `archive_copy` before opening its lock file, building an archive, accessing targets or performing cleanup. |
| **F-R6S-03** | **Closed for its counterexample.** An ordinary pending N with an entry reaches steps 3 and 4 instead of returning the literal `"pending"`. A restore-unresolved N remains refused by position. |

## 5. Checks and evidence limits

I inspected the diff against `4b4f2d7`, the two added tests and relevant surrounding restore tests, and the affected logged-operation, committer, replay, framing and backup-cleanup paths.

The two executable changes are confined to `_deliver_reissue()` and the entry guard in `Writer.run()`. `logged.py`, `committer.py`, `recovery_log.py`, archive construction and the other increment-1–5 implementation files are unchanged relative to that baseline.

For the submitted repairs:

- **Child durability:** pending frames are flushed under the operations lock, earlier entries are resolved first, and N’s canonical outcome or live execution reaches `_decide()` before its result returns.
- **Child identity:** existing logged children retain their original entries and preconditions, including receipt-only replay.
- **Inventory containment:** the new guard precedes every target and copy mutation reached through `Writer.run()`. It applies to every unresolved `archive_copy` position, including the earlier uncertain-`current` trajectory.
- **Other unresolved kinds:** the `archive_copy` scope exemption remains available for backup runs while a different kind is unresolved.

The new child test covers interruptions before N’s canonical commit and before its decision. It does **not** cover admission ending in an unlogged terminal refusal.

The inventory test exercises an unresolved first inventory transition and checks target names, selected inventory fields and log head. It does not independently compare target bytes or recreate the previous late-`current` trajectory. The guard’s placement nevertheless closes that trajectory by source inspection.

The author’s **300 tests, OK**, 31 restore tests and killed mutants remain **author-reported results**. I did not rerun them or inspect raw execution records.

F-R6T-01 is a concrete regression at the increment-6 interface to the increment-1/2 idempotency machinery. No additional regression was established in the inspected affected paths. This is not a fresh qualification of every behavior in increments 1–5.

## 6. Decision and P-13

**NO-PASS for increment 6 within its stated scope.**

F-R6S-01 through F-R6S-03 are closed for their stated counterexamples. F-R6T-01 is independently sufficient for NO-PASS: a supported pre-log refusal leaves a terminal child result, yet an identical retry of R rebuilds that child and fails with a new digest conflict.

Increment 6 is therefore **not yet ready for the requested endorsement as the implementation supporting a full library-level P-13 probe**. Repairing the unlogged-result branch or explicitly narrowing automatic child delivery is sufficient in scope; no new D1/D2 method or architecture is indicated.

SC-R6A-01 remains compatible with a future library-level probe only with its trusted-caller assumptions declared. Such a probe must retain the distinction between caller-supplied identity/provenance assertions and authenticated recovery.

The recorded stage-1 P-13 result establishes neither the operational restore nor its surviving-log repeat or full restore duration. Its transfer-timeout concern and language-tagging workload limitation remain relevant to the eventual probe.

This review passes no gate, ratifies no authority and authorizes no deployment.

## 7. Disclosures

**Material findings:** One new implementation finding, F-R6T-01. SC-R6A-01 remains open. Materiality rests on preservation and delivery of terminal request outcomes and truthful retry behavior. No new empirical scientific finding was produced.

**Realized results:** I produced hash, diff and source-search observations and this review record. I ran no tests, mutants, restores or probes. I reviewed narrative reports of the author’s test results and the recorded P-13/language-tagging observations, not their raw runs. Runtime durability, complete restored-state equality, performance, cloud behavior and process-failure recovery were not independently evaluated. This record supplies bounded technical review evidence for subsequent gate work.

**Variants:** I compared **two implementation source states**, baseline and submitted repairs, and considered documentary failure trajectories. I created or executed **zero implementation or experimental variants**. No held-out data or empirical selection was used. Historical review records were consulted; the author’s complete development and mutant-selection history was not reconstructed.

**Fresh recorded-tension search:** Beyond the earlier reviews, I searched the current D1/D2 texts and ratifications, review/finding records, workplan index and semantic history by current owner filenames, predecessor revisions, F-31, recovery/history claims and relevant finding identifiers. I inspected the core-6.25 closure ledger and the P-13/language-tagging records.

| Record and binding | Recorded entries and attributed asserters inspected |
| --- | --- |
| D1 F-31; **TE-R09, TE-R20, R-03, R-14, F62-07** | The Astra ledger records historical closure against its bound core 6.25 and D1 1.20. Current D1 1.22 retains F-31; core 6.29 and its ratification distinguish proven and acknowledged-unproven recovery. Historical synchronous-replica closure is not transferred wholesale to archive mode. |
| **F-D122-01** | The owner ratification, recorded by Claude, retains Astra’s predecessor-label editorial debt for the next D1 revision. |
| D2 1.11 §2; **F625-01** | The Astra ledger records `owner-decided`; D-135 retains the unit-cell omission as editorial debt while the explicit definition governs. |
| **TE-R11, TE-R17, V4-12, V4-15** | The Astra ledger records open propagation, terminal-warrant and exchange obligations. This review provides no closure for them. |
| **SC-P6-01** | The ledger records an owner-decided design response, with operational qualification obligations remaining. |
| **F-P13S1-RUN-01** and language-tagging cost | Claude’s records retain open D4/performance concerns with limited empirical coverage. Their timings were not independently verified here. |

D2 §0.2 assigns recovery behavior to D3/D4. No additional unraised tension against accepted D1/D2 authority that changes this bounded verdict was established within the searched scope.

No suitable connected issue-search tool was available. A fresh native GitHub issue query failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and complete historical evidence chains were not accessed. Asserter attribution follows the records’ contents.

Memory supplied review-discipline guidance only; current authority and findings were checked against repository files. No file was created, edited, renamed or deleted. This message is the review record for the invoking process to save.

